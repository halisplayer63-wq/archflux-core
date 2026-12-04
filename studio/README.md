# ArchFlux Studio: yerel yapay zekâ render stüdyosu

Mimari render'lar ve mobilya ürün fotoğrafları için, tamamen kendi bilgisayarınızda çalışan ücretsiz bir yapay zekâ stüdyosu. Bulut ya da kredi sistemi yok. Motor olarak [ComfyUI](https://github.com/comfyanonymous/ComfyUI) kullanılıyor; arayüz ve sunucu sadece Python standart kütüphanesiyle yazıldı.

*Local, offline AI render studio for architectural renders and furniture product photography, built on ComfyUI. UI and docs are in Turkish.*

## Araçlar

**Render düzenleme**
- Malzeme Atama: SAM3 ile yüzey seçimi, ardından malzeme değişimi. Geometri, ışık ve kamera korunur.
- Sihirli Dokunuş: iç ve dış mekân için soru-cevaplı fotogerçekçilik. Sahne analizi otomatik yapılır.
- Sahne Düzenleme, Stil Transferi, Kamera Açısı, Mobilya Ekle/Kaldır.
- Yazıdan Render: en fazla 10 referans görselle.
- Büyütme: SeedVR2 ile 2K/4K.

**Ürün ve tasarım**
- Ürün Fotoğrafı: sahne tasarla (34 stil), oto katalog, referansla oluştur, e-ticaret, detay, sunum, lifestyle, poster, 4'lü set.
- Kumaş Değişimi, Malzeme & Cila (214 RAL rengi, ahşap kaplama), Çoklu Açı (4 veya 6 açı), Ürün Düzenle.
- Oda Tasarlayıcı: zincirleme düzenleme.
- AI İç Mimar / Tasarımcı, eskizden tasarım, metinden tasarım.
- Mimari: plandan render, binayı referans sahnede gösterme.
- Teklif Oluştur: render'daki ürünleri sayar, logolu ve KDV'li PDF teklif üretir.

**Kütüphane ve projeler:** Her sonuç kalıcı olarak kaydedilir ve projelere ayrılabilir. Kendi malzeme ve mobilya görsellerinizi (fiyat ve ürün koduyla) yükleyebilirsiniz.

## Gereksinimler

- Windows 10/11, NVIDIA ekran kartı (8 GB VRAM ile test edildi: RTX 4060 Laptop), 24 GB RAM önerilir.
- ComfyUI (kendi `.venv`'i ile) ve şu düğüm paketleri: ComfyUI-GGUF, ComfyUI-KJNodes, ComfyUI-Inpaint-CropAndStitch, ComfyUI-SeedVR2_VideoUpscaler. SAM3 yerleşik olarak gelir.
- Modeller: `kurulum/indir_modeller.py` ve `kurulum/indir_sam3.py` (Hugging Face'ten indirir).

| Kalite | Model | Not |
|---|---|---|
| Yüksek (varsayılan) | FLUX.2 klein 9B (GGUF Q5_K_M) + Qwen3 8B | Daha iyi ayrıntı, 1,5–2 kat yavaş. **Model lisansı ticari kullanıma kapalıdır.** |
| Standart | FLUX.2 klein 4B (GGUF Q8) + Qwen3 4B | Hızlı, Apache-2.0 |

## Kurulum

Kod şimdilik sabit yollar kullanıyor; klasör yapısı aşağıdaki gibi olmalı:

```
C:\AI\comfy\ComfyUI\          ComfyUI (.venv içinde)
C:\AI\comfy\araclar\          bu repodaki studio/araclar klasörü
```

1. ComfyUI'yi `C:\AI\comfy\ComfyUI` klasörüne kurun ve yukarıdaki düğüm paketlerini ekleyin.
2. `studio/araclar` klasörünü `C:\AI\comfy\araclar` olarak kopyalayın.
3. Modelleri indirin: `C:\AI\comfy\ComfyUI\.venv\Scripts\python.exe kurulum\indir_modeller.py` (ardından `indir_sam3.py`).
4. `araclar\Studyoyu_Baslat.bat` dosyasını ya da `araclar\uygulama\Studyo.vbs` dosyasını çalıştırın. Sunucu ComfyUI'yi kendisi başlatır, stüdyo http://127.0.0.1:7860 adresinde açılır.

## Klasörler

| Yol | İçerik |
|---|---|
| `araclar/arayuz/` | `sunucu.py` (HTTP sunucusu, :7860) ve `index.html` (tek dosyalık arayüz) |
| `araclar/*_wf.py`, `malzeme_atama.py` | ComfyUI iş akışı kurucuları |
| `araclar/analiz.py`, `renderlar.py`, `teklif.py` | Sahne analizi, kalıcı kütüphane, teklif/PDF |
| `araclar/varliklar/` | Yerelde üretilmiş malzeme, mobilya, stil ve sahne görselleri |
| `araclar/API_SOZLESME*.md` | Sunucu ile arayüz arasındaki API sözleşmeleri |
| `kurulum/` | Model indirme betikleri |

Kullanıcı verileri (render'lar, yüklenen görseller, firma ve teklif bilgileri) depoya girmez; `.gitignore` bunları dışarıda tutar.
