import pytest
from matplotlib.colors import to_hex

from bench.analysis.common import INK, LOG_NOTE, THIN
from bench.analysis.h1 import READS, engines
from bench.analysis.matrix import CM, MERINGUE, MINT, h1_chart
from bench.scenarios.catalogue import H1


def entry(kind, scenario, engine):
    return {"set": kind, "scenario": scenario, "engine": engine, "size": "L", "ratio": 0.5 if kind == READS else 2.0,
            "holds": True, "overlap": False, "plan": True if kind == READS else None, "complete": True}


def holding():
    return [entry(kind, scenario, engine) for kind, scenarios in H1.items() for scenario in sorted(scenarios)
            for engine in engines(scenario)]


def replace(cells, scenario, engine, **fields):
    position = next(i for i, cell in enumerate(cells) if (cell["scenario"], cell["engine"]) == (scenario, engine))
    cells[position] = cells[position] | fields


def labels(figure):
    return [text.get_text() for text in figure.axes[0].texts]


def shown(figure, label):
    axes = figure.axes[0]
    text = next(text for text in axes.texts if text.get_text() == label)
    point = axes.transData.transform(text.get_position())
    patch = next(patch for patch in axes.patches if patch.contains_point(point))
    return to_hex(patch.get_facecolor()), patch.get_linestyle(), text.get_color(), text.get_weight()


def test_reads_show_how_many_times_faster_and_writes_the_change_of_time():
    cells = holding()
    replace(cells, "R4", "mysql", ratio=1 / 2177.4)
    replace(cells, "R6", "mongo", ratio=1 / 3.07)
    replace(cells, "U1", "mysql", ratio=1.5788)
    replace(cells, "C3", "pg", ratio=1.0002)
    replace(cells, "C3", "neo4j", ratio=0.9991, holds=False)
    found = labels(h1_chart(cells, "L")[0])
    assert {f"2{THIN}177×", "3,07×", "+57,9%", "+0,02%", "−0,09%"} <= set(found)


def test_each_class_of_cell_has_its_fill():
    cells = holding()
    replace(cells, "C2", "pg", ratio=1.0102, overlap=True)
    replace(cells, "C4", "pg", ratio=0.995, holds=False, overlap=True)
    replace(cells, "U5", "mongo", ratio=1.159)
    figure, _ = h1_chart(cells, "L")
    assert shown(figure, "+15,9%")[:2] == (MINT, "solid")
    assert shown(figure, "≈ +1,02%")[0] == MERINGUE and shown(figure, "≈ +1,02%")[1] != "solid"
    assert shown(figure, "−0,50%") == (INK, "solid", "white", "bold")


def test_a_scenario_without_the_engine_shows_a_dash_and_the_key_names_it():
    found = labels(h1_chart(holding(), "L")[0])
    assert found.count("—") == sum(scenario.startswith("J") for scenarios in H1.values() for scenario in scenarios) + 1
    assert "scenariusz nie dotyczy Neo4j" in found


def test_the_verdict_row_follows_the_h1_verdicts():
    cells = holding()
    replace(cells, "C6", "neo4j", ratio=0.958, holds=False)
    figure, caption = h1_chart(cells, "L")
    assert [label for label in labels(figure) if label in ("obalona", "potwierdzona")] == [
        "potwierdzona", "potwierdzona", "potwierdzona", "obalona"]
    assert caption.endswith("; werdykt ogólny: obalona.")


def test_every_cell_holding_confirms_without_failing_cells_in_the_caption():
    figure, caption = h1_chart(holding(), "L")
    assert labels(figure).count("potwierdzona") == 4
    assert "bez potwierdzenia" not in caption and caption.endswith("; werdykt ogólny: potwierdzona.")


def test_the_caption_is_short_and_a_censored_base_shows_the_limit():
    cells = holding()
    replace(cells, "R5", "pg", ratio=1.0018, holds=False, plan=False, overlap=True)
    replace(cells, "J2", "mongo", ratio=None, base_censored=True, base_seconds=[600.3, None, None])
    figure, caption = h1_chart(cells, "L")
    assert caption == "Komórki H1 przy rozmiarze L i werdykt H1 dla każdego SZBD; werdykt ogólny: obalona."
    assert "BASE > 600 s" in labels(figure) and LOG_NOTE not in caption


def test_the_matrix_is_twelve_centimetres_wide_with_no_text_below_seven_points():
    figure, _ = h1_chart(holding(), "L")
    assert figure.get_figwidth() * 72 == pytest.approx(12 * CM)
    assert min(text.get_fontsize() for text in figure.axes[0].texts) >= 7


def test_a_holding_cell_needs_the_overlap_flag():
    cells = holding()
    del cells[0]["overlap"]
    with pytest.raises(KeyError):
        h1_chart(cells, "L")
