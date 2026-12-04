#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Mimari malzeme atama - ComfyUI API istemcisi (yalnizca standart kutuphane).

Akis: gorselleri yukle -> API workflow olustur -> /prompt -> /history bekle -> /view ile indir.
"""
import argparse
import json
import mimetypes
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

SUNUCU = "http://127.0.0.1:8188"
VARSAYILAN_PROMPT = (
    "Replace the material of the masked surface in image 1 with the material shown in image 2. "
    "Keep geometry, lighting, perspective and everything else unchanged."
)
VARSAYILAN_CIKTI = r"C:\AI\comfy\araclar\cikti"


# ----------------------------------------------------------------- HTTP
def yukle(yol: Path, sunucu: str) -> str:
    """POST /upload/image (multipart, type=input, overwrite=true). Sunucudaki adi dondurur."""
    sinir = "----comfy" + uuid.uuid4().hex
    ctype = mimetypes.guess_type(yol.name)[0] or "application/octet-stream"
    govde = bytearray()

    def alan(ad, deger):
        govde.extend(f"--{sinir}\r\nContent-Disposition: form-data; name=\"{ad}\"\r\n\r\n{deger}\r\n".encode())

    alan("type", "input")
    alan("overwrite", "true")
    govde.extend(
        (f"--{sinir}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{yol.name}\"\r\n"
         f"Content-Type: {ctype}\r\n\r\n").encode()
    )
    govde.extend(yol.read_bytes())
    govde.extend(f"\r\n--{sinir}--\r\n".encode())
    istek = urllib.request.Request(
        sunucu + "/upload/image", data=bytes(govde), method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={sinir}"},
    )
    with urllib.request.urlopen(istek, timeout=120) as r:
        yanit = json.loads(r.read().decode())
    ad = yanit["name"]
    if yanit.get("subfolder"):
        ad = yanit["subfolder"] + "/" + ad
    return ad


def json_al(url, veri=None, zaman=60):
    if veri is not None:
        istek = urllib.request.Request(
            url, data=json.dumps(veri).encode(), method="POST",
            headers={"Content-Type": "application/json"})
    else:
        istek = urllib.request.Request(url)
    with urllib.request.urlopen(istek, timeout=zaman) as r:
        return json.loads(r.read().decode())


# ----------------------------------------------------------------- Workflow
def noktalari_json(metin: str) -> str:
    """'x,y;x,y' -> '[{"x":x,"y":y},...]'"""
    sonuc = []
    for parca in metin.split(";"):
        parca = parca.strip()
        if not parca:
            continue
        x, y = parca.split(",")
        sonuc.append({"x": int(float(x)), "y": int(float(y))})
    if not sonuc:
        raise ValueError("bos nokta listesi: " + repr(metin))
    return json.dumps(sonuc)


def sam3_metin(metin: str, adet: int = 20) -> str:
    """SAM3 varsayılan olarak her istem için yalnızca 1 nesne döndürür.
    'duvar, zemin' gibi virgüllü istemlerin her parçasına ':N' ekler (zaten varsa dokunmaz)."""
    parcalar = []
    for p in metin.split(","):
        p = p.strip()
        if not p:
            continue
        if ":" not in p:
            p = f"{p}:{adet}"
        parcalar.append(p)
    return ", ".join(parcalar)


def workflow_olustur(a, render_adi, malzeme_adi):
    w = {}
    n = [0]

    def ekle(class_type, **inputs):
        n[0] += 1
        nid = str(n[0])
        w[nid] = {"class_type": class_type, "inputs": inputs}
        return nid

    # --- girdiler
    render = ekle("LoadImage", image=render_adi)
    swatch = ekle("LoadImage", image=malzeme_adi) if malzeme_adi else None

    # --- SAM3 maskeleme
    ckpt = ekle("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors")
    sam_in = {"model": [ckpt, 0], "image": [render, 0], "threshold": getattr(a, "esik", None) or 0.4,
              "refine_iterations": 2, "individual_masks": False}
    if a.maske_metin:
        enc = ekle("CLIPTextEncode", clip=[ckpt, 1], text=sam3_metin(a.maske_metin))
        sam_in["conditioning"] = [enc, 0]
        if getattr(a, "negatif", None):
            sam_in["negative_coords"] = noktalari_json(a.negatif)
    else:
        sam_in["positive_coords"] = noktalari_json(a.nokta)
        if a.negatif:
            sam_in["negative_coords"] = noktalari_json(a.negatif)
    sam = ekle("SAM3_Detect", **sam_in)

    m2i = ekle("MaskToImage", mask=[sam, 0])
    ekle("SaveImage", images=[m2i, 0], filename_prefix="maske")

    # --- kirp
    crop = ekle(
        "InpaintCropImproved",
        image=[render, 0], mask=[sam, 0],
        downscale_algorithm="bilinear", upscale_algorithm="bicubic",
        preresize=False, preresize_mode="ensure minimum resolution",
        preresize_min_width=1024, preresize_min_height=1024,
        preresize_max_width=16384, preresize_max_height=16384,
        mask_fill_holes=False, mask_expand_pixels=4, mask_invert=False,
        mask_blend_pixels=16, mask_hipass_filter=0.1,
        extend_for_outpainting=False,
        extend_up_factor=1.0, extend_down_factor=1.0,
        extend_left_factor=1.0, extend_right_factor=1.0,
        context_from_mask_extend_factor=1.3,
        output_resize_to_target_size=True, output_target_width=1024, output_target_height=1024,
        output_padding="32", device_mode="gpu (much faster)",
    )  # 0 stitcher, 1 cropped_image, 2 cropped_mask

    # --- duzenleme modeli
    unet = ekle("UnetLoaderGGUF", unet_name="flux-2-klein-4b-Q8_0.gguf")
    clip = ekle("CLIPLoader", clip_name="qwen_3_4b.safetensors", type="flux2", device="default")
    vae = ekle("VAELoader", vae_name="flux2-vae.safetensors")

    pos_enc = ekle("CLIPTextEncode", clip=[clip, 0], text=a.prompt)
    neg = ekle("ConditioningZeroOut", conditioning=[pos_enc, 0])
    pos_cur, neg_cur = pos_enc, neg

    # referans 1: kirpilmis render
    sc1 = ekle("ImageScaleToTotalPixels", image=[crop, 1], upscale_method="nearest-exact",
               megapixels=1.0, resolution_steps=1)
    enc1 = ekle("VAEEncode", pixels=[sc1, 0], vae=[vae, 0])
    pos_cur = ekle("ReferenceLatent", conditioning=[pos_cur, 0], latent=[enc1, 0])
    neg_cur = ekle("ReferenceLatent", conditioning=[neg_cur, 0], latent=[enc1, 0])

    # referans 2: malzeme ornegi
    if swatch:
        sc2 = ekle("ImageScaleToTotalPixels", image=[swatch, 0], upscale_method="nearest-exact",
                   megapixels=0.5, resolution_steps=1)
        enc2 = ekle("VAEEncode", pixels=[sc2, 0], vae=[vae, 0])
        pos_cur = ekle("ReferenceLatent", conditioning=[pos_cur, 0], latent=[enc2, 0])
        neg_cur = ekle("ReferenceLatent", conditioning=[neg_cur, 0], latent=[enc2, 0])

    size = ekle("GetImageSize", image=[sc1, 0])
    lat = ekle("EmptyFlux2LatentImage", width=[size, 0], height=[size, 1], batch_size=1)
    sig = ekle("Flux2Scheduler", steps=a.adim, width=[size, 0], height=[size, 1])
    samp = ekle("KSamplerSelect", sampler_name="euler")
    noise = ekle("RandomNoise", noise_seed=a.seed)
    guid = ekle("CFGGuider", model=[unet, 0], positive=[pos_cur, 0], negative=[neg_cur, 0], cfg=a.cfg)
    sca = ekle("SamplerCustomAdvanced", noise=[noise, 0], guider=[guid, 0], sampler=[samp, 0],
               sigmas=[sig, 0], latent_image=[lat, 0])
    dec = ekle("VAEDecode", samples=[sca, 0], vae=[vae, 0])
    son = dec

    # InpaintStitchImproved inpaint gorselini kirpma boyutuna kendisi olcekler,
    # bu yuzden ek ImageScale dugumu gerekmez.
    if a.renk_esle:
        cm = ekle("ColorMatch", image_ref=[crop, 1], image_target=[dec, 0],
                  method="mkl", strength=0.6)
        son = cm

    stitch = ekle("InpaintStitchImproved", stitcher=[crop, 0], inpainted_image=[son, 0])
    ekle("SaveImage", images=[stitch, 0], filename_prefix="malzeme_atama")
    return w


COMFY_INPUT = Path(r"C:\AI\comfy\ComfyUI\input")


def _karolu_swatch(ad, tekrar=2, kenar=1536):
    """Swatch'i tekrar x tekrar doseyip (ayna ile dikissiz) input klasorune yazar; yeni adi dondurur.
    Tek parca gerilen doku duvarda cok iri ve sahte gorunuyordu."""
    try:
        from PIL import Image, ImageOps
        kaynak = COMFY_INPUT / ad
        hedef = COMFY_INPUT / (Path(ad).stem + f"_plaka{tekrar}.png")
        if hedef.exists() and hedef.stat().st_mtime >= kaynak.stat().st_mtime:
            return hedef.name
        im = Image.open(kaynak).convert("RGB")
        t = kenar // tekrar
        im = ImageOps.fit(im, (t, t))
        tuval = Image.new("RGB", (t * tekrar, t * tekrar))
        for i in range(tekrar):
            for j in range(tekrar):
                tuval.paste(im, (i * t, j * t))
        tuval.save(hedef)
        return hedef.name
    except Exception:
        return ad


def workflow_katmanli(katmanlar, render_adi, renk_esle=True, adim=4, cfg=1.0, isaret=True):
    """Cok katmanli zincir (tek workflow): katman i cikisi -> katman i+1 girdisi.
    katmanlar: [{"a": SimpleNamespace(maske_metin, nokta, negatif, esik) | None,
                 "maske_adi": yuklenmis maske gorseli (beyaz=secili) | None,
                 "prompt": str, "swatch_adi": str | None, "seed": int}]
    Modeller bir kez yuklenir. Yalnizca ilk katmanin maskesi 'maske' onekiyle, nihai sonuc
    'malzeme_atama' onekiyle kaydedilir."""
    w = {}
    n = [0]

    def ekle(class_type, **inputs):
        n[0] += 1
        nid = str(n[0])
        w[nid] = {"class_type": class_type, "inputs": inputs}
        return nid

    cur = ekle("LoadImage", image=render_adi)
    ckpt = ekle("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors") \
        if any(k.get("maske_adi") is None for k in katmanlar) else None
    unet = ekle("UnetLoaderGGUF", unet_name="flux-2-klein-4b-Q8_0.gguf")
    clip = ekle("CLIPLoader", clip_name="qwen_3_4b.safetensors", type="flux2", device="default")
    vae = ekle("VAELoader", vae_name="flux2-vae.safetensors")

    for i, k in enumerate(katmanlar):
        if k.get("maske_adi"):
            mi = ekle("LoadImage", image=k["maske_adi"])
            gs = ekle("GetImageSize", image=[cur, 0])
            mr = ekle("ImageScale", image=[mi, 0], upscale_method="nearest-exact",
                      width=[gs, 0], height=[gs, 1], crop="disabled")
            maske = ekle("ImageToMask", image=[mr, 0], channel="red")
        else:
            a = k["a"]
            sam_in = {"model": [ckpt, 0], "image": [cur, 0], "threshold": getattr(a, "esik", None) or 0.4,
                      "refine_iterations": 2, "individual_masks": False}
            if a.maske_metin:
                enc = ekle("CLIPTextEncode", clip=[ckpt, 1], text=sam3_metin(a.maske_metin))
                sam_in["conditioning"] = [enc, 0]
            else:
                sam_in["positive_coords"] = noktalari_json(a.nokta)
            if getattr(a, "negatif", None):
                sam_in["negative_coords"] = noktalari_json(a.negatif)
            maske = ekle("SAM3_Detect", **sam_in)
        if i == 0:
            m2i = ekle("MaskToImage", mask=[maske, 0])
            ekle("SaveImage", images=[m2i, 0], filename_prefix="maske")
        crop = ekle(
            "InpaintCropImproved",
            image=[cur, 0], mask=[maske, 0],
            downscale_algorithm="bilinear", upscale_algorithm="bicubic",
            preresize=False, preresize_mode="ensure minimum resolution",
            preresize_min_width=1024, preresize_min_height=1024,
            preresize_max_width=16384, preresize_max_height=16384,
            mask_fill_holes=False, mask_expand_pixels=4, mask_invert=False,
            mask_blend_pixels=16, mask_hipass_filter=0.1,
            extend_for_outpainting=False,
            extend_up_factor=1.0, extend_down_factor=1.0,
            extend_left_factor=1.0, extend_right_factor=1.0,
            context_from_mask_extend_factor=1.3,
            output_resize_to_target_size=True, output_target_width=1024, output_target_height=1024,
            output_padding="32", device_mode="gpu (much faster)",
        )
        metin = k["prompt"]
        ref1 = [crop, 1]
        if isaret and k.get("swatch_adi"):
            # Doku on-yapistirma: swatch secili alana kaba yapistirilir (golgeleme korunur), model sadece
            # perspektif/isik uyumunu yapar. Yalniz metinle "selected surface" denince model alani goremiyor,
            # buyuk/karisik kirpimlarda hicbir sey degismiyordu.
            gs1 = ekle("GetImageSize", image=[crop, 1])
            swi = ekle("LoadImage", image=_karolu_swatch(k["swatch_adi"]))
            sws = ekle("ImageScale", image=[swi, 0], upscale_method="lanczos",
                       width=[gs1, 0], height=[gs1, 1], crop="center")
            golge = ekle("ImageBlend", image1=[sws, 0], image2=[crop, 1], blend_factor=0.45, blend_mode="multiply")
            ipucu = ekle("ImageCompositeMasked", destination=[crop, 1], source=[golge, 0], x=0, y=0,
                         resize_source=False, mask=[crop, 2])
            ref1 = [ipucu, 0]
            metin = ("Image 1 is a photo where a new material was roughly pasted onto one surface. Make that "
                     "surface look like a real, professionally installed finish: the pasted area must stay that "
                     "new material, matching image 2; make its pattern follow the surface perspective, scale "
                     "and edges naturally, with correct lighting, reflections and shadows. Do not revert it to "
                     "the old material. Keep everything else unchanged. "
                     + metin.replace("the selected surface", "the pasted surface"))
        pos_enc = ekle("CLIPTextEncode", clip=[clip, 0], text=metin)
        neg = ekle("ConditioningZeroOut", conditioning=[pos_enc, 0])
        pos_cur, neg_cur = pos_enc, neg
        sc1 = ekle("ImageScaleToTotalPixels", image=ref1, upscale_method="nearest-exact",
                   megapixels=1.0, resolution_steps=1)
        enc1 = ekle("VAEEncode", pixels=[sc1, 0], vae=[vae, 0])
        pos_cur = ekle("ReferenceLatent", conditioning=[pos_cur, 0], latent=[enc1, 0])
        neg_cur = ekle("ReferenceLatent", conditioning=[neg_cur, 0], latent=[enc1, 0])
        if k.get("swatch_adi"):
            sw = ekle("LoadImage", image=k["swatch_adi"])
            sc2 = ekle("ImageScaleToTotalPixels", image=[sw, 0], upscale_method="nearest-exact",
                       megapixels=0.5, resolution_steps=1)
            enc2 = ekle("VAEEncode", pixels=[sc2, 0], vae=[vae, 0])
            pos_cur = ekle("ReferenceLatent", conditioning=[pos_cur, 0], latent=[enc2, 0])
            neg_cur = ekle("ReferenceLatent", conditioning=[neg_cur, 0], latent=[enc2, 0])
        size = ekle("GetImageSize", image=[sc1, 0])
        lat = ekle("EmptyFlux2LatentImage", width=[size, 0], height=[size, 1], batch_size=1)
        sig = ekle("Flux2Scheduler", steps=adim, width=[size, 0], height=[size, 1])
        samp = ekle("KSamplerSelect", sampler_name="euler")
        noise = ekle("RandomNoise", noise_seed=int(k.get("seed") or 0))
        guid = ekle("CFGGuider", model=[unet, 0], positive=[pos_cur, 0], negative=[neg_cur, 0], cfg=cfg)
        sca = ekle("SamplerCustomAdvanced", noise=[noise, 0], guider=[guid, 0], sampler=[samp, 0],
                   sigmas=[sig, 0], latent_image=[lat, 0])
        dec = ekle("VAEDecode", samples=[sca, 0], vae=[vae, 0])
        son = dec
        if renk_esle:
            son = ekle("ColorMatch", image_ref=[crop, 1], image_target=[dec, 0], method="mkl", strength=0.6)
        cur = ekle("InpaintStitchImproved", stitcher=[crop, 0], inpainted_image=[son, 0])
    ekle("SaveImage", images=[cur, 0], filename_prefix="malzeme_atama")
    return w


# ----------------------------------------------------------------- Ana akis
def main(argv=None):
    p = argparse.ArgumentParser(description="ComfyUI ile mimari malzeme atama (SAM3 + Flux2 Klein)")
    p.add_argument("--render", required=True, help="Render gorseli yolu")
    p.add_argument("--malzeme", help="Malzeme ornegi (swatch) gorseli; yoksa sadece prompt kullanilir")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--maske-metin", dest="maske_metin", help='SAM3 metin istemi, orn. "facade wall"')
    g.add_argument("--nokta", help='Pozitif tiklama noktalari piksel: "x,y;x,y"')
    p.add_argument("--negatif", help='Negatif noktalar: "x,y;x,y" (sadece --nokta ile)')
    p.add_argument("--prompt", help="Duzenleme istemi (--malzeme yoksa malzemeyi tarif edin)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--adim", type=int, default=4)
    p.add_argument("--cfg", type=float, default=1.0)
    p.add_argument("--cikti", default=VARSAYILAN_CIKTI, help="Cikti klasoru")
    p.add_argument("--renk-esle", dest="renk_esle", action=argparse.BooleanOptionalAction
                   if hasattr(argparse, "BooleanOptionalAction") else None, default=True,
                   help="KJNodes ColorMatch (varsayilan acik; kapat: --no-renk-esle)")
    p.add_argument("--sadece-json", action="store_true", help="Sadece API workflow JSON yaz ve cik")
    p.add_argument("--sunucu", default=SUNUCU)
    p.add_argument("--zaman-asimi", type=int, default=900)
    a = p.parse_args(argv)

    if a.negatif and not a.nokta:
        p.error("--negatif sadece --nokta ile kullanilabilir")
    if a.prompt is None:
        if not a.malzeme:
            p.error("--malzeme yoksa --prompt ile malzemeyi tarif etmelisiniz (orn. 'red brick')")
        a.prompt = VARSAYILAN_PROMPT

    render = Path(a.render)
    malzeme = Path(a.malzeme) if a.malzeme else None
    for f in (render, malzeme):
        if f and not f.is_file():
            p.error(f"dosya yok: {f}")
    cikti = Path(a.cikti)
    cikti.mkdir(parents=True, exist_ok=True)

    if a.sadece_json:
        w = workflow_olustur(a, render.name, malzeme.name if malzeme else None)
        yol = cikti / "malzeme_atama_workflow.json"
        yol.write_text(json.dumps(w, indent=2, ensure_ascii=False), encoding="utf-8")
        print("JSON yazildi:", yol)
        return 0

    sunucu = a.sunucu.rstrip("/")
    print("Gorseller yukleniyor...")
    render_adi = yukle(render, sunucu)
    malzeme_adi = yukle(malzeme, sunucu) if malzeme else None
    w = workflow_olustur(a, render_adi, malzeme_adi)

    client_id = uuid.uuid4().hex
    try:
        yanit = json_al(sunucu + "/prompt", {"prompt": w, "client_id": client_id})
    except urllib.error.HTTPError as e:
        print("HATA /prompt:", e.code, e.read().decode(errors="replace"), file=sys.stderr)
        return 2
    pid = yanit["prompt_id"]
    print("Is kuyruga alindi:", pid)

    t0 = time.time()
    kayit = None
    while time.time() - t0 < a.zaman_asimi:
        try:
            h = json_al(f"{sunucu}/history/{pid}")
        except urllib.error.URLError:
            h = {}
        if pid in h:
            durum = h[pid].get("status", {})
            if durum.get("completed") or h[pid].get("outputs") or durum.get("status_str") == "error":
                kayit = h[pid]
                break
        print(f"  bekleniyor... {int(time.time() - t0)} sn", flush=True)
        time.sleep(3)
    if kayit is None:
        print("HATA: zaman asimi", file=sys.stderr)
        return 3
    if kayit.get("status", {}).get("status_str") == "error":
        print("HATA: is basarisiz:", json.dumps(kayit["status"].get("messages", [])[-2:])[:2000],
              file=sys.stderr)
        return 4

    kaydedilen = []
    for nid, cikis in kayit.get("outputs", {}).items():
        for im in cikis.get("images", []):
            if im.get("type") != "output":
                continue
            q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im.get("subfolder", ""),
                                        "type": "output"})
            with urllib.request.urlopen(f"{sunucu}/view?{q}", timeout=120) as r:
                veri = r.read()
            hedef = cikti / im["filename"]
            hedef.write_bytes(veri)
            kaydedilen.append(hedef)
            print("Kaydedildi:", hedef)
    (cikti / f"workflow_{pid}.json").write_text(json.dumps(w, indent=2), encoding="utf-8")
    if not kaydedilen:
        print("Uyari: cikti gorseli bulunamadi", file=sys.stderr)
        return 5
    return 0


if __name__ == "__main__":
    sys.exit(main())
