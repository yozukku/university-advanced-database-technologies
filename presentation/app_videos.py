import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/Users/agorokh/Projects/Personal/_work/ztb-plan/videos")
OUT = HERE / "videos"
NAMES = ["01-przechowaj", "03-wyslij", "02-moje-otworz", "04-odbior"]
CRF = "24"

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for old in list(OUT.glob("*.mp4")) + list(OUT.glob("*.webp")):
        old.unlink()
    for name in NAMES:
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", str(SRC / f"{name}.mp4"),
            "-vf", "scale=1440:900:flags=lanczos", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-preset", "veryslow", "-crf", CRF, "-r", "30", "-an", "-movflags", "+faststart", str(OUT / f"{name}.mp4"),
        ], check=True)
        Image.open(SRC / f"{name}.webp").convert("RGB").resize((1440, 900), Image.LANCZOS).save(OUT / f"{name}.webp", "WEBP", quality=82, method=6)
