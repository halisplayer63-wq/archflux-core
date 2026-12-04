# -*- coding: utf-8 -*-
"""Yerel Render Stüdyosu - malzeme ve stil kütüphanesi (v3). Yalnızca standart kütüphane.

MALZEMELER: kategori / id / Türkçe ad / temsili renk / ayrıntılı İngilizce malzeme istemi.
Swatch görselleri (varliklar/malzeme/<kategori>/<id>.webp) yerelde kendi modelimizle üretilir.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kullanici_kutuphane as UK  # noqa: E402

KLASOR = Path(__file__).resolve().parent
VARLIK = KLASOR / "varliklar"

KATEGORILER = [
    ("parke", "Parke"), ("seramik", "Seramik"), ("boya", "Boya"), ("duvar_kagidi", "Duvar kâğıdı"),
    ("mermer", "Mermer"), ("traverten", "Traverten"), ("dogal_tas", "Doğal taş"),
    ("tezgah_tasi", "Tezgâh taşı"), ("lake", "Lake"), ("ahsap_kapak", "Ahşap kapak"),
    ("beton", "Beton"), ("tugla", "Tuğla"), ("cam", "Cam"), ("kumas_deri", "Kumaş & deri"),
    ("epoksi", "Epoksi"), ("dis_cephe", "Dış cephe"),
]
KATEGORI_AD = dict(KATEGORILER)

# (kategori, id, Türkçe ad, renk, İngilizce istem)
_M = [
    # ---- parke
    ("parke", "acik_gri_mese", "Açık gri meşe", "#b9b2a7",
     "light grey oak engineered wood flooring, matte oiled finish, wide planks about 20 cm wide and 1.8 m long laid in a staggered running bond, fine open grain, tight micro-bevelled joints"),
    ("parke", "bal_mese", "Bal meşe", "#c28f55",
     "honey oak hardwood flooring, satin lacquer finish, 14 cm wide planks in random lengths, warm golden-brown grain with small knots, thin dark seams between boards"),
    ("parke", "beyaz_badana_ahsap", "Beyaz badana ahşap", "#e6e0d6",
     "white-washed pickled oak flooring, ultra-matte, 18 cm wide planks, visible open grain showing through the white limewash, thin bevelled joints"),
    ("parke", "ceviz", "Ceviz", "#5e3d2a",
     "European walnut hardwood flooring, satin finish, 15 cm wide planks, rich chocolate-brown figured grain with darker veining, thin tight joints"),
    ("parke", "koyu_wenge", "Koyu wenge", "#2f211b",
     "very dark wenge wood flooring, matte finish, 12 cm wide planks, almost black brown with coarse straight pale grain lines, thin bevelled seams"),
    ("parke", "mese_dogal", "Meşe doğal", "#b58b5c",
     "natural oak hardwood parquet flooring, clear matte lacquer, 14 cm wide planks of mixed length, medium beige-brown grain with a few small knots, fine bevelled joints"),
    # ---- seramik
    ("seramik", "antrasit", "Antrasit seramik", "#3e4044",
     "anthracite dark grey matte porcelain floor tiles, 60x60 cm format, subtle stone-like mottling, thin light grey grout lines of 2 mm, four tiles visible"),
    ("seramik", "bej_mermer_gorunumlu", "Bej mermer görünümlü", "#d9cdb8",
     "beige marble-look polished porcelain tiles, 60x120 cm large format, soft cream background with fine brown veining, hairline 1.5 mm matching grout"),
    ("seramik", "gri_derzli", "Gri derzli", "#b4b4b0",
     "light grey matte ceramic tiles 30x60 cm laid in a straight stack pattern, visible mid-grey 3 mm grout joints, slightly mottled concrete-like surface"),
    ("seramik", "beyaz_mat_karo", "Beyaz mat karo", "#efeeea",
     "plain white matte ceramic wall tiles, 30x60 cm, laid in a half-offset brick bond, thin white 2 mm grout, soft satin surface with very faint variation"),
    ("seramik", "kucuk_format_beyaz", "Küçük format beyaz", "#f1f0ec",
     "small 7.5x15 cm glossy white ceramic subway tiles in running bond, slightly irregular bevelled edges, light grey 2 mm grout lines, many tiles visible"),
    ("seramik", "sicak_bej", "Sıcak bej", "#cdb89a",
     "warm beige matte porcelain tiles, 60x60 cm, soft sand-like speckled surface, narrow 2 mm sand-coloured grout, four tiles visible"),
    # ---- boya
    ("boya", "acik_gri", "Açık gri boya", "#cfd0d0",
     "smooth light grey matte interior wall paint, very fine roller texture, perfectly uniform flat coverage, soft diffuse light, no joints"),
    ("boya", "beyaz_saten", "Beyaz saten boya", "#f4f2ed",
     "smooth warm white satin interior wall paint, subtle sheen, very fine orange-peel roller texture, flawless uniform surface, no joints"),
    # ---- duvar kağıdı
    ("duvar_kagidi", "dokulu_gri", "Dokulu gri", "#a9a8a4",
     "textured grey wallpaper with a fine woven linen-like embossed relief, soft vertical fibre texture, matte, strips with invisible seams"),
    ("duvar_kagidi", "seyrek_bitki", "Seyrek bitki", "#cbd0c0",
     "sparse botanical wallpaper, delicate hand-drawn sage-green leaf sprigs scattered widely on a pale cream background, matte paper, repeat of about 40 cm"),
    ("duvar_kagidi", "soft_geometrik", "Soft geometrik", "#d8d1c6",
     "soft geometric wallpaper, large low-contrast beige and greige rounded arches and circles forming a repeating pattern, matte paper, repeat of about 30 cm"),
    # ---- mermer
    ("mermer", "bej_emperador", "Bej emperador", "#a67c58",
     "Emperador light marble, polished, warm beige-brown background with white and golden calcite veins, large 80x80 cm slabs with 1 mm tight joints"),
    ("mermer", "beyaz_marmara_zemin", "Beyaz Marmara zemin", "#e9e8e4",
     "white Marmara island marble floor tiles, honed finish, soft grey linear veining on bright white, 60x60 cm tiles with hairline joints"),
    ("mermer", "gri_damar", "Gri damarlı mermer", "#a8a8a6",
     "grey marble polished slab with dramatic white and dark grey flowing veins, 80 cm slabs, book-matched seam in the middle, hairline joint"),
    ("mermer", "honlanmis_beyaz", "Honlanmış beyaz", "#eceae5",
     "honed matte white marble, extremely soft and subtle pale grey clouding, 60x60 cm tiles, hairline joints, velvety non-reflective surface"),
    ("mermer", "krem_afyon", "Krem Afyon", "#e3d8c2",
     "cream Afyon marble polished, warm ivory background with faint beige clouds and thin golden veins, 60x60 cm tiles, hairline joints"),
    ("mermer", "siyah_marquina", "Siyah Marquina", "#1e1e20",
     "black Marquina marble polished, deep jet-black background with thin crisp white lightning-like veins, 80 cm slab, hairline joint"),
    # ---- traverten
    ("traverten", "acik_kahve", "Açık kahve traverten", "#c2a37b",
     "light brown travertine, vein-cut, honed finish, horizontal banded structure with small natural pores, 40x80 cm tiles, 2 mm joints"),
    ("traverten", "antik_bej", "Antik bej traverten", "#d4c3a0",
     "antique beige tumbled travertine, rough weathered surface with open pores and softly rounded edges, random-size French pattern tiles, sandy joints"),
    ("traverten", "sicak_gri", "Sıcak gri traverten", "#b9b0a2",
     "warm grey travertine, honed matte finish, subtle horizontal vein bands in greige tones, 40x80 cm tiles, 2 mm joints"),
    ("traverten", "bej_honlanmis", "Bej honlanmış traverten", "#d9c9a8",
     "beige honed travertine, smooth matte surface with fine natural pores left unfilled, vein-cut linear striping, 60x60 cm tiles, 2 mm joints"),
    ("traverten", "krem_dolgulu", "Krem dolgulu traverten", "#e6dbbf",
     "cream filled travertine, pores filled with matching resin so the surface is smooth, light ivory with soft linear striations, 60x60 cm tiles, hairline joints"),
    ("traverten", "cilali_krem", "Cilalı krem traverten", "#e8dcc2",
     "polished cream travertine with a glossy mirror-like surface, warm ivory tones with gentle brown banding, 60x60 cm tiles, hairline joints"),
    # ---- doğal taş
    ("dogal_tas", "andezit_gri", "Andezit gri", "#7f7e7b",
     "grey andesite natural stone, flamed rough surface, fine dark speckles, 30x60 cm cut tiles, 4 mm mortar joints"),
    ("dogal_tas", "arduvaz", "Arduvaz", "#4a4e53",
     "dark slate stone, natural cleft surface with subtle layered ridges, charcoal with rusty undertones, irregular rectangular slabs, narrow joints"),
    ("dogal_tas", "bazalt_koyu", "Bazalt koyu", "#363739",
     "dark basalt stone, honed fine-grained surface in near-black grey with tiny pores, 30x60 cm tiles, 3 mm joints"),
    ("dogal_tas", "kirec_bej", "Kireç bej", "#d1c4a3",
     "beige limestone ashlar blocks, softly brushed surface with faint fossil marks, 30x60 cm blocks in a running bond, 3 mm joints"),
    ("dogal_tas", "moloz_rustik", "Moloz rustik", "#9a8f7e",
     "rustic rubble stone wall, irregular hand-laid fieldstones in mixed grey, ochre and brown, thick recessed lime mortar joints, rough three-dimensional surface"),
    ("dogal_tas", "kumtasi_sicak", "Kumtaşı sıcak", "#c4a47c",
     "warm sandstone, fine sandy grain surface with soft horizontal strata in honey and tan tones, 30x60 cm blocks, narrow joints"),
    # ---- tezgâh taşı
    ("tezgah_tasi", "gri_damarli_kuvars", "Gri damarlı kuvars", "#c9c9c7",
     "engineered quartz countertop in soft white-grey with fine grey marble-like veining, polished surface, a seamless slab with no joints"),
    ("tezgah_tasi", "kirik_beyaz_granit", "Kırık beyaz granit", "#dedad2",
     "off-white granite countertop, polished, with fine grey and black speckles in a dense even pattern, seamless slab, no joints"),
    # ---- lake
    ("lake", "antrasit", "Antrasit lake", "#3a3c40",
     "matte anthracite grey lacquered cabinet door surface, velvety soft-touch finish, completely smooth, a thin 3 mm gap between two flat panel doors"),
    ("lake", "beyaz_parlak", "Beyaz parlak lake", "#f5f5f3",
     "high-gloss white lacquered cabinet front, mirror-like finish with soft reflections, perfectly smooth, thin 3 mm gap between two flat panel doors"),
    ("lake", "siyah_parlak", "Siyah parlak lake", "#141416",
     "high-gloss black lacquered panel, deep mirror-like reflections, perfectly smooth, thin 3 mm gap between two flat panel doors"),
    ("lake", "krem", "Krem lake", "#e8dfcb",
     "matte cream lacquered cabinet surface, soft satin finish, perfectly smooth, thin 3 mm gap between two flat panel doors"),
    ("lake", "soft_gri", "Soft gri lake", "#bdbcb8",
     "matte soft light-grey lacquered cabinet surface, velvety finish, perfectly smooth, thin 3 mm gap between two flat panel doors"),
    # ---- ahşap kapak
    ("ahsap_kapak", "mese_kapak", "Meşe kapak", "#b08657",
     "natural oak veneer door panel, vertical straight grain, matte clear lacquer, a 3 mm gap line between two vertical panels, fine pores visible"),
    # ---- beton
    ("beton", "antrasit_brut", "Antrasit brüt beton", "#55575a",
     "dark anthracite fair-faced raw concrete, cast in plywood formwork with visible board marks, tie holes in a 60 cm grid, small air pockets, cloudy mottling"),
    ("beton", "beyaz_beton", "Beyaz beton", "#dcdcd8",
     "white architectural concrete, very smooth cast surface with a faint cloudy tone, a few tiny pores, subtle panel joints every 120 cm"),
    ("beton", "brut_orta", "Brüt orta beton", "#8e8e8a",
     "medium grey exposed concrete, board-formed with visible wood grain imprint, horizontal formwork lines, tie holes, weathered patchy tones"),
    ("beton", "mikrosiment_bej", "Mikrosiment bej", "#c9bba5",
     "beige microcement, hand-trowelled seamless surface with soft cloudy tonal variation and faint trowel marks, no joints"),
    ("beton", "brut_acik", "Brüt açık beton", "#b0b0ab",
     "light grey fair-faced concrete, smooth formwork finish with fine bleed marks and small pores, subtle horizontal panel joints, tie holes"),
    ("beton", "mikrosiment_gri", "Mikrosiment gri", "#8f9090",
     "grey microcement, seamless hand-applied surface with soft clouded tonal variation and delicate trowel movement, no joints"),
    # ---- tuğla
    ("tugla", "beyaz_badana", "Beyaz badanalı tuğla", "#e7e3da",
     "whitewashed brick wall, red clay bricks painted with thin white lime wash so the brick texture shows through, standard 21x6.5 cm bricks in running bond, 10 mm recessed joints"),
    ("tugla", "gri_tugla", "Gri tuğla", "#8b8b88",
     "grey face brick, slightly textured matte surface with subtle colour variation, 21x6.5 cm in running bond, light grey 10 mm mortar joints"),
    ("tugla", "klasik_kirmizi", "Klasik kırmızı tuğla", "#a24a33",
     "classic red clay brick masonry, rustic warm red with darker burnt spots, 21x6.5 cm bricks in running bond, 10 mm cement-grey mortar joints"),
    ("tugla", "klinker_antrasit", "Klinker antrasit", "#43413f",
     "anthracite clinker brick cladding, dark glazed charcoal bricks with slight sheen and ceramic variation, slim 24x7 cm format in running bond, dark grey 8 mm joints"),
    ("tugla", "sari_tugla", "Sarı tuğla", "#d1b46a",
     "yellow buff clay brick, warm straw-yellow with soft brown flashing, 21x6.5 cm in running bond, 10 mm light mortar joints"),
    ("tugla", "koyu_kahve", "Koyu kahve tuğla", "#5c3a2c",
     "dark brown brick, deep chocolate and aubergine tones with subtle sand-faced texture, 21x6.5 cm in running bond, dark 10 mm mortar joints"),
    # ---- cam
    ("cam", "bronz_tint", "Bronz tint cam", "#8a6a4e",
     "bronze tinted architectural glass pane seen from the front, smooth reflective surface with soft sky reflections, thin dark aluminium mullion frame at the edges"),
    ("cam", "gri_tint", "Gri tint cam", "#6c7176",
     "grey tinted architectural glass pane seen from the front, smooth surface with soft reflections of sky and clouds, thin dark mullion frame"),
    ("cam", "buzlu_beyaz", "Buzlu beyaz cam", "#e1e5e6",
     "frosted white acid-etched glass pane, uniform fine satin translucent surface that diffuses light, no reflections, thin aluminium frame at the edge"),
    ("cam", "yesil_tint", "Yeşil tint cam", "#6f8f86",
     "green tinted architectural glass pane seen from the front, smooth surface with soft sky reflections, subtle blue-green hue, thin dark mullion frame"),
    ("cam", "seffaf", "Şeffaf cam", "#c9dbe0",
     "clear transparent float glass pane with a faint green edge tint and soft subtle reflections, seen from the front against a neutral light backdrop, thin frame"),
    # ---- kumaş & deri
    ("kumas_deri", "bej_keten", "Bej keten", "#cdbfa6",
     "natural beige linen upholstery fabric, visible irregular slub weave with fine horizontal and vertical threads, soft matte textile"),
    ("kumas_deri", "gri_kadife", "Gri kadife", "#7a7b7f",
     "close-up of plain medium-grey velvet upholstery fabric, evenly dense soft short pile with a uniform fine sheen, smooth and clean"),
    ("kumas_deri", "siyah_deri", "Siyah deri", "#1c1b1c",
     "black genuine leather upholstery, fine natural pebbled grain, soft satin sheen, subtle creases"),
    ("kumas_deri", "kahve_deri", "Kahve deri", "#6b4128",
     "cognac brown leather upholstery, natural grain with patina and gentle wear marks, soft satin sheen, a fine stitched seam across the sample"),
    # ---- epoksi
    ("epoksi", "acik_beton_gri", "Açık beton gri epoksi", "#b6b6b2",
     "light concrete-grey epoxy floor, seamless self-levelling coating with a smooth satin finish and faint cloudy mottling, no joints"),
    ("epoksi", "antrasit_parlak", "Antrasit parlak epoksi", "#37393c",
     "glossy dark anthracite grey epoxy floor surface, seamless high-gloss coating with only soft blurred light gradients, nothing reflected, perfectly clean uniform surface, no joints"),
    ("epoksi", "gri_saten", "Gri saten epoksi", "#9c9d9b",
     "mid-grey satin epoxy floor, seamless smooth uniform coating with a soft sheen, very subtle even tone, no joints"),
    ("epoksi", "beyaz", "Beyaz epoksi", "#eeeeeb",
     "white epoxy floor, seamless smooth coating with a soft sheen and subtle reflections, no joints"),
    ("epoksi", "koyu_gri", "Koyu gri epoksi", "#585a5d",
     "dark grey epoxy floor, seamless semi-gloss coating with a faintly mottled industrial look, no joints"),
    # ---- dış cephe (v2 listesinden)
    ("dis_cephe", "tugla", "Kırmızı tuğla", "#a4472f",
     "red clay brick facade masonry, 21x6.5 cm bricks in running bond, slightly irregular warm red tones, 10 mm grey mortar joints"),
    ("dis_cephe", "klinker", "Klinker tuğla", "#7a3b2a",
     "dark brown clinker brick cladding, glazed deep brown bricks with subtle sheen, slim format in running bond, dark 8 mm joints"),
    ("dis_cephe", "beyaz_tugla", "Beyaz tuğla", "#e8e4dc",
     "white painted brick masonry, 21x6.5 cm bricks in running bond, slightly rough painted texture, recessed 10 mm joints"),
    ("dis_cephe", "traverten", "Traverten", "#d8c7a6",
     "beige travertine facade cladding panels, vein-cut with small pores, 40x80 cm panels, 5 mm open joints"),
    ("dis_cephe", "andezit", "Andezit taş", "#8c8a85",
     "grey andesite natural stone cladding with a rough split-face texture, irregular rectangular pieces, narrow mortar joints"),
    ("dis_cephe", "kesme_tas", "Kesme taş", "#cbb894",
     "cut limestone ashlar blocks in warm cream, brushed surface, 30x60 cm blocks in running bond, 4 mm joints"),
    ("dis_cephe", "bazalt", "Bazalt", "#3d3e40",
     "dark basalt stone cladding, honed near-black grey tiles with fine pores, 30x60 cm, 4 mm joints"),
    ("dis_cephe", "kayrak", "Kayrak taşı", "#7d7466",
     "stacked slate stone veneer, narrow ledgestone strips in grey-brown with rough layered edges, tightly packed, no visible mortar"),
    ("dis_cephe", "siva", "Beyaz sıva", "#f2efe8",
     "smooth white painted exterior plaster, fine sand texture, perfectly uniform, no joints"),
    ("dis_cephe", "krem_boya", "Krem dış boya", "#ead9b8",
     "cream coloured exterior painted render, fine sand-textured finish, uniform, no joints"),
    ("dis_cephe", "grenli_siva", "Grenli mantolama", "#ddd6c8",
     "scratch-coat insulation render in light beige, fine granular scratched texture with horizontal grain, no joints"),
    ("dis_cephe", "beton", "Brüt beton", "#9a9a95",
     "exposed fair-faced architectural concrete with formwork tie holes in a regular grid and subtle board marks, mid grey"),
    ("dis_cephe", "kompozit", "Kompozit antrasit", "#3c4046",
     "anthracite grey aluminium composite facade panels, flat satin finish, 1.2x3 m panels separated by thin 15 mm shadow joints"),
    ("dis_cephe", "kompozit_gumus", "Kompozit gümüş", "#b9bcc0",
     "silver metallic aluminium composite panels, brushed sparkle finish, 1.2x3 m panels with thin 15 mm shadow joints"),
    ("dis_cephe", "hpl_ahsap", "HPL ahşap görünüm", "#a0703f",
     "wood-look HPL facade panels in warm oak, vertical grain print, 18 cm wide boards with thin 8 mm open joints"),
    ("dis_cephe", "ahsap_lambri", "Ahşap lambri", "#9c6b3f",
     "horizontal natural timber cladding boards, warm brown cedar-like grain, 14 cm boards with small shadow gaps"),
    ("dis_cephe", "seramik_cephe", "Seramik cephe", "#c7c2b8",
     "large ceramic facade tiles in light grey stone look, 60x120 cm, 6 mm joints"),
    ("dis_cephe", "terrakota", "Terrakota panel", "#b8643f",
     "terracotta baguette facade panels, warm orange-brown extruded rods arranged vertically with small gaps, matte clay finish"),
    ("dis_cephe", "corten", "Corten çelik", "#8a4a26",
     "weathered corten steel panels, rich rust-orange patina with mottled dark brown variation, flat panels with thin shadow joints"),
    ("dis_cephe", "perfore", "Perfore metal", "#5d6166",
     "perforated dark grey metal screen panel with a regular grid of round holes, matte powder-coated finish, the dark backdrop visible through the holes"),
    ("dis_cephe", "cam_cephe", "Giydirme cam", "#7d97a6",
     "structural glazed curtain wall glass, reflective blue-grey with soft sky reflections, thin black silicone joints dividing 1.5x3 m panes"),
]

# v2 uyumluluğu: eski düz id'ler (iç mekân öğeleri) -> istem
LEGACY = {
    "ic_boya": "smooth matte warm white interior paint",
    "kirec": "hand-troweled lime plaster with subtle texture",
    "mikro_beton": "seamless microcement wall finish",
    "ahsap_cita": "vertical oak slat acoustic wall panels",
    "calacatta": "Calacatta marble slabs with bold gold-grey veins",
    "beton_seramik": "large concrete-look porcelain wall tiles",
    "metro": "white subway tiles with thin grey grout",
    "zellige": "glossy green handmade zellige tiles",
    "duvar_kagidi": "linen texture wallpaper in warm beige",
    "laminat": "natural oak laminate flooring planks",
    "parke": "herringbone oak parquet",
    "ceviz_parke": "dark walnut wide plank flooring",
    "seramik": "large format light grey porcelain tiles",
    "afyon": "polished Afyon white marble floor",
    "traverten_zemin": "honed travertine floor tiles",
    "terrazzo": "light terrazzo with small colored stone chips",
    "epoksi": "seamless light grey epoxy floor",
    "hali": "soft wall-to-wall carpet in greige",
    "lake_beyaz": "matte white lacquer",
    "lake": "matte sage green lacquer",
    "lake_antrasit": "matte anthracite lacquer",
    "ahsap": "natural oak wood veneer",
    "ceviz": "dark walnut wood veneer",
    "mermer": "polished white Carrara marble with grey veins",
    "granit": "polished black granite",
    "paslanmaz": "brushed stainless steel",
}

# v2 /api/bilgi "malzemeler" için eski kategori adları
LEGACY_LISTE = [
    # (id, ad, renk, kategori)
    ("ic_boya", "Saten boya", "#f4f1ea", "İç duvar"), ("kirec", "Kireç sıva", "#e6ddcf", "İç duvar"),
    ("mikro_beton", "Mikro beton", "#a9a59d", "İç duvar"), ("ahsap_cita", "Ahşap çıta panel", "#9a6a3d", "İç duvar"),
    ("calacatta", "Calacatta mermer", "#efece6", "İç duvar"),
    ("beton_seramik", "Beton görünümlü seramik", "#8f8d88", "İç duvar"),
    ("metro", "Metro karo", "#f0eee9", "İç duvar"), ("zellige", "Zellige", "#4f7a6b", "İç duvar"),
    ("duvar_kagidi", "Keten duvar kâğıdı", "#d9cfbf", "İç duvar"),
    ("laminat", "Meşe laminat", "#b5875a", "Zemin"), ("parke", "Balıksırtı parke", "#b07f4f", "Zemin"),
    ("ceviz_parke", "Ceviz parke", "#5c3b27", "Zemin"), ("seramik", "Büyük seramik", "#c9c6c0", "Zemin"),
    ("afyon", "Afyon beyaz mermer", "#efeeea", "Zemin"), ("traverten_zemin", "Traverten zemin", "#d6c4a2", "Zemin"),
    ("terrazzo", "Terrazzo", "#d9d2c5", "Zemin"), ("epoksi", "Epoksi", "#b3b1ac", "Zemin"),
    ("hali", "Halı", "#a39a8c", "Zemin"),
    ("lake_beyaz", "Beyaz mat lake", "#f3f2ee", "Dolap & tezgâh"), ("lake", "Adaçayı mat lake", "#8a9a86", "Dolap & tezgâh"),
    ("lake_antrasit", "Antrasit lake", "#3b3d40", "Dolap & tezgâh"), ("ahsap", "Meşe kaplama", "#a87a4c", "Dolap & tezgâh"),
    ("ceviz", "Ceviz kaplama", "#5a3a26", "Dolap & tezgâh"), ("mermer", "Beyaz mermer", "#ece9e2", "Dolap & tezgâh"),
    ("granit", "Siyah granit", "#2c2c2e", "Dolap & tezgâh"), ("paslanmaz", "Paslanmaz çelik", "#b4b7ba", "Dolap & tezgâh"),
]

SWATCH_SABLON = ("Top-down orthographic flat close-up photograph of a material sample: {p}. Evenly lit with soft "
                 "diffuse light, no shadows, sharp focus, the material fills the entire square frame edge to "
                 "edge, seamless tileable look, no objects, no furniture, no people, no text, no watermark, "
                 "no border.")
SWATCH_SABLON_CAM = ("Front-on flat view of a sample: {p}. Neutral soft light grey studio backdrop behind it, "
                     "evenly lit, the sample fills the entire square frame edge to edge, no objects, no "
                     "people, no text, no watermark.")


def _mal(m):
    kat, mid, ad, renk, istem = m
    return {"id": f"{kat}/{mid}", "kategori_id": kat, "kategori": KATEGORI_AD[kat], "ad": ad,
            "renk": renk, "prompt": istem,
            "dosya": f"malzeme/{kat}/{mid}.webp"}


MALZEME_LISTESI = [_mal(m) for m in _M]
_ID = {m["id"]: m for m in MALZEME_LISTESI}
# eski düz id'ler: dis_cephe öğeleri (tugla, klinker, ...) kısa adla da çözümlenir
_KISA = {m["id"].split("/", 1)[1]: m for m in MALZEME_LISTESI if m["kategori_id"] == "dis_cephe"}


def swatch_istemi(m):
    sablon = SWATCH_SABLON_CAM if m["kategori_id"] == "cam" else SWATCH_SABLON
    return sablon.format(p=m["prompt"])


def varlik_yolu(dosya):
    """Yalnızca varliklar/ altında ve var olan dosya -> Path, yoksa None."""
    if not dosya:
        return None
    y = VARLIK / dosya
    if y.is_file():
        return y
    png = y.with_suffix(".png")
    return png if png.is_file() else None


def bul(malzeme_id):
    """malzeme_id -> (istem, swatch_yolu|None, ad). Bilinmiyorsa (None, None, None)."""
    mid = (malzeme_id or "").strip()
    if not mid:
        return None, None, None
    m = _ID.get(mid) or _KISA.get(mid)
    if m:
        return m["prompt"], varlik_yolu(m["dosya"]), m["ad"]
    if mid in LEGACY:
        return LEGACY[mid], None, mid
    k = UK.bul(mid)
    if k and k["tur"] == "malzeme":
        return "the material shown in image 2: " + UK.istem(k), k["yol"], k["ad"]
    return None, None, None


# ------------------------------------------------------------------ stiller
# (id, Türkçe ad, İngilizce stil istemi, oturma odası görsel istemi için ek)
_S = [
    ("modern_minimal", "Modern minimal",
     "modern minimalist style: clean lines, uncluttered surfaces, a restrained neutral palette of white, "
     "light grey and pale oak, flat-panel handleless joinery, hidden lighting, very few accessories"),
    ("modern_sicak", "Modern sıcak",
     "warm modern style: soft contemporary shapes, warm oak and walnut wood, beige bouclé and linen textiles, "
     "terracotta and caramel accents, warm indirect lighting, cozy yet clean"),
    ("iskandinav", "İskandinav",
     "Scandinavian style: bright airy white walls, light birch and pine wood, pale grey and soft pastel "
     "textiles, simple functional furniture, wool throws, plenty of natural daylight and greenery"),
    ("klasik", "Klasik",
     "classic style: symmetric layout, wall wainscoting and cornice mouldings, tufted upholstered sofas, "
     "carved dark wood furniture, a crystal chandelier, rich burgundy and gold fabrics, a Persian rug"),
    ("avangart", "Avangart",
     "avant-garde style: bold sculptural furniture, unexpected curved forms, striking contrast colours, "
     "artistic statement lighting, mixed daring materials such as lacquer, metal and resin"),
    ("neo_klasik", "Neo klasik",
     "neo-classical style: light panelled walls with slim mouldings, soft ivory and greige palette, "
     "elegant curved-leg furniture, brass details, a modern take on classic symmetry and refined elegance"),
    ("rustik", "Rustik",
     "rustic style: exposed wooden beams, reclaimed wood furniture, natural stone fireplace, "
     "handwoven textiles, earthy brown and green palette, wrought iron details, warm cabin-like mood"),
    ("endustriyel", "Endüstriyel",
     "industrial style: exposed concrete and brick walls, black steel frames, leather sofa, "
     "reclaimed wood tables, Edison bulb pendants, metal shelving, dark moody palette"),
    ("akdeniz", "Akdeniz",
     "Mediterranean style: whitewashed textured plaster walls, terracotta floor tiles, arched openings, "
     "blue and sand-coloured accents, rattan and linen, olive branches, sun-drenched warm light"),
    ("luks", "Lüks",
     "luxury style: polished marble surfaces, brass and gold inlays, deep velvet upholstery, bespoke "
     "furniture, statement chandelier, rich jewel tones with cream, high-end hotel-like finish"),
    ("bohem", "Bohem",
     "bohemian style: layered kilim and patterned rugs, macramé and rattan, many plants, eclectic mix of "
     "colourful cushions and textiles, vintage wooden furniture, warm relaxed mood"),
]
STIL_LISTESI = [{"id": i, "ad": ad, "prompt": pr, "dosya": f"stil/{i}.webp"} for i, ad, pr in _S]
_STIL = {s["id"]: s for s in STIL_LISTESI}

STIL_GORSEL_SABLON = ("Photorealistic interior design photograph of a spacious living room in {p}. "
                      "Sofa seating area, coffee table, window, balanced wide composition, eye-level view, "
                      "natural soft light, professional interior photography, no text, no watermark.")


def stil_bul(stil_id):
    """-> (stil_istemi, gorsel_yolu|None, ad) ya da (None, None, None)."""
    s = _STIL.get(stil_id or "")
    if not s:
        k = UK.bul(stil_id)
        if k and k["tur"] == "stil":
            return UK.istem(k), k["yol"], k["ad"]
        return None, None, None
    return s["prompt"], varlik_yolu(s["dosya"]), s["ad"]


def stil_gorsel_istemi(s):
    return STIL_GORSEL_SABLON.format(p=s["prompt"])


# ------------------------------------------------------------------ /api/bilgi görünümü
def _url(dosya):
    y = varlik_yolu(dosya)
    if not y:
        return None
    return "/api/varlik/" + y.relative_to(VARLIK).as_posix()


# ------------------------------------------------------------------ mobilya / nesne
MOBILYA_KATEGORILER = ["Oturma", "Masa", "Yatak odası", "Depolama", "Mutfak", "Aydınlatma", "Dekor", "Dış mekân"]
# (kategori, id, Türkçe ad, İngilizce ürün tarifi)
_MB = [
    ("Oturma", "ucli_koltuk", "Üçlü koltuk", "a modern three-seater fabric sofa in light grey with slim wooden legs"),
    ("Oturma", "kose_koltuk", "Köşe koltuk", "a large L-shaped corner sofa in warm beige bouclé fabric with deep cushions"),
    ("Oturma", "berjer", "Berjer", "a classic upholstered wingback armchair in mustard velvet with wooden legs"),
    ("Oturma", "puf", "Puf", "a round upholstered pouf ottoman in cream bouclé"),
    ("Masa", "yemek_masasi", "Yemek masası", "a rectangular six-seat solid walnut dining table with tapered legs"),
    ("Masa", "orta_sehpa", "Orta sehpa", "a round oak coffee table with a low profile and a lower shelf"),
    ("Masa", "yan_sehpa", "Yan sehpa", "a small round side table with a black metal frame and a marble top"),
    ("Masa", "calisma_masasi", "Çalışma masası", "a minimalist white and oak writing desk with two drawers"),
    ("Yatak odası", "cift_kisilik_yatak", "Çift kişilik yatak", "a double bed with an upholstered grey headboard and neatly made white linen bedding"),
    ("Yatak odası", "tek_kisilik_yatak", "Tek kişilik yatak", "a single bed with a light wooden frame and neatly made bedding"),
    ("Yatak odası", "komodin", "Komodin", "a small two-drawer oak bedside table with slim legs"),
    ("Yatak odası", "gardirop", "Gardırop", "a tall white wardrobe with sliding mirrored doors"),
    ("Depolama", "tv_unitesi", "TV ünitesi", "a low long walnut TV unit with closed cabinet doors and open shelves"),
    ("Depolama", "kitaplik", "Kitaplık", "a tall open bookshelf in oak with black metal frame, filled with books"),
    ("Depolama", "konsol", "Konsol", "a slim console table with a brass frame and a smoked glass top"),
    ("Mutfak", "mutfak_adasi", "Mutfak adası", "a kitchen island with a white quartz top and matte grey cabinets"),
    ("Mutfak", "bar_taburesi", "Bar taburesi", "a tall bar stool with a black metal frame and a wooden seat"),
    ("Aydınlatma", "sarkit_avize", "Sarkıt avize", "a modern pendant chandelier with brass arms and opal glass globes"),
    ("Aydınlatma", "lambader", "Lambader", "a tall arc floor lamp with a marble base and a brass arm"),
    ("Aydınlatma", "abajur", "Abajur", "a table lamp with a ceramic base and a linen lampshade"),
    ("Dekor", "buyuk_saksi_bitki", "Büyük saksılı bitki", "a large fiddle-leaf fig plant in a round ceramic pot"),
    ("Dekor", "hali", "Halı", "a large rectangular wool area rug in beige with a subtle geometric pattern"),
    ("Dekor", "tablo", "Tablo", "a large framed abstract painting with a thin black frame"),
    ("Dekor", "perde", "Perde", "a pair of floor-length linen curtains in off-white with a curtain rod"),
    ("Dış mekân", "bahce_oturma_grubu", "Bahçe oturma grubu", "a garden lounge set of a rattan sofa, two armchairs and a coffee table with cushions"),
    ("Dış mekân", "sezlong", "Şezlong", "a teak sun lounger with a white cushion"),
    ("Dış mekân", "semsiye", "Şemsiye", "a large cantilever garden parasol in sand colour, opened"),
    ("Dış mekân", "saksi_agac", "Saksılı ağaç", "a potted olive tree in a large terracotta planter"),
]
MOBILYA_LISTESI = [{"id": i, "kategori": k, "ad": ad, "prompt": pr, "dosya": f"mobilya/{i}.webp"}
                   for k, i, ad, pr in _MB]
_MOB = {m["id"]: m for m in MOBILYA_LISTESI}
MOBILYA_SABLON = ("Professional studio product photograph of {p}. A single item centered on a seamless pure "
                  "white background, full item visible, soft even studio lighting with a faint contact shadow, "
                  "sharp focus, no other objects, no people, no text, no watermark.")


def mobilya_gorsel_istemi(m):
    return MOBILYA_SABLON.format(p=m["prompt"])


def mobilya_bul(mobilya_id):
    """-> (urun_tarifi, gorsel_yolu|None, ad) ya da (None, None, None)."""
    m = _MOB.get(mobilya_id or "")
    if m:
        return m["prompt"], varlik_yolu(m["dosya"]), m["ad"]
    k = UK.bul(mobilya_id)
    if k and k["tur"] == "mobilya":
        return UK.istem(k), k["yol"], k["ad"]
    return None, None, None


def kutuphane_gorunumu():
    ml = [{"id": m["id"], "ad": m["ad"], "kategori": m["kategori"], "kategori_id": m["kategori_id"],
           "renk": m["renk"], "gorsel": _url(m["dosya"]), "kaynak": "hazir"} for m in MALZEME_LISTESI]
    sl = [{"id": s["id"], "ad": s["ad"], "gorsel": _url(s["dosya"]), "kaynak": "hazir"} for s in STIL_LISTESI]
    mo = [{"id": m["id"], "ad": m["ad"], "kategori": m["kategori"], "gorsel": _url(m["dosya"]),
           "kaynak": "hazir"} for m in MOBILYA_LISTESI]
    for o in UK.liste():
        g = UK.gorunum(o)
        if o["tur"] == "malzeme":
            g.update(kategori_id="kullanici", renk="#bdbdbd")
            ml.append(g)
        elif o["tur"] == "stil":
            sl.append(g)
        else:
            mo.append(g)
    return {
        "kategoriler": [{"id": i, "ad": ad} for i, ad in KATEGORILER],
        "mobilya_kategoriler": MOBILYA_KATEGORILER,
        "malzeme": ml, "stil": sl, "mobilya": mo,
    }


def v2_malzemeler():
    """Eski /api/bilgi 'malzemeler' alanı: dış cephe öğeleri düz id ile + eski iç mekân öğeleri."""
    out = [{"id": m["id"].split("/", 1)[1], "ad": m["ad"], "renk": m["renk"], "kategori": "Dış cephe"}
           for m in MALZEME_LISTESI if m["kategori_id"] == "dis_cephe"]
    out += [{"id": i, "ad": ad, "renk": r, "kategori": k} for i, ad, r, k in LEGACY_LISTE]
    return out


if __name__ == "__main__":
    print(len(MALZEME_LISTESI), "malzeme,", len(STIL_LISTESI), "stil,", len(KATEGORILER), "kategori")


