# -*- coding: utf-8 -*-
"""Malzeme swatch ve stil görsellerini yerel klein modeliyle üretir (devam edilebilir).

Kullanım (ComfyUI venv python'u; Pillow webp için):
  python varlik_uret.py                       # eksik olanları üret (süre bütçesi: 500 sn)
  python varlik_uret.py --butce 300
  python varlik_uret.py --yeniden parke/ceviz,stil/klasik --seed 7   # belirli öğeleri yeniden üret
  python varlik_uret.py --liste               # eksikleri listele
Görseller: varliklar/malzeme/<kategori>/<id>.webp, varliklar/stil/<id>.webp (Pillow yoksa .png)
"""
import argparse
import hashlib
import io
import sys
import time
import uuid
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kutuphane as K  # noqa: E402
import malzeme_atama as M  # noqa: E402

try:
    from PIL import Image
except Exception:  # noqa: BLE001
    Image = None

COMFY = "http://127.0.0.1:8188"


def seed_of(ad, ek=0):
    return int(hashlib.sha1(ad.encode()).hexdigest()[:8], 16) + ek


def graf(prompt, w, h, seed, prefix):
    g = {}
    n = [0]

    def e(ct, **i):
        n[0] += 1
        g[str(n[0])] = {"class_type": ct, "inputs": i}
        return str(n[0])
    unet = e("UnetLoaderGGUF", unet_name="flux-2-klein-4b-Q8_0.gguf")
    clip = e("CLIPLoader", clip_name="qwen_3_4b.safetensors", type="flux2", device="default")
    vae = e("VAELoader", vae_name="flux2-vae.safetensors")
    pos = e("CLIPTextEncode", clip=[clip, 0], text=prompt)
    neg = e("ConditioningZeroOut", conditioning=[pos, 0])
    lat = e("EmptyFlux2LatentImage", width=w, height=h, batch_size=1)
    sig = e("Flux2Scheduler", steps=4, width=w, height=h)
    samp = e("KSamplerSelect", sampler_name="euler")
    noise = e("RandomNoise", noise_seed=seed)
    guid = e("CFGGuider", model=[unet, 0], positive=[pos, 0], negative=[neg, 0], cfg=1.0)
    sca = e("SamplerCustomAdvanced", noise=[noise, 0], guider=[guid, 0], sampler=[samp, 0],
            sigmas=[sig, 0], latent_image=[lat, 0])
    dec = e("VAEDecode", samples=[sca, 0], vae=[vae, 0])
    e("PreviewImage", images=[dec, 0])
    return g


def uret(prompt, w, h, seed, zaman=300):
    r = M.json_al(COMFY + "/prompt", {"prompt": graf(prompt, w, h, seed, "v"), "client_id": uuid.uuid4().hex})
    pid = r["prompt_id"]
    t0 = time.time()
    while time.time() - t0 < zaman:
        try:
            hh = M.json_al(f"{COMFY}/history/{pid}")
        except Exception:  # noqa: BLE001
            hh = {}
        if pid in hh:
            st = hh[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError("is hatasi: " + str(st.get("messages", [])[-1])[:400])
            for c in hh[pid].get("outputs", {}).values():
                for im in c.get("images", []):
                    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im.get("subfolder", ""),
                                                "type": im.get("type", "temp")})
                    return urllib.request.urlopen(f"{COMFY}/view?{q}", timeout=120).read()
        time.sleep(1.5)
    raise RuntimeError("zaman asimi")


def kaydet(ham, hedef, boyut):
    hedef.parent.mkdir(parents=True, exist_ok=True)
    if Image is None:
        hedef.with_suffix(".png").write_bytes(ham)
        return
    im = Image.open(io.BytesIO(ham)).convert("RGB")
    im = im.resize(boyut, Image.LANCZOS)
    im.save(hedef, "WEBP", quality=82, method=6)


def isler():
    out = []
    for m in K.MALZEME_LISTESI:
        out.append((m["id"], K.VARLIK / m["dosya"], K.swatch_istemi(m), (768, 768), (512, 512)))
    for s in K.STIL_LISTESI:
        out.append(("stil/" + s["id"], K.VARLIK / s["dosya"], K.stil_gorsel_istemi(s), (1024, 768), (640, 480)))
    for m in K.MOBILYA_LISTESI:
        out.append(("mobilya/" + m["id"], K.VARLIK / m["dosya"], K.mobilya_gorsel_istemi(m),
                    (768, 768), (512, 512)))
    return out


def var(hedef):
    return hedef.is_file() or hedef.with_suffix(".png").is_file()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--butce", type=float, default=500)
    ap.add_argument("--yeniden", default="")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--yalniz", default="", help="malzeme|stil")
    a = ap.parse_args()
    yeniden = {x.strip() for x in a.yeniden.split(",") if x.strip()}
    liste = isler()
    if a.yalniz == "malzeme":
        liste = [x for x in liste if not x[0].startswith(("stil/", "mobilya/"))]
    elif a.yalniz in ("stil", "mobilya"):
        liste = [x for x in liste if x[0].startswith(a.yalniz + "/")]
    todo = [x for x in liste if (x[0] in yeniden) or (not yeniden and not var(x[1]))]
    print(f"toplam {len(liste)}, uretilecek {len(todo)}", flush=True)
    if a.liste:
        for x in todo:
            print(" ", x[0])
        return 0
    t0 = time.time()
    ok = 0
    for ad, hedef, prompt, gen, son in todo:
        if time.time() - t0 > a.butce:
            print("butce doldu; tekrar calistirin", flush=True)
            break
        t1 = time.time()
        try:
            ham = uret(prompt, gen[0], gen[1], seed_of(ad, a.seed))
            if hedef.is_file():
                hedef.unlink()
            kaydet(ham, hedef, son)
            ok += 1
            print(f"  ok {ad} ({time.time() - t1:.0f} sn)", flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"  HATA {ad}: {e}", flush=True)
    kalan = sum(1 for x in liste if not var(x[1]))
    print(f"bitti: {ok} uretildi, kalan {kalan}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
