# -*- coding: utf-8 -*-
"""ComfyUI'yi doğrudan başlatma / durdurma / durum (comfy-cli kullanmadan).

comfy-cli `launch --background` soğuk açılışta (bilgisayar yeniden başlayınca ~45-60 sn)
erken pes edip "failed to launch" diyor; bu yüzden ComfyUI'yi kendi venv'iyle doğrudan çalıştırıyoruz.
"""
import os
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

COMFY_DIR = Path(r"C:\AI\comfy\ComfyUI")
PY = COMFY_DIR / ".venv" / "Scripts" / "python.exe"
PORT = 8188
URL = f"http://127.0.0.1:{PORT}"
LOG = Path(r"C:\AI\comfy\comfyui_log.txt")

_kilit = threading.Lock()
_durum = {"baslatiliyor": False, "basla": 0.0, "hata": None}


def acik(zaman=2):
    try:
        with urllib.request.urlopen(URL + "/system_stats", timeout=zaman):
            return True
    except Exception:
        return False


def durum():
    """'acik' | 'baslatiliyor' | 'kapali' (+ geçen süre, son hata)."""
    if acik():
        with _kilit:
            _durum["baslatiliyor"] = False
            _durum["hata"] = None
        return {"durum": "acik", "sure": 0, "hata": None}
    with _kilit:
        if _durum["baslatiliyor"]:
            gecen = time.time() - _durum["basla"]
            if gecen < 240:
                return {"durum": "baslatiliyor", "sure": round(gecen), "hata": None}
            _durum["baslatiliyor"] = False
            _durum["hata"] = "ComfyUI 4 dakikada açılmadı. Günlük: " + str(LOG)
        return {"durum": "kapali", "sure": 0, "hata": _durum["hata"]}


def baslat():
    """ComfyUI'yi gizli pencerede başlatır; zaten açıksa/açılıyorsa bir şey yapmaz."""
    if acik():
        return durum()
    with _kilit:
        if _durum["baslatiliyor"] and time.time() - _durum["basla"] < 240:
            return {"durum": "baslatiliyor", "sure": round(time.time() - _durum["basla"]), "hata": None}
        bayrak = 0x08000000 | 0x00000008 | 0x00000200  # CREATE_NO_WINDOW | DETACHED_PROCESS | NEW_PROCESS_GROUP
        log = open(LOG, "ab")
        subprocess.Popen(
            [str(PY), "main.py", "--listen", "127.0.0.1", "--port", str(PORT)],
            cwd=str(COMFY_DIR), stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
            creationflags=bayrak, close_fds=True,
            # Türkçe Windows'ta (cp1254) bazı düğümler Unicode log basarken çöküyor -> UTF-8 zorla
            env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"},
        )
        _durum.update(baslatiliyor=True, basla=time.time(), hata=None)
    return durum()


def _comfy_surecleri():
    import psutil
    bulunan = []
    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            cmd = " ".join(p.info["cmdline"] or [])
            if "main.py" in cmd and ("ComfyUI" in cmd or str(PORT) in cmd):
                bulunan.append(p)
                continue
            for c in p.net_connections(kind="inet"):
                if c.laddr and c.laddr.port == PORT and c.status == "LISTEN":
                    bulunan.append(p)
                    break
        except Exception:
            continue
    return bulunan


def durdur():
    """ComfyUI süreçlerini kapatır (GPU belleğini boşaltır)."""
    import psutil
    surecler = _comfy_surecleri()
    for p in surecler:
        try:
            for c in p.children(recursive=True):
                c.kill()
            p.kill()
        except Exception:
            pass
    psutil.wait_procs(surecler, timeout=10)
    with _kilit:
        _durum.update(baslatiliyor=False, hata=None)
    return {"durum": "acik" if acik(1) else "kapali", "sure": 0, "hata": None, "kapatilan": len(surecler)}
