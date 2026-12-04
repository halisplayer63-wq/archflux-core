# -*- coding: utf-8 -*-
"""Kalıcı kullanıcı kütüphanesi (malzeme / mobilya / stil). Yalnızca standart kütüphane (+ isteğe bağlı Pillow).

Dosyalar: varliklar/kullanici/<tur>/<id>.<uzanti>; meta: varliklar/kullanici/kutuphane.json
URL ile ekleme SSRF'e karşı korumalıdır: yalnızca http/https, her bağlantıda (yönlendirmeler dahil) çözülen IP
özel/loopback/link-local/rezerve olamaz ve bağlantı doğrulanan IP'ye kurulur (DNS rebinding'e karşı).
"""
import http.client
import io
import ipaddress
import json
import os
import re
import socket
import ssl
import threading
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

KOK = Path(__file__).resolve().parent / "varliklar" / "kullanici"
META = KOK / "kutuphane.json"
TURLER = ("malzeme", "mobilya", "stil")
LIMIT = 15 * 1024 * 1024
KILIT = threading.Lock()


class Hata(ValueError):
    pass


# ------------------------------------------------------------------ meta
def _oku():
    try:
        return json.loads(META.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return []


def _yaz(liste):
    KOK.mkdir(parents=True, exist_ok=True)
    gecici = META.with_suffix(".tmp")
    gecici.write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(gecici, META)


def liste(tur=None):
    with KILIT:
        return [o for o in _oku() if tur in (None, o["tur"])]


def bul(oge_id):
    """Kullanıcı öğesi -> dict (+ 'yol': Path) ya da None."""
    if not (oge_id or "").startswith("k_"):
        return None
    for o in liste():
        if o["id"] == oge_id:
            y = KOK / o["dosya"]
            if y.is_file():
                return dict(o, yol=y)
    return None


def gorunum(o):
    return {"id": o["id"], "ad": o["ad"], "kategori": o["kategori"], "aciklama": o.get("aciklama", ""),
            "gorsel": "/api/varlik/kullanici/" + o["dosya"], "kaynak": "kullanici", "tur": o["tur"],
            "fiyat": o.get("fiyat"), "para": o.get("para", "TRY"), "kod": o.get("kod", "")}


def _fiyat(v):
    if v in (None, ""):
        return None
    try:
        f = float(str(v).replace(" ", "").replace(",", "."))
    except ValueError:
        raise Hata("Fiyat sayı olmalı.")
    if f < 0:
        raise Hata("Fiyat negatif olamaz.")
    return round(f, 2)


def _para(v):
    v = str(v or "TRY").upper().strip()
    return v if v in ("TRY", "USD", "EUR", "GBP") else "TRY"


def istem(o):
    """Model istemi parçası: ad + açıklama."""
    return o["ad"] + (", " + o["aciklama"] if o.get("aciklama") else "")


# ------------------------------------------------------------------ görsel doğrulama / kayıt
def uzanti_imza(ham):
    if ham[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if ham[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if ham[:4] == b"RIFF" and ham[8:12] == b"WEBP":
        return ".webp"
    return None


def _temizle(s, varsayilan, uzun=80):
    s = re.sub(r"[\x00-\x1f]", " ", str(s or "")).strip()
    return (s or varsayilan)[:uzun]


def ekle(tur, ad, kategori, ham, aciklama="", dosya_adi="", fiyat=None, para="TRY", kod=""):
    if tur not in TURLER:
        raise Hata("Geçersiz tür (malzeme, mobilya ya da stil olmalı).")
    if not ham:
        raise Hata("Görsel verisi eksik.")
    if len(ham) > LIMIT:
        raise Hata("Görsel 15 MB sınırını aşıyor.")
    uz = uzanti_imza(ham)
    if not uz:
        raise Hata("Yalnızca png, jpg ya da webp görsel yüklenebilir.")
    oid = "k_" + uuid.uuid4().hex[:8]
    ad = _temizle(ad, "") or _temizle(Path(dosya_adi).stem.replace("_", " ").replace("-", " "), "Yüklenen görsel")
    klasor = KOK / tur
    klasor.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(ham))
        im.load()
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            zemin = Image.new("RGB", im.size, "white")
            zemin.paste(im, mask=im.split()[-1])
            im = zemin
        else:
            im = im.convert("RGB")
        if max(im.size) > 1024:
            k = 1024 / max(im.size)
            im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        uz = ".webp"
        if tur == "mobilya":
            # ürün fotoğrafı: sahte dama/düz zemin temizlenir, nesneye kırpılır
            try:
                import tempfile
                import ref_temizle
                gecici = Path(tempfile.gettempdir()) / (oid + "_ham.png")
                im.save(gecici)
                temiz, _not = ref_temizle.temizle(gecici)
                im = Image.open(temiz).convert("RGB")
            except Exception:  # noqa: BLE001
                pass
        im.save(klasor / (oid + uz), "WEBP", quality=90, method=4)
    except ImportError:
        (klasor / (oid + uz)).write_bytes(ham)
    except Exception as e:  # noqa: BLE001
        raise Hata("Görsel okunamadı: " + str(e)[:120])
    oge = {"id": oid, "tur": tur, "ad": ad, "kategori": _temizle(kategori, "Yüklemelerim"),
           "aciklama": _temizle(aciklama, "", 300), "dosya": f"{tur}/{oid}{uz}",
           "fiyat": _fiyat(fiyat), "para": _para(para), "kod": _temizle(kod, "", 40)}
    with KILIT:
        l = _oku()
        l.append(oge)
        _yaz(l)
    return gorunum(oge)


def guncelle(oge_id, alanlar):
    with KILIT:
        l = _oku()
        for o in l:
            if o["id"] == oge_id:
                if "ad" in alanlar:
                    o["ad"] = _temizle(alanlar["ad"], o["ad"])
                if "kategori" in alanlar:
                    o["kategori"] = _temizle(alanlar["kategori"], "Yüklemelerim")
                if "aciklama" in alanlar:
                    o["aciklama"] = _temizle(alanlar["aciklama"], "", 300)
                if "fiyat" in alanlar:
                    o["fiyat"] = _fiyat(alanlar["fiyat"])
                if "para" in alanlar:
                    o["para"] = _para(alanlar["para"])
                if "kod" in alanlar:
                    o["kod"] = _temizle(alanlar["kod"], "", 40)
                _yaz(l)
                return gorunum(o)
    return None


def sil(oge_id):
    with KILIT:
        l = _oku()
        kalan = [o for o in l if o["id"] != oge_id]
        if len(kalan) == len(l):
            return False
        for o in l:
            if o["id"] == oge_id:
                try:
                    (KOK / o["dosya"]).unlink()
                except OSError:
                    pass
        _yaz(kalan)
    return True


# ------------------------------------------------------------------ URL ile indirme (SSRF korumalı)
def _ip_guvenli(ip):
    try:
        a = ipaddress.ip_address(ip.split("%")[0])
    except ValueError:
        return False
    if a.version == 6 and a.ipv4_mapped:
        a = a.ipv4_mapped
    return a.is_global and not (a.is_multicast or a.is_reserved or a.is_loopback or a.is_link_local
                                or a.is_private or a.is_unspecified)


def _cozumle(host, port):
    try:
        bilgi = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror:
        raise Hata("Adres çözülemedi.")
    ipler = [b[4][0] for b in bilgi]
    if not ipler or not all(_ip_guvenli(i) for i in ipler):
        raise Hata("Bu adrese (yerel/özel ağ) erişime izin verilmiyor.")
    return ipler[0]


class _Http(http.client.HTTPConnection):
    def connect(self):
        ip = _cozumle(self.host, self.port)
        self.sock = socket.create_connection((ip, self.port), self.timeout)


class _Https(http.client.HTTPSConnection):
    def connect(self):
        ip = _cozumle(self.host, self.port)
        s = socket.create_connection((ip, self.port), self.timeout)
        self.sock = self._context.wrap_socket(s, server_hostname=self.host)


class _HttpH(urllib.request.HTTPHandler):
    def http_open(self, req):
        return self.do_open(_Http, req)


class _HttpsH(urllib.request.HTTPSHandler):
    def https_open(self, req):
        return self.do_open(_Https, req, context=ssl.create_default_context())


def _url_dogrula(url):
    u = urllib.parse.urlparse((url or "").strip())
    if u.scheme not in ("http", "https") or not u.hostname:
        raise Hata("Yalnızca http/https adresleri desteklenir.")
    if u.username or u.password:
        raise Hata("Kullanıcı bilgisi içeren adreslere izin verilmiyor.")
    _cozumle(u.hostname, u.port or (443 if u.scheme == "https" else 80))  # erken ret
    return u


class _Yonlendirme(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _url_dogrula(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def indir(url):
    """-> (bytes, dosya_adi). Reddedilenlerde Hata."""
    u = _url_dogrula(url)
    acici = urllib.request.build_opener(_HttpH, _HttpsH, _Yonlendirme)
    istek = urllib.request.Request(url.strip(), headers={"User-Agent": "Mozilla/5.0 (RenderStudyosu)",
                                                         "Accept": "image/*"})
    try:
        with acici.open(istek, timeout=20) as r:
            tip = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            if tip and not tip.startswith("image/") and tip != "application/octet-stream":
                raise Hata("Adres bir görsel değil.")
            n = int(r.headers.get("Content-Length") or 0)
            if n > LIMIT:
                raise Hata("Görsel 15 MB sınırını aşıyor.")
            ham = r.read(LIMIT + 1)
    except Hata:
        raise
    except urllib.error.HTTPError as e:
        raise Hata(f"Adres görseli vermedi (HTTP {e.code}).")
    except (urllib.error.URLError, OSError, http.client.HTTPException) as e:
        raise Hata("Görsel indirilemedi: " + str(getattr(e, "reason", e))[:120])
    if len(ham) > LIMIT:
        raise Hata("Görsel 15 MB sınırını aşıyor.")
    return ham, Path(urllib.parse.unquote(u.path)).name
