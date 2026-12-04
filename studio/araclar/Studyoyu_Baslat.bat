@echo off
chcp 65001 >nul
echo ComfyUI baslatiliyor (zaten aciksa atlanir)...
"C:\AI\comfy\venv\Scripts\comfy.exe" --skip-prompt --workspace C:\AI\comfy\ComfyUI launch --background
echo Yerel Render Studyosu aciliyor: http://127.0.0.1:7860
start "" http://127.0.0.1:7860
"C:\AI\comfy\ComfyUI\.venv\Scripts\python.exe" "C:\AI\comfy\araclar\arayuz\sunucu.py"
