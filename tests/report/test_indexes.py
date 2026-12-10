import json
from pathlib import Path

from bench.report import crud, document, indexes
from bench.report.dataset import ENGINES, significant

RESULTS = Path("results")
SOURCES = (Path("report/chapters"), Path("report/materialy"))


def rows(markdown):
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in markdown.splitlines()[2:]]


def value(text):
    return float(text.replace(" ", "").replace(",", "."))


def test_h1_tables_equal_h1_json():
    found = json.loads((RESULTS / "h1.json").read_text())
    for size in indexes.SIZES:
        cells = [cell for cell in found["cells"] if cell["size"] == size]
        table = rows(indexes.TABLES[f"h1-{size}"](RESULTS))
        assert len(table) == len(cells) > 0
        for row, cell in zip(table, cells):
            assert row[:3] == [cell["set"], cell["scenario"], ENGINES[cell["engine"]]]
            assert value(row[3]) == round(cell["base_mean"] * 1000, 1)
            assert value(row[4]) == round(cell["idx_mean"] * 1000, 1)
            assert abs(value(row[5]) / cell["ratio"] - 1) < 0.01
            assert row[6] == {"faster": "szybciej", "slower": "wolniej", "equal": "bez zmian"}[cell["direction"]]
            assert row[7:] == [{True: "tak", False: "nie", None: "—"}[cell[key]] for key in ("plan", "holds")]


def test_verdict_table_equals_h1_json():
    found = json.loads((RESULTS / "h1.json").read_text())["verdicts"]
    table = rows(indexes.TABLES["h1-verdicts"](RESULTS))
    assert [row[0] for row in table] == [*ENGINES.values(), "Ogółem"]
    for row, key in zip(table, [*ENGINES, "overall"]):
        assert row[1] == f"*{found[key]['verdict']}*"
        assert row[2] == (", ".join(f"{cell.split()[0]} {ENGINES[cell.split()[1]]}" for cell in found[key]["failing"])
                          or "—")


def test_every_ba_scenario_has_a_pair_chart_in_the_report():
    qa = json.loads((RESULTS / "qa.json").read_text())
    pairs = {cell["scenario"] for size in qa.values() for cell in size["cells"] if cell["config"] == "base"}
    text = "".join(path.read_text() for folder in SOURCES for path in folder.glob("*.md"))
    assert len(pairs) == 15
    for scenario in pairs:
        assert f'fig("{scenario}-ba"' in text and (RESULTS / "charts" / f"{scenario}-ba.png").is_file()


def test_censored_base_and_missing_results(tmp_path):
    assert all(table(tmp_path) is None for table in indexes.TABLES.values())
    cell = {"set": "H1-S", "scenario": "R4", "engine": "pg", "size": "L", "base_censored": True, "base_mean": None,
            "idx_mean": 1.5, "ratio": None, "direction": "faster", "plan": True, "holds": True}
    (tmp_path / "h1.json").write_text(json.dumps({"cells": [cell], "verdicts": {}}))
    assert rows(indexes.TABLES["h1-L"](tmp_path)) == [
        ["H1-S", "R4", "PostgreSQL", "> 600 000", "1 500,0", "—", "szybciej", "tak", "tak"]]


def test_inline_values_equal_the_l_tables_and_render_brak_danych_without_results(tmp_path):
    pairs = {row[0] + " " + row[1]: row for row in rows(indexes.TABLES["ba-json-L"](RESULTS))}
    assert document.resolve('{{ mean("J2", "pg", "base") }} {{ ratio("J2", "pg") }}', RESULTS, "x") == \
        f'{pairs["J2 PostgreSQL"][2]} {pairs["J2 PostgreSQL"][4]}'
    table = rows(indexes.TABLES["access-core-L"](RESULTS))
    group = table.index(["**R5**", "", "", "", ""])
    access = next(row for row in table[group:] if row[0] == "PostgreSQL IDX")
    assert document.resolve('{{ examined("R5", "pg", "idx") }}', RESULTS, "x") == access[3]
    assert document.resolve('{{ ratio("J2", "pg", "M") }}', tmp_path, "x") == document.MISSING


def test_clean_clone_table_sums_the_clone_steps(tmp_path):
    steps = [{"size": "XS", "step": "load", "engine": engine, "state_id": "a", "seconds": 2.0, "exit": 0}
             for engine in ("pg", "mysql")] + [{"size": None, "step": "report", "engine": None, "state_id": None,
                                                "seconds": 3.5, "exit": 0}]
    (tmp_path / "clean-clone.json").write_text(json.dumps(
        {"sha": "0123456789abcdef", "date": "2026-11-22", "sizes": "XS", "exit": 0, "steps": steps}))
    assert rows(crud.TABLES["clean-clone"](tmp_path)) == [
        ["Commit", "`0123456789ab`"], ["Data", "2026-11-22"], ["Polecenie", "`make full SIZES=XS`"],
        ["Kod wyjścia", "0"], ["**Razem [s]**", "**7,5**"]]


def test_full_tables_give_mean_and_range_for_every_scenario_and_size(tmp_path):
    tables = {name: crud.TABLES[f"full-{name}"](RESULTS) for name in ("C", "R", "U", "D", "J", "base")}
    assert {name: len(rows(table)) for name, table in tables.items()} == {"C": 18, "R": 24, "U": 18, "D": 18, "J": 18,
                                                                         "base": 45}
    assert tables["J"].splitlines()[0].count("[ms]") == 3 and tables["base"].splitlines()[0].count("[ms]") == 4
    base = rows(tables["base"])
    assert [row[0] for row in base[:3]] == ["C2\u00a0S", "C2\u00a0M", "C2\u00a0L"] and base[-1][0] == "J5\u00a0L"
    cell = next(cell for cell in json.loads((RESULTS / "qa.json").read_text())["L"]["cells"]
                if (cell["scenario"], cell["engine"], cell["config"]) == ("C2", "neo4j", "base"))
    assert next(row for row in base if row[0] == "C2\u00a0L")[4] == (
        f"{significant(cell['mean'] * 1000)} ({significant(cell['min'] * 1000)}–{significant(cell['max'] * 1000)})")
    assert base[-1][4] == "—" and crud.TABLES["full-base"](tmp_path) is None
