import json

import pytest
from matplotlib.figure import Figure

from bench.analysis import charts, common


def line(engine, config, run, milliseconds, version="new", status="ok", scenario="R4", size="S"):
    return {"engine": engine, "size": size, "config": config, "scenario": scenario, "run": run, "status": status,
            "qhash": f"q-{version}", "state_id": f"s-{version}", "nanoseconds": int(milliseconds * 1e6)}


def write_runs(directory, lines):
    (directory / "runs.jsonl").write_text("".join(json.dumps(item) + "\n" for item in lines))


def test_polish_number_format():
    assert common.polish(1234.5) == "1 234,5"
    assert common.polish(1000) == "1 000"
    assert common.polish(0.25) == "0,25"


def test_a_value_axis_without_unit_fails(tmp_path):
    figure = Figure()
    figure.add_subplot().set_ylabel("Czas")
    with pytest.raises(ValueError):
        charts.save(figure, tmp_path / "x.png")
    assert not (tmp_path / "x.png").exists()


def test_a_figure_without_visible_axes_needs_no_unit(tmp_path):
    figure = Figure()
    figure.add_subplot().set_axis_off()
    charts.save(figure, tmp_path / "x.png")
    assert (tmp_path / "x.png").is_file()


def test_the_charts_read_exactly_the_three_current_lines_of_a_cell(tmp_path):
    write_runs(tmp_path, [
        *(line("pg", "idx", run, 100, version="old") for run in (1, 2, 3)),
        *(line("pg", "base", run, 500) for run in (1, 2, 3)),
        *(line("pg", "idx", run, milliseconds) for run, milliseconds in ((1, 10), (2, 20), (3, 30))),
        line("mysql", "idx", 1, 15), line("mysql", "idx", 2, 15), line("mysql", "idx", 3, 600000, status="timeout"),
        *(line("mongo", "idx", run, 40, version="old") for run in (1, 2, 3)),
        *(line("mongo", "idx", run, 40) for run in (1, 2)),
    ])
    cells = charts.complete(tmp_path)
    assert cells == {("pg", "S", "idx", "R4"): [10, 20, 30], ("pg", "S", "base", "R4"): [500, 500, 500]}
    captions = charts.write(tmp_path)
    assert sorted(captions) == ["R4", "R4-ba", "group-R", "heatmap-S"]
    assert all((tmp_path / "charts" / f"{name}.png").is_file() for name in captions)


def test_the_h1_chart_reads_the_l_cells_of_h1_json(tmp_path):
    cells = [{"set": "H1-S", "scenario": "R4", "engine": "pg", "size": size, "ratio": 0.1, "holds": True,
              "overlap": False, "plan": True, "complete": True} for size in ("S", "L")]
    cells.append({"set": "H1-I", "scenario": "C3", "engine": "mysql", "size": "L", "ratio": 0.95, "holds": False,
                  "overlap": True, "plan": None, "complete": True})
    (tmp_path / "h1.json").write_text(json.dumps({"cells": cells, "verdicts": {}}))
    captions = charts.write(tmp_path)
    assert list(captions) == ["h1-L"] and (tmp_path / "charts" / "h1-L.png").is_file()
    assert common.LOG_NOTE not in captions["h1-L"]
