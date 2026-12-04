# -*- coding: utf-8 -*-
"""Yerel Render Stüdyosu - kalıcı render kütüphanesi ve projeler (sözleşme v4 / C).

Depo: C:\\AI\\comfy\\araclar\\kutuphane_renderlar\\<proje_id>\\<zaman>_<arac>.png  + renderlar.json (kilitli, atomik yazım).
Yalnızca standart kütüphane + PIL.
"""
import io
import json
import re
import shutil
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path

KOK = Path(__file__).resolve().parent / "kutuphane_renderlar"
DOSYA = KOK / "renderlar.json"
GENEL = "genel"
SAYFA_BOYUT = 30
KUCUK_PX = 512
URL_ON = "/api/kutuphane_dosya/"

_KILIT = threading.RLock()
_DB = None  # bellekte önbellek


# --------------------------------------------------------------------- depo
def _simdi():
    return datetime.now().isoformat(timespec="seconds")


def _yukle():
    global _DB
    with _KILIT:
        if _DB is not None:
            return _DB
        KOK.mkdir(parents=True, exist_ok=True)
        db = None
        if DOSYA.exists():
            try:
                db = json.loads(DOSYA.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                yedek = DOSYA.with_suffix(".bozuk-" + str(int(time.time())))
                try:
                    DOSYA.replace(yedek)
                except OSError:
                    pass
                db = None
        if not isinstance(db, dict):
            db = {}
        db.setdefault("projeler", [])
        db.setdefault("renderlar", [])
        if not any(p["id"] == GENEL for p in db["projeler"]):
            db["projeler"].insert(0, {"id": GENEL, "ad": "Genel", "olusturma": _simdi()})
        _DB = db
        _kaydet_db()
        return _DB


def _kaydet_db():
    with _KILIT:
        KOK.mkdir(parents=True, exist_ok=True)
        gecici = DOSYA.with_suffix(".tmp")
        gecici.write_text(json.dumps(_DB, ensure_ascii=False, indent=1), encoding="utf-8")
        gecici.replace(DOSYA)


def _proje_bul(db, pid):
    for p in db["projeler"]:
        if p["id"] == pid:
            return p
    return None


def _ad_temizle(ad):
    ad = re.sub(r"\s+", " ", str(ad or "")).strip()
    if not ad:
        raise ValueError("Proje adı boş olamaz.")
    return ad[:60]


def _guvenli_arac(arac):
    return re.sub(r"[^a-z0-9_]", "", str(arac or "diger").lower())[:20] or "diger"


# --------------------------------------------------------------------- görünüm
def _url(rel):
    from urllib.parse import quote
    return URL_ON + quote(rel.replace("\\", "/"), safe="/") if rel else None


def _gorunum(r):
    return {"id": r["id"], "proje": r["proje"], "arac": r["arac"], "tarih": r["tarih"], "sure": r.get("sure"),
            "sonuc_url": _url(r.get("sonuc")), "kaynak_url": _url(r.get("kaynak")),
            "kucuk_url": _url(r.get("kucuk") or r.get("sonuc")), "rapor": r.get("rapor") or [],
            "parametre": r.get("parametre") or {}}


# --------------------------------------------------------------------- projeler
def projeler():
    """-> [{id, ad, adet, son}] (Genel ilk, sonra son kullanıma göre)."""
    with _KILIT:
        db = _yukle()
        out = []
        for p in db["projeler"]:
            rs = [r for r in db["renderlar"] if r["proje"] == p["id"]]
            son = max((r["tarih"] for r in rs), default=None)
            out.append({"id": p["id"], "ad": p["ad"], "adet": len(rs), "son": son})
        # Genel ilk; diğerleri son etkinliğe (yoksa oluşturmaya) göre yeni -> eski
        olus = {p["id"]: p.get("olusturma", "") for p in db["projeler"]}
        genel = [x for x in out if x["id"] == GENEL]
        digerleri = sorted((x for x in out if x["id"] != GENEL),
                           key=lambda x: x["son"] or olus.get(x["id"], ""), reverse=True)
        return genel + digerleri


def proje_ekle(ad):
    ad = _ad_temizle(ad)
    with _KILIT:
        db = _yukle()
        for p in db["projeler"]:
            if p["ad"].lower() == ad.lower():
                return {"id": p["id"], "ad": p["ad"], "adet": 0, "son": None, "var": True}
        pid = "p" + uuid.uuid4().hex[:8]
        db["projeler"].append({"id": pid, "ad": ad, "olusturma": _simdi()})
        (KOK / pid).mkdir(parents=True, exist_ok=True)
        _kaydet_db()
        return {"id": pid, "ad": ad, "adet": 0, "son": None}


def proje_adlandir(pid, ad):
    ad = _ad_temizle(ad)
    with _KILIT:
        db = _yukle()
        p = _proje_bul(db, pid)
        if not p:
            return None
        if pid == GENEL:
            raise ValueError("\"Genel\" projesi yeniden adlandırılamaz.")
        p["ad"] = ad
        _kaydet_db()
        return {"id": pid, "ad": ad}


def proje_sil(pid):
    """Projeyi siler; renderlarını 'Genel'e taşır (silmez). -> taşınan adet | None"""
    with _KILIT:
        db = _yukle()
        p = _proje_bul(db, pid)
        if not p:
            return None
        if pid == GENEL:
            raise ValueError("\"Genel\" projesi silinemez.")
        tasinan = 0
        for r in list(db["renderlar"]):
            if r["proje"] == pid:
                _tasi(db, r, GENEL)
                tasinan += 1
        db["projeler"].remove(p)
        _kaydet_db()
        try:
            klasor = KOK / pid
            if klasor.is_dir() and not any(klasor.iterdir()):
                klasor.rmdir()
            else:
                shutil.rmtree(klasor / "_kucuk", ignore_errors=True)
                if klasor.is_dir() and not any(klasor.iterdir()):
                    klasor.rmdir()
        except OSError:
            pass
        return tasinan


# --------------------------------------------------------------------- render kayıtları
def _benzersiz(klasor, taban, uzanti):
    yol = klasor / (taban + uzanti)
    n = 2
    while yol.exists():
        yol = klasor / f"{taban}_{n}{uzanti}"
        n += 1
    return yol


def _kucuk_yap(ham, hedef):
    from PIL import Image
    with Image.open(io.BytesIO(ham)) as im:
        im = im.convert("RGB")
        im.thumbnail((KUCUK_PX, KUCUK_PX))
        hedef.parent.mkdir(parents=True, exist_ok=True)
        im.save(hedef, "WEBP", quality=80)


def _rel(yol):
    return yol.relative_to(KOK).as_posix()


def kaydet(proje, arac, sonuc_bytes, kaynak_path=None, rapor=None, parametre=None, sure=None):
    """Sonucu kalıcı kaydeder. sonuc_bytes: PNG baytları. kaynak_path: kaynak görsel dosyası (kopyalanır)."""
    arac = _guvenli_arac(arac)
    with _KILIT:
        db = _yukle()
        if not _proje_bul(db, proje or GENEL):
            proje = GENEL
        proje = proje or GENEL
        klasor = KOK / proje
        klasor.mkdir(parents=True, exist_ok=True)
        zaman = datetime.now().strftime("%Y%m%d_%H%M%S")
        yol = _benzersiz(klasor, f"{zaman}_{arac}", ".png")
        yol.write_bytes(sonuc_bytes)
        kaynak_rel = None
        if kaynak_path:
            try:
                kp = Path(kaynak_path)
                if kp.is_file():
                    hedef = yol.with_name(yol.stem + "_kaynak" + kp.suffix.lower())
                    shutil.copyfile(kp, hedef)
                    kaynak_rel = _rel(hedef)
            except OSError:
                kaynak_rel = None
        kucuk_rel = None
        try:
            kucuk = klasor / "_kucuk" / (yol.stem + ".webp")
            _kucuk_yap(sonuc_bytes, kucuk)
            kucuk_rel = _rel(kucuk)
        except Exception:  # noqa: BLE001
            kucuk_rel = None
        kayit = {"id": "r" + uuid.uuid4().hex[:10], "proje": proje, "arac": arac, "tarih": _simdi(),
                 "sure": sure, "sonuc": _rel(yol), "kaynak": kaynak_rel, "kucuk": kucuk_rel,
                 "rapor": list(rapor or []), "parametre": parametre or {}}
        db["renderlar"].append(kayit)
        _kaydet_db()
        return _gorunum(kayit)


def listele(proje=None, arac=None, sayfa=1, boyut=SAYFA_BOYUT):
    """Yeni -> eski; sayfa 1'den başlar."""
    with _KILIT:
        db = _yukle()
        rs = [r for r in db["renderlar"]
              if (not proje or r["proje"] == proje) and (not arac or r["arac"] == arac)]
        rs.sort(key=lambda r: (r["tarih"], r["id"]), reverse=True)
        try:
            sayfa = max(1, int(sayfa or 1))
        except (TypeError, ValueError):
            sayfa = 1
        dilim = rs[(sayfa - 1) * boyut: sayfa * boyut]
        return [_gorunum(r) for r in dilim]


def getir(rid):
    with _KILIT:
        for r in _yukle()["renderlar"]:
            if r["id"] == rid:
                return _gorunum(r)
    return None


def _tasi(db, r, hedef_proje):
    """Dosyaları hedef proje klasörüne taşır, kaydı günceller (kilit altında çağrılır)."""
    if r["proje"] == hedef_proje:
        return
    yeni = KOK / hedef_proje
    yeni.mkdir(parents=True, exist_ok=True)
    for alan in ("sonuc", "kaynak", "kucuk"):
        rel = r.get(alan)
        if not rel:
            continue
        eski = KOK / rel
        if not eski.is_file():
            r[alan] = None if alan != "sonuc" else rel
            continue
        alt = yeni / "_kucuk" if alan == "kucuk" else yeni
        alt.mkdir(parents=True, exist_ok=True)
        hedef = _benzersiz(alt, eski.stem, eski.suffix)
        shutil.move(str(eski), str(hedef))
        r[alan] = _rel(hedef)
    r["proje"] = hedef_proje


def tasi(rid, proje):
    with _KILIT:
        db = _yukle()
        if not _proje_bul(db, proje):
            raise ValueError("Hedef proje bulunamadı.")
        for r in db["renderlar"]:
            if r["id"] == rid:
                _tasi(db, r, proje)
                _kaydet_db()
                return _gorunum(r)
    return None


def sil(rid):
    with _KILIT:
        db = _yukle()
        for r in db["renderlar"]:
            if r["id"] == rid:
                for alan in ("sonuc", "kaynak", "kucuk"):
                    if r.get(alan):
                        try:
                            (KOK / r[alan]).unlink()
                        except OSError:
                            pass
                db["renderlar"].remove(r)
                _kaydet_db()
                return True
    return False


# --------------------------------------------------------------------- güvenli statik servis
_TIPLER = {".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}


def dosya_oku(rel):
    """Yalnızca KOK altındaki görseller: (bytes, content-type) | None. '..', mutlak yol, ':' reddedilir."""
    from urllib.parse import unquote
    rel = unquote(rel or "")
    if (not rel or "\x00" in rel or rel.startswith(("/", "\\")) or ":" in rel
            or ".." in rel.replace("\\", "/").split("/")):
        return None
    try:
        kok = KOK.resolve()
        y = (kok / rel).resolve()
        y.relative_to(kok)
    except (ValueError, OSError):
        return None
    tip = _TIPLER.get(y.suffix.lower())
    if not tip or not y.is_file():
        return None
    return y.read_bytes(), tip
