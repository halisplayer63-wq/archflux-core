# -*- coding: utf-8 -*-
"""Ürün (mobilya/malzeme) referans görselini temizler.

- Gerçek şeffaflık (alpha) -> beyaz zemine yatırılır (ComfyUI LoadImage alfayı atınca siyah zemin olmasın).
- Sahte şeffaflık (görsele gömülü gri/beyaz dama deseni, pngtree vb.) -> kenarlardan taşma dolgusuyla
  arka plan bulunur ve beyaz yapılır.
- Düz ama renkli/gri arka plan -> aynı yöntemle beyaz yapılır.
- Görsel nesnenin etrafına kırpılır (%6 pay), en uzun kenar en fazla 1024 px.
Döndürür: (yeni_yol, rapor_metni) ; değişiklik yoksa orijinal yol.
"""
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def _kenar_renkleri(rgb):
    """Kenar piksellerinden en sık 2 renk kümesini (dama desenin iki tonu ya da düz zemin) bul."""
    h, w, _ = rgb.shape
    k = np.concatenate([rgb[0, :], rgb[-1, :], rgb[:, 0], rgb[:, -1]]).astype(np.int32)
    q = (k // 12) * 12  # kaba nicemleme
    renkler, sayilar = np.unique(q, axis=0, return_counts=True)
    sira = np.argsort(-sayilar)
    secilen = [renkler[i] + 6 for i in sira[:3] if sayilar[i] >= 0.08 * len(k)]
    return secilen, (sayilar[sira[0]] / len(k)) if len(sira) else 0


def _arka_plan_maskesi(rgb, renkler, tol=26):
    """Kenarlardan başlayan, arka plan renklerine yakın piksellerin bağlantılı bölgesi (True = arka plan)."""
    h, w, _ = rgb.shape
    p = rgb.astype(np.int32)
    yakin = np.zeros((h, w), bool)
    for c in renkler:
        yakin |= (np.abs(p - c).max(axis=2) <= tol)
    # dama desenindeki watermark yazıları gibi soluk gri pikseller de zemine sayılsın (düşük doygunluk + açık ton)
    doyg = p.max(axis=2) - p.min(axis=2)
    acik = p.min(axis=2) >= 175
    yakin |= (doyg <= 14) & acik & (len(renkler) >= 2)
    bg = np.zeros((h, w), bool)
    dq = deque()
    for x in range(w):
        for y in (0, h - 1):
            if yakin[y, x] and not bg[y, x]:
                bg[y, x] = True; dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if yakin[y, x] and not bg[y, x]:
                bg[y, x] = True; dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and yakin[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True; dq.append((ny, nx))
    return bg


def temizle(yol, max_kenar=1024):
    yol = Path(yol)
    im = Image.open(yol)
    notlar = []
    im.load()
    if im.mode in ("RGBA", "LA", "P"):
        rgba = im.convert("RGBA")
        a = np.array(rgba)[:, :, 3]
        if (a < 250).mean() > 0.02:
            beyaz = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
            beyaz.alpha_composite(rgba)
            im = beyaz
            notlar.append("şeffaf arka plan beyaza çevrildi")
    rgb_im = im.convert("RGB")
    # hesap için küçült
    olcek = min(1.0, 700 / max(rgb_im.size))
    kucuk = rgb_im.resize((max(1, int(rgb_im.width * olcek)), max(1, int(rgb_im.height * olcek))), Image.BILINEAR)
    rgb = np.array(kucuk)
    renkler, oran = _kenar_renkleri(rgb)
    if renkler and oran >= 0.35:
        bg = _arka_plan_maskesi(rgb, renkler)
        if 0.08 < bg.mean() < 0.95:
            m = Image.fromarray((bg * 255).astype(np.uint8)).resize(rgb_im.size, Image.NEAREST)
            m = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
            beyaz = Image.new("RGB", rgb_im.size, (255, 255, 255))
            rgb_im = Image.composite(beyaz, rgb_im, m)
            notlar.append("dama desenli / düz arka plan temizlendi" if len(renkler) >= 2 else "arka plan beyazlatıldı")
            on = ~bg
            ys, xs = np.where(on)
            if len(xs):
                x0, x1, y0, y1 = xs.min() / olcek, xs.max() / olcek, ys.min() / olcek, ys.max() / olcek
                pay = 0.06 * max(x1 - x0, y1 - y0)
                kutu = (max(0, int(x0 - pay)), max(0, int(y0 - pay)),
                        min(rgb_im.width, int(x1 + pay)), min(rgb_im.height, int(y1 + pay)))
                rgb_im = rgb_im.crop(kutu)
                notlar.append("nesnenin çevresine kırpıldı")
    if max(rgb_im.size) > max_kenar:
        s = max_kenar / max(rgb_im.size)
        rgb_im = rgb_im.resize((int(rgb_im.width * s), int(rgb_im.height * s)), Image.LANCZOS)
    if not notlar:
        return yol, ""
    yeni = yol.with_name(yol.stem + "_temiz.png")
    rgb_im.save(yeni)
    return yeni, ", ".join(notlar)


if __name__ == "__main__":
    import sys
    print(temizle(sys.argv[1]))
