# -*- coding: utf-8 -*-
"""Yerel Render Stüdyosu - web arayüzü sunucusu (yalnızca standart kütüphane).

index.html'i sunar ve ComfyUI'ye (127.0.0.1:8188) aracılık eder.
Çalıştır:  C:\\AI\\comfy\\ComfyUI\\.venv\\Scripts\\python.exe sunucu.py   ->  http://127.0.0.1:7860
"""
import base64
import hashlib
import json
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

KLASOR = Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR.parent))
import malzeme_atama as ma  # noqa: E402

COMFY = "http://127.0.0.1:8188"
PORT = 7860
YUKLEME = KLASOR / "_yuklemeler"
YUKLEME.mkdir(exist_ok=True)
CLIENT_ID = uuid.uuid4().hex

import kutuphane as KT  # noqa: E402
import secenekler as SC  # noqa: E402
import kullanici_kutuphane as UK  # noqa: E402
import comfy_yonet as CY  # noqa: E402
import renderlar as RL  # noqa: E402
import analiz as AN  # noqa: E402
import furnea_sunucu as FU  # noqa: E402


ISLER = {}  # is_id -> {"pid", "basla"}
KILIT = threading.Lock()


# --------------------------------------------------------------------- yardımcılar
def dataurl_kaydet(dataurl: str) -> Path:
    if not dataurl or "," not in dataurl:
        raise ValueError("Görsel verisi eksik.")
    bas, veri = dataurl.split(",", 1)
    ham = base64.b64decode(veri)
    uzanti = ".png"
    if "jpeg" in bas or "jpg" in bas:
        uzanti = ".jpg"
    elif "webp" in bas:
        uzanti = ".webp"
    ad = "rs_" + hashlib.sha1(ham).hexdigest()[:16] + uzanti
    yol = YUKLEME / ad
    if not yol.exists():
        yol.write_bytes(ham)
    return yol


def noktalar_metin(liste):
    return ";".join(f"{int(p['x'])},{int(p['y'])}" for p in (liste or []))


def secim_ayarla(a, govde):
    mod = govde.get("mod", "nokta")
    try:
        a.esik = min(0.9, max(0.1, float(govde.get("esik") or 0.4)))
    except (TypeError, ValueError):
        a.esik = 0.4
    a.maske_metin = None
    a.nokta = None
    a.negatif = None
    if mod == "metin":
        metin = (govde.get("metin") or "").strip()
        if not metin:
            raise ValueError("Seçim için bir kelime yazın (ör. building wall).")
        a.maske_metin = metin
        if govde.get("negatif"):
            a.negatif = noktalar_metin(govde["negatif"])
    else:
        if not govde.get("noktalar"):
            raise ValueError("Görselde seçmek istediğiniz yüzeye en az bir kez tıklayın.")
        a.nokta = noktalar_metin(govde["noktalar"])
        if govde.get("negatif"):
            a.negatif = noktalar_metin(govde["negatif"])


def maske_workflow(a, render_adi):
    """Sadece SAM3 maske önizlemesi."""
    w = {
        "1": {"class_type": "LoadImage", "inputs": {"image": render_adi}},
        "2": {"class_type": "CheckpointLoaderSimple",
              "inputs": {"ckpt_name": "sam3.1_multiplex_fp16.safetensors"}},
    }
    sam = {"model": ["2", 0], "image": ["1", 0], "threshold": a.esik,
           "refine_iterations": 2, "individual_masks": False}
    if a.maske_metin:
        w["3"] = {"class_type": "CLIPTextEncode",
                  "inputs": {"clip": ["2", 1], "text": ma.sam3_metin(a.maske_metin)}}
        sam["conditioning"] = ["3", 0]
        if a.negatif:
            sam["negative_coords"] = ma.noktalari_json(a.negatif)
    else:
        sam["positive_coords"] = ma.noktalari_json(a.nokta)
        if a.negatif:
            sam["negative_coords"] = ma.noktalari_json(a.negatif)
    w["4"] = {"class_type": "SAM3_Detect", "inputs": sam}
    w["5"] = {"class_type": "MaskToImage", "inputs": {"mask": ["4", 0]}}
    w["6"] = {"class_type": "SaveImage", "inputs": {"images": ["5", 0], "filename_prefix": "maske"}}
    return w


def ozet_parametre(govde):
    """Gövdeden kütüphaneye yazılacak küçük parametre özeti (görsel verileri ve uzun metinler atılır)."""
    atla = {"gorsel", "ornek", "arka_plan_ornek", "maske_png", "katmanlar", "arac", "proje", "bolge"}
    out = {}
    for k, v in (govde or {}).items():
        if k in atla or k.startswith("_"):
            continue
        if isinstance(v, str):
            if v.startswith("data:") or len(v) > 400:
                continue
            out[k] = v
        elif isinstance(v, (int, float, bool)) or v is None:
            out[k] = v
        elif isinstance(v, (dict, list)):
            try:
                if len(json.dumps(v, ensure_ascii=False)) <= 1500 and "data:image" not in json.dumps(v):
                    out[k] = v
            except (TypeError, ValueError):
                pass
    if isinstance(govde.get("katmanlar"), list):
        out["katman_sayisi"] = len(govde["katmanlar"])
    return out


VARSAYILAN_KALITE = "yuksek"  # kalite gönderilmezse (API, eski istemci)
KALITE_MODELLERI = {
    # "standart" = varsayılan (iş akışlarındaki 4B); "yuksek" = FLUX.2 klein 9B (yalnızca kişisel/ticari olmayan kullanım lisansı)
    "yuksek": {"unet": "flux-2-klein-9b-Q5_K_M.gguf", "clip": "qwen_3_8b_fp8mixed.safetensors"},
}


def kalite_uygula(wf, govde, rapor=None):
    """govde['kalite']=='yuksek' ise iş akışındaki klein yükleyicilerini 9B modele çevirir (yerinde)."""
    m = KALITE_MODELLERI.get((govde or {}).get("kalite") or VARSAYILAN_KALITE)
    if not m:
        return wf
    for d in wf.values():
        if d.get("class_type") == "UnetLoaderGGUF" and "klein" in str(d["inputs"].get("unet_name", "")):
            d["inputs"]["unet_name"] = m["unet"]
        elif d.get("class_type") == "CLIPLoader" and d["inputs"].get("type") == "flux2":
            d["inputs"]["clip_name"] = m["clip"]
    if isinstance(rapor, list):
        rapor.append("Kalite: yüksek (FLUX.2 klein 9B)")
    return wf


def kuyruga_ekle(workflow, rapor=None, meta=None):
    try:
        yanit = ma.json_al(COMFY + "/prompt", {"prompt": workflow, "client_id": CLIENT_ID})
    except urllib.error.HTTPError as e:
        raise RuntimeError("ComfyUI iş kabul etmedi: " + e.read().decode("utf-8", "replace")[:400])
    if yanit.get("node_errors"):
        raise RuntimeError("ComfyUI düğüm hatası: " + json.dumps(yanit["node_errors"])[:400])
    is_id = uuid.uuid4().hex[:12]
    with KILIT:
        ISLER[is_id] = {"pid": yanit["prompt_id"], "basla": time.time(), "rapor": rapor, "meta": meta,
                        "kilit": threading.Lock()}
    return is_id


def kutuphane_yukle(yol, ad):
    """Kütüphane görselini benzersiz adla ComfyUI'ye yükler (farklı kategorilerde aynı ad çakışmasın)."""
    hedef = YUKLEME / ("lib_" + ad.replace("/", "_") + yol.suffix)
    if not hedef.exists() or hedef.stat().st_size != yol.stat().st_size:
        hedef.write_bytes(yol.read_bytes())
    return ma.yukle(hedef, COMFY)


def varlik_oku(rel):
    """varliklar/ altındaki dosyayı güvenle çöz: (bytes, content-type) ya da None."""
    kok = KT.VARLIK.resolve()
    rel = urllib.parse.unquote(rel)
    if not rel or "\x00" in rel or rel.startswith(("/", "\\")) or ":" in rel or ".." in rel.replace("\\", "/").split("/"):
        return None
    try:
        y = (kok / rel).resolve()
        y.relative_to(kok)
    except (ValueError, OSError):
        return None
    if not y.is_file():
        return None
    tip = {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}.get(
        y.suffix.lower())
    if not tip:
        return None
    return y.read_bytes(), tip


def malzeme_katmanlari(govde):
    """Çok katmanlı (katmanlar) ya da eski tek-katman gövde -> (katman listesi, rapor)."""
    ham = govde.get("katmanlar")
    if not (isinstance(ham, list) and ham):
        ham = [govde]
    genel_ek = (govde.get("ek") or "").strip()
    try:
        seed0 = int(govde.get("seed") or 0)
    except (TypeError, ValueError):
        seed0 = 0
    katmanlar, rapor = [], []
    for i, k in enumerate(ham):
        a = SimpleNamespace()
        maske_adi = None
        if k.get("maske_png"):
            maske_adi = ma.yukle(dataurl_kaydet(k["maske_png"]), COMFY)
            a = None
        else:
            secim_ayarla(a, k)
        swatch_adi = None
        ist, yol, ad = KT.bul(k.get("malzeme_id"))
        if k.get("ornek"):
            swatch_adi = ma.yukle(dataurl_kaydet(k["ornek"]), COMFY)
        elif yol:
            swatch_adi = kutuphane_yukle(yol, k["malzeme_id"])
        oturma = (k.get("oturma") or "").strip()
        ek = (k.get("prompt") or "").strip()
        if not (ist or ek or swatch_adi):
            raise ValueError(f"Katman {i + 1}: bir malzeme seçin, örnek görsel yükleyin ya da istek yazın.")
        parcalar = []
        if ist and swatch_adi and not k.get("ornek"):
            parcalar.append(f"Change the material of the selected surface in image 1 to {ist}; use the "
                            "material sample in image 2 as the exact visual reference for colour, texture "
                            "and pattern.")
        elif ist:
            parcalar.append(f"Change the material of the selected surface to {ist}.")
        elif swatch_adi:
            parcalar.append("Replace the material of the selected surface in image 1 with the material "
                            "shown in image 2.")
        if oturma:
            parcalar.append(f"Installation details: {oturma}.")
        if ek:
            parcalar.append(ek)
        if genel_ek:
            parcalar.append(genel_ek)
        parcalar.append("Keep geometry, lighting, shadows, perspective and every other object unchanged.")
        katmanlar.append({"a": a, "maske_adi": maske_adi, "prompt": " ".join(parcalar),
                          "swatch_adi": swatch_adi, "seed": seed0 + i})
        rapor.append(f"Katman {i + 1}: {ad or 'özel istek'}"
                     + (" (örnek görsel referans)" if swatch_adi else "")
                     + (" — elle düzeltilmiş maske" if maske_adi else ""))
    return katmanlar, rapor


def araclar_modulu():
    import importlib
    import araclar_wf
    return importlib.reload(araclar_wf)


def diger_arac(arac, govde):
    """Sihirli, sahne, stil, kamera, yazi, buyut -> araclar_wf.workflow."""
    gorsel_adi = ornek_adi = None
    kaynak_yol = None
    if arac != "yazi":
        kaynak_yol = dataurl_kaydet(govde.get("gorsel"))
        gorsel_adi = ma.yukle(kaynak_yol, COMFY)
    elif not ((govde.get("prompt") or "").strip() or isinstance(govde.get("detay"), dict)):
        raise ValueError("Üretmek istediğiniz sahneyi yazın ya da yapı seçeneklerini doldurun.")
    if arac == "mobilya":
        if govde.get("maske_png"):
            govde = dict(govde, _maske_adi=ma.yukle(dataurl_kaydet(govde["maske_png"]), COMFY))
        if govde.get("ornek"):
            ham_yol = dataurl_kaydet(govde["ornek"])
            try:
                import ref_temizle
                temiz_yol, not_ = ref_temizle.temizle(ham_yol)
            except Exception as e:  # noqa: BLE001
                temiz_yol, not_ = ham_yol, ""
                print("ref_temizle hatası:", e, flush=True)
            ornek_adi = ma.yukle(temiz_yol, COMFY)
            if not_:
                govde = dict(govde, _ref_not="Ürün fotoğrafı: " + not_)
        elif (govde.get("islem") or "ekle") != "kaldir":
            _t, yol, _ad = KT.mobilya_bul(govde.get("mobilya_id"))
            if yol:
                ornek_adi = kutuphane_yukle(yol, "mobilya_" + govde["mobilya_id"])
    elif arac == "sahne":
        kaynak = govde.get("arka_plan_ornek") or govde.get("ornek")
        if kaynak:
            ornek_adi = ma.yukle(dataurl_kaydet(kaynak), COMFY)
    elif govde.get("ornek"):
        ornek_adi = ma.yukle(dataurl_kaydet(govde["ornek"]), COMFY)
    elif arac == "stil":
        _ist, yol, _ad = KT.stil_bul(govde.get("stil_id"))
        if yol:
            ornek_adi = kutuphane_yukle(yol, "stil_" + govde["stil_id"])
        elif not _ist:
            raise ValueError("Stil transferi için bir stil seçin ya da referans görsel yükleyin.")
    if arac == "kamera" and not isinstance(govde.get("bolge"), dict):
        govde = dict(govde, bolge=None)
    wf, rapor = araclar_modulu().workflow(arac, govde, gorsel_adi, ornek_adi)
    if govde.get("_ref_not"):
        rapor = [govde["_ref_not"]] + list(rapor or [])
    return kuyruga_ekle(kalite_uygula(wf, govde, rapor), rapor, meta_olustur(arac, govde, kaynak_yol))


def meta_olustur(arac, govde, kaynak_yol):
    return {"proje": (govde.get("proje") or RL.GENEL), "arac": arac, "kaynak": kaynak_yol,
            "parametre": ozet_parametre(govde)}


def gorsel_url(img):
    q = urllib.parse.urlencode({"subfolder": img.get("subfolder", ""), "type": img.get("type", "output")})
    return f"/api/gorsel/{urllib.parse.quote(img['filename'])}?{q}"


def kutuphaneye_kaydet(kayit, sonuc_img, sure):
    """Bitmiş işin sonucunu kalıcı kütüphaneye BİR KEZ kaydeder (iş başına kilitli, idempotent). -> render_id | None"""
    with kayit["kilit"]:
        if "render_id" in kayit:
            return kayit["render_id"]
        meta = kayit.get("meta")
        if not meta or not sonuc_img:
            kayit["render_id"] = None
            return None
        if kayit.get("kayit_deneme", 0) >= 3:
            kayit["render_id"] = None
            return None
        kayit["kayit_deneme"] = kayit.get("kayit_deneme", 0) + 1
        try:
            q = urllib.parse.urlencode({"filename": sonuc_img["filename"],
                                        "subfolder": sonuc_img.get("subfolder", ""),
                                        "type": sonuc_img.get("type", "output")})
            with urllib.request.urlopen(f"{COMFY}/view?{q}", timeout=60) as r:
                ham = r.read()
            kay = RL.kaydet(meta.get("proje"), meta.get("arac"), ham, meta.get("kaynak"), kayit.get("rapor"),
                            meta.get("parametre"), sure)
            kayit["render_id"] = kay["id"]
            kayit["render_proje"] = kay["proje"]
        except Exception as e:  # noqa: BLE001
            print("Kütüphaneye kaydetme hatası:", e, flush=True)
            return None  # sonraki durum çağrısında yeniden denenir (en çok 3 kez)
        return kayit["render_id"]


def durum(is_id):
    with KILIT:
        kayit = ISLER.get(is_id)
    if not kayit:
        return 404, {"hata": "İş bulunamadı."}
    sure = round(time.time() - kayit["basla"], 1)
    pid = kayit["pid"]
    gecmis = ma.json_al(f"{COMFY}/history/{pid}").get(pid)
    if gecmis:
        st = gecmis.get("status", {})
        if st.get("status_str") == "error":
            mesaj = "İşlem başarısız oldu."
            for m in st.get("messages", []):
                if m and m[0] == "execution_error":
                    mesaj = m[1].get("exception_message", mesaj).strip()
            return 200, {"durum": "hata", "sure": sure, "hata": mesaj, "maske_url": None, "sonuc_url": None,
                                  "render_id": None}
        if st.get("completed", True):
            if kayit.get("furnea"):
                if "sure_son" not in kayit:
                    kayit["sure_son"] = sure
                return 200, FU.durum_bitti(kayit, gecmis, kayit["sure_son"], RL, COMFY)
            maske = sonuc = sonuc_img = None
            for cikti in gecmis.get("outputs", {}).values():
                for img in cikti.get("images", []):
                    if img.get("type") != "output":
                        continue
                    if img["filename"].startswith("maske"):
                        maske = gorsel_url(img)
                    elif img["filename"].startswith(("malzeme_atama", "sonuc")):
                        sonuc = gorsel_url(img)
                        sonuc_img = img
            if "sure_son" not in kayit:
                kayit["sure_son"] = sure
            rid = kutuphaneye_kaydet(kayit, sonuc_img, kayit["sure_son"])
            return 200, {"durum": "bitti", "sure": kayit["sure_son"], "hata": None,
                         "maske_url": maske, "sonuc_url": sonuc, "rapor": kayit.get("rapor"),
                         "render_id": rid, "proje": kayit.get("render_proje")}
    kuyruk = ma.json_al(COMFY + "/queue")
    calisan = any(len(x) > 1 and x[1] == pid for x in kuyruk.get("queue_running", []))
    return 200, {"durum": "calisiyor" if calisan else "kuyrukta", "sure": sure,
                 "hata": None, "maske_url": None, "sonuc_url": None, "render_id": None}


def comfy_acik():
    return CY.acik(3)


# --------------------------------------------------------------------- HTTP
class Isleyici(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # sessiz
        pass

    def _json(self, kod, veri):
        govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)

    def _govde(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n).decode("utf-8") or "{}")

    def do_GET(self):
        yol = urllib.parse.urlparse(self.path)
        try:
            r = FU.rota("GET", yol.path, None)
            if r:
                return self._json(*r)
            fd = FU.dosya(yol.path)
            if fd:
                self.send_response(200)
                self.send_header("Content-Type", fd[1])
                self.send_header("Content-Length", str(len(fd[0])))
                self.end_headers()
                self.wfile.write(fd[0])
                return
            if yol.path in ("/", "/index.html"):
                html = (KLASOR / "index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(html)
            elif yol.path == "/api/bilgi":
                try:
                    oneriler = getattr(araclar_modulu(), "ONERI_PROMPTLAR", [])
                except Exception:  # noqa: BLE001
                    oneriler = []
                _cd = CY.durum()
                self._json(200, {"comfy": _cd["durum"] == "acik", "comfy_durum": _cd, "oneriler": oneriler,
                                 "malzemeler": KT.v2_malzemeler(),
                                 "kutuphane": KT.kutuphane_gorunumu(),
                                 "secenekler": {**SC.genel_gorunum(), **FU.bilgi_ek()}})
            elif yol.path.startswith("/api/varlik/"):
                s = varlik_oku(yol.path[len("/api/varlik/"):])
                if not s:
                    self._json(404, {"hata": "Varlık bulunamadı."})
                else:
                    self.send_response(200)
                    self.send_header("Content-Type", s[1])
                    self.send_header("Content-Length", str(len(s[0])))
                    self.send_header("Cache-Control", "public, max-age=300")
                    self.end_headers()
                    self.wfile.write(s[0])
            elif yol.path == "/api/projeler":
                self._json(200, RL.projeler())
            elif yol.path == "/api/renderlar":
                q = urllib.parse.parse_qs(yol.query)
                self._json(200, RL.listele((q.get("proje") or [""])[0] or None, (q.get("arac") or [""])[0] or None,
                                           (q.get("sayfa") or ["1"])[0]))
            elif yol.path.startswith("/api/kutuphane_dosya/"):
                s = RL.dosya_oku(yol.path[len("/api/kutuphane_dosya/"):])
                if not s:
                    self._json(404, {"hata": "Dosya bulunamadı."})
                else:
                    self.send_response(200)
                    self.send_header("Content-Type", s[1])
                    self.send_header("Content-Length", str(len(s[0])))
                    self.send_header("Cache-Control", "public, max-age=3600")
                    self.end_headers()
                    self.wfile.write(s[0])
            elif yol.path.startswith("/api/durum/"):
                kod, veri = durum(yol.path.rsplit("/", 1)[-1])
                self._json(kod, veri)
            elif yol.path.startswith("/api/gorsel/"):
                ad = urllib.parse.unquote(yol.path[len("/api/gorsel/"):])
                q = urllib.parse.parse_qs(yol.query)
                params = urllib.parse.urlencode({"filename": ad, "subfolder": q.get("subfolder", [""])[0],
                                                 "type": q.get("type", ["output"])[0]})
                with urllib.request.urlopen(f"{COMFY}/view?{params}", timeout=60) as r:
                    veri = r.read()
                    tip = r.headers.get("Content-Type", "image/png")
                self.send_response(200)
                self.send_header("Content-Type", tip)
                self.send_header("Content-Length", str(len(veri)))
                self.end_headers()
                self.wfile.write(veri)
            else:
                self._json(404, {"hata": "Bulunamadı."})
        except urllib.error.URLError:
            self._json(502, {"hata": "ComfyUI'ye ulaşılamadı. ComfyUI çalışıyor mu?"})
        except Exception as e:  # noqa: BLE001
            self._json(500, {"hata": str(e)})

    def _hata_sar(self, f):
        try:
            f()
        except ValueError as e:
            self._json(400, {"hata": str(e)})
        except Exception as e:  # noqa: BLE001
            self._json(500, {"hata": str(e)})

    def do_PATCH(self):
        yol = urllib.parse.urlparse(self.path).path

        def is_():
            if yol.startswith("/api/projeler/"):
                s = RL.proje_adlandir(urllib.parse.unquote(yol.rsplit("/", 1)[-1]), self._govde().get("ad"))
                return self._json(200, {"ok": True, "proje": s}) if s else self._json(404, {"hata": "Proje bulunamadı."})
            if yol.startswith("/api/renderlar/"):
                r = RL.tasi(yol.rsplit("/", 1)[-1], self._govde().get("proje"))
                return self._json(200, {"ok": True, "render": r}) if r else self._json(404, {"hata": "Render bulunamadı."})
            if not yol.startswith("/api/kutuphane/"):
                return self._json(404, {"hata": "Bulunamadı."})
            oge = UK.guncelle(yol.rsplit("/", 1)[-1], self._govde())
            if not oge:
                return self._json(404, {"hata": "Öğe bulunamadı."})
            self._json(200, {"ok": True, "oge": oge})
        self._hata_sar(is_)

    def do_DELETE(self):
        yol = urllib.parse.urlparse(self.path).path

        def is_():
            if yol.startswith("/api/projeler/"):
                n = RL.proje_sil(urllib.parse.unquote(yol.rsplit("/", 1)[-1]))
                return self._json(200, {"ok": True, "tasinan": n}) if n is not None else self._json(404, {"hata": "Proje bulunamadı."})
            if yol.startswith("/api/renderlar/"):
                return self._json(200, {"ok": True}) if RL.sil(yol.rsplit("/", 1)[-1]) else self._json(404, {"hata": "Render bulunamadı."})
            if not yol.startswith("/api/kutuphane/"):
                return self._json(404, {"hata": "Bulunamadı."})
            if UK.sil(yol.rsplit("/", 1)[-1]):
                self._json(200, {"ok": True})
            else:
                self._json(404, {"hata": "Öğe bulunamadı."})
        self._hata_sar(is_)

    def _kutuphane_post(self, yol, govde):
        tur = govde.get("tur")
        if yol == "/api/kutuphane/url":
            ham, dosya = UK.indir(govde.get("url"))
        else:
            g = govde.get("gorsel") or ""
            if "," not in g:
                raise ValueError("Görsel verisi eksik.")
            try:
                ham, dosya = base64.b64decode(g.split(",", 1)[1], validate=False), govde.get("dosya_adi") or ""
            except Exception:  # noqa: BLE001
                raise ValueError("Görsel verisi çözülemedi.")
        oge = UK.ekle(tur, govde.get("ad"), govde.get("kategori"), ham, govde.get("aciklama") or "", dosya,
                      govde.get("fiyat"), govde.get("para"), govde.get("kod") or "")
        self._json(200, {"ok": True, "oge": oge})

    def do_POST(self):
        yol = urllib.parse.urlparse(self.path).path
        try:
            govde = self._govde()
            if yol == "/api/comfy":
                islem = govde.get("islem")
                if islem == "baslat":
                    return self._json(200, CY.baslat())
                if islem == "durdur":
                    return self._json(200, CY.durdur())
                return self._json(200, CY.durum())
            if yol in ("/api/kutuphane", "/api/kutuphane/url"):
                return self._kutuphane_post(yol, govde)
            if yol == "/api/projeler":
                return self._json(200, RL.proje_ekle(govde.get("ad")))
            if yol == "/api/analiz":
                return self._json(200, AN.analiz_dataurl(govde.get("gorsel"), YUKLEME))
            r = FU.rota("POST", yol, govde)
            if r:
                return self._json(*r)
            arac = govde.get("arac") or "malzeme"
            if yol == "/api/uret" and FU.yeni_arac(arac, govde):
                wf, rapor, sonradan = FU.uret(arac, govde, None)
                is_id = kuyruga_ekle(kalite_uygula(wf, govde, rapor), rapor, meta_olustur(arac, govde, None))
                with KILIT:
                    ISLER[is_id]["sonradan"] = sonradan
                    ISLER[is_id]["furnea"] = True
                return self._json(200, {"is_id": is_id})
            if yol == "/api/uret" and arac != "malzeme":
                self._json(200, {"is_id": diger_arac(arac, govde)})
                return
            kaynak_yol = dataurl_kaydet(govde.get("gorsel"))
            render_adi = ma.yukle(kaynak_yol, COMFY)
            if yol == "/api/maske":
                a = SimpleNamespace()
                secim_ayarla(a, govde)
                # maske önizlemesi kütüphaneye kaydedilmez (sonuç görseli üretmez); proje kabul edilir, meta yok
                self._json(200, {"is_id": kuyruga_ekle(maske_workflow(a, render_adi))})
            elif yol == "/api/uret":
                katmanlar, rapor = malzeme_katmanlari(govde)
                wf = ma.workflow_katmanli(katmanlar, render_adi, renk_esle=bool(govde.get("renk_esle", True)))
                rapor.append("Her katman kendi seçimiyle sırayla uygulandı; geometri, ışık ve kamera korundu")
                self._json(200, {"is_id": kuyruga_ekle(kalite_uygula(wf, govde, rapor), rapor, meta_olustur("malzeme", govde, kaynak_yol))})
            else:
                self._json(404, {"hata": "Bulunamadı."})
        except ValueError as e:
            self._json(400, {"hata": str(e)})
        except urllib.error.URLError:
            self._json(502, {"hata": "ComfyUI'ye ulaşılamadı. ComfyUI çalışıyor mu?"})
        except Exception as e:  # noqa: BLE001
            self._json(500, {"hata": str(e)})


if __name__ == "__main__":
    import argparse
    _ap = argparse.ArgumentParser()
    _ap.add_argument("--port", type=int, default=7860)
    _ap.add_argument("--comfy-baslatma", action="store_true")
    PORT = _ap.parse_args().port
    print(f"Yerel Render Stüdyosu: http://127.0.0.1:{PORT}", flush=True)
    if "--comfy-baslatma" not in sys.argv:
        try:
            CY.baslat()  # uygulama açılınca ComfyUI kapalıysa kendiliğinden başlat
        except Exception as e:  # noqa: BLE001
            print("ComfyUI başlatılamadı:", e, flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Isleyici).serve_forever()
