# Yerel Render Stüdyosu — sözleşme v3 (referans siteden gözlenen işlevler)

v2 (`API_SOZLESME.md`) geçerli; aşağıdakiler EKLENİR/DEĞİŞİR. Seçenek adları referans arayüzde gözlenen
genel mimari terimlerdir; görseller/metin kopyalanmaz — tüm örnek görseller yerelde kendi modelimizle üretilir.

## Ortak
- Her `/api/uret` gövdesi `oran` alabilir: `kaynak` (vars., girdi oranı) | `1:1` | `4:3` | `16:9` | `4:5` | `3:4` | `9:16`.
- `GET /api/bilgi` ek alanları:
  - `kutuphane`: `{"malzeme": [{"id","ad","kategori","renk","gorsel"}], "stil": [{"id","ad","gorsel"}]}` — `gorsel` = `/api/varlik/<yol>` (yerelde üretilmiş swatch/stil görseli; yoksa null).
  - `secenekler`: aşağıdaki listeler (arayüz bunlardan çizer).
- `GET /api/varlik/<yol>` → `C:\AI\comfy\araclar\varliklar\<yol>` statik dosya (yalnızca bu klasör, path traversal yok).

## Malzeme Atama (çok katmanlı)
`arac:"malzeme"`, gövde: `katmanlar: [{mod, metin, noktalar, negatif, esik, maske_png (dataURL, isteğe bağlı: fırça/silgi ile elle düzeltilmiş maske; varsa SAM3 yerine bu kullanılır), malzeme_id | ornek, oturma (serbest metin: derz, ölçek, eskitme)}]`, `ek` (genel), `seed`, `renk_esle`.
Katmanlar sırayla tek workflow zincirinde uygulanır (katman N'nin çıktısı N+1'in girdisi). Eski tek-katman gövde de desteklenir.
`POST /api/maske` aynı kalır; yanıtın maske görselini arayüz fırça/silgi ile düzenleyip `maske_png` olarak geri gönderebilir.

Malzeme kütüphanesi (15 kategori, 68 öğe; id = `kategori_id/ad_id`):
- parke: açık gri meşe, bal meşe, beyaz badana ahşap, ceviz, koyu wenge, meşe doğal
- seramik: antrasit, bej mermer görünümlü, gri derzli, beyaz mat karo, küçük format beyaz, sıcak bej
- boya: açık gri, beyaz saten
- duvar_kagidi: dokulu gri, seyrek bitki, soft geometrik
- mermer: bej emperador, beyaz marmara zemin, gri damar, honlanmış beyaz, krem afyon, siyah marquina
- traverten: açık kahve, antik bej, sıcak gri, bej honlanmış, krem dolgulu, cilalı krem
- dogal_tas: andezit gri, arduvaz, bazalt koyu, kireç bej, moloz rustik, kumtaşı sıcak
- tezgah_tasi: gri damarlı kuvars, kırık beyaz granit
- lake: antrasit, beyaz parlak, siyah parlak, krem, soft gri
- ahsap_kapak: meşe kapak
- beton: antrasit brüt, beyaz beton, brüt orta, mikrosiment bej, brüt açık, mikrosiment gri
- tugla: beyaz badana, gri tuğla, klasik kırmızı, klinker antrasit, sarı tuğla, koyu kahve
- cam: bronz tint, gri tint, buzlu beyaz, yeşil tint, şeffaf
- kumas_deri: bej keten, gri kadife, siyah deri, kahve deri
- epoksi: açık beton gri, antrasit parlak, gri saten, beyaz, koyu gri
Mevcut 47 malzemelik listedeki dış cephe öğeleri (kompozit, HPL, corten, terrakota, perfore, giydirme cam, mantolama, krem dış boya) `dis_cephe` kategorisi olarak korunur.

## Sahne Düzenleme
Sahne bağlamı: `baglam`: `ic` | `dis` (arayüzde seçilir; vars. `dis`).
- `arka_plan` (pencere/arka manzara): `yok`, `cadde_mahalle`, `plaza_finans`, `site_bulvar`, `sahil_marina`, `ege_zeytinlik`, `akdeniz_palmiye`, `vadi_tepe`, `orman_yesillik`, `site_ici_avlu`; + `arka_plan_ornek` (dataURL, kendi referansı).
- `isik_dogal`: `yok`, `gunesli`, `bulutlu`, `gece`, `gun_batimi`; `isik_yapay` (çoklu, liste): `sarkit`, `spot`, `gizli`, `lineer_led`, `aplik`.
- `stil`: `yok`, `modern`, `minimalist`, `endustriyel`, `klasik`, `art_deco`, `iskandinav`, `rustik`, `bohem`, `japandi`, `biyofilik`.
- `renk`: `yok`, `huzur`, `enerjik`, `prestij`, `nese`, `siklik`, `doga`.
- `yasam`: `yok`, `bos`, `sabah`, `aksam`, `calisma`.
- v2'deki `hava`, `peyzaj`, `insan`, `arac_yogunluk` dış mekân için korunur.

## Sihirli Dokunuş
- `mod`: `direkt` | `rehberli`. Direkt = mevcut davranış (tip + ışık otomatik/vars.).
- Rehberli: `cevaplar`: `{isik, render_stili, tasarim_stili, atmosfer, insan}` (her biri seçenek metni veya serbest metin).
- Soru setleri sahne tipine göre sabit (VLM yok): `GET /api/bilgi` → `secenekler.sihirli_sorular[tip]` = 5 soru `{anahtar, soru, aciklama, secenekler[3], onerilen}`; tipler: `site, villa, ic_mekan, restoran, mutfak, banyo, yatak_odasi, salon, ofis`.

## Stil Transferi
- `stil_id` (kütüphaneden; 11 stil: `modern_minimal, modern_sicak, iskandinav, klasik, avangart, neo_klasik, rustik, endustriyel, akdeniz, luks, bohem`) VEYA `ornek` (kendi görseli). Stil kütüphane görselleri yerelde üretilir (iç + dış mekân örneği).

## Kamera Açısı
- `aci` (v2 listesi) VEYA `bolge`: `{x,y,w,h}` (görsel piksel koordinatı; "kendi açını seç": seçilen bölgeye odaklanan yeni yakın/detay görünüm üretilir).
- Birden fazla açı arayüzde sırayla kuyruğa alınır (v2 gibi).

## Yazıdan Render — detaylı seçim
`detay`: `{yapi_tipi: villa|villa_sitesi|apartman|bloklu_site|ticari, olcek: tek|site|kentsel_blok|tepe, konum: kent|kirsal|kiyi|dag, kat_sayisi:int, adet:int, yerlesim: organik|duzenli, havuz: var|yok|her_villada|ortak, bahce: var|yok, zemin_ticari: var|yok, cam_orani: az|orta|tam, sosyal:[sosyal_tesis,tenis,basket,cocuk_parki,yuruyus], otopark: acik|kapali|1|2, isik: ogle|altin_saat|mavi_saat|bulutlu|gece, peyzaj: akdeniz|orman|modern_minimal|park|kiyi, kamera: goz|hafif_yuksek|drone_genel|drone_tepe|yakin_cephe, insan: 0-3, arac: 0-3, odak: havuz|bahce|cephe|cevre, not:str}` — sunucu bunlardan İngilizce prompt kurar; `prompt` ile birleştirilir. `stil_id` isteğe bağlı (yoksa "gündelik Türk konut cephesi"). Hazır örnekler `oneriler` (v2) korunur.

## Çözünürlük Yükseltme
- `hedef`: `4k`|`8k`; `yaraticilik`: 0|1|2 — 0 = yalnızca SeedVR2 (sadık); 1 = önce klein ile hafif detay zenginleştirme (~2 MP, "add fine realistic material detail, keep everything identical"), sonra SeedVR2; 2 = daha güçlü zenginleştirme. `ek` serbest istek.


## Gerçek şekil

Aşağıdaki JSON, çalışan `sunucu.py`'nin `GET /api/bilgi` yanıtından üretilmiştir (listeler kısaltılmıştır: ilk 2 öğe + `...`). Tüm seçenek listeleri `[{id, ad}]` biçimindedir; İngilizce istem parçaları sunucuda kalır.

- Malzeme kütüphanesi: **90 öğe** (v3 listesi 69 öğe + 21 `dis_cephe`), 16 kategori; stil: **11**; mobilya: **28** (+ kullanıcı öğeleri `kaynak:"kullanici"`).
- `gorsel` = `/api/varlik/<yol>` (yoksa `null`). `kaynak`: `"hazir"` | `"kullanici"`.
- `kutuphane.malzeme[].id` = `kategori_id/ad_id` (dış cephe için eski kısa id'ler de kabul edilir: `tugla`, `kompozit`, ...). Eski iç mekân id'leri (`parke`, `ic_boya`, ...) yalnızca `malzemeler` (v2) alanında ve `malzeme_id` olarak çözümlenir.
- Kullanıcı malzemeleri: `kategori_id:"kullanici"`, `renk:"#bdbdbd"`.
- `secenekler.sahne.seviye` `peyzaj/insan/arac_yogunluk` için 0/1/2; alan hiç gönderilmezse dokunulmaz.
- Sihirli rehberli `cevaplar[anahtar]` = seçenek `id`, seçenek `ad` ya da serbest metin; eksik anahtarlar için `onerilen` kullanılır.
- Yazı `detay`: `kat_sayisi`, `adet` tam sayı; `sosyal` liste; `otopark` `acik|kapali|1|2`.

```json
{
 "comfy": true,
 "oneriler": [
  {
   "ad": "İstanbul modern apartman cephesi",
   "prompt": "Photorealistic exterior of a modern 8-storey Turkish residential apartment building in an Istanbul neighbourhood, light travertine and white plaster facade with wooden-look aluminium balcony screens, large glass balconies, ground-floor shops with warm lit shop windows, tree-lined pavement, parked cars, pedestrians, late afternoon golden light, soft clouds, professional architectural photography, wide-angle, sharp detail"
  },
  {
   "ad": "Bodrum beyaz villa",
   "prompt": "Photorealistic luxury contemporary white villa in Bodrum, Turkey, minimalist cubic volumes with flat roofs, floor-to-ceiling glass, a large infinity pool in front, wooden pergola, olive trees and lavender, sea view beyond, warm sunset light, loungers by the pool, architectural magazine photograph, ultra detailed"
  },
  "..."
 ],
 "malzemeler (v2, geriye uyum)": [
  {
   "id": "tugla",
   "ad": "Kırmızı tuğla",
   "renk": "#a4472f",
   "kategori": "Dış cephe"
  },
  {
   "id": "klinker",
   "ad": "Klinker tuğla",
   "renk": "#7a3b2a",
   "kategori": "Dış cephe"
  },
  "..."
 ],
 "kutuphane": {
  "kategoriler": [
   {
    "id": "parke",
    "ad": "Parke"
   },
   {
    "id": "seramik",
    "ad": "Seramik"
   },
   "..."
  ],
  "mobilya_kategoriler": [
   "Oturma",
   "Masa",
   "..."
  ],
  "malzeme": [
   {
    "id": "parke/acik_gri_mese",
    "ad": "Açık gri meşe",
    "kategori": "Parke",
    "kategori_id": "parke",
    "renk": "#b9b2a7",
    "gorsel": "/api/varlik/malzeme/parke/acik_gri_mese.webp",
    "kaynak": "hazir"
   },
   {
    "id": "parke/bal_mese",
    "ad": "Bal meşe",
    "kategori": "Parke",
    "kategori_id": "parke",
    "renk": "#c28f55",
    "gorsel": "/api/varlik/malzeme/parke/bal_mese.webp",
    "kaynak": "hazir"
   },
   "..."
  ],
  "stil": [
   {
    "id": "modern_minimal",
    "ad": "Modern minimal",
    "gorsel": "/api/varlik/stil/modern_minimal.webp",
    "kaynak": "hazir"
   },
   {
    "id": "modern_sicak",
    "ad": "Modern sıcak",
    "gorsel": "/api/varlik/stil/modern_sicak.webp",
    "kaynak": "hazir"
   },
   "..."
  ],
  "mobilya": [
   {
    "id": "ucli_koltuk",
    "ad": "Üçlü koltuk",
    "kategori": "Oturma",
    "gorsel": "/api/varlik/mobilya/ucli_koltuk.webp",
    "kaynak": "hazir"
   },
   {
    "id": "kose_koltuk",
    "ad": "Köşe koltuk",
    "kategori": "Oturma",
    "gorsel": "/api/varlik/mobilya/kose_koltuk.webp",
    "kaynak": "hazir"
   },
   "..."
  ]
 },
 "secenekler": {
  "oran": [
   {
    "id": "kaynak",
    "ad": "Girdi oranı"
   },
   {
    "id": "1:1",
    "ad": "1:1"
   },
   "..."
  ],
  "sahne": {
   "baglam": [
    {
     "id": "ic",
     "ad": "İç mekân"
    },
    {
     "id": "dis",
     "ad": "Dış mekân"
    }
   ],
   "arka_plan": [
    {
     "id": "yok",
     "ad": "Değiştirme"
    },
    {
     "id": "cadde_mahalle",
     "ad": "Cadde / mahalle"
    },
    "..."
   ],
   "isik_dogal": [
    {
     "id": "yok",
     "ad": "Değiştirme"
    },
    {
     "id": "gunesli",
     "ad": "Güneşli"
    },
    "..."
   ],
   "isik_yapay": [
    {
     "id": "sarkit",
     "ad": "Sarkıt avize"
    },
    {
     "id": "spot",
     "ad": "Spot ışık"
    },
    "..."
   ],
   "stil": [
    {
     "id": "yok",
     "ad": "Değiştirme"
    },
    {
     "id": "modern",
     "ad": "Modern"
    },
    "..."
   ],
   "renk": [
    {
     "id": "yok",
     "ad": "Değiştirme"
    },
    {
     "id": "huzur",
     "ad": "Huzur"
    },
    "..."
   ],
   "yasam": [
    {
     "id": "yok",
     "ad": "Değiştirme"
    },
    {
     "id": "bos",
     "ad": "Boş / sunum"
    },
    "..."
   ],
   "hava": [
    {
     "id": "yok",
     "ad": "Değiştirme"
    },
    {
     "id": "acik",
     "ad": "Açık"
    },
    "..."
   ],
   "seviye": [
    {
     "id": 0,
     "ad": "Yok"
    },
    {
     "id": 1,
     "ad": "Az"
    },
    "..."
   ]
  },
  "sihirli": {
   "mod": [
    {
     "id": "direkt",
     "ad": "Direkt"
    },
    {
     "id": "rehberli",
     "ad": "Rehberli"
    }
   ],
   "tip": [
    {
     "id": "site",
     "ad": "Site / konut kompleksi"
    },
    {
     "id": "villa",
     "ad": "Villa"
    },
    "..."
   ],
   "isik": [
    {
     "id": "altin_saat",
     "ad": "Altın saat"
    },
    {
     "id": "gun_isigi",
     "ad": "Gün ışığı"
    },
    "..."
   ]
  },
  "kamera": {
   "aci": [
    {
     "id": "kus_bakisi",
     "ad": "Kuş bakışı (drone)"
    },
    {
     "id": "goz_hizasi",
     "ad": "Göz hizası (sokak)"
    },
    "..."
   ]
  },
  "yazi": {
   "yapi_tipi": [
    {
     "id": "villa",
     "ad": "Villa"
    },
    {
     "id": "villa_sitesi",
     "ad": "Villa sitesi"
    },
    "..."
   ],
   "olcek": [
    {
     "id": "tek",
     "ad": "Tek yapı"
    },
    {
     "id": "site",
     "ad": "Site"
    },
    "..."
   ],
   "konum": [
    {
     "id": "kent",
     "ad": "Kent"
    },
    {
     "id": "kirsal",
     "ad": "Kırsal"
    },
    "..."
   ],
   "yerlesim": [
    {
     "id": "organik",
     "ad": "Organik"
    },
    {
     "id": "duzenli",
     "ad": "Düzenli"
    }
   ],
   "havuz": [
    {
     "id": "yok",
     "ad": "Yok"
    },
    {
     "id": "var",
     "ad": "Var"
    },
    "..."
   ],
   "bahce": [
    {
     "id": "yok",
     "ad": "Yok"
    },
    {
     "id": "var",
     "ad": "Var"
    }
   ],
   "zemin_ticari": [
    {
     "id": "yok",
     "ad": "Yok"
    },
    {
     "id": "var",
     "ad": "Var"
    }
   ],
   "cam_orani": [
    {
     "id": "az",
     "ad": "Az"
    },
    {
     "id": "orta",
     "ad": "Orta"
    },
    "..."
   ],
   "sosyal": [
    {
     "id": "sosyal_tesis",
     "ad": "Sosyal tesis"
    },
    {
     "id": "tenis",
     "ad": "Tenis kortu"
    },
    "..."
   ],
   "otopark": [
    {
     "id": "acik",
     "ad": "Açık otopark"
    },
    {
     "id": "kapali",
     "ad": "Kapalı otopark"
    },
    "..."
   ],
   "isik": [
    {
     "id": "ogle",
     "ad": "Öğle"
    },
    {
     "id": "altin_saat",
     "ad": "Altın saat"
    },
    "..."
   ],
   "peyzaj": [
    {
     "id": "akdeniz",
     "ad": "Akdeniz"
    },
    {
     "id": "orman",
     "ad": "Orman"
    },
    "..."
   ],
   "kamera": [
    {
     "id": "goz",
     "ad": "Göz hizası"
    },
    {
     "id": "hafif_yuksek",
     "ad": "Hafif yüksek"
    },
    "..."
   ],
   "odak": [
    {
     "id": "havuz",
     "ad": "Havuz"
    },
    {
     "id": "bahce",
     "ad": "Bahçe"
    },
    "..."
   ],
   "insan": [
    {
     "id": 0,
     "ad": "Yok"
    },
    {
     "id": 1,
     "ad": "Az"
    },
    "..."
   ],
   "arac": [
    {
     "id": 0,
     "ad": "Yok"
    },
    {
     "id": 1,
     "ad": "Az"
    },
    "..."
   ]
  },
  "buyut": {
   "hedef": [
    {
     "id": "4k",
     "ad": "4K"
    },
    {
     "id": "8k",
     "ad": "8K"
    }
   ],
   "yaraticilik": [
    {
     "id": 0,
     "ad": "Sadık",
     "aciklama": "Yalnızca SeedVR2: detay eklemez, görüntüyü birebir korur"
    },
    {
     "id": 1,
     "ad": "Dengeli",
     "aciklama": "Önce hafif malzeme detayı zenginleştirme, sonra SeedVR2"
    },
    "..."
   ]
  },
  "sihirli_sorular": {
   "<tip: site|villa|ic_mekan|restoran|mutfak|banyo|yatak_odasi|salon|ofis>": [
    {
     "anahtar": "isik",
     "soru": "Mutfak ışığı nasıl olsun?",
     "aciklama": "Mekânın ışığı görüntünün havasını en çok belirleyen unsurdur.",
     "secenekler": [
      {
       "id": "tezgah_led",
       "ad": "Tezgâh üstü LED"
      },
      {
       "id": "sarkit",
       "ad": "Yemek masası sarkıtı"
      },
      {
       "id": "dolap_alti",
       "ad": "Dolap altı ışık"
      }
     ],
     "onerilen": "tezgah_led"
    },
    "... (toplam 5 soru: isik, render_stili, tasarim_stili, atmosfer, insan)"
   ]
  }
 }
}
```

## Uygulama notları (backend)
- Çıktı boyutu: `oran != kaynak` iken kenar araçları aynı megapiksel, istenen oranda latent üretir (girdi yeniden kompoze edilir); `buyut` oranı yoksayar. `kamera.bolge` kutusu %15 büyütülür, ~1.2 MP çıktı.
- `mobilya` ve kullanıcı kütüphanesi uçları için bkz. `API_SOZLESME_mobilya.md` ve `API_SOZLESME_kullanici_kutuphane.md`. Mobilya: seçili alan modele magenta dolgu olarak gösterilir (kutu/maske alanı nesnenin kaplayacağı yüksekliği de içermeli); `kutuphane.mobilya` = `[{id, ad, kategori, gorsel, kaynak}]`, 28 hazır öğe (id'ler: ucli_koltuk, kose_koltuk, ... saksi_agac).
- Kullanıcı kütüphanesi: `POST /api/kutuphane`, `POST /api/kutuphane/url` (SSRF korumalı), `PATCH|DELETE /api/kutuphane/<id>`; `malzeme_id|mobilya_id|stil_id = k_xxxxxxxx` seçilince görsel ref 2 olur.
- Kütüphane görselleri `araclar/varlik_uret.py` ile (devam edilebilir) üretilir: `python varlik_uret.py [--yalniz malzeme|stil|mobilya] [--yeniden id1,id2 --seed N]`.
