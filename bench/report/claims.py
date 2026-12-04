import csv
from pathlib import Path

from bench.report.compact import cells
from bench.report.dataset import ENGINES
from bench.report.indexes import read

CORE = "CRUD"
FAILING_H1 = {("R5", "pg"), ("C3", "mysql"), ("C3", "neo4j"), ("C4", "pg"), ("C4", "mysql"), ("C4", "mongo"),
              ("C6", "neo4j")}


class Results:
    def __init__(self, results):
        self.found = cells(results, "L")
        self.h1 = read(results, "h1.json") or {}
        self.plans = {}
        path = Path(results) / "explain_summary.csv"
        if path.is_file():
            with path.open(newline="", encoding="utf-8") as source:
                self.plans = {(row["scenario"], row["engine"], row["config"]): row for row in csv.DictReader(source)
                              if row["size"] == "L"}

    def times(self, scenario, config="idx"):
        return {engine: self.found[scenario, engine, config] for engine in ENGINES
                if (scenario, engine, config) in self.found}

    def fastest(self, scenario):
        found = self.times(scenario)
        return min(found, key=found.get)

    def slowest(self, scenario):
        found = self.times(scenario)
        return max(found, key=found.get)

    def ratio(self, scenario, engine):
        return self.found[scenario, engine, "idx"] / self.found[scenario, engine, "base"]

    def won(self, engine, operations=CORE):
        names = {key[0] for key in self.found if key[0][0] in operations}
        return {scenario for scenario in names if self.fastest(scenario) == engine}

    def gap(self, scenario):
        first, second = sorted(self.times(scenario).values())[:2]
        return second / first

    def failing(self):
        return {(cell["scenario"], cell["engine"]) for cell in self.h1.get("cells", [])
                if cell["size"] == "L" and not cell["holds"]}

    def uses(self, scenario, engine, index):
        return index in self.plans[scenario, engine, "idx"]["index"]


CLAIMS = [
    ("rozdz. 6, 11: PostgreSQL wygrywa najwięcej scenariuszy podstawowych",
     lambda r: max(ENGINES, key=lambda engine: len(r.won(engine))) == "pg"),
    ("rozdz. 6, 11: Neo4j nie wygrywa żadnego scenariusza podstawowego", lambda r: not r.won("neo4j")),
    ("rozdz. 6: R3 — PostgreSQL najszybszy, co najmniej 5 razy przed drugim SZBD",
     lambda r: r.fastest("R3") == "pg" and r.gap("R3") >= 5),
    ("rozdz. 6, 11: R8 — MongoDB najszybszy", lambda r: r.fastest("R8") == "mongo"),
    ("rozdz. 6, 11: D5 — MongoDB najszybszy", lambda r: r.fastest("D5") == "mongo"),
    ("rozdz. 6: D4 — MongoDB najwolniejszy", lambda r: r.slowest("D4") == "mongo"),
    ("rozdz. 6: C2 — MongoDB wolniejszy od PostgreSQL", lambda r: r.times("C2")["mongo"] > r.times("C2")["pg"]),
    ("rozdz. 6, 11: MySQL najszybszy dokładnie w U1, U5 i U6", lambda r: r.won("mysql", "U") == {"U1", "U5", "U6"}),
    ("rozdz. 6, 11: MongoDB najszybszy dokładnie w U3 i U4", lambda r: r.won("mongo", "U") == {"U3", "U4"}),
    ("rozdz. 6: U6 — PostgreSQL najwolniejszy", lambda r: r.slowest("U6") == "pg"),
    ("rozdz. 11: PostgreSQL najszybszy w R1, R2, R3 i R4", lambda r: {"R1", "R2", "R3", "R4"} <= r.won("pg", "R")),
    ("rozdz. 7: R4–R7 szybsze w IDX we wszystkich SZBD poza R5 w PostgreSQL",
     lambda r: all((r.ratio(scenario, engine) < 1) != ((scenario, engine) == ("R5", "pg"))
                   for scenario in ("R4", "R5", "R6", "R7") for engine in ENGINES)),
    ("rozdz. 7: R5 — plan IDX PostgreSQL przy L nie używa IX2", lambda r: not r.uses("R5", "pg", "ix2")),
    ("rozdz. 7, 9: R4 i J2 w IDX ponad dziesięciokrotnie szybsze w każdym SZBD",
     lambda r: all(r.ratio(scenario, engine) < 0.1 for scenario in ("R4", "J2") for engine in ENGINES
                   if (scenario, engine, "base") in r.found)),
    ("rozdz. 8: J2 — iloraz IDX / BASE poniżej 0,01 w każdym SZBD",
     lambda r: all(r.ratio("J2", engine) < 0.01 for engine in ("pg", "mysql", "mongo"))),
    ("rozdz. 7: U1 i U5 wolniejsze w IDX we wszystkich SZBD",
     lambda r: all(r.ratio(scenario, engine) > 1 for scenario in ("U1", "U5") for engine in ENGINES)),
    ("rozdz. 7, 9: U1 w MySQL — iloraz IDX / BASE powyżej 1,3", lambda r: r.ratio("U1", "mysql") > 1.3),
    ("rozdz. 7: U3 — IDX wolniejszy w PostgreSQL, MySQL i Neo4j",
     lambda r: all(r.ratio("U3", engine) > 1 for engine in ("pg", "mysql", "neo4j"))),
    ("rozdz. 8: PostgreSQL najszybszy w J2, J3 i J6, MongoDB w J1, J4 i J5",
     lambda r: r.won("pg", "J") == {"J2", "J3", "J6"} and r.won("mongo", "J") == {"J1", "J4", "J5"}),
    ("rozdz. 9: komórki bez potwierdzenia H1 to R5 PostgreSQL, C3 MySQL i Neo4j, C4 PostgreSQL, MySQL i MongoDB, "
     "C6 Neo4j", lambda r: r.failing() == FAILING_H1),
    ("rozdz. 9: poza R5 w PostgreSQL komórki bez potwierdzenia H1 mają iloraz między 0,9 a 1",
     lambda r: all(0.9 <= r.ratio(scenario, engine) <= 1 for scenario, engine in r.failing()
                   if (scenario, engine) != ("R5", "pg"))),
]


def claims(results):
    found = Results(results)
    if not found.found:
        return [f"{results}: brak qa.json, nie można sprawdzić stwierdzeń sprawozdania"]
    problems = []
    for label, holds in CLAIMS:
        try:
            ok = holds(found)
        except (KeyError, ValueError, ZeroDivisionError) as error:
            ok, label = False, f"{label} (brak danych: {error})"
        if not ok:
            problems.append(f"stwierdzenie nieaktualne wobec wyników: {label}")
    return problems
