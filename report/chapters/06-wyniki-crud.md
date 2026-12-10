# Wyniki CRUD

## Średnie czasy dla rozmiarów S, M i L

@Tab:crud-means podaje średni czas 26 scenariuszy podstawowych w konfiguracji IDX dla trzech rozmiarów. @Fig:heatmap-L pokazuje te same wyniki przy rozmiarze L jako krotność czasu najszybszego SZBD w scenariuszu, czyli iloraz czasu danego SZBD i czasu najszybszego, a @tab:summary podsumowuje je dla trzech rozmiarów.

{{ dataset("crud-means", "Średni czas z 3 przebiegów [ms], IDX, rozmiary S, M i L; pogrubienie: najszybszy SZBD przy danym rozmiarze") }}

{{ plot("heatmap-L", "16cm") }}

{{ dataset("summary", "Liczba scenariuszy, w których SZBD jest najszybszy, i średnia geometryczna krotności przy rozmiarach S, M i L, konfiguracja IDX") }}

PostgreSQL jest najszybszy w większości scenariuszy i ma najmniejszą średnią krotność przy każdym rozmiarze. Zwycięzcy są przy S, M i L prawie ci sami: zmieniają się tylko U3 (przy S i M PostgreSQL, przy L MongoDB) i U4 (przy S i L MongoDB, przy M MySQL). Najszybszy oznacza najkrótszą średnią, więc przy L @tab:summary i @tab:winners liczą U5 dla PostgreSQL, a @tab:summary także J5 dla MongoDB, choć w obu scenariuszach zwycięzca remisuje z MySQL (@fig:heatmap-L, rozdz. 8). Neo4j nie wygrywa żadnego scenariusza podstawowego. Każdy wiersz to u niego węzeł z relacjami, więc odczyt przechodzi po relacjach zamiast czytać kolejne wiersze tabeli, a zapis tworzy węzeł i relacje. Dodatkowo przed każdym przebiegiem zapisu maszyna wirtualna Javy (JVM), na której działa Neo4j, startuje od nowa, więc przebieg obejmuje też kompilację zapytań Cypher (rozdz. 11.3).

## Wyniki według operacji

@Tab:winners wskazuje najszybszy SZBD w każdym scenariuszu podstawowym przy rozmiarze L.

{{ dataset("winners", "Najszybszy SZBD według operacji: scenariusze, które wygrywa, rozmiar L, konfiguracja IDX") }}

**Tworzenie (C).** C1–C5 wykonują stałą liczbę operacji, więc ich czas nie rośnie z rozmiarem danych. C6 nalicza opłaty wszystkim zaległym rezerwacjom, których przybywa z rozmiarem. W C2 MongoDB ({{ ms("C2", "mongo", "idx") }} ms) jest wolniejszy od PostgreSQL ({{ ms("C2", "pg", "idx") }} ms), bo wpis o nieudanym otwarciu skrytki jest osadzony w dokumencie zamówienia: zamiast wstawić mały wiersz, MongoDB zmienia dokument operacją `$push`. C5 to upsert 10 000 klientów w tej samej tabeli i tych samych partiach co C1, ale połowa wierszy już istnieje i dostaje nowy telefon i nową wersję regulaminu. Przy L C5 trwa dłużej niż C1 o {{ excess("C5", "C1", "pg") }}% w PostgreSQL, o {{ excess("C5", "C1", "mysql") }}% w MySQL i o {{ excess("C5", "C1", "neo4j") }}% w Neo4j. W MongoDB różnica wynosi {{ excess("C5", "C1", "mongo") }}%, bo `bulkWrite` wykonuje dla każdego klienta `updateOne` z `upsert`, który najpierw szuka dokumentu po `keycloakId`, a C1 wstawia partię jednym `insertMany`.

**Odczyt (R).** Największą rozpiętość ma odczyt przestrzenny R3 (@fig:R3): przy L {{ ms("R3", "pg", "idx") }} ms w PostgreSQL wobec {{ ms("R3", "mysql", "idx") }} ms w MySQL. Wszystkie SZBD znajdują automaty w promieniu przez indeks przestrzenny i dla każdej skrytki sprawdzają dwa warunki: czy nie jest zajęta po terminie i czy jej rezerwacje nie nakładają się na wybrane okno czasu. PostgreSQL przy L sprawdza nakładanie indeksem GiST ograniczenia EXCLUDE, a zajęcie po terminie, tak jak MySQL, czytając rezerwacje skrytki z B-drzewa (@fig:plan-R3-pg). MySQL obie kontrole wykonuje przez indeks klucza obcego (@fig:plan-R3-mysql), a Neo4j filtruje rozmiar skrytki dopiero po przejściu relacji. Plany PostgreSQL i MySQL przeglądają przy L podobną liczbę wierszy ({{ examined("R3", "pg", "idx") }} i {{ examined("R3", "mysql", "idx") }}). Przewagi PostgreSQL nie daje indeks EXCLUDE: przy S plan go nie używa, a PostgreSQL i tak jest kilka razy szybszy ({{ ms("R3", "pg", "idx", "S") }} wobec {{ ms("R3", "mysql", "idx", "S") }} ms). Czasy kroków w planach nie rozstrzygają przyczyny różnicy, bo plany zapisujemy na świeżo odtworzonej bazie, bez rozgrzania pamięci podręcznej (rozdz. M3).

W R8 (zasięg sieci przesyłek, @fig:R8) wygrywa MongoDB ({{ ms("R8", "mongo", "idx") }} ms): `$graphLookup` przechodzi po gotowej kolekcji połączeń `shipLinks`. PostgreSQL ({{ ms("R8", "pg", "idx") }} ms) i MySQL wyznaczają połączenia w każdym kroku rekurencyjnego CTE ze złączenia sześciu tabel (@fig:plan-R8-pg). Neo4j ({{ ms("R8", "neo4j", "idx") }} ms) też czyta gotowe relacje `SHIPS_TO`, ale jego operator `SHORTEST` okazał się wolniejszy od `$graphLookup`.

**Aktualizacja (U).** Żaden SZBD nie wygrywa wszystkich aktualizacji. MySQL jest najszybszy w U1 i U6, a w U5 remisuje z PostgreSQL ({{ ms("U5", "mysql", "idx") }} ms wobec {{ ms("U5", "pg", "idx") }} ms). InnoDB zmienia wiersz w miejscu w indeksie klastrowym, a w indeksach pomocniczych tylko wpisy, których klucz się zmienia: w U1 wpis IX2, w U6 żaden. PostgreSQL zapisuje nową wersję wiersza i nowe wpisy we wszystkich indeksach tabeli, bo zmieniana kolumna `status_` występuje w predykacie indeksu częściowego `order_awaiting_payment__idx` (U1) albo ograniczenia EXCLUDE (U6), co wyklucza aktualizację HOT (heap-only tuple), czyli nową wersję wiersza bez nowych wpisów w indeksach. To wyjaśnienie wynika ze schematu, bo planów zapisów nie zapisujemy (rozdz. M3). W U6 PostgreSQL jest najwolniejszy: {{ ms("U6", "pg", "idx") }} ms wobec {{ ms("U6", "mysql", "idx") }} ms w MySQL. Przy L MongoDB wygrywa U3 i U4, w których jedna operacja na dokumencie zmienia razem z nim dane osadzone.

**Usuwanie (D).** W D5 najszybszy jest MongoDB ({{ ms("D5", "mongo", "idx") }} ms): usunięcie dokumentu zamówienia usuwa od razu jego rezerwacje, kody i płatności, a PostgreSQL ({{ ms("D5", "pg", "idx") }} ms) i MySQL usuwają wiersze z siedmiu tabel (@fig:D5). W D4 MongoDB jest najwolniejszy, bo `$lookup` szuka zamówień osobno dla każdego klienta zamiast jednego antyzłączenia.

{{ fig("R3", "R3 (10 najbliższych automatów z wolną skrytką): średni czas z 3 przebiegów, IDX, odcinki min–max, gdy rozrzut wystaje poza znacznik, ×n: krotność względem najszybszego przy L", "12cm") }}

{{ fig("R8", "R8 (automaty osiągalne w ≤ 3 przesyłkach): średni czas z 3 przebiegów, IDX, odcinki min–max, gdy rozrzut wystaje poza znacznik, ×n: krotność względem najszybszego przy L", "12cm") }}

{{ plan("R3", "pg", "L", "Wyciąg z planu R3 w PostgreSQL, L, IDX, pierwszy zestaw parametrów (rows: wiersze na wykonanie, loops: liczba wykonań)", ("idx",), 7) }}

{{ plan("R3", "mysql", "L", "Wyciąg z planu R3 w MySQL, L, IDX, pierwszy zestaw parametrów", ("idx",), 6) }}

{{ plan("R8", "pg", "L", "Wyciąg z planu R8 w PostgreSQL przy rozmiarze L, IDX: przesyłka, zamówienie, dwie rezerwacje (nadania i odbioru) i dwie skrytki", ("idx",), 9) }}

{{ fig("D5", "D5 (stare anulowane zamówienia z zależnymi wierszami): średni czas z 3 przebiegów, IDX, odcinki min–max, gdy rozrzut wystaje poza znacznik, ×n: krotność względem najszybszego przy L", "12cm") }}

## Rozmiar danych i model danych

Przy 20 razy większym zbiorze scenariusze ze stałą liczbą operacji wyszukiwanych po kluczu lub indeksie (C1–C5, R1, R2, R4, U1, U2, U4, U5, D1, D2) zmieniają czas od S do L w zakresie {{ growths(("C1", "C2", "C3", "C4", "C5", "R1", "R2", "R4", "U1", "U2", "U4", "U5", "D1", "D2")) }} raza, a większość z nich prawie wcale. Najbardziej rosną U4 i U1 w PostgreSQL ({{ growth("U4", "pg") }} i {{ growth("U1", "pg") }} raza) oraz R2 w MySQL ({{ growth("R2", "mysql") }} raza). Do tej grupy należy też R8 ({{ growths(("R8",)) }} raza), choć liczba połączeń między automatami rośnie z rozmiarem danych. Odczyty z przedziału czasu R5–R7 i zapisy zbiorowe, które zmieniają wszystkie pasujące wiersze (C6, U3, U6, D3 i D5), rosną razem z liczbą rekordów, od S do L {{ growths(("R5", "R6", "R7", "C6", "U3", "U6", "D3", "D5")) }} raza, a R3, D4 i D6 rosną różnie w zależności od SZBD. W scenariuszach z 1000 krótkich transakcji (C3, C4, U2, D2) czas wyznacza głównie trwały zapis dziennika transakcji na dysk przy zatwierdzeniu, więc zależy od dysku stanowiska. Kolejność SZBD jest w nich taka sama przy S, M i L, więc na inne stanowiska przenosimy ją, a nie czasy bezwzględne.

Przy 20 razy większym zbiorze czas R3 rośnie {{ growth("R3", "pg") }} raza w PostgreSQL i {{ growth("R3", "mongo") }} raza w MongoDB, ale {{ growth("R3", "mysql") }} raza w MySQL i {{ growth("R3", "neo4j") }} raza w Neo4j. Automaty leżą w tych samych 40 miastach, więc przy L w promieniu 5 km jest ich około 20 razy więcej niż przy S, a z nimi skrytek do sprawdzenia. Liczba przejrzanych wierszy rośnie w planach od S do L we wszystkich SZBD (w PostgreSQL z {{ examined("R3", "pg", "idx", "S") }} do {{ examined("R3", "pg", "idx") }}, w MySQL z {{ examined("R3", "mysql", "idx", "S") }} do {{ examined("R3", "mysql", "idx") }}). D4 rośnie najbardziej w MongoDB ({{ growth("D4", "mongo") }} raza), prawie tak jak liczba klientów, bo `$lookup` szuka zamówień osobno dla każdego klienta. Zapisy zbiorowe rosną {{ growths(("C6", "U3", "U6", "D3", "D5"), ("pg", "mysql", "mongo")) }} raza w PostgreSQL, MySQL i MongoDB, a w Neo4j tylko {{ growths(("C6", "U3", "U6", "D3", "D5"), ("neo4j",)) }} raza, bo już przy S jego czasy zapisu są wielokrotnie wyższe i przeważa w nich koszt stały. Średnia krotność względem najszybszego SZBD prawie się nie zmienia między rozmiarami (@tab:summary): PostgreSQL pozostaje najszybszy, a Neo4j zmniejsza dystans.

@Tab:models zestawia trzy scenariusze, w których najwyraźniej działa model danych. W R1 osadzenie nie pomaga MongoDB, bo nazwa i adres automatu leżą w osobnej kolekcji. W D2 jeden dokument zastępuje wiersze sześciu tabel, ale MongoDB i tak przegrywa z PostgreSQL. W R8 modele dokumentowy i grafowy czytają gotowe połączenia, a relacyjny wylicza je złączeniami. Porównujemy modele wymienione w regulaminie (relacyjny, dokumentowy i grafowy; ocena 4.0, p. 1), każdy w swoim SZBD (ograniczenia porównania: rozdz. 11.3). Przewaga MongoDB w R8 wynika po części z gotowych połączeń `shipLinks`, czyli denormalizacji, której schemat relacyjny nie ma.

{{ dataset("models", "Model danych a wynik: średnie czasy R1, D2 i R8 przy rozmiarze L, konfiguracja IDX") }}
