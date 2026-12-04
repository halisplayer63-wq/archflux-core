"""Download the SAM 3.1 checkpoint used by ComfyUI's native SAM3_Detect node."""
import shutil
from pathlib import Path

from huggingface_hub import hf_hub_download

M = Path(r"C:\AI\comfy\ComfyUI\models")
dest = M / "checkpoints" / "sam3.1_multiplex_fp16.safetensors"
if dest.exists():
    print("VAR:", dest)
else:
    got = Path(hf_hub_download("Comfy-Org/sam3.1", "checkpoints/sam3.1_multiplex_fp16.safetensors", local_dir=M / "_indirme_sam"))
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(got), dest)
    shutil.rmtree(M / "_indirme_sam", ignore_errors=True)
    print("TAMAM:", dest, round(dest.stat().st_size / 1e9, 2), "GB")
