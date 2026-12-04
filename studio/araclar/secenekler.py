# -*- coding: utf-8 -*-
"""Yerel Render Stüdyosu - v3 seçenek listeleri: Türkçe etiket + İngilizce model istemi parçası.

Her liste (id, etiket, istem) üçlüsüdür. /api/bilgi'ye yalnızca id+etiket gider (genel_gorunum).
"""

# --------------------------------------------------------------- ortak
ORAN = [("kaynak", "Girdi oranı"), ("1:1", "1:1"), ("4:3", "4:3"), ("16:9", "16:9"),
        ("4:5", "4:5"), ("3:4", "3:4"), ("9:16", "9:16")]

# --------------------------------------------------------------- sahne
BAGLAM = [("ic", "İç mekân", ""), ("dis", "Dış mekân", "")]

ARKA_PLAN = [
    ("yok", "Değiştirme", ""),
    ("cadde_mahalle", "Cadde / mahalle",
     "a lively Turkish city street neighbourhood with mid-rise apartment buildings, pavements, shop fronts, "
     "parked cars and street trees"),
    ("plaza_finans", "Plaza / finans merkezi",
     "a modern financial district with tall glass office towers, plazas and wide boulevards"),
    ("site_bulvar", "Site bulvarı",
     "a landscaped gated housing estate boulevard with lawns, tall trees, neat paved paths and "
     "neighbouring apartment blocks"),
    ("sahil_marina", "Sahil / marina",
     "a seaside promenade and marina with yachts, calm blue sea, palm trees and a bright horizon"),
    ("ege_zeytinlik", "Ege zeytinliği",
     "an Aegean hillside with old olive groves, dry golden grass, stone walls and a hazy blue sea in the distance"),
    ("akdeniz_palmiye", "Akdeniz palmiye",
     "a Mediterranean coastal setting with tall palm trees, pines, bougainvillea and glimpses of turquoise sea"),
    ("vadi_tepe", "Vadi / tepe manzarası",
     "a wide green valley with rolling hills and distant mountains under a big open sky"),
    ("orman_yesillik", "Orman / yeşillik",
     "a dense green forest of tall pine and plane trees with soft light filtering through the foliage"),
    ("site_ici_avlu", "Site içi avlu",
     "a quiet landscaped inner courtyard of a housing complex with a water feature, benches, trees and "
     "flower beds between apartment blocks"),
]
# v2 uyumluluğu (eski anahtarlar)
ARKA_PLAN_V2 = {
    "istanbul_mahalle": ("a dense Istanbul neighbourhood with typical mid-rise apartment buildings, narrow "
                         "streets, balconies, satellite dishes and a glimpse of the Bosphorus hills",
                         "İstanbul mahallesi"),
    "site_peyzaj": ("a landscaped gated housing complex with lawns, tall trees, playgrounds and walking paths",
                    "Peyzajlı konut sitesi"),
    "ege_avlu": ("an Aegean-style stone courtyard setting with whitewashed walls, bougainvillea, olive trees "
                 "and warm stone paving", "Ege avlusu"),
    "anadolu_kasaba": ("an Anatolian small-town setting with low traditional houses, poplar trees, a mosque "
                       "minaret in the distance and rolling hills", "Anadolu kasabası"),
    "sehir_merkezi": ("a busy Turkish city centre with tall modern buildings, shop fronts, streetlights and "
                      "traffic", "Şehir merkezi"),
    "deniz_kiyisi": ("a Turkish seaside setting with the sea and horizon behind, palm and pine trees, a "
                     "promenade and sandy shore", "Deniz kıyısı"),
}

ISIK_DOGAL = [
    ("yok", "Değiştirme", ""),
    ("gunesli", "Güneşli", "bright sunny daylight, clear blue sky, crisp natural shadows, clean white balance"),
    ("bulutlu", "Bulutlu", "overcast sky, soft diffuse daylight, gentle shadows, muted calm tones"),
    ("gece", "Gece", "night time, dark night sky, the space lit only by artificial lights glowing warmly"),
    ("gun_batimi", "Gün batımı",
     "sunset golden hour, warm orange-pink light, low sun, long soft shadows, glowing sky"),
]
ISIK_YAPAY = [
    ("sarkit", "Sarkıt avize", "decorative pendant lights hanging and switched on"),
    ("spot", "Spot ışık", "recessed ceiling spotlights switched on, creating soft pools of light"),
    ("gizli", "Gizli (kaçak) ışık", "hidden indirect cove lighting along the ceiling edges giving a soft warm glow"),
    ("lineer_led", "Lineer LED", "slim linear LED strips switched on, crisp thin lines of light"),
    ("aplik", "Aplik", "wall sconces switched on, casting warm light on the walls"),
]
STIL_SAHNE = [
    ("yok", "Değiştirme", ""),
    ("modern", "Modern", "modern contemporary styling with clean lines and a neutral palette"),
    ("minimalist", "Minimalist", "minimalist styling, uncluttered, very few objects, calm neutral tones"),
    ("endustriyel", "Endüstriyel", "industrial styling with exposed concrete, black metal and dark leather"),
    ("klasik", "Klasik", "classic styling with moulded details, symmetry and rich traditional fabrics"),
    ("art_deco", "Art Deco", "Art Deco styling with geometric brass inlays, velvet and glossy dark surfaces"),
    ("iskandinav", "İskandinav", "Scandinavian styling with light birch wood, white walls and soft textiles"),
    ("rustik", "Rustik", "rustic styling with natural timber, stone and handwoven textiles"),
    ("bohem", "Bohem", "bohemian styling with layered rugs, rattan, plants and colourful textiles"),
    ("japandi", "Japandi", "Japandi styling combining Japanese minimalism and Scandinavian warmth, low furniture, "
                           "natural oak and muted earth tones"),
    ("biyofilik", "Biyofilik", "biophilic styling with abundant indoor plants, living green walls and natural materials"),
]
RENK = [
    ("yok", "Değiştirme", ""),
    ("huzur", "Huzur", "a calming colour palette of soft sage green, pale blue and warm white"),
    ("enerjik", "Enerjik", "an energetic colour palette with vivid warm accents of orange, yellow and teal"),
    ("prestij", "Prestij", "a prestigious colour palette of deep navy, charcoal, cream and brass gold"),
    ("nese", "Neşe", "a cheerful playful colour palette of bright pastels and sunny yellow"),
    ("siklik", "Şıklık", "a chic sophisticated colour palette of black, white, taupe and soft gold"),
    ("doga", "Doğa", "a natural earthy colour palette of moss green, wood brown, stone beige and clay"),
]
YASAM = [
    ("yok", "Değiştirme", ""),
    ("bos", "Boş / sunum", "a clean, empty, staged presentation state with no personal belongings"),
    ("sabah", "Sabah", "a lived-in morning scene: breakfast things on the table, curtains open, fresh daylight"),
    ("aksam", "Akşam", "a cosy lived-in evening scene: lamps on, a throw on the sofa, tea cups, a relaxed atmosphere"),
    ("calisma", "Çalışma", "a working-day scene: laptop and papers on the desk, a coffee mug, focused daytime light"),
]
HAVA = [
    ("yok", "Değiştirme", ""),
    ("acik", "Açık", "clear weather, clean blue sky"),
    ("bulutlu", "Bulutlu", "overcast cloudy sky, soft diffuse light, no harsh shadows"),
    ("yagmurlu", "Yağmurlu", "rainy weather, falling rain streaks, wet glistening ground with puddles and "
                             "reflections, dark heavy clouds"),
    ("sisli", "Sisli", "thick fog and mist, low visibility, soft muted tones, distant objects fading"),
    ("karli", "Karlı", "snowy winter weather, snow covering the ground and roofs, falling snowflakes, bare "
                       "trees, cold white light"),
]
SEVIYE = [(0, "Yok"), (1, "Az"), (2, "Çok")]

# --------------------------------------------------------------- yazıdan render detayı
YAZI_YAPI = [
    ("villa", "Villa", "a single contemporary private villa"),
    ("villa_sitesi", "Villa sitesi", "a gated villa estate of several detached villas"),
    ("apartman", "Apartman", "a residential apartment building"),
    ("bloklu_site", "Bloklu site", "a gated housing complex made of several apartment blocks"),
    ("ticari", "Ticari yapı", "a commercial building"),
]
YAZI_OLCEK = [
    ("tek", "Tek yapı", "shown as one single hero building"),
    ("site", "Site", "shown as a whole housing estate"),
    ("kentsel_blok", "Kentsel blok", "shown as an urban city block"),
    ("tepe", "Tepe yerleşimi", "shown as a hillside settlement terraced along a slope"),
]
YAZI_KONUM = [
    ("kent", "Kent", "in a Turkish city setting"),
    ("kirsal", "Kırsal", "in a rural countryside setting"),
    ("kiyi", "Kıyı", "on a Turkish coastline with the sea in view"),
    ("dag", "Dağ", "in a mountain setting with pine forest and peaks"),
]
YAZI_YERLESIM = [("organik", "Organik", "organically scattered following the terrain"),
                 ("duzenli", "Düzenli", "laid out in a regular orderly grid")]
YAZI_HAVUZ = [("yok", "Yok", ""), ("var", "Var", "with a swimming pool"),
              ("her_villada", "Her villada", "each villa has its own private swimming pool"),
              ("ortak", "Ortak", "a shared communal swimming pool in the centre")]
YAZI_BAHCE = [("yok", "Yok", ""), ("var", "Var", "with a landscaped private garden")]
YAZI_ZEMIN = [("yok", "Yok", ""), ("var", "Var", "with retail shops and a commercial ground floor")]
YAZI_CAM = [("az", "Az", "mostly solid facade with small punched windows (about 25 percent glazing)"),
            ("orta", "Orta", "balanced facade with about 50 percent glazing"),
            ("tam", "Tam cam", "almost fully glazed facade with floor-to-ceiling glass")]
YAZI_SOSYAL = [("sosyal_tesis", "Sosyal tesis", "a community clubhouse"),
               ("tenis", "Tenis kortu", "a tennis court"),
               ("basket", "Basketbol sahası", "a basketball court"),
               ("cocuk_parki", "Çocuk parkı", "a children's playground"),
               ("yuruyus", "Yürüyüş yolu", "a landscaped walking track")]
YAZI_OTOPARK = [("acik", "Açık otopark", "open surface car parking"),
                ("kapali", "Kapalı otopark", "a covered car park"),
                ("1", "1 araç / daire", "one car space per unit"),
                ("2", "2 araç / daire", "two car spaces per unit")]
YAZI_ISIK = [("ogle", "Öğle", "bright midday sun, clear blue sky, crisp shadows"),
             ("altin_saat", "Altın saat", "golden hour warm low sun, long soft shadows, glowing sky"),
             ("mavi_saat", "Mavi saat", "blue hour twilight sky with warmly lit windows and lamps"),
             ("bulutlu", "Bulutlu", "overcast soft diffuse daylight"),
             ("gece", "Gece", "night scene with the buildings lit from within and street lamps on")]
YAZI_PEYZAJ = [("akdeniz", "Akdeniz", "Mediterranean landscaping with olive trees, cypress, lavender and stone paving"),
               ("orman", "Orman", "lush forest-like landscaping with tall pines and plane trees"),
               ("modern_minimal", "Modern minimal", "modern minimalist landscaping with clipped lawns, "
                                                    "ornamental grasses and clean concrete paths"),
               ("park", "Park", "park-like landscaping with wide lawns, shade trees and flower beds"),
               ("kiyi", "Kıyı", "coastal landscaping with palms, tamarisk, sand-toned paving and dune grasses")]
YAZI_KAMERA = [("goz", "Göz hizası", "eye-level photograph from a street position"),
               ("hafif_yuksek", "Hafif yüksek", "slightly elevated camera about 5 m high looking at the buildings"),
               ("drone_genel", "Drone (genel)", "aerial drone view from about 60 m showing the whole development"),
               ("drone_tepe", "Drone (tepeden)", "high steep top-down-ish drone view at about 45 degrees from 120 m"),
               ("yakin_cephe", "Yakın cephe", "close view of the facade showing architectural details")]
YAZI_ODAK = [("havuz", "Havuz", "the swimming pool as the focal point"),
             ("bahce", "Bahçe", "the garden as the focal point"),
             ("cephe", "Cephe", "the facade design as the focal point"),
             ("cevre", "Çevre", "the surroundings and landscape as the focal point")]
YAZI_INSAN = {0: "no people", 1: "a few people", 2: "a moderate number of people", 3: "many people"}
YAZI_ARAC = {0: "no cars", 1: "a few cars", 2: "a moderate number of cars", 3: "many cars"}

# --------------------------------------------------------------- kamera / büyütme
KAMERA_ACI = [("kus_bakisi", "Kuş bakışı (drone)"), ("goz_hizasi", "Göz hizası (sokak)"),
              ("alcak_aci", "Alçak açı"), ("sola_don", "Sola 30° dön"), ("saga_don", "Sağa 30° dön"),
              ("yakin_plan", "Yakın plan detay"), ("genis_aci", "Geniş açı"),
              ("karsidan", "Karşıdan cephe")]
BUYUT_HEDEF = [("4k", "4K"), ("8k", "8K")]
BUYUT_YARATICILIK = [(0, "Sadık", "Yalnızca SeedVR2: detay eklemez, görüntüyü birebir korur"),
                     (1, "Dengeli", "Önce hafif malzeme detayı zenginleştirme, sonra SeedVR2"),
                     (2, "Yaratıcı", "Güçlü detay zenginleştirme (2 MP), sonra SeedVR2")]

# --------------------------------------------------------------- sihirli
SIHIRLI_TIP = [("site", "Site / konut kompleksi"), ("villa", "Villa"), ("apartman", "Apartman"),
               ("ticari_bina", "Ticari bina"),
               ("salon", "Salon / oturma odası"), ("mutfak", "Mutfak"), ("yatak_odasi", "Yatak odası"),
               ("banyo", "Banyo"), ("ic_mekan", "İç mekân (genel)"),
               ("restoran", "Restoran / kafe"), ("ofis", "Ofis"), ("magaza", "Mağaza"), ("lobi", "Lobi")]
SIHIRLI_GRUP = {"site": "dis", "villa": "dis", "apartman": "dis", "ticari_bina": "dis",
                "salon": "konut_ic", "mutfak": "konut_ic", "yatak_odasi": "konut_ic", "banyo": "konut_ic",
                "ic_mekan": "konut_ic",
                "restoran": "ticari_ic", "ofis": "ticari_ic", "magaza": "ticari_ic", "lobi": "ticari_ic"}
SIHIRLI_ISIK = [("altin_saat", "Altın saat"), ("gun_isigi", "Gün ışığı"), ("mavi_saat", "Mavi saat")]
# (id, ad, aciklama, kullanim)
SIHIRLI_ISIK_IC = [("ic_gun", "Gün ışığı", "Pencereden doğal ışık, ferah",
                    "Sosyal medya · İlan görseli · Güncel proje tanıtımı"),
                   ("ic_altin", "Altın saat", "İçeri vuran sıcak güneş",
                    "Dergi çekimi · Premium tanıtım · Sıcak, davetkâr hava"),
                   ("ic_aksam", "Akşam", "Lambalar açık, sıcak ve samimi",
                    "Konut satışı · Yaşam hissi · Sosyal medya"),
                   ("ic_gece", "Gece", "Yalnızca yapay ışık, dramatik",
                    "Otel / restoran sunumu · Aydınlatma tasarımı · Dramatik vitrin")]
SIHIRLI_ISIK_DIS = [("altin_saat", "Altın saat", "Sıcak gün batımı ışığı",
                     "Proje tanıtımı · Dergi / reklam görseli · Prestijli sunum"),
                    ("gun_isigi", "Gün ışığı", "Taze, temiz pazarlama ışığı",
                     "Sosyal medya · İlan görseli · Güncel proje tanıtımı"),
                    ("mavi_saat", "Mavi saat", "Sinematik gece atmosferi",
                     "Lansman · Afiş / billboard · Işıklandırma vurgusu")]

_RS_DIS = [
    ("foto", "Fotogerçekçi mimari fotoğraf",
     "straight professional architectural photography, natural colours, sharp and clean, tilt-shift corrected verticals"),
    ("sinematik", "Sinematik",
     "cinematic look with dramatic contrast, subtle film grain and a moody colour grade"),
    ("dergi", "Dergi kapağı",
     "high-end editorial magazine cover photograph, vibrant polished colours, perfect composition"),
]
_RS_IC = [
    ("foto", "Fotogerçekçi iç mekân fotoğrafı",
     "straight professional interior photography, natural colours, sharp, corrected verticals"),
    ("sinematik", "Sinematik",
     "cinematic look with soft dramatic contrast, subtle film grain and a warm moody colour grade"),
    ("dergi", "Dergi çekimi",
     "high-end interior design magazine photograph, polished styling, vibrant but natural colours"),
]

# Sorular için tip başına veri: ad, isik, tasarim_stili, atmosfer, insan (her biri 3 seçenek + onerilen)
_T = {
    "site": dict(
        ad="Site", dis=True,
        isik=([("gunduz", "Berrak gün ışığı", "fresh clear daylight, blue sky with soft white clouds, crisp shadows"),
               ("altin", "Altın saat", "golden hour low warm sun, long shadows, glowing sky, lit windows"),
               ("mavi", "Mavi saat", "blue hour twilight, warm lit windows and garden lamps glowing")], "altin"),
        tasarim=([("modern_peyzaj", "Modern düzenli peyzaj", "modern orderly landscaping with clipped hedges, lawn and geometric paths"),
                  ("doga_yesil", "Doğal, bol ağaçlı", "natural lush landscaping with many mature trees and informal planting"),
                  ("akdeniz", "Akdeniz bitkileri ve taş", "Mediterranean planting with olive, cypress, lavender and stone paving")], "modern_peyzaj"),
        atmosfer=([("canli", "Canlı site yaşamı", "an active lively community atmosphere on a pleasant day"),
                   ("sakin", "Sakin ve huzurlu", "a calm quiet peaceful atmosphere"),
                   ("prestij", "Prestijli ve bakımlı", "a prestigious immaculately maintained upscale atmosphere")], "prestij"),
        insan=([("aileler", "Aileler ve çocuklar", "families with children and people strolling or sitting on benches"),
                ("az", "Birkaç yaya", "just two or three pedestrians walking on the paths"),
                ("yok", "İnsansız", "no people, a calm empty scene")], "aileler")),
    "villa": dict(
        ad="Villa", dis=True,
        isik=([("gunduz", "Berrak gün ışığı", "fresh clear daylight, deep blue sky, crisp shadows"),
               ("altin", "Altın saat", "golden hour warm sunlight, long shadows, glowing sky, warm lit windows"),
               ("mavi", "Mavi saat", "blue hour twilight, villa and pool lights glowing warmly")], "altin"),
        tasarim=([("modern_kup", "Modern küp villa", "contemporary cubic villa surroundings with clean paving and sculptural plants"),
                  ("akdeniz_tas", "Akdeniz taş villa", "Mediterranean stone villa surroundings with terracotta, olive trees and bougainvillea"),
                  ("ahsap_tas", "Ahşap ve taş doğa", "natural timber and stone surroundings blending into pine forest")], "modern_kup"),
        atmosfer=([("tatil", "Tatil havası", "a relaxed holiday resort atmosphere"),
                   ("ozel", "Özel ve sakin", "a private serene secluded atmosphere"),
                   ("luks", "Lüks", "a luxurious high-end estate atmosphere")], "luks"),
        insan=([("havuz", "Havuz başında", "a couple relaxing by the pool and someone swimming"),
                ("bahce", "Bahçede aile", "a family enjoying the garden"),
                ("yok", "İnsansız", "no people, an empty serene scene")], "havuz")),
    "ic_mekan": dict(
        ad="İç mekân", dis=False,
        isik=([("pencere", "Pencereden gün ışığı", "soft natural daylight streaming through the windows"),
               ("sicak", "Sıcak akşam lambaları", "warm evening lamp light, cosy glow, windows dark blue outside"),
               ("gizli", "Yumuşak gizli aydınlatma", "soft hidden indirect lighting with a gentle even glow")], "pencere"),
        tasarim=([("modern", "Modern minimal", "modern minimal design, clean lines, neutral palette"),
                  ("sicak", "Sıcak doğal", "warm natural design with wood, linen and earthy tones"),
                  ("klasik", "Klasik şık", "classic elegant design with refined mouldings and rich fabrics")], "sicak"),
        atmosfer=([("yasanmis", "Yaşanmış ve samimi", "a lived-in cosy intimate atmosphere"),
                   ("ferah", "Ferah ve özenli", "an airy spacious carefully curated atmosphere"),
                   ("dergi", "Dergi çekimi gibi", "a perfectly staged magazine-shoot atmosphere")], "ferah"),
        insan=([("oturan", "Oturan biri", "one person sitting naturally in the space"),
                ("ayakta", "Ayakta biri", "one person standing or walking naturally in the space"),
                ("yok", "İnsansız", "no people")], "yok")),
    "restoran": dict(
        ad="Restoran", dis=False,
        isik=([("sarkit", "Sıcak sarkıt aydınlatma", "warm pendant lights over the tables, intimate glow"),
               ("gunduz", "Gün ışığı", "bright natural daylight through large windows, fresh and airy"),
               ("mum", "Mum ışığı ve loş", "dim candle-lit mood with low warm lighting and soft shadows")], "sarkit"),
        tasarim=([("bistro", "Modern bistro", "modern bistro design with clean lines, bentwood chairs and marble tables"),
                  ("rustik", "Rustik ahşap", "rustic wooden design with exposed brick, timber tables and iron details"),
                  ("luks", "Lüks restoran", "luxury fine-dining design with velvet seating, brass and white linen")], "bistro"),
        atmosfer=([("hareketli", "Hareketli ve kalabalık", "a busy lively dining atmosphere"),
                   ("samimi", "Samimi ve sıcak", "a warm intimate friendly atmosphere"),
                   ("sakin", "Sakin ve zarif", "a calm elegant relaxed atmosphere")], "samimi"),
        insan=([("dolu", "Masalar dolu", "most tables occupied by chatting guests and a waiter serving"),
                ("birkac", "Birkaç masa dolu", "a few tables occupied by guests"),
                ("bos", "Boş, servise hazır", "no guests, tables set and ready for service")], "birkac")),
    "mutfak": dict(
        ad="Mutfak", dis=False,
        isik=([("tezgah_led", "Tezgâh üstü LED", "bright LED under-shelf task lighting over the countertop plus soft ceiling light"),
               ("sarkit", "Yemek masası sarkıtı", "decorative pendant lights above the dining table or island, warm glow"),
               ("dolap_alti", "Dolap altı ışık", "warm strip light under the wall cabinets glowing across the backsplash and counter")], "tezgah_led"),
        tasarim=([("modern_mat", "Modern mat", "modern matte cabinetry with handleless fronts and a clean look"),
                  ("sicak_ahsap", "Sıcak ahşap", "warm natural wood kitchen with oak fronts and cosy accessories"),
                  ("country", "Klasik country", "classic country style kitchen with framed doors and open shelves")], "modern_mat"),
        atmosfer=([("ev", "Ev sıcaklığı", "a warm homely welcoming atmosphere"),
                   ("minimal", "Temiz ve minimal", "a clean tidy minimal atmosphere with nearly empty counters"),
                   ("aile", "Aile yemeği", "a family-meal atmosphere with food being prepared and a table half set")], "ev"),
        insan=([("hazirlayan", "Yemek hazırlayan", "a person preparing food at the counter"),
                ("kahvalti", "Kahvaltı masasında", "people having breakfast at the table"),
                ("yok", "İnsansız", "no people")], "yok")),
    "banyo": dict(
        ad="Banyo", dis=False,
        isik=([("ayna", "Ayna çevresi LED", "soft even LED lighting around the mirror, bright and flattering"),
               ("pencere", "Doğal pencere ışığı", "soft diffused natural daylight from a window"),
               ("spa", "Spa gizli aydınlatma", "warm hidden cove lighting and candle-like glow, relaxing spa mood")], "spa"),
        tasarim=([("otel", "Otel / spa", "boutique hotel spa bathroom design with large-format stone and brass fixtures"),
                  ("modern", "Modern minimal", "modern minimal bathroom with matte fixtures and clean surfaces"),
                  ("dogal_tas", "Doğal taş", "natural stone bathroom with textured walls, wooden accents and plants")], "otel"),
        atmosfer=([("spa", "Spa dinginliği", "a tranquil spa-like atmosphere with soft steam hints"),
                   ("ferah", "Ferah ve temiz", "a fresh clean bright airy atmosphere"),
                   ("luks", "Lüks otel", "a luxurious five-star hotel atmosphere")], "spa"),
        insan=([("yok", "İnsansız, aksesuarlı", "no people, folded towels, candles and small plants as props"),
                ("bornoz", "Bornozlu biri", "a person in a white bathrobe in the background"),
                ("bos", "Tamamen boş", "completely empty and uncluttered")], "yok")),
    "yatak_odasi": dict(
        ad="Yatak odası", dis=False,
        isik=([("sabah", "Sabah pencere ışığı", "soft morning daylight through sheer curtains"),
               ("basucu", "Başucu lambaları", "warm bedside lamps glowing at night, cosy and intimate"),
               ("gizli", "Gizli sıcak aydınlatma", "warm indirect cove lighting behind the headboard, calm glow")], "sabah"),
        tasarim=([("japandi", "Japandi", "Japandi bedroom with low bed, natural oak, linen and muted earth tones"),
                  ("otel", "Sıcak otel odası", "warm boutique hotel bedroom with upholstered headboard and layered bedding"),
                  ("modern", "Modern minimal", "modern minimal bedroom with clean lines and neutral tones")], "otel"),
        atmosfer=([("dinlendirici", "Dinlendirici", "a restful calm relaxing atmosphere"),
                   ("romantik", "Romantik", "a romantic soft warm atmosphere"),
                   ("ferah", "Ferah ve aydınlık", "a bright airy fresh atmosphere")], "dinlendirici"),
        insan=([("yok", "İnsansız", "no people, the bed neatly made"),
                ("uyanan", "Yeni uyanmış biri", "a person sitting on the bed stretching in the morning"),
                ("okuyan", "Kitap okuyan", "a person reading a book on the bed")], "yok")),
    "salon": dict(
        ad="Salon", dis=False,
        isik=([("gun", "Gün ışığı", "bright natural daylight through the large windows, airy"),
               ("lamba", "Akşam lambaları", "warm evening lamps and a floor lamp glowing, cosy, dusk outside"),
               ("sinema", "Gizli ışık ve TV akşamı", "soft hidden cove lighting with a gentle glow, evening TV mood")], "gun"),
        tasarim=([("modern", "Modern", "modern living room with a low sofa, clean lines and a neutral palette"),
                  ("iskandinav", "İskandinav", "Scandinavian living room with light wood, white walls and wool textiles"),
                  ("klasik", "Klasik", "classic living room with a tufted sofa, moulded walls and a rich rug")], "modern"),
        atmosfer=([("aile", "Aile salonu", "a warm lived-in family atmosphere"),
                   ("misafir", "Misafir ağırlama", "a welcoming guest-hosting atmosphere with tea and snacks on the table"),
                   ("sakin", "Sakin ve huzurlu", "a calm quiet peaceful atmosphere")], "aile"),
        insan=([("oturan", "Kanepede oturan", "a person sitting on the sofa with a cup of tea"),
                ("aile", "Aile birlikte", "a small family spending time together"),
                ("yok", "İnsansız", "no people")], "yok")),
    "ofis": dict(
        ad="Ofis", dis=False,
        isik=([("dogal", "Doğal cam ışığı", "bright natural daylight from large windows"),
               ("led", "LED panel aydınlatma", "even cool-white LED panel ceiling lighting, crisp and functional"),
               ("sicak", "Sıcak toplantı ışığı", "warm pendant lighting over the meeting table, welcoming mood")], "dogal"),
        tasarim=([("acik_ofis", "Modern açık ofis", "modern open-plan office with white desks, ergonomic chairs and plants"),
                  ("endustriyel", "Endüstriyel", "industrial loft office with exposed concrete, black steel and timber desks"),
                  ("yonetici", "Prestijli yönetici", "executive office with a large walnut desk, leather chairs and dark wood")], "acik_ofis"),
        atmosfer=([("verimli", "Verimli ve düzenli", "a focused productive orderly atmosphere"),
                   ("yaratici", "Yaratıcı ve enerjik", "a creative energetic collaborative atmosphere"),
                   ("kurumsal", "Kurumsal ve ciddi", "a corporate polished professional atmosphere")], "verimli"),
        insan=([("calisanlar", "Çalışanlar masada", "several employees working at their desks"),
                ("toplanti", "Toplantı yapılıyor", "a small team in a meeting around the table"),
                ("bos", "Boş ofis", "no people, desks tidy")], "calisanlar")),
}

# ----------------------------------------------------------- v4: yeni tipler + yeni soru verileri
_T["apartman"] = dict(
    ad="Apartman", dis=True,
    isik=([("gunduz", "Berrak gün ışığı", "fresh clear daylight, blue sky with soft white clouds, crisp shadows"),
           ("altin", "Altın saat", "golden hour low warm sun, long shadows, glowing sky, warm lit windows"),
           ("mavi", "Mavi saat", "blue hour twilight, warm lit windows and street lamps glowing")], "gunduz"),
    atmosfer=([("canli", "Canlı mahalle", "a lively neighbourhood atmosphere with everyday street life"),
               ("sakin", "Sakin ve huzurlu", "a calm quiet peaceful residential atmosphere"),
               ("prestij", "Prestijli ve bakımlı", "a prestigious well-maintained upscale residential atmosphere")], "canli"))
_T["ticari_bina"] = dict(
    ad="Ticari bina", dis=True,
    isik=([("gunduz", "Berrak gün ışığı", "fresh clear daylight, blue sky with soft clouds, crisp reflections on the glass"),
           ("altin", "Altın saat", "golden hour warm sunlight, glowing sky, warm reflections on the facade"),
           ("mavi", "Mavi saat", "blue hour twilight, lit interiors and illuminated signage glowing")], "gunduz"),
    atmosfer=([("is", "Hareketli iş merkezi", "a busy business-district atmosphere with people on the move"),
               ("prestij", "Prestijli ve kurumsal", "a prestigious polished corporate atmosphere"),
               ("canli", "Canlı ticari cadde", "a lively commercial street atmosphere with shop activity")], "prestij"))
_T["magaza"] = dict(
    ad="Mağaza", dis=False,
    isik=([("vitrin", "Aydınlık mağaza ışığı", "bright even retail lighting with crisp spot lights on the displays"),
           ("sicak", "Sıcak spot ışık", "warm accent spot lighting highlighting the products, inviting glow"),
           ("gunduz", "Gün ışığı ve vitrin", "natural daylight from the shopfront windows mixed with soft ceiling light")], "vitrin"),
    tasarim=([("minimal", "Modern minimal mağaza", "modern minimal retail design, clean display fixtures, neutral palette"),
              ("butik", "Sıcak butik", "warm boutique retail design with timber fixtures, soft textures and cosy accents"),
              ("premium", "Premium vitrin", "premium upscale retail design with polished stone, brass details and refined displays")], "minimal"),
    atmosfer=([("duzenli", "Düzenli ve davetkâr", "a tidy inviting welcoming shopping atmosphere"),
               ("premium", "Premium ve sakin", "a calm premium boutique atmosphere"),
               ("canli", "Canlı alışveriş", "an energetic busy shopping atmosphere")], "duzenli"))
_T["lobi"] = dict(
    ad="Lobi", dis=False,
    isik=([("gun", "Gün ışığı", "bright natural daylight through tall windows, airy"),
           ("sarkit", "Sıcak sarkıt aydınlatma", "warm pendant and wall lighting, welcoming glow"),
           ("gizli", "Gizli şerit aydınlatma", "soft hidden cove and strip lighting, calm refined glow")], "gun"),
    tasarim=([("kurumsal", "Kurumsal şık", "polished corporate lobby design with stone floors, a reception desk and clean lines"),
              ("otel", "Sıcak otel lobisi", "warm boutique hotel lobby design with lounge seating, wood and soft lighting"),
              ("minimal", "Modern minimal", "modern minimal lobby design, neutral palette and sculptural lighting")], "kurumsal"),
    atmosfer=([("karsilayici", "Karşılayıcı", "a welcoming hospitable atmosphere"),
               ("prestij", "Prestijli", "a prestigious high-end atmosphere"),
               ("sakin", "Sakin ve ferah", "a calm airy spacious atmosphere")], "karsilayici"))

_GRUP = SIHIRLI_GRUP
for _t, _d in _T.items():
    _d["grup"] = _GRUP[_t]

_CEVRE_SECENEK = [
    ("kentsel", "Büyükşehir kentsel doku",
     "a dense big-city urban context with neighbouring mid-rise buildings, streets and city life around"),
    ("banliyo", "Sakin site / banliyö",
     "a calm suburban housing-estate context with low-rise neighbours, tree-lined streets and green gardens"),
    ("doga", "Doğa / kıyı",
     "a natural setting with mature trees, hills or the sea coast in the surroundings"),
]
_CEVRE_ONR = {"site": "banliyo", "villa": "doga", "apartman": "kentsel", "ticari_bina": "kentsel"}

# yasam: (yok, az, uygun) istemleri + onerilen
_YASAM = {
    "site": ("no people and no vehicles, a calm empty scene",
             "just two or three residents walking on the paths and a couple of neatly parked cars",
             "residents of all ages naturally using the site: a parent with a child, someone walking a dog, "
             "neighbours chatting, and several cars of realistic Turkish market models parked neatly along the road", "uygun"),
    "villa": ("no people and no vehicles, an empty serene scene",
              "one or two people relaxing in the garden and one car in the driveway",
              "a couple relaxing by the pool or in the garden and a car parked in the driveway", "uygun"),
    "apartman": ("no people and no vehicles, an empty street scene",
                 "a few pedestrians on the pavement and one or two parked cars",
                 "everyday street life: pedestrians on the pavement, a shop-goer at the ground floor, "
                 "parked cars and a passing vehicle", "uygun"),
    "ticari_bina": ("no people and no vehicles, an empty plaza scene",
                    "a few people walking by the entrance and one or two cars",
                    "business people walking to the entrance, customers at the ground-floor shops, "
                    "parked cars and a passing vehicle", "uygun"),
    "salon": ("no people, an empty tidy room",
              "at most one person naturally sitting on the sofa, small in the frame",
              "a small family naturally spending time together in the living room", "yok"),
    "mutfak": ("no people, an empty tidy kitchen",
               "at most one person preparing food at the counter, small in the frame",
               "a person preparing food at the counter while others have tea at the table", "yok"),
    "yatak_odasi": ("no people, the bed neatly made",
                    "at most one person sitting calmly on the bed, small in the frame",
                    "a person relaxing on the bed with a book in a natural pose", "yok"),
    "banyo": ("no people, folded towels and small props only",
              "at most one person in a white bathrobe in the background",
              "a person in a white bathrobe naturally using the bathroom", "yok"),
    "ic_mekan": ("no people, an empty tidy interior",
                 "at most one person naturally present, small in the frame",
                 "people naturally using the space as intended", "yok"),
    "restoran": ("no guests, tables set and ready for service",
                 "a few tables occupied by guests",
                 "most tables occupied by chatting guests and a waiter serving", "az"),
    "ofis": ("no people, desks tidy",
             "one or two employees working at their desks",
             "several employees working at their desks and a small team talking by the meeting table", "az"),
    "magaza": ("no customers, shelves and displays neatly stocked",
               "a couple of customers browsing and one shop assistant",
               "several customers browsing the displays and a shop assistant helping one of them", "az"),
    "lobi": ("no people, the lobby empty and tidy",
             "a receptionist at the desk and one or two people walking through",
             "a receptionist at the desk, guests with luggage or business people crossing the lobby", "az"),
}
_YASAM_AD = {
    "dis": [("yok", "Yok — boş mimari"), ("az", "Az"), ("uygun", "Mekâna uygun yaşam")],
    "konut_ic": [("yok", "Yok — boş mimari"), ("az", "Az"), ("uygun", "Mekâna uygun yaşam")],
    "ticari_ic": [("yok", "Yok — boş mekân"), ("az", "Az"), ("uygun", "Mekâna uygun yaşam")],
}


def _yasam_secenek(tip):
    y = _YASAM[tip]
    return [(i, ad, y[n]) for n, (i, ad) in enumerate(_YASAM_AD[_GRUP[tip]])], y[3]


# malzeme sorusu: yalnızca kaynak_turu == "model" iken (arayüz ekler)
_MALZEME = {
    "ic": ([("sicak_ahsap", "Sıcak ahşap ve sıva",
             "warm natural oak wood, soft white plaster walls, linen textiles and earthy tones"),
            ("endustri", "Beton, çelik ve cam",
             "exposed concrete, black steel, glass and dark timber with an industrial feel"),
            ("tas_mermer", "Taş, mermer ve pirinç",
             "polished marble and natural stone with brass details and rich refined finishes")], "sicak_ahsap"),
    "dis": ([("beyaz_ahsap", "Beyaz sıva, ahşap ve taş",
              "white plaster walls, timber window frames and cladding accents, natural stone base"),
             ("tugla_metal", "Sıcak tuğla ve koyu metal",
              "warm brick facade with dark metal frames and detailing"),
             ("beton_cam", "Beton, cam ve kompozit",
              "exposed architectural concrete, large glass panels and aluminium composite cladding")], "beton_cam"),
}

_SORU_METIN = {
    "isik": ("Işık nasıl olsun?", "Mekânın ışığı görüntünün havasını en çok belirleyen unsurdur."),
    "render_stili": ("Görüntü hangi fotoğraf tarzında olsun?", "Renk, kontrast ve kadraj hissini belirler."),
    "cevre": ("Çevre nasıl olsun?",
              "Binanın çevresindeki atmosferi yönlendirir; uzak silüet garantisi değildir."),
    "ic_stil": ("İç mekân stili hangisine yakın olsun?", "Aksesuar ve dekor bu çizgide eklenir; mimari değişmez."),
    "ticari_konsept": ("Mekânın konsepti nasıl olsun?",
                       "Ticari kimliği belirler; aşırı gösterişli değil, gerçekçi ve uygulanabilir."),
    "atmosfer": ("Mekânın genel havası nasıl olsun?", "Sahneye eklenecek yaşam hissini belirler."),
    "yasam": ("Sahnede yaşam olsun mu?",
              "İnsan ve araç figürleri doğru ölçekte, ana mimariyi örtmeden eklenir."),
    "malzeme": ("Malzemeler nasıl olsun?",
                "Kaynak 3B model / kil görünümlü olduğu için gerçekçi malzemeler yapay zekâ tarafından seçilir."),
    # geriye uyum (eski anahtarlar)
    "tasarim_stili": ("Tasarım dili hangisine yakın olsun?", "Aksesuar ve dekor bu çizgide eklenir; mimari değişmez."),
    "insan": ("Sahnede insan olsun mu?", "İnsanlar doğru ölçekte ve ana mimariyi örtmeyecek şekilde eklenir."),
}

_SORU_SIRA = {
    "dis": ("isik", "render_stili", "cevre", "atmosfer", "yasam"),
    "konut_ic": ("isik", "render_stili", "ic_stil", "atmosfer", "yasam"),
    "ticari_ic": ("isik", "render_stili", "ticari_konsept", "atmosfer", "yasam"),
}


def _liste(sec):
    return [{"id": i, "etiket": e, "istem": p} for i, e, p in sec]


def _secenekler_ve_onerilen(tip, anahtar):
    d = _T[tip]
    if anahtar == "render_stili":
        return (_RS_DIS if d["dis"] else _RS_IC), "foto"
    if anahtar == "cevre":
        return _CEVRE_SECENEK, _CEVRE_ONR[tip]
    if anahtar in ("ic_stil", "ticari_konsept"):
        return d["tasarim"]
    if anahtar == "yasam":
        return _yasam_secenek(tip)
    return d[anahtar]  # isik, atmosfer


def sorular_olustur():
    """tip -> [{anahtar, soru, aciklama, secenekler[{id,etiket,istem}], onerilen}] (5 soru x 3 seçenek)."""
    out = {}
    for tip, d in _T.items():
        qs = []
        for anahtar in _SORU_SIRA[d["grup"]]:
            sec, onr = _secenekler_ve_onerilen(tip, anahtar)
            soru, acik = _SORU_METIN[anahtar]
            if anahtar == "isik":
                soru = soru.replace("Işık", f"{d['ad']} ışığı", 1)
            qs.append({"anahtar": anahtar, "soru": soru, "aciklama": acik,
                       "secenekler": _liste(sec), "onerilen": onr})
        out[tip] = qs
    return out


SIHIRLI_SORULAR = sorular_olustur()


def malzeme_sorusu(grup):
    """grup 'ic'|'dis' -> malzeme sorusu (yalnızca model kaynağı için)."""
    sec, onr = _MALZEME["dis" if grup == "dis" else "ic"]
    soru, acik = _SORU_METIN["malzeme"]
    return {"anahtar": "malzeme", "soru": soru, "aciklama": acik, "secenekler": _liste(sec), "onerilen": onr}


LEGACY_ANAHTAR = {"insan": "yasam"}  # eski anahtar -> yeni (tasarim_stili tip grubuna göre çözülür)


def yeni_anahtar(tip, anahtar):
    """Eski anahtarları (insan, tasarim_stili) tipin güncel anahtarına eşler."""
    if anahtar == "insan":
        return "yasam"
    if anahtar == "tasarim_stili":
        return {"dis": "cevre", "konut_ic": "ic_stil", "ticari_ic": "ticari_konsept"}[_GRUP.get(tip, "konut_ic")]
    return anahtar


def _soru_secenekleri(tip, anahtar):
    """Anahtar için aranacak seçenek listeleri (güncel + eski sürüm seçenekleri)."""
    listeler = []
    if anahtar == "malzeme":
        sec, _ = _MALZEME["dis" if _GRUP.get(tip) == "dis" else "ic"]
        return [_liste(sec)]
    for q in SIHIRLI_SORULAR.get(tip, []):
        if q["anahtar"] == anahtar:
            listeler.append(q["secenekler"])
    d = _T.get(tip, {})
    if anahtar in ("insan",) and d.get("insan"):
        listeler.append(_liste(d["insan"][0]))
    if anahtar in ("tasarim_stili",) and d.get("tasarim"):
        listeler.append(_liste(d["tasarim"][0]))
    return listeler


def cevap_istemi(tip, anahtar, cevap):
    """Rehberli cevap (id | etiket | serbest metin) -> İngilizce istem parçası. Boşsa ''."""
    c = (str(cevap) if cevap is not None else "").strip()
    if not c:
        return ""
    for sec in _soru_secenekleri(tip, anahtar):
        for s in sec:
            if c.lower() in (s["id"].lower(), s["etiket"].lower()):
                return s["istem"]
    return c  # serbest metin


def etiket_bul(tip, anahtar, cevap):
    c = (str(cevap) if cevap is not None else "").strip()
    for sec in _soru_secenekleri(tip, anahtar):
        for s in sec:
            if c.lower() in (s["id"].lower(), s["etiket"].lower()):
                return s["etiket"]
    return c


# --------------------------------------------------------------- yardımcılar
def bul(liste, id_):
    for x in liste:
        if str(x[0]) == str(id_):
            return x
    return None


def _ie(liste):
    return [{"id": x[0], "ad": x[1]} for x in liste]


def _soru_gorunum(q):
    return {"anahtar": q["anahtar"], "soru": q["soru"], "aciklama": q["aciklama"],
            "secenekler": [{"id": s["id"], "ad": s["etiket"]} for s in q["secenekler"]],
            "onerilen": q["onerilen"]}


def genel_gorunum():
    """/api/bilgi 'secenekler' alanı: yalnızca id + etiket (İngilizce istemler sunucuda kalır)."""
    sorular = {}
    for tip, qs in SIHIRLI_SORULAR.items():
        sorular[tip] = [{"anahtar": q["anahtar"], "soru": q["soru"], "aciklama": q["aciklama"],
                         "secenekler": [{"id": s["id"], "ad": s["etiket"]} for s in q["secenekler"]],
                         "onerilen": q["onerilen"]} for q in qs]
    return {
        "oran": _ie(ORAN),
        "sahne": {
            "baglam": _ie(BAGLAM), "arka_plan": _ie(ARKA_PLAN), "isik_dogal": _ie(ISIK_DOGAL),
            "isik_yapay": _ie(ISIK_YAPAY), "stil": _ie(STIL_SAHNE), "renk": _ie(RENK), "yasam": _ie(YASAM),
            "hava": _ie(HAVA), "seviye": [{"id": i, "ad": e} for i, e in SEVIYE],
        },
        "sihirli": {
            "mod": [{"id": "direkt", "ad": "Direkt"}, {"id": "rehberli", "ad": "Rehberli"}],
            "tip": [{"id": i, "ad": e, "baglam": ("dis" if _T.get(i, {}).get("dis") else "ic"),
                     "grup": SIHIRLI_GRUP.get(i, "konut_ic")} for i, e in SIHIRLI_TIP],
            "isik": [{"id": i, "ad": e} for i, e in SIHIRLI_ISIK],
            "isik_ic": [{"id": i, "ad": e, "aciklama": a, "kullanim": k} for i, e, a, k in SIHIRLI_ISIK_IC],
            "isik_dis": [{"id": i, "ad": e, "aciklama": a, "kullanim": k} for i, e, a, k in SIHIRLI_ISIK_DIS],
        },
        "sihirli_sorular": sorular,
        "sihirli_malzeme_sorusu": {g: _soru_gorunum(malzeme_sorusu(g)) for g in ("ic", "dis")},
        "kamera": {"aci": [{"id": i, "ad": e} for i, e in KAMERA_ACI]},
        "yazi": {
            "yapi_tipi": _ie(YAZI_YAPI), "olcek": _ie(YAZI_OLCEK), "konum": _ie(YAZI_KONUM),
            "yerlesim": _ie(YAZI_YERLESIM), "havuz": _ie(YAZI_HAVUZ), "bahce": _ie(YAZI_BAHCE),
            "zemin_ticari": _ie(YAZI_ZEMIN), "cam_orani": _ie(YAZI_CAM), "sosyal": _ie(YAZI_SOSYAL),
            "otopark": _ie(YAZI_OTOPARK), "isik": _ie(YAZI_ISIK), "peyzaj": _ie(YAZI_PEYZAJ),
            "kamera": _ie(YAZI_KAMERA), "odak": _ie(YAZI_ODAK),
            "insan": [{"id": i, "ad": e} for i, e in ((0, "Yok"), (1, "Az"), (2, "Orta"), (3, "Çok"))],
            "arac": [{"id": i, "ad": e} for i, e in ((0, "Yok"), (1, "Az"), (2, "Orta"), (3, "Çok"))],
        },
        "buyut": {"hedef": _ie(BUYUT_HEDEF),
                  "yaraticilik": [{"id": i, "ad": e, "aciklama": a} for i, e, a in BUYUT_YARATICILIK]},
    }

