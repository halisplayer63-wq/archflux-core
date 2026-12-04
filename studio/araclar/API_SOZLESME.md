# Yerel Render Stüdyosu — API sözleşmesi v2 (tüm araçlar)

Sunucu: `araclar/arayuz/sunucu.py` (http://127.0.0.1:7860), ComfyUI'ye aracılık eder.
Workflow üreticileri: `araclar/araclar_wf.py` (her araç için bir fonksiyon).
Arayüz: `araclar/arayuz/index.html`.

## Uç noktalar

- `GET /api/bilgi` → `{"comfy": bool, "malzemeler": [{"id","ad","renk","kategori"}], "oneriler": [{"ad","prompt"}]}` — `kategori`: "Dış cephe" | "İç duvar" | "Zemin" | "Dolap & tezgâh" (arayüz gruplar/filtreler; yoksa "Diğer")
- `POST /api/maske` → `{"is_id"}` — Malzeme Atama seçim önizlemesi (değişmedi). Gövdeye `esik` (0.1–0.9, vars. 0.4) eklenebilir. `mod:"metin"` iken `negatif` noktaları da gönderilebilir (sağ tık = çıkar).
- `POST /api/uret` → `{"is_id"}` — gövdede **`arac`** alanı aracı seçer (yoksa `"malzeme"`).
- `GET /api/durum/<is_id>` → `{"durum","sure","hata","maske_url","sonuc_url","rapor"}`
  - `rapor`: araç bittiğinde Türkçe kısa değişiklik özeti (liste, string[]), yoksa `null`.
- `GET /api/gorsel/<dosya>?subfolder=&type=` → görsel (değişmedi)

## `POST /api/uret` gövdeleri

Ortak: `gorsel` (dataURL; `yazi` hariç zorunlu), `seed` (int), `ek` (serbest metin, isteğe bağlı).

| arac | Ek alanlar |
|---|---|
| `malzeme` | mevcut alanlar: `mod`, `metin`, `noktalar`, `negatif`, `esik`, `malzeme_id`, `prompt`, `ornek`, `renk_esle` |
| `sihirli` | `tip`: `site`\|`villa`\|`ic_mekan`\|`restoran`\|`mutfak`; `isik`: `altin_saat`\|`gun_isigi`\|`mavi_saat` |
| `sahne` | `arka_plan`: `yok`\|`istanbul_mahalle`\|`site_peyzaj`\|`ege_avlu`\|`anadolu_kasaba`\|`sehir_merkezi`\|`deniz_kiyisi`; `atmosfer`: `yok`\|`sabah`\|`oglen`\|`gun_batimi`\|`gece`; `hava`: `yok`\|`acik`\|`bulutlu`\|`yagmurlu`\|`sisli`\|`karli`; `peyzaj`,`insan`,`arac_yogunluk`: 0\|1\|2 (yok/az/çok) |
| `stil` | `ornek` (dataURL, zorunlu — referans stil görseli) |
| `kamera` | `aci`: `kus_bakisi`\|`goz_hizasi`\|`alcak_aci`\|`sola_don`\|`saga_don`\|`yakin_plan`\|`genis_aci`\|`karsidan` |
| `yazi` | `prompt` (zorunlu), `oran`: `16:9`\|`4:3`\|`1:1`\|`3:4`\|`9:16` (gorsel yok) |
| `buyut` | `hedef`: `4k`\|`8k` |

Çıktı dosya önekleri: sonuç görseli her araçta `sonuc_<arac>` (malzeme için mevcut `malzeme_atama` da kabul), maske `maske`.

## araclar_wf.py arayüzü

```python
def workflow(arac: str, p: dict, gorsel_adi: str | None, ornek_adi: str | None) -> tuple[dict, list[str]]:
    """p = /api/uret gövdesi. Dönen: (ComfyUI API workflow, rapor satırları [Türkçe])."""
```
`malzeme` aracı mevcut `malzeme_atama.workflow_olustur` ile kalır; araclar_wf diğerlerini üretir.
Yazıdan render için önerilen hazır prompt'lar: `ONERI_PROMPTLAR` (list[str], Türkçe ad + İngilizce prompt) — arayüz `/api/bilgi`'den `oneriler` olarak alır.
