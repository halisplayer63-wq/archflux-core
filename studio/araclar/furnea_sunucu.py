# -*- coding: utf-8 -*-
"""Furnea (F1) sunucu köprüsü: sunucu.py'ye küçük bir kancayla bağlanacak düz fonksiyonlar.

  bilgi_ek()                      -> /api/bilgi 'secenekler' alanına eklenecek sözlük
  yeni_arac(arac, govde)          -> bu modülün işleyeceği bir araç mı?
  uret(arac, govde, yukle=None)   -> (wf, rapor, sonradan_islem)
  durum_bitti(kayit, gecmis, sure, RL, comfy) -> /api/durum yanıtı (çoklu sonuç + sonradan işlem + kütüphane)
  rota(yontem, yol, govde)        -> (status, json) | None   (/api/firma, /api/teklif[...], /api/teklifler)
  dosya(yol)                      -> (bytes, content-type) | None   (GET /api/teklif_dosya/<ad>)
  calistir(arac, govde, ...)      -> [Path]   (bağımsız test koşucusu; sunucu gerekmez)
"""
import base64
import hashlib
import io
import json
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import malzeme_atama as ma  # noqa: E402
import furnea_secenekler as FSEC  # noqa: E402
import furnea_wf as FW  # noqa: E402
import ral as RALM  # noqa: E402
import teklif as TK  # noqa: E402

COMFY = "http://127.0.0.1:8188"
YUKLEME = HERE / "arayuz" / "_yuklemeler"
YUKLEME.mkdir(exist_ok=True)
ARACLAR = ("urun_foto", "kumas", "cila", "coklu_aci", "urun_duzenle", "oda_tasarla", "tasarim", "mimari")


# ------------------------------------------------------------------ yükleme (sunucu kendi yukle'sini verebilir)
def dataurl_kaydet(dataurl):
    if not dataurl or "," not in dataurl:
        raise ValueError("Görsel verisi eksik.")
    bas, veri = dataurl.split(",", 1)
    ham = base64.b64decode(veri)
    uz = ".png"
    if "jpeg" in bas or "jpg" in bas:
        uz = ".jpg"
    elif "webp" in bas:
        uz = ".webp"
    yol = YUKLEME / ("rs_" + hashlib.sha1(ham).hexdigest()[:16] + uz)
    if not yol.exists():
        yol.write_bytes(ham)
    return yol


def _lib_bul(x):
    """Kütüphane id'si (hazır ya da k_...) -> (yol, ad) ya da (None, None). Malzeme, mobilya, stil sırayla."""
    import kutuphane as KT
    for f in (KT.bul, KT.mobilya_bul, KT.stil_bul):
        try:
            _ist, yol, ad = f(x)
        except Exception:  # noqa: BLE001
            continue
        if yol:
            return yol, ad
    return None, None


def yukle_varsayilan(x):
    """dataURL | kütüphane id'si | 'render:<id>' -> ComfyUI input adı."""
    if isinstance(x, str) and x.startswith("data:"):
        return ma.yukle(dataurl_kaydet(x), COMFY)
    if isinstance(x, str) and x.startswith("r") and FW.render_yolu(x):
        return ma.yukle(FW.render_yolu(x), COMFY)
    yol, _ad = _lib_bul(x)
    if not yol:
        raise ValueError(f"Görsel bulunamadı: {str(x)[:40]}")
    hedef = YUKLEME / ("lib_" + str(x).replace("/", "_") + yol.suffix)
    if not hedef.exists() or hedef.stat().st_size != yol.stat().st_size:
        hedef.write_bytes(yol.read_bytes())
    return ma.yukle(hedef, COMFY)


def ad_bul(x):
    if not isinstance(x, str) or x.startswith("data:"):
        return None
    return _lib_bul(x)[1]


# ------------------------------------------------------------------ bilgi
def bilgi_ek():
    """/api/bilgi 'secenekler' sözlüğüne .update() ile eklenir (urun_foto, ral, tasarim, mimari, ...)."""
    ek = FSEC.gorunum()
    sahneler = FW.sahneler_gorunum()
    for s in ek["urun_foto"]["stiller"]:
        if s["id"] in sahneler:
            s["kucuk"] = sahneler[s["id"]][0]["url"]
    ek["urun_foto"]["sahneler"] = sahneler
    ek["ral"] = RALM.gorunum()
    ek["firma"] = {"para": [{"id": k, "ad": f"{k} ({v})"} for k, v in TK.PARALAR.items()]}
    return ek


def yeni_arac(arac, govde=None):
    return arac in ARACLAR or (arac == "yazi" and bool((govde or {}).get("referanslar")))


# ------------------------------------------------------------------ üretim
def uret(arac, govde, yukle=None):
    """-> (wf, rapor, sonradan_islem|None). yukle: dataURL|lib_id -> ComfyUI input adı (yoksa varsayılan)."""
    govde = govde or {}
    gr = FW.hazirla(arac, govde, yukle or yukle_varsayilan, ad_bul)
    return FW.kur(arac, govde, gr)


def cikti_resimleri(gecmis):
    """/history kaydından 'sonuc*' çıktılarını ada göre sıralı verir: [img dict]."""
    imgs = []
    for c in gecmis.get("outputs", {}).values():
        for im in c.get("images", []):
            if im.get("type") == "output" and im["filename"].startswith("sonuc"):
                imgs.append(im)
    return sorted(imgs, key=lambda i: i["filename"])


def _indir(comfy, im):
    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im.get("subfolder", ""),
                                "type": im.get("type", "output")})
    with urllib.request.urlopen(f"{comfy}/view?{q}", timeout=120) as r:
        return r.read()


def sonuclari_isle(sonradan, hamlar):
    """PNG baytları -> (sonradan işlemden geçmiş PNG baytları listesi, izgara_son_mu)."""
    if not sonradan:
        return list(hamlar), False
    with tempfile.TemporaryDirectory(prefix="fx_son_") as t:
        yollar = []
        for i, b in enumerate(hamlar):
            y = Path(t) / f"c{i:02d}.png"
            y.write_bytes(b)
            yollar.append(y)
        yeni = sonradan(yollar)
        return [Path(y).read_bytes() for y in yeni], bool(getattr(sonradan, "izgara_son", False))


def durum_bitti(kayit, gecmis, sure, RL, comfy=COMFY):
    """Bitmiş bir Furnea işinin yanıtı. Çıktıları indirir, sonradan işlemi uygular, her sonucu kütüphaneye
    BİR KEZ kaydeder (kayit['kilit'] altında, sonuç kayit['furnea_sonuc'] içinde önbelleklenir)."""
    with kayit["kilit"]:
        if "furnea_sonuc" not in kayit:
            imgs = cikti_resimleri(gecmis)
            if not imgs:
                return {"durum": "hata", "sure": sure, "hata": "Sonuç görseli bulunamadı.", "maske_url": None,
                        "sonuc_url": None, "render_id": None}
            hamlar = [_indir(comfy, i) for i in imgs]
            maske = next((f"/api/gorsel/{urllib.parse.quote(i['filename'])}?"
                          + urllib.parse.urlencode({"subfolder": i.get("subfolder", ""), "type": "output"})
                          for c in gecmis.get("outputs", {}).values() for i in c.get("images", [])
                          if i.get("type") == "output" and i["filename"].startswith("maske")), None)
            yeni, izgara_son = sonuclari_isle(kayit.get("sonradan"), hamlar)
            meta = kayit.get("meta") or {}
            kayitlar = []
            for b in yeni:
                kay = RL.kaydet(meta.get("proje"), meta.get("arac"), b, meta.get("kaynak"), kayit.get("rapor"),
                                meta.get("parametre"), sure)
                kayitlar.append({"render_id": kay["id"], "sonuc_url": kay["sonuc_url"],
                                 "kucuk_url": kay["kucuk_url"], "proje": kay["proje"]})
            izgara = kayitlar.pop() if izgara_son and len(kayitlar) > 1 else None
            kayit["furnea_sonuc"] = {"sonuclar": kayitlar, "izgara": izgara, "maske_url": maske}
        s = kayit["furnea_sonuc"]
    ilk = s["sonuclar"][0]
    return {"durum": "bitti", "sure": sure, "hata": None, "maske_url": s["maske_url"], "sonuc_url": ilk["sonuc_url"],
            "rapor": kayit.get("rapor"), "render_id": ilk["render_id"], "proje": ilk["proje"],
            "sonuclar": s["sonuclar"], "izgara": s["izgara"]}


# ------------------------------------------------------------------ teklif / firma rotaları
def rota(yontem, yol, govde=None):
    """(status, json) ya da None (bu modülün yolu değil)."""
    try:
        if yol == "/api/firma":
            if yontem == "GET":
                return 200, TK.firma_oku()
            if yontem == "POST":
                return 200, {"ok": True, "firma": TK.firma_kaydet(govde)}
        elif yol == "/api/teklifler" and yontem == "GET":
            return 200, TK.liste()
        elif yol == "/api/teklif/analiz" and yontem == "POST":
            g = govde or {}
            if g.get("render_id"):
                ad = yukle_varsayilan(g["render_id"])
            elif g.get("gorsel"):
                ad = yukle_varsayilan(g["gorsel"])
            else:
                return 400, {"hata": "Görsel ya da render_id gerekli."}
            return 200, TK.analiz(ad)
        elif yol == "/api/teklif" and yontem == "POST":
            return 200, TK.teklif_olustur(govde)
    except ValueError as e:
        return 400, {"hata": str(e)}
    except Exception as e:  # noqa: BLE001
        return 500, {"hata": str(e)}
    return None


def dosya(yol):
    """GET /api/teklif_dosya/<ad> -> (bytes, content-type) | None"""
    pre = "/api/teklif_dosya/"
    return TK.dosya_oku(yol[len(pre):]) if yol.startswith(pre) else None


# ------------------------------------------------------------------ bağımsız koşucu (test)
def calistir(arac, govde, yukle=None, zaman=1500, hedef=None, ad="test"):
    """İşi doğrudan ComfyUI'ye gönderir, bekler, sonradan işlemi uygular. -> [Path] (hedef klasörde)."""
    wf, rapor, sd = uret(arac, govde, yukle)
    yanit = ma.json_al(COMFY + "/prompt", {"prompt": wf, "client_id": uuid.uuid4().hex})
    if yanit.get("node_errors"):
        raise RuntimeError("Düğüm hatası: " + json.dumps(yanit["node_errors"])[:800])
    pid = yanit["prompt_id"]
    t0 = time.time()
    while time.time() - t0 < zaman:
        h = ma.json_al(f"{COMFY}/history/{pid}").get(pid)
        if h:
            st = h.get("status", {})
            if st.get("status_str") == "error":
                msj = [m[1].get("exception_message") for m in st.get("messages", []) if m and m[0] == "execution_error"]
                raise RuntimeError("İş hatası: " + str(msj)[:600])
            if st.get("completed"):
                break
        time.sleep(2)
    else:
        raise RuntimeError("zaman aşımı")
    imgs = cikti_resimleri(h)
    hamlar = [_indir(COMFY, i) for i in imgs]
    yeni, _ = sonuclari_isle(sd, hamlar)
    hedef = Path(hedef or HERE / "test" / "furnea")
    hedef.mkdir(parents=True, exist_ok=True)
    cikis = []
    for i, b in enumerate(yeni):
        y = hedef / f"{ad}_{i + 1:02d}.png"
        y.write_bytes(b)
        cikis.append(y)
    print(f"[{ad}] {time.time() - t0:.0f} sn, {len(cikis)} çıktı;", " | ".join(rapor), flush=True)
    return cikis
