# Render Stüdyosu: sözleşme F1 (Furnea özellik farkları)

Kaynak: FURNEA_OZELLIKLER_GIRIS.md (giriş yapılmış ekranlar). A ve B dosyaları yalnızca ek bilgi içerir.

Kurallar:
- v2, v3, v4, mobilya ve kullanıcı-kütüphanesi sözleşmeleri geçerlidir.
- Arayüz metinleri Türkçe ve doğru karakterlerle yazılır. Modele giden istemler İngilizce.
- Furnea'nın görselleri ve hazır sahneleri kopyalanmaz. Stil ve tasarımcı **adları** yalnızca istem metninde kullanılır. Tüm örnek ve sahne görselleri yerelde üretilir (varlik_uret.py yöntemi).
- Donanım: 8 GB VRAM. Aynı anda en fazla 4 ReferenceLatent (fazlası kolaja birleştirilir).

## 0. Ortak: oran ve çözünürlük
Tüm yeni araçlar şu alanları alır:
- `oran`: "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9" veya "21:9". Varsayılan araca göre değişir.
- `cozunurluk`: "2k" (varsayılan) veya "4k".

Üretim ~1 MP ve 16'nın katı boyutla, seçilen oranda yapılır (EmptyFlux2LatentImage). Oran kaynak görselden farklıysa referans görsel ortadan kırpılmaz; model sahneyi yeni orana göre kurar.

Uzun kenar: "2k" için 2048 px, "4k" için 3840 px. Büyütme sonuna SeedVR2 eklenir; mevcut buyut builder'ı yeniden kullanılır. 8 GB'ta "4k" iki adımda yapılır.

## 1. Yeni araç kimlikleri (`/api/uret` → `arac`)

**Builder:**
- Tümü `furnea_wf.py` içinde: `workflow(arac, p, gorseller) -> (wf, rapor)`.
- `gorseller`, yüklenmiş ComfyUI input adlarından oluşan bir sözlüktür: `{"urun": [...], "referans": ..., "logo": ..., "kumaslar": [...], "mobilyalar": [...], "oda": ..., ...}`.
- Sunucu, dataURL listelerini mevcut yükleme yardımcısıyla input'a yazar.

### 1.1 `urun_foto`: Ürün Fotoğraf Stüdyosu
Ortak gövde: `{mod, urunler: [dataURL] (en az 1), oran (varsayılan "4:5"), cozunurluk, ek}`.

Modlar:
- **`sahne_tasarla`**
  - Ek alanlar: `{stil, sahne_id?}`. En fazla 7 ürün; 4'ten fazlası kolaja birleştirilir.
  - Sahne yerel kütüphaneden gelir: `varliklar/sahneler/<stil>/<n>.webp`. Bunlar bizim ürettiğimiz boş odalardır.
  - `sahne_id` yoksa stil içinden rastgele bir sahne seçilir.
  - İstem: ürünleri bu boş sahneye gerçek ölçekte, zemine oturtarak ve ışığa uygun yerleştir; ürün kimliğini koru.
- **`oto_katalog`**: sistem stil ve sahne seçer (ürün tonuna göre), gerisi `sahne_tasarla` ile aynı.
- **`referans`**
  - Ek alanlar: `{referans: dataURL, uygulama: "arka_plan"|"stil", logo?: dataURL}`.
  - `ek` zorunlu.
  - `arka_plan`: ürünü referans sahneye yerleştir.
  - `stil`: referansın renk, ışık ve dekor dilinde yeni bir sahne kur.
  - Logo varsa sonuçta köşeye PIL ile sade bir filigran olarak eklenir (modelden istenmez).
- **`eticaret`**: saf beyaz ya da açık gri zemin, yumuşak gölge, ürün ortada.
- **`detay`**: doku, dikiş ve malzeme yakın çekimi.
- **`sunum`**: editöryal "hero" görsel, dramatik ışık.
- **`lifestyle`**: ürün tonlarına uyan bir yaşam alanı.
- **`poster`**
  - Ek alanlar: `{baslik?, alt_baslik?, logo?}`.
  - Görsel modelden alınır; yazı ve logo PIL ile basılır (model yazı üretmez).
- **`set4`**: `eticaret` + `detay` + `sunum` + `lifestyle` tek işte üretilir; 4 SaveImage. Durum yanıtında `sonuclar[]` bulunur.

Stil listesi (`secenekler.urun_foto.stiller`, 34 adet):
- bauhaus, milanese_modern, memphis, soft_brutalism, vintage, urban, terra, scandinavian
- retro, freestyle, office, modern, minimalist, midcentury, mansion, mediterranean
- lux, kids, joyful, impossible, japandi, industrial, glam, farmhouse
- epic, eclectic, contemporary, coastal, classic, city, art_loft, bohemian
- art_deco, christmas

Her stil için şu alanlar vardır: `ad` (Türkçe görünen ad) ve `istem` (İngilizce, 1–2 cümle).

### 1.2 `kumas`: Kumaş Değişimi
- Gövde: `{mobilya: dataURL, kumaslar: [dataURL|lib_id] (1–10), sonuc: "tek_sahne"|"grid"|"ayri", bolgeler?: [metin], ek, oran ("3:4"), cozunurluk}`.
- Maske: SAM3 metin istemi "sofa upholstery, cushion, fabric seat"; `bolgeler` verilirse onlar kullanılır.
- `malzeme_atama.workflow_katmanli` ile ön-yapıştırma yapılır.

Sonuç tipleri:
- **`ayri`**: kumaş başına bir katman zinciri yerine bağımsız işler kurulur (aynı workflow'da paralel dallar); her biri ayrı bir SaveImage.
- **`grid`**: `ayri` gibi üretilir, ardından PIL ile ızgaraya birleştirilir. Izgaranın altına kumaş adları yazılır.
- **`tek_sahne`**: `bolgeler[i]` ile `kumaslar[i]` eşleşir (ör. "cushions" / "frame"). Katmanlı tek zincir kullanılır.

Not: 2×2 ön-yapıştırma düz duvarda ayarlandı. Kavisli döşemede test edilmeli; gerekirse kumaşta karo sayısı 3 ve multiply 0.6 kullanılmalı.

### 1.3 `cila`: Malzeme & Cila
- Gövde: `{mobilya, tur: "lake"|"ahsap", ral: [kod], ahsap: [id], sonuc: "tek"|"ayri", hedef?: metin, ek, oran, cozunurluk}`.
- **`ral.py`:** RAL Classic tablosu (kamuya açık standart). Her kayıt kod, Türkçe ad, İngilizce ad, hex ve gruptan oluşur. Gruplar:
  - siyah_beyaz_gri
  - sari_krem
  - kahverengi
  - mavi
  - yesil
  - kirmizi_turuncu
  - mor
- `/api/bilgi` → `secenekler.ral`.
- **Swatch:** seçilen RAL'den 512 px bir swatch PIL ile üretilir. İçinde ince lake parlaklığı gradyanı bulunur. Bu swatch ref2 olarak verilir.
  - İstem: "change the lacquered/painted surfaces of the furniture to RAL {kod} {ad} ({hex}) {mat|parlak} lacquer".
- **Ahşap kaplama:** kutuphane.py'deki ahşap malzemeleri kullanılır (meşe, ceviz vb.), swatch'ları zaten mevcut.
- **Maske:** `hedef` metni verilmişse o kullanılır. Yoksa "furniture body, cabinet doors, drawer fronts, frame" kullanılır; döşeme ve metal hariç tutulur.
- **`ayri`:** her renk ya da ahşap için ayrı bir sonuç üretilir.

### 1.4 `coklu_aci`: ürün çoklu açı
- Gövde: `{urun, adet: 4|6}`. Oran 1:1'e sabit.
- Açılar:
  - 4 açı: ön, 3/4, yan, arka.
  - 6 açı: 4 açıya üstten ve yakın detay eklenir.
- Her açı ayrı bir dal olarak üretilir. Ürünün kimliği, rengi ve dokusu korunur; arka plan beyaz stüdyo olur.
- Ayrıca PIL ile bir ızgara görseli (2×2 ya da 3×2) oluşturulur. `sonuclar[]` + `izgara` alanları döner.

### 1.5 `urun_duzenle`: Ürün Düzenle
- Gövde: `{mobilya, kumas?: dataURL|lib_id, stil?: id, ek, oran ("3:4"), cozunurluk}`.
- Mobilya ve isteğe bağlı kumaş birer referanstır.
- Stil, aynı 34 stilin istemiyle ürünü o stil sahnesinde yeniden kurar. Ürün düzenlemesi (renk, form, detay) `ek` alanından gelir.

### 1.6 `oda_tasarla`: Oda Tasarlayıcı
- Gövde: `{oda, mobilyalar: [dataURL|lib_id] (0–4), ek, oran ("4:3"), onceki_render_id?}`.
- Maske gerektirmez. Mobilyalar ref_temizle ile temizlenir; 2'den fazlaysa beyaz zeminli kolaja birleştirilir.
- İstem: "furnish this room with the furniture shown in image 2…; place each piece on the floor at realistic scale, with correct perspective, contact shadows and lighting; keep the room architecture unchanged".
- Zincir: `onceki_render_id` verilirse kaynak oda o renderın sonucudur ("her üretim bir öncekinin üstüne"). Arayüzde "Bu sonucun üstüne devam et" düğmesi bulunur.

### 1.7 `tasarim`: AI Mimar / Tasarımcı
- Gövde: `{tip: "ic_mimar"|"yeniden_yorumla"|"eskiz"|"metin", gorsel?, tasarimci?: id, guc: 1–10 (yalnız ic_mimar), ek, oran}`.
- **`ic_mimar`**
  - Tasarımcı listesi: elsie_de_wolfe, andree_putman, axel_vervoordt, vincent_van_duysen, india_mahdavi, kelly_wearstler, jacques_garcia, ilse_crawford, billy_baldwin, rose_uniacke, pierre_yovanovitch, beata_heuman.
  - Her kayıtta `ad` ve `istem` bulunur. `istem` o tasarımcının tasarım dilini anlatan genel bir İngilizce tarif olur; görsel kullanılmaz.
  - `guc` şu şekilde eşlenir:
    - 1–3: "subtle refresh: keep layout and furniture, change finishes and accessories".
    - 4–7: "noticeable redesign: replace furniture and materials, keep architecture".
    - 8–10: "complete transformation: new concept, keep only walls/windows/camera".
- **`yeniden_yorumla`**
  - Tasarımcı listesi: eames, prouve, perriand, saarinen, castiglioni, rams, sottsass, starck, panton, morrison, urquiola, dixon.
  - Ürünün tipolojisi korunur, form tasarımcının diline çevrilir; çıktı stüdyo ürün fotoğrafıdır.
- **`eskiz`**: çizim ya da eskiz fotogerçekçi bir ürün veya mekân görseline dönüşür; çizgiler ve oranlar korunur.
- **`metin`**: görsel yoktur. `ek` metin brief'idir; yazi builder ile stüdyo ürün fotoğrafı üretilir.
- Tasarımcı adları ve stil tarifleri `secenekler.tasarim` altındadır.

### 1.8 `mimari`: Mimari Araçlar
- **`mod: "plan_render"`**
  - Gövde: `{plan: dataURL, aci: "goz_hizasi"|"kus_bakisi"|"izometrik", oda_tipi?, stil?, ek, oran}`.
  - 2D plan ya da krokiden döşenmiş bir mekân görseli üretilir.
  - `kus_bakisi` ve `izometrik` seçenekleri planı korur. `goz_hizasi` yaklaşıktır ve raporda bu yazılır.
- **`mod: "bina_referans"`**
  - Gövde: `{bina: dataURL, referans: dataURL, ek (≤600)}`.
  - Bina, referans sahnenin ışığı, perspektifi ve çevresine yerleştirilir.
- Projeyi Düzenle için yeni araç yok: mevcut Sahne ve Mobilya araçları kullanılır. Arayüz kısayolu bu araçlara yönlendirir.
- Upscale yerine mevcut `buyut` aracı kullanılır.

### 1.9 `yazi` genişletmesi (Hayalini Tarif Et)
- `referanslar: [dataURL]` en fazla 10 görsel alır.
- İlk 3 görsel ayrı ReferenceLatent olarak verilir. 4 ve fazlası tek bir kolaja birleştirilip 4. referans olur.

## 2. Teklif Oluştur (yapay zekâ gerekmez)
`teklif.py` + uç noktalar:
- **`GET` / `POST /api/firma`**
  - Alanlar: `{ad, logo (dataURL), imza (dataURL), para: "TRY"|"USD"|"EUR"|"GBP", kdv: sayı, teslim_gun, odeme_kosullari, adres?, telefon?, eposta?, vergi_no?}`.
  - `firma.json` dosyasına kalıcı olarak kaydedilir.
- **`POST /api/teklif/analiz {gorsel | render_id}`** → `{kalemler: [{ad, adet, birim_fiyat: null, kaynak: "algilama"}]}`.
  - SAM3, mobilya sınıflarını sayar: sofa, armchair, chair, dining table, coffee table, bed, wardrobe, cabinet, lamp, rug, curtain, shelf.
  - Kullanıcı kütüphanesindeki mobilyalar (yeni alanlar: `fiyat`, `para`, `kod`) eşleşirse fiyat doldurulur.
- **`POST /api/teklif`**
  - Gövde: `{musteri: {ad, firma?, adres?, telefon?, eposta?}, kalemler: [{ad, aciklama?, adet, birim_fiyat, gorsel?}], notlar, gorseller: [render_id|dataURL], para?, kdv?, gecerlilik_gun?}`.
  - Yanıt: `{no, html_url, pdf_url, ara_toplam, kdv_tutari, genel_toplam}`.
  - Teklif numarası `TKF-YYYY-0001` biçiminde artar.
  - HTML şablonunda logo, firma bilgileri, müşteri, render görselleri, kalem tablosu, ara toplam, KDV, genel toplam, teslim ve ödeme koşulları, notlar ve imza bulunur.
  - PDF: önce reportlab varsa o kullanılır. Yoksa `msedge --headless --print-to-pdf`.
  - Dosyalar `kutuphane_renderlar/teklifler/` altına yazılır; liste `GET /api/teklifler` ile alınır.

## 3. Yerel sahne kütüphanesi
- `sahne_uret.py`: 34 stilin her biri için 4 boş oda sahnesi üretir (yazi/klein, 4:3, ~1 MP). Hepsi mobilyasız, insansız, logosuz ve fotogerçekçidir.
- Çıktı `varliklar/sahneler/<stil>/<n>.webp` olur, küçük resimleri de üretilir.
- Uzun bir arka plan işidir (~136 görsel × ~20 sn), devam ettirilebilir; mevcut dosyalar atlanır.
- `/api/bilgi` → `secenekler.urun_foto.sahneler[stil] = [{id, url}]`.
- Stil kartlarının küçük resmi, o stilin 1. sahnesidir.

## 4. Yapılamayanlar ve sonraya kalanlar (dürüst etiketler)
- **Video Stüdyosu ve Video Şablonları:** Seedance ve Kling bulut modelleridir. Yerelde LTX-Video ya da Wan 2.2 5B denenebilir (8 GB'ta 2–5 sn, düşük çözünürlük, ~6–10 GB indirme). Kullanıcı onayı gerekir. Şablonlar kamera hareketi istemi olarak yazılabilir.
- **Plan Oku (analiz metni):** görme-dil modeli gerektirir. İsteğe bağlı kurulum olarak sunulur (Qwen2.5-VL-3B ya da Florence-2). O zamana kadar `plan_render` görsel üretimi çalışır, analiz metni olmaz.
- **FurneaCAD, 3ds Max ve SketchUp eklentileri:** kapsam dışı. Karşılığı "Blender'dan gönder" önerisidir.
- **Marka ve mağaza katalogları:** karşılığı kullanıcının kendi kütüphanesidir.
- **Topaz upscale:** karşılığı SeedVR2'dir.
