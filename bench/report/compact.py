import csv
import json
from pathlib import Path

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
    return OPS.index(scenario[0]), int(scenario[1:])


def crud_means(results):
    found = {size: cells(results, size) for size in SIZES}
    names = sorted({key[0] for size in SIZES for key in found[size] if key[0][0] in OPS}, key=order)
    if not names:
        return None
    rows = []
    for scenario in names:
        large = {engine: found["L"][scenario, engine, "idx"] for engine in ENGINES
                 if (scenario, engine, "idx") in found["L"]}
        best = min(large, key=large.get) if large else None
        row = [scenario]
        for engine in ENGINES:
            for size in SIZES:
                value = found[size].get((scenario, engine, "idx"))
                text = "—" if value is None else significant(value)
                row.append(f"**{text}**" if size == "L" and engine == best else text)
        rows.append(row)
    header = ["Scen."] + [f"{name} {size}" if size == "S" else size for name in ENGINES.values() for size in SIZES]
    return markdown(header, rows, ["---"] + ["--:"] * 12)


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


def duration(results):
    path = Path(results) / "full-run.jsonl"
    if not path.is_file():
        return None
    minutes = round(sum(summed([json.loads(raw) for raw in path.read_text().splitlines() if raw.strip()]).values()) / 60)
    return f"{minutes // 60}\u00a0h {minutes % 60}\u00a0min"


TABLES = {
    "crud-means": crud_means,
    "ba-core": lambda results: pairs(results, CORE_PAIRS, tuple(ENGINES)),
    "ba-json": lambda results: pairs(results, ("J1", "J2", "J3", "J4", "J5", "J6"), JSON_ENGINES),
    "access-L": access,
    "winners": winners,
}


VALUES = {"h1": h1_count, "ms": ms, "verdicts": verdicts, "duration": duration}
