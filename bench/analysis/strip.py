from math import floor
from statistics import mean

from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from bench.analysis.common import COLOURS, GROUPS, INK, OPS, TEXT, WHITE, polish
from bench.report.dataset import ENGINES

FILLS = ("#eee6f1", "#d7c8dc", "#bda6c5", "#a185aa", "#81638b", "#5f4467")
WHITE_FROM = 4
BOUNDS = (2, 5, 10, 20, 50)
SPANS = ("1,0–1,9", "2,0–4,9", "5,0–9,9", "10–19", "20–49", "≥50")
KEY = "Krotność czasu najszybszego SZBD [×]:"
WIDTH, LEFT, GAP, ROW, TOP = 605, 68, 7, 22, 60
INCHES = 16 / 2.54
POINT = 72 * INCHES / WIDTH
SMALL, LARGE = 7.5, 7.9
FRAME = 1.1


def rounded(ratio):
    tenth = floor(ratio * 10 + 0.5) / 10
    return tenth if tenth < 10 else floor(ratio + 0.5)


def shown(ratio):
    value = rounded(ratio)
    return f"{value:.1f}".replace(".", ",") if value < 10 else polish(value)


def step(ratio):
    return sum(rounded(ratio) >= bound for bound in BOUNDS)


def ink(index):
    return WHITE if index >= WHITE_FROM else TEXT


def standings(cells, size):
    found = {(scenario, engine): times for (engine, kind_size, config, scenario), times in cells.items()
             if kind_size == size and config == "idx" and scenario[0] in OPS}
    scenarios = sorted({scenario for scenario, _ in found}, key=lambda name: (OPS.index(name[0]), int(name[1:])))
    engines = [engine for engine in ENGINES if any(key[1] == engine for key in found)]
    marks = {}
    for scenario in scenarios:
        times = {engine: found[scenario, engine] for engine in engines if (scenario, engine) in found}
        leader = min(times, key=lambda engine: mean(times[engine]))
        low, high = min(times[leader]), max(times[leader])
        tied = {engine for engine, value in times.items()
                if engine != leader and min(value) <= high and low <= max(value)}
        for engine, value in times.items():
            marks[scenario, engine] = (mean(value) / mean(times[leader]), engine == leader,
                                       engine in tied or (engine == leader and bool(tied)))
    return scenarios, engines, marks


def put(axes, x, y, text, size=SMALL, color=TEXT, ha="center", weight="normal"):
    return axes.text(x, y, text, fontsize=size, color=color, ha=ha, va="center", fontweight=weight)


def span(axes, text):
    return text.get_window_extent().width / axes.figure.bbox.width * WIDTH


def cell(axes, x, y, width, height, ratio, leader, tie):
    middle = x + width / 2, y + height / 2 + 0.5
    if not (leader or tie):
        index = step(ratio)
        axes.add_patch(Rectangle((x + 0.5, y + 0.5), width - 1, height - 1, facecolor=FILLS[index], linewidth=0))
        put(axes, *middle, shown(ratio), color=ink(index))
        return
    inset = 1.2 if tie else 1.6
    axes.add_patch(Rectangle((x + inset, y + inset), width - 2 * inset, height - 2 * inset, fill=False,
                             edgecolor=TEXT, linewidth=FRAME * POINT,
                             linestyle=(0, (2 / FRAME, 1.4 / FRAME)) if tie else "solid"))
    put(axes, *middle, "1" if leader else shown(ratio), weight="bold" if leader else "normal")


def legend(axes, x, y, height=15):
    middle = y + height / 2 + 0.5
    axes.set_ylabel(KEY, rotation=0, ha="left", va="center", fontsize=LARGE, color=TEXT)
    axes.yaxis.set_label_coords(x, middle, transform=axes.transData)
    x += span(axes, axes.yaxis.label) + 8
    for text, width, sample in (("najszybszy", 22, (1, True, False)), ("remis", 24, (1.1, False, True))):
        cell(axes, x, y, width, height, *sample)
        x += width + 4 + span(axes, put(axes, x + width + 4, middle, text, ha="left")) + 10
    for index, text in enumerate(SPANS):
        axes.add_patch(Rectangle((x + 0.5, y + 0.5), 39, height - 1, facecolor=FILLS[index], linewidth=0))
        put(axes, x + 20, middle, text, color=ink(index))
        x += 40


def heat_map(cells, size):
    scenarios, engines, marks = standings(cells, size)
    groups = [letter for letter in OPS if any(name[0] == letter for name in scenarios)]
    height = TOP + ROW * len(engines) + 2
    figure = Figure(figsize=(INCHES, INCHES * height / WIDTH))
    axes = figure.add_axes((0, 0, 1, 1))
    axes.set(xlim=(0, WIDTH), ylim=(height, 0), xticks=[], yticks=[])
    axes.set_frame_on(False)
    axes.grid(False)
    width = (WIDTH - LEFT - 1 - GAP * (len(groups) - 1)) / len(scenarios)
    x, columns = LEFT, {}
    for letter in groups:
        start = x
        for scenario in (name for name in scenarios if name[0] == letter):
            columns[scenario] = x
            put(axes, x + width / 2, TOP - 8, scenario, color=INK)
            x += width
        axes.add_patch(Rectangle((start + 0.5, TOP - 30), x - start - 1, 0.7, facecolor=TEXT, linewidth=0))
        put(axes, (start + x) / 2, TOP - 22, f"{GROUPS[letter].capitalize()} ({letter})", LARGE, weight="bold")
        x += GAP
    for row, engine in enumerate(engines):
        y = TOP + row * ROW
        axes.add_patch(Rectangle((LEFT - 5, y + 1), 3, ROW - 2, facecolor=COLOURS[engine], linewidth=0))
        put(axes, LEFT - 9, y + ROW / 2 + 0.5, ENGINES[engine], LARGE, ha="right")
        for scenario in scenarios:
            if (scenario, engine) in marks:
                cell(axes, columns[scenario], y, width, ROW, *marks[scenario, engine])
    legend(axes, 1, 2)
    caption = (f"Średni czas scenariuszy CRUD w konfiguracji IDX przy rozmiarze {size} jako krotność czasu "
               "najszybszego SZBD w danym scenariuszu; remis: zakresy min–max trzech przebiegów SZBD "
               "i najszybszego SZBD się nakładają.")
    return figure, caption
