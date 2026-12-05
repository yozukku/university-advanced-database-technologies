# Metodyka i scenariusze testowe

## Stanowisko i zasady pomiaru

Pomiary wykonaliśmy na jednym komputerze: {{ stand() }}. W danej chwili działa tylko jeden kontener SZBD z limitem {{ limit("cpus") }} procesorów i {{ limit("memory") }} GiB pamięci, obok niego kontener `runner` z aplikacją testową. Woluminy Dockera nie obsługują reflinku, więc każde odtworzenie migawki jest pełną kopią plików bazy. Runner nie czeka na zapis tej kopii na dysk, więc zapis może nakładać się na przebieg zapisu i zwiększać rozrzut jego czasów (rozdz. M4). Ustawienia SZBD są wspólne: około połowy pamięci na pamięć podręczną danych, w pełni trwałe zatwierdzenie transakcji i zamrożone statystyki optymalizatora (rozdz. M4).

- **Rozmiary.** S, M i L to łącznie 500 000, 1 000 000 i 10 000 000 rekordów w 13 tabelach.
- **Przebiegi.** Odczyt ma jeden przebieg odrzucany i trzy mierzone. Przed każdym z trzech przebiegów zapisu runner odtwarza migawkę danych, więc każdy zapis startuje z tego samego stanu.
- **Wynik.** Czas mierzy klient od pierwszego polecenia do zatwierdzenia, dla całego scenariusza (np. 1000 rezerwacji). Komórka to para scenariusz i SZBD w danym rozmiarze i konfiguracji, a jej wynik to średnia z trzech przebiegów. Minimum, maksimum i CV każdej komórki podaje rozdz. M12.
- **Poprawność.** Odczyt musi dać ten sam skrót wyniku we wszystkich SZBD, a zapis zmienić te same wiersze. Limit przebiegu to 600 s i żadna komórka go nie przekroczyła.
- **Plany.** Plan wykonany zapisujemy dla rozmiarów S i L: `EXPLAIN ANALYZE` w PostgreSQL i MySQL, `explain("executionStats")` w MongoDB i `PROFILE` w Neo4j.
- **Wykresy.** Oś jest logarytmiczna, gdy największa średnia na wykresie jest co najmniej 50 razy większa od najmniejszej, oraz zawsze na wykresach BASE i IDX. Podpis takiego wykresu zawiera słowa „skala logarytmiczna”.

## Konfiguracje indeksów BASE i IDX

BASE to schemat w zaprojektowanej postaci: klucze, ograniczenia i indeksy, które je obsługują. IDX to BASE i sześć dodanych indeksów z @tab:idx-zestaw, ten sam zestaw logiczny we wszystkich SZBD. Wszystkie scenariusze mierzymy w IDX, a scenariusze oznaczone † także w BASE.

| Indeks | Klucz | Przyspiesza odczyt | Utrzymują zapisy |
|---|---|---|---|
| IX1 | telefon odbiorcy przesyłki | R4 | C4, U5 |
| IX2 | status i czas utworzenia zamówienia | R5 | C3, C4, U1, U3 |
| IX3 | czas utworzenia płatności | R6 | C3, C4, C6 |
| IX4 | czas żądania otwarcia skrytki | R7 | C2 |
| JX1 | e-mail i telefon w migawce aktora (JSON) | J2 | J1, J5 |
| JX2 | nazwy pól i nowe wartości w liście zmian (JSON) | J4 | J1 |

: Indeksy dodane w konfiguracji IDX {#tab:idx-zestaw}

## Scenariusze

@Tab:scenariusze zestawia 32 scenariusze: 26 podstawowych (6 C, 8 R, 6 U, 6 D) we wszystkich czterech SZBD i 6 scenariuszy JSON w PostgreSQL, MySQL i MongoDB. Liczba operacji jest taka sama dla S, M i L, a parametry wybiera wspólny selektor z danych. Pełne opisy scenariuszy zawiera rozdz. M5, a teksty zapytań każdego SZBD rozdz. M14.

| | Tworzenie (C) | Odczyt (R) | Aktualizacja (U) | Usuwanie (D) | JSON (J) |
|---|---|---|---|---|---|
| 1 | **C1** rejestracja 10 000 klientów | **R1** szczegóły zamówienia | **U1**† zamknięcie 5000 zamówień | **D1** 1000 wpisów dziennika otwarć | **J1**† dopisanie 10 000 zdarzeń (C) |
| 2 | **C2**† 100 000 wpisów dziennika drzwi | **R2** lista „Moje”, strona 3 | **U2** użycie kodu nadania ×1000 | **D2** 1000 zamówień z zależnymi | **J2**† RODO art. 15: zdarzenia osoby (R) |
| 3 | **C3**† rezerwacja skrytki ×1000 | **R3** 10 najbliższych automatów z wolną skrytką | **U3**† wygaszenie nieopłaconych zamówień | **D3** wpisy dziennika starsze niż 540 dni | **J3** istnienie kluczy JSON (R) |
| 4 | **C4**† nadanie przesyłki ×1000 | **R4**† przesyłki do odbioru według telefonu | **U4** wycofanie 20 automatów | **D4** klienci bez zamówień | **J4**† element tablicy zmian (R) |
| 5 | **C5** synchronizacja 10 000 klientów | **R5**† ranking automatów z 30 dni | **U5**† telefon odbiorcy 5000 przesyłek | **D5** stare anulowane zamówienia z zależnymi | **J5**† RODO art. 17: pseudonimizacja (U) |
| 6 | **C6**† opłaty za przetrzymanie bagażu | **R6**† przychód automatów w miesiącu | **U6** unieważnienie przeterminowanych kodów | **D6** nieużywane automaty ze skrytkami | **J6** retencja zdarzeń (D) |
| 7 | | **R7**† aktywność drzwi w oknie 24 h | | | |
| 8 | | **R8** automaty osiągalne po przesyłkach | | | |

: Scenariusze testowe; † — pomiar także w konfiguracji BASE {#tab:scenariusze}

Hipoteza H1 (rozdz. 9) używa trzech zbiorów: H1-S to odczyty R4–R7, J2 i J4, H1-I to wstawienia C2, C3, C4, C6 i J1, a H1-U to aktualizacje U1 i U5. Zbiory ustaliliśmy przed pierwszym pomiarem.
