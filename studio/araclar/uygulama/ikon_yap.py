"""Uygulama ikonu: terrakota zemin üzerinde stilize ev + fırça izi."""
from PIL import Image, ImageDraw

S = 256
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle([8, 8, S - 8, S - 8], radius=56, fill=(193, 98, 63, 255))
# ev silueti
d.polygon([(52, 132), (128, 62), (204, 132)], fill=(250, 244, 236, 255))
d.rectangle([72, 128, 184, 200], fill=(250, 244, 236, 255))
# pencere (malzeme dokusu hissi)
for i, c in enumerate([(120, 74, 52), (160, 110, 78), (120, 74, 52)]):
    d.rectangle([92 + i * 24, 146, 110 + i * 24, 182], fill=c + (255,))
# kapı
d.rectangle([150, 156, 172, 200], fill=(60, 62, 66, 255))
im.save(r"C:\AI\comfy\araclar\uygulama\studyo.ico",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("ok")
