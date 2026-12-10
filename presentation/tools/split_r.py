from pathlib import Path

from PIL import Image

IMG = Path(__file__).resolve().parents[1] / "img"
HEADER = 125
CUT = 1238


def main():
    src = Image.open(IMG / "group-R.png").convert("RGB")
    w, h = src.size
    src.crop((0, 0, w, CUT)).save(IMG / "group-R-a.png", optimize=True)
    low = Image.new("RGB", (w, HEADER + h - CUT), "white")
    low.paste(src.crop((0, 0, w, HEADER)), (0, 0))
    low.paste(src.crop((0, CUT, w, h)), (0, HEADER))
    low.save(IMG / "group-R-b.png", optimize=True)


if __name__ == "__main__":
    main()
