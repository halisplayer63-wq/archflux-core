# -*- coding: utf-8 -*-
"""Furnea sözleşmesi (F1) seçenek tabloları: stiller, tasarımcılar, oranlar, mimari seçenekler.

Stil / tasarımcı ADLARI yalnızca istem metninde kullanılır; tarifler bu projede yazılmış genel İngilizce
anlatımlardır. Arayüze giden görünüm: gorunum() (İngilizce istemler dahil edilmez, sadece id + ad).
"""

ORANLAR = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"]
COZUNURLUKLER = [("2k", "2K"), ("4k", "4K")]

# (id, Türkçe ad, İngilizce istem)
_STIL = [
    ("bauhaus", "Bauhaus", "Bauhaus interior: tubular steel and leather furniture, primary-colour accents, strict geometric forms, white walls, functional minimal decor, large steel-framed windows."),
    ("milanese_modern", "Milano Modern", "Milanese modern interior: refined Italian design, curved sculptural sofas, marble and brass details, muted warm palette, statement lighting and elegant restraint."),
    ("memphis", "Memphis", "Memphis-style interior: playful geometric shapes, bold clashing colours, terrazzo and laminate patterns, zigzag and squiggle motifs, quirky 1980s furniture."),
    ("soft_brutalism", "Yumuşak Brütalizm", "Soft brutalist interior: raw textured concrete and plaster walls, rounded monolithic furniture, warm earthy tones, sculptural forms and soft diffused light."),
    ("vintage", "Vintage", "Vintage interior: aged wood furniture, patinated fabrics, antique brass lamps, faded patterned rugs, nostalgic warm light and collected decor from past decades."),
    ("urban", "Urban", "Urban city-apartment interior: compact smart layout, exposed brick or concrete, dark accents, metal-framed furniture, contemporary art and moody ambient light."),
    ("terra", "Terra", "Terracotta-toned interior: earthy clay colours, lime-washed walls, handmade ceramics, rattan and linen textures, warm sunlit atmosphere."),
    ("scandinavian", "İskandinav", "Scandinavian interior: light oak floor, white walls, soft wool and linen textiles, simple functional furniture, cosy hygge atmosphere with plenty of daylight."),
    ("retro", "Retro", "Retro 1970s interior: warm orange, mustard and brown palette, rounded furniture, shag rug, vintage lamps and bold graphic patterns."),
    ("freestyle", "Serbest Stil", "Freestyle eclectic-yet-balanced interior: a personal mix of materials, colours and shapes, curated pieces, layered decor and a relaxed creative mood."),
    ("office", "Ofis", "Contemporary office interior: ergonomic desks and chairs, tidy shelving, neutral palette, task lighting, plants and a calm productive atmosphere."),
    ("modern", "Modern", "Modern interior: clean lines, neutral palette, sleek low-profile furniture, large glazing, minimal accessories and crisp balanced lighting."),
    ("minimalist", "Minimalist", "Minimalist interior: very few pieces, uncluttered surfaces, white and soft grey palette, hidden storage, quiet calm atmosphere with soft daylight."),
    ("midcentury", "Yüzyıl Ortası", "Mid-century modern interior: walnut and teak furniture with tapered legs, organic curves, mustard and teal accents, sputnik lamps and graphic rugs."),
    ("mansion", "Malikâne", "Grand mansion interior: high ceilings with mouldings, large chandeliers, rich drapery, polished herringbone floor, stately furniture and generous proportions."),
    ("mediterranean", "Akdeniz", "Mediterranean interior: whitewashed walls, arched openings, terracotta floor tiles, blue accents, wrought iron, rustic wood and bright sunny light."),
    ("lux", "Lüks", "Luxury interior: polished marble, velvet upholstery, brass and gold details, crystal lighting, high-end materials and a refined opulent mood."),
    ("kids", "Çocuk", "Kids' room interior: soft pastel colours, rounded child-safe furniture, playful storage, toys and books, cheerful bright atmosphere."),
    ("joyful", "Neşeli", "Joyful interior: cheerful saturated colours, playful patterns, fun shapes, plants and bright optimistic light that feels happy and welcoming."),
    ("impossible", "İmkânsız", "Surreal impossible-design interior: dreamlike sculptural furniture, unexpected proportions, soft gradients and pastel colours, gallery-like staging."),
    ("japandi", "Japandi", "Japandi interior: Japanese and Scandinavian fusion, pale wood, low furniture, natural linen, muted earth tones, quiet minimal composition and soft light."),
    ("industrial", "Endüstriyel", "Industrial loft interior: exposed brick and concrete, black steel frames, reclaimed wood, leather seating, factory pendant lamps and high ceilings."),
    ("glam", "Glam", "Glamorous interior: mirrored surfaces, velvet and satin textures, metallic gold and silver accents, tufted furniture and sparkling statement lighting."),
    ("farmhouse", "Çiftlik Evi", "Farmhouse interior: whitewashed shiplap walls, rustic reclaimed wood beams and table, vintage enamel details, linen fabrics and cosy warm light."),
    ("epic", "Epik", "Epic dramatic interior: monumental scale, dark rich palette, sculptural statement pieces, theatrical lighting and a cinematic grandeur."),
    ("eclectic", "Eklektik", "Eclectic interior: layered mix of eras and cultures, bold patterned textiles, art-covered walls, colourful collected furniture and lots of personality."),
    ("contemporary", "Çağdaş", "Contemporary interior: current design trends, curved upholstered seating, mixed natural materials, soft neutral colours with a few confident accents."),
    ("coastal", "Sahil", "Coastal interior: white and sea-blue palette, light driftwood, linen slipcovers, woven baskets, airy breezy mood with bright natural light."),
    ("classic", "Klasik", "Classic interior: symmetrical layout, traditional carved furniture, wall panelling and mouldings, elegant drapery, warm timeless palette and refined details."),
    ("city", "Şehir", "City penthouse interior: skyline views through large windows, sophisticated dark and neutral palette, designer furniture and slick evening ambiance."),
    ("art_loft", "Sanat Loft", "Art loft interior: open studio space, large canvases and sculptures, concrete floor, mixed vintage and modern furniture, creative bohemian-industrial mood."),
    ("bohemian", "Bohem", "Bohemian interior: layered kilims and macramé, rattan and cane furniture, many plants, warm earthy colours, floor cushions and a relaxed free-spirited feel."),
    ("art_deco", "Art Deco", "Art Deco interior: bold geometry, sunburst and chevron motifs, lacquered surfaces, brass inlays, deep jewel colours and glamorous symmetrical composition."),
    ("christmas", "Yılbaşı", "Christmas-decorated interior: a decorated fir tree with warm lights, garlands, red and gold ornaments, knitted stockings, candles and a cosy festive glow."),
]

STILLER = [{"id": i, "ad": ad, "istem": ist} for i, ad, ist in _STIL]
STIL_ID = {s["id"]: s for s in STILLER}

# oto_katalog: ürün tonuna göre stil adayları (açık/koyu/sıcak/soğuk/doygun)
OTO_STIL = {
    "acik_notr": ["scandinavian", "japandi", "minimalist", "modern"],
    "koyu_notr": ["industrial", "urban", "city", "lux"],
    "sicak": ["terra", "midcentury", "farmhouse", "mediterranean"],
    "soguk": ["coastal", "contemporary", "modern", "city"],
    "doygun": ["joyful", "eclectic", "memphis", "bohemian"],
}

# ------------------------------------------------------------------ tasarımcılar (genel tasarım dili tarifleri)
IC_MIMAR = [
    ("elsie_de_wolfe", "Elsie de Wolfe", "early twentieth-century decorating pioneer style: light airy rooms, chintz and trellis motifs, mirrors, graceful French-inspired furniture, pale colours and elegant feminine charm"),
    ("andree_putman", "Andrée Putman", "refined modernist minimalism: black-and-white graphic contrasts, chrome and glass, strict clean geometry, understated luxury and sparse gallery-like composition"),
    ("axel_vervoordt", "Axel Vervoordt", "wabi-sabi inspired serenity: aged and raw natural materials, patinated plaster walls, antique and minimal pieces, muted neutral palette and contemplative quiet light"),
    ("vincent_van_duysen", "Vincent Van Duysen", "calm Belgian minimalism: monolithic simple volumes, tactile natural stone and oak, soft neutral earth tones and timeless pared-back furniture"),
    ("india_mahdavi", "India Mahdavi", "joyful colourful modernism: bold pastel and saturated colour blocking, checkerboard floors, curved playful furniture, brass accents and cheerful sunlit mood"),
    ("kelly_wearstler", "Kelly Wearstler", "bold maximalist glamour: sculptural statement furniture, mixed luxurious materials, dramatic veined marble, brass and unexpected shapes with a collected eclectic confidence"),
    ("jacques_garcia", "Jacques Garcia", "opulent French classicism: rich damask walls, deep velvet drapery, gilded antiques, dark saturated palette and theatrical grandeur"),
    ("ilse_crawford", "Ilse Crawford", "warm human-centred design: soft tactile natural materials, relaxed comfortable furniture, earthy palette, layered textiles and inviting lived-in homeliness"),
    ("billy_baldwin", "Billy Baldwin", "mid-century American tailored elegance: crisp trellis and lacquer, slipcovered seating, bold clear colour, simple confident arrangements and polished comfort"),
    ("rose_uniacke", "Rose Uniacke", "understated English refinement: limewashed plaster, soft muted palette, honest natural materials, beautifully proportioned antique and modern pieces in a serene layout"),
    ("pierre_yovanovitch", "Pierre Yovanovitch", "contemporary French sculptural elegance: curved bespoke furniture, rich yet restrained palette, tactile fabrics, graphic art and refined cosy luxury"),
    ("beata_heuman", "Beata Heuman", "playful layered British-Swedish style: whimsical shapes, hand-painted details, bold patterns, unexpected colour pairings and charming imaginative decor"),
]
IC_MIMAR_ID = {i: (ad, ist) for i, ad, ist in IC_MIMAR}

YENIDEN_YORUMLA = [
    ("eames", "Charles & Ray Eames", "moulded plywood and fibreglass shells, playful organic curves, honest industrial materials, friendly accessible modernism and ergonomic comfort"),
    ("prouve", "Jean Prouvé", "engineered sheet-steel and timber construction, visible structural logic, bent metal legs, compass-like bracing and utilitarian honesty"),
    ("perriand", "Charlotte Perriand", "tubular steel with natural wood and cane, modular adaptable forms, Japanese-influenced low proportions and warm functional modernism"),
    ("saarinen", "Eero Saarinen", "single-pedestal sculptural forms, fluid continuous curves, moulded one-piece seat shells and a clean uncluttered space-age silhouette"),
    ("castiglioni", "Achille Castiglioni", "witty found-object design, ready-made parts recombined, playful ingenuity, reduced functional forms with ironic detail"),
    ("rams", "Dieter Rams", "less but better: precise rectilinear forms, neutral colours with a single accent, modular grids, discreet controls and rigorous functional clarity"),
    ("sottsass", "Ettore Sottsass", "colourful totemic postmodern forms, laminate patterns, bold geometric assemblies and playful symbolic character"),
    ("starck", "Philippe Starck", "ghostly translucent polycarbonate, surreal lightweight silhouettes, skeletal elegance, humorous organic shapes and sleek mass-produced polish"),
    ("panton", "Verner Panton", "futuristic flowing one-piece curves, glossy moulded plastic, vivid saturated colours and psychedelic sculptural silhouettes"),
    ("morrison", "Jasper Morrison", "super-normal design: quiet ordinary proportions, softly rounded corners, perfected everyday forms in natural materials with no ornament"),
    ("urquiola", "Patricia Urquiola", "soft tactile upholstery, woven and quilted textures, organic cushioned shapes, warm layered colour and handcraft details"),
    ("dixon", "Tom Dixon", "industrial-luxe forms: polished brass and copper, welded metal, bold geometric volumes, dark glossy finishes and dramatic sculptural presence"),
]
YENIDEN_ID = {i: (ad, ist) for i, ad, ist in YENIDEN_YORUMLA}

GUC_METIN = {
    "hafif": "Subtle refresh: keep the layout and the furniture, change only finishes, colours and accessories.",
    "orta": "Noticeable redesign: replace the furniture and materials with new ones, keep the room's architecture.",
    "tam": "Complete transformation: a brand-new interior concept; keep only the walls, windows and the camera view.",
}


def guc_metin(guc):
    try:
        g = int(guc)
    except (TypeError, ValueError):
        g = 5
    g = max(1, min(10, g))
    return GUC_METIN["hafif"] if g <= 3 else (GUC_METIN["orta"] if g <= 7 else GUC_METIN["tam"])


# ------------------------------------------------------------------ mimari
PLAN_ACI = [("goz_hizasi", "Göz hizası (yaklaşık)"), ("kus_bakisi", "Kuş bakışı"), ("izometrik", "İzometrik")]
ODA_TIPLERI = [("salon", "Salon", "living room"), ("yatak_odasi", "Yatak odası", "bedroom"),
               ("mutfak", "Mutfak", "kitchen"), ("banyo", "Banyo", "bathroom"),
               ("ofis", "Ofis", "office"), ("daire", "Tüm daire", "whole apartment"),
               ("magaza", "Mağaza", "retail store"), ("restoran", "Restoran", "restaurant")]

URUN_FOTO_MODLAR = [
    ("sahne_tasarla", "Sahne Tasarla"), ("oto_katalog", "Oto Katalog"), ("referans", "Referansla Oluştur"),
    ("eticaret", "E-ticaret"), ("detay", "Yakın Detay"), ("sunum", "Sunum Görseli"),
    ("lifestyle", "Lifestyle"), ("poster", "Poster"), ("set4", "4'lü Set"),
]


def stil_bul(stil_id):
    return STIL_ID.get(stil_id or "")


def gorunum():
    """/api/bilgi secenekler.* için ek alanlar (İngilizce istemler dışarı verilmez)."""
    return {
        "oran_f": ORANLAR,
        "cozunurluk": [{"id": i, "ad": a} for i, a in COZUNURLUKLER],
        "urun_foto": {"modlar": [{"id": i, "ad": a} for i, a in URUN_FOTO_MODLAR],
                      "stiller": [{"id": s["id"], "ad": s["ad"]} for s in STILLER]},
        "tasarim": {
            "tip": [{"id": "ic_mimar", "ad": "AI İç Mimar"}, {"id": "yeniden_yorumla", "ad": "Ürünü Yeniden Yorumla"},
                    {"id": "eskiz", "ad": "Eskizini Geliştir"}, {"id": "metin", "ad": "Metinden Tasarla"}],
            "ic_mimar": [{"id": i, "ad": ad} for i, ad, _ in IC_MIMAR],
            "yeniden_yorumla": [{"id": i, "ad": ad} for i, ad, _ in YENIDEN_YORUMLA],
            "guc": {"min": 1, "max": 10, "varsayilan": 5},
        },
        "mimari": {
            "mod": [{"id": "plan_render", "ad": "Render Oluştur (plandan)"},
                    {"id": "bina_referans", "ad": "Referans ile Oluştur"}],
            "aci": [{"id": i, "ad": a} for i, a in PLAN_ACI],
            "oda_tipi": [{"id": i, "ad": a} for i, a, _ in ODA_TIPLERI],
            "ek_max": 600,
        },
        "kumas": {"sonuc": [{"id": "tek_sahne", "ad": "Tek sahne"}, {"id": "grid", "ad": "Grid görünüm"},
                            {"id": "ayri", "ad": "Ayrı görseller"}], "max_kumas": 10},
        "cila": {"tur": [{"id": "lake", "ad": "MDF / Lake"}, {"id": "ahsap", "ad": "Ahşap kaplama"}],
                 "sonuc": [{"id": "tek", "ad": "Tek sonuç"}, {"id": "ayri", "ad": "Ayrı sonuçlar"}],
                 "parlaklik": [{"id": "mat", "ad": "Mat"}, {"id": "yari", "ad": "Yarı parlak"},
                               {"id": "parlak", "ad": "Parlak"}]},
        "coklu_aci": {"adet": [4, 6]},
    }


if __name__ == "__main__":
    print(len(STILLER), "stil;", len(IC_MIMAR), "iç mimar;", len(YENIDEN_YORUMLA), "tasarımcı")
