import pytest

from bench.analysis import charts, common, scenario


def cells(values, name="R1"):
    return {(engine, size, "idx", name): runs for (engine, size), runs in values.items()}


def flat(milliseconds, engines=("pg", "mysql"), sizes=("S", "M", "L")):
    return {(engine, size): [milliseconds[engine]] * 3 for engine in engines for size in sizes}


def texts(figure):
    return [text.get_text() for axes in figure.axes for text in axes.texts]


def segments(axes):
    return [line for line in axes.lines if len(line.get_xdata()) == 2 and line.get_xdata()[0] == line.get_xdata()[1]]


def test_both_axes_are_logarithmic_even_for_a_narrow_range_and_the_caption_says_so(tmp_path):
    figure, caption = scenario.scenario_chart(cells(flat({"pg": 100, "mysql": 120})), "R1")
    axes = figure.axes[0]
    assert (axes.get_xscale(), axes.get_yscale()) == ("log", "log")
    assert caption.startswith("R1 (szczegóły zamówienia): ") and caption.endswith(f"; {common.BOTH}.")
    assert common.LOG_NOTE not in axes.get_ylabel() and common.LOG_NOTE not in axes.get_xlabel()
    charts.save(figure, tmp_path / "R1.png")
    assert (tmp_path / "R1.png").is_file()


def test_the_x_axis_places_sizes_at_their_record_counts():
    figure, _ = scenario.scenario_chart(cells(flat({"pg": 10, "mysql": 1000})), "R1")
    axes = figure.axes[0]
    assert list(axes.get_xticks()) == [500_000, 1_000_000, 10_000_000]
    assert [label.get_text() for label in axes.get_xticklabels()] == ["S · 0,5 mln", "M · 1 mln", "L · 10 mln"]


@pytest.mark.parametrize(("slowest", "fine"), [(150, True), (10000, False)])
def test_the_value_axis_uses_fine_steps_below_1_3_decades(slowest, fine):
    figure, _ = scenario.scenario_chart(cells(flat({"pg": 100, "mysql": slowest})), "R1")
    ticks = set(figure.axes[0].get_yticks())
    assert (150 in ticks) is fine
    assert ticks <= {float(f"{step * 10 ** power:.3g}") for power in range(-1, 5) for step in scenario.FINE}


def test_a_min_max_segment_is_drawn_only_when_the_spread_leaves_the_marker():
    found = {("pg", "S"): [10, 10, 10], ("pg", "M"): [5, 20, 35], ("pg", "L"): [100, 101, 102]}
    figure, _ = scenario.scenario_chart(cells(found), "R1")
    assert [list(line.get_ydata()) for line in segments(figure.axes[0])] == [[5, 35]]


def test_points_are_dodged_only_when_markers_overlap():
    apart, caption = scenario.scenario_chart(cells(flat({"pg": 1, "mysql": 1000})), "R1")
    close, dodged = scenario.scenario_chart(cells(flat({"pg": 100, "mysql": 101})), "R1")
    positions = lambda figure: {tuple(line.get_xdata()) for line in figure.axes[0].lines if line.get_marker() != "None"}
    assert positions(apart) == {(500_000, 1_000_000, 10_000_000)}
    assert len(positions(close)) == 2 and common.DODGED not in caption and common.DODGED in dodged


def test_labels_name_the_engine_its_mean_and_the_ratio_to_the_fastest_at_l():
    figure, _ = scenario.scenario_chart(cells(flat({"pg": 10, "mysql": 48, "mongo": 1234.5},
                                                    engines=("pg", "mysql", "mongo"))), "R1")
    found = texts(figure)
    assert {"PostgreSQL 10,0", "MySQL 48,0", f"MongoDB 1{common.THIN}230", "PG 10,0", "My 48,0"} <= set(found)
    assert {"×4,8", "×123"} <= set(found) and not any(text == "×1,0" for text in found)


def test_ratio_and_value_formats():
    assert [scenario.times(ratio) for ratio in (1, 1.04, 1.6, 8.99, 47.9, 123)] == ["", "×1,0", "×1,6", "×9,0", "×48",
                                                                                  "×123"]
    assert [scenario.value(milliseconds) for milliseconds in (9.684, 51.37, 914.2, 5972)] == [
        "9,68", "51,4", "914", f"5{common.THIN}970"]


def test_spread_pulls_close_labels_apart_within_bounds():
    spots = scenario.spread([50, 10, 11, 99, 100], 11.5, -2, 100)
    ordered = sorted(spots.values())
    assert all(later - earlier >= 11.5 - 0.02 for earlier, later in zip(ordered, ordered[1:]))
    assert ordered[0] >= -2 and ordered[-1] <= 100 and spots[1] < spots[2] < spots[0]


@pytest.mark.parametrize(("means", "domain"), [([11, 900], (10, 1000)), ([12, 450], (10, 500)),
                                               ([1.2, 11000], (1, 50000))])
def test_the_group_scale_snaps_to_one_two_five_and_keeps_edge_labels_off_the_decades(means, domain):
    assert scenario.snapped(means, scenario.PANEL - sum(scenario.PANEL_PAD[:2])) == domain


def test_the_group_chart_shares_both_axes_and_carries_one_unit_label(tmp_path):
    found = {**cells(flat({"pg": 10, "mysql": 12}), "R1"), **cells(flat({"pg": 900, "neo4j": 2000},
                                                                        engines=("pg", "neo4j")), "R2"),
             **cells(flat({"pg": 5, "mysql": 6}), "C1")}
    figure, caption = scenario.group_chart(found, "R")
    assert len(figure.axes) == 2
    assert len({axes.get_ylim() for axes in figure.axes}) == 1 and len({axes.get_xlim() for axes in figure.axes}) == 1
    assert [bool(axes.get_ylabel()) for axes in figure.axes] == [True, False]
    assert caption.startswith("Scenariusze R1–R2 (odczyt): ") and common.DODGED in caption
    labels = [label.get_text() for label in figure.axes[0].get_yticklabels() if label.get_text()]
    assert labels == ["2", "10", "100", "1" + common.THIN + "000", "5" + common.THIN + "000"]
    legend = [text.get_text() for text in figure.texts if "(" in text.get_text() and ")" in text.get_text()]
    assert legend == ["PostgreSQL (PG)", "MySQL (My)", "Neo4j (N4j)"]
    charts.save(figure, tmp_path / "group-R.png")
    assert (tmp_path / "group-R.png").is_file()
