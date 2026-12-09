from math import log10

import pytest
from matplotlib.colors import to_hex

from bench.analysis import charts, common, pairs


def cell(engine, size, config, *times, scenario="R4"):
    return {(engine, size, config, scenario): list(times)}


def bars(figure):
    return [(patch.get_x(), patch.get_x() + patch.get_width(), to_hex(patch.get_facecolor()))
            for patch in figure.axes[0].patches]


def texts(figure):
    return [text.get_text() for text in figure.axes[0].texts]


CELLS = (cell("pg", "S", "base", 100, 100, 100) | cell("pg", "S", "idx", 9, 10, 11)
         | cell("pg", "L", "base", 1000, 1000, 1000) | cell("pg", "L", "idx", 10, 10, 10)
         | cell("mysql", "S", "base", 100, 110, 120) | cell("mysql", "S", "idx", 105, 115, 125))


def test_a_bar_runs_from_one_to_the_ratio_and_is_hollow_when_the_ranges_overlap():
    figure, _ = pairs.pair_chart(CELLS, "R4")
    assert bars(figure) == [(1, pytest.approx(0.1), common.COLOURS["pg"]), (1, pytest.approx(0.01), common.COLOURS["pg"]),
                            (1, pytest.approx(115 / 110), "#ffffff")]
    assert to_hex(figure.axes[0].patches[2].get_edgecolor()) == common.COLOURS["mysql"]


def test_the_whisker_spans_the_ratio_of_the_extreme_runs():
    figure, _ = pairs.pair_chart(CELLS, "R4")
    segments = figure.axes[0].collections[0].get_segments()
    assert [(segment[0][0], segment[1][0]) for segment in segments] == [
        (pytest.approx(0.09), pytest.approx(0.11)), (pytest.approx(0.01), pytest.approx(0.01)),
        (pytest.approx(105 / 120), pytest.approx(125 / 100))]


def test_the_columns_show_the_ratio_and_the_means_in_the_report_format():
    figure, _ = pairs.pair_chart(CELLS, "R4")
    assert texts(figure)[:12] == ["0,100", "100", "→", "10,0", "0,0100", "1\u00a0000", "→", "10,0",
                                  "(1,05)", "110", "→", "115"]
    assert texts(figure)[12:16] == ["iloraz", "BASE", "→", "IDX [ms]"]
    assert [text.get_style() for text in figure.axes[0].texts[:12:4]] == ["normal", "normal", "italic"]


def test_rows_name_the_engine_once_and_leave_a_gap_between_engines():
    figure, _ = pairs.pair_chart(CELLS, "R4")
    axes = figure.axes[0]
    assert [label.get_text() for label in axes.get_yticklabels()] == ["PostgreSQL S", "L", "MySQL S"]
    assert list(axes.get_yticks()) == [1, 2, 4]


@pytest.mark.parametrize(("found", "note"), [
    (CELLS, "wąs: zakres ilorazu z min–max 3 przebiegów; pusty słupek, (…): zakresy BASE i IDX się nakładają"),
    ({key: times for key, times in CELLS.items() if key[0] == "pg"}, "wąs: zakres ilorazu z min–max 3 przebiegów")])
def test_the_note_names_the_whisker_alike_and_explains_hollow_bars_only_when_one_is_drawn(found, note):
    figure, _ = pairs.pair_chart(found, "R4")
    assert [text.get_text() for text in figure.texts] == [note]


def test_a_size_without_both_configurations_has_no_row():
    found = CELLS | cell("pg", "M", "base", 50, 50, 50) | cell("mongo", "S", "idx", 5, 5, 5)
    figure, _ = pairs.pair_chart(found, "R4")
    assert len(bars(figure)) == 3
    assert [label.get_text() for label in figure.axes[0].get_yticklabels()] == ["PostgreSQL S", "L", "MySQL S"]


def test_the_value_axis_is_logarithmic_with_a_unit_and_covers_every_whisker():
    figure, caption = pairs.pair_chart(CELLS, "R4")
    axes = figure.axes[0]
    low, high = axes.get_xlim()
    assert axes.get_xscale() == "log" and charts.UNIT.search(axes.get_xlabel())
    assert common.LOG_NOTE in axes.get_xlabel() and common.LOG_NOTE in caption
    assert caption.startswith("R4 (przesyłki do odbioru według telefonu): ")
    assert low <= 0.01 and high >= 1.25 and low < 1 < high
    assert figure.get_figwidth() == pytest.approx(12 / 2.54)


def test_the_caption_repeats_the_formula_of_the_chapters():
    _, caption = pairs.pair_chart(CELLS, "R4")
    assert caption == ("R4 (przesyłki do odbioru według telefonu): iloraz IDX / BASE dla S, M i L (słupek), "
                       f"obok iloraz i średnie czasy BASE → IDX [ms]; {common.LOG_NOTE}.")


@pytest.mark.parametrize(("low", "high"), [(0.0008, 12), (0.9, 1.12), (0.28, 1.3), (0.97, 2.1), (0.00004, 1.5)])
def test_ticks_include_one_and_keep_their_distance(low, high):
    decade = pairs.PLOT / log10(high / low)
    values = pairs.ticks(low, high, decade)
    assert 1 in values
    assert all(log10(b / a) * decade >= pairs.GAP for a, b in zip(values, values[1:]))


def test_ticks_use_linear_steps_near_one_and_decades_over_a_wide_range():
    assert pairs.ticks(0.0008, 12, pairs.PLOT / log10(12 / 0.0008)) == [0.001, 0.01, 0.1, 1, 10]
    assert pairs.ticks(0.92, 1.12, pairs.PLOT / log10(1.12 / 0.92)) == [0.95, 1, 1.05, 1.1]
