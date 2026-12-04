import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
ENGINES = ["pg", "mysql", "mongo", "neo4j"]


def runs():
    grouped = defaultdict(list)
    for line in (RES / "runs.jsonl").open():
        r = json.loads(line)
        if r["status"] == "ok":
            grouped[(r["scenario"], r["engine"], r["config"], r["size"])].append(r)
    cells = {}
    for key, rows in grouped.items():
        latest = {}
        for r in sorted(rows, key=lambda r: r["at"]):
            latest[r["run"]] = r
        cells[key] = [r["nanoseconds"] / 1e6 for r in latest.values()]
    return cells


def stat(values):
    return {"mean": round(statistics.mean(values), 3), "min": round(min(values), 3), "max": round(max(values), 3)}


def plan_tree(prefix):
    path = next((RES / "explain").glob(prefix + "*.json"))
    root = json.loads(path.read_text())["plan"][0]["Plan"]
    lines = []

    def walk(node, depth):
        name = node["Node Type"]
        if node.get("Relation Name"):
            name += f" on {node['Relation Name']}"
        if node.get("Index Name"):
            name += f" using {node['Index Name']}"
        lines.append({"d": depth, "t": name, "rows": int(node.get("Actual Rows", 0)), "loops": int(node.get("Actual Loops", 1))})
        for child in node.get("Plans", []):
            walk(child, depth + 1)

    walk(root, 0)
    return lines


def main():
    cells = runs()
    scenarios = sorted({k[0] for k in cells}, key=lambda s: ("CRUDJ".index(s[0]), int(s[1:])))
    times = {}
    for (s, e, c, z), v in cells.items():
        times.setdefault(s, {}).setdefault(e, {}).setdefault(c, {})[z] = stat(v)

    heat = {}
    for z in "SML":
        rows = []
        for s in scenarios:
            if s.startswith("J"):
                continue
            means = {e: times[s][e]["idx"][z]["mean"] for e in ENGINES}
            best = min(means.values())
            rows.append({"s": s, "ms": means, "x": {e: round(m / best, 3) for e, m in means.items()}})
        geo = {e: round(math.exp(statistics.mean(math.log(r["x"][e]) for r in rows)), 3) for e in ENGINES}
        wins = {e: sum(1 for r in rows if r["x"][e] == 1) for e in ENGINES}
        heat[z] = {"rows": rows, "geomean": geo, "wins": wins}

    h1 = json.loads((RES / "h1.json").read_text())
    explain = [r for r in csv.DictReader((RES / "explain_summary.csv").open()) if r["size"] == "L" and r["scenario"] in ("R4", "R5", "J2", "J4")]
    for r in explain:
        r.pop("file", None)

    load = {}
    for z in "SML":
        d = json.loads((RES / "load" / f"{z}.json").read_text())
        load[z] = {
            "records": sum(t["rows"] for t in d["canonical"]["tables"].values()),
            "tables": {t: v["rows"] for t, v in d["canonical"]["tables"].items()},
            "equal": d["equal"],
            "engines": {e: {"load_s": v["load_seconds"], "disk_mb": round(v["disk_bytes"] / 1e6), "km": v.get("distance_km")} for e, v in d["engines"].items()},
        }

    steps = [json.loads(l) for l in (RES / "full-run.jsonl").open()]
    full = {"steps": len(steps), "hours": round(sum(s["seconds"] for s in steps) / 3600, 2)}
    by = defaultdict(float)
    for s in steps:
        by[s["step"]] += s["seconds"]
    full["by_step_s"] = {k: round(v) for k, v in by.items()}

    plans = {"R5-pg-base": plan_tree("R5-pg-base-L"), "R5-pg-idx": plan_tree("R5-pg-idx-L")}
    out = {"plans": plans, "scenarios": scenarios, "times": times, "heat": heat, "h1": h1, "explain": explain, "load": load, "full": full}
    (Path(__file__).parent / "data.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(json.dumps({"geomean_L": heat["L"]["geomean"], "wins_L": heat["L"]["wins"], "full": full}, indent=1))


if __name__ == "__main__":
    main()
