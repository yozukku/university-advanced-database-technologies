import csv
import math
from pathlib import Path

from bench.report.compact import cells
from bench.report.dataset import ENGINES, loads
from bench.report.indexes import read

CORE = "CRUD"
STEADY = ("C1", "C2", "C3", "C4", "C5", "R1", "R2", "R4", "U1", "U2", "U4", "U5", "D1", "D2")
GROWING = ("R5", "R6", "R7", "C6", "U3", "U6", "D3", "D5")
ACCESS = ("R4", "R5", "R6", "R7", "J2", "J4")
WRITES = ("C2", "C3", "C4", "C6", "J1", "U1", "U5")
INSERTS = ("C2", "C3", "C4", "C6", "J1")
FAILING_H1 = {("R5", "pg"), ("C4", "pg"), ("C3", "neo4j"), ("C6", "neo4j")}
SIZES = ("S", "M", "L")
MASS = ("C6", "U3", "U6", "D3", "D5")
UNEVEN = ("R3", "D4", "D6")
PG_EVERYWHERE = ("C1", "C2", "C4", "C5", "C6", "R2", "R4", "R5", "R6", "R7", "U2", "U5", "D1", "D2", "D4", "D6")
NEO4J_SLOWEST = ("C6", "R2", "R4", "R5", "R6", "R7")


class Results:
    def __init__(self, results):
        self.found = cells(results, "L")
        self.small = cells(results, "S")
        self.sizes = {size: cells(results, size) for size in ("S", "M", "L")}
        self.env = read(results, "env.json") or {}
        self.h1 = read(results, "h1.json") or {}
        self.qa = read(results, "qa.json") or {}
        self.bounds = {size: {(cell["scenario"], cell["engine"], cell["config"]): (cell["min"], cell["max"])
                              for cell in self.qa.get(size, {}).get("cells", []) if cell["state"] == "complete"}
                       for size in SIZES}
        self.ranges = self.bounds["L"]
        self.loads = {size: data["engines"] for size, data in loads(results).items()}
        self.relations = {size: data["canonical"].get("relations", {}) for size, data in loads(results).items()}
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

    def uncertain(self):
        return {(cell["scenario"], cell["engine"]) for cell in self.h1.get("cells", [])
                if cell["size"] == "L" and cell["holds"] and cell.get("overlap")}

    def order(self, scenario, size):
        found = {engine: self.sizes[size][scenario, engine, "idx"] for engine in ENGINES}
        return sorted(found, key=found.get)

    def winner(self, scenario, size):
        found = {engine: self.sizes[size][scenario, engine, "idx"] for engine in ENGINES
                 if (scenario, engine, "idx") in self.sizes[size]}
        return min(found, key=found.get)

    def changed(self):
        names = {key[0] for key in self.found if key[0][0] in CORE}
        return {scenario for scenario in names if len({self.winner(scenario, size) for size in SIZES}) > 1}

    def multiple_at(self, engine, size):
        names = {key[0] for key in self.sizes[size] if key[0][0] in CORE}
        times = {scenario: {other: self.sizes[size][scenario, other, "idx"] for other in ENGINES} for scenario in names}
        return math.exp(sum(math.log(found[engine] / min(found.values())) for found in times.values()) / len(names))

    def grows(self, scenario, engine):
        return self.found[scenario, engine, "idx"] / self.small[scenario, engine, "idx"]

    def loser(self, scenario, size):
        found = {engine: self.sizes[size][scenario, engine, "idx"] for engine in ENGINES
                 if (scenario, engine, "idx") in self.sizes[size]}
        return max(found, key=found.get)

    def examined(self, scenario, engine, size="L"):
        return int(self.plans[size, scenario, engine, "idx"]["rows_examined"])

    def apart(self, scenario, engine, other, size="L"):
        (low, high), (other_low, other_high) = (self.bounds[size][scenario, engine, "idx"],
                                                self.bounds[size][scenario, other, "idx"])
        return high < other_low or other_high < low

    def ties(self, size):
        names = {key[0] for key in self.sizes[size] if key[0][0] in CORE}
        leaders = {scenario: self.winner(scenario, size) for scenario in names}
        return {(scenario, leader, engine) for scenario, leader in leaders.items() for engine in ENGINES
                if engine != leader and (scenario, engine, "idx") in self.sizes[size]
                and not self.apart(scenario, leader, engine, size)}

    def multiples(self):
        names = {key[0] for key in self.found if key[0][0] in CORE}
        return sorted(((scenario, engine) for scenario in names for engine in self.times(scenario)),
                      key=lambda pair: self.times(pair[0])[pair[1]] / min(self.times(pair[0]).values()), reverse=True)

    def load(self, size, key="load_seconds"):
        return {engine: found[key] for engine, found in self.loads[size].items()}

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
    ("rozdz. 6, 11: MySQL najszybszy dokładnie w U1 i U6, a w U5 remisuje z PostgreSQL: zakresy min–max się nakładają",
     lambda r: r.won("mysql", "U") == {"U1", "U6"} and r.fastest("U5") == "pg" and not r.apart("U5", "mysql", "pg")),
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
    ("rozdz. 9, M10: czas wstawień C2–C4 i C6 zmienia się w IDX od −4% do +10%",
     lambda r: all(0.955 <= r.ratio(*pair) <= 1.105 for pair in r.pairs(("C2", "C3", "C4", "C6")))),
    ("rozdz. 9: we wszystkich zapisach bez potwierdzenia H1 zakresy min–max BASE i IDX się nakładają",
     lambda r: all(r.overlap(*pair) for pair in r.failing() if pair != ("R5", "pg"))),
    ("rozdz. 9, M10, M11: H1 w granicach rozrzutu potwierdzają przy L C2, C3 i U5 w PostgreSQL, C3 i U5 w MySQL, "
     "C4, J1 i U1 w MongoDB oraz C2, C4 i U5 w Neo4j, a C4 w MySQL jest wolniejszy poza rozrzutem",
     lambda r: r.uncertain() == {("C2", "pg"), ("C3", "pg"), ("U5", "pg"), ("C3", "mysql"), ("U5", "mysql"),
                              ("C4", "mongo"), ("J1", "mongo"), ("U1", "mongo"), ("C2", "neo4j"), ("C4", "neo4j"),
                              ("U5", "neo4j")}
     and not r.overlap("C4", "mysql") and r.ratio("C4", "mysql") > 1),
    ("rozdz. 9, 11: w większości komórek C3 i C4 zakresy min–max BASE i IDX się nakładają",
     lambda r: sum(r.overlap(*pair) for pair in r.pairs(("C3", "C4"))) * 2 > len(r.pairs(("C3", "C4")))),
    ("rozdz. 9: C3 i C6 w Neo4j — zakresy min–max BASE i IDX się nakładają",
     lambda r: r.overlap("C3", "neo4j") and r.overlap("C6", "neo4j")),
    ("rozdz. 8: J2 — iloraz IDX / BASE poniżej 0,01 w każdym SZBD",
     lambda r: all(r.ratio("J2", engine) < 0.01 for engine in ("pg", "mysql", "mongo"))),
    ("rozdz. 7, M7: U1 i U5 mają w IDX wyższe średnie we wszystkich SZBD, a przy L zakresy min–max BASE i IDX "
     "nakładają się dokładnie w U1 w MongoDB oraz w U5 w PostgreSQL, MySQL i Neo4j",
     lambda r: all(r.ratio(scenario, engine) > 1 for scenario in ("U1", "U5") for engine in ENGINES)
     and {pair for pair in r.pairs(("U1", "U5")) if r.overlap(*pair)}
     == {("U1", "mongo"), ("U5", "pg"), ("U5", "mysql"), ("U5", "neo4j")}),
    ("rozdz. 7, 9: U1 w MySQL — iloraz IDX / BASE powyżej 1,3", lambda r: r.ratio("U1", "mysql") > 1.3),
    ("rozdz. 7: U3 — IDX wolniejszy w PostgreSQL, MySQL i Neo4j",
     lambda r: all(r.ratio("U3", engine) > 1 for engine in ("pg", "mysql", "neo4j"))),
    ("rozdz. 8: PostgreSQL najszybszy w J2, J3 i J6, MongoDB w J1 i J4, a w J5 MongoDB i MySQL w rozrzucie przebiegów "
     "przed PostgreSQL",
     lambda r: r.won("pg", "J") == {"J2", "J3", "J6"} and r.won("mongo", "J") == {"J1", "J4", "J5"}
     and not r.apart("J5", "mongo", "mysql") and r.apart("J5", "mongo", "pg") and r.apart("J5", "mysql", "pg")
     and r.times("J5")["pg"] > max(r.times("J5")["mongo"], r.times("J5")["mysql"])),
    ("rozdz. 6, M6: plan R3 w PostgreSQL przy L używa indeksu EXCLUDE, a przy S nie",
     lambda r: r.uses("R3", "pg", "reservation_no_double_booking__ex")
     and not r.uses("R3", "pg", "reservation_no_double_booking__ex", "S")),
    ("rozdz. 6: R3 — PostgreSQL przy S ponad 5 razy szybszy od MySQL, a przy L plany obu przeglądają mniej niż 2 razy "
     "różną liczbę wierszy przy ponad 10-krotnej różnicy czasu",
     lambda r: r.sizes["S"]["R3", "mysql", "idx"] / r.sizes["S"]["R3", "pg", "idx"] > 5
     and r.examined("R3", "mysql") / r.examined("R3", "pg") < 2 and r.times("R3")["mysql"] / r.times("R3")["pg"] > 10),
    ("rozdz. 6: R3 — liczba przejrzanych wierszy PostgreSQL i MySQL rośnie od S do L ponad 10 razy",
     lambda r: all(r.examined("R3", engine) / r.examined("R3", engine, "S") > 10 for engine in ("pg", "mysql"))),
    ("rozdz. M6: R8 — plan MongoDB czyta shipLinks przez indeks (from, at)",
     lambda r: r.uses("R8", "mongo", "shiplinks_from_at__idx")),
    ("rozdz. M6: PostgreSQL najszybszy przy S, M i L w C1, C2, C4–C6, R2, R4–R7, U2, U5, D1, D2, D4 i D6, a MySQL w U1",
     lambda r: all(r.winner(scenario, size) == "pg" for scenario in PG_EVERYWHERE for size in SIZES)
     and all(r.winner("U1", size) == "mysql" for size in SIZES)),
    ("rozdz. M6: Neo4j najwolniejszy przy S, M i L w C6, R2 i R4–R7, a C6 rośnie w nim najmniej",
     lambda r: all(r.loser(scenario, size) == "neo4j" for scenario in NEO4J_SLOWEST for size in SIZES)
     and min(ENGINES, key=lambda engine: r.grows("C6", engine)) == "neo4j"),
    ("rozdz. M6: przy S i M PostgreSQL wygrywa większość scenariuszy podstawowych, a Neo4j żadnego",
     lambda r: all(sum(r.winner(scenario, size) == "pg" for scenario in {key[0] for key in r.found if key[0][0] in CORE})
                   * 2 > 26 and not any(r.winner(scenario, size) == "neo4j"
                                        for scenario in {key[0] for key in r.found if key[0][0] in CORE})
                   for size in ("S", "M"))),
    ("rozdz. 5: kontrola wyników nie zgłasza problemów przy S, M i L",
     lambda r: all(size in r.qa and not r.qa[size]["problems"] for size in SIZES)),
    ("rozdz. 8: przy S i M J5 wygrywa PostgreSQL, a J1–J4 i J6 te same SZBD co przy L",
     lambda r: all(r.winner("J5", size) == "pg" for size in ("S", "M"))
     and all(r.winner(scenario, size) == r.winner(scenario, "L") for scenario in ("J1", "J2", "J3", "J4", "J6")
             for size in ("S", "M"))),
    ("rozdz. 6: zwycięzcy przy S, M i L różnią się tylko w U3 i U4: U3 przy S i M PostgreSQL, przy L MongoDB; "
     "U4 przy S i L MongoDB, przy M MySQL",
     lambda r: r.changed() == {"U3", "U4"} and [r.winner("U3", size) for size in SIZES] == ["pg", "pg", "mongo"]
     and [r.winner("U4", size) for size in SIZES] == ["mongo", "mysql", "mongo"]),
    ("rozdz. 6: PostgreSQL ma najmniejszą średnią krotność przy S, M i L, a krotność Neo4j maleje od S do L",
     lambda r: all(min(ENGINES, key=lambda engine: r.multiple_at(engine, size)) == "pg" for size in SIZES)
     and r.multiple_at("neo4j", "S") > r.multiple_at("neo4j", "L")),
    ("rozdz. 6: wśród scenariuszy stałej liczby operacji najbardziej rosną od S do L U4 i U1 w PostgreSQL oraz R2 w MySQL",
     lambda r: {(scenario, engine) for _, scenario, engine in sorted(
         (r.grows(scenario, engine), scenario, engine) for scenario in STEADY for engine in ENGINES)[-3:]}
     == {("U4", "pg"), ("U1", "pg"), ("R2", "mysql")}),
    ("rozdz. 6: R8 rośnie od S do L najwyżej 3 razy, a wzrost R3, D4 i D6 różni się między SZBD ponad 3 razy",
     lambda r: max(r.growth("R8")) < 3 and all(max(r.growth(scenario)) / min(r.growth(scenario)) > 3
                                               for scenario in UNEVEN)),
    ("rozdz. 6: R3 rośnie od S do L mniej niż 4 razy w PostgreSQL i MongoDB, a ponad 10 razy w MySQL i Neo4j",
     lambda r: max(r.grows("R3", "pg"), r.grows("R3", "mongo")) < 4 and min(r.grows("R3", "mysql"),
                                                                            r.grows("R3", "neo4j")) > 10),
    ("rozdz. 6: D4 rośnie od S do L najbardziej w MongoDB",
     lambda r: max(ENGINES, key=lambda engine: r.grows("D4", engine)) == "mongo"),
    ("rozdz. 6: zapisy zbiorowe rosną od S do L w Neo4j wolniej niż w pozostałych SZBD",
     lambda r: max(r.grows(scenario, "neo4j") for scenario in MASS)
     < min(r.grows(scenario, engine) for scenario in MASS for engine in ("pg", "mysql", "mongo"))),
    ("rozdz. 6: C5 trwa dłużej niż C1 w każdym SZBD, a najdłużej względem C1 w MongoDB",
     lambda r: all(r.times("C5")[engine] > r.times("C1")[engine] for engine in ENGINES)
     and max(ENGINES, key=lambda engine: r.times("C5")[engine] / r.times("C1")[engine]) == "mongo"),
    ("rozdz. 7: U3 — MongoDB w IDX wyszukuje wiersze przez IX2 i działa wolniej niż w BASE",
     lambda r: r.uses("U3", "mongo", "ix2") and r.ratio("U3", "mongo") > 1),
    ("rozdz. 7: J4 w MySQL w BASE przegląda cały indeks", lambda r: r.plans["L", "J4", "mysql", "base"]["access_path"]
     .split(";")[0].strip() == "index"),
    ("rozdz. 9: C3 w PostgreSQL — iloraz IDX / BASE powyżej 1, a zakresy przebiegów się nakładają",
     lambda r: r.ratio("C3", "pg") > 1 and r.overlap("C3", "pg")),
    ("rozdz. 3: przy S najszybciej ładuje się PostgreSQL, a najwolniej Neo4j; przy L najszybciej Neo4j, a najwolniej "
     "MongoDB",
     lambda r: [min(r.load("S"), key=r.load("S").get), max(r.load("S"), key=r.load("S").get),
                min(r.load("L"), key=r.load("L").get), max(r.load("L"), key=r.load("L").get)]
     == ["pg", "neo4j", "neo4j", "mongo"]),
    ("rozdz. 3: import Neo4j trwa przy S i M prawie tyle samo, a PostgreSQL przy L najdłużej buduje ograniczenia",
     lambda r: abs(r.load("M", "load_phases")["neo4j"]["import"] / r.load("S", "load_phases")["neo4j"]["import"] - 1) < 0.05
     and max(r.load("L", "load_phases")["pg"], key=r.load("L", "load_phases")["pg"].get) == "base"),
    ("rozdz. 3: relacji COMPENSATES nie ma przy S, M i L, a pozostałe 14 typów relacji ma dane",
     lambda r: set(r.relations) == set(SIZES)
     and all(counts["COMPENSATES"] == 0 and sum(map(bool, counts.values())) == 14 for counts in r.relations.values())),
    ("rozdz. 3: MongoDB zajmuje na dysku najmniej, a Neo4j najwięcej przy S, M i L",
     lambda r: all(min(r.load(size, "disk_bytes"), key=r.load(size, "disk_bytes").get) == "mongo"
                   and max(r.load(size, "disk_bytes"), key=r.load(size, "disk_bytes").get) == "neo4j" for size in SIZES)),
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
    ("rozdz. 6, M6: przy L jedyny remis na mapie krotności to U5, PostgreSQL z MySQL",
     lambda r: r.ties("L") == {("U5", "pg", "mysql")}),
    ("rozdz. M6: przy S remisują R5 (PostgreSQL z MySQL i MongoDB), U1 i U5, a przy M R5 i U3 (PostgreSQL z MongoDB), "
     "U1 i U5",
     lambda r: r.ties("S") == {("R5", "pg", "mysql"), ("R5", "pg", "mongo"), ("U1", "mysql", "pg"),
                               ("U5", "pg", "mysql")}
     and r.ties("M") == {("R5", "pg", "mongo"), ("U3", "pg", "mongo"), ("U1", "mysql", "pg"), ("U5", "pg", "mysql")}),
    ("rozdz. M6: D2 — zakresy min–max MySQL i MongoDB nakładają się przy S i L, a przy M nie",
     lambda r: [r.apart("D2", "mysql", "mongo", size) for size in SIZES] == [False, True, False]),
    ("rozdz. M6: największe krotności przy L mają D4 w MongoDB, R3 w Neo4j i R3 w MySQL, w tej kolejności",
     lambda r: r.multiples()[:3] == [("D4", "mongo"), ("R3", "neo4j"), ("R3", "mysql")]),
    ("rozdz. 5, M4: ilorazy IDX / BASE odczytów schodzą poniżej 0,001",
     lambda r: min(r.ratio(*pair) for pair in r.pairs(ACCESS)) < 0.001),
    ("rozdz. 9: poza R5 w PostgreSQL komórki bez potwierdzenia H1 działają w IDX szybciej o mniej niż 5%",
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
        except (KeyError, IndexError, ValueError, ZeroDivisionError) as error:
            ok, label = False, f"{label} (brak danych: {error})"
        if not ok:
            problems.append(f"stwierdzenie nieaktualne wobec wyników: {label}")
    return problems
