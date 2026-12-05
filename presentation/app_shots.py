import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/Users/agorokh/Projects/Personal/_work/ztb-plan/impl/app-shots")
OUT = HERE / "shots"
PICK = {
    "01-rezerwacja": "rezerwacja-desktop-light.png",
    "02-wysylka": "wysylka-desktop-light.png",
    "03-moje-detail": "moje-detail-desktop-light.png",
    "04-odbior": "odbior-recipient-desktop-light.png",
}

if __name__ == "__main__":
    for old in OUT.glob("*.webp"):
        old.unlink()
    for name, src in PICK.items():
        Image.open(SRC / src).convert("RGB").save(OUT / f"{name}.webp", "WEBP", quality=88, method=6)
