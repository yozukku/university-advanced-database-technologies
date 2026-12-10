import matplotlib
from matplotlib.path import Path

from bench.report.dataset import ENGINES, SIZES

COLOURS = {"pg": "#7b61c9", "mysql": "#e27396", "mongo": "#3fb39a", "neo4j": "#f0a35e"}
LABELS = {"pg": "#5a43a8", "mysql": "#b84c71", "mongo": "#237f6c", "neo4j": "#a8651f"}
TEXT = "#222222"
INK = "#574853"
SMOKE = "#7a7876"
GRID = "#e7e3e5"
WHITE = "#ffffff"
FONT = "Carlito"
LOG_NOTE = "skala logarytmiczna"
BOTH = f"{LOG_NOTE} na obu osiach"
DODGED = "; punkty rozsunięte w poziomie dla czytelności"
THIN = " "
OPS = "CRUD"
GROUPS = {"C": "tworzenie", "R": "odczyt", "U": "aktualizacja", "D": "usuwanie", "J": "JSON"}
SINE = 3 ** 0.5 / 2
SHAPES = {"pg": ("o", 1), "mysql": (Path([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)], closed=True), 0.9),
          "mongo": (Path([(-1, -SINE), (1, -SINE), (0, SINE), (-1, -SINE)], closed=True), 1.25),
          "neo4j": (Path([(-0.618, 0), (0, -1), (0.618, 0), (0, 1), (-0.618, 0)], closed=True), 1.3)}
H1_SETS = {"H1-S": "SELECT", "H1-I": "INSERT", "H1-U": "UPDATE"}
STEPS = (1, 2, 5)
NAMES = {
    "C1": "rejestracja 10 000 klientów", "C2": "100 000 nieudanych otwarć skrytek",
    "C3": "rezerwacja skrytki ×1000", "C4": "nadanie przesyłki ×1000",
    "C5": "synchronizacja 10 000 klientów, upsert", "C6": "naliczenie opłat za przetrzymanie",
    "R1": "szczegóły zamówienia", "R2": "3. strona „Moich rezerwacji”",
    "R3": "10 najbliższych automatów z wolną skrytką", "R4": "przesyłki do odbioru według telefonu",
    "R5": "ranking automatów z 30 dni", "R6": "przychód automatów w miesiącu",
    "R7": "otwarcia i błędy drzwi z 24 h", "R8": "automaty osiągalne w ≤ 3 przesyłkach",
    "U1": "zakończenie 5000 opłaconych zamówień", "U2": "nadanie paczki kodem ×1000",
    "U3": "anulowanie nieopłaconych po terminie", "U4": "wyłączenie 20 automatów z użytku",
    "U5": "zmiana telefonu odbiorcy ×5000", "U6": "unieważnienie przeterminowanych kodów",
    "D1": "usunięcie 1000 wpisów dziennika otwarć", "D2": "usunięcie 1000 zamówień z zależnymi",
    "D3": "usunięcie wpisów dziennika starszych niż 540 dni", "D4": "usunięcie klientów bez zamówień",
    "D5": "usunięcie starych anulowanych zamówień z zależnymi",
    "D6": "usunięcie nieużywanych automatów ze skrytkami", "J1": "dopisanie 10 000 zdarzeń audytu",
    "J2": "RODO art. 15: zdarzenia osoby", "J3": "zdarzenia według kluczy JSON",
    "J4": "zdarzenia anulowania w tablicy zmian", "J5": "RODO art. 17: pseudonimizacja",
    "J6": "usuwanie zdarzeń starszych niż 18 mies.",
}

matplotlib.rcParams.update({
    "font.family": FONT, "font.size": 8, "text.color": TEXT, "axes.edgecolor": SMOKE, "axes.labelcolor": TEXT,
    "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.facecolor": WHITE, "figure.facecolor": WHITE, "legend.frameon": False, "savefig.dpi": 300,
})


def polish(value):
    return f"{value:,.6f}".rstrip("0").rstrip(".").replace(",", THIN).replace(".", ",")


def series(cells, scenario, config):
    return {(engine, size): times for (engine, size, kind, name), times in cells.items()
            if kind == config and name == scenario}


def present(found):
    return ([engine for engine in ENGINES if any(key[0] == engine for key in found)],
            [size for size in SIZES if any(key[1] == size for key in found)])


def title(scenario):
    return f"{scenario} ({NAMES[scenario]})" if scenario in NAMES else scenario
