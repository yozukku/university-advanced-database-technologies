import json
import shutil
from pathlib import Path

from bench.report.claims import claims

RESULTS = Path("results")


def test_claims_hold_for_results():
    assert claims(RESULTS) == []


def test_claims_report_a_changed_winner(tmp_path):
    shutil.copy(RESULTS / "h1.json", tmp_path / "h1.json")
    shutil.copy(RESULTS / "explain_summary.csv", tmp_path / "explain_summary.csv")
    shutil.copy(RESULTS / "env.json", tmp_path / "env.json")
    qa = json.loads((RESULTS / "qa.json").read_text())
    for cell in qa["L"]["cells"]:
        if cell["scenario"] == "R8" and cell["engine"] == "mongo":
            cell["mean"] *= 100
    (tmp_path / "qa.json").write_text(json.dumps(qa))
    assert claims(tmp_path) == ["stwierdzenie nieaktualne wobec wyników: rozdz. 6, 11: R8 — MongoDB najszybszy",
                                "stwierdzenie nieaktualne wobec wyników: slajdy: PostgreSQL najszybszy w 20 z 26 "
                                "scenariuszy podstawowych"]


def test_claims_without_results(tmp_path):
    assert claims(tmp_path) == [f"{tmp_path}: brak qa.json, nie można sprawdzić stwierdzeń sprawozdania"]
