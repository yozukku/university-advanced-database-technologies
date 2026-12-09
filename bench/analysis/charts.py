import argparse
import json
import re
from pathlib import Path

from bench.analysis.common import GROUPS, OPS, SIZES, series
from bench.analysis.matrix import h1_chart
from bench.analysis.pairs import pair_chart
from bench.analysis.scenario import group_chart, scenario_chart
from bench.analysis.strip import heat_map

CELL = ("engine", "size", "config", "scenario")
RUNS = 3
UNIT = re.compile(r"\[(ms|s|×)\]")


def complete(results):
    path = Path(results) / "runs.jsonl"
    current, groups = {}, {}
    for raw in path.read_text().splitlines() if path.is_file() else ():
        if raw.strip():
            line = json.loads(raw)
            cell = tuple(line[field] for field in CELL)
            current[cell] = line["qhash"], line["state_id"]
            groups.setdefault((cell, current[cell]), []).append(line)
    found = {}
    for cell, version in current.items():
        lines = groups[cell, version]
        if len(lines) == RUNS and all(line["status"] == "ok" for line in lines):
            found[cell] = [line["nanoseconds"] / 1e6 for line in lines]
    return found


def save(figure, path):
    visible = [axes for axes in figure.axes if axes.axison]
    labels = [label for axes in visible if (label := axes.get_ylabel() or axes.get_xlabel())]
    if visible and (not labels or not all(UNIT.search(label) for label in labels)):
        raise ValueError(f"{path.name}: oś wartości bez jednostki [ms], [s] albo [×]")
    figure.savefig(path)


def write(results):
    cells = complete(results)
    target = Path(results) / "charts"
    target.mkdir(parents=True, exist_ok=True)
    charts = {}
    for scenario in sorted({cell[3] for cell in cells}):
        if series(cells, scenario, "idx"):
            charts[scenario] = scenario_chart(cells, scenario)
        if series(cells, scenario, "base"):
            charts[f"{scenario}-ba"] = pair_chart(cells, scenario)
    for op in GROUPS:
        if any(cell[2] == "idx" and cell[3][0] == op for cell in cells):
            charts[f"group-{op}"] = group_chart(cells, op)
    for size in SIZES:
        if any(cell[1] == size and cell[2] == "idx" and cell[3][0] in OPS for cell in cells):
            charts[f"heatmap-{size}"] = heat_map(cells, size)
    found = Path(results) / "h1.json"
    if found.is_file():
        evidence = [cell for cell in json.loads(found.read_text())["cells"] if cell["size"] == "L"]
        if evidence:
            charts["h1-L"] = h1_chart(evidence, "L")
    for name, (figure, _) in charts.items():
        save(figure, target / f"{name}.png")
    captions = {name: caption for name, (_, caption) in charts.items()}
    (target / "captions.json").write_text(json.dumps(captions, ensure_ascii=False, indent=2) + "\n")
    return captions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default="results")
    args = parser.parse_args()
    captions = write(args.results)
    print(f"{len(captions)} wykresów w {Path(args.results) / 'charts'}")


if __name__ == "__main__":
    main()
