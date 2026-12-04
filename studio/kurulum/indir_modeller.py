"""Download the local material-editing model stack into ComfyUI's models folder."""
import shutil
from pathlib import Path

from huggingface_hub import hf_hub_download

M = Path(r"C:\AI\comfy\ComfyUI\models")
FILES = [
    ("unsloth/FLUX.2-klein-4B-GGUF", "flux-2-klein-4b-Q8_0.gguf", "unet"),
    ("Comfy-Org/flux2-klein-4B", "split_files/text_encoders/qwen_3_4b.safetensors", "text_encoders"),
    ("Comfy-Org/flux2-klein-4B", "split_files/vae/flux2-vae.safetensors", "vae"),
    # Yüksek kalite (varsayılan): FLUX.2 klein 9B — lisansı ticari kullanıma kapalı
    ("unsloth/FLUX.2-klein-9B-GGUF", "flux-2-klein-9b-Q5_K_M.gguf", "unet"),
    ("Comfy-Org/Flux-2-Klein-9B", "split_files/text_encoders/qwen_3_8b_fp8mixed.safetensors", "text_encoders"),
    ("numz/SeedVR2_comfyUI", "seedvr2_ema_3b_fp8_e4m3fn.safetensors", "SEEDVR2"),
    ("numz/SeedVR2_comfyUI", "ema_vae_fp16.safetensors", "SEEDVR2"),
]

for repo, path, sub in FILES:
    dest_dir = M / sub
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / Path(path).name
    if dest.exists():
        print("VAR:", dest, flush=True)
        continue
    print("INDIRILIYOR:", repo, path, flush=True)
    got = Path(hf_hub_download(repo, path, local_dir=M / "_indirme"))
    shutil.move(str(got), dest)
    print("TAMAM:", dest, round(dest.stat().st_size / 1e9, 2), "GB", flush=True)

shutil.rmtree(M / "_indirme", ignore_errors=True)
print("HEPSI BITTI", flush=True)
