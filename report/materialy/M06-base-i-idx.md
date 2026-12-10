# BASE i IDX: wykresy par i plany

Rozdział uzupełnia rozdz. 7–9 sprawozdania: pokazuje pary BASE i IDX dla rozmiarów S, M i L i wyciągi z planów wykonania. Czas budowy i rozmiar indeksów IDX zawiera plik `results/load/index_build.json` w repozytorium projektu: <https://github.com/yozukku/university-advanced-database-technologies>.

## Wykresy par BASE i IDX

Wykres pary ma wiersz na SZBD i rozmiar: słupek od 1 do ilorazu IDX / BASE, wąs, czyli zakres ilorazu z min–max przebiegów, oraz obok iloraz i średnie BASE → IDX. Pusty słupek i iloraz w nawiasie oznaczają, że zakresy BASE i IDX się nakładają. Wykresy obejmują kolejno odczyty (@fig:R5-ba, @fig:R6-ba i @fig:R7-ba), zapisy (od @fig:C2-ba do @fig:U5-ba) i scenariusze JSON (od @fig:J1-ba do @fig:J5-ba). Pary R4, U1 i J2 są w rozdz. 7 i 8 sprawozdania.

Werdykt H1 opiera się na rozmiarze L, a wykresy pokazują też S i M. Przy S i M wszystkie odczyty działają w IDX szybciej, a przy S plan IDX każdego odczytu używa dodanego indeksu. Zbiór zapisów ze zbiorów H1-I i H1-U, w których IDX działa szybciej, zmienia się między rozmiarami: przy S to C3 w MySQL i Neo4j oraz C4 w MongoDB, przy M tylko C2 w PostgreSQL. Żadna z tych komórek nie powtarza się przy wszystkich trzech rozmiarach, więc odczytujemy je jako rozrzut pomiaru, a nie trwały zysk zapisu z indeksu.

{{ fig("R5-ba", "R5 (ranking automatów według liczby zamówień z 30 dni): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("R6-ba", "R6 (przychód netto automatów w miesiącu): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("R7-ba", "R7 (otwarcia i błędy drzwi z 24 h): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("C2-ba", "C2 (100 000 nieudanych otwarć skrytek): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("C3-ba", "C3 (rezerwacja skrytki): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("C4-ba", "C4 (nadanie przesyłki): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("C6-ba", "C6 (naliczenie opłat za przetrzymanie): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("U3-ba", "U3 (anulowanie nieopłaconych po terminie): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("U5-ba", "U5 (zmiana telefonu odbiorcy ×5000): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("J1-ba", "J1 (dopisanie zdarzeń audytu): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("J4-ba", "J4 (zdarzenia anulowania w tablicy zmian): iloraz IDX / BASE dla S, M i L", "10cm") }}

{{ fig("J5-ba", "J5 (RODO art. 17: pseudonimizacja): iloraz IDX / BASE dla S, M i L", "10cm") }}

## Plany BASE i IDX

Wyciągi pochodzą z planów dla rozmiaru L z katalogu `results/explain/` (rozdz. M3) i zawierają tylko kroki dostępu do danych, w kolejności z planu, najwyżej sześć na konfigurację: węzły skanu PostgreSQL z `rows` i `loops`, kroki `scan`, `lookup` i `search` z drzewa `EXPLAIN ANALYZE` w MySQL, etapy `COLLSCAN`, `IXSCAN` i `FETCH` w MongoDB z liczbą przejrzanych kluczy albo dokumentów i operatory skanu i wyszukania w Neo4j. Plan R4 w PostgreSQL jest w rozdz. 7 sprawozdania.

R4 to odczyt selektywny (@fig:plan-R4-mysql, @fig:plan-R4-mongo i @fig:plan-R4-neo4j). W BASE każdy SZBD przegląda wszystkie przesyłki: MySQL tabelę `shipment_`, Neo4j węzły z etykietą `Shipment`, a MongoDB całą kolekcję `orders`, bo przesyłka jest częścią dokumentu zamówienia. W IDX każdy SZBD czyta przez IX1 tylko kilka wpisów. Pozostałe kroki planu MySQL, czyli wyszukania rezerwacji, skrytki i automatu, są w obu konfiguracjach takie same.

{{ plan("R4", "mysql", "L", "Plan R4 w MySQL dla rozmiaru L: wyciąg z planów BASE i IDX") }}

{{ plan("R4", "mongo", "L", "Plan R4 w MongoDB dla rozmiaru L: wyciąg z planów BASE i IDX") }}

{{ plan("R4", "neo4j", "L", "Plan R4 w Neo4j dla rozmiaru L: wyciąg z planów BASE i IDX") }}

R5 to odczyt mało selektywny (od @fig:plan-R5-pg do @fig:plan-R5-neo4j). W MySQL, MongoDB i Neo4j plan IDX zaczyna od IX2 i czyta tylko zamówienia z okna czasu. MySQL wyszukuje potem rezerwację i skrytkę osobno dla każdego zamówienia, tak jak w BASE, więc jego iloraz jest wyższy niż w MongoDB i Neo4j. PostgreSQL ma w BASE i IDX ten sam plan: równoległy `Seq Scan` tabel `order_` i `reservation_` i złączenia haszujące. Planista szacuje 79 966 wierszy na proces wobec rzeczywistych 26 982, a wszystkie strony obu tabel są w pamięci podręcznej, więc równoległy odczyt całej tabeli ocenia taniej niż odczyt przez IX2. Przy S ten sam odczyt używa IX2.

{{ plan("R5", "pg", "L", "Plan R5 w PostgreSQL dla rozmiaru L: wyciąg z planów BASE i IDX") }}

{{ plan("R5", "mysql", "L", "Plan R5 w MySQL dla rozmiaru L: wyciąg z planów BASE i IDX") }}

{{ plan("R5", "mongo", "L", "Plan R5 w MongoDB dla rozmiaru L: wyciąg z planów BASE i IDX") }}

{{ plan("R5", "neo4j", "L", "Plan R5 w Neo4j dla rozmiaru L: wyciąg z planów BASE i IDX") }}

R8 mierzymy tylko w IDX, a najszybszy jest w nim przy L MongoDB. Plan agregacji z `$graphLookup` nie pokazuje odczytu kolekcji `shipLinks`, więc @fig:plan-R8-mongo pokazuje plan pierwszego przeskoku jako zapytanie `find` w `shipLinks`: odczyt przez indeks `(from, at)`, {{ examined("R8", "mongo", "idx") }} przejrzanych dokumentów.

{{ plan("R8", "mongo", "L", "Wyciąg z planu R8 w MongoDB przy rozmiarze L, IDX: plan pierwszego przeskoku (`find` w `shipLinks`)", ("idx",)) }}
