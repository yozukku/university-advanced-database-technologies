from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"

SLIDES = [
    ("C", "Tworzenie C1–C6", "Tworzenie: wszystkie sześć scenariuszy wygrywa PostgreSQL przy każdym rozmiarze", "tab. 6.1", "", [
        ("C1–C5 nie zależą od rozmiaru", "stała liczba operacji, więc czas przy S, M i&nbsp;L jest prawie ten sam"),
        ("C2: MongoDB 13&nbsp;400 wobec 1&nbsp;760 ms w&nbsp;PostgreSQL", "wpis jest osadzony w&nbsp;dokumencie zamówienia, więc zmienia się cały dokument"),
        ("C6 rośnie razem z&nbsp;danymi", "PostgreSQL 32,8 → 567 ms, Neo4j 845 → 4&nbsp;090 ms"),
    ]),
    ("R-a", "Odczyt R1–R4", "Odczyt po kluczu i&nbsp;przestrzenny: PostgreSQL wygrywa R1–R4 przy każdym rozmiarze", "tab. 6.1", "", [
        ("R3: 138 ms wobec 4&nbsp;140 i&nbsp;5&nbsp;270 ms", "PostgreSQL wobec MySQL i&nbsp;Neo4j przy L, największa różnica w&nbsp;odczytach"),
        ("R1, R2, R4 słabo zależą od rozmiaru", "stała liczba odczytów po kluczu lub indeksie"),
        ("R4: 9,68 ms w&nbsp;PostgreSQL", "MySQL 51,4 ms, MongoDB 63,3 ms, Neo4j 238 ms"),
    ]),
    ("R-b", "Odczyt R5–R8", "Agregacje R5–R7 wygrywa PostgreSQL, zasięg sieci R8 MongoDB", "tab. 6.1", "", [
        ("R5–R7 rosną z&nbsp;liczbą rekordów", "odczyt z&nbsp;przedziału czasu, GROUP BY i&nbsp;agregacja"),
        ("R8: MongoDB 201 ms", "czyta gotowe połączenia <code>shipLinks</code>; PostgreSQL 886 ms"),
        ("Graf nie pomaga w&nbsp;R8", "Neo4j 934 ms, mimo gotowych relacji SHIPS_TO"),
    ]),
    ("U", "Aktualizacja U1–U6", "Aktualizacja: nie ma jednego zwycięzcy", "tab. 6.1", "", [
        ("MySQL: U1 i&nbsp;U6", "zmienia wiersz w&nbsp;miejscu; U6 trwa 1&nbsp;880 wobec 6&nbsp;540 ms w&nbsp;PostgreSQL"),
        ("MongoDB: U3 i&nbsp;U4 przy L", "jedna operacja zmienia dokument razem z&nbsp;danymi osadzonymi"),
        ("PostgreSQL: U2 i&nbsp;U5", "w&nbsp;U5 remis z&nbsp;MySQL: 101 i&nbsp;103 ms"),
    ]),
    ("D", "Usuwanie D1–D6", "Usuwanie: PostgreSQL wygrywa pięć z&nbsp;sześciu scenariuszy, MongoDB D5", "tab. 6.1", "", [
        ("D5: MongoDB 2&nbsp;690 wobec 3&nbsp;030 ms w&nbsp;PostgreSQL", "dokument zamówienia znika razem z&nbsp;rezerwacjami i&nbsp;płatnościami"),
        ("D4: MongoDB 5&nbsp;970 wobec 125 ms w&nbsp;PostgreSQL", "szuka zamówień każdego klienta osobno: 48× wolniej niż PostgreSQL"),
        ("D3: MongoDB 6&nbsp;210 wobec 416 ms w&nbsp;PostgreSQL", "usuwa pojedyncze wpisy osadzone w&nbsp;dokumentach zamówień"),
    ]),
    ("J", "JSON J1–J6", "JSON przy L: PostgreSQL wygrywa J2, J3 i&nbsp;J6, MongoDB J1 i&nbsp;J4", "tab. 8.2", ", bez Neo4j", [
        ("J3: PostgreSQL 307 ms wobec 2&nbsp;830 i&nbsp;2&nbsp;910 ms", "wobec MongoDB i&nbsp;MySQL przy L"),
        ("J5: remis MongoDB i&nbsp;MySQL", "43,1 i&nbsp;43,3 ms, zakresy przebiegów się nakładają"),
        ("MySQL nie wygrywa żadnego scenariusza JSON", "Neo4j ich nie wykonuje, bo właściwość nie może być mapą"),
    ]),
]


WIDE = {"C", "U", "D", "J"}


def main():
    out = []
    for n, (g, name, title, tab, extra, facts) in enumerate(SLIDES, 1):
        items = "".join(f"<li><b>{h}</b>{t}</li>" for h, t in facts)
        spoken = " ".join(f"{h}: {t}." for h, t in facts).replace("&nbsp;", " ").replace("<code>", "").replace("</code>", "")
        if g in WIDE:
            heads = "".join(f"<li>{h}</li>" for h, _ in facts)
            out.append(f'''<section class="slide s-zapas wide" id="s-z{n}" data-backup data-title="Zapas: {name}" data-section="Zapas · wszystkie scenariusze">
  <div class="req"><span>3.0 · p. 8, p. 12</span><span>wszystkie scenariusze · Z{n}</span></div>
  <h2>{title}</h2>
  <ul class="z-heads">{heads}</ul>
  <div class="z-w"><img class="fig" src="img/group-{g}-w.png" alt="Wykresy scenariuszy {name.split()[-1]}{extra}: średni czas według SZBD i rozmiaru danych, skala logarytmiczna"></div>
  <p class="cap">Średni czas z&nbsp;3 przebiegów dla S, M i&nbsp;L, konfiguracja IDX{extra}; skala logarytmiczna na obu osiach, wspólna dla grupy. Wartości: sprawozdanie, {tab}.</p>
  <div class="note"><p>Slajd zapasowy: wykresy wszystkich scenariuszy grupy {name} z wnioskiem dla grupy. {spoken} Przejście z listy kontrolnej strzałką w dół.</p></div>
</section>''')
            continue
        out.append(f'''<section class="slide s-zapas" id="s-z{n}" data-backup data-title="Zapas: {name}" data-section="Zapas · wszystkie scenariusze">
  <div class="req"><span>3.0 · p. 8, p. 12</span><span>wszystkie scenariusze · Z{n}</span></div>
  <div class="z-l">
    <p class="z-k">{name}</p>
    <h2>{title}</h2>
    <ul class="facts">{items}</ul>
    <p class="log">Skala logarytmiczna na obu osiach, wspólna dla całej grupy</p>
    <p class="cap">Średni czas z&nbsp;3 przebiegów dla S, M i&nbsp;L, konfiguracja IDX{extra}. Wartości: sprawozdanie, {tab}.</p>
  </div>
  <div class="z-r"><img class="fig" src="img/group-{g}.png" alt="Wykresy scenariuszy {name.split()[-1]}{extra}: średni czas według SZBD i rozmiaru danych, skala logarytmiczna"></div>
  <div class="note"><p>Slajd zapasowy: wykresy wszystkich scenariuszy grupy {name} z wnioskiem dla grupy. Przejście z listy kontrolnej strzałką w dół.</p></div>
</section>''')
    (SRC / "40-zapas.part").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
