# Studyoyu kapatir: once ComfyUI (GPU bellegini bosaltir), sonra arayuz sunucusu
try { Invoke-RestMethod -Uri 'http://127.0.0.1:7860/api/comfy' -Method Post -ContentType 'application/json' -Body '{"islem":"durdur"}' -TimeoutSec 20 | Out-Null } catch {}
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' or Name='python.exe'" |
    Where-Object { $_.CommandLine -like '*araclar\arayuz\sunucu.py*' -or $_.CommandLine -like '*ComfyUI*main.py*' -or $_.CommandLine -like '*main.py*--port*8188*' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
