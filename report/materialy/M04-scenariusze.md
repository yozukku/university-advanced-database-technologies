# Katalog scenariuszy

Katalog obejmuje 32 scenariusze: 26 podstawowych we wszystkich czterech SZBD (@tab:scenarios-core) i 6 scenariuszy JSON na tabeli `audit_event_` w PostgreSQL, MySQL i MongoDB (@tab:scenarios-json). Tabele powstają z katalogu `docs/bench/scenarios.md`, który aplikacja testowa zapisuje z rejestru scenariuszy (`make catalogue`), a teksty zapytań wybranych scenariuszy podaje rozdz. M9. Zasady są wspólne dla wszystkich scenariuszy:

- Każdy SZBD ma własną, idiomatyczną implementację scenariusza: SQL w PostgreSQL i MySQL, wywołania pymongo w MongoDB i Cypher w Neo4j. Implementacje dostają te same parametry i muszą dać ten sam wynik.
- Parametry wybiera selektor z plików Parquet danego rozmiaru, z ziarnem złożonym z ziarna profilu i identyfikatora scenariusza. Liczba operacji i rozmiar partii (`bench/scenarios/ops.yaml`) są takie same dla S, M i L.
- Nowe wiersze dostają identyfikatory powyżej zakresu danych, a identyfikator dziecka jest stałą funkcją identyfikatora rodzica, więc wynik zapisu można porównać między SZBD.
- Neo4j nie wykonuje serii J, bo przechowuje `actor_` i `changes_` jako tekst JSON bez indeksów ścieżek.

Flagi: CX — złożony odczyt (złączenie, agregacja, przejście grafu albo zapytanie przestrzenne); BA — pomiar w konfiguracjach BASE i IDX, pozostałe scenariusze mierzymy tylko w IDX; H1-S, H1-I, H1-U — zbiory SELECT, INSERT i UPDATE hipotezy H1. Kolumna „Indeks IDX” podaje dla odczytu indeks dodany w IDX, który go obsługuje, a dla zapisu dodane indeksy, które zapis utrzymuje. Usunięcia mają „—”; dodane indeksy, z których usuwają wpisy, wymienia tab. {{ ref("tab:idx-zestaw") }} sprawozdania.

{{ dataset("scenarios-core", "Scenariusze podstawowe we wszystkich czterech SZBD") }}

{{ dataset("scenarios-json", "Scenariusze JSON w PostgreSQL, MySQL i MongoDB") }}
