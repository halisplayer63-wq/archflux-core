' Konsol penceresi göstermeden başlatıcıyı çalıştırır
Set sh = CreateObject("WScript.Shell")
sh.Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""C:\AI\comfy\araclar\uygulama\Studyo.ps1""", 0, False
