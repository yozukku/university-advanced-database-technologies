# Cel, zakres i przypadek biznesowy

## Bagażomat i wybór SZBD dla aplikacji

Bagażomat to wymyślona sieć automatów ze skrytkami bagażowymi na dworcach, lotniskach i w centrach miast. Najpierw określiliśmy funkcje aplikacji. Klient znajduje automat na mapie i rezerwuje skrytkę rozmiaru S, M lub L na wybrany czas. Płaci, dostaje kod dostępu i otwiera skrytkę zdalnie z telefonu, także w trakcie przechowania, a przechowanie może przedłużyć o pełne doby. Może też wysłać paczkę do innego automatu, a odbiorca wskazany numerem telefonu odbiera ją własnym kodem. Każde otwarcie drzwiczek trafia do dziennika otwarć, a każda zmiana zamówienia do historii zdarzeń.

Z tych funkcji wynikają wymagania wobec bazy. Rezerwacje jednej skrytki nie mogą nakładać się w czasie. Wyszukiwanie najbliższych automatów potrzebuje danych przestrzennych. Historia zdarzeń ma zmienną strukturę, więc pasuje do JSON. Dlatego aplikację zbudowaliśmy na PostgreSQL: ograniczenie EXCLUDE blokuje podwójną rezerwację, PostGIS przechowuje położenie automatu, a `jsonb` historię zdarzeń.

Funkcje te realizuje Kwit — aplikacja kliencka sieci Bagażomat (rozdz. 4). Jej logika nie zależy od SZBD: kod aplikacji zna tylko porty operacji dziedziny, więc inny SZBD wymaga implementacji tych samych portów. Zaimplementowaliśmy tylko adapter PostgreSQL. Do porównania czterech SZBD wybraliśmy więc te przypadki użycia aplikacji i raporty sieci, które wszystkie cztery systemy wykonują na tych samych danych. Scenariusze JSON wykonują trzy z nich, bo Neo4j nie przechowuje zagnieżdżonych map (rozdz. 8).

## Cel i zakres pracy

Celem jest porównanie operacji CRUD w dwóch relacyjnych SZBD (PostgreSQL 17, MySQL 8.4 LTS) i dwóch nierelacyjnych (dokumentowy MongoDB 8.0, grafowy Neo4j 5.26 Community) na jednym zbiorze danych w trzech rozmiarach oraz rekomendacja SZBD dla Bagażomatu. Testy wielu równoczesnych klientów, replikacja i sharding są poza zakresem pomiarów. @Tab:zakres wskazuje, gdzie sprawozdanie realizuje każde wymaganie regulaminu[^regulamin].

| Ocena | Wymaganie regulaminu | Realizacja | Rozdz. |
|---|---|---|---|
| 3.0 | Cel i zakres pracy | cel, zakres i przypadek biznesowy | 1 |
| 3.0 | Opis SZBD, zalety i wady, udogodnienia i ograniczenia, obszary biznesowe | 4 SZBD, tabele porównawcze | 2 |
| 3.0 | Awaryjność, bezpieczeństwo, migracje, integracje, skalowalność | tabela teoretyczna | 2 |
| 3.0, 4.0 | Zbiór danych, co najmniej 10 tabel relacyjnych | 13 tabel, diagram ER | 3 |
| 3.0 | Aplikacja testowa: wymagania, technologie, działanie | aplikacja testowa i aplikacja Kwit | 4 |
| 3.0, 4.0 | Co najmniej 24 scenariusze, po 6 na operację CRUD, średnia z 3 prób | 26 scenariuszy CRUD i 6 JSON, średnia z 3 przebiegów | 5 |
| 3.0, 4.0 | Cztery SZBD; mały, średni i duży zbiór (np. 10 tys., 100 tys. i 1 mln rekordów na 3.0, 500 tys., 1 mln i 10 mln na 4.0) | rozmiary S, M i L: 500 tys., 1 mln i 10 mln rekordów | 3, 6 |
| 3.0 | Wyniki: opis i wizualizacja | tabele, wykresy i ich omówienie; prezentacja | 6–9 |
| 4.0 | Co najmniej dwa modele danych | relacyjny, dokumentowy, grafowy | 3, 6.3, 11 |
| 4.0 | Indeksy, porównanie przed i po, analiza EXPLAIN | konfiguracje BASE i IDX, plany | 7 |
| 4.0 | Rozszerzona analiza wyników i wnioski | mechanizm wybranych wyników | 6–9, 11 |
| 5.0 | Dane półstrukturalne (JSON) | dziennik `audit_event_` | 8 |
| 5.0 | Hipoteza badawcza | H1 o indeksach | 9 |
| 5.0 | Automatyzacja testów i generowania wyników | jedno polecenie `make full` | 10 |
| — | Harmonogram i podział prac | zjazdy i zadania autorów | 12 |

: Wymagania regulaminu i ich realizacja w sprawozdaniu {#tab:zakres}

Szczegóły, pełne tabele wyników, wykresy pozostałych scenariuszy i teksty zapytań wybranych scenariuszy zawiera osobny dokument „Materiały dodatkowe” (rozdz. M1–M9). Kod źródłowy jest w repozytorium projektu.

[^regulamin]: Politechnika Krakowska, „Zaawansowane technologie baz danych – Regulamin zajęć”, rok akademicki 2026/27, studia niestacjonarne, §3.
