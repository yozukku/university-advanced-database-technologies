from itertools import pairwise
from math import ceil, floor, log10
from statistics import mean

from matplotlib.figure import Figure
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
from matplotlib.transforms import offset_copy

from bench.analysis.common import COLOURS, GRID, INK, LOG_NOTE, SMOKE, TEXT, polish, present, series, title
from bench.report.dataset import ENGINES, significant
from bench.report.indexes import ratio

POINTS = 72
WIDTH = 12 / 2.54 * POINTS
SIZE = 7.5
ROW = 11.5
LEFT = 56
RIGHT = 124
TOP = 3
BOTTOM = 30
PLOT = WIDTH - LEFT - RIGHT
PAD = 4.5
SNAP = 18
GAP = 22.5
REACH = log10(1.1)
BAR = 0.6
SUBS = ((1,), (1, 2, 5), (1, 2, 3, 5))
LINEAR = (0, 0.5, 0.25, 0.2, 0.1, 0.05, 0.02, 0.01)
COLUMNS = {"ratio": (38, "right"), "base": (76, "right"), "arrow": (82, "center"), "idx": (88, "left")}
HEAD = {"ratio": "iloraz", "base": "BASE", "arrow": "→", "idx": "IDX [ms]"}
ZONES = (("← szybciej", "right", -3.75), ("wolniej →", "left", 3.75))
WHISKER = "wąs: zakres ilorazu z min–max 3 przebiegów"
NOTES = {False: WHISKER, True: f"{WHISKER}; pusty słupek, (…): zakresy BASE i IDX się nakładają"}
COVER = {"facecolor": "white", "edgecolor": "none", "pad": 1}


def steps(low, high, subs):
    values = (float(f"{sub * 10 ** power:.6g}") for power in range(floor(log10(low)) - 1, ceil(log10(high)) + 2)
              for sub in subs)
    return [value for value in values if low * 0.999 <= value <= high * 1.001]


def around(low, high, step):
    values = (float(f"{1 + k * step:.6g}") for k in range(-100, 101)) if step else ()
    return [value for value in values if value > 0 and low <= value <= high]


def ticks(low, high, decade):
    best = [1]
    for subs in SUBS:
        for start, end in ((low, high), (max(1, low), high), (low, min(1, high))):
            for step in LINEAR:
                values = sorted({*steps(low, high, (1,)), *(steps(start, end, subs) if start < end else ()),
                                 *around(low, high, step)})
                if len(values) > len(best) and all(log10(b / a) * decade >= GAP for a, b in pairwise(values)):
                    best = values
    return best


def domain(found):
    down = -log10(min([1, *(pair["low"] for pair in found)]))
    up = log10(max([1, *(pair["high"] for pair in found)]))
    left, right = max(down, up / 4, REACH), max(up, down / 4, REACH)
    decade = (PLOT - 2 * PAD) / (left + right)
    low, high = 10 ** (-left - PAD / decade), 10 ** (right + PAD / decade)
    nice = steps(low / 2, high * 2, SUBS[-1])
    below, above = max(value for value in nice if value <= low), min(value for value in nice if value >= high)
    return (below if log10(low / below) * decade < SNAP else low,
            above if log10(above / high) * decade < SNAP else high)


def pairs(cells, scenario):
    found = {(engine, size, config): times for config in ("base", "idx")
             for (engine, size), times in series(cells, scenario, config).items()}
    engines, sizes = present(found)
    return [{"engine": engine, "size": size, "base": mean(base), "idx": mean(idx), "ratio": mean(idx) / mean(base),
             "low": min(idx) / max(base), "high": max(idx) / min(base),
             "overlap": min(idx) <= max(base) and min(base) <= max(idx)}
            for engine in engines for size in sizes
            if (base := found.get((engine, size, "base"))) and (idx := found.get((engine, size, "idx")))]


def rows(found):
    places, labels, previous = [], [], None
    for pair in found:
        places.append((places[-1] if places else 0) + 1 + (previous not in (None, pair["engine"])))
        labels.append(pair["size"] if pair["engine"] == previous else f"{ENGINES[pair['engine']]} {pair['size']}")
        previous = pair["engine"]
    return places, labels


def columns(axes, row, texts, styles):
    for name, (offset, align) in COLUMNS.items():
        axes.text(1, row, texts[name], ha=align, va="center", fontsize=SIZE, **styles.get(name, {"color": TEXT}),
                  transform=offset_copy(axes.get_yaxis_transform(), fig=axes.figure, x=offset, units="points"))


def pair_chart(cells, scenario):
    found = pairs(cells, scenario)
    places, labels = rows(found)
    count = (places[-1] if places else 0) + 1
    height = TOP + (count + 1) * ROW + BOTTOM
    figure = Figure(figsize=(WIDTH / POINTS, height / POINTS))
    axes = figure.add_axes((LEFT / WIDTH, BOTTOM / height, PLOT / WIDTH, count * ROW / height))
    low, high = domain(found)
    axes.set_xscale("log")
    axes.set_xlim(low, high)
    axes.set_ylim(count - 0.5, -0.5)
    axes.xaxis.set_major_locator(FixedLocator(ticks(low, high, PLOT / log10(high / low))))
    axes.xaxis.set_minor_locator(NullLocator())
    axes.xaxis.set_major_formatter(FuncFormatter(lambda value, _: polish(value)))
    axes.set_yticks(places, labels)
    axes.grid(False)
    axes.xaxis.grid(True, color=GRID, linewidth=0.45)
    axes.tick_params("x", length=2.25, width=0.5, color=INK, labelcolor=INK, labelsize=SIZE, pad=2)
    axes.tick_params("y", length=0, labelcolor=TEXT, labelsize=SIZE, pad=3)
    for spine in axes.spines.values():
        spine.set_visible(False)
    axes.set_xlabel(f"Iloraz czasu IDX / BASE [×], {LOG_NOTE}", fontsize=SIZE, color=INK, labelpad=3)
    for place, pair in zip(places, found):
        colour = COLOURS[pair["engine"]]
        axes.barh(place, pair["ratio"] - 1, BAR, 1, color="white" if pair["overlap"] else colour, edgecolor=colour,
                  linewidth=1 if pair["overlap"] else 0, zorder=2)
        columns(axes, place, {"ratio": f"({ratio(pair['ratio'])})" if pair["overlap"] else ratio(pair["ratio"]),
                              "base": significant(pair["base"]), "arrow": "→", "idx": significant(pair["idx"])},
                {"arrow": {"color": SMOKE}} | ({"ratio": {"color": INK, "style": "italic"}} if pair["overlap"] else {}))
    axes.axvline(1, color=INK, linewidth=0.9, zorder=3)
    if found:
        axes.errorbar([pair["ratio"] for pair in found], places, fmt="none", ecolor=TEXT, elinewidth=0.7, capsize=2,
                      capthick=0.7, zorder=4, xerr=[[pair["ratio"] - pair["low"] for pair in found],
                                                    [pair["high"] - pair["ratio"] for pair in found]])
    columns(axes, 0, HEAD, dict.fromkeys(HEAD, {"color": INK}))
    for text, align, shift in ZONES:
        axes.text(1, 0, text, ha=align, va="center", fontsize=SIZE, color=INK, style="italic", bbox=COVER, zorder=5,
                  transform=offset_copy(axes.transData, fig=figure, x=shift, units="points"))
    figure.text(TOP / WIDTH, 1 - (TOP + ROW / 2) / height, NOTES[any(pair["overlap"] for pair in found)], ha="left",
                va="center", fontsize=SIZE, color=SMOKE, style="italic")
    caption = (f"{title(scenario)}: iloraz IDX / BASE dla S, M i L (słupek), "
               f"obok iloraz i średnie czasy BASE → IDX [ms]; {LOG_NOTE}.")
    return figure, caption
