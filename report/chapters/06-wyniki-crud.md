# Wyniki CRUD

## Średnie czasy dla rozmiarów S, M i L

@Tab:crud-means podaje średni czas 26 scenariuszy podstawowych w konfiguracji IDX dla trzech rozmiarów. @Fig:heatmap-L pokazuje te same wyniki przy rozmiarze L jako krotność czasu najszybszego SZBD w scenariuszu, a @tab:summary-L je podsumowuje.

{{ dataset("crud-means", "Średni czas z 3 przebiegów [ms], IDX, rozmiary S, M i L; pogrubienie: najszybszy SZBD przy L") }}

{{ fig("heatmap-L", "Czas scenariuszy CRUD przy rozmiarze L jako krotność czasu najszybszego SZBD (×1), konfiguracja IDX; skala logarytmiczna", "10.5cm") }}

{{ dataset("summary-L", "Liczba scenariuszy, w których SZBD jest najszybszy, i średnia geometryczna krotności przy rozmiarze L, konfiguracja IDX") }}

PostgreSQL jest najszybszy w większości scenariuszy i ma najmniejszą średnią krotność. Neo4j nie wygrywa żadnego scenariusza podstawowego. Każdy wiersz to u niego węzeł z relacjami, więc odczyt przechodzi po relacjach zamiast czytać kolejne wiersze tabeli, a zapis tworzy węzeł i relacje. Dodatkowo każdy przebieg zapisu startuje na świeżej JVM i obejmuje kompilację zapytań Cypher (p. 11.3).

## Wyniki według operacji

@Tab:winners wskazuje najszybszy SZBD w każdym scenariuszu podstawowym przy rozmiarze L.

{{ dataset("winners", "Najszybszy SZBD według operacji: scenariusze, które wygrywa, rozmiar L, konfiguracja IDX") }}

**Tworzenie (C).** C1–C5 wykonują stałą liczbę operacji, więc ich czas nie rośnie z rozmiarem danych. C6 nalicza opłaty wszystkim zaległym rezerwacjom, których przybywa z rozmiarem. W C2 MongoDB ({{ ms("C2", "mongo", "idx") }} ms) jest wolniejszy od PostgreSQL ({{ ms("C2", "pg", "idx") }} ms), bo wpis dziennika drzwi jest osadzony w dokumencie zamówienia: zamiast wstawić mały wiersz, MongoDB zmienia dokument operacją `$push`.

**Odczyt (R).** Największą rozpiętość ma odczyt przestrzenny R3 (@fig:R3): wszystkie SZBD znajdują automaty w promieniu przez indeks przestrzenny, ale tylko PostgreSQL sprawdza wolną skrytkę indeksem GiST ograniczenia EXCLUDE i czyta wyłącznie rezerwacje nakładające się na okno. MySQL czyta wszystkie rezerwacje skrytki przez B-drzewo, a Neo4j filtruje rozmiar skrytki dopiero po przejściu relacji. Przy L daje to {{ ms("R3", "pg", "idx") }} ms w PostgreSQL wobec {{ ms("R3", "mysql", "idx") }} ms w MySQL.

{{ fig("R3", "R3 (10 najbliższych automatów z wolną skrytką): średni czas z 3 przebiegów, konfiguracja IDX, S, M i L, wąsy min–max; skala logarytmiczna", "12cm") }}

W R8 (zasięg sieci przesyłek, @fig:R8) wygrywa MongoDB ({{ ms("R8", "mongo", "idx") }} ms): `$graphLookup` przechodzi po gotowej kolekcji połączeń `shipLinks`. PostgreSQL ({{ ms("R8", "pg", "idx") }} ms) i MySQL wyznaczają połączenia w każdym kroku rekurencyjnego CTE ze złączenia sześciu tabel. Neo4j ({{ ms("R8", "neo4j", "idx") }} ms) też czyta gotowe relacje `SHIPS_TO`, ale jego operator `SHORTEST` okazał się wolniejszy od `$graphLookup`.

{{ fig("R8", "R8 (automaty osiągalne po połączeniach przesyłek): średni czas z 3 przebiegów, konfiguracja IDX, S, M i L, wąsy min–max", "12cm") }}

**Aktualizacja (U).** Żaden SZBD nie wygrywa wszystkich aktualizacji. MySQL jest najszybszy w U1 i U6, bo InnoDB zmienia tylko wiersz w indeksie klastrowym, a w U5 prawie remisuje z PostgreSQL ({{ ms("U5", "mysql", "idx") }} ms wobec {{ ms("U5", "pg", "idx") }} ms). W U6 PostgreSQL ({{ ms("U6", "pg", "idx") }} ms wobec {{ ms("U6", "mysql", "idx") }} ms w MySQL) zapisuje nową wersję wiersza i nowe wpisy we wszystkich indeksach tabeli, bo zmieniana kolumna `status_` występuje w predykacie ograniczenia EXCLUDE, co wyklucza aktualizację HOT. MongoDB wygrywa U3 i U4, w których jedna operacja na dokumencie zmienia razem z nim dane osadzone.

**Usuwanie (D).** W D5 najszybszy jest MongoDB ({{ ms("D5", "mongo", "idx") }} ms): usunięcie dokumentu zamówienia usuwa od razu jego rezerwacje, kody i płatności, a PostgreSQL ({{ ms("D5", "pg", "idx") }} ms) i MySQL usuwają wiersze z siedmiu tabel (@fig:D5). W D4 MongoDB jest najwolniejszy, bo `$lookup` szuka zamówień osobno dla każdego klienta zamiast jednego antyzłączenia.

{{ fig("D5", "D5 (stare anulowane zamówienia z zależnymi wierszami): średni czas z 3 przebiegów, konfiguracja IDX, S, M i L, wąsy min–max; skala logarytmiczna", "12cm") }}

## Rozmiar danych i model danych

Scenariusze ze stałą liczbą operacji wyszukiwanych po kluczu lub indeksie (C1–C5, R1, R2, R4, U1, U2, U4, U5, D1, D2) mają czas prawie niezależny od rozmiaru. Odczyty okien czasu R5–R7 i zapisy zbiorowe C6, U3, U6, D3 i D5 rosną prawie liniowo z liczbą rekordów (wykładniki skalowania: rozdz. M6). W scenariuszach z 1000 krótkich transakcji (C3, C4, U2, D2) czas wyznacza głównie trwały zapis dziennika przy zatwierdzeniu, więc zależy od dysku stanowiska. Kolejność SZBD jest w nich taka sama przy S, M i L, więc z nich przenosimy kolejność SZBD, a nie czasy bezwzględne (rozdz. M6).

@Tab:models zestawia trzy scenariusze, w których najwyraźniej działa model danych. W R1 osadzenie nie pomaga MongoDB, bo nazwa i adres automatu leżą w osobnej kolekcji. W D2 jeden dokument zastępuje wiersze sześciu tabel, ale MongoDB i tak przegrywa z PostgreSQL. W R8 modele dokumentowy i grafowy czytają gotowe połączenia, a relacyjny wylicza je złączeniami.

{{ dataset("models", "Model danych a wynik: średnie czasy R1, D2 i R8 przy rozmiarze L, konfiguracja IDX") }}
