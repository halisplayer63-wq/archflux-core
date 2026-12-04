# -*- coding: utf-8 -*-
"""Yerel Render Stüdyosu - otomatik görsel analizi (SAM3 ile, VLM yok). Sözleşme v4 / A.

analiz(yol) -> {baglam, tip, kaynak_turu, guven, ayrinti}
Tek bir ComfyUI işinde birkaç SAM3_Detect metin istemi çalıştırılır; maskeler PreviewImage (temp) ile
alınır, kapsama oranları PIL ile hesaplanır, kurallarla karar verilir. Sonuç görsel hash'ine göre önbelleklenir.
"""
import hashlib
import io
import json
import threading
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

import malzeme_atama as ma

COMFY = "http://127.0.0.1:8188"
SAM_CKPT = "sam3.1_multiplex_fp16.safetensors"
ANALIZ_MP = 0.5          # SAM'e giden görüntü boyutu (megapiksel)
ESIK = 0.6
GURULTU_UST = 0.93
REFINE = 0
ADET = 20            # her istem için ":N" (0/None: ekleme)

# anahtar -> SAM3 metin istemi
ISTEMLER = {
    "sky": "sky",
    "facade": "building facade",
    "ceiling": "ceiling",
    "bed": "bed",
    "counter": "kitchen counter",
    "cabinet": "kitchen cabinet",
    "bathtub": "bathtub",
    "toilet": "toilet",
    "sink": "sink",
    "sofa": "sofa",
    "dining": "dining table",
    "desk": "office desk",
    "shelves": "shop shelves",
    "pool": "swimming pool",
    "tree": "tree",
    "window": "window",
    "lawn": "grass lawn",
    "road": "road",
    "reception": "reception desk",
}

TIP_AD = {
    "site": "Site", "villa": "Villa", "apartman": "Apartman", "ticari_bina": "Ticari bina",
    "salon": "Salon", "mutfak": "Mutfak", "yatak_odasi": "Yatak odası", "banyo": "Banyo",
    "ic_mekan": "İç mekân (genel)", "restoran": "Restoran / kafe", "ofis": "Ofis", "magaza": "Mağaza",
    "lobi": "Lobi",
}

_ONBELLEK = {}
_KILIT = threading.Lock()
_CALISMA = threading.Lock()  # aynı anda tek analiz işi


# --------------------------------------------------------------------- PIL: kaynak türü
def kaynak_turu_bul(img):
    """PIL sezgisi: gri/beyaz kil model ya da siyah void -> "model"; aksi "render". (tur, ayrinti)"""
    import numpy as np
    k = img.convert("RGB")
    k.thumbnail((256, 256))
    a = np.asarray(k).astype("float32") / 255.0
    mx, mn = a.max(axis=2), a.min(axis=2)
    doygunluk = np.where(mx > 1e-3, (mx - mn) / np.maximum(mx, 1e-3), 0.0)
    ort_doy = float(doygunluk.mean())
    # doygun piksel oranı (renkli içerik)
    renkli = float((doygunluk > 0.18).mean())
    saf_siyah = float((mx < 0.04).mean())
    saf_beyaz = float((mn > 0.96).mean())
    # kil: çok az renk. Düz alan: saf siyah/beyaz payı
    model = ort_doy < 0.06 or renkli < 0.06 or (saf_siyah + saf_beyaz) > 0.30
    # gri tonlu ama gerçek fotoğraf (siyah-beyaz) nadir; render'da kontrast/detay yüksek -> yalnız ort_doy ile model say
    return ("model" if model else "render"), {
        "ort_doygunluk": round(ort_doy, 3), "renkli_oran": round(renkli, 3),
        "saf_siyah": round(saf_siyah, 3), "saf_beyaz": round(saf_beyaz, 3)}


# --------------------------------------------------------------------- ComfyUI iş
def _workflow(gorsel_adi):
    w = {"1": {"class_type": "LoadImage", "inputs": {"image": gorsel_adi}},
         "2": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": SAM_CKPT}},
         "3": {"class_type": "ImageScaleToTotalPixels",
               "inputs": {"image": ["1", 0], "upscale_method": "lanczos", "megapixels": ANALIZ_MP,
                          "resolution_steps": 1}}}
    n = 3
    cikis = {}
    for anahtar, istem in ISTEMLER.items():
        n += 1
        enc = str(n)
        w[enc] = {"class_type": "CLIPTextEncode",
                  "inputs": {"clip": ["2", 1], "text": (ma.sam3_metin(istem, ADET) if ADET else istem)}}
        n += 1
        det = str(n)
        w[det] = {"class_type": "SAM3_Detect",
                  "inputs": {"model": ["2", 0], "image": ["3", 0], "threshold": ESIK,
                             "refine_iterations": REFINE, "individual_masks": False, "conditioning": [enc, 0]}}
        n += 1
        m2i = str(n)
        w[m2i] = {"class_type": "MaskToImage", "inputs": {"mask": [det, 0]}}
        n += 1
        w[str(n)] = {"class_type": "PreviewImage", "inputs": {"images": [m2i, 0]}}
        cikis[str(n)] = anahtar
    return w, cikis


def _maskeleri_al(yukle_adi, zaman_asimi=420):
    from PIL import Image
    w, cikis = _workflow(yukle_adi)
    yanit = ma.json_al(COMFY + "/prompt", {"prompt": w, "client_id": uuid.uuid4().hex})
    if yanit.get("node_errors"):
        raise RuntimeError("Analiz düğüm hatası: " + json.dumps(yanit["node_errors"])[:300])
    pid = yanit["prompt_id"]
    bas = time.time()
    gecmis = None
    while time.time() - bas < zaman_asimi:
        g = ma.json_al(f"{COMFY}/history/{pid}").get(pid)
        if g and g.get("status", {}).get("completed", g.get("status", {}).get("status_str") == "success"):
            gecmis = g
            break
        if g and g.get("status", {}).get("status_str") == "error":
            raise RuntimeError("Analiz işi başarısız oldu.")
        time.sleep(0.4)
    if gecmis is None:
        raise RuntimeError("Analiz zaman aşımına uğradı.")
    maskeler = {}
    for nid, anahtar in cikis.items():
        imgs = gecmis.get("outputs", {}).get(nid, {}).get("images") or []
        if not imgs:
            continue
        q = urllib.parse.urlencode({"filename": imgs[0]["filename"], "subfolder": imgs[0].get("subfolder", ""),
                                    "type": imgs[0].get("type", "temp")})
        with urllib.request.urlopen(f"{COMFY}/view?{q}", timeout=30) as r:
            maskeler[anahtar] = Image.open(io.BytesIO(r.read())).convert("L")
    return maskeler


def kapsama(maske):
    """Maske görüntüsü -> {oran, ust, orta, alt} (0-1; ust/alt: görüntünün üst/alt üçte birindeki doluluk)."""
    import numpy as np
    a = np.asarray(maske) > 127
    h = a.shape[0]
    return {"oran": float(a.mean()),
            "ust": float(a[: h // 3].mean()),
            "alt": float(a[2 * h // 3:].mean())}


# --------------------------------------------------------------------- karar kuralları
# Oda tipi: ESIK=0.6'da SAM3 yalnızca güvenle bulduğu nesneleri döndürür (yok olan nesne ~0 kalır); bu yüzden
# tipi belirleyen nesnelerin kapsamı "asgari kapsam"a bölünür; en yüksek puan >= 1 ise o tip, yoksa ic_mekan.
# (anahtar listesi, asgari kapsam)
ODA_KURALLARI = {
    "yatak_odasi": (("bed",), 0.04),
    "banyo": (("toilet",), 0.005),
    "salon": (("sofa",), 0.015),
    "mutfak": (("counter", "cabinet", "sink"), 0.25),
    "restoran": (("dining",), 0.15),
    "ofis": (("desk",), 0.15),
    "magaza": (("shelves",), 0.08),
    "lobi": (("reception",), 0.3),
}


def oda_puanlari(c):
    return {tip: sum(c.get(k, 0.0) for k in keys) / asgari for tip, (keys, asgari) in ODA_KURALLARI.items()}


def karar_ver(c, kaynak=None):
    """c: anahtar -> kapsama oranı (0-1). -> (baglam, tip, guven, ayrinti)."""
    g = lambda k: c.get(k, 0.0)  # noqa: E731
    puanlar = oda_puanlari(c)
    en_iyi_oda, en_iyi_puan = max(puanlar.items(), key=lambda x: x[1])
    oda_kaniti = en_iyi_puan >= 1.0
    ceil = g("ceiling")
    yesil = g("tree") + g("lawn")
    dis_puan = 0.0
    ic_puan = 0.0
    if g("sky") > 0.08 and ceil < 0.1:
        dis_puan += 2 + min(g("sky") * 6, 2)
    if g("facade") > 0.5 and ceil < 0.1:
        dis_puan += 1.5
    dis_puan += min(yesil * 5, 1.2) + min(g("pool") * 8, 1.0)
    if ceil > 0.03:
        ic_puan += 2 + min(ceil * 5, 2)
    if oda_kaniti:
        ic_puan += 3
    baglam = "dis" if dis_puan > ic_puan else "ic"
    toplam = dis_puan + ic_puan
    guven = 0.5 if toplam == 0 else 0.5 + 0.48 * min(1.0, abs(dis_puan - ic_puan) / max(toplam, 1e-6))
    if baglam == "dis":
        tip = _dis_tip(c)
    elif oda_kaniti:
        tip = en_iyi_oda
        guven = min(guven, 0.6 + 0.1 * min(en_iyi_puan, 3))
    else:
        tip = "ic_mekan"
        guven = min(guven, 0.55)
    return baglam, tip, round(guven, 2), {"dis_puan": round(dis_puan, 2), "ic_puan": round(ic_puan, 2),
                                          "oda_puanlari": {k: round(v, 2) for k, v in puanlar.items()}}


def _dis_tip(c):
    g = lambda k: c.get(k, 0.0)  # noqa: E731
    yesil = g("tree") + g("lawn")
    if g("pool") > 0.02 and yesil > 0.05:
        return "villa"
    if yesil > 0.30 and g("facade") < 0.35:
        return "site"
    if g("pool") > 0.02:
        return "villa"
    if g("window") > 0.35 and g("facade") < 0.3:
        return "ticari_bina"
    return "apartman"


# --------------------------------------------------------------------- dış API
def _hash(ham):
    return hashlib.sha1(ham).hexdigest()


def analiz_yol(yol, comfy_sunucu=COMFY):
    """Dosya yolu -> analiz sonucu (önbellekli)."""
    from PIL import Image
    yol = Path(yol)
    ham = yol.read_bytes()
    h = _hash(ham)
    with _KILIT:
        if h in _ONBELLEK:
            return dict(_ONBELLEK[h], onbellek=True)
    img = Image.open(io.BytesIO(ham))
    img.load()
    kaynak, kaynak_ayr = kaynak_turu_bul(img)
    with _CALISMA:
        with _KILIT:
            if h in _ONBELLEK:
                return dict(_ONBELLEK[h], onbellek=True)
        t0 = time.time()
        adi = ma.yukle(yol, comfy_sunucu)
        maskeler = _maskeleri_al(adi)
    c = {k: kapsama(m) for k, m in maskeler.items()}
    # SAM3 bazen "bulunamadı" yerine neredeyse tüm kareyi dolduran sahte maske döndürür (rastgele, istem başına):
    # %93 üzeri kapsama gürültü sayılır ve 0'a çekilir.
    gurultu = sorted(k for k, v in c.items() if v["oran"] > GURULTU_UST)
    oran = {k: (0.0 if k in gurultu else v["oran"]) for k, v in c.items()}
    baglam, tip, guven, neden = karar_ver(oran, kaynak)
    sonuc = {"baglam": baglam, "tip": tip, "tip_ad": TIP_AD.get(tip, tip), "kaynak_turu": kaynak, "guven": guven,
             "ayrinti": {"kapsama": {k: round(v, 3) for k, v in oran.items()}, "kaynak": kaynak_ayr,
                         "puan": neden, "gurultu": gurultu, "sure": round(time.time() - t0, 1)}}
    with _KILIT:
        _ONBELLEK[h] = sonuc
    return dict(sonuc, onbellek=False)


def analiz_dataurl(dataurl, yukleme_klasoru):
    import base64
    if not dataurl or "," not in dataurl:
        raise ValueError("Görsel verisi eksik.")
    bas, veri = dataurl.split(",", 1)
    ham = base64.b64decode(veri)
    uz = ".webp" if "webp" in bas else (".jpg" if "jpeg" in bas or "jpg" in bas else ".png")
    yol = Path(yukleme_klasoru) / ("an_" + _hash(ham)[:16] + uz)
    if not yol.exists():
        yol.write_bytes(ham)
    return analiz_yol(yol)
