# Mobilya / Nesne Ekle aracı — sözleşme (v3'e ek)

`POST /api/uret` gövdesi, `arac: "mobilya"`:

| alan | açıklama |
|---|---|
| `gorsel` | dataURL (zorunlu) |
| `islem` | `ekle` (vars.) \| `kaldir` \| `degistir` (seçili mobilyayı başka bir mobilyayla değiştir) |
| `maske_png` | dataURL, beyaz = yerleştirilecek/kaldırılacak alan (fırça veya kutudan). Yoksa `kutu` kullanılır |
| `kutu` | `{x,y,w,h}` gönderilen görsel pikselinde (dikdörtgen yerleşim alanı) |
| `noktalar`/`negatif` | `kaldir`/`degistir` için isteğe bağlı: SAM3 ile mevcut mobilyayı tıklayarak seç (maske_png yoksa) |
| `mobilya_id` | hazır listeden (aşağıda) — isteğe bağlı |
| `tarif` | serbest metin (ör. "ceviz 6 kişilik yemek masası") |
| `ornek` | dataURL, ürün fotoğrafı (katalog görseli) — referans görsel 2 olarak kullanılır |
| `seed`, `ek` | ortak |

`ekle`/`degistir` için `mobilya_id`, `tarif` veya `ornek`ten en az biri zorunlu.

Sunucu işleyişi: maske (maske_png → LoadImage+ImageToMask red; kutu → SolidMask/MaskComposite veya PIL ile dikdörtgen maske; noktalar → SAM3) → InpaintCropImproved (context_from_mask_extend_factor ~1.6, mask_expand 8, blend 16, hedef 1024) → klein edit (ref1 = kırpılmış görsel, ref2 = ürün fotoğrafı/hazır mobilya görseli) → ColorMatch (0.5) → InpaintStitchImproved → `sonuc_mobilya`.
Promptlar (İngilizce):
- ekle: "Place a {mobilya} inside the marked area of image 1, standing naturally on the floor, at correct real-world scale and in the room's perspective, lit by the scene's existing light with matching contact shadows. {If ref2: The furniture must look exactly like the product in image 2.} Do not change anything outside the marked area. Photorealistic."
- kaldir: "Remove the object in the marked area and reconstruct what is behind it (wall, floor, skirting, window) seamlessly, matching materials, perspective and lighting. Leave the area empty."
- degistir: "Replace the furniture in the marked area with a {mobilya}, same position and footprint, correct scale and perspective, matching light and shadows."
`rapor`: Türkçe (işlem, mobilya, alan boyutu).

`GET /api/bilgi` → `kutuphane.mobilya`: `[{id, ad, kategori, gorsel}]` — kategoriler: Oturma (üçlü koltuk, köşe koltuk, berjer, puf), Masa (yemek masası, orta sehpa, yan sehpa, çalışma masası), Yatak odası (çift kişilik yatak, tek kişilik yatak, komodin, gardırop), Depolama (TV ünitesi, kitaplık, konsol), Mutfak (mutfak adası, bar taburesi), Aydınlatma (sarkıt avize, lambader, abajur), Dekor (büyük saksı bitki, halı, tablo, perde), Dış mekân (bahçe oturma grubu, şezlong, şemsiye, saksı ağaç).
Hazır mobilya görselleri yerelde kendi modelimizle üretilir: beyaz/nötr arka planda tek ürün fotoğrafı, `varliklar\mobilya\<id>.webp`.
