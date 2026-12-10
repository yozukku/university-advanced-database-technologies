import re
from math import hypot
from pathlib import Path

from data import ROOT

SRC = Path(__file__).resolve().parents[1] / "src"
DDL = ROOT / "bench" / "ddl" / "pg" / "base"
BW, BH, PX, PY, X0, Y0, SHIFT = 214, 64, 246, 226, 14, 16, 18
GRID = {
    "tariff_": (0, 0),
    "customer_": (0, 1),
    "audit_event_": (0, 2),
    "shipment_": (1, 0),
    "order_": (1, 1),
    "payment_": (1, 2),
    "reservation_": (2, 1),
    "access_code_": (2, 2),
    "lockermat_cell_": (3, 0),
    "incident_": (3, 1),
    "cell_opening_": (3, 2),
    "lockermat_": (4, 0),
    "lockermat_opening_hours_": (4, 1),
}
SPLIT = {"lockermat_opening_hours_": ("lockermat_", "opening_hours_")}
SLANT = {("order_", "tariff_"), ("reservation_", "lockermat_cell_")}
ROUTED = ("payment_", "incident_")
SINGLE = {("shipment_", "order_")}


def schema():
    tables = re.findall(r"create table (\w+)", (DDL / "tables.sql").read_text())
    fks = []
    table = None
    for line in (DDL / "constraints.sql").read_text().splitlines():
        m = re.match(r"alter table (\w+)", line)
        if m:
            table = m.group(1)
        m = re.search(r"foreign key .*? references (\w+)", line)
        if m:
            fks.append((table, m.group(1)))
    return tables, fks


def box(name):
    c, r = GRID[name]
    h = BH + 28 if name in SPLIT else BH
    x = X0 + c * PX + (SHIFT if c == 4 else 0)
    y = Y0 + r * PY - (h - BH) / 2
    return x, y, BW, h


def side(name, which, offset=0.0):
    x, y, w, h = box(name)
    return {
        "top": (x + w / 2 + offset, y, 0, -1),
        "bottom": (x + w / 2 + offset, y + h, 0, 1),
        "left": (x, y + h / 2 + offset, -1, 0),
        "right": (x + w, y + h / 2 + offset, 1, 0),
    }[which]


def fork(px, py, nx, ny, dx, dy):
    qx, qy = px + dx * 18, py + dy * 18
    tx, ty = -ny, nx
    return "".join(f'<path d="M{qx:.1f} {qy:.1f}L{px + tx * k:.1f} {py + ty * k:.1f}"/>' for k in (-9, 0, 9))


def bar(px, py, dx, dy, nx=None, ny=None):
    if nx is None:
        nx, ny = dx, dy
    reach = 11 / abs(dx * nx + dy * ny)
    bx, by = px + dx * reach, py + dy * reach
    return f'<path d="M{bx + ny * 9:.1f} {by - nx * 9:.1f}L{bx - ny * 9:.1f} {by + nx * 9:.1f}"/>'


def edge(child, parent):
    if child == parent:
        x, y, w, h = box(child)
        a, b, low = x + 22, x + 66, y + h + 24
        return f'<path d="M{a} {y + h}V{low}H{b}V{y + h}"/>' + fork(a, y + h, 0, 1, 0, 1) + bar(b, y + h, 0, 1)
    if (child, parent) == ROUTED:
        ax, ay, _, _ = side(child, "bottom")
        bx, by, _, _ = side(parent, "right")
        lane = ay + 44
        gut = bx + 28
        return f'<path d="M{ax} {ay}V{lane}H{gut}V{by}H{bx}"/>' + fork(ax, ay, 0, 1, 0, 1) + bar(bx, by, 1, 0)
    (cc, cr), (pc, pr) = GRID[child], GRID[parent]
    if (child, parent) in SLANT:
        a = side(child, "top", -60 if pc < cc else 60)
        b = side(parent, "bottom", 60 if pc < cc else -60)
    elif cc == pc:
        a, b = (side(child, "top"), side(parent, "bottom")) if pr < cr else (side(child, "bottom"), side(parent, "top"))
    else:
        a, b = (side(child, "left"), side(parent, "right")) if pc < cc else (side(child, "right"), side(parent, "left"))
    ax, ay, anx, any_ = a
    bx, by, bnx, bny = b
    d = hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / d, (by - ay) / d
    return f'<path d="M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}"/>' + (bar(ax, ay, dx, dy, anx, any_) if (child, parent) in SINGLE else fork(ax, ay, anx, any_, dx, dy)) + bar(bx, by, -dx, -dy, bnx, bny)


def svg():
    tables, fks = schema()
    assert sorted(tables) == sorted(GRID), sorted(set(tables) ^ set(GRID))
    lines = "".join(edge(c, p) for c, p in fks)
    boxes = []
    for name in tables:
        x, y, w, h = box(name)
        boxes.append(f'<rect x="{x}" y="{y:.0f}" width="{w}" height="{h}" rx="9"/>')
        parts = SPLIT.get(name, (name,))
        top = y + h / 2 - (len(parts) - 1) * 13
        for n, part in enumerate(parts):
            boxes.append(f'<text x="{x + w / 2}" y="{top + n * 26 + 7:.0f}">{part}</text>')
    ax, ay, aw, ah = box("audit_event_")
    note = f'<text class="n" x="{ax + aw / 2}" y="{ay + ah + 30:.0f}">bez kluczy obcych, JSON</text>'
    width = X0 + 4 * PX + SHIFT + BW + 6
    height = Y0 + 2 * PY + BH + 56
    return (
        f'<svg class="erd-svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" '
        f'aria-label="Diagram ER: {len(tables)} tabel i {len(fks)} kluczy obcych">'
        f'<g class="l">{lines}</g><g class="b">{"".join(boxes)}{note}</g></svg>'
    ), len(tables), len(fks)


def main():
    figure, tables, fks = svg()
    html = f'''<section class="slide" id="s-dane" data-title="Zbiór danych: {tables} tabel, trzy rozmiary" data-section="3.0 · zbiór danych">
  <div class="req"><span>3.0 · p. 6, p. 8</span><span>4.0 · p. 3, p. 9</span><span>uwaga prowadzącego · diagram ER</span></div>
  <h2 class="rise" style="--i:0">{tables} tabel z&nbsp;deterministycznego generatora</h2>
  <div class="main erd">
    <figure class="erd-l rise" style="--i:1">{figure}
      <figcaption class="cap"><b>Diagram ER:</b> {tables} tabel, {fks} kluczy obcych; rozwidlenie po stronie „wiele”, kreska po stronie „jeden”. Kolumny tabel: materiały, rozdz. M2.</figcaption>
    </figure>
    <div class="erd-r rise" style="--i:2">
      <div class="sizes">
        <div><span class="sz">S</span><span class="num">500&nbsp;000</span></div>
        <div><span class="sz">M</span><span class="num">1&nbsp;000&nbsp;000</span></div>
        <div><span class="sz">L</span><span class="num">10&nbsp;000&nbsp;000</span></div>
      </div>
      <p class="cap">rekordów, czyli wierszy wszystkich {tables} tabel</p>
      <ul class="facts">
        <li><b>Generator w&nbsp;Pythonie</b>stałe ziarno: te same dane i&nbsp;identyfikatory w&nbsp;każdym SZBD</li>
        <li><b>Reguły pilnuje baza</b>klucze, CHECK, UNIQUE i&nbsp;5&nbsp;ograniczeń EXCLUDE</li>
      </ul>
    </div>
  </div>
  <div class="note"><p>Schemat: {tables} tabel i {fks} kluczy obcych, wymóg na 4.0 to 10 tabel: 12 tabel sieci automatów i dziennik zdarzeń audit_event_ w JSON. Diagram pokazuje tabele i związki, pełne kolumny są w materiałach dodatkowych M2. Dane tworzy deterministyczny generator w Pythonie: Faker pl_PL, NumPy, stałe ziarno, więc identyfikatory są równe we wszystkich bazach. Trzy rozmiary to łączna liczba rekordów systemu relacyjnego: 0,5 mln, 1 mln, 10 mln, czyli wartości z przykładu regulaminu na 4.0. Przy L największa tabela to audit_event_, 2 927 711 wierszy. Czas: ok. 40 s.</p></div>
</section>
'''
    (SRC / "16-s07.part").write_text(html)


if __name__ == "__main__":
    main()
