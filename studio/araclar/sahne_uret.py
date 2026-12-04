# -*- coding: utf-8 -*-
"""Yerel boş sahne kütüphanesi üretici (34 stil x 4 sahne = 136 görsel; devam ettirilebilir).

Kullanım (ComfyUI venv python'u):
  python sahne_uret.py --stil scandinavian --adet 2      # tek stil, ilk 2 sahne (test)
  python sahne_uret.py                                   # hepsi (mevcut dosyalar atlanır)
  python sahne_uret.py --butce 900                       # bu kadar saniye çalış, sonra dur (tekrar çalıştır)
  python sahne_uret.py --liste                           # eksikleri listele
Çıktı: varliklar/sahneler/<stil>/<n>.webp (1184x880, ~1 MP, 4:3) ve küçük resim varliklar/sahneler/<stil>/_kucuk/<n>.webp
(küçük resimler ayrı alt klasörde: sahne listesi yalnızca <stil>/*.webp'yi sayar).
Tüm sahneler mobilyasız, insansız, logosuz ve yazısız boş odalardır (ürün sonradan yerleştirilir).
"""
import argparse
import hashlib
import io
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import furnea_secenekler as FS  # noqa: E402
import varlik_uret as VU  # noqa: E402

KOK = HERE / "varliklar" / "sahneler"
W, H = 1184, 880  # 4:3, ~1.04 MP

# (oda tarifi, kamera tarifi)
SAHNELER = [
    ("a spacious empty living room with a large window", "wide-angle view from a corner at eye level, a large open floor area in the foreground"),
    ("an empty bedroom-sized room with tall windows and soft curtains", "straight-on view toward the window wall at eye level, open floor in the foreground"),
    ("an empty open-plan dining and kitchen-adjacent area with an architectural feature wall", "wide eye-level view across the room, a clear open floor area in the foreground"),
    ("an empty entrance hall and reading nook with a niche in the wall", "slightly raised wide view from the doorway, uncluttered open floor in the foreground"),
]


def istem(stil, n):
    oda, kamera = SAHNELER[n - 1]
    return (f"Photorealistic professional interior architecture photograph of {oda}, in {stil['ad']} style. "
            f"Show only the architectural shell and its finishes, in the character of this style: {stil['istem']} "
            "Express the style through wall colours and textures, mouldings or panelling, flooring, window and ceiling "
            "details and the quality of light. The room is completely EMPTY: no furniture, no sofas, no tables, no "
            "chairs, no beds, no rugs, no plants, no pictures on the walls, no decorations, no people, no logos, no "
            f"text. {kamera}. Natural light, sharp focus, realistic materials, high dynamic range, 24mm lens.")


def seed_of(stil_id, n):
    return int(hashlib.sha1(f"sahne:{stil_id}:{n}".encode()).hexdigest()[:8], 16)


def hedef(stil_id, n):
    return KOK / stil_id / f"{n}.webp"


def kaydet(ham, yol):
    from PIL import Image
    yol.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(io.BytesIO(ham)).convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    im.save(yol, "WEBP", quality=86, method=6)
    k = yol.parent / "_kucuk"
    k.mkdir(exist_ok=True)
    im.resize((320, 240), Image.LANCZOS).save(k / yol.name, "WEBP", quality=80, method=6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stil", default="", help="yalnızca bu stil id'leri (virgülle)")
    ap.add_argument("--adet", type=int, default=4, help="stil başına sahne sayısı (1-4)")
    ap.add_argument("--butce", type=float, default=0, help="saniye (0: sınırsız)")
    ap.add_argument("--yeniden", action="store_true")
    ap.add_argument("--liste", action="store_true")
    a = ap.parse_args()
    secili = {x.strip() for x in a.stil.split(",") if x.strip()}
    liste = [(s, n) for s in FS.STILLER if not secili or s["id"] in secili
             for n in range(1, max(1, min(4, a.adet)) + 1)]
    todo = [(s, n) for s, n in liste if a.yeniden or not hedef(s["id"], n).is_file()]
    print(f"toplam {len(liste)}, üretilecek {len(todo)}", flush=True)
    if a.liste:
        for s, n in todo:
            print(" ", s["id"], n)
        return 0
    t0 = time.time()
    ok = 0
    for s, n in todo:
        if a.butce and time.time() - t0 > a.butce:
            print("bütçe doldu; tekrar çalıştırın", flush=True)
            break
        t1 = time.time()
        try:
            ham = VU.uret(istem(s, n), W, H, seed_of(s["id"], n))
            kaydet(ham, hedef(s["id"], n))
            ok += 1
            print(f"  ok {s['id']}/{n} ({time.time() - t1:.0f} sn)", flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"  HATA {s['id']}/{n}: {e}", flush=True)
    print(f"bitti: {ok} üretildi", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
