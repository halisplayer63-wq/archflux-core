# Yerel Render Stüdyosu — sözleşme v4 (referans yardım merkezinden çıkan farklar, Faz 1)

v2/v3/mobilya/kullanıcı-kütüphanesi sözleşmeleri geçerli; aşağıdakiler eklenir/değişir.
Türkçe metinler doğru karakterlerle; modele giden istemler İngilizce.

## A. Otomatik görsel analizi (VLM yok — SAM3 ile)
`POST /api/analiz` `{gorsel: dataURL}` → `{baglam: "ic"|"dis", tip: <sihirli tip id>, kaynak_turu: "render"|"model", guven: 0-1, ayrinti: {...}}`
- Sunucu tek bir ComfyUI işinde birkaç SAM3_Detect metin istemi çalıştırır (ör. "sky", "building facade", "ceiling",
  "bed", "kitchen counter", "bathtub", "toilet", "sofa", "dining table", "office desk", "shop shelves", "restaurant tables",
  "swimming pool", "tree") ve maske alanlarından (PreviewImage/SaveImage + PIL ile piksel oranı) karar verir:
  gökyüzü+cephe → dış (havuz/ağaç yoğun + tek yapı → villa, çok bloklu → site, aksi apartman/ticari);
  tavan + iç nesneler → iç; oda tipi en baskın nesneden (yatak→yatak_odasi, tezgâh→mutfak, küvet/klozet→banyo,
  kanepe→salon, masa+sandalye çok→restoran, ofis masası→ofis, raf→magaza).
- `kaynak_turu`: PIL ile — ortalama doygunluk çok düşük (gri/beyaz kil model) veya görüntünün >%30'u saf siyah/saf beyaz
  düz alan (siyah void) → "model"; aksi "render". Analiz ~10-20 sn; sonuç önbelleğe (görsel hash) alınır.
- Arayüz görsel yüklenince bunu arka planda çağırır, sonucu "Tespit özeti: İç mekân · Mutfak · Render" olarak gösterir,
  Sihirli/Sahne/Kamera'da baglam+tip ön-seçer (kullanıcı değiştirebilir).

## B. Sihirli Dokunuş v2
Tipler: dış = `site, villa, apartman, ticari_bina`; konut iç = `salon, mutfak, yatak_odasi, banyo, ic_mekan`;
ticari iç = `restoran, ofis, magaza, lobi`.
Soru setleri (rehberli, her soru 3 seçenek + onerilen + "Kendi cevabım" + "Vazgeç — yapay zekâ seçsin"):
- dış: `isik`, `render_stili`, `cevre` (Büyükşehir kentsel doku / Sakin site-banliyö / Doğa-kıyı — not: uzak silüet
  garantisi değil, atmosfer yönlendirmesi), `atmosfer`, `yasam` (insan/araç).
- konut iç: `isik`, `render_stili`, `ic_stil`, `atmosfer`, `yasam` (mekâna uygun figür: Yok—boş mimari / Az / Mekâna uygun yaşam).
- ticari iç: `isik`, `render_stili`, `ticari_konsept` (avangart DEĞİL; ör. sıcak bistro / modern minimal mağaza / kurumsal),
  `atmosfer`, `yasam`.
- `malzeme` sorusu YALNIZCA `kaynak_turu == "model"` ise eklenir (6. soru; malzeme paleti, iç/dış'a göre).
`/api/bilgi` → `secenekler.sihirli_sorular[tip]` mevcut şekil; ek olarak `secenekler.sihirli.tip[]` öğelerinde `grup`:
`dis|konut_ic|ticari_ic`, ve `secenekler.sihirli_malzeme_sorusu: {ic: soru, dis: soru}`.
Direkt: iç mekânda `yasam` varsayılanı **boş** (insansız); dışta onerilen. Işık kartlarında kullanım etiketi:
`{id, ad, aciklama, kullanim}` (ör. Gün ışığı → "Sosyal medya · İlan görseli · Güncel proje tanıtımı").
`/api/uret` sihirli gövdesi: `mod, tip, isik, cevaplar{...}, kaynak_turu, ek, seed`. `kaynak_turu=="model"` iken istem:
"convert this 3D model / clay / black-void export into a photorealistic photograph: invent realistic materials,
ground plane and near surroundings, keep camera and massing".

### Revizyon (arayüz davranışı)
İlk sonuçtan sonra Sihirli paneli **Revizyon** başlığına döner: seçimlerin özeti (her satır kilitli; "Değiştir" ile o soru
yeniden açılır), tek **Ek** satırı (ilk üretimden önce genel yazı kutusu yok), düğme **Revizyon yap** → her zaman **orijinal
kaynak** görselden, aynı seçimler + ek + yeni seed. Sonuçlar şeride eklenir. **Yeniden başla** (kaynak + şerit temizlenir),
**Kaynağı değiştir** (şerit kalır). Sonuç kartında **Sahne Düzenleme'de arka plan ekle** (sonucu Sahne'ye kaynak olarak
gönderir — iki adımlı akış) ve **Final render (büyüt)** kısayolları.

## C. Kalıcı kütüphane ve projeler
- Tüm sonuçlar kalıcı kaydedilir: `C:\AI\comfy\araclar\kutuphane_renderlar\<proje_id>\<zaman>_<arac>.png` + `renderlar.json`
  (id, proje, arac, kaynak dosyası, sonuc dosyası, rapor, parametre özeti, tarih, süre).
- `GET /api/projeler` → `[{id, ad, adet, son}]`; `POST /api/projeler {ad}`; `PATCH /api/projeler/<id> {ad}`;
  `DELETE /api/projeler/<id>` (renderları "Genel"e taşı — silmez). İlk açılışta "Genel" oluşur.
- `GET /api/renderlar?proje=<id>&arac=&sayfa=` → `[{id, proje, arac, tarih, sonuc_url, kaynak_url, kucuk_url, rapor, ...}]`;
  `DELETE /api/renderlar/<id>`; `PATCH /api/renderlar/<id> {proje}` (taşı).
- `/api/uret` ve `/api/maske` gövdesi `proje` (id) alabilir; iş bitince (durum "bitti" ilk kez görüldüğünde) sunucu
  sonucu kütüphaneye kopyalar; `durum` yanıtına `render_id` eklenir. Küçük resim (512 px webp) üretilir.
- `GET /api/kutuphane_dosya/<yol>` güvenli statik servis (yalnız kutuphane_renderlar altı).
- Arayüz: üst çubukta **Aktif proje** seçici (+ yeni proje); araç panelinde "Kaydedilecek: <proje>"; sol rayda
  **Kütüphane** görünümü (proje kartları → render ızgarası, araç rozeti, tarih; kartta İndir / Kaynak olarak kullan /
  Final render / Taşı / Sil). Geçmiş şeridi kalıcı kütüphaneden (aktif proje, son 30) beslenir.

## D. Faz 2 (sonra)
Sahne "İstekler listesi" (chip+serbest metin tek liste, en fazla 10); dış Peyzaj / Canlandırma (insan, araç, aydınlatma);
Stil kataloğuna dış cephe stilleri (Doğal Taş, Ahşap Aksan…) + iç/dış'a göre görsel; Büyütme 2x/4x/8x; Kamera: Vaziyet
planı, Ön/Sol/Sağ/Arka cephe bakışları, en fazla 4 seçim, "Sinematik Açı" (50–85 mm, sığ alan derinliği) hızlı revizyonu;
Ekstra İstek ipuçları kutusu; Cephe Tasarımı = Malzeme Atama + ışık/çevre ayarları.


## Gerçek şekil v4 (çalışan sunucudan; arayüz bunu esas alır)

### POST /api/analiz
İstek: `{"gorsel": "data:image/...;base64,..."}`. Yanıt (200):
```json
{"baglam": "ic", "tip": "mutfak", "tip_ad": "Mutfak", "kaynak_turu": "render", "guven": 0.74,
 "ayrinti": {"kapsama": {"sky": 0.03, "facade": 0.02, "ceiling": 0.06, "bed": 0.03, "counter": 0.04, "cabinet": 0.28, "...": 0.0},
             "kaynak": {"ort_doygunluk": 0.2, "renkli_oran": 0.6, "saf_siyah": 0.0, "saf_beyaz": 0.0},
             "puan": {"dis_puan": 0.0, "ic_puan": 2.3, "oda_puanlari": {"mutfak": 1.36, "yatak_odasi": 0.75, "...": 0.0}},
             "sure": 16.2},
 "onbellek": false}
```
- `baglam`: `"ic"|"dis"`; `tip`: sihirli tip id'lerinden biri (`ic_mekan` = oda tipi güvenle seçilemedi → genel iç mekân;
  dışta varsayılan `apartman`); `kaynak_turu`: `"render"|"model"`; `guven` 0.5–0.98 (tip belirsizse ≤ 0.55).
- Süre: ilk çağrı ~16–20 sn (GPU boşsa; ComfyUI kuyruğunda başka iş varsa uzar), aynı görsel (bayt hash) için `onbellek: true` ve anında.
  Sunucu aynı anda tek analiz çalıştırır. Hata: 400 (görsel eksik), 502 (ComfyUI kapalı), 500.
- Yalnızca bir ön-seçim ipucudur; kullanıcı değiştirebilir. Yeni oda tipleri (restoran/ofis/mağaza/lobi) ve dış tipler
  (site/villa/ticari_bina) için sezgisel eşikler gerçek örnekle sınanmadı; belirsizde `ic_mekan` / `apartman` döner.

### GET /api/projeler  →  `[{id, ad, adet, son}]`
```json
[{"id": "genel", "ad": "Genel", "adet": 4, "son": "2026-12-03T10:21:05"},
 {"id": "p18c98723", "ad": "Ayşe Villa", "adet": 0, "son": null}]
```
`genel` her zaman ilk, silinemez/yeniden adlandırılamaz (400). Diğerleri son etkinliğe göre.
- `POST /api/projeler {ad}` → `{id, ad, adet:0, son:null}` (aynı ad varsa mevcut proje + `var:true`; boş ad → 400)
- `PATCH /api/projeler/<id> {ad}` → `{ok:true, proje:{id, ad}}`
- `DELETE /api/projeler/<id>` → `{ok:true, tasinan:<n>}` (renderlar "Genel"e taşınır, silinmez)

### GET /api/renderlar?proje=<id>&arac=<arac>&sayfa=<1..>  →  dizi (yeni → eski, sayfa başına 30; boş dizi = son sayfa)
```json
[{"id": "r3f9a1c2b4d", "proje": "genel", "arac": "sihirli", "tarih": "2026-12-03T10:21:05", "sure": 41.2,
  "sonuc_url": "/api/kutuphane_dosya/genel/20261203_102105_sihirli.png",
  "kaynak_url": "/api/kutuphane_dosya/genel/20261203_102105_sihirli_kaynak.png",
  "kucuk_url": "/api/kutuphane_dosya/genel/_kucuk/20261203_102105_sihirli.webp",
  "rapor": ["Işık: ...", "..."], "parametre": {"mod": "rehberli", "tip": "mutfak", "seed": 7}}]
```
- `proje`/`arac` boşsa süzgeç yok. `kaynak_url` yoksa `null`. `arac`: istekteki araç (`sihirli|sahne|stil|kamera|yazi|buyut|mobilya|malzeme`).
- `DELETE /api/renderlar/<id>` → `{ok:true}` (dosyalar da silinir; 404 yoksa)
- `PATCH /api/renderlar/<id> {proje}` → `{ok:true, render:{...yeni url'lerle}}` (taşıma sonrası URL'ler DEĞİŞİR; listeyi yenileyin)
- `GET /api/kutuphane_dosya/<yol>` yalnız `kutuphane_renderlar` altındaki png/webp/jpg; `..`, mutlak yol, `:` → 404.

### /api/uret ve /api/maske gövdesine `proje`
`proje` (id) isteğe bağlı; gönderilmez ya da bilinmeyen id ise `genel`. **Yalnız `/api/uret` işleri kaydedilir**;
`/api/maske` yalnız önizleme olduğu için kütüphaneye yazılmaz (`proje` kabul edilir, etkisi yoktur).

### GET /api/durum/<is_id> eklentileri
`bitti` yanıtına `render_id` (kütüphane kaydı id'si, `sonuc_url` yoksa/kayıt başarısızsa `null`) ve `proje` (kaydın proje id'si) eklendi;
diğer durumlarda `render_id: null`. Kayıt iş ilk kez "bitti" görüldüğünde BİR KEZ yapılır; tekrar sorgularda aynı `render_id` döner.
`sonuc_url` hâlâ ComfyUI çıktısına (`/api/gorsel/...`) işaret eder; kalıcı adres için `/api/renderlar` listesindeki `sonuc_url` kullanılır.

### secenekler eklentileri (GET /api/bilgi → secenekler)
- `sihirli.tip[]`: `{id, ad, baglam: "ic"|"dis", grup: "dis"|"konut_ic"|"ticari_ic"}`; sıra gruplara göre:
  `site, villa, apartman, ticari_bina | salon, mutfak, yatak_odasi, banyo, ic_mekan | restoran, ofis, magaza, lobi`.
- `sihirli.isik_ic[]` ve `sihirli.isik_dis[]`: `{id, ad, aciklama, kullanim}` (ör. `"kullanim": "Sosyal medya · İlan görseli · Güncel proje tanıtımı"`).
  Direkt ışık id'leri: iç `ic_gun|ic_altin|ic_aksam|ic_gece`, dış `altin_saat|gun_isigi|mavi_saat`. Direkt varsayılanı: iç `ic_gun`, dış `altin_saat`.
- `sihirli_sorular[tip]`: 5 soru `{anahtar, soru, aciklama, secenekler[{id, ad}], onerilen}`; sıra/anahtarlar gruba göre:
  - `dis`: `isik, render_stili, cevre, atmosfer, yasam`
  - `konut_ic`: `isik, render_stili, ic_stil, atmosfer, yasam`
  - `ticari_ic`: `isik, render_stili, ticari_konsept, atmosfer, yasam`
  `yasam` seçenekleri her tipte aynı id'ler: `yok | az | uygun`; `onerilen`: dış `uygun`, konut iç `yok`, ticari iç `az`.
  `cevre`: `kentsel | banliyo | doga` (açıklaması "uzak silüet garantisi değildir" uyarısı içerir).
- `sihirli_malzeme_sorusu`: `{ic: soru, dis: soru}` — aynı soru şekli, `anahtar: "malzeme"`. `sihirli_sorular`'a EKLENMEZ;
  yalnız `kaynak_turu=="model"` iken arayüz 6. soru olarak ekler (`tip`in `baglam`ına göre ic/dis). ic: `sicak_ahsap|endustri|tas_mermer`,
  dış: `beyaz_ahsap|tugla_metal|beton_cam`.
- `/api/uret` sihirli gövdesi: `{arac:"sihirli", mod:"direkt"|"rehberli", tip, isik, cevaplar:{anahtar:id|ad|serbest metin}, kaynak_turu:"render"|"model", ek, seed, proje, gorsel}`.
  Eksik cevap `onerilen` ile tamamlanır. Geriye uyum: eski `cevaplar.insan` → `yasam`, `cevaplar.tasarim_stili` → tipin grubuna göre `cevre|ic_stil|ticari_konsept`
  (eski seçenek id'leri de çözülür). Direkt iç mekân insansızdır; direkt dış mekân mekâna uygun insan+araç içerir.
