# -*- coding: utf-8 -*-
"""Yerel Render Studyosu - ComfyUI API workflow uretecleri (6 arac, sozlesme v3).

Arayuz: workflow(arac, p, gorsel_adi, ornek_adi) -> (workflow_dict, rapor_satirlari)
  ornek_adi: stil icin stil referansi (kullanici ornegi ya da kutuphane gorseli),
             sahne icin arka_plan_ornek. Yalnizca standart kutuphane. Cikti oneki: sonuc_<arac>.
Yalnizca SON goruntu 'sonuc_*' adiyla kaydedilir (ara adimlar kaydedilmez).
"""
import json
import random

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malzeme_atama  # noqa: E402,F401  (ayni model/dugum kurallari)
import secenekler as SC  # noqa: E402
import kutuphane as KT  # noqa: E402

UNET = "flux-2-klein-4b-Q8_0.gguf"
CLIP = "qwen_3_4b.safetensors"
VAE = "flux2-vae.safetensors"

KILIT = ("Keep the building's architecture, geometry, massing, proportions, window and door layout, "
         "materials and the camera position and framing exactly as in image 1.")
KILIT_IC = ("Keep the room's architecture, layout, walls, windows, floor, furniture positions, "
            "proportions and the camera position and framing exactly as in image 1.")
KILIT_IC_YUMUSAK = ("Keep the room's architecture, layout, walls, windows, ceiling, proportions and the camera "
                    "position and framing exactly as in image 1; furniture and decor stay in the same places "
                    "but may be restyled.")


# ------------------------------------------------------------------ yardimcilar
class _G:
    def __init__(self):
        self.w = {}
        self.n = 0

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


def _ek(p):
    e = (p.get("ek") or "").strip()
    return (" Additional instruction: " + e) if e else ""


def _liste(v):
    """Liste ya da virgullu metin -> str listesi."""
    if not v:
        return []
    if isinstance(v, str):
        return [x.strip() for x in v.split(",") if x.strip()]
    return [str(x) for x in v]


_ORAN = {"16:9": 1.7778, "4:3": 1.3333, "1:1": 1.0, "4:5": 0.8, "3:4": 0.75, "9:16": 0.5625}


def _boyut(oran, mp=1.0):
    r = _ORAN.get(oran, _ORAN["16:9"])
    px = mp * 1024 * 1024
    h = (px / r) ** 0.5
    w = h * r
    return int(round(w / 16.0)) * 16, int(round(h / 16.0)) * 16


def _oran_boyut(p, mp):
    """oran 'kaynak' (ya da yok) -> None (girdi orani korunur); aksi halde (w, h) ayni megapiksel."""
    o = (p.get("oran") or "kaynak").strip()
    if o in _ORAN:
        return _boyut(o, mp)
    return None


def _oran_rapor(p, mp):
    b = _oran_boyut(p, mp)
    if b:
        return f"Çıktı oranı {p.get('oran')} ({b[0]}x{b[1]} px, ~{mp:g} MP)"
    return f"Çıktı oranı: girdi oranı korundu (~{mp:g} MP)"


def _klein(g, prompt, refs, seed, mp_out=1.0, ref_mps=None, boyut=None, adim=4, cfg=1.0, prefix="sonuc",
           kaydet=True):
    """FLUX.2 klein duzenleme/uretim grafigi. refs: LoadImage (ya da herhangi bir IMAGE) dugum idleri (0'inci cikis).
    boyut: (w,h) verilirse EmptyFlux2LatentImage bu boyutta; aksi halde ilk referanstan.
    kaydet=False: SaveImage eklenmez, VAEDecode dugumu doner."""
    unet = g.ekle("UnetLoaderGGUF", unet_name=UNET)
    clip = g.ekle("CLIPLoader", clip_name=CLIP, type="flux2", device="default")
    vae = g.ekle("VAELoader", vae_name=VAE)
    pos = g.ekle("CLIPTextEncode", clip=[clip, 0], text=prompt)
    neg = g.ekle("ConditioningZeroOut", conditioning=[pos, 0])
    pc, nc = pos, neg
    first_scaled = None
    ref_mps = ref_mps or [mp_out] + [1.0] * 8
    for i, r in enumerate(refs):
        sc = g.ekle("ImageScaleToTotalPixels", image=[r, 0], upscale_method="lanczos",
                    megapixels=ref_mps[i], resolution_steps=16)
        if first_scaled is None:
            first_scaled = sc
        enc = g.ekle("VAEEncode", pixels=[sc, 0], vae=[vae, 0])
        pc = g.ekle("ReferenceLatent", conditioning=[pc, 0], latent=[enc, 0])
        nc = g.ekle("ReferenceLatent", conditioning=[nc, 0], latent=[enc, 0])
    if boyut:
        wv, hv = boyut
        lat = g.ekle("EmptyFlux2LatentImage", width=wv, height=hv, batch_size=1)
        sig = g.ekle("Flux2Scheduler", steps=adim, width=wv, height=hv)
    else:
        size = g.ekle("GetImageSize", image=[first_scaled, 0])
        lat = g.ekle("EmptyFlux2LatentImage", width=[size, 0], height=[size, 1], batch_size=1)
        sig = g.ekle("Flux2Scheduler", steps=adim, width=[size, 0], height=[size, 1])
    samp = g.ekle("KSamplerSelect", sampler_name="euler")
    noise = g.ekle("RandomNoise", noise_seed=seed)
    guid = g.ekle("CFGGuider", model=[unet, 0], positive=[pc, 0], negative=[nc, 0], cfg=cfg)
    sca = g.ekle("SamplerCustomAdvanced", noise=[noise, 0], guider=[guid, 0], sampler=[samp, 0],
                 sigmas=[sig, 0], latent_image=[lat, 0])
    dec = g.ekle("VAEDecode", samples=[sca, 0], vae=[vae, 0])
    if kaydet:
        g.ekle("SaveImage", images=[dec, 0], filename_prefix=prefix)
    return dec


# ------------------------------------------------------------------ 1) sihirli (v2)
# tip: (sahne tanimi, baglam istemi [insan/arac icermez], rapor, ic_mi)
_TIP = {
    "site": ("a gated residential housing complex (site) in a Turkish city",
             "Place the building in a realistic, well-kept Turkish gated housing estate: manicured lawns, "
             "trimmed hedges, young ornamental trees, flower beds, paved walkways with kerbs, low garden "
             "lighting, a landscaped entrance and a few neighbouring apartment blocks softly visible in the "
             "background.",
             "Konut sitesi ortamı (peyzaj, yaya yolları, çevre binalar)", False),
    "villa": ("a private villa in Turkey",
              "Place the villa in a realistic Turkish villa neighbourhood: landscaped garden with lawn, "
              "olive and cypress trees, Mediterranean shrubs, a stone-paved driveway, a garden wall or "
              "hedge. Natural context of the Turkish coast or suburbs in the background.",
              "Villa ortamı (bahçe, zeytin/servi ağaçları, giriş yolu)", False),
    "apartman": ("a residential apartment building in a Turkish city",
                 "Place the building on a realistic Turkish city street: pavement with kerbs, street trees, "
                 "a lit entrance, ground-floor shop fronts where appropriate and neighbouring buildings "
                 "softly visible on both sides.",
                 "Apartman ortamı (cadde, kaldırım, sokak ağaçları, komşu binalar)", False),
    "ticari_bina": ("a commercial building in a Turkish city",
                    "Place the building in a realistic urban business setting: a paved plaza or boulevard, "
                    "street trees and planters, a glazed lit entrance and neighbouring buildings softly "
                    "visible in the background.",
                    "Ticari bina ortamı (meydan/bulvar, peyzaj, giriş, çevre binalar)", False),
    "ic_mekan": ("an interior space",
                 "Style this interior like a real, professionally staged Turkish home: tasteful decor, a rug, "
                 "cushions and throws, books, a vase with fresh flowers, indoor plants, framed art on the walls, "
                 "a coffee table with a tray and cups, curtains, warm lamps. "
                 "Do not move or replace the existing furniture or architectural elements; only add small props.",
                 "İç mekân stillemesi (aksesuarlar, bitkiler, tekstil)", True),
    "restoran": ("a restaurant or cafe interior in Turkey",
                 "Make it a realistic Turkish restaurant scene: tables set with plates, glasses and "
                 "napkins, warm pendant lights, plants, menus on the tables, a bar or service counter with "
                 "bottles and glassware.",
                 "Restoran ortamı (masa düzeni, sıcak aydınlatma, bar)", True),
    "mutfak": ("a kitchen",
               "Style this kitchen like a real, tidy Turkish home kitchen: a fruit bowl, a tea kettle, cutting "
               "board with fresh vegetables, cookbooks, a small herb pot on the counter, kitchen towels, "
               "bread basket, pendant lights on. Do not alter the cabinets, counters, appliances or layout.",
               "Mutfak stillemesi (tezgâh aksesuarları, meyve, bitki, havlu)", True),
    "banyo": ("a bathroom",
              "Style this bathroom like a real, tidy upscale Turkish bathroom: folded towels, a bathrobe on a "
              "hook, soap dispenser and candles on the vanity, a small plant, a bath mat, fresh flowers. "
              "Do not alter the tiles, sanitary ware, vanity, mirror, shower or layout.",
              "Banyo stillemesi (havlu, bornoz, mum, bitki, aksesuar)", True),
    "yatak_odasi": ("a bedroom",
                    "Style this bedroom like a real, cosy, professionally staged Turkish home: made bed with "
                    "layered linen bedding, cushions and a throw, bedside lamps, books, a small plant, framed art, "
                    "curtains, a rug. Do not move or replace the bed, wardrobes or architectural elements; "
                    "only add small props and textiles.",
                    "Yatak odası stillemesi (yatak takımı, yastık, lamba, bitki, tekstil)", True),
    "salon": ("a living room",
              "Style this living room like a real lived-in, professionally staged Turkish home: cushions and "
              "throws on the sofa, a rug, books and a vase with fresh flowers on the coffee table, indoor "
              "plants, framed art, curtains, warm lamps, a tea tray. Do not move or replace the existing "
              "furniture or architectural elements; only add small props.",
              "Salon stillemesi (kırlent, halı, çiçek, bitki, çay takımı)", True),
    "ofis": ("an office interior",
             "Style this office like a real working Turkish office: laptops, monitors and papers on the desks, "
             "coffee mugs, notebooks, a few plants, task lamps, a whiteboard with generic diagrams. Do not "
             "move or replace the existing furniture or architectural elements; only add small props.",
             "Ofis stillemesi (bilgisayar, kâğıt, bitki, kahve, düzen)", True),
    "magaza": ("a retail store interior",
               "Style this store like a real, well-kept shop: neatly stocked shelves and display tables, "
               "tidy product arrangements, a checkout counter, accent lighting on the displays, plants. "
               "Do not move or replace the existing fixtures or architectural elements; only add products and props.",
               "Mağaza stillemesi (raflar, ürün dizilimi, kasa, vurgu ışığı)", True),
    "lobi": ("a lobby / reception hall",
             "Style this lobby like a real, polished entrance hall: a reception desk with a lamp and flowers, "
             "lounge seating with cushions, a rug, plants, framed art, subtle accent lighting. "
             "Do not move or replace the existing furniture or architectural elements; only add small props.",
             "Lobi stillemesi (resepsiyon, oturma grubu, bitki, aksesuar)", True),
}

# rehberli dış sahnelerde genel (çevreden bağımsız) zemin cümlesi: çevreyi "cevre" cevabı belirler
_DIS_REHBERLI_BAGLAM = ("Add believable, well-kept landscaping, paving, kerbs and ground details around the "
                        "building, with a realistic sky and surroundings.")

_ISIK = {
    # --- iç mekân (Sihirli Dokunuş > İç mekân > Direkt)
    "ic_gun": ("Lighting: soft natural daylight streaming in through the windows, bright airy interior, gentle soft "
               "shadows, clean neutral white balance, the view outside the windows stays in daylight.",
               "Gün ışığı (pencereden doğal ışık, ferah)"),
    "ic_altin": ("Lighting: late afternoon golden sun entering through the windows, warm sun patches and long soft "
                 "light beams on the floor and walls, cosy warm glow, a few interior lamps softly on.",
                 "Altın saat (içeri vuran sıcak güneş)"),
    "ic_aksam": ("Lighting: warm evening interior lighting, pendant lights, table and floor lamps and hidden LED strips "
                 "switched on, cosy warm glow, windows showing a deep blue dusk sky outside.",
                 "Akşam (sıcak iç aydınlatma, lambalar açık)"),
    "ic_gece": ("Lighting: night interior lit only by artificial lights, dramatic warm pools of light from pendants, "
                "spots and lamps, dark windows with distant city lights outside, rich contrast.",
                "Gece (yalnızca yapay ışık, dramatik)"),
    # --- dış mekân
    "altin_saat": ("Lighting: golden hour, warm low sun just before sunset, long soft shadows, warm orange-gold "
                   "light on the surfaces, a gradient sunset sky with a few glowing clouds, soft rim light, "
                   "interior lights gently glowing.",
                   "Altın saat ışığı (sıcak gün batımı, uzun gölgeler)"),
    "gun_isigi": ("Lighting: fresh clear daylight, bright blue sky with a few soft white clouds, soft natural "
                  "shadows, clean neutral white balance, crisp and vivid.",
                  "Gün ışığı (mavi gökyüzü, yumuşak bulutlar, temiz renkler)"),
    "mavi_saat": ("Lighting: blue hour just after sunset, deep blue twilight sky with a faint warm horizon "
                  "glow, all interior lights switched on glowing warm yellow through the windows, "
                  "outdoor lamps and path lights on, subtle reflections on surfaces.",
                  "Mavi saat (alacakaranlık gökyüzü, içerideki ışıklar yanık)"),
}

_RAPOR_ANAHTAR = {"isik": "Işık", "render_stili": "Fotoğraf tarzı", "cevre": "Çevre", "ic_stil": "İç mekân stili",
                  "ticari_konsept": "Konsept", "atmosfer": "Atmosfer", "yasam": "Yaşam", "malzeme": "Malzeme",
                  "tasarim_stili": "Tasarım dili", "insan": "İnsan"}
_ONEK = {"isik": "Lighting", "render_stili": "Photographic style", "cevre": "Surroundings",
         "ic_stil": "Design direction for decor and styling", "ticari_konsept": "Commercial concept",
         "atmosfer": "Atmosphere", "yasam": "People and activity", "malzeme": "Materials"}
_ESKI_ANAHTAR = ("insan", "tasarim_stili")


def _model_istemi(sahne, ic):
    if ic:
        return ("Convert this 3D model / clay / black-void export of " + sahne + " into a photorealistic photograph: "
                "invent realistic materials for the walls, floor, ceiling, joinery, furniture and fittings, add "
                "believable finishes and natural light behaviour, keep the room's layout, wall, window and door "
                "positions, proportions and the camera position and framing exactly as in image 1.")
    return ("Convert this 3D model / clay / black-void export of " + sahne + " into a photorealistic photograph: "
            "invent realistic materials, ground plane and near surroundings, a real sky and environment instead "
            "of any plain grey, white or black background, keep the camera position, framing, building massing, "
            "proportions and window and door layout exactly as in image 1.")


def _sihirli(p, g, gorsel):
    tip = p.get("tip") or "site"
    if tip not in _TIP:
        tip = "site"
    ic = _TIP[tip][3]
    model = str(p.get("kaynak_turu") or "").lower() == "model"
    kilit = KILIT_IC if ic else KILIT
    mod = (p.get("mod") or "direkt").lower()
    mp = float(p.get("_mp", 2.0))
    cevaplar = p.get("cevaplar") if isinstance(p.get("cevaplar"), dict) else {}
    rapor = [f"Tek tıkla zenginleştirme: sahne tipi = {_TIP[tip][2]}"]
    if model:
        rapor.append("Kaynak 3B model / kil görünümü: malzemeler, zemin ve çevre yapay zekâ tarafından üretildi")
    ortak = ("All people, cars, trees and props must be at correct human scale and perspective, naturally "
             "placed, sharp and realistic, never covering the main architecture.")
    if mod == "rehberli":
        parcalar = []
        sorular = list(SC.SIHIRLI_SORULAR.get(tip, []))
        if model:
            sorular.append(SC.malzeme_sorusu("dis" if not ic else "ic"))
        for q in sorular:
            k = q["anahtar"]
            c = cevaplar.get(k)
            if c is None or str(c).strip() == "":
                for eski in _ESKI_ANAHTAR:  # eski arayüz anahtarları (insan, tasarim_stili)
                    if SC.yeni_anahtar(tip, eski) == k and str(cevaplar.get(eski) or "").strip():
                        c = cevaplar.get(eski)
                        break
            if c is None or str(c).strip() == "":
                c = q["onerilen"]  # eksik cevap: onerilen secenek
            frag = SC.cevap_istemi(tip, k, c)
            if not frag:
                continue
            parcalar.append(f"{_ONEK.get(k, k)}: {frag}.")
            rapor.append(f"{_RAPOR_ANAHTAR.get(k, k)}: {SC.etiket_bul(tip, k, c)}")
        yon = " ".join(parcalar)
        baglam = _TIP[tip][1] if ic else _DIS_REHBERLI_BAGLAM
        giris = (_model_istemi(_TIP[tip][0], ic) if model else
                 f"Transform this architectural 3D render of {_TIP[tip][0]} into a photorealistic photograph "
                 f"with rich, believable real-life context. {kilit}")
        prompt = (f"{giris} {baglam} {yon} Where the guided choices above conflict with the generic context "
                  f"description, follow the guided choices. {ortak} "
                  f"Photorealistic, natural materials, high detail, no text, no watermark.{_ek(p)}")
    else:
        isik = p.get("isik") or ("ic_gun" if ic else "altin_saat")
        if isik not in _ISIK:
            isik = "ic_gun" if ic else "altin_saat"
        if ic:
            yasam = "No people in the scene; the space is empty and photographed as if before occupancy."
        else:
            yasam = "People and vehicles: " + SC.cevap_istemi(tip, "yasam", "uygun") + "."
        giris = (_model_istemi(_TIP[tip][0], ic) if model else
                 f"Transform this architectural 3D render of {_TIP[tip][0]} into a photorealistic photograph "
                 f"with rich, believable real-life context. {kilit}")
        prompt = (f"{giris} {_TIP[tip][1]} {yasam} {ortak} "
                  f"{_ISIK[isik][0]} Photorealistic professional architectural photography, natural materials, "
                  f"high detail, no text, no watermark.{_ek(p)}")
        rapor.append(f"Işık: {_ISIK[isik][1]}")
        rapor.append("Yaşam: " + ("insansız (boş mekân)" if ic else "mekâna uygun insan ve araç"))
    refs = [g.ekle("LoadImage", image=gorsel)]
    _klein(g, prompt, refs, _seed(p), mp_out=mp, boyut=_oran_boyut(p, mp), prefix="sonuc_sihirli")
    if model:
        rapor.append("Kamera açısı ve kütle korundu; yüzeyler, zemin ve çevre yeniden oluşturuldu")
    else:
        rapor.append("Mimari, kütle, pencereler ve kamera açısı korundu; ortam, insan, araç ve peyzaj eklendi"
                     if not ic else "Mimari, yerleşim ve kamera açısı korundu; stillemeyle yaşam hissi eklendi")
    rapor.append(_oran_rapor(p, mp))
    return rapor


# ------------------------------------------------------------------ 2) sahne
_ATMOS = {
    "sabah": ("early morning, soft cool pink-golden light, low sun, light mist", "Sabah"),
    "oglen": ("midday, high bright sun, short crisp shadows, clear blue sky", "Öğle"),
    "gun_batimi": ("sunset, warm orange-pink sky, low sun, long shadows, glowing windows", "Gün batımı"),
    "gece": ("night time, dark night sky, building lit from within with warm lights, street lamps on, "
             "reflections on the ground", "Gece"),
}
_SEV3 = {
    "peyzaj": {1: ("a few trees, shrubs and some planting around the building", "az peyzaj"),
               2: ("lush abundant landscaping with many mature trees, dense shrubs, flower beds and "
                   "lawns around the building", "bol peyzaj"),
               0: ("no trees or plants in the scene, bare paved or plain ground", "peyzaj kaldırıldı")},
    "insan": {1: ("a few people (two to four) naturally walking or standing at human scale",
                  "az insan"),
              2: ("many people (a dozen or more) walking, chatting and sitting, at correct human scale",
                  "çok insan"),
              0: ("no people anywhere in the scene", "insanlar kaldırıldı")},
    "arac_yogunluk": {1: ("a few cars parked or driving, realistic Turkish market models", "az araç"),
                      2: ("many cars parked along the street and some driving", "çok araç"),
                      0: ("no cars or vehicles anywhere in the scene", "araçlar kaldırıldı")},
}
_ETIKET = {"peyzaj": "Peyzaj", "insan": "İnsan", "arac_yogunluk": "Araç yoğunluğu"}


def _sec_et(liste, id_):
    x = SC.bul(liste, id_)
    return (x[2], x[1]) if x and x[2] else (None, None)


def _sahne(p, g, gorsel, ornek):
    parts, rapor = [], []
    ic = (p.get("baglam") or "dis") == "ic"
    stilli = False
    # arka plan / pencere manzarasi
    ab = p.get("arka_plan", "yok")
    ist, et = _sec_et(SC.ARKA_PLAN, ab)
    if not ist and ab in SC.ARKA_PLAN_V2:
        ist, et = SC.ARKA_PLAN_V2[ab]
    if ist:
        if ic:
            parts.append(f"Change the view seen through the windows to {ist}.")
        else:
            parts.append(f"Change the surroundings and background to {ist}.")
        rapor.append(f"{'Pencere manzarası' if ic else 'Arka plan'}: {et}")
    if ornek:
        parts.append("Image 2 is a reference photo for the " + ("view outside the windows" if ic else "surroundings and background")
                     + ": make the " + ("window view" if ic else "background")
                     + " resemble image 2 in setting, vegetation, skyline and mood. Do NOT copy any building, "
                       "furniture or object of image 2 into the main subject; image 1 stays the subject.")
        rapor.append("Arka plan örnek görseli 2. referans olarak kullanıldı")
    # dogal isik (v3) / atmosfer (v2)
    ist, et = _sec_et(SC.ISIK_DOGAL, p.get("isik_dogal", "yok"))
    if ist:
        parts.append(("Change the daylight and mood in the room to " if ic else "Change the time of day and lighting to ")
                     + ist + ".")
        rapor.append(f"Doğal ışık: {et}")
    else:
        at = p.get("atmosfer", "yok")
        if at in _ATMOS:
            parts.append(f"Change the time of day and lighting to {_ATMOS[at][0]}.")
            rapor.append(f"Atmosfer: {_ATMOS[at][1]}")
    # yapay isik
    yap = []
    for k in _liste(p.get("isik_yapay")):
        x = SC.bul(SC.ISIK_YAPAY, k)
        if x:
            yap.append(x)
    if yap:
        parts.append("Artificial lighting: " + "; ".join(x[2] for x in yap) + ".")
        rapor.append("Yapay ışık: " + ", ".join(x[1] for x in yap))
    # stil / renk / yasam
    ist, et = _sec_et(SC.STIL_SAHNE, p.get("stil", "yok"))
    if ist:
        stilli = True
        if ic:
            parts.append(f"Restyle the furniture, textiles and decor with {ist}.")
        else:
            parts.append(f"Shift the landscaping, outdoor furniture and overall styling mood towards {ist}, "
                         "without changing the building's architecture.")
        rapor.append(f"Stil: {et}")
    ist, et = _sec_et(SC.RENK, p.get("renk", "yok"))
    if ist:
        stilli = stilli or ic
        parts.append(f"Shift the colour palette of materials, textiles and decor to {ist}.")
        rapor.append(f"Renk: {et}")
    ist, et = _sec_et(SC.YASAM, p.get("yasam", "yok"))
    if ist:
        stilli = stilli or ic
        parts.append(f"Show {ist}.")
        rapor.append(f"Yaşam durumu: {et}")
    # hava (disi) ve seviye ayarlari
    hv = p.get("hava", "yok")
    ist, et = _sec_et(SC.HAVA, hv)
    if ist and not ic:
        parts.append(f"Change the weather to {ist}.")
        rapor.append(f"Hava: {et}")
    for k in ("peyzaj", "insan", "arac_yogunluk"):
        if ic and k != "insan":
            continue
        v = p.get(k, "yok")
        if v in (None, "", "yok"):
            continue
        try:
            v = int(v)
        except (TypeError, ValueError):
            continue
        if v in _SEV3[k]:
            parts.append(f"{_SEV3[k][v][0][0].upper() + _SEV3[k][v][0][1:]}.")
            rapor.append(f"{_ETIKET[k]}: {_SEV3[k][v][1]}")
    if not parts:
        parts.append("Slightly improve realism and photographic quality.")
        rapor.append("Hiçbir seçenek seçilmedi: yalnızca hafif gerçeklik iyileştirmesi")
    kilit = (KILIT_IC_YUMUSAK if stilli else KILIT_IC) if ic else KILIT
    prompt = ("Edit this architectural render photorealistically. " + " ".join(parts) + " "
              + kilit + " Everything not mentioned must stay unchanged. Natural, coherent lighting "
              + ("in the room" if ic else "on the building")
              + " matching the new conditions, realistic reflections and shadows, "
              "photorealistic, no text." + _ek(p))
    refs = [g.ekle("LoadImage", image=gorsel)]
    ref_mps = [1.0]
    if ornek:
        refs.append(g.ekle("LoadImage", image=ornek))
        ref_mps.append(0.5)
    mp = float(p.get("_mp", 1.0))
    _klein(g, prompt, refs, _seed(p), mp_out=mp, ref_mps=ref_mps, boyut=_oran_boyut(p, mp),
           prefix="sonuc_sahne")
    rapor.append("İç mekân mimarisi ve kamera korundu" if ic else "Bina geometrisi ve kamera korundu")
    rapor.append(_oran_rapor(p, mp))
    return rapor


# ------------------------------------------------------------------ 3) stil
def _stil(p, g, gorsel, ornek):
    s_ist, _s_gorsel, s_ad = KT.stil_bul(p.get("stil_id"))
    if not ornek and not s_ist:
        raise ValueError("stil araci icin stil_id ya da stil ornek gorseli (ornek) gerekli")
    kural = ("Keep the architecture, geometry, camera angle, perspective and layout of image 1 unchanged. "
             "Every object of image 1 stays in the same place and keeps its shape; only recolour and "
             "re-material it (wood tone, fabric colours, wall colour, metal finish) and re-light the scene. "
             "Furniture, cabinets and decor objects of image 1 must not turn into other kinds of objects "
             "(no sink, vanity, mirror, bottles or planters unless image 1 already has them). Photorealistic.")
    r1 = g.ekle("LoadImage", image=gorsel)
    refs, mps = [r1], [1.0]
    rapor = []
    if ornek:
        prompt = ("Apply the materials, colour palette, lighting mood and styling of image 2 to the scene in "
                  "image 1. Image 2 is only a style/mood reference: do NOT copy, add or draw any object, "
                  "fixture, furniture, room type or layout from image 2, and do not add anything that is not "
                  "already in image 1. " + kural)
        if s_ist:
            prompt += f" Overall style: {s_ist}."
        refs.append(g.ekle("LoadImage", image=ornek))
        mps.append(0.6)
        rapor.append("Stil aktarımı: 2. görselin malzeme, renk paleti, ışık atmosferi ve dekor tarzı uygulandı")
        if s_ad:
            rapor.append(f"Seçilen stil: {s_ad}")
    else:
        prompt = (f"Restyle the scene in image 1 in {s_ist}. Apply this look through materials, colour "
                  "palette, light mood and decor styling only. " + kural)
        rapor.append(f"Stil aktarımı: {s_ad} (yazılı stil tarifi)")
    prompt += _ek(p)
    mp = float(p.get("_mp", 1.0))
    _klein(g, prompt, refs, _seed(p), mp_out=mp, ref_mps=mps, boyut=_oran_boyut(p, mp), prefix="sonuc_stil")
    rapor.append("1. görselin mimarisi, kamera açısı ve yerleşimi korundu")
    rapor.append(_oran_rapor(p, mp))
    return rapor


# ------------------------------------------------------------------ 4) kamera
_ACI = {
    "kus_bakisi": ("a high aerial bird's-eye (drone) view, camera about 40-60 m above the ground looking down "
                   "at roughly 45 degrees onto the building and its surroundings",
                   "Kuş bakışı (drone)"),
    "goz_hizasi": ("a natural eye-level street view, camera about 1.6 m above the ground, looking at the "
                   "building from the street", "Göz hizası (sokak)"),
    "alcak_aci": ("a dramatic low worm's-eye angle, camera near the ground looking steeply upward at the "
                  "building, strong vertical perspective", "Alçak açı"),
    "sola_don": ("the camera orbited about 30 degrees to the left around the subject, showing the left side "
                 "of the building/room more, same distance", "Sola 30 derece dön"),
    "saga_don": ("the camera orbited about 30 degrees to the right around the subject, showing the right "
                 "side of the building/room more, same distance", "Sağa 30 derece dön"),
    "yakin_plan": ("a close-up detail shot, camera moved much closer to the most interesting part of the "
                   "subject, showing materials and details in depth, shallow depth of field",
                   "Yakın plan detay"),
    "genis_aci": ("a wide establishing shot, camera pulled far back with a wide-angle lens showing the "
                  "whole building in its full surroundings", "Geniş açı"),
    "karsidan": ("a straight-on frontal elevation view, camera directly facing the main facade, "
                 "perpendicular to it, symmetrical framing, no perspective convergence",
                 "Karşıdan cephe görünümü"),
}


def _bolge(b):
    try:
        x, y, w, h = (float(b[k]) for k in ("x", "y", "w", "h"))
    except (KeyError, TypeError, ValueError):
        raise ValueError("kamera bolge {x,y,w,h} biciminde olmali")
    if w < 32 or h < 32:
        raise ValueError("Seçilen bölge çok küçük")
    # kutu ~%15 buyutulur (kenarlardan bagimsiz); gorsel disina tasan kisim ImageCrop tarafindan kirpilir
    ew, eh = w * 1.15, h * 1.15
    nx, ny = x - (ew - w) / 2, y - (eh - h) / 2
    nx, ny = max(0.0, nx), max(0.0, ny)
    return int(round(nx)), int(round(ny)), int(round(ew)), int(round(eh))


def _kamera(p, g, gorsel):
    if isinstance(p.get("bolge"), dict) and p["bolge"]:
        x, y, w, h = _bolge(p["bolge"])
        img = g.ekle("LoadImage", image=gorsel)
        crop = g.ekle("ImageCrop", image=[img, 0], width=w, height=h, x=x, y=y)
        prompt = ("Re-render this view as a closer camera shot of the same scene region, photorealistic, "
                  "consistent materials and light. Keep the architecture, materials, colours and lighting "
                  "exactly as in image 1; show the region in more detail and depth as if the camera moved "
                  "closer." + _ek(p))
        mp = float(p.get("_mp", 1.2))
        _klein(g, prompt, [crop], _seed(p), mp_out=mp, boyut=_oran_boyut(p, mp), prefix="sonuc_kamera")
        return ["Kamera: seçilen bölgeye odaklanan yakın çekim (kendi açını seç)",
                f"Bölge (kutu ~%15 genişletilerek): x={x}, y={y}, {w}x{h} px kırpıldı",
                "Malzeme ve ışık korunarak bölgenin daha yakın görünümü üretildi",
                _oran_rapor(p, mp),
                "Not: yakın görünümde görünmeyen ayrıntılar modelin tahminidir"]
    aci = p.get("aci") or "goz_hizasi"
    if aci not in _ACI:
        aci = "goz_hizasi"
    prompt = (f"Show this exact same building (or room) from a different viewpoint: {_ACI[aci][0]}. "
              "It must be clearly the same architecture: same massing, same facade design, same window and "
              "door layout, same materials, colours, surroundings style and lighting as in image 1; only "
              "the camera position and angle change. Realistically extend the scene beyond the original "
              "frame as needed. Photorealistic architectural photography." + _ek(p))
    refs = [g.ekle("LoadImage", image=gorsel)]
    mp = float(p.get("_mp", 1.0))
    _klein(g, prompt, refs, _seed(p), mp_out=mp, boyut=_oran_boyut(p, mp), prefix="sonuc_kamera")
    return [f"Kamera açısı: {_ACI[aci][1]}",
            "Aynı bina/mekan, malzeme ve ışık korunarak yeni bakış üretildi",
            _oran_rapor(p, mp),
            "Not: açı değişimi modelin tahminidir; görünmeyen cepheler uydurulur, sonucu kontrol edin"]


# ------------------------------------------------------------------ 5) yazi
def _detay(d):
    """detay sozlugu -> (Ingilizce istem parcasi, Turkce rapor satirlari)."""
    parts, rp = [], []

    def sec(liste, key, etiket, fmt="{}"):
        v = d.get(key)
        if v in (None, "", "yok") and key not in ("havuz", "bahce", "zemin_ticari"):
            return None
        x = SC.bul(liste, v)
        if x and x[2]:
            parts.append(fmt.format(x[2]))
        if x:
            rp.append(f"{etiket}: {x[1]}")
        return x

    yt = SC.bul(SC.YAZI_YAPI, d.get("yapi_tipi"))
    ol = SC.bul(SC.YAZI_OLCEK, d.get("olcek"))
    baslik = (yt[2] if yt else "a residential building")
    try:
        ks = int(d.get("kat_sayisi") or 0)
    except (TypeError, ValueError):
        ks = 0
    try:
        ad = int(d.get("adet") or 0)
    except (TypeError, ValueError):
        ad = 0
    if ks > 0:
        baslik += f" with {ks} storeys"
        rp.append(f"Kat sayısı: {ks}")
    if ad > 1:
        baslik = f"{ad} buildings: " + baslik
        rp.append(f"Adet: {ad}")
    if yt:
        rp.insert(0, f"Yapı tipi: {yt[1]}")
    parts.append(baslik)
    if ol:
        parts.append(ol[2])
        rp.append(f"Ölçek: {ol[1]}")
    sec(SC.YAZI_KONUM, "konum", "Konum")
    sec(SC.YAZI_YERLESIM, "yerlesim", "Yerleşim", "arranged: {}")
    sec(SC.YAZI_HAVUZ, "havuz", "Havuz")
    sec(SC.YAZI_BAHCE, "bahce", "Bahçe")
    sec(SC.YAZI_ZEMIN, "zemin_ticari", "Zemin kat ticari")
    sec(SC.YAZI_CAM, "cam_orani", "Cam oranı", "facade: {}")
    soc = []
    for k in _liste(d.get("sosyal")):
        x = SC.bul(SC.YAZI_SOSYAL, k)
        if x:
            soc.append(x)
    if soc:
        parts.append("amenities: " + ", ".join(x[2] for x in soc))
        rp.append("Sosyal alanlar: " + ", ".join(x[1] for x in soc))
    sec(SC.YAZI_OTOPARK, "otopark", "Otopark", "parking: {}")
    sec(SC.YAZI_PEYZAJ, "peyzaj", "Peyzaj")
    for key, tab, et in (("insan", SC.YAZI_INSAN, "İnsan"), ("arac", SC.YAZI_ARAC, "Araç")):
        try:
            v = int(d.get(key))
        except (TypeError, ValueError):
            continue
        if v in tab:
            parts.append(tab[v])
            rp.append(f"{et}: {('yok', 'az', 'orta', 'çok')[v]}")
    sec(SC.YAZI_ODAK, "odak", "Odak", "composition emphasising {}")
    sec(SC.YAZI_ISIK, "isik", "Işık", "lighting: {}")
    sec(SC.YAZI_KAMERA, "kamera", "Kamera", "camera: {}")
    nt = (d.get("not") or "").strip()
    if nt:
        parts.append(nt)
        rp.append(f"Not: {nt}")
    return ", ".join(parts), rp


def _yazi(p, g):
    metin = (p.get("prompt") or "").strip()
    det = p.get("detay") if isinstance(p.get("detay"), dict) else None
    rapor = []
    if det:
        dp, rp = _detay(det)
        metin = (metin + ". " if metin else "") + "Photorealistic architectural visualization of " + dp
        rapor += rp
    if not metin:
        raise ValueError("yazi araci icin prompt ya da detay gerekli")
    s_ist, _g, s_ad = KT.stil_bul(p.get("stil_id"))
    if s_ist:
        metin += f". Architectural and interior design style: {s_ist}"
        rapor.append(f"Stil: {s_ad}")
    elif det:
        metin += ". Everyday contemporary Turkish residential facade architecture"
    oran = p.get("oran") or "16:9"
    if oran == "kaynak" or oran not in _ORAN:
        oran = "16:9"
    mp = float(p.get("_mp", 1.0))
    wv, hv = _boyut(oran, mp)
    prompt = metin + _ek(p)
    if "photo" not in prompt.lower():
        prompt += ". Photorealistic architectural photography, high detail."
    prompt += " No text, no logo, no watermark, no signature."
    _klein(g, prompt, [], _seed(p), boyut=(wv, hv), prefix="sonuc_yazi")
    rapor = [f"Yazıdan render: oran {oran}, {wv}x{hv} px (~{mp:g} MP)", "Referans görsel kullanılmadı"] + rapor
    return rapor


ONERI_PROMPTLAR = [
    {"ad": "İstanbul modern apartman cephesi",
     "prompt": "Photorealistic exterior of a modern 8-storey Turkish residential apartment building in an "
               "Istanbul neighbourhood, light travertine and white plaster facade with wooden-look aluminium "
               "balcony screens, large glass balconies, ground-floor shops with warm lit shop windows, "
               "tree-lined pavement, parked cars, pedestrians, late afternoon golden light, soft clouds, "
               "professional architectural photography, wide-angle, sharp detail"},
    {"ad": "Bodrum beyaz villa",
     "prompt": "Photorealistic luxury contemporary white villa in Bodrum, Turkey, minimalist cubic volumes "
               "with flat roofs, floor-to-ceiling glass, a large infinity pool in front, wooden pergola, "
               "olive trees and lavender, sea view beyond, warm sunset light, loungers by the pool, "
               "architectural magazine photograph, ultra detailed"},
    {"ad": "Sıcak oturma odası",
     "prompt": "Photorealistic interior of a cozy modern Turkish living room, beige bouclé corner sofa, "
               "walnut coffee table, a kilim-inspired wool rug, large window with sheer curtains and soft "
               "daylight, built-in oak bookshelves, indoor plants, warm ambient lamps, a copper tea set on "
               "the table, interior design magazine photo, eye-level, 24mm lens"},
    {"ad": "Modern açık mutfak",
     "prompt": "Photorealistic modern open-plan kitchen of a Turkish apartment, matte anthracite and natural "
               "oak cabinets, white quartz island with three bar stools, built-in oven and induction hob, "
               "pendant lights, a bowl of fruit and a tea kettle, big window with city view, bright natural "
               "light, high-end interior photography"},
    {"ad": "Otel tarzı banyo",
     "prompt": "Photorealistic luxury bathroom in a Turkish boutique hotel style, large format beige marble "
               "walls, freestanding white stone bathtub, walk-in glass shower, double floating vanity with "
               "round mirrors and brass fixtures, folded towels, small plants, soft diffused daylight, "
               "spa-like atmosphere, interior photography"},
    {"ad": "Konut sitesi peyzaj girişi",
     "prompt": "Photorealistic entrance of a gated residential complex in Turkey, security gatehouse with "
               "a modern canopy, landscaped lawns, pruned hedges, flowering shrubs, palm and plane trees, "
               "paved internal road with a few parked cars, residents walking, three 10-storey apartment "
               "blocks with light facades behind, clear blue sky with soft clouds, daytime"},
    {"ad": "Sahil kafe-restoran",
     "prompt": "Photorealistic seaside restaurant terrace on the Turkish Aegean coast at golden hour, "
               "wooden deck with white tables and rattan chairs, white umbrellas, string lights, guests "
               "dining, waiter carrying drinks, sea and sailboats in the background, bougainvillea flowers, "
               "warm sunset glow, lifestyle photography"},
    {"ad": "Cam cepheli ofis binası",
     "prompt": "Photorealistic contemporary 12-storey commercial office building in Ankara, Turkey, glass "
               "curtain wall with aluminium fins, ground-floor retail lobby with warm lighting, plaza with "
               "planters, benches and office workers walking, a few cars, blue hour just after sunset, "
               "reflections on the glass, wide-angle architectural photograph"},
]



# ------------------------------------------------------------------ 7) mobilya / nesne ekle
def _noktalar(liste):
    return json.dumps([{"x": int(float(q["x"])), "y": int(float(q["y"]))} for q in (liste or [])])


def _kutu_hazirla(kutu, buyu=True):
    """kutu {x,y,w,h} -> (x, y, w, h, buyudu_mu). Mobilya yukseklik ister: ince/yassi kutu (h < 0.6*w) ust kenar
    yukari uzatilarak h ~ 0.75*w yapilir (gorsel disina tasmaz; alt kenar sabit)."""
    try:
        x, y, w, h = (int(round(float(kutu[k]))) for k in ("x", "y", "w", "h"))
    except (KeyError, TypeError, ValueError):
        raise ValueError("kutu {x,y,w,h} biciminde olmali")
    x, y = max(0, x), max(0, y)
    if w < 16 or h < 16:
        raise ValueError("Seçilen alan çok küçük")
    buyudu = False
    if buyu and h < 0.6 * w:
        yeni_h = int(round(0.75 * w))
        alt = y + h
        y = max(0, alt - yeni_h)
        h2 = alt - y
        buyudu = h2 > h
        h = h2
    return x, y, w, h, buyudu


def _dikdortgen_maske(g, gs, x, y, w, h):
    taban = g.ekle("SolidMask", value=0.0, width=[gs, 0], height=[gs, 1])
    dik = g.ekle("SolidMask", value=1.0, width=w, height=h)
    return g.ekle("MaskComposite", destination=[taban, 0], source=[dik, 0], x=x, y=y, operation="add")


def _destekli_maske(g, img, gs, maske, yukari=0.45, yan=0.08, genlesme=12):
    """Kaldirma maskesini, uzerinde/yaninda duran nesneleri de kapsayacak sekilde buyutur:
    maskenin sinir kutusu yukari %45, yanlara %8 genisletilir; orijinal maske (genlesme px) ile birlestirilir.
    Sinir kutusu KJ ImageCropByMaskAndResize'in bbox ciktisindan (x0,y0,x1,y1; 16'ya yuvarlanmis) alinir."""
    # kucuk kalinti benekleri (SAM3 artefakti) sinir kutusunu sisirmesin: bbox icin maske 10 px asindirilir
    ince = g.ekle("GrowMask", mask=[maske, 0], expand=-10, tapered_corners=False)
    kr = g.ekle("ImageCropByMaskAndResize", image=[img, 0], mask=[ince, 0], base_resolution=64, padding=0,
                min_crop_resolution=0, max_crop_resolution=16384)
    bb = g.ekle("BboxToInt", bboxes=[kr, 2], index=0)   # 0:x0 1:y0 2:x1 3:y1 (xyxy)

    def mat(ifade, **v):
        giris = {"expression": ifade}
        for k, nid in v.items():
            giris["values." + k] = nid
        return g.ekle("ComfyMathExpression", **giris)

    v = dict(a=[bb, 0], b=[bb, 1], c=[bb, 2], d=[bb, 3], e=[gs, 0], f=[gs, 1])
    gw = f"({yan}*(c-a))"
    # alcak/genis nesnelerde (sehpa) yukari pay kucultulur: arkasindaki mobilyaya (koltuk) tasmasin
    gh = f"(min({yukari}, max(0.2, 0.9*(d-b)/max(1, c-a)))*(d-b))"
    x0 = mat(f"max(0, a - {gw})", **v)
    x1 = mat(f"min(e, c + {gw})", **v)
    y0 = mat(f"max(0, b - {gh})", **v)
    y1 = mat("min(f, d + 4)", **v)
    wv = mat("max(16, a - b)", a=[x1, 1], b=[x0, 1])
    hv = mat("max(16, a - b)", a=[y1, 1], b=[y0, 1])
    taban = g.ekle("SolidMask", value=0.0, width=[gs, 0], height=[gs, 1])
    dik = g.ekle("SolidMask", value=1.0, width=[wv, 1], height=[hv, 1])
    kut = g.ekle("MaskComposite", destination=[taban, 0], source=[dik, 0], x=[x0, 1], y=[y0, 1], operation="add")
    gen = g.ekle("GrowMask", mask=[ince, 0], expand=genlesme + 10, tapered_corners=True)  # acilmis maske (benek yok)
    return g.ekle("MaskComposite", destination=[kut, 0], source=[gen, 0], x=0, y=0, operation="or")


def _mat(g, ifade, **v):
    giris = {"expression": ifade}
    for k, nid in v.items():
        giris["values." + k] = nid
    return g.ekle("ComfyMathExpression", **giris)


def _kolaj(g, img, gs, maske, ornek, doluluk=0.92, pay=36):
    """Urun fotografini (beyaz fon) anahtarlayip secili alana (maske sinir kutusu) alt-ortalanmis, en-boy orani
    korunarak, ham kolaj olarak gorsele yapistirir. Model yalnizca uyumlar (perspektif/isik/golge).
    -> (kolaj IMAGE dugumu, boyanacak MASK dugumu)"""
    ince = g.ekle("GrowMask", mask=[maske, 0], expand=-3, tapered_corners=False)
    kr = g.ekle("ImageCropByMaskAndResize", image=[img, 0], mask=[ince, 0], base_resolution=64, padding=0,
                min_crop_resolution=0, max_crop_resolution=16384)
    bb = g.ekle("BboxToInt", bboxes=[kr, 2], index=0)   # x0 y0 x1 y1
    urun = g.ekle("LoadImage", image=ornek)
    # urunu fondan ayir: SAM3 (beyaz urun/beyaz fon icin renk anahtari yetmez)
    ck = g.ekle("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors")
    enc = g.ekle("CLIPTextEncode", clip=[ck, 1], text="object:3")
    anahtar = g.ekle("SAM3_Detect", model=[ck, 0], image=[urun, 0], conditioning=[enc, 0], threshold=0.4,
                     refine_iterations=2, individual_masks=False)
    a1 = g.ekle("GrowMask", mask=[anahtar, 0], expand=-3, tapered_corners=False)   # benekler / kenar halesi
    a2 = g.ekle("GrowMask", mask=[a1, 0], expand=1, tapered_corners=False)
    pc = g.ekle("ImageCropByMask", image=[urun, 0], mask=[a2, 0])
    mi = g.ekle("MaskToImage", mask=[a2, 0])
    mc = g.ekle("ImageCropByMask", image=[mi, 0], mask=[a2, 0])
    ps = g.ekle("GetImageSize", image=[pc, 0])
    v = dict(a=[bb, 0], b=[bb, 1], c=[bb, 2], d=[bb, 3], p=[ps, 0], q=[ps, 1], e=[gs, 0])
    # alan = "zemin izi": mobilya genisligi izin genisligi kadar (%doluluk), alt kenar izin alt kenarinda,
    # yukseklik urunun en-boy oranindan gelir ve izin USTUNE dogru uzar (iz yuksekliginin en fazla 1.8 kati)
    sc = f"min((c-a)/p*{doluluk}, 1.8*(d-b)/q)"
    w2 = _mat(g, f"max(8, p*{sc})", **v)
    h2 = _mat(g, f"max(8, q*{sc})", **v)
    v2 = dict(v, w=[w2, 1], h=[h2, 1])
    px = _mat(g, "max(0, min(e - w, a + ((c-a) - w)/2))", **v2)
    py = _mat(g, "max(0, d - h)", **v2)
    ims = g.ekle("ImageScale", image=[pc, 0], upscale_method="lanczos", width=[w2, 1], height=[h2, 1],
                 crop="disabled")
    mis = g.ekle("ImageScale", image=[mc, 0], upscale_method="bilinear", width=[w2, 1], height=[h2, 1],
                 crop="disabled")
    ms = g.ekle("ImageToMask", image=[mis, 0], channel="red")
    kolaj = g.ekle("ImageCompositeMasked", destination=[img, 0], source=[ims, 0], x=[px, 1], y=[py, 1],
                   resize_source=False, mask=[ms, 0])
    # boyanacak alan: yalnizca yapistirilan urunun siluetinin etrafi (golge/uyum payi) - kutunun tamami degil
    taban = g.ekle("SolidMask", value=0.0, width=[gs, 0], height=[gs, 1])
    sil = g.ekle("MaskComposite", destination=[taban, 0], source=[ms, 0], x=[px, 1], y=[py, 1], operation="add")
    alan = g.ekle("GrowMask", mask=[sil, 0], expand=int(pay), tapered_corners=True)
    return kolaj, alan


_MOB_AYAR = {
    # islem: (adim, colormatch, baglam_carpani, ref2_mp)
    "ekle": (6, 0.3, 2.2, 0.8),
    "degistir": (6, 0.3, 1.8, 0.8),
    "kaldir": (6, 0.3, 1.8, 0.8),
}


def _mobilya(p, g, gorsel, ornek):
    islem = (p.get("islem") or "ekle").lower()
    if islem not in ("ekle", "kaldir", "degistir"):
        raise ValueError("islem ekle, kaldir ya da degistir olmali")
    mid = p.get("mobilya_id")
    urun_tarif, _yol, urun_ad = KT.mobilya_bul(mid)
    tarif = (p.get("tarif") or "").strip()
    if islem != "kaldir" and not (urun_tarif or tarif or ornek):
        raise ValueError("Mobilya seçin, tarif yazın ya da ürün fotoğrafı yükleyin.")
    ay = dict(zip(("adim", "cm", "ctx", "ref_mp"), _MOB_AYAR[islem]))
    ay["isaret"] = "kolaj" if (ornek and islem != "kaldir") else "magenta"
    if isinstance(p.get("ayar"), dict):          # deneme/ince ayar (arayuz kullanmaz)
        ay.update(p["ayar"])
    # urun tarifi (Ingilizce)
    if tarif and urun_tarif:
        nm = f"{tarif} ({urun_tarif})"
    else:
        nm = tarif or urun_tarif or "piece of furniture shown in image 2"
    # --- maske
    img = g.ekle("LoadImage", image=gorsel)
    gs = g.ekle("GetImageSize", image=[img, 0])
    kutu = p.get("kutu") if isinstance(p.get("kutu"), dict) else None
    buyudu = False
    if p.get("_maske_adi"):
        mi = g.ekle("LoadImage", image=p["_maske_adi"])
        mr = g.ekle("ImageScale", image=[mi, 0], upscale_method="nearest-exact", width=[gs, 0],
                    height=[gs, 1], crop="disabled")
        maske = g.ekle("ImageToMask", image=[mr, 0], channel="red")
        alan = "elle çizilen maske"
    elif kutu:
        x, y, w, h, buyudu = _kutu_hazirla(kutu, buyu=(islem == "ekle"))
        maske = _dikdortgen_maske(g, gs, x, y, w, h)
        alan = f"kutu {w}x{h} px" + (" (alçak kutu yukarı uzatıldı)" if buyudu else "")
    elif p.get("noktalar"):
        ckpt = g.ekle("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors")
        sam_in = {"model": [ckpt, 0], "image": [img, 0], "threshold": 0.4, "refine_iterations": 2,
                  "individual_masks": False, "positive_coords": _noktalar(p["noktalar"])}
        if p.get("negatif"):
            sam_in["negative_coords"] = _noktalar(p["negatif"])
        maske = g.ekle("SAM3_Detect", **sam_in)
        alan = f"{len(p['noktalar'])} tıklama noktasıyla seçilen nesne"
    else:
        raise ValueError("Alan belirtin: maske, kutu ya da nesneye tıklama noktaları gerekli.")
    destek = False
    if islem == "kaldir" and ay.get("destek", True):
        # nesnenin ustunde/yaninda duran seyleri (bitki, kitap, lamba...) de kapsa
        maske = _destekli_maske(g, img, gs, maske)
        destek = True
    # --- kirp
    kolaj = bool(ornek) and islem != "kaldir" and ay["isaret"] == "kolaj"
    if kolaj:
        base, maske = _kolaj(g, img, gs, maske, ornek)
    else:
        base = img
    if p.get("_hata_ayikla"):
        mm = g.ekle("MaskToImage", mask=[maske, 0])
        g.ekle("SaveImage", images=[mm, 0], filename_prefix="maske_mobilya")
    if kolaj and p.get("_hata_ayikla"):
        g.ekle("SaveImage", images=[base, 0], filename_prefix="ara_kolaj_mobilya")
    crop = g.ekle(
        "InpaintCropImproved", image=[base, 0], mask=[maske, 0],
        downscale_algorithm="bilinear", upscale_algorithm="bicubic",
        preresize=False, preresize_mode="ensure minimum resolution",
        preresize_min_width=1024, preresize_min_height=1024,
        preresize_max_width=16384, preresize_max_height=16384,
        mask_fill_holes=True, mask_expand_pixels=8 if islem != "kaldir" else 4, mask_invert=False,
        mask_blend_pixels=16 if islem != "kaldir" else 28, mask_hipass_filter=0.1,
        extend_for_outpainting=False,
        extend_up_factor=1.0, extend_down_factor=1.0, extend_left_factor=1.0, extend_right_factor=1.0,
        context_from_mask_extend_factor=float(ay["ctx"]),
        output_resize_to_target_size=True, output_target_width=1024, output_target_height=1024,
        output_padding="32", device_mode="gpu (much faster)")
    # crop dugumu: 0 stitcher, 1 cropped_image, 2 cropped_mask
    pass_img = g.ekle("ImageScaleBy", image=[crop, 1], upscale_method="nearest-exact", scale_by=1.0)
    magenta = ay["isaret"] == "magenta"
    if kolaj:
        et = "Mobilya ekle" if islem == "ekle" else "Mobilya değiştir"
        prompt = ("Image 1 is a photo of a room into which a cut-out product photo of "
                  + (f"{nm}" if (tarif or urun_tarif) else "a piece of furniture")
                  + " has been roughly pasted as a collage"
                  + (" over the old furniture that must be replaced" if islem == "degistir" else "")
                  + ". Make it look as if this furniture is really standing in the room: keep its design, "
                  "colour, material and proportions exactly, but correct its perspective and scale to match "
                  "the room, light it with the room's existing light direction and colour, add soft realistic "
                  "contact shadows and reflections on the floor, and blend the edges completely. "
                  + ("Remove any trace of the old furniture. " if islem == "degistir" else "")
                  + "Do not change anything else in the room. Photorealistic.")
    elif islem == "ekle":
        urun = (f"the furniture shown in image 2 ({nm})" if (ornek and (tarif or urun_tarif)) else
                "the furniture shown in image 2" if ornek else nm)
        prompt = (("Image 1 contains a flat magenta (#FF00FF) shape marking where new furniture must be placed. "
                   if magenta else "Image 1 is an interior photo. ")
                  + f"Place {urun} " + ("inside the magenta shape" if magenta else "in the centre of the picture")
                  + ", as a real full-size piece standing on the floor, resting on the floor with its full "
                  "height and depth, at correct real-world scale and in the room's perspective, lit by the "
                  "scene's existing light with soft matching contact shadows on the floor. "
                  + ("Reproduce the furniture of image 2 faithfully: same shape, proportions, colour and "
                     "material, only rotated to suit the room's perspective. " if ornek else "")
                  + ("Leave no magenta in the result. " if magenta else "")
                  + "Do not change anything else in the room. Photorealistic.")
        et = "Mobilya ekle"
    elif islem == "degistir":
        prompt = (("Image 1 has the furniture to replace painted over in flat magenta (#FF00FF). Replace the whole "
                   "magenta shape with " if magenta else "Replace the furniture in the centre of image 1 with ")
                  + (f"the furniture shown in image 2 ({nm})" if ornek and (tarif or urun_tarif) else
                     "the furniture shown in image 2" if ornek else nm)
                  + ", in the same position and covering the same footprint, correct real-world scale and "
                  "perspective, matching the scene's light, with soft contact shadows. "
                  + ("Reproduce the new furniture of image 2 faithfully: same shape, colour and material. "
                     if ornek else "")
                  + ("Leave no magenta in the result. " if magenta else "")
                  + "Do not change anything else in the room. Photorealistic.")
        et = "Mobilya değiştir"
    else:
        prompt = ("Image 1 has the unwanted object and everything resting on it painted over in flat magenta "
                  "(#FF00FF). Remove it completely, together with its shadow, and reconstruct exactly what "
                  "would be behind and beneath it: continue the wall surface, the skirting board and the "
                  "floor boards or tiles consistently with the surrounding material, perspective and lighting. "
                  "Leave the space empty: no furniture, no plants, no books, no objects, no floating items, "
                  "no stains and no magenta. Other furniture, walls, windows and objects that are not the removed "
                  "item (for example a sofa or chair standing behind it) must stay exactly as they are. "
                  "Do not change anything else. Photorealistic.")
        et = "Nesne kaldır"
    prompt += _ek(p)
    if magenta:
        # secili alan magenta ile boyanir: model ne yapilacagini gorsel olarak anlar
        boya = g.ekle("EmptyImage", width=1024, height=1024, batch_size=1, color=16711935)
        isaretli = g.ekle("ImageCompositeMasked", destination=[pass_img, 0], source=[boya, 0], x=0, y=0,
                          resize_source=True, mask=[crop, 2])
        refs = [isaretli]
    else:
        refs = [pass_img]
    mps = [1.0]
    if islem != "kaldir" and ornek and (not kolaj or ay.get("ref2")):
        refs.append(g.ekle("LoadImage", image=ornek))
        mps.append(float(ay["ref_mp"]))
    dec = _klein(g, prompt, refs, _seed(p), ref_mps=mps, adim=int(ay["adim"]), kaydet=False)
    cm = g.ekle("ColorMatch", image_ref=[pass_img, 0], image_target=[dec, 0], method="mkl",
                strength=float(ay["cm"]))
    st = g.ekle("InpaintStitchImproved", stitcher=[crop, 0], inpainted_image=[cm, 0])
    g.ekle("SaveImage", images=[st, 0], filename_prefix="sonuc_mobilya")
    rapor = [f"İşlem: {et}"]
    if islem != "kaldir":
        rapor.append("Mobilya: " + (urun_ad or tarif or "ürün fotoğrafındaki mobilya")
                     + (" (ürün fotoğrafı seçilen alana kolaj olarak yerleştirilip sahneye uyumlandı)" if kolaj
                        else " (ürün fotoğrafı 2. referans)" if ornek else ""))
    rapor.append(f"Alan: {alan}")
    if destek:
        rapor.append("Nesnenin üstünde/yanında duran eşyalar da (bitki, kitap vb.) kaldırılan alana dahil edildi; "
                     "duvar, süpürgelik ve zemin yeniden kuruldu")
    rapor.append("Yalnızca seçilen alan ve çevresi yeniden çizildi; kalan görüntü korundu")
    return rapor


# ------------------------------------------------------------------ 6) buyut
_ZENGIN = {
    1: ("Add fine realistic material detail and crisp micro-texture to every surface, keep everything "
        "identical: same composition, objects, colours, lighting, geometry and camera. Do not add or remove "
        "anything."),
    2: ("Re-render this image with much richer photographic detail: pronounced material micro-texture (wood "
        "grain, stone pores, brick and mortar relief, fabric weave, glass reflections, foliage leaves), crisp "
        "edges, realistic fine surface wear and depth. Keep the composition, geometry, objects, colours, "
        "lighting and camera exactly identical; do not add, remove or move anything."),
}


def _buyut(p, g, gorsel):
    hedef = (p.get("hedef") or "4k").lower()
    try:
        yar = int(p.get("yaraticilik") or 0)
    except (TypeError, ValueError):
        yar = 0
    yar = yar if yar in (0, 1, 2) else 0
    rapor = []
    # SeedVR2 DiT asamasi tile'lanamaz: 8 GB VRAM'de dogrudan 8K (7680 px) CUDA OOM verir (denendi).
    # Bu yuzden 8K = SeedVR2 ile 4K (en uzun kenar 3840) + 2x Lanczos. resolution=3840 ve
    # max_resolution=3840 birlikte en uzun kenari 3840'a sabitler.
    hedef_px = 3840
    img = g.ekle("LoadImage", image=gorsel)
    kaynak = img
    if yar > 0:
        # klein zenginlestirme (ara adim, kaydedilmez): giris ~2 MP'ye getirilir, en-boy orani korunur
        kaynak = _klein(g, _ZENGIN[yar] + _ek(p), [img], _seed(p), mp_out=2.0, kaydet=False)
    dit = g.ekle("SeedVR2LoadDiTModel", model="seedvr2_ema_3b_fp8_e4m3fn.safetensors", device="cuda:0",
                 blocks_to_swap=32, swap_io_components=True, offload_device="cpu",
                 cache_model=False, attention_mode="sdpa")
    vae = g.ekle("SeedVR2LoadVAEModel", model="ema_vae_fp16.safetensors", device="cuda:0",
                 encode_tiled=True, encode_tile_size=1024, encode_tile_overlap=128,
                 decode_tiled=True, decode_tile_size=1024, decode_tile_overlap=128,
                 tile_debug="false", offload_device="cpu", cache_model=False)
    up_res = hedef_px
    up = g.ekle("SeedVR2VideoUpscaler", image=[kaynak, 0], dit=[dit, 0], vae=[vae, 0], seed=_seed(p),
                resolution=up_res, max_resolution=hedef_px, batch_size=1, uniform_batch_size=False,
                color_correction="lab", temporal_overlap=0, prepend_frames=0, input_noise_scale=0.0,
                latent_noise_scale=0.0, offload_device="cpu", enable_debug=False)
    son = up
    if hedef == "8k":
        son = g.ekle("ImageScaleBy", image=[up, 0], upscale_method="lanczos", scale_by=2.0)
    g.ekle("SaveImage", images=[son, 0], filename_prefix="sonuc_buyut")
    if yar == 1:
        rapor.append("Yaratıcılık 1 (dengeli): önce klein ile hafif malzeme detayı zenginleştirme (~2 MP), sonra SeedVR2")
    elif yar == 2:
        rapor.append("Yaratıcılık 2 (yaratıcı): önce klein ile güçlü detay zenginleştirme (~2 MP), sonra SeedVR2")
        rapor.append("Not: zenginleştirme adımı küçük ayrıntıları yeniden çizer; sonucu orijinalle karşılaştırın")
    else:
        rapor.append("Yaratıcılık 0 (sadık): yalnızca SeedVR2, detay uydurulmaz")
    if hedef == "8k":
        rapor.append("8K: SeedVR2 3B (fp8) ile 4K (3840 px) yapay zeka büyütme, ardından 2x Lanczos ile 7680 px")
        rapor.append("Not: 8 GB VRAM'de doğrudan 8K SeedVR2 bellek yetmediği için son 2x adım klasik ölçekleme; "
                     "ekstra detay üretilmez, yalnızca piksel sayısı artar")
    else:
        rapor.append(f"SeedVR2 3B (fp8) ile 4K büyütme: en uzun kenar {hedef_px} px")
    rapor.append("VRAM için blok takası (32 blok), CPU offload ve tile'lı VAE kodlama/çözme kullanıldı")
    rapor.append("Renkler LAB yöntemiyle orijinale eşlendi; kompozisyon değişmez, detay/keskinlik artar")
    if (p.get("oran") or "kaynak") != "kaynak":
        rapor.append("Not: büyütme aracı en-boy oranını değiştirmez; 'oran' seçimi yoksayıldı")
    return rapor


# ------------------------------------------------------------------ ana giris
def workflow(arac, p, gorsel_adi, ornek_adi):
    g = _G()
    p = dict(p or {})
    if arac != "yazi" and not gorsel_adi:
        raise ValueError("gorsel gerekli")
    if arac == "sihirli":
        rapor = _sihirli(p, g, gorsel_adi)
    elif arac == "sahne":
        rapor = _sahne(p, g, gorsel_adi, ornek_adi)
    elif arac == "stil":
        rapor = _stil(p, g, gorsel_adi, ornek_adi)
    elif arac == "kamera":
        rapor = _kamera(p, g, gorsel_adi)
    elif arac == "yazi":
        rapor = _yazi(p, g)
    elif arac == "buyut":
        rapor = _buyut(p, g, gorsel_adi)
    elif arac == "mobilya":
        rapor = _mobilya(p, g, gorsel_adi, ornek_adi)
    else:
        raise ValueError(f"bilinmeyen arac: {arac}")
    return g.w, rapor


