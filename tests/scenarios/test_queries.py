import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

from bench.scenarios.registry import ENGINES, load

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
TOOL = ROOT / "tools" / "check-queries"
START = "<!-- zapytania:start -->"
END = "<!-- zapytania:end -->"
LINK = re.compile(r"\[[^\]]+\]\(([^)#]+)#L(\d+)(?:-L(\d+))?\)")
ANCHOR = re.compile(r"#L(\d+)")
WORD = re.compile(r"[A-Za-z_]\w*")
NONE = "—"
SIGNIFICANT = 4


def check(*args):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True)


def table():
    section = README.read_text(encoding="utf-8").split(START)[1].split(END)[0]
    rows = [[cell.strip() for cell in line.strip("|").split(" | ")] for line in section.strip().splitlines()[2:]]
    return {row[0]: dict(zip(ENGINES, row[2:], strict=True)) for row in rows}


def ranges(cell):
    return [(path, int(start), int(end or start)) for path, start, end in LINK.findall(cell)]


def words(text):
    return {word.lower() for word in WORD.findall(text.replace("\\n", " "))}


def test_readme_table_is_current():
    found = check()
    assert found.returncode == 0, found.stderr


def test_check_rejects_a_stale_table(tmp_path):
    stale = tmp_path / "README.md"
    stale.write_text(ANCHOR.sub(lambda match: f"#L{int(match[1]) + 1}", README.read_text(encoding="utf-8"), count=1),
                     encoding="utf-8")
    found = check(stale)
    assert found.returncode == 1
    assert "nieaktualna" in found.stderr


def test_check_rejects_a_readme_without_markers(tmp_path):
    bare = tmp_path / "README.md"
    bare.write_text(README.read_text(encoding="utf-8").replace(START, ""), encoding="utf-8")
    assert check(bare).returncode == 1


def test_write_restores_a_stale_table(tmp_path):
    stale = tmp_path / "README.md"
    current = README.read_text(encoding="utf-8")
    stale.write_text(current.split(START)[0] + START + END + current.split(END)[1], encoding="utf-8")
    assert check("--write", stale).returncode == 0
    assert stale.read_text(encoding="utf-8") == current


def test_table_lists_every_scenario_and_engine():
    registry, found = load(), table()
    assert list(found) == list(registry)
    for scenario in registry.values():
        cells = found[scenario.id]
        assert tuple(engine for engine in ENGINES if cells[engine] != NONE) == scenario.engines
        assert all(ranges(cells[engine]) for engine in scenario.engines)


def test_links_hold_the_query_text_of_their_engine():
    found = table()
    for scenario in load().values():
        for engine in scenario.engines:
            text = words(scenario.impls[engine].text)
            linked = set()
            for path, start, end in ranges(found[scenario.id][engine]):
                assert (ROOT / path).is_file(), (scenario.id, engine, path)
                lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
                assert 1 <= start <= end <= len(lines), (scenario.id, engine, path, start, end)
                chunk = words("\n".join(lines[start - 1:end]))
                assert any(len(word) >= SIGNIFICANT for word in chunk & text), (scenario.id, engine, path, start, end)
                linked |= chunk
            assert text <= linked, (scenario.id, engine, sorted(text - linked))


def test_engines_share_links_only_for_a_shared_statement():
    found = table()
    for scenario in load().values():
        for first, second in combinations(scenario.engines, 2):
            same_text = scenario.impls[first].text == scenario.impls[second].text
            same_links = ranges(found[scenario.id][first]) == ranges(found[scenario.id][second])
            assert same_text == same_links, (scenario.id, first, second)
