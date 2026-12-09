import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"


def b64(path):
    return base64.b64encode(path.read_bytes()).decode()


def fonts():
    latin = "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
    ext = "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF"
    out = []
    for name, rng in (("hanken-latin-ext.woff2", ext), ("hanken-latin.woff2", latin)):
        out.append(
            "@font-face{font-family:\"Hanken Grotesk\";font-style:normal;font-weight:300 800;font-display:block;"
            f"src:url(data:font/woff2;base64,{b64(HERE / 'fonts' / name)}) format(\"woff2\");unicode-range:{rng}}}"
        )
    for name, rng in (("jbmono-latin-ext.woff2", ext), ("jbmono-latin.woff2", latin)):
        out.append(
            "@font-face{font-family:\"JetBrains Mono\";font-style:normal;font-weight:400 700;font-display:block;"
            f"src:url(data:font/woff2;base64,{b64(HERE / 'fonts' / name)}) format(\"woff2\");unicode-range:{rng}}}"
        )
    (SRC / "01-fonts.part").write_text("\n".join(out) + "\n")


def data():
    videos = {p.stem: {"src": "data:video/mp4;base64," + b64(p), "poster": "data:image/webp;base64," + b64(p.with_suffix(".webp"))} for p in sorted((HERE / "videos").glob("*.mp4"))}
    payload = json.loads((HERE / "data.json").read_text())
    text = "<script>window.DATA=" + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";window.VIDEOS=" + json.dumps(videos) + ";</script>\n"
    (SRC / "80-data.part").write_text(text)


if __name__ == "__main__":
    fonts()
    data()
