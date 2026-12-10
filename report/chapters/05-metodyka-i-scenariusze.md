# Metodyka i scenariusze testowe

## Stanowisko i zasady pomiaru

Pomiary wykonaliśmy na jednym komputerze: {{ stand() }}. W danej chwili działa tylko jeden kontener SZBD z limitem {{ limit("cpus") }} procesorów i {{ limit("memory") }} GiB pamięci, obok niego kontener `runner` z aplikacją testową. Woluminy Dockera nie obsługują reflinku, więc każde odtworzenie migawki jest pełną kopią plików bazy. Runner nie czeka na zapis tej kopii na dysk, więc zapis może nakładać się na przebieg zapisu i zwiększać rozrzut jego czasów. Ustawienia SZBD są wspólne: około połowy pamięci na pamięć podręczną danych, w pełni trwałe zatwierdzenie transakcji i zamrożone statystyki optymalizatora (katalog `docker/conf/` w repozytorium).

- **Rozmiary.** S, M i L to łącznie 500 000, 1 000 000 i 10 000 000 rekordów w 13 tabelach.
- **Przebiegi.** Odczyt ma jeden przebieg odrzucany i trzy mierzone. Przed każdym z trzech przebiegów zapisu runner odtwarza migawkę danych, więc każdy zapis startuje z tego samego stanu.
- **Wynik.** Czas mierzy klient od pierwszego polecenia do zatwierdzenia, dla całego scenariusza (np. 1000 rezerwacji). Komórka to para scenariusz i SZBD w danym rozmiarze i konfiguracji, a jej wynik to średnia z trzech przebiegów. Minimum i maksimum każdej komórki podaje rozdz. M7.
- **Poprawność.** Odczyt musi dać ten sam skrót wyniku we wszystkich SZBD, a zapis zmienić te same wiersze; wszystkie komórki S, M i L ten warunek spełniły. Limit przebiegu to 600 s i żadna komórka go nie przekroczyła.
- **Plany.** Plan wykonany zapisujemy dla rozmiarów S i L: `EXPLAIN ANALYZE` w PostgreSQL i MySQL, `explain("executionStats")` w MongoDB i `PROFILE` w Neo4j.
- **Wykresy.** Obie osie wykresu scenariusza, czasu i liczby rekordów, są logarytmiczne, bo czasy SZBD różnią się o kilka rzędów wielkości, a nachylenie linii pokazuje wtedy tempo wzrostu czasu z rozmiarem danych. Oś ilorazu IDX / BASE na wykresie pary jest logarytmiczna, bo przyspieszenie i spowolnienie o ten sam czynnik leżą wtedy równo daleko od 1, a ilorazy odczytów schodzą poniżej 0,001. Podpis takiego wykresu zawiera słowa „skala logarytmiczna”.

## Konfiguracje indeksów BASE i IDX

BASE to schemat w zaprojektowanej postaci: klucze, ograniczenia, indeksy, które je obsługują, oraz własne indeksy schematu, np. indeks przestrzenny automatów, indeks rezerwacji skrytki i indeksy częściowe. IDX to BASE i sześć dodanych indeksów z @tab:idx-zestaw, ten sam zestaw logiczny we wszystkich SZBD. Wszystkie scenariusze mierzymy w IDX, a scenariusze oznaczone † także w BASE: zbiory hipotezy H1 oraz dwa scenariusze UPDATE spoza nich, U3 i J5, które szukają wierszy po kluczu dodanego indeksu. Kryterium jest operacja z hipotezy, a H1 dotyczy tylko SELECT, INSERT i UPDATE, więc usunięć w BASE nie mierzymy, także D3, który szuka wierszy po kolumnie `requested_at_`, kluczu IX4. Dodane indeksy działają jednak także przy usuwaniu: kolumna „Usunięcia (tylko IDX)” w @tab:idx-zestaw wymienia usunięcia, które w IDX kasują wpisy dodanych indeksów. D3 może przy tym korzystać z IX4 przy wyszukaniu wierszy, ale planów usunięć nie zapisujemy.

| Indeks | Klucz | Przyspiesza odczyt | Utrzymują zapisy | Usunięcia (tylko IDX) |
|---|---|---|---|---|
| IX1 | telefon odbiorcy przesyłki | R4 | C4, U5 | D2, D5 |
| IX2 | status i czas utworzenia zamówienia | R5 | C3, C4, U1, U3 | D2, D5 |
| IX3 | czas utworzenia płatności | R6 | C3, C4, C6 | D2, D5 |
| IX4 | czas żądania otwarcia skrytki | R7 | C2 | D1, D2, D3, D5 |
| JX1 | e-mail i telefon w migawce aktora (JSON) | J2 | J1, J5 | J6 |
| JX2 | nazwy pól i nowe wartości w liście zmian (JSON) | J4 | J1 | J6 |

: Indeksy dodane w konfiguracji IDX {#tab:idx-zestaw}

## Scenariusze

@Tab:scenariusze zestawia 32 scenariusze: 26 podstawowych (6 C, 8 R, 6 U, 6 D) we wszystkich czterech SZBD i 6 scenariuszy JSON w PostgreSQL, MySQL i MongoDB. Liczba operacji jest taka sama dla S, M i L, a parametry wybiera wspólny selektor z danych. Opisy wszystkich scenariuszy zawiera rozdz. M4, a teksty zapytań wybranych scenariuszy w każdym SZBD rozdz. M9.

| | Tworzenie (C) | Odczyt (R) | Aktualizacja (U) | Usuwanie (D) | JSON (J) |
|---|---|---|---|---|---|
| 1 | **C1** rejestracja 10 000 klientów | **R1** szczegóły zamówienia | **U1**† zakończenie 5000 opłaconych zamówień | **D1** 1000 wpisów dziennika otwarć | **J1**† dopisanie 10 000 zdarzeń (C) |
| 2 | **C2**† 100 000 nieudanych otwarć skrytek | **R2** 3. strona „Moich rezerwacji” | **U2** nadanie paczki kodem ×1000 | **D2** 1000 zamówień z zależnymi | **J2**† RODO art. 15: zdarzenia osoby (R) |
| 3 | **C3**† rezerwacja skrytki ×1000 | **R3** 10 najbliższych automatów z wolną skrytką | **U3**† anulowanie nieopłaconych po terminie | **D3** wpisy dziennika starsze niż 540 dni | **J3** zdarzenia według kluczy JSON (R) |
| 4 | **C4**† nadanie przesyłki ×1000 | **R4**† przesyłki do odbioru według telefonu | **U4** wyłączenie 20 automatów z użytku | **D4** klienci bez zamówień | **J4**† zdarzenia anulowania w tablicy zmian (R) |
| 5 | **C5** synchronizacja 10 000 klientów (upsert: połowa nowych, połowa zmienianych) | **R5**† ranking automatów z 30 dni | **U5**† zmiana telefonu odbiorcy ×5000 | **D5** stare anulowane zamówienia z zależnymi | **J5**† RODO art. 17: pseudonimizacja (U) |
| 6 | **C6**† naliczenie opłat za przetrzymanie | **R6**† przychód automatów w miesiącu | **U6** unieważnienie przeterminowanych kodów | **D6** nieużywane automaty ze skrytkami | **J6** usuwanie zdarzeń starszych niż 18 mies. (D) |
| 7 | | **R7**† otwarcia i błędy drzwi z 24 h | | | |
| 8 | | **R8** automaty osiągalne w ≤ 3 przesyłkach | | | |

: Scenariusze testowe; † — pomiar także w konfiguracji BASE {#tab:scenariusze}

C5 liczymy do tworzenia, bo jego celem jest wstawienie nowych klientów przy synchronizacji, a zmiana już istniejących to druga gałąź tego samego polecenia upsert. Część scenariuszy to złożone odczyty i wyspecjalizowane zapisy. R1 łączy pięć tabel. R5–R7 łączą zamówienia, płatności albo otwarcia z rezerwacją i skrytką, grupują je według automatu (`GROUP BY`) i agregują (`count`, `sum`). R8 to rekurencyjne CTE po złączeniu sześciu tabel, R3 to zapytanie przestrzenne, a D4 używa antyzłączenia. U4 w jednej transakcji zmienia automaty, ich skrytki, rezerwacje i kody. D2 i D5 usuwają zamówienie z wierszami zależnymi w siedmiu tabelach, a D6 automat ze skrytkami i godzinami otwarcia. Jest to usuwanie kaskadowe wykonane jawnie, od wierszy podrzędnych do nadrzędnego, bo wszystkie klucze obce schematu mają `ON DELETE RESTRICT`. W MongoDB znika dokument zamówienia albo automatu razem z danymi osadzonymi, a w Neo4j podgraf usuwany poleceniem `DETACH DELETE`.

Hipoteza H1 (rozdz. 9) używa trzech zbiorów: H1-S to odczyty R4–R7, J2 i J4, H1-I to wstawienia C2, C3, C4, C6 i J1, a H1-U to aktualizacje U1 i U5. Zbiory ustaliliśmy przed pierwszym pomiarem.
