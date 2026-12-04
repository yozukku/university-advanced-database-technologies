import csv
import math
from pathlib import Path

from bench.report.compact import cells
from bench.report.dataset import ENGINES
from bench.report.indexes import read

CORE = "CRUD"
STEADY = ("C1", "C2", "C3", "C4", "C5", "R1", "R2", "R4", "U1", "U2", "U4", "U5", "D1", "D2")
GROWING = ("R5", "R6", "R7", "C6", "U3", "U6", "D3", "D5")
ACCESS = ("R4", "R5", "R6", "R7", "J2", "J4")
WRITES = ("C2", "C3", "C4", "C6", "J1", "U1", "U5")
INSERTS = ("C2", "C3", "C4", "C6", "J1")
FAILING_H1 = {("R5", "pg"), ("C4", "pg"), ("C3", "neo4j"), ("C6", "neo4j")}


class Results:
    def __init__(self, results):
        self.found = cells(results, "L")
        self.small = cells(results, "S")
        self.sizes = {size: cells(results, size) for size in ("S", "M", "L")}
        self.env = read(results, "env.json") or {}
        self.h1 = read(results, "h1.json") or {}
        self.ranges = {(cell["scenario"], cell["engine"], cell["config"]): (cell["min"], cell["max"])
                       for cell in (read(results, "qa.json") or {}).get("L", {}).get("cells", [])
                       if cell["state"] == "complete"}
        self.plans = {}
        path = Path(results) / "explain_summary.csv"
        if path.is_file():
            with path.open(newline="", encoding="utf-8") as source:
                self.plans = {(row["size"], row["scenario"], row["engine"], row["config"]): row
                              for row in csv.DictReader(source)}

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

    def uses(self, scenario, engine, index, size="L"):
        return index in self.plans[size, scenario, engine, "idx"]["index"]

    def added(self, scenario, engine):
        names = self.plans["L", scenario, engine, "idx"]["index"].split(";")
        return any(name.strip().startswith(("ix", "jx")) for name in names)

    def spread(self, scenario):
        found = self.times(scenario).values()
        return max(found) / min(found)

    def growth(self, scenario):
        return [self.found[scenario, engine, "idx"] / self.small[scenario, engine, "idx"] for engine in ENGINES]

    def multiple(self, engine):
        names = {key[0] for key in self.found if key[0][0] in CORE}
        return math.exp(sum(math.log(self.times(scenario)[engine] / min(self.times(scenario).values()))
                            for scenario in names) / len(names))

    def overlap(self, scenario, engine):
        (base_low, base_high), (idx_low, idx_high) = (self.ranges[scenario, engine, "base"],
                                                      self.ranges[scenario, engine, "idx"])
        return base_low <= idx_high and idx_low <= base_high

    def order(self, scenario, size):
        found = {engine: self.sizes[size][scenario, engine, "idx"] for engine in ENGINES}
        return sorted(found, key=found.get)

    def pairs(self, scenarios):
        return [(scenario, engine) for scenario in scenarios for engine in ENGINES
                if (scenario, engine, "base") in self.found and (scenario, engine, "idx") in self.found]


CLAIMS = [
    ("rozdz. 6, 11: PostgreSQL wygrywa najwięcej scenariuszy podstawowych",
     lambda r: max(ENGINES, key=lambda engine: len(r.won(engine))) == "pg"),
    ("rozdz. 6, 11: PostgreSQL wygrywa większość scenariuszy podstawowych",
     lambda r: len(r.won("pg")) * 2 > len({key[0] for key in r.found if key[0][0] in CORE})),
    ("rozdz. 6, 11: PostgreSQL ma najmniejszą średnią krotność czasu względem najszybszego",
     lambda r: min(ENGINES, key=r.multiple) == "pg"),
    ("rozdz. 6: R3 ma największą rozpiętość czasów wśród odczytów",
     lambda r: max((key[0] for key in r.found if key[0][0] == "R"), key=r.spread) == "R3"),
    ("rozdz. 6: scenariusze stałej liczby operacji rosną od S do L najwyżej 3 razy",
     lambda r: all(max(r.growth(scenario)) < 3 for scenario in STEADY)),
    ("rozdz. 6: odczyty okien czasu i zapisy zbiorowe rosną od S do L ponad 3,5 raza",
     lambda r: all(min(r.growth(scenario)) > 3.5 for scenario in GROWING)),
    ("rozdz. 6: D2 — MongoDB wolniejszy od PostgreSQL", lambda r: r.times("D2")["mongo"] > r.times("D2")["pg"]),
    ("rozdz. 11: D3 — MongoDB wolniejszy od PostgreSQL", lambda r: r.times("D3")["mongo"] > r.times("D3")["pg"]),
    ("rozdz. 6, 11: Neo4j nie wygrywa żadnego scenariusza podstawowego", lambda r: not r.won("neo4j")),
    ("rozdz. 6: R3 — PostgreSQL najszybszy, co najmniej 5 razy przed drugim SZBD",
     lambda r: r.fastest("R3") == "pg" and r.gap("R3") >= 5),
    ("rozdz. 6, 11: R8 — MongoDB najszybszy", lambda r: r.fastest("R8") == "mongo"),
    ("rozdz. 6, 11: D5 — MongoDB najszybszy", lambda r: r.fastest("D5") == "mongo"),
    ("rozdz. 6: D4 — MongoDB najwolniejszy", lambda r: r.slowest("D4") == "mongo"),
    ("rozdz. 6: C2 — MongoDB wolniejszy od PostgreSQL", lambda r: r.times("C2")["mongo"] > r.times("C2")["pg"]),
    ("rozdz. 6, 11: MySQL najszybszy dokładnie w U1 i U6, a w U5 wolniejszy od PostgreSQL o mniej niż 5%",
     lambda r: r.won("mysql", "U") == {"U1", "U6"} and r.fastest("U5") == "pg"
     and r.times("U5")["mysql"] / r.times("U5")["pg"] < 1.05),
    ("rozdz. 6, 11: MongoDB najszybszy dokładnie w U3 i U4", lambda r: r.won("mongo", "U") == {"U3", "U4"}),
    ("rozdz. 6: U6 — PostgreSQL najwolniejszy", lambda r: r.slowest("U6") == "pg"),
    ("rozdz. 11: PostgreSQL najszybszy w R1, R2, R3 i R4", lambda r: {"R1", "R2", "R3", "R4"} <= r.won("pg", "R")),
    ("rozdz. 7: R4–R7 szybsze w IDX we wszystkich SZBD poza R5 w PostgreSQL",
     lambda r: all((r.ratio(scenario, engine) < 1) != ((scenario, engine) == ("R5", "pg"))
                   for scenario in ("R4", "R5", "R6", "R7") for engine in ENGINES)),
    ("rozdz. 7, 11: R4 zyskuje w IDX więcej niż R5–R7 w każdym SZBD",
     lambda r: all(r.ratio("R4", engine) < min(r.ratio(scenario, engine) for scenario in ("R5", "R6", "R7"))
                   for engine in ENGINES)),
    ("rozdz. 7: R5 — plan IDX PostgreSQL przy L nie używa IX2, a przy S używa", lambda r: not r.uses("R5", "pg", "ix2")
     and r.uses("R5", "pg", "ix2", "S")),
    ("rozdz. 7: w IDX każdy plan R4–R7, J2 i J4 używa dodanego indeksu poza R5 w PostgreSQL",
     lambda r: all(r.added(scenario, engine) != ((scenario, engine) == ("R5", "pg"))
                   for scenario in ACCESS for engine in ENGINES if ("L", scenario, engine, "idx") in r.plans)),
    ("rozdz. 7: U3 — plan IDX PostgreSQL, MySQL i Neo4j nie używa IX2",
     lambda r: not any(r.uses("U3", engine, "ix2") for engine in ("pg", "mysql", "neo4j"))),
    ("rozdz. 7, 9: C3 i C4 — średnie BASE i IDX różnią się o mniej niż 10%",
     lambda r: all(abs(r.ratio(scenario, engine) - 1) < 0.1 for scenario, engine in r.pairs(("C3", "C4")))),
    ("rozdz. 7: U1 — największy iloraz IDX / BASE ma MySQL",
     lambda r: max(ENGINES, key=lambda engine: r.ratio("U1", engine)) == "mysql"),
    ("rozdz. 7, 9: R4 i J2 w IDX ponad dziesięciokrotnie szybsze w każdym SZBD",
     lambda r: all(r.ratio(scenario, engine) < 0.1 for scenario in ("R4", "J2") for engine in ENGINES
                   if (scenario, engine, "base") in r.found)),
    ("rozdz. 8, 11: J2 ma najmniejszy iloraz IDX / BASE w projekcie",
     lambda r: min(r.pairs({key[0] for key in r.found}), key=lambda pair: r.ratio(*pair))[0] == "J2"),
    ("rozdz. 8: J4 zyskuje mniej niż J2 w każdym SZBD",
     lambda r: all(r.ratio("J4", engine) > r.ratio("J2", engine) for engine in ("pg", "mysql", "mongo"))),
    ("rozdz. 11: J1 w MySQL ma największy iloraz IDX / BASE wśród wstawień",
     lambda r: max(r.pairs(INSERTS), key=lambda pair: r.ratio(*pair)) == ("J1", "mysql")),
    ("rozdz. 9: dwa największe ilorazy zapisów to U1 i J1 w MySQL, w tej kolejności",
     lambda r: sorted(r.pairs(WRITES), key=lambda pair: r.ratio(*pair))[-2:] == [("J1", "mysql"), ("U1", "mysql")]),
    ("rozdz. 9: U1 i U5 w PostgreSQL spowalniają najwyżej o 10%",
     lambda r: 1 < r.ratio("U1", "pg") < 1.1 and 1 < r.ratio("U5", "pg") < 1.1),
    ("rozdz. 9: ilorazy odczytów H1-S poza R5 w PostgreSQL leżą poniżej 1",
     lambda r: all((r.ratio(*pair) < 1) != (pair == ("R5", "pg")) for pair in r.pairs(ACCESS))),
    ("rozdz. 9: ilorazy wstawień C2–C6 leżą między 0,95 a 1,11",
     lambda r: all(0.95 <= r.ratio(*pair) <= 1.11 for pair in r.pairs(("C2", "C3", "C4", "C6")))),
    ("rozdz. 9: we wszystkich zapisach bez potwierdzenia H1 zakresy min–max BASE i IDX się nakładają",
     lambda r: all(r.overlap(*pair) for pair in r.failing() if pair != ("R5", "pg"))),
    ("rozdz. 9: C3 w MySQL i C4 w MongoDB w rozrzucie przebiegów, C4 w MySQL poza nim",
     lambda r: r.overlap("C3", "mysql") and r.overlap("C4", "mongo") and not r.overlap("C4", "mysql")
     and r.ratio("C4", "mysql") > 1),
    ("rozdz. 9, 11: w większości komórek C3 i C4 zakresy min–max BASE i IDX się nakładają",
     lambda r: sum(r.overlap(*pair) for pair in r.pairs(("C3", "C4"))) * 2 > len(r.pairs(("C3", "C4")))),
    ("rozdz. 9: C3 i C6 w Neo4j — zakresy min–max BASE i IDX się nakładają",
     lambda r: r.overlap("C3", "neo4j") and r.overlap("C6", "neo4j")),
    ("rozdz. 8: J2 — iloraz IDX / BASE poniżej 0,01 w każdym SZBD",
     lambda r: all(r.ratio("J2", engine) < 0.01 for engine in ("pg", "mysql", "mongo"))),
    ("rozdz. 7: U1 i U5 wolniejsze w IDX we wszystkich SZBD",
     lambda r: all(r.ratio(scenario, engine) > 1 for scenario in ("U1", "U5") for engine in ENGINES)),
    ("rozdz. 7, 9: U1 w MySQL — iloraz IDX / BASE powyżej 1,3", lambda r: r.ratio("U1", "mysql") > 1.3),
    ("rozdz. 7: U3 — IDX wolniejszy w PostgreSQL, MySQL i Neo4j",
     lambda r: all(r.ratio("U3", engine) > 1 for engine in ("pg", "mysql", "neo4j"))),
    ("rozdz. 8: PostgreSQL najszybszy w J2, J3 i J6, MongoDB w J1, J4 i J5",
     lambda r: r.won("pg", "J") == {"J2", "J3", "J6"} and r.won("mongo", "J") == {"J1", "J4", "J5"}),
    ("rozdz. 9, 11: komórki bez potwierdzenia H1 to R5 i C4 w PostgreSQL oraz C3 i C6 w Neo4j",
     lambda r: r.failing() == FAILING_H1),
    ("slajdy: PostgreSQL najszybszy w 20 z 26 scenariuszy podstawowych", lambda r: len(r.won("pg")) == 20
     and len({key[0] for key in r.found if key[0][0] in CORE}) == 26),
    ("slajdy: R4 od 30 do 727 razy szybciej, J2 od 757 do 2177 razy",
     lambda r: [round(1 / r.ratio("R4", engine)) for engine in ("neo4j", "mongo")] == [30, 727]
     and min(r.ratio("R4", engine) for engine in ENGINES) == r.ratio("R4", "mongo")
     and max(r.ratio("R4", engine) for engine in ENGINES) == r.ratio("R4", "neo4j")
     and [round(1 / r.ratio("J2", engine)) for engine in ("pg", "mysql")] == [757, 2177]
     and r.ratio("J2", "pg") == max(r.ratio("J2", engine) for engine in ("pg", "mysql", "mongo"))
     and r.ratio("J2", "mysql") == min(r.ratio("J2", engine) for engine in ("pg", "mysql", "mongo"))),
    ("slajdy: J1 wolniej o 18% w PostgreSQL i o 51% w MySQL, w MongoDB w rozrzucie; U1 w MySQL o 58%",
     lambda r: [round((r.ratio("J1", engine) - 1) * 100) for engine in ("pg", "mysql")] == [18, 51]
     and r.overlap("J1", "mongo") and round((r.ratio("U1", "mysql") - 1) * 100) == 58),
    ("slajdy: H1 nie potwierdzają 4 z 49 komórek L",
     lambda r: len(r.failing()) == 4 and sum(cell["size"] == "L" for cell in r.h1.get("cells", [])) == 49),
    ("rozdz. 5, M4: odtworzenie migawki to pełna kopia, bez reflinku",
     lambda r: bool(r.env) and not any(entry["reflink"] for entry in r.env.values())),
    ("rozdz. M6: w C3, C4, U2 i D2 kolejność SZBD taka sama przy S, M i L, PostgreSQL pierwszy, MySQL drugi",
     lambda r: all(r.order(scenario, "S") == r.order(scenario, "M") == r.order(scenario, "L")
                   and r.order(scenario, "L")[:2] == ["pg", "mysql"] for scenario in ("C3", "C4", "U2", "D2"))),
    ("rozdz. M11: hipotezę formalnie, z ilorazem 1,00–1,02, potwierdzają C2 w PostgreSQL i Neo4j, C3 w PostgreSQL i MySQL "
     "oraz C4 w MongoDB i Neo4j",
     lambda r: {pair for pair in r.pairs(WRITES) if 1 <= r.ratio(*pair) <= 1.02}
     == {("C2", "pg"), ("C2", "neo4j"), ("C3", "pg"), ("C3", "mysql"), ("C4", "mongo"), ("C4", "neo4j")}),
    ("rozdz. 9: poza R5 w PostgreSQL komórki bez potwierdzenia H1 mają iloraz między 0,95 a 1",
     lambda r: all(0.95 <= r.ratio(scenario, engine) <= 1 for scenario, engine in r.failing()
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
