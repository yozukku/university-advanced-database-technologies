import csv
import math
import re
import textwrap
from pathlib import Path

from bench.report.dataset import CATALOGUE, ENGINES, bound, markdown, number
from bench.report.indexes import RATIO, milliseconds, position, ratio, read, widths

CHAPTERS = Path("report/chapters")
FOOTNOTE = re.compile(r"^\[\^[^\]]+\]:\s*(.+?)\s*$", re.MULTILINE)
CONFIGS = ("base", "idx")
CATALOGUE_START = "## Scenariusze podstawowe"
HEADING = re.compile(r"^(#{2,3}) (.+)$")
OPS = "CRUDJ"
SIZES = ("S", "M", "L")
CODE_WIDTH = 80
CODE_INDENT = 4
CODE_HANG = 2
FENCE = "```"
NOTE = "//"
MEASURES = ("Najszybszy, podstawowe [scenariusze]", "Najszybszy, JSON [scenariusze]",
            "Średnia geometryczna krotności, podstawowe [×]")


def cells(results, size):
    found = (read(results, "qa.json") or {}).get(size, {}).get("cells", [])
    return {(cell["scenario"], cell["engine"], cell["config"]): cell for cell in found}


def ranking(results, size):
    found = cells(results, size)
    means = {}
    for (scenario, engine, config), cell in found.items():
        if config == "idx" and cell["state"] == "complete":
            means.setdefault(scenario, {})[engine] = cell["mean"]
    if not means:
        return None
    wins = {(engine, series): 0 for engine in ENGINES for series in (False, True)}
    logs = {engine: [] for engine in ENGINES}
    for scenario, times in means.items():
        best = min(times.values())
        wins[min(times, key=times.get), scenario.startswith("J")] += 1
        if not scenario.startswith("J"):
            for engine, value in times.items():
                logs[engine].append(math.log(value / best))
    json_engines = {engine for scenario, times in means.items() if scenario.startswith("J") for engine in times}
    return {engine: [number(wins[engine, False]), number(wins[engine, True]) if engine in json_engines else "—",
                     number(math.exp(sum(logs[engine]) / len(logs[engine])), 1) if logs[engine] else "—"]
            for engine in ENGINES}


def summaries(results):
    found = {size: ranking(results, size) for size in SIZES}
    sizes = [size for size in SIZES if found[size]]
    if not sizes:
        return None
    rows = [[measure if position == 0 else "", size, *(found[size][engine][index] for engine in ENGINES)]
            for index, measure in enumerate(MEASURES) for position, size in enumerate(sizes)]
    return markdown(["Miara", "Rozmiar", *ENGINES.values()], rows, widths([24, 8, -10, -10, -10, -10]))


def spread(cell):
    return f"{milliseconds(cell['min'])}–{milliseconds(cell['max'])}"


def failing(results):
    verdicts = read(results, "h1.json") or {}
    named = verdicts.get("verdicts", {}).get("overall", {}).get("failing", [])
    found = cells(results, "L")
    path = Path(results) / "explain_summary.csv"
    plans = {}
    if path.is_file():
        with path.open(newline="", encoding="utf-8") as source:
            plans = {(row["scenario"], row["engine"]): row["access_path"].replace("; ", ", ")
                     for row in csv.DictReader(source) if row["size"] == "L" and row["config"] == "idx"}
    rows = []
    for scenario, engine in sorted(map(str.split, named), key=lambda key: (position(key[0]), list(ENGINES).index(key[1]))):
        base, idx = found.get((scenario, engine, "base")), found.get((scenario, engine, "idx"))
        if base and idx:
            rows.append([scenario, ENGINES[engine], spread(base), spread(idx), ratio(idx["mean"] / base["mean"]),
                         plans.get((scenario, engine), "—")])
    return markdown(["Scenariusz", "SZBD", "BASE min–max [ms]", "IDX min–max [ms]", RATIO, "Ścieżka dostępu IDX"],
                    rows, widths([11, 12, -17, -17, -9, 21])) if rows else None


def full(results, size, config):
    found = cells(results, size)
    rows = []
    for scenario, engine, _ in sorted((key for key in found if key[2] == config),
                                      key=lambda key: (OPS.index(key[0][0]), int(key[0][1:]),
                                                       list(ENGINES).index(key[1]))):
        cell = found[scenario, engine, config]
        if cell["state"] == "complete":
            values = [milliseconds(cell[key]) for key in ("mean", "median", "min", "max")]
            rows.append([scenario, ENGINES[engine], *values, number(cell["cv"] * 100, 1)])
        else:
            rows.append([scenario, ENGINES[engine], "> 600 000" if cell["state"] == "censored" else "—",
                         "—", "—", "—", "—"])
    return markdown(["Scenariusz", "SZBD", "Średnia [ms]", "Mediana [ms]", "Min [ms]", "Max [ms]", "CV [%]"],
                    rows, widths([10, 12, -12, -12, -12, -12, -8])) if rows else None


def split(piece, hang):
    found = []
    while len(piece) > CODE_WIDTH:
        cut = max(piece.rfind(")-", 0, CODE_WIDTH), piece.rfind(")<-", 0, CODE_WIDTH))
        if cut <= len(hang):
            break
        found.append(piece[:cut + 1])
        piece = hang + piece[cut + 1:]
    return [*found, piece]


def depth(line):
    return len(line) - len(line.lstrip())


def wrapped(line, following=""):
    if len(line) <= CODE_WIDTH:
        return [line]
    indent = line[:depth(line)]
    hang = " " * max(len(indent) + CODE_HANG, depth(following))
    pieces = textwrap.wrap(line.lstrip(), CODE_WIDTH, initial_indent=indent, subsequent_indent=hang,
                           break_long_words=False, break_on_hyphens=False) or [line]
    return [part for piece in pieces for part in split(piece, hang)]


def indented(lines):
    found, stack = [], [(0, 0)]
    for line in lines:
        if not line.strip():
            found.append("")
            continue
        indent = len(line) - len(line.lstrip())
        while len(stack) > 1 and indent < stack[-1][0]:
            stack.pop()
        if indent > stack[-1][0]:
            stack.append((indent, stack[-1][1] + min(indent - stack[-1][0], CODE_INDENT)))
        found.append(" " * stack[-1][1] + line.lstrip())
    return found


def block(code):
    notes = [line.strip().removeprefix(NOTE).strip() for line in code if line.strip().startswith(NOTE)]
    kept = indented([line for line in code if not line.strip().startswith(NOTE)])
    lines = [line for position, raw in enumerate(kept)
             for line in wrapped(raw, next((later for later in kept[position + 1:] if later.strip()), ""))]
    return lines, notes


def catalogue():
    text = CATALOGUE_START + CATALOGUE.read_text(encoding="utf-8").split(CATALOGUE_START, 1)[1]
    lines, titles, code, notes = [], [], None, []
    for line in [*text.splitlines(), ""]:
        if line.startswith(FENCE) and code is None:
            lines.append(line)
            code = []
            continue
        if line.startswith(FENCE):
            body, notes = block(code)
            lines += [*body, line]
            code = None
            if notes:
                lines += ["", f"*{'; '.join(note[0].upper() + note[1:] for note in notes)}.*"]
            continue
        if code is not None:
            code.append(line)
            continue
        heading = HEADING.match(line)
        if heading:
            titles[len(heading.group(1)) - 2:] = [heading.group(2)]
        if lines and lines[-1].startswith("|") and not line.startswith("|"):
            title = ": ".join(titles)
            lines += ["", f": {title} {{#tab:{re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')}}}"]
        lines.append(bound(line))
    return "\n".join(lines)


def entries():
    found = []
    for path in sorted(CHAPTERS.glob("*.md")):
        for entry in FOOTNOTE.findall(path.read_text(encoding="utf-8")):
            if entry not in found:
                found.append(entry)
    return found


def sources():
    return "\n".join(f"{index}. {entry}" for index, entry in enumerate(entries(), 1))


TABLES = {
    "summary": summaries,
    "failing-L": failing,
    **{f"full-{size}-{config}": lambda results, size=size, config=config: full(results, size, config)
       for size in ("S", "M", "L") for config in CONFIGS},
}
TEXTS = {"catalogue": catalogue, "sources": sources}
