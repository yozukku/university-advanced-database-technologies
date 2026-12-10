import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"
ENGINES = ["pg", "mysql", "mongo", "neo4j"]
NAME = {"pg": "PostgreSQL", "mysql": "MySQL", "mongo": "MongoDB", "neo4j": "Neo4j"}
NBSP = " "


def sig3(v):
    if v == 0:
        return "0"
    d = 3 - int(math.floor(math.log10(abs(v)))) - 1
    r = round(v, d)
    if r >= 1000:
        s = f"{int(round(r)):,}".replace(",", NBSP)
    elif d <= 0:
        s = str(int(round(r)))
    else:
        s = f"{r:.{d}f}".replace(".", ",")
    return s


def means():
    q = json.loads((RES / "qa.json").read_text())
    out = {}
    for size, block in q.items():
        for c in block["cells"]:
            out[(c["scenario"], c["engine"], c["config"], size)] = {
                "mean": c["mean"] * 1000,
                "min": c["min"] * 1000,
                "max": c["max"] * 1000,
            }
    return out


def h1():
    return json.loads((RES / "h1.json").read_text())


def explain():
    return [r for r in csv.DictReader((RES / "explain_summary.csv").open())]


def load(size):
    return json.loads((RES / "load" / f"{size}.json").read_text())


def full_run():
    return [json.loads(line) for line in (RES / "full-run.jsonl").open()]


def clean_clone():
    return json.loads((RES / "clean-clone.json").read_text())
