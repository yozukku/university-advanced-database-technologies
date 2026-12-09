import functools
from math import ceil, floor, log10
from statistics import mean

from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.textpath import text_to_path
from matplotlib.ticker import NullLocator

from bench.analysis.common import (BOTH, COLOURS, DODGED, GRID, GROUPS, INK, LABELS, LOG_NOTE, NAMES, SHAPES, SMOKE,
                                   STEPS, TEXT, THIN, WHITE, polish, present, series, title)
from bench.analysis.strip import shown
from bench.gen.profiles import load_profile
from bench.report.dataset import ENGINES, NBSP, SIZES, significant

SHORT = {"pg": "PG", "mysql": "My", "mongo": "Mo", "neo4j": "N4j"}
PX = 0.75
Y_TITLE = "Średni czas [ms]"
X_TITLE = "Liczba rekordów w zbiorze danych"
FINE = (1, 1.5, 2, 3, 5, 7)
DODGE = 6
SINGLE = (454, 285)
SINGLE_PAD = (26, 40, 40)
PAGE = 604
PANEL = 178
HEAD = 40
COLUMNS = 2
PANEL_PAD = (24, 22, 40)
LARGE, NORMAL, SMALL, NOTE = 11, 10.5, 9.5, 10
KEY, MARKER, SMALL_MARKER = 4.2, 3.6, 3.2
MIN_GAP = 15


@functools.cache
def records():
    return {size: load_profile(size).records for size in SIZES}


def width(text, size, weight="normal"):
    prop = FontProperties(size=size * PX, weight=weight)
    return text_to_path.get_text_width_height_descent(text, prop, ismath=False)[0] / PX


def value(milliseconds):
    return significant(milliseconds).replace(NBSP, THIN)


def times(ratio):
    return "" if ratio <= 1 + 1e-9 else "×" + shown(ratio)


def millions(count):
    return f"{polish(count / 1e6)} mln"


def radius(engine, base):
    return base * SHAPES[engine][1]


def decade(tick):
    return abs(log10(tick) - round(log10(tick))) < 1e-6


def scale(low, high, steps, spare=1):
    return [float(f"{step * 10 ** power:.3g}") for power in range(floor(log10(low)) - spare, ceil(log10(high)) + spare)
            for step in steps]


def ladder(low, high, steps):
    return [tick for tick in scale(low, high, steps) if low * 0.999 <= tick <= high * 1.001]


def snapped(means, height):
    low, high = min(means) / 10 ** 0.03, max(means) * 10 ** 0.03
    steps = scale(low, high, STEPS, 2)
    bottom = max(index for index, step in enumerate(steps) if step <= low)
    top = min(index for index, step in enumerate(steps) if step >= high)
    for _ in range(6):
        per = height / log10(steps[top] / steps[bottom])
        inner = [step for step in steps[bottom + 1:top] if decade(step)]
        below = bool(inner) and not decade(steps[bottom]) and log10(inner[0] / steps[bottom]) * per < MIN_GAP
        above = bool(inner) and not decade(steps[top]) and log10(steps[top] / inner[-1]) * per < MIN_GAP
        if not (below or above):
            break
        bottom, top = bottom - below, top + above
    return steps[bottom], steps[top]


def spread(wants, gap, low, high):
    order = sorted(range(len(wants)), key=wants.__getitem__)
    at = [wants[index] for index in order]
    for _ in range(200):
        moved = False
        for index in range(1, len(at)):
            overlap = at[index - 1] + gap - at[index]
            if overlap > 0.01:
                at[index - 1] -= overlap / 2
                at[index] += overlap / 2
                moved = True
        if at and at[0] < low:
            at = [spot + low - at[0] for spot in at]
        if at and at[-1] > high:
            at = [spot - at[-1] + high for spot in at]
        if not moved:
            break
    return dict(zip(order, at))


def pixel(milliseconds, domain, height):
    return log10(domain[1] / milliseconds) / log10(domain[1] / domain[0]) * height


def clash(stats, sizes, domain, height, extent):
    for size in sizes:
        spans = sorted((pixel(stats[key][0], domain, height) - extent(key)[0],
                        pixel(stats[key][0], domain, height) + extent(key)[1]) for key in stats if key[1] == size)
        if any(start < end for (_, end), (start, _) in zip(spans, spans[1:])):
            return True
    return False


def box(left, top, wide, high, size):
    return left / size[0], 1 - (top + high) / size[1], wide / size[0], high / size[1]


def frame(axes, domain, ticks, labels, xdomain, sizes, names, font):
    axes.set_xscale("log")
    axes.set_yscale("log")
    axes.set_xlim(xdomain)
    axes.set_ylim(domain)
    axes.set_xticks([records()[size] for size in sizes], names)
    axes.set_yticks(ticks, labels)
    axes.xaxis.set_minor_locator(NullLocator())
    axes.yaxis.set_minor_locator(NullLocator())
    axes.set_facecolor(WHITE)
    axes.spines["left"].set_visible(False)
    axes.spines["bottom"].set(color=SMOKE, linewidth=0.8 * PX)
    axes.tick_params(axis="y", length=0, pad=3 * PX)
    axes.tick_params(axis="x", length=3 * PX, width=0.8 * PX, color=SMOKE, pad=4.5 * PX)
    axes.tick_params(labelsize=font * PX, labelcolor=INK)
    axes.grid(False, axis="x")
    axes.grid(True, axis="y", color=GRID, linewidth=0.7 * PX)


def trend(axes, stats, engines, sizes, place, bars, per, base, line):
    for engine in engines:
        keys = [(engine, size) for size in sizes if (engine, size) in stats]
        axes.plot([place(*key) for key in keys], [stats[key][0] for key in keys], color=COLOURS[engine],
                  linewidth=line * PX, solid_capstyle="butt", zorder=2)
    for key in bars:
        middle, low, high = stats[key]
        reach = radius(key[0], base)
        axes.plot([place(*key)] * 2, [low, high], color=COLOURS[key[0]], linewidth=1.4 * PX, solid_capstyle="butt",
                  zorder=3)
        for end in (low, high):
            if abs(log10(end / middle)) * per >= reach - 1:
                axes.plot([place(*key, -reach - 1.5), place(*key, reach + 1.5)], [end, end], color=COLOURS[key[0]],
                          linewidth=1.4 * PX, solid_capstyle="butt", zorder=3)
    for engine in engines:
        keys = [(engine, size) for size in sizes if (engine, size) in stats]
        axes.plot([place(*key) for key in keys], [stats[key][0] for key in keys], linestyle="", zorder=4,
                  marker=SHAPES[engine][0], markersize=2 * radius(engine, base) * PX, markerfacecolor=COLOURS[engine],
                  markeredgecolor=WHITE, markeredgewidth=0.9 * PX)


def tags(axes, items, domain, height, anchor, offset, align, font):
    spots = spread([pixel(milliseconds, domain, height) for _, milliseconds, _ in items], font + 1, -2, height + 2)
    for index, (engine, _, text) in enumerate(items):
        axes.annotate(text, (anchor, 1 - spots[index] / height), xycoords=("data", "axes fraction"),
                      xytext=(offset * PX, 0), textcoords="offset points", ha=align, va="center_baseline",
                      color=LABELS[engine], fontsize=font * PX, annotation_clip=False)
    return spots


def summary(found):
    return {key: (mean(runs), min(runs), max(runs)) for key, runs in found.items()}


def placer(engines, dodge, per):
    def place(engine, size, nudge=0):
        slot = (engines.index(engine) - (len(engines) - 1) / 2) * DODGE if dodge else 0
        return records()[size] * 10 ** ((slot + nudge) / per)

    return place


def geometry(sizes, plot, left, right):
    counts = records()
    first, last = counts[sizes[0]], counts[sizes[-1]]
    per = (plot - left - right) / (log10(last / first) or 1)
    return per, (first / 10 ** (left / per), first * 10 ** ((plot - left) / per))


def scenario_chart(cells, scenario):
    found = series(cells, scenario, "idx")
    engines, sizes = present(found)
    stats, counts = summary(found), records()
    top, bottom, left = SINGLE_PAD
    height = SINGLE[1] - top - bottom
    domain = (min(low for _, low, _ in stats.values()) / 10 ** 0.1, max(high for *_, high in stats.values()) * 10 ** 0.1)
    per = height / log10(domain[1] / domain[0])
    bars = [key for key, (middle, low, high) in stats.items()
            if max(log10(high / middle), log10(middle / low)) * per >= radius(key[0], MARKER)]

    def extent(key):
        middle, low, high = stats[key]
        edge = radius(key[0], MARKER) + 0.5
        if key not in bars:
            return edge, edge
        return max(edge, log10(high / middle) * per + 1), max(edge, log10(middle / low) * per + 1)

    dodge = clash(stats, sizes, domain, height, extent)
    reach = (len(engines) - 1) / 2 * DODGE if dodge else 0
    best = min(stats[key][0] for key in stats if key[1] == sizes[-1])
    right = [(engine, stats[engine, sizes[-1]][0], f"{ENGINES[engine]} {value(stats[engine, sizes[-1]][0])}")
             for engine in engines if (engine, sizes[-1]) in stats]
    start = [(engine, stats[engine, sizes[0]][0], f"{SHORT[engine]} {value(stats[engine, sizes[0]][0])}")
             for engine in engines if (engine, sizes[0]) in stats]
    ratios = [times(milliseconds / best) for _, milliseconds, _ in right]
    margin = ceil(4 + max(width(text, NORMAL) + (4 + width(ratio, NORMAL) if ratio else 0)
                          for (_, _, text), ratio in zip(right, ratios)) + 3)
    plot = SINGLE[0] - left - margin
    biggest = max(radius(engine, MARKER) for engine in engines)
    xper, xdomain = geometry(sizes, plot, reach + biggest + 7 + max(width(text, NORMAL) for *_, text in start) + 4,
                             reach + biggest + 3)
    place = placer(engines, dodge, xper)
    figure = Figure(figsize=(SINGLE[0] / 96, SINGLE[1] / 96), facecolor=WHITE)
    axes = figure.add_axes(box(left, top, plot, height, SINGLE))
    ticks = ladder(*domain, FINE if log10(domain[1] / domain[0]) < 1.3 else STEPS)
    frame(axes, domain, ticks, [polish(tick) for tick in ticks], xdomain, sizes,
          [f"{size} · {millions(counts[size])}" for size in sizes], NORMAL)
    trend(axes, stats, engines, sizes, place, bars, per, MARKER, 2)
    spots = tags(axes, right, domain, height, xdomain[1], 4, "left", NORMAL)
    for index, ((_, _, text), ratio) in enumerate(zip(right, ratios)):
        if ratio:
            axes.annotate(ratio, (1, 1 - spots[index] / height), xycoords="axes fraction",
                          xytext=((8 + width(text, NORMAL)) * PX, 0), textcoords="offset points", ha="left",
                          va="center_baseline", color=SMOKE, fontsize=NORMAL * PX, annotation_clip=False)
    tags(axes, start, domain, height, counts[sizes[0]], -(reach + biggest + 7), "right", NORMAL)
    axes.set_ylabel(Y_TITLE, rotation=0, ha="left", va="baseline", color=INK, fontsize=LARGE * PX)
    axes.yaxis.set_label_coords(2 / SINGLE[0], 1 - (top - 11) / SINGLE[1], transform=figure.transFigure)
    axes.set_xlabel(X_TITLE, ha="center", va="bottom", color=INK, fontsize=LARGE * PX)
    axes.xaxis.set_label_coords((left + plot / 2) / SINGLE[0], 1.5 / SINGLE[1], transform=figure.transFigure)
    caption = (f"{title(scenario)}: średni czas trzech przebiegów w konfiguracji IDX według SZBD i liczby rekordów, "
               f"odcinki: min–max (bez odcinka, gdy rozrzut nie wystaje poza znacznik), ×n: krotność czasu "
               f"najszybszego SZBD przy {sizes[-1]}" + (DODGED if dodge else "") + f"; {BOTH}.")
    return figure, caption


def legend(figure, engines, size, left):
    for engine in engines:
        label = f"{ENGINES[engine]} ({SHORT[engine]})"
        figure.add_artist(Line2D([(left + KEY) / size[0]], [1 - 10 / size[1]], transform=figure.transFigure,
                                 linestyle="", marker=SHAPES[engine][0], markersize=2 * radius(engine, KEY) * PX,
                                 markerfacecolor=COLOURS[engine], markeredgecolor=WHITE, markeredgewidth=0.9 * PX))
        figure.text((left + 2 * KEY + 5) / size[0], 1 - 10 / size[1], label, ha="left", va="center_baseline",
                    color=TEXT, fontsize=LARGE * PX)
        left += 2 * KEY + 5 + width(label, LARGE) + 12


def group_chart(cells, op):
    scenarios = sorted({name for (_, _, config, name) in cells if config == "idx" and name[0] == op},
                       key=lambda name: int(name[1:]))
    stats = {scenario: summary(series(cells, scenario, "idx")) for scenario in scenarios}
    engines, sizes = present({key for found in stats.values() for key in found})
    counts = records()
    top, bottom, left = PANEL_PAD
    height = PANEL - top - bottom
    domain = snapped([middle for found in stats.values() for middle, _, _ in found.values()], height)
    per = height / log10(domain[1] / domain[0])
    ticks = ladder(*domain, STEPS)
    labels = [polish(tick) if decade(tick) or tick in domain else "" for tick in ticks]
    finals = {scenario: [(engine, found[engine, sizes[-1]][0], f"{SHORT[engine]} {value(found[engine, sizes[-1]][0])}")
                         for engine in engines if (engine, sizes[-1]) in found] for scenario, found in stats.items()}
    margin = ceil(4 + max(width(text, SMALL) for items in finals.values() for *_, text in items) + 6)
    plot = PAGE / COLUMNS - left - margin
    dodges = {scenario: clash(found, sizes, domain, height, lambda key: (radius(key[0], SMALL_MARKER) + 0.5,) * 2)
              for scenario, found in stats.items()}
    reach = (len(engines) - 1) / 2 * DODGE if any(dodges.values()) else 0
    biggest = max(radius(engine, SMALL_MARKER) for engine in engines)
    xper, xdomain = geometry(sizes, plot, reach + biggest + 8, reach + biggest + 3)
    rows = ceil(len(scenarios) / COLUMNS)
    size = (PAGE, HEAD + PANEL * rows)
    figure = Figure(figsize=(size[0] / 96, size[1] / 96), facecolor=WHITE)
    for index, scenario in enumerate(scenarios):
        found = stats[scenario]
        here = [engine for engine in engines if any(key[0] == engine for key in found)]
        column, row = index % COLUMNS * PAGE / COLUMNS, HEAD + index // COLUMNS * PANEL
        axes = figure.add_axes(box(column + left, row + top, plot, height, size))
        frame(axes, domain, ticks, labels, xdomain, sizes, list(sizes), SMALL)
        trend(axes, found, here, sizes, placer(here, dodges[scenario], xper), [], per, SMALL_MARKER, 1.6)
        tags(axes, finals[scenario], domain, height, xdomain[1], 4, "left", SMALL)
        figure.text((column + 2) / size[0], 1 - (row + top - 11) / size[1], scenario, ha="left", va="baseline",
                    color=TEXT, fontsize=LARGE * PX, fontweight="bold")
        figure.text((column + 7 + width(scenario, LARGE, "bold")) / size[0], 1 - (row + top - 11) / size[1],
                    NAMES.get(scenario, ""), ha="left", va="baseline", color=TEXT, fontsize=NORMAL * PX)
        if not index:
            axes.set_ylabel(Y_TITLE, rotation=0, ha="left", va="center_baseline", color=INK, fontsize=LARGE * PX)
            axes.yaxis.set_label_coords(2 / size[0], 1 - 10 / size[1], transform=figure.transFigure)
    legend(figure, engines, size, width(Y_TITLE, LARGE) + 22)
    note = ", ".join(f"{name} = {millions(counts[name])}" for name in sizes)
    figure.text(2 / size[0], 1 - 29 / size[1], f"Oś x: {note} rekordów, {LOG_NOTE}. Skale obu osi wspólne dla całej "
                f"grupy.", ha="left", va="center_baseline", color=SMOKE, fontsize=NOTE * PX)
    caption = (f"Scenariusze {scenarios[0]}–{scenarios[-1]} ({GROUPS.get(op, op)}): średni czas trzech przebiegów "
               f"w konfiguracji IDX według SZBD i liczby rekordów, skale obu osi wspólne dla grupy, min–max: rozdz. M12"
               + (DODGED if any(dodges.values()) else "") + f"; {BOTH}.")
    return figure, caption
