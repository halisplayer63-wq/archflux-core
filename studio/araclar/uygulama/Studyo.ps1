# Yerel Render Studyosu baslatici: arayuz sunucusunu (gerekirse) baslatir, uygulama penceresini acar.
# ComfyUI'yi sunucu kendisi baslatir (kapaliysa); uygulamadaki dugmeyle de acilip kapatilabilir.
$ErrorActionPreference = 'SilentlyContinue'
$Url = 'http://127.0.0.1:7860'

function Test-Acik($u) {
    try { Invoke-WebRequest -Uri $u -UseBasicParsing -TimeoutSec 2 | Out-Null; return $true } catch { return $false }
}

if (-not (Test-Acik "$Url/api/bilgi")) {
    Start-Process -WindowStyle Hidden -FilePath 'C:\AI\comfy\ComfyUI\.venv\Scripts\pythonw.exe' `
        -ArgumentList '"C:\AI\comfy\araclar\arayuz\sunucu.py"' -WorkingDirectory 'C:\AI\comfy\araclar\arayuz'
    for ($i = 0; $i -lt 40; $i++) { if (Test-Acik "$Url/api/bilgi") { break }; Start-Sleep -Milliseconds 500 }
} else {
    # Sunucu aciksa ComfyUI'nin de acilmasini iste
    try { Invoke-RestMethod -Uri "$Url/api/comfy" -Method Post -ContentType 'application/json' -Body '{"islem":"baslat"}' -TimeoutSec 5 | Out-Null } catch {}
}

$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
if (-not (Test-Path $edge)) { $edge = "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe" }
if (Test-Path $edge) {
    Start-Process -FilePath $edge -ArgumentList "--app=$Url", '--window-size=1500,950', '--user-data-dir=C:\AI\comfy\araclar\uygulama\edge-profil'
} else {
    Start-Process $Url
}
