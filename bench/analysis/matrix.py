from math import floor, log10

import matplotlib
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from matplotlib.textpath import TextPath

from bench.analysis.common import COLOURS, H1_SETS, INK, SHAPES, SMOKE, TEXT, THIN
from bench.analysis.h1 import CONFIRMED, REJECTED, verdicts
from bench.report.dataset import ENGINES

MINT = "#daf7ee"
MERINGUE = "#ffe9cf"
CM = 72 / 2.54
WIDTH = 12 * CM
EDGE = 3
LABEL = 44
HEADER = 20
GROUP = 17
ROW = 16
GAP = 1.1
VERDICT = 17
SUMMARY = 33
KEY = 14
SWATCH = (16, 9)
KEY_COLUMN = 105
SMALL = 7.5
MINUS = "−"
SPREAD = "≈ "
NONE = "—"
MARKER = 6
EXPECTED = {"H1-S": "oczekiwane: IDX szybszy; liczba = ile razy szybszy",
            "H1-I": "oczekiwane: IDX wolniejszy; zmiana czasu w IDX",
            "H1-U": "oczekiwane: IDX wolniejszy; zmiana czasu w IDX"}
FRAME = {"edgecolor": TEXT, "linewidth": 0.7}
FILLS = {"clear": {"facecolor": MINT}, "spread": {"facecolor": MERINGUE, "linestyle": (0, (4, 2.5)), **FRAME},
         "fail": {"facecolor": INK}, "none": {"facecolor": "white"}}
LETTERS = {"clear": {"color": TEXT}, "spread": {"color": TEXT}, "fail": {"color": "white", "weight": "bold"},
           "none": {"color": SMOKE}}
VERDICTS = {REJECTED: ({"facecolor": INK}, {"color": "white"}), CONFIRMED: ({"facecolor": "white", **FRAME}, {"color": TEXT}),
            None: ({"facecolor": "white", **FRAME}, {"color": SMOKE})}
KEYS = (("clear", "potwierdza H1"), ("spread", "≈ potwierdza, ale w granicach rozrzutu przebiegów"),
        ("fail", "nie potwierdza H1"), ("none", "scenariusz nie dotyczy"))


def span(text, weight="normal"):
    size = matplotlib.rcParams["font.size"]
    return TextPath((0, 0), text, size=size, prop=FontProperties(weight=weight)).get_extents().width


def fixed(value, digits):
    return f"{value:,.{digits}f}".replace(",", THIN).replace(".", ",")


def times(value):
    return fixed(value, max(0, 2 - floor(log10(float(f"{value:.3g}"))))) + "×"


def percent(ratio):
    change = (ratio - 1) * 100
    sign = MINUS if change < 0 else "+" if change > 0 else ""
    return f"{sign}{fixed(abs(change), 1 if abs(round(change, 2)) >= 10 else 2)}%"


def kind(cell):
    if cell is None or cell["holds"] is None:
        return "none"
    if not cell["holds"]:
        return "fail"
    return "spread" if cell["overlap"] else "clear"


def shown(cell, state):
    if state == "none":
        return NONE
    if cell["ratio"] is None:
        return f"BASE > {floor(max(filter(None, cell['base_seconds'])))} s" if cell["base_censored"] else NONE
    value = times(1 / cell["ratio"]) if cell["set"] == "H1-S" else percent(cell["ratio"])
    return SPREAD + value if state == "spread" else value


def listing(names):
    return " i ".join(filter(None, (", ".join(names[:-1]), names[-1])))


def box(axes, left, top, width, height, style):
    axes.add_patch(Rectangle((left + GAP, top + GAP), width - 2 * GAP, height - 2 * GAP, **style))


def h1_chart(cells, size):
    sets = {name: sorted({cell["scenario"] for cell in cells if cell["set"] == name},
                         key=lambda scenario: (scenario[0] == "J", int(scenario[1:]))) for name in H1_SETS}
    engines = [engine for engine in ENGINES if any(cell["engine"] == engine for cell in cells)]
    found = {(cell["scenario"], cell["engine"]): cell for cell in cells}
    absent = [ENGINES[engine] for engine in engines
              if any((scenario, engine) not in found for names in sets.values() for scenario in names)]
    column = (WIDTH - LABEL) / len(engines)
    bottom = HEADER + sum(GROUP + ROW * len(names) for names in sets.values() if names)
    height = bottom + SUMMARY + 2 * KEY + EDGE
    figure = Figure(figsize=(WIDTH / 72, height / 72))
    axes = figure.add_axes((0, 0, 1, 1))
    axes.set_axis_off()
    axes.set_xlim(0, WIDTH)
    axes.set_ylim(height, 0)
    for index, engine in enumerate(engines):
        marker, scale = SHAPES[engine]
        left = LABEL + (index + 0.5) * column - (span(ENGINES[engine], "bold") + 9) / 2
        axes.plot(left + 3, HEADER / 2, marker=marker, markersize=MARKER * scale, color=COLOURS[engine],
                  markeredgecolor="white", markeredgewidth=0.4)
        axes.text(left + 9, HEADER / 2, ENGINES[engine], va="center", weight="bold", color=TEXT)
    note = EDGE + max(span(f"{name} · {title}", "bold") for name, title in H1_SETS.items()) + 8
    top = HEADER
    for name, names in sets.items():
        if not names:
            continue
        axes.text(EDGE, top + GROUP * 0.6, f"{name} · {H1_SETS[name]}", va="center", weight="bold", color=TEXT)
        axes.text(note, top + GROUP * 0.6, EXPECTED[name], va="center", style="italic", fontsize=SMALL, color=INK)
        top += GROUP
        for scenario in names:
            axes.text(EDGE, top + ROW / 2, scenario, va="center", weight="bold", color=TEXT)
            for index, engine in enumerate(engines):
                cell = found.get((scenario, engine))
                state = kind(cell)
                box(axes, LABEL + index * column, top, column, ROW, FILLS[state])
                axes.text(LABEL + (index + 0.5) * column, top + ROW / 2, shown(cell, state), ha="center", va="center",
                          **LETTERS[state])
            top += ROW
    judged = verdicts(cells)
    axes.text(EDGE, bottom + 6 + VERDICT / 2, "Werdykt", va="center", weight="bold", color=TEXT)
    for index, engine in enumerate(engines):
        result = judged[engine]["verdict"]
        fill, letter = VERDICTS[result]
        box(axes, LABEL + index * column, bottom + 6, column, VERDICT, fill)
        axes.text(LABEL + (index + 0.5) * column, bottom + 6 + VERDICT / 2, result or NONE, ha="center", va="center",
                  weight="bold", **letter)
    for position, (state, label) in enumerate(KEYS):
        if state == "none" and not absent:
            continue
        left, top = EDGE + KEY_COLUMN * (position % 2), bottom + SUMMARY + KEY * (position // 2)
        if state == "none":
            axes.text(left + SWATCH[0] / 2, top + KEY / 2, NONE, ha="center", va="center", color=SMOKE)
            label = f"{label} {listing(absent)}"
        else:
            axes.add_patch(Rectangle((left, top + (KEY - SWATCH[1]) / 2), *SWATCH, **FILLS[state]))
        axes.text(left + SWATCH[0] + 4, top + KEY / 2, label, va="center", fontsize=SMALL, color=INK)
    overall = judged["overall"]["verdict"]
    caption = (f"Komórki H1 przy rozmiarze {size} i werdykt H1 dla każdego SZBD"
               + (f"; werdykt ogólny: {overall}" if overall else "") + ".")
    return figure, caption
