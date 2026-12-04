# -*- coding: utf-8 -*-
"""Furnea sözleşmesi (F1) workflow üreticileri.

Genel arayüz:
    workflow(arac, p, gorseller) -> (wf, rapor)
    kur(arac, p, gorseller)      -> (wf, rapor, sonradan_islem | None)   # sunucu bunu kullanır
    hazirla(arac, govde, yukle)  -> gorseller sözlüğü (yukle: dataURL|lib_id -> ComfyUI input adı)

Araçlar: urun_foto, kumas, cila, coklu_aci, urun_duzenle, oda_tasarla, tasarim, mimari, yazi (referanslı).
Model: FLUX.2 klein 4B GGUF (düzenleme grafiği), en çok 4 ReferenceLatent (fazlası PIL kolajı).
Çıktı önekleri: 'sonuc_<arac>[_NN]'; birden çok SaveImage varsa sunucu 'sonuc*' dosyalarını ada göre sıralar.
"""
import hashlib
import json
import math
import os
import random
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import malzeme_atama as ma  # noqa: E402
import furnea_secenekler as FS  # noqa: E402
import ral as RALM  # noqa: E402

COMFY = "http://127.0.0.1:8188"
COMFY_INPUT = Path(r"C:\AI\comfy\ComfyUI\input")
TMP = HERE / "_furnea_tmp"
TMP.mkdir(exist_ok=True)
SAHNE_KOK = HERE / "varliklar" / "sahneler"
FONT_KALIN = r"C:\Windows\Fonts\arialbd.ttf"
FONT = r"C:\Windows\Fonts\arial.ttf"

UNET = "flux-2-klein-4b-Q8_0.gguf"
CLIP = "qwen_3_4b.safetensors"
VAE = "flux2-vae.safetensors"

KORU = ("Preserve the exact design, shape, proportions, colour, material and texture of the product; do not "
        "redesign it or add parts. Photorealistic, sharp, no text, no watermark, no logo.")
TEMIZ = " No text, no watermark, no logo, no people."

BOS_ESIK, BOS_ALAN = 236, 0.05
EN_COZ = {"1k": None, "2k": 2048, "4k": 3840}


# ------------------------------------------------------------------ genel yardımcılar
class G:
    def __init__(self, w=None):
        self.w = w if w is not None else {}
        self.n = max([int(k) for k in self.w] or [0])

    def ekle(self, class_type, **inputs):
        self.n += 1
        nid = str(self.n)
        self.w[nid] = {"class_type": class_type, "inputs": inputs}
        return nid


def _seed(p):
    s = p.get("seed")
    if s is None or s == "" or int(s) < 0:
        return random.randint(0, 2 ** 32 - 1)
    return int(s)


def _ek(p, tire=" Additional instruction: "):
    e = (p.get("ek") or "").strip()
    return (tire + e) if e else ""


def _oran(p, varsayilan):
    o = (p.get("oran") or varsayilan or "").strip()
    return o if o in FS.ORANLAR else varsayilan


def _boyut(oran, mp=1.0):
    """'4:5' -> (w, h) ~mp megapiksel, 16'nın katı. oran yok/'kaynak' -> None."""
    if not oran or oran == "kaynak" or ":" not in oran:
        return None
    a, b = oran.split(":")
    r = float(a) / float(b)
    px = mp * 1024 * 1024
    h = (px / r) ** 0.5
    w = h * r
    return int(round(w / 16.0)) * 16, int(round(h / 16.0)) * 16


def _coz(p):
    c = (p.get("cozunurluk") or "2k").lower()
    return c if c in EN_COZ else "2k"


def _giris_yolu(ad):
    return COMFY_INPUT / ad


def _yukle_pil(im, ad_taban):
    """PIL görselini TMP'ye yazıp ComfyUI input'una yükler -> input adı."""
    ham = im.tobytes()
    ad = f"fx_{ad_taban}_{hashlib.sha1(ham[:200000] + str(im.size).encode()).hexdigest()[:10]}.png"
    yol = TMP / ad
    im.save(yol)
    return ma.yukle(yol, COMFY)


def _pil_ac(ad):
    from PIL import Image, ImageOps
    im = Image.open(_giris_yolu(ad))
    im.load()
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        z = Image.new("RGB", im.size, "white")
        z.paste(im, mask=im.split()[-1])
        return z
    return im.convert("RGB")


def _temiz_urun(ad):
    """Ürün/mobilya referansını ref_temizle ile temizler (şeffaf/dama/düz zemin -> beyaz, nesneye kırp)."""
    try:
        import ref_temizle
        yeni, not_ = ref_temizle.temizle(_giris_yolu(ad))
        if not_:
            return ma.yukle(Path(yeni), COMFY), not_
    except Exception as e:  # noqa: BLE001
        print("ref_temizle hatası:", e, flush=True)
    return ad, ""


def _kolaj(adlar, etiket, kenar=1536, zemin=(255, 255, 255)):
    """Birden çok görseli beyaz zeminli ızgara kolaja birleştirir -> input adı."""
    from PIL import Image, ImageOps
    n = len(adlar)
    kol = n if n <= 3 else math.ceil(math.sqrt(n))
    satir = math.ceil(n / kol)
    kare = max(256, min(640, kenar // kol))
    tuval = Image.new("RGB", (kol * kare, satir * kare), zemin)
    for i, ad in enumerate(adlar):
        im = _pil_ac(ad)
        im = ImageOps.contain(im, (kare - 24, kare - 24), Image.LANCZOS)
        x = (i % kol) * kare + (kare - im.width) // 2
        y = (i // kol) * kare + (kare - im.height) // 2
        tuval.paste(im, (x, y))
    return _yukle_pil(tuval, etiket + "_kolaj")


def _refler(adlar, etiket, max_ayri):
    """Görsel adları -> (ayrı ref adları, kolaj_mi). max_ayri'den çoğu tek kolaja birleşir."""
    adlar = [a for a in adlar if a]
    if len(adlar) <= max_ayri:
        return adlar, False
    return [_kolaj(adlar, etiket)], True


def _say(i0, n, kolaj):
    """İstem ifadesi: i0. görselden başlayan n ürün."""
    if kolaj:
        return f"the products shown together in the collage image {i0}"
    if n == 1:
        return f"the product in image {i0}"
    return f"the products in images {i0} to {i0 + n - 1}"


# ------------------------------------------------------------------ grafik parçaları
class Model:
    """Tek grafikte paylaşılan yükleyiciler + klein düzenleme/üretim + SeedVR2 büyütme."""

    def __init__(self, g):
        self.g = g
        self.unet = g.ekle("UnetLoaderGGUF", unet_name=UNET)
        self.clip = g.ekle("CLIPLoader", clip_name=CLIP, type="flux2", device="default")
        self.vae = g.ekle("VAELoader", vae_name=VAE)
        self._dit = self._svae = None

    def yukle_gorsel(self, ad):
        return [self.g.ekle("LoadImage", image=ad), 0]

    def uret(self, prompt, refs, seed, boyut=None, mp=1.0, ref_mps=None, adim=4, cfg=1.0):
        """refs: IMAGE referansları ([düğüm, çıkış]) ; boyut: (w,h) ya da None (ilk referanstan). -> VAEDecode id"""
        g = self.g
        pos = g.ekle("CLIPTextEncode", clip=[self.clip, 0], text=prompt)
        neg = g.ekle("ConditioningZeroOut", conditioning=[pos, 0])
        pc, nc = pos, neg
        n = len(refs)
        ref_mps = ref_mps or ([mp] + [0.8 if n <= 3 else 0.6] * max(0, n - 1))
        ilk = None
        for i, r in enumerate(refs):
            sc = g.ekle("ImageScaleToTotalPixels", image=r, upscale_method="lanczos",
                        megapixels=ref_mps[i], resolution_steps=16)
            ilk = ilk or sc
            enc = g.ekle("VAEEncode", pixels=[sc, 0], vae=[self.vae, 0])
            pc = g.ekle("ReferenceLatent", conditioning=[pc, 0], latent=[enc, 0])
            nc = g.ekle("ReferenceLatent", conditioning=[nc, 0], latent=[enc, 0])
        if boyut:
            wv, hv = boyut
            lat = g.ekle("EmptyFlux2LatentImage", width=wv, height=hv, batch_size=1)
            sig = g.ekle("Flux2Scheduler", steps=adim, width=wv, height=hv)
        else:
            if not ilk:
                raise ValueError("Referans görsel ya da oran gerekli.")
            size = g.ekle("GetImageSize", image=[ilk, 0])
            lat = g.ekle("EmptyFlux2LatentImage", width=[size, 0], height=[size, 1], batch_size=1)
            sig = g.ekle("Flux2Scheduler", steps=adim, width=[size, 0], height=[size, 1])
        samp = g.ekle("KSamplerSelect", sampler_name="euler")
        noise = g.ekle("RandomNoise", noise_seed=seed)
        guid = g.ekle("CFGGuider", model=[self.unet, 0], positive=[pc, 0], negative=[nc, 0], cfg=cfg)
        sca = g.ekle("SamplerCustomAdvanced", noise=[noise, 0], guider=[guid, 0], sampler=[samp, 0],
                     sigmas=[sig, 0], latent_image=[lat, 0])
        return g.ekle("VAEDecode", samples=[sca, 0], vae=[self.vae, 0])

    def buyut(self, img, hedef_px, seed):
        """SeedVR2 3B fp8 (buyut aracıyla aynı ayarlar). img: [düğüm, çıkış] -> [düğüm, 0]"""
        g = self.g
        if self._dit is None:
            self._dit = g.ekle("SeedVR2LoadDiTModel", model="seedvr2_ema_3b_fp8_e4m3fn.safetensors",
                               device="cuda:0", blocks_to_swap=32, swap_io_components=True,
                               offload_device="cpu", cache_model=False, attention_mode="sdpa")
            self._svae = g.ekle("SeedVR2LoadVAEModel", model="ema_vae_fp16.safetensors", device="cuda:0",
                                encode_tiled=True, encode_tile_size=1024, encode_tile_overlap=128,
                                decode_tiled=True, decode_tile_size=1024, decode_tile_overlap=128,
                                tile_debug="false", offload_device="cpu", cache_model=False)
        up = g.ekle("SeedVR2VideoUpscaler", image=img, dit=[self._dit, 0], vae=[self._svae, 0], seed=seed,
                    resolution=hedef_px, max_resolution=hedef_px, batch_size=1, uniform_batch_size=False,
                    color_correction="lab", temporal_overlap=0, prepend_frames=0, input_noise_scale=0.0,
                    latent_noise_scale=0.0, offload_device="cpu", enable_debug=False)
        return [up, 0]

    def kaydet(self, img, p, prefix, seed):
        """img: [düğüm, çıkış]. Çözünürlüğe göre SeedVR2 ekleyip SaveImage kurar."""
        hedef = EN_COZ[_coz(p)]
        son = self.buyut(img, hedef, seed) if hedef else img
        self.g.ekle("SaveImage", images=son, filename_prefix=prefix)


def _cozunurluk_rapor(p):
    c = _coz(p)
    if EN_COZ[c]:
        return f"Çözünürlük {c.upper()}: SeedVR2 ile en uzun kenar {EN_COZ[c]} px"
    return "Çözünürlük: ~1 MP (büyütme yok)"


def _oran_rapor(boyut, oran):
    if boyut:
        return f"Üretim oranı {oran} ({boyut[0]}x{boyut[1]} px, ~1 MP)"
    return "Üretim oranı: kaynak görselin oranı korundu (~1 MP)"


def _remap(v, harita):
    if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and isinstance(v[1], int):
        return [harita.get(v[0], v[0]), v[1]]
    return v


def _cse(w):
    """Aynı sınıf+girdili düğümleri tek düğümde birleştirir (yükleyiciler, tekrarlanan SAM3/kodlama)."""
    yeni, harita, goruldu = {}, {}, {}
    for nid in sorted(w, key=int):
        node = w[nid]
        inp = {k: _remap(v, harita) for k, v in node["inputs"].items()}
        if node["class_type"] in ("SaveImage", "PreviewImage"):
            yeni[nid] = {"class_type": node["class_type"], "inputs": inp}
            continue
        anahtar = json.dumps([node["class_type"], inp], sort_keys=True)
        if anahtar in goruldu:
            harita[nid] = goruldu[anahtar]
            continue
        goruldu[anahtar] = nid
        yeni[nid] = {"class_type": node["class_type"], "inputs": inp}
    return yeni


def _birlestir(graflar):
    """Birden çok workflow'u tek grafa ekler (id'ler kaydırılır)."""
    out, ofset = {}, 0
    for w in graflar:
        harita = {k: str(int(k) + ofset) for k in w}
        for k, node in w.items():
            out[harita[k]] = {"class_type": node["class_type"],
                              "inputs": {a: _remap(b, harita) for a, b in node["inputs"].items()}}
        ofset += max(int(k) for k in w)
    return out


def _zincir_bitir(w, p, yeni_prefix, seed, maske_sakla):
    """ma.workflow_katmanli grafında 'malzeme_atama' SaveImage'ını yeni önek + büyütmeyle değiştirir.
    maske_sakla False ise 'maske' SaveImage'ı da kaldırılır. Dönüş: (w, bulundu)."""
    g = G(w)
    mdl_ = Model.__new__(Model)
    mdl_.g, mdl_._dit, mdl_._svae = g, None, None
    for nid, node in list(w.items()):
        if node["class_type"] != "SaveImage":
            continue
        pre = node["inputs"].get("filename_prefix")
        if pre == "maske" and not maske_sakla:
            del w[nid]
        elif pre == "malzeme_atama":
            img = node["inputs"]["images"]
            del w[nid]
            mdl_.kaydet(img, p, yeni_prefix, seed)
    return w


# ------------------------------------------------------------------ 1) urun_foto
def _sahne_listesi(stil):
    k = SAHNE_KOK / stil
    return sorted(k.glob("*.webp"), key=lambda y: (len(y.stem), y.stem)) if k.is_dir() else []


def sahneler_gorunum():
    """{stil: [{id, url}]} (yalnızca üretilmiş sahneler)."""
    out = {}
    for s in FS.STILLER:
        liste = _sahne_listesi(s["id"])
        if liste:
            out[s["id"]] = [{"id": f"{s['id']}/{y.stem}", "url": f"/api/varlik/sahneler/{s['id']}/{y.name}"}
                            for y in liste]
    return out


def _sahne_yukle(yol):
    """Sahneyi benzersiz adla yükler (input klasöründeki 1.webp gibi dosyalar ezilmesin)."""
    hedef = TMP / f"fx_sahne_{yol.parent.name}_{yol.name}"
    if not hedef.exists() or hedef.stat().st_size != yol.stat().st_size:
        hedef.write_bytes(yol.read_bytes())
    return ma.yukle(hedef, COMFY)


def _sahne_sec(stil, sahne_id, seed):
    liste = _sahne_listesi(stil)
    if not liste:
        return None
    if sahne_id:
        ad = str(sahne_id).split("/")[-1]
        for y in liste:
            if y.stem == ad:
                return y
    return random.Random(seed).choice(liste)


def _urun_tonu(ad):
    """Ürün görselinden kaba ton sınıfı: acik_notr | koyu_notr | sicak | soguk | doygun."""
    import colorsys
    im = _pil_ac(ad)
    im.thumbnail((96, 96))
    px = [p for p in im.getdata() if not (p[0] > 235 and p[1] > 235 and p[2] > 235)]  # beyaz zemini at
    if not px:
        return "acik_notr"
    r = sum(p[0] for p in px) / len(px) / 255
    gg = sum(p[1] for p in px) / len(px) / 255
    b = sum(p[2] for p in px) / len(px) / 255
    h, s, v = colorsys.rgb_to_hsv(r, gg, b)
    if s > 0.62 and v > 0.35:
        return "doygun"
    if s < 0.18:
        return "koyu_notr" if v < 0.42 else "acik_notr"
    if h < 0.14 or h > 0.92:
        return "sicak"
    if 0.45 < h < 0.75:
        return "soguk"
    return "koyu_notr" if v < 0.4 else "acik_notr"


def _sam_urun_maske(urun_ad, metin="furniture, table, chair, sofa, lamp, product"):
    """SAM3 ile ürün maskesi (beyaz ürün/beyaz zemin renkle ayrılamaz). -> PIL 'L' maske ya da None."""
    import time, uuid, urllib.parse, urllib.request, io
    from PIL import Image
    w = {"1": {"class_type": "LoadImage", "inputs": {"image": urun_ad}},
         "2": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sam3.1_multiplex_fp16.safetensors"}},
         "3": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 1], "text": ma.sam3_metin(metin, 3)}},
         "4": {"class_type": "SAM3_Detect", "inputs": {"model": ["2", 0], "image": ["1", 0], "threshold": 0.35,
                                                       "refine_iterations": 2, "individual_masks": False,
                                                       "conditioning": ["3", 0]}},
         "5": {"class_type": "MaskToImage", "inputs": {"mask": ["4", 0]}},
         "6": {"class_type": "SaveImage", "inputs": {"images": ["5", 0], "filename_prefix": "fx_urunmaske"}}}
    try:
        y = ma.json_al(COMFY + "/prompt", {"prompt": w, "client_id": uuid.uuid4().hex})
        pid = y["prompt_id"]
        t0 = time.time()
        while time.time() - t0 < 240:
            h = ma.json_al(f"{COMFY}/history/{pid}").get(pid)
            if h and h.get("status", {}).get("completed"):
                im = h["outputs"]["6"]["images"][0]
                q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
                with urllib.request.urlopen(f"{COMFY}/view?{q}", timeout=60) as r:
                    return Image.open(io.BytesIO(r.read())).convert("L")
            if h and h.get("status", {}).get("status_str") == "error":
                return None
            time.sleep(1.5)
    except Exception as e:  # noqa: BLE001
        print("SAM3 ürün maskesi hatası:", e, flush=True)
    return None


def _on_yapistir(sahne_ad, urun_ad, boyut, konum=None):
    """Referans sahneye temizlenmiş ürünü kaba yapıştırır (yumuşak gölgeli) -> (input adı, sahne_boyut).
    boyut None ise sahnenin kendi oranı (~1 MP) korunur, aksi halde ortadan 'cover' kırpılır."""
    from PIL import Image, ImageOps, ImageFilter, ImageDraw
    import numpy as np
    sahne = _pil_ac(sahne_ad)
    if boyut is None:
        r = sahne.width / sahne.height
        h = (1024 * 1024 / r) ** 0.5
        boyut = (int(round(h * r / 16.0)) * 16, int(round(h / 16.0)) * 16)
    W, H = boyut
    sahne = ImageOps.fit(sahne, (W, H), Image.LANCZOS)
    urun = _pil_ac(urun_ad).convert("RGB")
    mk = _sam_urun_maske(urun_ad)
    alfa = None
    if mk is not None:
        mk = mk.resize(urun.size, Image.LANCZOS)
        mm = np.asarray(mk) > 127
        if 0.03 < mm.mean() < 0.97:
            alfa = Image.fromarray((mm * 255).astype("uint8"), "L").filter(ImageFilter.GaussianBlur(1.0))
    if alfa is None:
        # kenardan başlayan flood-fill ile beyaz zemini alfaya çevir
        a = np.asarray(urun).astype("int16")
        beyaz = (a.min(axis=2) > 238)
        zemin = np.zeros(beyaz.shape, bool)
        zemin[0, :] = beyaz[0, :]; zemin[-1, :] = beyaz[-1, :]; zemin[:, 0] = beyaz[:, 0]; zemin[:, -1] = beyaz[:, -1]
        for _ in range(max(urun.size)):
            yeni = zemin.copy()
            yeni[1:, :] |= zemin[:-1, :] & beyaz[1:, :]; yeni[:-1, :] |= zemin[1:, :] & beyaz[:-1, :]
            yeni[:, 1:] |= zemin[:, :-1] & beyaz[:, 1:]; yeni[:, :-1] |= zemin[:, 1:] & beyaz[:, :-1]
            if (yeni == zemin).all():
                break
            zemin = yeni
        # çerçevenin içinde kalan büyük, saf beyaz boşluklar (masa altı vb.) da zemindir
        try:
            from scipy import ndimage
            lab, n = ndimage.label(a.min(axis=2) > BOS_ESIK)
            if n:
                alanlar = ndimage.sum(np.ones_like(lab), lab, index=range(1, n + 1))
                for i, al in enumerate(alanlar, 1):
                    if al > BOS_ALAN * lab.size:
                        zemin |= (lab == i)
        except Exception:  # noqa: BLE001
            pass
        alfa = Image.fromarray(((~zemin) * 255).astype("uint8"), "L").filter(ImageFilter.GaussianBlur(1.2))
    urun = urun.convert("RGBA"); urun.putalpha(alfa)
    bb = alfa.point(lambda v: 255 if v > 128 else 0).getbbox()
    if bb:
        urun = urun.crop(bb)
    cx, taban = (konum or (0.5, 0.90))
    hedef_w = 0.28 * W
    hedef_h = 0.32 * H
    oran = min(hedef_w / urun.width, hedef_h / urun.height)
    urun = urun.resize((max(8, int(urun.width * oran)), max(8, int(urun.height * oran))), Image.LANCZOS)
    x = int(cx * W - urun.width / 2)
    y = int(taban * H - urun.height)
    gol = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(gol)
    gw, gh = urun.width, max(10, int(urun.height * 0.10))
    d.ellipse((x - gw * 0.04, y + urun.height - gh * 0.55, x + gw * 1.04, y + urun.height + gh * 0.75), fill=150)
    gol = gol.filter(ImageFilter.GaussianBlur(max(6, gh * 0.5)))
    kara = Image.new("RGB", (W, H), (20, 18, 16))
    sahne = Image.composite(kara, sahne, gol)
    sahne = sahne.convert("RGBA")
    sahne.alpha_composite(urun, (x, y))
    return _yukle_pil(sahne.convert("RGB"), "onyap"), (W, H)


_TEK = {
    "eticaret": ("Professional e-commerce product photograph of {u}. {zemin} soft diffused studio lighting, a "
                 "soft natural contact shadow under the product, the whole product centered and fully in frame "
                 "with comfortable margins, true-to-life colours, crisp focus. " + KORU),
    "detay": ("Extreme close-up macro detail photograph of {u}: fill the frame with one small part of it to show "
              "the fabric weave or material grain, stitching, seams, edges and finish in fine realistic detail. "
              "Shallow depth of field, soft raking side light, the same colours and materials as the original "
              "product." + TEMIZ),
    "sunum": ("Premium editorial hero image of {u} as the single hero of the frame: dramatic directional light "
              "with soft falloff, rich deep shadows, a refined minimal set with a subtle textured backdrop, "
              "magazine-campaign composition, cinematic colour grading, the product fully visible. " + KORU),
    "lifestyle": ("Lifestyle photograph of {u} placed naturally in a lived-in, beautifully styled interior whose "
                  "colour palette harmonises with the product's own colours and materials: a complementary rug, "
                  "plants, books, soft textiles and warm natural window light. Realistic scale, the product "
                  "resting on the floor with contact shadows, shallow depth of field. " + KORU),
    "poster": ("Advertising poster background: {u} presented as the hero on a clean, elegant minimal set with a "
               "soft gradient backdrop and premium lighting, the product in the lower-middle of the frame, with "
               "large clean empty negative space in the upper third and a little at the bottom reserved for "
               "typography. " + KORU),
}
_TEK_AD = {"eticaret": "E-ticaret", "detay": "Yakın Detay", "sunum": "Sunum", "lifestyle": "Lifestyle",
           "poster": "Poster"}


def _stil_sahne_istem(stil, sahne_ref_no, urun_ifade, sahne_var):
    ad = stil["ad"]
    if sahne_var:
        return (f"Image {sahne_ref_no} is an empty interior room in {ad} style. Place {urun_ifade} into this "
                "room as a professional catalog photograph: the product at true real-world scale, standing "
                "naturally on the floor with soft contact shadows, positioned where it makes sense in the "
                "composition, lit consistently with the room's light direction and colour temperature. Keep the "
                "room, its architecture, walls, windows, floor and decor as in the room image and add nothing "
                "except the product; re-frame the view naturally for the new image format. " + KORU)
    return (f"Professional catalog photograph of {urun_ifade} in a beautiful {ad} style room. "
            f"{stil['istem']} The product at true real-world scale, standing naturally on the floor with soft "
            "contact shadows, lit by natural light, shallow depth of field. " + KORU)


def _urun_foto(p, gr, g, m):
    mod = (p.get("mod") or "sahne_tasarla").strip()
    urunler = [a for a in (gr.get("urun") or []) if a]
    if not urunler:
        raise ValueError("En az 1 ürün görseli gerekli.")
    if len(urunler) > 7:
        raise ValueError("En fazla 7 ürün görseli eklenebilir.")
    oran = _oran(p, "4:5")
    seed = _seed(p)
    boyut = _boyut(oran)
    rapor, sd = [], None
    ek = _ek(p)
    prefix = "sonuc_urun_foto"

    def urun_refs(max_ayri, i0):
        ad, kolaj = _refler(urunler, "urun", max_ayri)
        nodes = [m.yukle_gorsel(a) for a in ad]
        return nodes, _say(i0, len(ad), kolaj), kolaj

    if mod in ("sahne_tasarla", "oto_katalog"):
        stil_id = p.get("stil")
        if mod == "oto_katalog":
            ton = _urun_tonu(urunler[0])
            stil_id = random.Random(seed).choice(FS.OTO_STIL[ton])
            rapor.append(f"Oto katalog: ürün tonu '{ton}' algılandı, '{FS.STIL_ID[stil_id]['ad']}' stili seçildi")
        stil = FS.stil_bul(stil_id)
        if not stil:
            raise ValueError("Geçerli bir stil seçin.")
        sahne = _sahne_sec(stil["id"], p.get("sahne_id"), seed)
        if sahne:
            sref = m.yukle_gorsel(_sahne_yukle(sahne))
            nodes, ifade, kolaj = urun_refs(3, 2)
            refs = [sref] + nodes
            rapor.append(f"Sahne: {stil['ad']} / {sahne.stem} (yerel kütüphane, boş oda)")
        else:
            nodes, ifade, kolaj = urun_refs(4, 1)
            refs = nodes
            rapor.append(f"Not: '{stil['ad']}' için yerel boş sahne henüz üretilmemiş; oda yazıdan kuruldu")
        prompt = _stil_sahne_istem(stil, 1, ifade, bool(sahne)) + ek
        rapor.append(f"{len(urunler)} ürün" + (" (4'ten fazlası kolaja birleştirildi)" if kolaj else ""))
        dec = m.uret(prompt, refs, seed, boyut=boyut)
        m.kaydet([dec, 0], p, prefix, seed)
    elif mod == "referans":
        if not (p.get("ek") or "").strip():
            raise ValueError("Referansla oluştur için istek metni (ek) zorunludur.")
        if not gr.get("referans"):
            raise ValueError("Referans görsel gerekli.")
        uyg = p.get("uygulama") or "arka_plan"
        if uyg == "stil":
            nodes, ifade, _k = urun_refs(3, 1)
            refs = nodes + [m.yukle_gorsel(gr["referans"])]
            rn = len(nodes) + 1
            prompt = (f"{ifade[0].upper() + ifade[1:]} is the hero product and must appear prominently in the "
                      f"final photograph. Image {rn} is only a style reference: create a brand-new photograph of "
                      f"a different room in the same colour palette, lighting mood, materials and decor language "
                      f"as image {rn}, with the product from image 1 placed in it at realistic scale, standing "
                      "naturally on the floor with contact shadows; do not copy the layout of the reference and "
                      "do not reproduce its furniture. " + KORU)
            rapor.append("Referansın renk, ışık ve dekor dili yeni bir sahneye uygulandı")
        else:
            # ön-yapıştırma: ürün sahneye kaba yapıştırılır, model bunu doğal fotoğrafa çevirir
            ob = boyut if (p.get("oran") or "").strip() else None
            yap, boyut = _on_yapistir(gr["referans"], urunler[0], ob, p.get("konum"))
            refs = [m.yukle_gorsel(yap)]
            if len(urunler) == 1:
                refs.append(m.yukle_gorsel(urunler[0]))
            prompt = ("Image 1 is a photograph of a room onto which a product has been roughly pasted with a "
                      "rough cut-out edge and a crude shadow. Make the pasted product look as if it was "
                      "naturally photographed in this room: blend its edges, add realistic contact shadows and "
                      "reflections on the floor, and match the room's light direction, colour temperature and "
                      "perspective. Keep the product exactly where it is, at the same size, with its identical "
                      "design, shape, colour, material and texture, fully visible and not hidden behind other "
                      "objects, and keep everything else in the room unchanged. "
                      + ("Image 2 shows the same product clean, for reference of its true details. " if len(urunler) == 1 else "")
                      + "Photorealistic, no text, no watermark, no logo.")
            rapor.append("Ürün referans sahneye ön-yapıştırıldı (yumuşak gölge), model doğal fotoğrafa çevirdi")
        prompt += ek
        dec = m.uret(prompt, refs, seed, boyut=boyut)
        m.kaydet([dec, 0], p, prefix, seed)
        if gr.get("logo"):
            sd = ("logo", gr["logo"])
            rapor.append("Logo, sonuca PIL ile sade filigran olarak eklenecek")
    elif mod in ("eticaret", "detay", "sunum", "lifestyle", "poster"):
        nodes, ifade, _k = urun_refs(4, 1)
        zemin = ("Light neutral grey seamless background," if p.get("zemin") == "gri"
                 else "Pure white seamless background,")
        prompt = _TEK[mod].format(u=ifade, zemin=zemin) + ek
        dec = m.uret(prompt, nodes, seed, boyut=boyut)
        m.kaydet([dec, 0], p, prefix, seed)
        rapor.append(f"{_TEK_AD[mod]} görseli")
        if mod == "poster":
            sd = ("poster", {"baslik": (p.get("baslik") or "").strip(), "alt_baslik": (p.get("alt_baslik") or "").strip(),
                             "logo": gr.get("logo")})
            rapor.append("Yazı ve logo modele değil, PIL ile sonradan basılır")
    elif mod == "set4":
        nodes, ifade, _k = urun_refs(4, 1)
        for i, anah in enumerate(("eticaret", "detay", "sunum", "lifestyle")):
            prompt = _TEK[anah].format(u=ifade, zemin="Pure white seamless background,") + ek
            dec = m.uret(prompt, nodes, seed + i, boyut=boyut)
            m.kaydet([dec, 0], p, f"{prefix}_{i + 1}", seed + i)
        rapor.append("4'lü set: E-ticaret + Yakın Detay + Sunum + Lifestyle (4 ayrı çıktı ve altyazılı 2x2 ızgara)")
        sd = ("set4", ["E-ticaret", "Yakın Detay", "Sunum", "Lifestyle"])
    else:
        raise ValueError(f"Bilinmeyen fotoğraf modu: {mod}")
    rapor += [_oran_rapor(boyut, oran), _cozunurluk_rapor(p)]
    return rapor, sd


# ------------------------------------------------------------------ 2) kumas
def _kumas_katman(i, sw_adi, bolge, p, seed):
    a = SimpleNamespace(maske_metin=bolge, nokta=None, negatif=None, esik=0.4)
    prompt = ("Change the upholstery fabric of the selected surface in image 1 to the fabric shown in image 2; "
              "use the fabric sample as the exact visual reference for colour, weave, texture and pattern. "
              "Keep the furniture's shape, cushions, seams, piping, legs and frame, the lighting, shadows and "
              "perspective unchanged.")
    ek = (p.get("ek") or "").strip()
    if ek:
        prompt += " " + ek
    return {"a": a, "maske_adi": None, "prompt": prompt, "swatch_adi": sw_adi, "seed": seed + i}


KUMAS_MASKE = "sofa upholstery, cushion, fabric seat"


def _kumas(p, gr):
    mob = gr.get("mobilya")
    ks = [k for k in (gr.get("kumaslar") or []) if k]
    if not mob:
        raise ValueError("Mobilya görseli gerekli.")
    if not 1 <= len(ks) <= 10:
        raise ValueError("1 ile 10 arasında kumaş örneği ekleyin.")
    sonuc = p.get("sonuc") or "ayri"
    seed = _seed(p)
    rapor = []
    bolgeler = [b.strip() for b in (p.get("bolgeler") or []) if isinstance(b, str) and b.strip()]
    if sonuc == "tek_sahne":
        if len(ks) > 1 and len(bolgeler) < len(ks):
            raise ValueError("Tek sahne için her kumaşa bir bölge adı (ör. cushions, frame) yazın.")
        katmanlar = [_kumas_katman(i, k, (bolgeler[i] if i < len(bolgeler) else KUMAS_MASKE), p, seed)
                     for i, k in enumerate(ks)]
        w = ma.workflow_katmanli(katmanlar, mob, renk_esle=True)
        w = _zincir_bitir(w, p, "sonuc_kumas", seed, True)
        rapor.append(f"Tek sahne: {len(ks)} kumaş sırayla ilgili bölgelere uygulandı (katmanlı zincir)")
    else:
        bol = bolgeler[0] if bolgeler else KUMAS_MASKE
        zincirler = []
        for i, k in enumerate(ks):
            wi = ma.workflow_katmanli([_kumas_katman(i, k, bol, p, seed)], mob, renk_esle=True)
            zincirler.append(_zincir_bitir(wi, p, f"sonuc_kumas_{i + 1:02d}", seed, i == 0))
        w = _cse(_birlestir(zincirler))
        rapor.append(f"{len(ks)} kumaş için bağımsız dallar; SAM3 maskesi ve modeller bir kez çalışır")
        if sonuc == "grid":
            rapor.append("Sonuçlar PIL ile ızgaraya birleştirilir; altına kumaş adları yazılır")
    rapor.append(f"Maske (SAM3): {bolgeler[0] if bolgeler else KUMAS_MASKE}")
    rapor.append("2x2 kaplama ön-yapıştırma kullanıldı; kavisli döşemede karo/ton ayarı gerekebilir")
    rapor.append("Not: bu araç kaynak görselin oranını korur (maskeli düzenleme); 'oran' alanı yoksayıldı")
    rapor.append(_cozunurluk_rapor(p))
    sd = ("grid", gr.get("kumas_adlari") or [f"Kumaş {i + 1}" for i in range(len(ks))]) if sonuc == "grid" else None
    return w, rapor, sd


# ------------------------------------------------------------------ 3) cila
CILA_MASKE = "furniture body, cabinet doors, drawer fronts, frame"
PARLAK = {"mat": "matte", "yari": "semi-gloss", "parlak": "high-gloss"}


def _cila(p, gr):
    mob = gr.get("mobilya")
    if not mob:
        raise ValueError("Mobilya görseli gerekli.")
    tur = p.get("tur") or "lake"
    sonuc = p.get("sonuc") or "tek"
    seed = _seed(p)
    hedef = (p.get("hedef") or "").strip() or CILA_MASKE
    ek = (p.get("ek") or "").strip()
    rapor, katmanlar, adlar = [], [], []
    korunan = ("Keep the furniture's shape, hardware, glass, metal parts and any upholstery unchanged, and keep "
               "lighting, shadows, reflections and perspective natural.")
    if tur == "ahsap":
        woods = [a for a in (gr.get("ahsap") or []) if a]
        if not woods:
            raise ValueError("En az bir ahşap kaplama seçin.")
        isimler = gr.get("ahsap_adlari") or [f"Ahşap {i + 1}" for i in range(len(woods))]
        for i, sw in enumerate(woods):
            prompt = ("Change the surfaces of the furniture in the selected region to real wood veneer: use the "
                      "wood sample in image 2 as the exact visual reference for colour, grain and finish; the "
                      "grain should run naturally along the panels. " + korunan)
            katmanlar.append({"a": SimpleNamespace(maske_metin=hedef, nokta=None, negatif=None, esik=0.4),
                              "maske_adi": None, "prompt": prompt + (" " + ek if ek else ""), "swatch_adi": sw,
                              "seed": seed + i})
            adlar.append(isimler[i] if i < len(isimler) else f"Ahşap {i + 1}")
    else:
        kodlar = [str(k) for k in (p.get("ral") or []) if k]
        if not kodlar:
            raise ValueError("En az bir RAL rengi seçin.")
        parl = PARLAK.get(p.get("parlaklik") or "mat", "matte")
        for i, kod in enumerate(kodlar):
            r = RALM.bul(kod)
            if not r:
                raise ValueError(f"Bilinmeyen RAL kodu: {kod}")
            sw = _yukle_pil(RALM.swatch_uret(kod, p.get("parlaklik") or "mat"), f"ral{r['kod']}")
            prompt = (f"Change the lacquered/painted surfaces of the furniture in the selected region to RAL "
                      f"{r['kod']} {r['en']} ({r['hex']}) {parl} lacquer; image 2 shows the exact colour and "
                      "finish. " + korunan)
            katmanlar.append({"a": SimpleNamespace(maske_metin=hedef, nokta=None, negatif=None, esik=0.4),
                              "maske_adi": None, "prompt": prompt + (" " + ek if ek else ""), "swatch_adi": sw,
                              "seed": seed + i})
            adlar.append(f"RAL {r['kod']} {r['ad']}")
    if sonuc == "ayri" and len(katmanlar) > 1:
        zincirler = []
        for i, k in enumerate(katmanlar):
            wi = ma.workflow_katmanli([k], mob, renk_esle=False)
            zincirler.append(_zincir_bitir(wi, p, f"sonuc_cila_{i + 1:02d}", seed, i == 0))
        w = _cse(_birlestir(zincirler))
        rapor.append(f"{len(katmanlar)} ayrı sonuç: " + ", ".join(adlar))
    else:
        if len(katmanlar) > 1:
            rapor.append("Tek sonuç seçildi: yalnızca ilk renk/ahşap uygulandı (hepsi için 'Ayrı sonuçlar' seçin)")
        w = ma.workflow_katmanli(katmanlar[:1], mob, renk_esle=False)
        w = _zincir_bitir(w, p, "sonuc_cila", seed, True)
        rapor.append("Uygulanan: " + adlar[0])
    rapor.append(f"Maske (SAM3): {hedef}")
    rapor.append("Not: bu araç kaynak görselin oranını korur (maskeli düzenleme); 'oran' alanı yoksayıldı")
    rapor.append(_cozunurluk_rapor(p))
    return w, rapor, None


# ------------------------------------------------------------------ 4) coklu_aci
_ACILAR = [
    ("on", "Ön", "straight-on front view at eye level, the camera facing the front of the product"),
    ("uc_ceyrek", "3/4", "three-quarter view: the camera is moved around the same object by about 35 degrees from the front and slightly raised, so the front face is still the largest face and the side appears foreshortened and narrower, exactly as a normal product catalogue three-quarter shot"),
    ("yan", "Yan", "the camera is rotated 90 degrees around the product so that it looks at the product's narrow END from the side: we see the side arm and side panel in profile, the product appears narrow and deep (its width is hidden), definitely not a front view"),
    ("arka", "Arka", "rear view, the camera directly behind the product showing its back"),
    ("ust", "Üst", "high overhead top-down view looking down at the product from above"),
    ("detay", "Detay", "close-up view of the most characteristic construction detail of the product, such as the joinery, seat texture or legs"),
]


def _coklu_aci(p, gr, g, m):
    urun = gr.get("urun")
    urun = urun[0] if isinstance(urun, list) and urun else urun
    if not urun:
        raise ValueError("Ürün görseli gerekli.")
    adet = 6 if int(p.get("adet") or 4) == 6 else 4
    seed = _seed(p)
    boyut = _boyut("1:1")
    ref = m.yukle_gorsel(urun)
    decs = {}
    # 3/4 görünüm yan görünüme dayandığı için yan görünüm önce kurulur (geometri tutarlılığı)
    sira = [a for a in _ACILAR[:adet] if a[0] != "uc_ceyrek"]
    sira += [a for a in _ACILAR[:adet] if a[0] == "uc_ceyrek"]
    for (aid, ad, tarif) in sira:
        i = [a[0] for a in _ACILAR].index(aid)
        refs = [ref]
        if aid == "uc_ceyrek" and "yan" in decs:
            refs = [ref, [decs["yan"], 0]]
            prompt = ("Image 1 shows the front of a product and image 2 shows the same product seen from its "
                      "side. Use both images to understand its true 3D shape, then photograph this exact same "
                      f"object from a {tarif}. Same single object, same identity, same proportions, same number "
                      "of seats, cushions, arms and legs; do not change it into a corner or sectional shape. "
                      "Pure white seamless studio background, soft diffused studio light, soft contact shadow, "
                      "the whole product centered in frame. No text, no watermark.")
        else:
            prompt = (f"Image 1 shows a product. Photograph the exact same product again from a different "
                      f"camera angle: {tarif}. Keep the product's identical design, colour, material, texture and "
                      "proportions in every view. Pure white seamless studio background, soft diffused studio light, "
                      "soft contact shadow, the whole product centered in frame. No text, no watermark.")
        dec = m.uret(prompt + _ek(p), refs, seed, boyut=boyut)
        decs[aid] = dec
        m.kaydet([dec, 0], p, f"sonuc_coklu_aci_{i + 1:02d}", seed)
    rapor = [f"{adet} açı: " + ", ".join(a[1] for a in _ACILAR[:adet]),
             "Oran 1:1'e sabit; ürün kimliği tutarlılığı için aynı tohum kullanıldı",
             "PIL ile " + ("3x2" if adet == 6 else "2x2") + " ızgara görseli eklenir (son çıktı)",
             _cozunurluk_rapor(p)]
    return rapor, ("izgara", [a[1] for a in _ACILAR[:adet]], 3 if adet == 6 else 2)


# ------------------------------------------------------------------ 5) urun_duzenle
def _urun_duzenle(p, gr, g, m):
    mob = gr.get("mobilya")
    if not mob:
        raise ValueError("Mobilya görseli gerekli.")
    seed = _seed(p)
    oran = _oran(p, "3:4")
    boyut = _boyut(oran)
    refs = [m.yukle_gorsel(mob)]
    rapor = []
    parts = ["Image 1 is a furniture product photograph. Edit the product as instructed while keeping it a "
             "single photorealistic product photograph."]
    if gr.get("kumas"):
        refs.append(m.yukle_gorsel(gr["kumas"]))
        parts.append("Re-upholster the product with the fabric shown in image 2, matching its colour, weave and "
                     "pattern exactly.")
        rapor.append("Kumaş referansı uygulandı")
    stil = FS.stil_bul(p.get("stil"))
    if stil:
        parts.append(f"Re-stage the product in a {stil['ad']} style setting. {stil['istem']}")
        rapor.append(f"Stil: {stil['ad']}")
    else:
        parts.append("Keep the original clean studio setting and camera angle.")
    if (p.get("ek") or "").strip():
        parts.append("Product edit: " + p["ek"].strip() + ".")
    parts.append("Keep everything not mentioned (overall design, proportions) consistent. No text, no watermark.")
    dec = m.uret(" ".join(parts), refs, seed, boyut=boyut)
    m.kaydet([dec, 0], p, "sonuc_urun_duzenle", seed)
    rapor += [_oran_rapor(boyut, oran), _cozunurluk_rapor(p)]
    return rapor, None


# ------------------------------------------------------------------ 6) oda_tasarla
def _oda_tasarla(p, gr, g, m):
    oda = gr.get("oda")
    if not oda:
        raise ValueError("Oda görseli gerekli.")
    mobs = [a for a in (gr.get("mobilyalar") or []) if a]
    if len(mobs) > 4:
        raise ValueError("En fazla 4 mobilya görseli eklenebilir.")
    seed = _seed(p)
    oran = _oran(p, "4:3")
    boyut = _boyut(oran)
    ad, kolaj = _refler(mobs, "mobilya", 2)
    refs = [m.yukle_gorsel(oda)] + [m.yukle_gorsel(a) for a in ad]
    rapor = []
    ek = (p.get("ek") or "").strip()
    if mobs:
        if kolaj:
            ifade = "the furniture pieces shown together on a white background in image 2"
        elif len(ad) == 1:
            ifade = "the furniture shown in image 2"
        else:
            ifade = "the furniture shown in images 2 and 3"
        prompt = (f"Image 1 is a room. Furnish this room with {ifade}; place exactly one of each piece shown (never duplicate a piece) on the floor at "
                  "realistic scale, with correct perspective, contact shadows and lighting matching the room, "
                  "positioned sensibly in the layout. Keep the room's architecture, walls, windows, floor and "
                  "camera view unchanged. Reproduce each furniture piece faithfully in design, colour and "
                  "material.")
        rapor.append(f"{len(mobs)} mobilya" + (" (2'den fazlası beyaz zeminli kolaja birleştirildi)" if kolaj else ""))
    else:
        prompt = ("Image 1 is a room. Furnish and decorate this room as described below with realistic, "
                  "well-proportioned furniture placed on the floor with contact shadows and correct perspective. "
                  "Keep the room's architecture, walls, windows, floor and camera view unchanged.")
        if not ek:
            prompt += " Make it a tasteful modern living space."
        rapor.append("Mobilya görseli yok: yerleşim yalnızca metin isteğine göre yapıldı")
    if ek:
        prompt += " Additional instruction: " + ek
    prompt += " Photorealistic, no text, no watermark."
    dec = m.uret(prompt, refs, seed, boyut=boyut)
    m.kaydet([dec, 0], p, "sonuc_oda_tasarla", seed)
    if p.get("onceki_render_id"):
        rapor.append("Önceki render'ın üstüne devam edildi")
    rapor += [_oran_rapor(boyut, oran), _cozunurluk_rapor(p)]
    return rapor, None


# ------------------------------------------------------------------ 7) tasarim
def _tasarim(p, gr, g, m):
    tip = p.get("tip") or "ic_mimar"
    seed = _seed(p)
    ek = (p.get("ek") or "").strip()
    gorsel = gr.get("gorsel")
    rapor = []
    if tip == "ic_mimar":
        if not gorsel:
            raise ValueError("Mekân görseli gerekli.")
        ad, ist = FS.IC_MIMAR_ID.get(p.get("tasarimci"), (None, None))
        guc = FS.guc_metin(p.get("guc"))
        prompt = ("Image 1 is a photograph of an interior space. Redesign it as a professional interior "
                  "architect. " + guc)
        if ist:
            prompt += f" Design language inspired by {ad}: {ist}."
            rapor.append(f"Tasarımcı ilhamı: {ad}")
        prompt += (" Keep the camera position and viewpoint, and keep the room's windows, doors and structural "
                   "architecture in place. Photorealistic interior photograph, no text, no watermark.")
        rapor.append(f"Güç dengesi: {int(p.get('guc') or 5)}/10 -> " + guc.split(":")[0])
        oran = _oran(p, None)
        refs = [m.yukle_gorsel(gorsel)]
    elif tip == "yeniden_yorumla":
        if not gorsel:
            raise ValueError("Ürün görseli gerekli.")
        ad, ist = FS.YENIDEN_ID.get(p.get("tasarimci"), (None, None))
        prompt = ("Image 1 is a product. Reinterpret this product as a new design: keep its typology and "
                  "function (a chair remains a chair, a lamp remains a lamp) and its approximate proportions, "
                  "but translate its form language, materials and details into a")
        if ist:
            prompt += f" design language inspired by {ad}: {ist}."
            rapor.append(f"Tasarımcı ilhamı: {ad}")
        else:
            prompt += " fresh, distinctive contemporary design language."
        prompt += (" Output a clean professional studio product photograph on a seamless light backdrop with a "
                   "soft shadow. No text, no watermark.")
        oran = _oran(p, "1:1")
        refs = [m.yukle_gorsel(gorsel)]
    elif tip == "eskiz":
        if not gorsel:
            raise ValueError("Eskiz görseli gerekli.")
        ad, ist = FS.YENIDEN_ID.get(p.get("tasarimci"), (None, None))
        ad2, ist2 = FS.IC_MIMAR_ID.get(p.get("tasarimci"), (None, None))
        prompt = ("Image 1 is a sketch or drawing. Turn it into a photorealistic, production-ready photograph "
                  "of the depicted product or space: follow the sketch's lines, proportions and composition "
                  "faithfully, and invent realistic materials, textures, colours and lighting.")
        if ist or ist2:
            prompt += f" Design language inspired by {ad or ad2}: {ist or ist2}."
            rapor.append(f"Tasarımcı ilhamı: {ad or ad2}")
        prompt += " No sketch lines or paper texture should remain. No text, no watermark."
        oran = _oran(p, None)
        refs = [m.yukle_gorsel(gorsel)]
    elif tip == "metin":
        if not ek:
            raise ValueError("Tasarım metni (brief) yazın.")
        prompt = (f"Professional studio product photograph of a newly designed piece based on this brief: {ek}. "
                  "Choose a sensible furniture/product category, a coherent form language and believable "
                  "material logic. Single product centered on a seamless light backdrop, soft shadow, "
                  "photorealistic. No text, no watermark.")
        oran = _oran(p, "1:1")
        refs = []
        ek = ""
    else:
        raise ValueError(f"Bilinmeyen tasarım tipi: {tip}")
    boyut = _boyut(oran)
    if tip != "metin" and ek:
        prompt += " Additional instruction: " + ek
    dec = m.uret(prompt, refs, seed, boyut=boyut)
    m.kaydet([dec, 0], p, "sonuc_tasarim", seed)
    rapor += [_oran_rapor(boyut, oran), _cozunurluk_rapor(p)]
    return rapor, None


# ------------------------------------------------------------------ 8) mimari
_ACI_ISTEM = {
    "kus_bakisi": ("Create a photorealistic bird's-eye-view 3D render of the fully furnished space, looking "
                   "steeply down at it with the roof removed, strictly following the walls, room layout, doors, "
                   "windows and proportions of the plan."),
    "izometrik": ("Create a photorealistic isometric 3D cutaway render of the fully furnished space, strictly "
                  "following the walls, room layout, doors, windows and proportions of the plan; "
                  "clean isometric camera, roof and front walls removed."),
    "goz_hizasi": ("Create a photorealistic eye-level interior photograph from inside the space as it would look "
                   "when built from this plan: follow the plan's room layout, openings and proportions as well "
                   "as possible."),
}


def _mimari(p, gr, g, m):
    mod = p.get("mod") or "plan_render"
    seed = _seed(p)
    rapor = []
    if mod == "plan_render":
        plan = gr.get("plan")
        if not plan:
            raise ValueError("Plan ya da kroki görseli gerekli.")
        aci = p.get("aci") or "kus_bakisi"
        if aci not in _ACI_ISTEM:
            aci = "kus_bakisi"
        oda = {i: en for i, _a, en in FS.ODA_TIPLERI}.get(p.get("oda_tipi"))
        stil = FS.stil_bul(p.get("stil"))
        prompt = "Image 1 is a 2D floor plan or sketch. " + _ACI_ISTEM[aci]
        if oda:
            prompt += f" The space is a {oda}."
        if stil:
            prompt += f" Interior style: {stil['ad']}. {stil['istem']}"
            rapor.append(f"Stil: {stil['ad']}")
        prompt += " Furnish it believably with appropriate furniture. Photorealistic, no text, no labels, no watermark."
        oran = _oran(p, "4:3")
        refs = [m.yukle_gorsel(plan)]
        rapor.append(f"Açı: {dict(FS.PLAN_ACI)[aci]}")
        if aci == "goz_hizasi":
            rapor.append("Not: göz hizası görünümü planı yalnızca yaklaşık izler; kuş bakışı ve izometrik daha sadıktır")
        else:
            rapor.append("Plan düzeni (duvarlar, kapılar, pencereler) korunmaya çalışıldı")
    elif mod == "bina_referans":
        bina, ref = gr.get("bina"), gr.get("referans")
        if not (bina and ref):
            raise ValueError("Bina görseli ve referans sahne gerekli.")
        ek = (p.get("ek") or "").strip()
        if len(ek) > 600:
            raise ValueError("Talimat en fazla 600 karakter olabilir.")
        prompt = ("Image 1 is a building design render; image 2 is a reference scene. Place the building from "
                  "image 1 into the setting of image 2: match its light direction, time of day, perspective, "
                  "ground, vegetation and surroundings, with correct scale, contact shadows and atmosphere. "
                  "Keep the building's architecture, massing, facade materials and window layout as in image 1. "
                  "Photorealistic architectural photography, no text, no watermark.")
        oran = _oran(p, "16:9")
        refs = [m.yukle_gorsel(bina), m.yukle_gorsel(ref)]
        rapor.append("Bina referans sahnenin ışığına, perspektifine ve çevresine yerleştirildi")
    else:
        raise ValueError(f"Bilinmeyen mimari mod: {mod}")
    prompt += _ek(p)
    boyut = _boyut(oran)
    dec = m.uret(prompt, refs, seed, boyut=boyut)
    m.kaydet([dec, 0], p, "sonuc_mimari", seed)
    rapor += [_oran_rapor(boyut, oran), _cozunurluk_rapor(p)]
    return rapor, None


# ------------------------------------------------------------------ 9) yazi (referanslı)
def _yazi_referansli(p, gr, g, m):
    """araclar_wf._yazi ile aynı istem ve boyut; ek olarak ilk 3 referans ayrı, 4+ tek kolaj (4. referans)."""
    import araclar_wf as AW
    g0 = AW._G()
    rapor0 = AW._yazi(dict(p), g0)
    metin = next(n["inputs"]["text"] for n in g0.w.values() if n["class_type"] == "CLIPTextEncode")
    lat = next(n["inputs"] for n in g0.w.values() if n["class_type"] == "EmptyFlux2LatentImage")
    boyut = (lat["width"], lat["height"])
    reflar = [a for a in (gr.get("referanslar") or []) if a][:10]
    if len(reflar) > 3:
        ayri = reflar[:3] + [_kolaj(reflar[3:], "yazi")]
    else:
        ayri = reflar
    prompt = ("Use the reference images as visual inspiration for style, materials, colours, composition and "
              "mood; do not copy them literally. " + metin)
    refs = [m.yukle_gorsel(a) for a in ayri]
    seed = _seed(p)
    dec = m.uret(prompt, refs, seed, boyut=boyut, ref_mps=[0.6] * len(refs))
    m.g.ekle("SaveImage", images=[dec, 0], filename_prefix="sonuc_yazi")
    rapor = list(rapor0) + [f"{len(reflar)} referans görsel kullanıldı" +
                            (" (4 ve fazlası tek kolajda 4. referans)" if len(reflar) > 3 else "")]
    return rapor, None


# ------------------------------------------------------------------ ana giriş
def kur(arac, p, gr):
    """(wf, rapor, sonradan_islem | None)"""
    p = dict(p or {})
    gr = gr or {}
    sd = None
    if arac in ("kumas", "cila"):
        w, rapor, sd = (_kumas if arac == "kumas" else _cila)(p, gr)
        w = _cse(w)
    else:
        g = G()
        m = Model(g)
        fonk = {"urun_foto": _urun_foto, "coklu_aci": _coklu_aci, "urun_duzenle": _urun_duzenle,
                "oda_tasarla": _oda_tasarla, "tasarim": _tasarim, "mimari": _mimari,
                "yazi": _yazi_referansli}.get(arac)
        if not fonk:
            raise ValueError(f"bilinmeyen arac: {arac}")
        rapor, sd = fonk(p, gr, g, m)
        w = _cse(g.w)
    return w, rapor, sonradan_olustur(arac, sd, p, gr)


def workflow(arac, p, gorseller):
    w, rapor, _sd = kur(arac, p, gorseller)
    return w, rapor


# ------------------------------------------------------------------ gövde -> gorseller
def render_yolu(rid):
    """Kütüphane render id'si -> sonuç dosyası yolu (Path) ya da None."""
    import urllib.parse
    import renderlar as RL
    r = RL.getir(rid)
    if not r or not r.get("sonuc_url"):
        return None
    rel = urllib.parse.unquote(r["sonuc_url"][len(RL.URL_ON):])
    y = (RL.KOK / rel)
    return y if y.is_file() else None


def _render_yukle(rid):
    y = render_yolu(rid)
    if not y:
        raise ValueError("Önceki render bulunamadı.")
    return ma.yukle(y, COMFY)


def hazirla(arac, govde, yukle, ad_bul=None):
    """Gövdedeki dataURL/lib_id alanlarını `yukle` ile ComfyUI input adlarına çevirir.
    ad_bul(x) -> görünen ad (kumaş/ahşap altyazıları için; isteğe bağlı)."""
    gv = govde or {}
    ad_bul = ad_bul or (lambda x: None)

    def bir(x, temiz=False):
        if not x:
            return None
        ad = yukle(x)
        return _temiz_urun(ad)[0] if temiz else ad

    def liste(xs, temiz=False):
        return [bir(x, temiz) for x in (xs or []) if x]

    gr = {}
    if arac == "urun_foto":
        gr["urun"] = liste(gv.get("urunler") or ([gv["urun"]] if gv.get("urun") else []), True)
        gr["referans"] = bir(gv.get("referans"))
        gr["logo"] = bir(gv.get("logo"))
    elif arac == "kumas":
        gr["mobilya"] = bir(gv.get("mobilya"))
        gr["kumaslar"] = liste(gv.get("kumaslar"))
        gr["kumas_adlari"] = [ad_bul(x) or (f"Kumaş {i + 1}") for i, x in enumerate(gv.get("kumaslar") or [])]
    elif arac == "cila":
        gr["mobilya"] = bir(gv.get("mobilya"))
        gr["ahsap"] = liste(gv.get("ahsap"))
        gr["ahsap_adlari"] = [ad_bul(x) or (f"Ahşap {i + 1}") for i, x in enumerate(gv.get("ahsap") or [])]
    elif arac == "coklu_aci":
        gr["urun"] = [bir(gv.get("urun"), True)]
    elif arac == "urun_duzenle":
        gr["mobilya"] = bir(gv.get("mobilya"), True)
        gr["kumas"] = bir(gv.get("kumas"))
    elif arac == "oda_tasarla":
        if gv.get("onceki_render_id"):
            gr["oda"] = _render_yukle(gv["onceki_render_id"])
        else:
            gr["oda"] = bir(gv.get("oda"))
        gr["mobilyalar"] = liste(gv.get("mobilyalar"), True)
    elif arac == "tasarim":
        gr["gorsel"] = bir(gv.get("gorsel"), gv.get("tip") == "yeniden_yorumla")
    elif arac == "mimari":
        gr["plan"] = bir(gv.get("plan"))
        gr["bina"] = bir(gv.get("bina"))
        gr["referans"] = bir(gv.get("referans"))
    elif arac == "yazi":
        gr["referanslar"] = liste(gv.get("referanslar"))
    return gr


# ------------------------------------------------------------------ sonradan işlemler (PIL)
# ComfyUI'nin yapamadığı işler: ızgara + altyazı, poster yazısı, logo filigranı.
# sonradan_olustur(arac, sd, p, gr) -> callable(cikti_yollari) -> yeni_yollar | None
# Dönen listede ızgara varsa SON eleman olur ve fonksiyonun `izgara_son` özniteliği True'dur.
import textwrap  # noqa: E402

def _font(boyut, kalin=False):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(FONT_KALIN if kalin else FONT, int(boyut))
    except OSError:
        return ImageFont.load_default()


def _yeni_yol(yol, ek):
    yol = Path(yol)
    return yol.with_name(yol.stem + ek + ".png")


def izgara(yollar, adlar, kolon, hedef, tile_uzun=1000, ek=None):
    """Görselleri kolon sayısına göre ızgaraya dizer, altına adları yazar -> hedef (Path)"""
    from PIL import Image, ImageDraw, ImageOps
    imler = [Image.open(y).convert("RGB") for y in yollar]
    tw = max(i.width for i in imler)
    th = max(i.height for i in imler)
    s = tile_uzun / max(tw, th)
    tw, th = int(tw * s), int(th * s)
    imler = [ImageOps.contain(i, (tw, th), Image.LANCZOS) for i in imler]
    bosluk, altyazi = 28, (64 if adlar else 0)
    satir = -(-len(imler) // kolon)
    W = kolon * tw + (kolon + 1) * bosluk
    H = satir * (th + altyazi) + (satir + 1) * bosluk
    tuval = Image.new("RGB", (W, H), (250, 250, 248))
    d = ImageDraw.Draw(tuval)
    f = _font(max(18, tw // 22), True)
    for k, im in enumerate(imler):
        x = bosluk + (k % kolon) * (tw + bosluk)
        y = bosluk + (k // kolon) * (th + altyazi + bosluk)
        tuval.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        if adlar and k < len(adlar):
            metin = str(adlar[k])
            bb = d.textbbox((0, 0), metin, font=f)
            while bb[2] - bb[0] > tw and f.size > 12:
                f = _font(f.size - 2, True)
                bb = d.textbbox((0, 0), metin, font=f)
            d.text((x + (tw - (bb[2] - bb[0])) // 2, y + th + (altyazi - (bb[3] - bb[1])) // 2 - 4),
                   metin, font=f, fill=(40, 40, 40))
    hedef = Path(hedef)
    tuval.save(hedef)
    return hedef


def logo_ekle(img, logo_ad_yol, oran=0.15, kenar=0.035):
    """Sağ alt köşeye sade filigran (beyaz zeminli logo şeffaflaştırılır)."""
    from PIL import Image
    lp = Path(logo_ad_yol)
    if not lp.is_file():
        lp = COMFY_INPUT / str(logo_ad_yol)
    logo = Image.open(lp).convert("RGBA")
    px = logo.load()
    # köşeler açık renkliyse (beyaz zemin) beyazı alfaya çevir
    koseler = [px[0, 0], px[logo.width - 1, 0], px[0, logo.height - 1], px[logo.width - 1, logo.height - 1]]
    if all(c[3] > 250 and min(c[:3]) > 235 for c in koseler):
        import numpy as np
        a = np.array(logo).astype("float32")
        beyazlik = a[..., :3].min(axis=2)
        alfa = np.clip((255 - beyazlik) * 3.0, 0, 255)
        a[..., 3] = np.minimum(a[..., 3], alfa)
        logo = Image.fromarray(a.astype("uint8"), "RGBA")
    w = max(48, int(img.width * oran))
    h = max(1, int(logo.height * w / logo.width))
    logo = logo.resize((w, h), Image.LANCZOS)
    r, g, b, a = logo.split()
    a = a.point(lambda v: int(v * 0.88))
    logo.putalpha(a)
    k = int(img.width * kenar)
    out = img.convert("RGBA")
    out.alpha_composite(logo, (img.width - w - k, img.height - h - k))
    return out.convert("RGB")


def _yazi_rengi(img, kutu):
    import numpy as np
    bolge = np.asarray(img.crop(kutu).convert("L"), dtype="float32")
    ort = float(bolge.mean())
    return ((255, 255, 255), (0, 0, 0, 120)) if ort < 140 else ((28, 28, 28), (255, 255, 255, 90))


def poster_yazi(img, baslik, alt_baslik):
    from PIL import Image, ImageDraw
    W, H = img.size
    kutu = (0, 0, W, int(H * 0.34))
    renk, golge = _yazi_rengi(img, kutu)
    kat = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(kat)
    y = int(H * 0.07)
    if baslik:
        fs = int(W / 11)
        while True:
            f = _font(fs, True)
            genislik_kar = max(6, int(W * 0.84 / (fs * 0.55)))
            satirlar = textwrap.wrap(baslik, width=genislik_kar) or [baslik]
            if len(satirlar) <= 3 or fs <= W // 28:
                break
            fs = int(fs * 0.85)
        for s in satirlar:
            bb = d.textbbox((0, 0), s, font=f)
            tw = bb[2] - bb[0]
            x = (W - tw) // 2
            d.text((x + 2, y + 3), s, font=f, fill=golge)
            d.text((x, y), s, font=f, fill=renk + (255,))
            y += int((bb[3] - bb[1]) * 1.35)
    if alt_baslik:
        f2 = _font(W / 26)
        for s in (textwrap.wrap(alt_baslik, width=max(10, int(W * 0.8 / (W / 26 * 0.5)))) or [alt_baslik])[:3]:
            bb = d.textbbox((0, 0), s, font=f2)
            x = (W - (bb[2] - bb[0])) // 2
            d.text((x + 1, y + 10 + 2), s, font=f2, fill=golge)
            d.text((x, y + 10), s, font=f2, fill=renk + (235,))
            y += int((bb[3] - bb[1]) * 1.5)
    return Image.alpha_composite(img.convert("RGBA"), kat).convert("RGB")


def sonradan_olustur(arac, sd, p, gr):
    if not sd:
        return None
    tur = sd[0]

    def fn(yollar):
        from PIL import Image
        yollar = [Path(y) for y in yollar]
        if tur == "logo":
            img = logo_ekle(Image.open(yollar[0]).convert("RGB"), COMFY_INPUT / sd[1])
            hedef = _yeni_yol(yollar[0], "_logo")
            img.save(hedef)
            return [hedef] + yollar[1:]
        if tur == "poster":
            ayar = sd[1]
            img = Image.open(yollar[0]).convert("RGB")
            if ayar.get("baslik") or ayar.get("alt_baslik"):
                img = poster_yazi(img, ayar.get("baslik"), ayar.get("alt_baslik"))
            if ayar.get("logo"):
                img = logo_ekle(img, COMFY_INPUT / ayar["logo"])
            hedef = _yeni_yol(yollar[0], "_poster")
            img.save(hedef)
            return [hedef] + yollar[1:]
        if tur == "grid":
            hedef = _yeni_yol(yollar[0], "_grid")
            n = len(yollar)
            izgara(yollar, sd[1], 2 if n <= 4 else 3, hedef)
            return yollar + [hedef]
        if tur == "izgara":
            hedef = _yeni_yol(yollar[0], "_izgara")
            izgara(yollar, sd[1], sd[2], hedef)
            return yollar + [hedef]
        if tur == "set4":
            hedef = _yeni_yol(yollar[0], "_set")
            izgara(yollar, sd[1], 2, hedef)
            return yollar + [hedef]
        return yollar

    fn.izgara_son = tur in ("grid", "izgara", "set4")
    return fn
