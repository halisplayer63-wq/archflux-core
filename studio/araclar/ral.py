# -*- coding: utf-8 -*-
"""RAL Classic renk tablosu (kamuya açık standart; hex değerleri yaklaşık ekran karşılıklarıdır).

Her kayıt: {kod, ad (Türkçe), en (İngilizce), hex, grup}
Gruplar: siyah_beyaz_gri, sari_krem, kahverengi, mavi, yesil, kirmizi_turuncu, mor
Swatch: swatch_uret(kod, parlaklik) -> 512 px PIL görseli (ince lake parlaklık gradyanı).
"""
GRUPLAR = [
    ("siyah_beyaz_gri", "Siyah / Beyaz / Gri"),
    ("sari_krem", "Sarı / Krem"),
    ("kahverengi", "Kahverengi"),
    ("mavi", "Mavi"),
    ("yesil", "Yeşil"),
    ("kirmizi_turuncu", "Kırmızı / Turuncu"),
    ("mor", "Mor / Menekşe"),
]

# kod | İngilizce | Türkçe | hex
_HAM = """
1000|Green beige|Yeşil bej|CDBA88
1001|Beige|Bej|D0B084
1002|Sand yellow|Kum sarısı|D2AA6D
1003|Signal yellow|Sinyal sarısı|F9A800
1004|Golden yellow|Altın sarısı|E49E00
1005|Honey yellow|Bal sarısı|CB8F00
1006|Maize yellow|Mısır sarısı|E29000
1007|Daffodil yellow|Nergis sarısı|E88C00
1011|Brown beige|Kahve bej|AF804F
1012|Lemon yellow|Limon sarısı|DDAF27
1013|Oyster white|İstiridye beyazı|E3D9C6
1014|Ivory|Fildişi|DDC49A
1015|Light ivory|Açık fildişi|E6D2B5
1016|Sulfur yellow|Kükürt sarısı|F1DD38
1017|Saffron yellow|Safran sarısı|F6A950
1018|Zinc yellow|Çinko sarısı|FACA30
1019|Grey beige|Gri bej|A48F7A
1020|Olive yellow|Zeytin sarısı|A08F51
1021|Rape yellow|Kolza sarısı|F6B600
1023|Traffic yellow|Trafik sarısı|F7B500
1024|Ochre yellow|Aşı boyası sarısı|BA8F4C
1026|Luminous yellow|Parlak sarı|FFFF00
1027|Curry|Köri|A77F0E
1028|Melon yellow|Kavun sarısı|FF9B00
1032|Broom yellow|Katırtırnağı sarısı|E2A300
1033|Dahlia yellow|Yıldız çiçeği sarısı|F99A1C
1034|Pastel yellow|Pastel sarı|EB9C52
1035|Pearl beige|İnci bej|908370
1036|Pearl gold|İnci altın|80643F
1037|Sun yellow|Güneş sarısı|F09200
2000|Yellow orange|Sarı turuncu|DA6E00
2001|Red orange|Kırmızı turuncu|BA481B
2002|Vermilion|Zincifre|BF3922
2003|Pastel orange|Pastel turuncu|F67829
2004|Pure orange|Saf turuncu|E25303
2005|Luminous orange|Parlak turuncu|FF4D06
2007|Luminous bright orange|Parlak açık turuncu|FFB200
2008|Bright red orange|Açık kırmızı turuncu|EC6B22
2009|Traffic orange|Trafik turuncusu|DE5307
2010|Signal orange|Sinyal turuncusu|D05D28
2011|Deep orange|Koyu turuncu|E26E0E
2012|Salmon orange|Somon turuncusu|D5654E
2013|Pearl orange|İnci turuncu|923E25
3000|Flame red|Alev kırmızısı|AF2B1E
3001|Signal red|Sinyal kırmızısı|A52019
3002|Carmine red|Karmen kırmızısı|A2231D
3003|Ruby red|Yakut kırmızısı|9B111E
3004|Purple red|Mor kırmızı|75151E
3005|Wine red|Şarap kırmızısı|5E2129
3007|Black red|Siyah kırmızı|412227
3009|Oxide red|Oksit kırmızısı|642424
3011|Brown red|Kahve kırmızı|781F19
3012|Beige red|Bej kırmızı|C1876B
3013|Tomato red|Domates kırmızısı|A12312
3014|Antique pink|Antik pembe|D36E70
3015|Light pink|Açık pembe|EA899A
3016|Coral red|Mercan kırmızısı|B32821
3017|Rose|Gül pembesi|E63244
3018|Strawberry red|Çilek kırmızısı|D53032
3020|Traffic red|Trafik kırmızısı|CC0605
3022|Salmon pink|Somon pembesi|D95030
3024|Luminous red|Parlak kırmızı|F80000
3026|Luminous bright red|Parlak açık kırmızı|FE0000
3027|Raspberry red|Ahududu kırmızısı|B42041
3028|Pure red|Saf kırmızı|E72512
3031|Orient red|Doğu kırmızısı|AC323B
3032|Pearl ruby red|İnci yakut kırmızısı|711521
3033|Pearl pink|İnci pembe|B24C43
4001|Red lilac|Kırmızı leylak|8A5A83
4002|Red violet|Kırmızı menekşe|933D50
4003|Heather violet|Funda moru|D15B8F
4004|Claret violet|Bordo menekşe|691639
4005|Blue lilac|Mavi leylak|83639D
4006|Traffic purple|Trafik moru|992572
4007|Purple violet|Mor menekşe|4A192C
4008|Signal violet|Sinyal moru|924E7D
4009|Pastel violet|Pastel menekşe|A18594
4010|Telemagenta|Telemagenta|CF3476
4011|Pearl violet|İnci menekşe|8673A1
4012|Pearl blackberry|İnci böğürtlen|6C6874
5000|Violet blue|Menekşe mavisi|354D73
5001|Green blue|Yeşil mavi|1F3438
5002|Ultramarine blue|Ultramarin mavi|20214F
5003|Sapphire blue|Safir mavisi|1D1E33
5004|Black blue|Siyah mavi|18171C
5005|Signal blue|Sinyal mavisi|1E2460
5007|Brilliant blue|Parlak mavi|3E5F8A
5008|Grey blue|Gri mavi|26252D
5009|Azure blue|Azur mavisi|025669
5010|Gentian blue|Centiyana mavisi|0E294B
5011|Steel blue|Çelik mavisi|231A24
5012|Light blue|Açık mavi|3B83BD
5013|Cobalt blue|Kobalt mavisi|1E213D
5014|Pigeon blue|Güvercin mavisi|606E8C
5015|Sky blue|Gök mavisi|2271B3
5017|Traffic blue|Trafik mavisi|063971
5018|Turquoise blue|Turkuaz mavi|3F888F
5019|Capri blue|Capri mavisi|1B5583
5020|Ocean blue|Okyanus mavisi|1D334A
5021|Water blue|Su mavisi|256D7B
5022|Night blue|Gece mavisi|252850
5023|Distant blue|Uzak mavi|49678D
5024|Pastel blue|Pastel mavi|5D9B9B
5025|Pearl gentian blue|İnci centiyana mavisi|2A6478
5026|Pearl night blue|İnci gece mavisi|102C54
6000|Patina green|Patina yeşili|316650
6001|Emerald green|Zümrüt yeşili|287233
6002|Leaf green|Yaprak yeşili|2D572C
6003|Olive green|Zeytin yeşili|424632
6004|Blue green|Mavi yeşil|1F3A3D
6005|Moss green|Yosun yeşili|2F4538
6006|Grey olive|Gri zeytin|3E3B32
6007|Bottle green|Şişe yeşili|343B29
6008|Brown green|Kahve yeşil|39352A
6009|Fir green|Ladin yeşili|31372B
6010|Grass green|Çimen yeşili|35682D
6011|Reseda green|Reseda yeşili|587246
6012|Black green|Siyah yeşil|343E40
6013|Reed green|Kamış yeşili|6C7156
6014|Yellow olive|Sarı zeytin|47402E
6015|Black olive|Siyah zeytin|3B3C36
6016|Turquoise green|Turkuaz yeşil|1E5945
6017|May green|Mayıs yeşili|4C9141
6018|Yellow green|Sarı yeşil|57A639
6019|Pastel green|Pastel yeşil|BDECB6
6020|Chrome green|Krom yeşili|2E3A23
6021|Pale green|Soluk yeşil|89AC76
6022|Olive drab|Haki zeytin|25221B
6024|Traffic green|Trafik yeşili|308446
6025|Fern green|Eğrelti yeşili|3D642D
6026|Opal green|Opal yeşili|015D52
6027|Light green|Açık yeşil|84C3BE
6028|Pine green|Çam yeşili|2C5545
6029|Mint green|Nane yeşili|20603D
6032|Signal green|Sinyal yeşili|317F43
6033|Mint turquoise|Nane turkuazı|497E76
6034|Pastel turquoise|Pastel turkuaz|7FB5B5
6035|Pearl green|İnci yeşil|1C542D
6036|Pearl opal green|İnci opal yeşili|193737
6037|Pure green|Saf yeşil|008F39
6038|Luminous green|Parlak yeşil|00BB2D
7000|Squirrel grey|Sincap grisi|78858B
7001|Silver grey|Gümüş grisi|8A9597
7002|Olive grey|Zeytin grisi|7E7B52
7003|Moss grey|Yosun grisi|6C7059
7004|Signal grey|Sinyal grisi|969992
7005|Mouse grey|Fare grisi|646B63
7006|Beige grey|Bej gri|6D6552
7008|Khaki grey|Haki gri|6A5F31
7009|Green grey|Yeşil gri|4D5645
7010|Tarpaulin grey|Branda grisi|4C514A
7011|Iron grey|Demir grisi|434B4D
7012|Basalt grey|Bazalt grisi|4E5754
7013|Brown grey|Kahve gri|464531
7015|Slate grey|Arduvaz grisi|434750
7016|Anthracite grey|Antrasit gri|293133
7021|Black grey|Siyah gri|23282B
7022|Umbra grey|Umber grisi|332F2C
7023|Concrete grey|Beton grisi|686C5E
7024|Graphite grey|Grafit grisi|474A51
7026|Granite grey|Granit grisi|2F353B
7030|Stone grey|Taş grisi|8B8C7A
7031|Blue grey|Mavi gri|474B4E
7032|Pebble grey|Çakıl grisi|B8B799
7033|Cement grey|Çimento grisi|7D8471
7034|Yellow grey|Sarı gri|8F8B66
7035|Light grey|Açık gri|D7D7D7
7036|Platinum grey|Platin grisi|7F7679
7037|Dusty grey|Tozlu gri|7D7F7D
7038|Agate grey|Akik grisi|B5B8B1
7039|Quartz grey|Kuvars grisi|6C6960
7040|Window grey|Pencere grisi|9DA1AA
7042|Traffic grey A|Trafik grisi A|8D948D
7043|Traffic grey B|Trafik grisi B|4E5452
7044|Silk grey|İpek grisi|CAC4B0
7045|Telegrey 1|Telegri 1|909090
7046|Telegrey 2|Telegri 2|82898F
7047|Telegrey 4|Telegri 4|D0D0D0
7048|Pearl mouse grey|İnci fare grisi|898176
8000|Green brown|Yeşil kahve|826C34
8001|Ochre brown|Aşı boyası kahvesi|955F20
8002|Signal brown|Sinyal kahvesi|6C3B2A
8003|Clay brown|Kil kahvesi|734222
8004|Copper brown|Bakır kahvesi|8E402A
8007|Fawn brown|Ceylan kahvesi|59351F
8008|Olive brown|Zeytin kahvesi|6F4F28
8011|Nut brown|Ceviz kahvesi|5B3A29
8012|Red brown|Kırmızı kahve|592321
8014|Sepia brown|Sepya kahvesi|382C1E
8015|Chestnut brown|Kestane kahvesi|633A34
8016|Mahogany brown|Maun kahvesi|4C2F27
8017|Chocolate brown|Çikolata kahvesi|45322E
8019|Grey brown|Gri kahve|403A3A
8022|Black brown|Siyah kahve|212121
8023|Orange brown|Turuncu kahve|A65E2F
8024|Beige brown|Bej kahve|79553D
8025|Pale brown|Soluk kahve|755C48
8028|Terra brown|Toprak kahvesi|4E3B31
8029|Pearl copper|İnci bakır|763C28
9001|Cream|Krem|FDF4E3
9002|Grey white|Gri beyaz|E7EBDA
9003|Signal white|Sinyal beyazı|F4F4F4
9004|Signal black|Sinyal siyahı|282828
9005|Jet black|Simsiyah|0A0A0A
9006|White aluminium|Beyaz alüminyum|A5A5A5
9007|Grey aluminium|Gri alüminyum|8F8F8F
9010|Pure white|Saf beyaz|F1EDE1
9011|Graphite black|Grafit siyahı|1C1C1C
9012|Cleanroom white|Temiz oda beyazı|F6F6F6
9016|Traffic white|Trafik beyazı|F1F0EA
9017|Traffic black|Trafik siyahı|29292A
9018|Papyrus white|Papirüs beyazı|C8CBC4
9022|Pearl light grey|İnci açık gri|9C9C9C
9023|Pearl dark grey|İnci koyu gri|828282
"""


def _grup(kod):
    b = int(kod) // 1000
    return {1: "sari_krem", 2: "kirmizi_turuncu", 3: "kirmizi_turuncu", 4: "mor", 5: "mavi", 6: "yesil",
            7: "siyah_beyaz_gri", 8: "kahverengi", 9: "siyah_beyaz_gri"}[b]


def _yukle():
    out = []
    for satir in _HAM.strip().splitlines():
        kod, en, tr, hx = satir.split("|")
        out.append({"kod": kod, "ad": tr, "en": en, "hex": "#" + hx, "grup": _grup(kod)})
    return out


RAL = _yukle()
_KOD = {r["kod"]: r for r in RAL}


def bul(kod):
    """'RAL 7016', '7016' ya da 7016 -> kayıt (yoksa None)."""
    k = "".join(ch for ch in str(kod) if ch.isdigit())
    return _KOD.get(k)


def gorunum():
    """/api/bilgi secenekler.ral: {gruplar: [{id, ad}], renkler: [{kod, ad, en, hex, grup}]}"""
    return {"gruplar": [{"id": i, "ad": a} for i, a in GRUPLAR], "renkler": RAL}


def swatch_uret(kod, parlaklik="mat", boyut=512):
    """RAL renginden `boyut` px kare swatch (PIL Image). Mat: neredeyse düz; parlak: yumuşak diyagonal yansıma."""
    from PIL import Image, ImageFilter
    import numpy as np
    r = bul(kod)
    if not r:
        raise ValueError(f"Bilinmeyen RAL kodu: {kod}")
    hx = r["hex"].lstrip("#")
    taban = np.array([int(hx[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)
    y, x = np.mgrid[0:boyut, 0:boyut].astype(np.float32) / (boyut - 1)
    guc = {"mat": 0.035, "yari": 0.08, "parlak": 0.14}.get(parlaklik, 0.035)
    # yumuşak diyagonal ışık gradyanı + hafif vinyet (lake yüzey hissi)
    isik = (1.0 - (x * 0.6 + y * 0.4)) - 0.5
    parlama = np.exp(-((x + y - 0.7) ** 2) / 0.03) * guc * 2.0
    c = taban[None, None, :] * (1.0 + isik[..., None] * guc * 2.0) + (255.0 - taban)[None, None, :] * parlama[..., None]
    c = np.clip(c, 0, 255).astype(np.uint8)
    return Image.fromarray(c, "RGB")


if __name__ == "__main__":
    print(len(RAL), "RAL rengi;", {g: sum(1 for r in RAL if r["grup"] == g) for g, _ in GRUPLAR})
