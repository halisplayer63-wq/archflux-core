# Kullanıcı kütüphanesi — kalıcı yüklemeler (v3'e ek)

Kullanıcı internetten bulduğu doku (malzeme), mobilya ve stil görsellerini kalıcı olarak ekleyebilir.

## Uç noktalar
- `POST /api/kutuphane` gövde `{tur: "malzeme"|"mobilya"|"stil", ad, kategori, gorsel: dataURL, aciklama?: str}` → `{ok, oge: {id, ad, kategori, gorsel, kaynak:"kullanici"}}`
  - `gorsel` sunucuda en uzun kenar 1024'e küçültülür (PIL varsa) ve `varliklar\kullanici\<tur>\<id>.<uzantı>` olarak kaydedilir; meta `varliklar\kullanici\kutuphane.json`.
  - `id` = `k_` + kısa uuid. `ad` boşsa dosya adından türetilir. `kategori` boşsa `"Yüklemelerim"`.
  - `aciklama` (isteğe bağlı, ör. "60x120 gri porselen, mat") model istemine eklenir.
  - Limit: 15 MB, yalnızca png/jpg/webp (içerik imzasıyla doğrula).
- `POST /api/kutuphane/url` `{tur, ad?, kategori?, url}` → sunucu görseli indirir (yalnızca http/https, 15 MB, yalnızca görsel MIME/imza, 20 sn zaman aşımı; yerel/özel IP adreslerine izin verme) ve yukarıdaki gibi kaydeder.
- `PATCH /api/kutuphane/<id>` `{ad?, kategori?, aciklama?}`; `DELETE /api/kutuphane/<id>` → dosya + kayıt silinir.
- `GET /api/bilgi` → `kutuphane.malzeme|mobilya|stil` listelerine kullanıcı öğeleri `kaynak:"kullanici"` ile eklenir (hazır öğeler `kaynak:"hazir"`).

## Kullanım
Kullanıcı öğesi seçildiğinde (`malzeme_id`/`mobilya_id`/`stil_id` = kullanıcı id'si) sunucu o görseli referans görsel 2 olarak yükler; istemde `ad` + `aciklama` kullanılır ("the material shown in image 2: {ad}, {aciklama}").

## Arayüz
Kütüphane modallarında "Yüklemelerim" sekmesi kalıcı listeyi gösterir: çoklu dosya sürükle-bırak, "Dosya seç", panodan yapıştır (Ctrl+V görsel), "URL'den ekle"; yüklerken ad/kategori/açıklama formu; öğe üzerinde düzenle/sil. Yüklenen öğe hemen seçilebilir.
