# -*- coding: utf-8 -*-
"""Teklif Oluştur (yapay zekâ gerekmez): firma bilgileri, SAM3 ile ürün sayımı, HTML + PDF teklif.

Dosyalar: kutuphane_renderlar/firma.json, kutuphane_renderlar/teklifler/ (TKF-YYYY-0001.html/.pdf, sayac.json,
teklifler.json). PDF: reportlab importable ise o (basit düzen), değilse `msedge --headless --print-to-pdf`.
Kullanıcı kütüphanesi mobilya öğelerinde (varsa) `fiyat`, `para`, `kod` alanları okunur.
"""
import base64
import html
import io
import json
import os
import re
import subprocess
import tempfile
import threading
import time
import uuid
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
KOK = HERE / "kutuphane_renderlar"
FIRMA = KOK / "firma.json"
TKF = KOK / "teklifler"
SAYAC = TKF / "sayac.json"
INDEKS = TKF / "teklifler.json"
KILIT = threading.RLock()
COMFY = "http://127.0.0.1:8188"
PARALAR = {"TRY": "₺", "USD": "$", "EUR": "€", "GBP": "£"}
EDGE_YOLLARI = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]


# ------------------------------------------------------------------ yardımcılar
def _yaz_json(yol, veri):
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(gecici, yol)


def _oku_json(yol, varsayilan):
    try:
        return json.loads(yol.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return varsayilan


def _dataurl_pil(d):
    from PIL import Image
    if not d or "," not in d:
        raise ValueError("Görsel verisi eksik.")
    im = Image.open(io.BytesIO(base64.b64decode(d.split(",", 1)[1])))
    im.load()
    return im


def _kucult_dataurl(im, uzun, png=False, kalite=84):
    from PIL import Image
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        if not png:
            z = Image.new("RGB", im.size, "white")
            z.paste(im, mask=im.split()[-1])
            im = z
    else:
        im = im.convert("RGB")
    if max(im.size) > uzun:
        k = uzun / max(im.size)
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    b = io.BytesIO()
    if png:
        im.save(b, "PNG", optimize=True)
        return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
    im.save(b, "JPEG", quality=kalite)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def _sayi(v, varsayilan=0.0):
    try:
        if isinstance(v, str):
            v = v.strip().replace(" ", "")
            if "," in v and "." in v:
                v = v.replace(".", "").replace(",", ".")
            else:
                v = v.replace(",", ".")
        return float(v)
    except (TypeError, ValueError):
        return varsayilan


def _d(x):
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def para_biçim(tutar, para):
    s = f"{_d(tutar):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    sembol = PARALAR.get(para, para)
    return f"{s} {sembol}"


# ------------------------------------------------------------------ firma
_FIRMA_VARSAYILAN = {"ad": "", "logo": "", "imza": "", "para": "TRY", "kdv": 20, "teslim_gun": 30,
                     "odeme_kosullari": "", "adres": "", "telefon": "", "eposta": "", "vergi_no": ""}


def firma_oku():
    with KILIT:
        return dict(_FIRMA_VARSAYILAN, **_oku_json(FIRMA, {}))


def firma_kaydet(govde):
    govde = govde or {}
    with KILIT:
        f = firma_oku()
        for k in ("ad", "odeme_kosullari", "adres", "telefon", "eposta", "vergi_no"):
            if k in govde:
                f[k] = str(govde[k] or "").strip()[:500]
        if "para" in govde:
            if govde["para"] not in PARALAR:
                raise ValueError("Para birimi TRY, USD, EUR ya da GBP olmalı.")
            f["para"] = govde["para"]
        if "kdv" in govde:
            k = _sayi(govde["kdv"], None)
            if k is None or not 0 <= k <= 100:
                raise ValueError("KDV oranı 0 ile 100 arasında olmalı.")
            f["kdv"] = k
        if "teslim_gun" in govde:
            f["teslim_gun"] = max(0, int(_sayi(govde["teslim_gun"], 0)))
        for k, uzun, png in (("logo", 600, True), ("imza", 500, True)):
            if k in govde:
                v = govde[k]
                f[k] = "" if not v else (v if not v.startswith("data:") else _kucult_dataurl(_dataurl_pil(v), uzun, png))
        _yaz_json(FIRMA, f)
        return f


# ------------------------------------------------------------------ numara
def _sonraki_no():
    yil = str(datetime.now().year)
    with KILIT:
        s = _oku_json(SAYAC, {})
        s[yil] = int(s.get(yil, 0)) + 1
        _yaz_json(SAYAC, s)
        return f"TKF-{yil}-{s[yil]:04d}"


# ------------------------------------------------------------------ HTML
_CSS = """
@page { size: A4; margin: 14mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; color: #1d2430; font-size: 10.5pt; line-height: 1.45; margin: 0; }
.ust { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 3px solid #1f3a5f; padding-bottom: 10px; }
.ust .firma { max-width: 60%; }
.ust img.logo { max-height: 64px; max-width: 200px; display: block; margin-bottom: 6px; }
.ust h1 { margin: 0 0 2px; font-size: 17pt; color: #1f3a5f; }
.ust .kucuk { color: #55606e; font-size: 9pt; }
.tkf { text-align: right; }
.tkf .baslik { font-size: 20pt; letter-spacing: 2px; color: #1f3a5f; font-weight: 700; }
.tkf table { margin-left: auto; font-size: 9.5pt; }
.tkf td { padding: 1px 0 1px 10px; }
.kutular { display: flex; gap: 14px; margin: 14px 0; }
.kutu { flex: 1; background: #f4f6f9; border-radius: 6px; padding: 9px 12px; }
.kutu h3 { margin: 0 0 4px; font-size: 9pt; text-transform: uppercase; letter-spacing: 1px; color: #5b6778; }
.gorseller { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin: 10px 0 14px; }
.gorseller img { width: 100%; max-height: 230px; object-fit: cover; border-radius: 6px; border: 1px solid #dde2ea; }
.gorseller.tek { grid-template-columns: 1fr; }
.gorseller.tek img { max-height: 340px; }
table.kalem { width: 100%; border-collapse: collapse; margin-top: 6px; }
table.kalem th { background: #1f3a5f; color: #fff; text-align: left; padding: 6px 8px; font-size: 9.5pt; }
table.kalem td { padding: 7px 8px; border-bottom: 1px solid #e3e7ee; vertical-align: top; }
table.kalem tr { page-break-inside: avoid; }
table.kalem .sag { text-align: right; white-space: nowrap; }
table.kalem .sira { width: 26px; color: #7b8696; }
table.kalem img.kalem-g { width: 54px; height: 54px; object-fit: cover; border-radius: 4px; }
.aciklama { color: #5b6778; font-size: 9pt; }
.toplam { width: 46%; margin: 12px 0 0 auto; border-collapse: collapse; page-break-inside: avoid; }
.toplam td { padding: 5px 8px; }
.toplam .gen td { background: #1f3a5f; color: #fff; font-weight: 700; font-size: 12pt; }
.toplam .sag { text-align: right; }
.sartlar { margin-top: 16px; display: flex; gap: 14px; page-break-inside: avoid; }
.sartlar .kutu { background: #fff; border: 1px solid #e3e7ee; }
.notlar { margin-top: 12px; white-space: pre-wrap; }
.imza { margin-top: 22px; text-align: right; page-break-inside: avoid; }
.imza img { max-height: 70px; max-width: 220px; }
.imza .cizgi { border-top: 1px solid #98a2b3; display: inline-block; min-width: 200px; padding-top: 3px; font-size: 9pt; color: #55606e; }
.alt { margin-top: 18px; text-align: center; color: #8a94a3; font-size: 8.5pt; }
"""


def _e(x):
    return html.escape(str(x if x is not None else ""))


def _multi(x):
    return _e(x).replace("\n", "<br>")


def _html_olustur(no, tarih, gecerlilik, firma, musteri, kalemler, notlar, gorseller, para, kdv, ara, kdv_t, genel):
    ust_firma = ""
    if firma.get("logo"):
        ust_firma += f'<img class="logo" src="{firma["logo"]}" alt="">'
    ust_firma += f'<h1>{_e(firma.get("ad") or "Firma Adı")}</h1><div class="kucuk">'
    satirlar = [firma.get("adres"), " · ".join(x for x in (firma.get("telefon"), firma.get("eposta")) if x),
                ("Vergi No: " + firma["vergi_no"]) if firma.get("vergi_no") else ""]
    ust_firma += "<br>".join(_e(s) for s in satirlar if s) + "</div>"
    m = musteri or {}
    musteri_html = f"<strong>{_e(m.get('ad') or '-')}</strong>"
    for k in ("firma", "adres", "telefon", "eposta"):
        if m.get(k):
            musteri_html += "<br>" + _e(m[k])
    g_html = ""
    if gorseller:
        g_html = f'<div class="gorseller{" tek" if len(gorseller) == 1 else ""}">' + "".join(
            f'<img src="{g}" alt="">' for g in gorseller) + "</div>"
    satir_html = ""
    for i, k in enumerate(kalemler, 1):
        ad = f"<strong>{_e(k['ad'])}</strong>"
        if k.get("aciklama"):
            ad += f'<div class="aciklama">{_multi(k["aciklama"])}</div>'
        if k.get("kod"):
            ad += f'<div class="aciklama">Kod: {_e(k["kod"])}</div>'
        gor = f'<img class="kalem-g" src="{k["gorsel"]}" alt="">' if k.get("gorsel") else ""
        tutar = Decimal(str(k["adet"])) * Decimal(str(k["birim_fiyat"]))
        adet = (f"{k['adet']:g}" if isinstance(k["adet"], float) else str(k["adet"]))
        satir_html += (f'<tr><td class="sira">{i}</td><td>{gor}</td><td>{ad}</td><td class="sag">{adet}</td>'
                       f'<td class="sag">{para_biçim(k["birim_fiyat"], para)}</td>'
                       f'<td class="sag">{para_biçim(tutar, para)}</td></tr>')
    sart = (f'<div class="kutu"><h3>Teslim</h3>{_e(firma.get("teslim_gun") or "-")} gün</div>'
            f'<div class="kutu"><h3>Ödeme koşulları</h3>{_multi(firma.get("odeme_kosullari") or "-")}</div>'
            f'<div class="kutu"><h3>Geçerlilik</h3>{_e(gecerlilik)}</div>')
    imza = ""
    if firma.get("imza"):
        imza = f'<img src="{firma["imza"]}" alt=""><br>'
    kdv_s = f"{kdv:g}"
    return f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>{_e(no)} Teklif</title>
<style>{_CSS}</style></head><body>
<div class="ust"><div class="firma">{ust_firma}</div>
<div class="tkf"><div class="baslik">TEKLİF</div><table><tr><td>Teklif no</td><td><strong>{_e(no)}</strong></td></tr>
<tr><td>Tarih</td><td>{_e(tarih)}</td></tr><tr><td>Geçerlilik</td><td>{_e(gecerlilik)}</td></tr></table></div></div>
<div class="kutular"><div class="kutu"><h3>Müşteri</h3>{musteri_html}</div></div>
{g_html}
<table class="kalem"><thead><tr><th>#</th><th></th><th>Ürün / Hizmet</th><th class="sag">Adet</th>
<th class="sag">Birim fiyat</th><th class="sag">Tutar</th></tr></thead><tbody>{satir_html}</tbody></table>
<table class="toplam"><tr><td>Ara toplam</td><td class="sag">{para_biçim(ara, para)}</td></tr>
<tr><td>KDV (%{kdv_s})</td><td class="sag">{para_biçim(kdv_t, para)}</td></tr>
<tr class="gen"><td>Genel toplam</td><td class="sag">{para_biçim(genel, para)}</td></tr></table>
<div class="sartlar">{sart}</div>
{('<div class="notlar"><strong>Notlar</strong><br>' + _multi(notlar) + '</div>') if notlar else ''}
<div class="imza">{imza}<span class="cizgi">{_e(firma.get('ad') or '')} - Yetkili imza</span></div>
<div class="alt">Bu teklif {_e(gecerlilik)} tarihine kadar geçerlidir. Fiyatlara KDV dahil değildir; KDV ayrıca gösterilmiştir.</div>
</body></html>"""


# ------------------------------------------------------------------ PDF
def edge_bul():
    for y in EDGE_YOLLARI:
        if Path(y).is_file():
            return y
    return None


def pdf_yap(html_yol, pdf_yol):
    """HTML -> PDF. Önce reportlab varsa basit düzen değil, tercihen Edge (şablonu birebir basar);
    Edge yoksa reportlab ile sade tablo PDF'i. -> (ok, not)"""
    edge = edge_bul()
    if edge:
        profil = tempfile.mkdtemp(prefix="edge_pdf_")
        url = "file:///" + str(html_yol).replace("\\", "/")
        cmd = [edge, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profil}",
               "--no-pdf-header-footer", f"--print-to-pdf={pdf_yol}", url]
        try:
            Path(pdf_yol).unlink(missing_ok=True)
            subprocess.run(cmd, timeout=90, capture_output=True)
            # msedge başlatıcısı hemen döner; PDF birkaç saniye sonra yazılır -> dosyayı bekle (boyut sabitlenene dek)
            bas, onceki = time.time(), -1
            while time.time() - bas < 45:
                time.sleep(0.7)
                if Path(pdf_yol).is_file():
                    bo = Path(pdf_yol).stat().st_size
                    if bo > 1000 and bo == onceki:
                        break
                    onceki = bo
        except Exception as e:  # noqa: BLE001
            return False, f"Edge hatası: {e}"
        finally:
            import shutil
            time.sleep(0.5)
            shutil.rmtree(profil, ignore_errors=True)
        if Path(pdf_yol).is_file() and Path(pdf_yol).stat().st_size > 1000:
            return True, "msedge"
    try:
        import reportlab  # noqa: F401
        return _pdf_reportlab(html_yol, pdf_yol), "reportlab"
    except ImportError:
        return False, "PDF üretilemedi (Edge ve reportlab yok)"


def _pdf_reportlab(html_yol, pdf_yol):  # pragma: no cover - ortamda reportlab yok
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    t = re.sub(r"<style.*?</style>", "", Path(html_yol).read_text(encoding="utf-8"), flags=re.S)
    t = re.sub(r"<img[^>]*>", "", t)
    t = re.sub(r"</(tr|div|h1|h3|p)>|<br>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    c = canvas.Canvas(str(pdf_yol), pagesize=A4)
    y = 800
    for satir in [s.strip() for s in t.splitlines() if s.strip()]:
        c.drawString(40, y, satir[:110])
        y -= 14
        if y < 40:
            c.showPage()
            y = 800
    c.save()
    return True


# ------------------------------------------------------------------ teklif oluştur
def _gorsel_coz(g):
    """render_id | dataURL -> JPEG dataURL (küçültülmüş)."""
    from PIL import Image
    if isinstance(g, str) and g.startswith("data:"):
        return _kucult_dataurl(_dataurl_pil(g), 1400)
    import furnea_wf
    y = furnea_wf.render_yolu(str(g))
    if not y:
        raise ValueError(f"Render bulunamadı: {g}")
    return _kucult_dataurl(Image.open(y), 1400)


def teklif_olustur(govde):
    govde = govde or {}
    firma = firma_oku()
    if not firma.get("ad"):
        raise ValueError("Önce 'Firma Bilgilerim' bölümünde firma adını kaydedin.")
    musteri = govde.get("musteri") or {}
    if not (musteri.get("ad") or "").strip():
        raise ValueError("Müşteri adı gerekli.")
    para = govde.get("para") or firma.get("para") or "TRY"
    if para not in PARALAR:
        raise ValueError("Geçersiz para birimi.")
    kdv = _sayi(govde["kdv"], None) if govde.get("kdv") not in (None, "") else float(firma.get("kdv") or 0)
    if kdv is None or not 0 <= kdv <= 100:
        raise ValueError("KDV oranı 0 ile 100 arasında olmalı.")
    kalemler = []
    for i, k in enumerate(govde.get("kalemler") or [], 1):
        ad = str(k.get("ad") or "").strip()
        if not ad:
            raise ValueError(f"Kalem {i}: ürün adı boş.")
        adet = _sayi(k.get("adet"), None)
        fiyat = _sayi(k.get("birim_fiyat"), None)
        if adet is None or adet <= 0:
            raise ValueError(f"Kalem {i} ({ad}): adet geçersiz.")
        if fiyat is None or fiyat < 0:
            raise ValueError(f"Kalem {i} ({ad}): birim fiyat girilmemiş.")
        gorsel = ""
        if k.get("gorsel"):
            gorsel = _kucult_dataurl(_dataurl_pil(k["gorsel"]), 240) if str(k["gorsel"]).startswith("data:") else ""
        kalemler.append({"ad": ad, "aciklama": str(k.get("aciklama") or "").strip(), "adet": int(adet) if adet == int(adet) else adet,
                         "birim_fiyat": fiyat, "gorsel": gorsel, "kod": str(k.get("kod") or "").strip()})
    if not kalemler:
        raise ValueError("En az bir kalem ekleyin.")
    ara = sum((Decimal(str(k["adet"])) * Decimal(str(k["birim_fiyat"])) for k in kalemler), Decimal("0"))
    ara = _d(ara)
    kdv_t = _d(ara * Decimal(str(kdv)) / Decimal("100"))
    genel = _d(ara + kdv_t)
    gorseller = [_gorsel_coz(g) for g in (govde.get("gorseller") or [])][:4]
    gec_gun = int(_sayi(govde.get("gecerlilik_gun"), 15))
    simdi = datetime.now()
    tarih = simdi.strftime("%d.%m.%Y")
    gecerlilik = (simdi + timedelta(days=gec_gun)).strftime("%d.%m.%Y")
    notlar = str(govde.get("notlar") or "").strip()[:2500]
    no = _sonraki_no()
    h = _html_olustur(no, tarih, gecerlilik, firma, musteri, kalemler, notlar, gorseller, para, kdv, ara, kdv_t, genel)
    TKF.mkdir(parents=True, exist_ok=True)
    html_yol, pdf_yol = TKF / f"{no}.html", TKF / f"{no}.pdf"
    html_yol.write_text(h, encoding="utf-8")
    ok, pdf_not = pdf_yap(html_yol, pdf_yol)
    kayit = {"no": no, "tarih": simdi.strftime("%Y-%m-%d %H:%M"), "musteri": musteri.get("ad"), "para": para,
             "ara_toplam": float(ara), "kdv_tutari": float(kdv_t), "genel_toplam": float(genel),
             "html_url": f"/api/teklif_dosya/{no}.html", "pdf_url": f"/api/teklif_dosya/{no}.pdf" if ok else None}
    with KILIT:
        liste = _oku_json(INDEKS, [])
        liste.append(kayit)
        _yaz_json(INDEKS, liste)
    out = dict(kayit)
    out["pdf_not"] = pdf_not
    return out


def liste():
    with KILIT:
        return sorted(_oku_json(INDEKS, []), key=lambda k: k["tarih"], reverse=True)


def dosya_oku(ad):
    """/api/teklif_dosya/<ad> -> (bytes, content-type) | None (yalnızca TKF-*.html|pdf)."""
    ad = urllib.parse.unquote(ad or "")
    if not re.fullmatch(r"TKF-\d{4}-\d{4}\.(html|pdf)", ad):
        return None
    y = TKF / ad
    if not y.is_file():
        return None
    return y.read_bytes(), ("text/html; charset=utf-8" if ad.endswith(".html") else "application/pdf")


# ------------------------------------------------------------------ analiz (SAM3 sayımı)
# (sınıf, SAM3 istemi, Türkçe ad, eşleşme anahtar kelimeleri) — öncelik sırası: önce gelen kazanır
SINIFLAR = [
    ("sofa", "sofa", "Kanepe", ["kanepe", "koltuk takımı", "sofa", "köşe koltuk", "kose koltuk"]),
    ("bed", "bed", "Yatak", ["yatak", "bed", "baza"]),
    ("dining table", "dining table", "Yemek masası", ["yemek masa", "masa"]),
    ("coffee table", "coffee table", "Orta sehpa", ["sehpa", "coffee"]),
    ("wardrobe", "wardrobe", "Gardırop", ["gardırop", "gardirop", "dolap"]),
    ("cabinet", "cabinet", "Dolap", ["dolap", "büfe", "konsol", "komodin"]),
    ("armchair", "armchair", "Berjer", ["berjer", "koltuk", "armchair"]),
    ("chair", "chair", "Sandalye", ["sandalye", "chair", "tabure"]),
    ("shelf", "shelf", "Kitaplık / raf", ["kitaplık", "kitaplik", "raf"]),
    ("lamp", "lamp", "Aydınlatma", ["lamba", "abajur", "avize", "aydınlatma", "aydinlatma"]),
    ("rug", "rug", "Halı", ["halı", "hali", "kilim"]),
    ("curtain", "curtain", "Perde", ["perde"]),
]
_ESIK = {"bed": 0.8, "wardrobe": 0.6, "cabinet": 0.6, "shelf": 0.6}
_MIN_ALAN = 0.0015  # görüntünün %0.15'inden küçük maskeler gürültü sayılır


def _tr_kucuk(s):
    return str(s).replace("İ", "i").replace("I", "ı").lower()


def _analiz_workflow(gorsel_adi):
    w = {"1": {"class_type": "LoadImage", "inputs": {"image": gorsel_adi}},
         "2": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sam3.1_multiplex_fp16.safetensors"}},
         "3": {"class_type": "ImageScaleToTotalPixels",
               "inputs": {"image": ["1", 0], "upscale_method": "lanczos", "megapixels": 0.8, "resolution_steps": 1}}}
    n = 3
    cikis = {}
    for sinif, istem, _tr, _k in SINIFLAR:
        n += 1
        enc = str(n)
        w[enc] = {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 1], "text": f"{istem}:12"}}
        n += 1
        det = str(n)
        w[det] = {"class_type": "SAM3_Detect",
                  "inputs": {"model": ["2", 0], "image": ["3", 0], "threshold": _ESIK.get(sinif, 0.5), "refine_iterations": 0,
                             "individual_masks": False, "conditioning": [enc, 0]}}
        n += 1
        m2i = str(n)
        w[m2i] = {"class_type": "MaskToImage", "inputs": {"mask": [det, 0]}}
        n += 1
        w[str(n)] = {"class_type": "PreviewImage", "inputs": {"images": [m2i, 0]}}
        cikis[str(n)] = sinif
    return w, cikis


def _maskeler(gorsel_adi, zaman=240):
    """-> {sinif: [PIL 'L' maskeleri]}"""
    from PIL import Image
    w, cikis = _analiz_workflow(gorsel_adi)
    req = urllib.request.Request(COMFY + "/prompt", data=json.dumps({"prompt": w, "client_id": uuid.uuid4().hex}).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        yanit = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError("ComfyUI analiz işini kabul etmedi: " + e.read().decode("utf-8", "replace")[:300])
    pid = yanit["prompt_id"]
    bas = time.time()
    gecmis = None
    while time.time() - bas < zaman:
        h = json.loads(urllib.request.urlopen(f"{COMFY}/history/{pid}", timeout=30).read().decode()).get(pid)
        if h:
            st = h.get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError("Analiz işi başarısız oldu.")
            if st.get("completed", st.get("status_str") == "success"):
                gecmis = h
                break
        time.sleep(0.5)
    if gecmis is None:
        raise RuntimeError("Analiz zaman aşımına uğradı.")
    out = {}
    for nid, sinif in cikis.items():
        out[sinif] = []
        for img in gecmis.get("outputs", {}).get(nid, {}).get("images") or []:
            q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""),
                                        "type": img.get("type", "temp")})
            with urllib.request.urlopen(f"{COMFY}/view?{q}", timeout=30) as r:
                out[sinif].append(Image.open(io.BytesIO(r.read())).convert("L"))
    return out


def _bilesenler(m, boyut=256):
    """Birleşik (union) SAM3 maskesini bağlı bileşenlere ayırır -> [bool dizi]. (Boş sınıfta toplu maske
    boş kalır; bu yüzden bireysel maske modu kullanılmaz: boş toplu iş ComfyUI'de hata verir.)"""
    import numpy as np
    from scipy import ndimage
    a = np.asarray(m.resize((boyut, boyut))) > 127
    if not a.any():
        return []
    a = ndimage.binary_opening(a, iterations=1)  # birbirine değen nesneleri ayır, ince sızıntıları at
    lab, n = ndimage.label(a)
    out = []
    for i in range(1, n + 1):
        c = lab == i
        if c.mean() >= _MIN_ALAN:
            out.append(c)
    return out


def _sayim(maskeler):
    """Sınıflar arası çakışmaları (aynı nesnenin iki etiketi) eleyerek adet sayar."""
    kabul, tum = {}, []
    for sinif, _i, _tr, _k in SINIFLAR:
        kabul[sinif] = []
        for a in (c for m in maskeler.get(sinif, []) for c in _bilesenler(m)):
            tekrar = any((a & b).sum() and (a & b).sum() / min(a.sum(), b.sum()) > 0.6 for b in tum)
            if tekrar:
                continue
            kabul[sinif].append(a)
            tum.append(a)
    return {s: len(v) for s, v in kabul.items() if v}


def _kutuphane_fiyatlari():
    """Kullanıcı kütüphanesi mobilya öğelerinden fiyatı olanlar."""
    try:
        import kullanici_kutuphane as UK
        return [o for o in UK.liste("mobilya") if o.get("fiyat") not in (None, "", 0)]
    except Exception:  # noqa: BLE001
        return []


def _fiyat_esle(sinif, anahtarlar, ogeler):
    for o in ogeler:
        metin = _tr_kucuk(f"{o.get('ad', '')} {o.get('kategori', '')} {o.get('aciklama', '')}")
        if any(_tr_kucuk(a) in metin for a in anahtarlar):
            return o
    return None


def analiz(gorsel_adi):
    """ComfyUI input adı -> {kalemler: [...]}"""
    sayim = _sayim(_maskeler(gorsel_adi))
    ogeler = _kutuphane_fiyatlari()
    kalemler = []
    for sinif, _i, tr, anah in SINIFLAR:
        if sinif not in sayim:
            continue
        k = {"ad": tr, "adet": sayim[sinif], "birim_fiyat": None, "kaynak": "algilama"}
        o = _fiyat_esle(sinif, anah, ogeler)
        if o:
            k.update(ad=o.get("ad") or tr, birim_fiyat=_sayi(o.get("fiyat"), None), kaynak="kutuphane",
                     para=o.get("para") or "TRY", kod=o.get("kod") or "")
        kalemler.append(k)
    return {"kalemler": kalemler}
