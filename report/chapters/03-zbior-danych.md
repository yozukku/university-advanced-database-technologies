# Zbiór danych i modele: relacyjny, dokumentowy, grafowy

## Schemat relacyjny

Schemat ma 13 tabel: 12 tabel sieci automatów i tabelę `audit_event_` z historią zdarzeń w JSON (@fig:erd-przeglad). Reguł biznesowych pilnuje baza: klucze główne i obce, CHECK, UNIQUE, częściowe indeksy unikalne i pięć ograniczeń EXCLUDE, np. zakaz nakładania się rezerwacji jednej skrytki. Kod dostępu może otwierać skrytkę wiele razy, ale ma najwyżej jedno oczekujące polecenie otwarcia: pilnuje tego częściowy indeks unikalny `cell_opening_code_pending__uq` w PostgreSQL i funkcyjny indeks unikalny w MySQL. Położenie automatu to punkt PostGIS (WGS 84), kwoty mają typ `numeric`, a czas `timestamptz`.

![Diagram ER: 13 tabel z kluczami głównymi i obcymi (pełne kolumny: rozdz. M2)](report/assets/erd/przeglad.png){#fig:erd-przeglad}

## Dane i ich rozmiary

Dane tworzy deterministyczny generator w Pythonie (Faker z lokalizacją `pl_PL`, NumPy, stałe ziarno). Ten sam profil daje zawsze te same pliki Parquet, a generator nadaje wszystkie identyfikatory, więc są one równe w czterech SZBD. Rekord to wiersz jednej z 13 tabel. @Tab:volume podaje liczby wierszy po załadowaniu: łącznie 500 000 (S), 1 000 000 (M) i 10 000 000 (L) rekordów.

{{ dataset("volume", "Liczba rekordów w tabelach zbioru danych według rozmiaru") }}

## Modele dokumentowy i grafowy

MongoDB ma siedem kolekcji: `lockermats`, `tariffs`, `customers`, `orders`, `incidents`, `auditEvents` i `shipLinks`. Dokument zamówienia osadza rezerwacje, kody dostępu z otwarciami skrytek, płatności i przesyłkę, bo aplikacja czyta je razem. Automat osadza skrytki i godziny otwarcia, a jego położenie to GeoJSON Point z indeksem 2dsphere. Kolekcja `shipLinks` to dane pochodne: jeden dokument na przesyłkę z automatem nadania i odbioru dla odczytu R8. Zakaz podwójnej rezerwacji zastępuje transakcja, która najpierw zwiększa licznik skrytki. @Fig:order pokazuje skrócony dokument zamówienia.

{{ sample("order", "Skrócony dokument zamówienia przesyłki w kolekcji orders (dane testowe XS, 20 000 rekordów; pełny: rozdz. M2): na każdym poziomie dwa pola proste, pola osadzone i pierwszy element tablicy; … to pominięte pola", 2) }}

W Neo4j wiersz tabeli to węzeł, a klucz obcy to relacja: 13 etykiet i 15 typów relacji (@fig:graf). Etykieta `Shipment` nie tworzy osobnych węzłów, tylko jest drugą etykietą węzła zamówienia. Relacja `SHIPS_TO` to dane pochodne, jak `shipLinks`: łączy automat nadania z automatem odbioru. Pola JSON zdarzeń są tekstem, bo właściwość nie może być mapą.

![Model grafowy w Neo4j: etykiety węzłów i typy relacji](report/assets/graph/model.png){#fig:graf width=16cm}

MongoDB czyta dane metodami `find` i potokiem agregacji (`$match`, `$group`, `$lookup`, `$geoNear`, `$graphLookup`), a Neo4j wzorcami `MATCH` po relacjach w języku Cypher. @Tab:stored i @tab:graph podają liczbę dokumentów MongoDB oraz węzłów i relacji Neo4j: relacja z obowiązkowego klucza obcego występuje tyle razy, ile wierszy ma tabela podrzędna. Relacji `COMPENSATES` w danych nie ma, więc w praktyce dane mają 14 z 15 typów relacji. Dane pochodne powstają przy ładowaniu i weryfikacja sprawdza je razem z 13 tabelami (rozdz. M2).

{{ dataset("stored", "Liczba dokumentów kolekcji MongoDB według rozmiaru") }}

{{ dataset("graph", "Liczba węzłów i relacji każdego typu w Neo4j według rozmiaru") }}

MySQL ma te same 13 tabel. Pięć reguł EXCLUDE zastępują pary wyzwalaczy `BEFORE INSERT` i `BEFORE UPDATE` z blokadą wiersza, a indeksy częściowe — indeksy funkcyjne z wyrażeniem `CASE`.

## Zgodność danych w czterech SZBD

Po załadowaniu `make verify` odtwarza z każdej bazy 13 tabel w postaci kanonicznej i porównuje ich skróty SHA-256 z danymi źródłowymi. Wszystkie cztery SZBD mają przy każdym rozmiarze te same skróty wszystkich tabel. @Tab:load podaje czas ładowania i rozmiar bazy na dysku.

{{ dataset("load", "Czas ładowania i rozmiar bazy na dysku według SZBD i rozmiaru danych") }}

Przy S najszybciej ładuje się PostgreSQL, a najwolniej Neo4j. Przy L kolejność się zmienia: najszybciej ładuje się Neo4j, a najwolniej MongoDB. Neo4j wczytuje dane narzędziem `neo4j-admin database import` do pustej bazy, a sam import trwa przy S i M prawie tyle samo ({{ loaded("neo4j", "S", "import") }} i {{ loaded("neo4j", "M", "import") }} s), więc przy małych zbiorach przeważa jego koszt stały. PostgreSQL kopiuje dane poleceniem `COPY` przy L w {{ loaded("pg", "L", "copy") }} s, ale potem przez {{ loaded("pg", "L", "base") }} s tworzy klucze, ograniczenia z indeksami i sprawdza klucze obce. MongoDB najpierw zamienia wiersze tabel na dokumenty ({{ loaded("mongo", "L", "transform") }} s przy L), a potem wczytuje je narzędziem `mongoimport` ({{ loaded("mongo", "L", "import") }} s). Na dysku MongoDB zajmuje najmniej, bo WiredTiger domyślnie kompresuje dane i indeksy, a osadzone rezerwacje, kody i płatności nie potrzebują własnych kluczy głównych z indeksami. Neo4j zajmuje najwięcej: mierzymy cały katalog bazy, w którym węzły, relacje i właściwości leżą w osobnych plikach rekordów.
