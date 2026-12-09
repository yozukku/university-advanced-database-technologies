import json

import pytest
from matplotlib.figure import Figure

from bench.analysis import charts, common, strip


def line(engine, run, milliseconds, scenario="R4", size="S"):
    return {"engine": engine, "size": size, "config": "idx", "scenario": scenario, "run": run, "status": "ok",
            "qhash": "q", "state_id": "s", "nanoseconds": int(milliseconds * 1e6)}


def luminance(colour):
    channels = [int(colour[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first, second):
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def frames(figure):
    found = [patch for patch in figure.axes[0].patches if not patch.get_fill()]
    return ([patch for patch in found if patch.get_linestyle() == "solid"],
            [patch for patch in found if patch.get_linestyle() != "solid"])


CELLS = {("pg", "S", "idx", "C1"): [10, 10, 10], ("mysql", "S", "idx", "C1"): [10.4, 10.4, 10.4],
         ("pg", "S", "idx", "R1"): [10, 11, 12], ("mysql", "S", "idx", "R1"): [11.5, 13, 14],
         ("mongo", "S", "idx", "R1"): [300, 300, 300], ("neo4j", "S", "idx", "R1"): [92.4, 92.4, 92.4],
         ("pg", "S", "idx", "J1"): [1, 1, 1], ("pg", "S", "base", "R1"): [5, 5, 5], ("pg", "L", "idx", "R1"): [1, 1, 1]}


def test_a_tie_needs_overlapping_min_max_ranges_and_a_five_percent_gap_alone_is_no_tie():
    scenarios, engines, marks = strip.standings(CELLS, "S")
    assert scenarios == ["C1", "R1"] and engines == ["pg", "mysql", "mongo", "neo4j"]
    assert marks["C1", "pg"] == (1, True, False)
    assert marks["C1", "mysql"][1:] == (False, False) and marks["C1", "mysql"][0] == pytest.approx(1.04)
    assert [marks["R1", engine][1:] for engine in engines] == [(True, True), (False, True), (False, False),
                                                               (False, False)]
    assert marks["R1", "neo4j"][0] == pytest.approx(8.4)


@pytest.mark.parametrize(("ratio", "text", "index"), [
    (1, "1,0", 0), (1.04, "1,0", 0), (1.96, "2,0", 1), (9.94, "9,9", 2), (9.96, "10", 3), (19.6, "20", 4),
    (49.4, "49", 4), (49.6, "50", 5), (1234, f"1{common.THIN}234", 5)])
def test_the_text_and_the_step_follow_the_rounded_ratio(ratio, text, index):
    assert strip.shown(ratio) == text
    assert strip.step(ratio) == index


def test_every_step_darkens_and_its_text_has_a_contrast_of_at_least_4_5():
    assert len(strip.FILLS) == len(strip.SPANS) == len(strip.BOUNDS) + 1
    shades = [luminance(fill) for fill in strip.FILLS]
    assert shades == sorted(shades, reverse=True) and len(set(shades)) == len(shades)
    assert all(contrast(fill, strip.ink(index)) >= 4.5 for index, fill in enumerate(strip.FILLS))


def test_the_strip_is_16_by_4_cm_with_text_of_at_least_7_5_pt_and_frames_for_the_leader_and_the_tie():
    figure, caption = strip.heat_map(CELLS, "S")
    assert isinstance(figure, Figure)
    width, height = figure.get_size_inches() * 2.54
    assert width == pytest.approx(16) and height == pytest.approx(3.97, abs=0.01)
    texts = [*figure.axes[0].texts, figure.axes[0].yaxis.label]
    assert min(text.get_fontsize() for text in texts) >= 7.5
    assert {"C1", "R1", "Tworzenie (C)", "Odczyt (R)", "PostgreSQL", "Neo4j", "1,0", "8,4"} <= {
        text.get_text() for text in texts}
    solid, dashed = frames(figure)
    assert (len(solid), len(dashed)) == (1 + 1, 2 + 1)
    assert common.LOG_NOTE not in caption and caption.startswith("Średni czas scenariuszy CRUD")
    assert "rozmiarze S" in caption and "remis: zakresy min–max" in caption


def test_charts_write_saves_the_strip_as_the_heat_map_of_each_size(tmp_path):
    lines = [line("pg", run, 10) for run in (1, 2, 3)] + [line("pg", run, 20, size="L") for run in (1, 2, 3)]
    (tmp_path / "runs.jsonl").write_text("".join(json.dumps(item) + "\n" for item in lines))
    captions = charts.write(tmp_path)
    assert sorted(name for name in captions if name.startswith("heatmap")) == ["heatmap-L", "heatmap-S"]
    assert (tmp_path / "charts" / "heatmap-S.png").is_file() and (tmp_path / "charts" / "heatmap-L.png").is_file()
    assert common.LOG_NOTE not in captions["heatmap-L"]
