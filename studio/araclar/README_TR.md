# Mimari Malzeme Atama (ComfyUI)

`malzeme_atama.py`, yerel ComfyUI API'sine (http://127.0.0.1:8188) baglanir: render'daki bir yuzeyi SAM3 ile maskeler,
kirpar, Flux.2 Klein 4B (GGUF) ile malzemeyi degistirir, geri yapistirir. Sadece Python standart kutuphanesi kullanir.

Python: `C:\AI\comfy\ComfyUI\.venv\Scripts\python.exe`

## Ornekler

Malzeme ornegi (swatch) + metinle maske:

    python malzeme_atama.py --render C:\render\cephe.png --malzeme C:\malzeme\tugla.jpg --maske-metin "facade wall"

Tiklama noktalariyla maske (piksel koordinati), negatif nokta ile:

    python malzeme_atama.py --render cephe.png --malzeme ahsap.jpg --nokta "820,400;900,520" --negatif "300,300"

Swatch olmadan, malzemeyi prompt ile tarif ederek:

    python malzeme_atama.py --render cephe.png --maske-metin "facade wall" --prompt "red brick"

Sadece workflow JSON uret (ComfyUI'ye is gondermez):

    python malzeme_atama.py --render cephe.png --malzeme tugla.jpg --maske-metin "wall" --sadece-json

## Parametreler

| Parametre | Aciklama |
|---|---|
| `--render` | Render gorseli (zorunlu) |
| `--malzeme` | Malzeme ornegi; yoksa tek ReferenceLatent kullanilir ve `--prompt` zorunludur |
| `--maske-metin` / `--nokta` | SAM3 metin istemi veya `"x,y;x,y"` pozitif noktalar (biri zorunlu) |
| `--negatif` | Negatif noktalar `"x,y"` (sadece `--nokta` ile) |
| `--prompt` | Duzenleme istemi (varsayilan Ingilizce talimat) |
| `--seed`, `--adim` (4), `--cfg` (1.0) | Ornekleme ayarlari |
| `--cikti` | Cikti klasoru, varsayilan `C:\AI\comfy\araclar\cikti` |
| `--renk-esle` / `--no-renk-esle` | KJNodes ColorMatch (mkl, 0.6); varsayilan acik |
| `--sadece-json` | Workflow JSON'u cikti klasorune yaz ve cik |

## Cikti
- `malzeme_atama_*.png`: sonuc, `maske_*.png`: SAM3 maskesi (hata ayiklama), `workflow_<id>.json`: gonderilen graf.
- Zaman asimi 900 sn (`--zaman-asimi`).

## Notlar
- `InpaintCropImproved`, `UnetLoaderGGUF`, `ColorMatch`, `InpaintStitchImproved` dugumleri ComfyUI yeniden baslatilana kadar yuklenmeyebilir.
- Ek `ImageScale` kullanilmaz; `InpaintStitchImproved` duzenlenmis kirpimi kendisi yeniden boyutlandirir.
