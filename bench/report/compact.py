import csv
import json
from pathlib import Path

from bench.analysis.strip import shown
from bench.report.crud import summed
from bench.report.dataset import ENGINES, markdown, number, significant
from bench.report.indexes import position, read

SIZES = ("S", "M", "L")
OPS = "CRUD"
NAMES = {"C": "Tworzenie", "R": "Odczyt", "U": "Aktualizacja", "D": "Usuwanie"}
CORE_PAIRS = ("R4", "R5", "R6", "R7", "C2", "C3", "C4", "C6", "U1", "U3", "U5")
JSON_ENGINES = ("pg", "mysql", "mongo")
ADDED = {"R4": "IX1", "R5": "IX2", "R6": "IX3", "R7": "IX4", "C2": "IX4", "C3": "IX2, IX3", "C4": "IX1–IX3",
         "C6": "IX3", "U1": "IX2", "U3": "IX2", "U5": "IX1", "J1": "JX1, JX2", "J2": "JX1", "J3": "—", "J4": "JX2",
         "J5": "JX1", "J6": "—"}
ACCESS = ("R4", "R5", "R6", "R7", "J2", "J4")
INDEX_STEPS = ("Bitmap Index Scan", "Index Scan", "Index Only Scan", "IXSCAN", "ref", "range", "index_merge",
               "NodeIndexSeek", "NodeIndexSeekByRange")


def cells(results, size):
    found = (read(results, "qa.json") or {}).get(size, {}).get("cells", [])
    return {(cell["scenario"], cell["engine"], cell["config"]): cell["mean"] * 1000
            for cell in found if cell["state"] == "complete"}


def order(scenario):
    return (OPS + "J").index(scenario[0]), int(scenario[1:])


def size_means(results, operations=OPS, engines=tuple(ENGINES)):
    found = {size: cells(results, size) for size in SIZES}
    names = sorted({key[0] for size in SIZES for key in found[size] if key[0][0] in operations}, key=order)
    if not names:
        return None
    rows = []
    for scenario in names:
        best = {}
        for size in SIZES:
            times = {engine: found[size][scenario, engine, "idx"] for engine in engines
                     if (scenario, engine, "idx") in found[size]}
            best[size] = min(times, key=times.get) if times else None
        row = [scenario]
        for engine in engines:
            for size in SIZES:
                value = found[size].get((scenario, engine, "idx"))
                text = "—" if value is None else significant(value)
                row.append(f"**{text}**" if engine == best[size] else text)
        rows.append(row)
    header = ["Scen."] + [f"{ENGINES[engine]} {size}" if size == "S" else size for engine in engines for size in SIZES]
    return markdown(header, rows, ["---"] + ["--:"] * len(engines) * len(SIZES))


def pairs(results, scenarios, engines):
    found = cells(results, "L")
    if not found:
        return None
    rows = []
    for scenario in scenarios:
        row = [scenario, ADDED[scenario]]
        for engine in engines:
            for config in ("base", "idx"):
                value = found.get((scenario, engine, config))
                row.append("—" if value is None else significant(value))
        rows.append(row)
    header = ["Scen.", "Indeks IDX"] + [f"{ENGINES[engine]} {config}" if config == "BASE" else config
                                        for engine in engines for config in ("BASE", "IDX")]
    return markdown(header, rows, ["---", "---"] + ["--:"] * 2 * len(engines))


def step(row, config):
    steps = [part.strip() for part in row["access_path"].split(";") if part.strip()]
    added = [name.strip().removesuffix("__idx").split("_")[0].upper() for name in row["index"].split(";")
             if name.strip().startswith(("ix", "jx"))]
    if config == "base" or not added:
        return steps[0] if steps else "—"
    chosen = next((name for name in steps if name in INDEX_STEPS), steps[0])
    return f"{chosen} {', '.join(dict.fromkeys(added))}"


def access(results):
    path = Path(results) / "explain_summary.csv"
    if not path.is_file():
        return None
    with path.open(newline="", encoding="utf-8") as source:
        plans = {(row["scenario"], row["engine"], row["config"]): row for row in csv.DictReader(source)
                 if row["size"] == "L"}
    rows = []
    for scenario in sorted(ACCESS, key=position):
        paths, examined = [f"**{scenario}**"], [""]
        for engine in ENGINES:
            base, idx = plans.get((scenario, engine, "base")), plans.get((scenario, engine, "idx"))
            if base and idx:
                paths.append(f"{step(base, 'base')} → {step(idx, 'idx')}")
                examined.append(f"{number(int(base['rows_examined']))} → {number(int(idx['rows_examined']))}")
            else:
                paths.append("—")
                examined.append("—")
        rows += [paths, examined]
    return markdown(["Scen.", *ENGINES.values()], rows, ["---"] + ["---"] * 4) if rows else None


def h1_count(results, group, kind="holds"):
    found = [cell for cell in (read(results, "h1.json") or {}).get("cells", [])
             if cell["size"] == "L" and cell["set"] == group]
    if not found:
        return None
    return number(sum(1 for cell in found if cell["holds"]) if kind == "holds" else len(found))


def fastest(results, operation):
    found = cells(results, "L")
    names = sorted({key[0] for key in found if key[0][0] == operation and key[2] == "idx"}, key=order)
    winners = {}
    for scenario in names:
        times = {engine: found[scenario, engine, "idx"] for engine in ENGINES if (scenario, engine, "idx") in found}
        winners[scenario] = min(times, key=times.get)
    return winners


def winners(results):
    found = {operation: fastest(results, operation) for operation in OPS}
    if not any(found.values()):
        return None
    rows = [[f"{NAMES[operation]} ({operation})",
             *(", ".join(scenario for scenario, winner in found[operation].items() if winner == engine) or "—"
               for engine in ENGINES)] for operation in OPS]
    return markdown(["Operacja", *ENGINES.values()], rows, ["---"] * (len(ENGINES) + 1))


def ms(results, scenario, engine, config, size="L"):
    value = cells(results, size).get((scenario, engine, config))
    return None if value is None else significant(value)


def verdicts(results):
    found = (read(results, "h1.json") or {}).get("verdicts", {})
    groups = {}
    for engine, name in ENGINES.items():
        if found.get(engine, {}).get("verdict"):
            groups.setdefault(found[engine]["verdict"], []).append(name)
    if not groups:
        return None
    if len(groups) == 1 and sum(map(len, groups.values())) == len(ENGINES):
        return f"*{next(iter(groups))}* dla każdego z czterech SZBD"
    return " oraz ".join(f"*{verdict}* dla {' i '.join([', '.join(names[:-1]), names[-1]] if len(names) > 1 else names)}"
                         for verdict, names in groups.items())


def growth(results, scenario, engine, small="S", large="L"):
    before = cells(results, small).get((scenario, engine, "idx"))
    after = cells(results, large).get((scenario, engine, "idx"))
    return None if before is None or after is None else number(after / before, 1)


def growths(results, scenarios, engines=tuple(ENGINES), small="S", large="L"):
    before, after = cells(results, small), cells(results, large)
    found = [after[scenario, engine, "idx"] / before[scenario, engine, "idx"]
             for scenario in scenarios for engine in engines
             if (scenario, engine, "idx") in before and (scenario, engine, "idx") in after]
    return f"{number(min(found), 1)}–\u2060{number(max(found), 1)}" if found else None


def excess(results, scenario, other, engine, size="L"):
    found = cells(results, size)
    if (scenario, engine, "idx") not in found or (other, engine, "idx") not in found:
        return None
    return number((found[scenario, engine, "idx"] / found[other, engine, "idx"] - 1) * 100)


def multiple(results, scenario, engine, size="L"):
    found = {other: mean for (name, other, config), mean in cells(results, size).items()
             if name == scenario and config == "idx"}
    return shown(found[engine] / min(found.values())) if engine in found else None


def duration(results):
    path = Path(results) / "full-run.jsonl"
    if not path.is_file():
        return None
    minutes = round(sum(summed([json.loads(raw) for raw in path.read_text().splitlines() if raw.strip()]).values()) / 60)
    return f"{minutes // 60}\u00a0h {minutes % 60}\u00a0min"


TABLES = {
    "crud-means": size_means,
    "json-means": lambda results: size_means(results, "J", JSON_ENGINES),
    "ba-core": lambda results: pairs(results, CORE_PAIRS, tuple(ENGINES)),
    "ba-json": lambda results: pairs(results, ("J1", "J2", "J3", "J4", "J5", "J6"), JSON_ENGINES),
    "access-L": access,
    "winners": winners,
}


VALUES = {"h1": h1_count, "ms": ms, "verdicts": verdicts, "duration": duration, "growth": growth, "growths": growths,
          "excess": excess, "multiple": multiple}
