import colorsys
from pathlib import Path

from PIL import Image

IMG = Path(__file__).resolve().parents[1] / "img"
HEADER = 125
ROWS = (125, 681, 1238, 1793)
MID = 937
PAD = 24


def neutral_heatmaps():
    for size in "SML":
        src = Image.open(IMG / f"heatmap-{size}.png").convert("RGB")
        px = src.load()
        for y in range(src.height):
            for x in range(src.width):
                r, g, b = px[x, y]
                hue, sat, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if sat > 0.02 and 270 <= hue * 360 <= 330:
                    v = round(0.299 * r + 0.587 * g + 0.114 * b)
                    px[x, y] = (v, v, v)
        src.save(IMG / f"heatmap-{size}-n.png", optimize=True)


def wide_groups():
    for group in "CUDJ":
        src = Image.open(IMG / f"group-{group}.png").convert("RGB")
        w = src.width
        cols = ((0, MID), (MID, w))
        panels = [src.crop((x0, y0, x1, y1)) for y0, y1 in zip(ROWS, ROWS[1:]) for x0, x1 in cols]
        pw = max(p.width for p in panels) + PAD
        ph = ROWS[1] - ROWS[0]
        out = Image.new("RGB", (3 * pw, HEADER + 2 * ph), "white")
        out.paste(src.crop((0, 0, w, HEADER)), (0, 0))
        for n, p in enumerate(panels):
            out.paste(p, ((n % 3) * pw, HEADER + (n // 3) * ph))
        out.save(IMG / f"group-{group}-w.png", optimize=True)


if __name__ == "__main__":
    neutral_heatmaps()
    wide_groups()
