# Aplikacja testowa i aplikacja Bagażomat

Projekt ma dwie aplikacje. Aplikacja testowa (katalog `bench/`) generuje dane, ładuje je do czterech SZBD, mierzy scenariusze i buduje wyniki. Aplikacja Bagażomat (katalog `app/`) realizuje przypadek biznesowy na PostgreSQL.

## Wymagania

@Tab:wymagania zestawia wymagania funkcjonalne i niefunkcjonalne obu aplikacji.

| Rodzaj | Aplikacja testowa | Aplikacja Bagażomat |
|---|---|---|
| Funkcjonalne | generowanie i kontrola danych; ładowanie czterech SZBD i kontrola równości 13 tabel; migawki BASE i IDX; pomiar 32 scenariuszy; plany EXPLAIN; wykresy, ocena H1 i dokumenty | logowanie Keycloak; wyszukiwanie automatu na liście i mapie; rezerwacja skrytki; symulowana płatność i PIN; „Moje rezerwacje”; anulowanie ze zwrotem; zdalne otwarcie skrytki; przesyłka do odbioru; historia zamówienia |
| Niefunkcjonalne | powtarzalność (stałe ziarno generatora i stała data odniesienia); jedna baza naraz z limitem 6 CPU i 8 GB; limit przebiegu 600 s; wznawianie przerwanego pomiaru; host potrzebuje tylko Dockera i make | interfejs po polsku; układ dla telefonu i komputera; klient widzi tylko swoje dane; PIN tylko jako skrót HMAC; reguły rezerwacji w bazie; zdarzenie historii w tej samej transakcji co zmiana |

: Wymagania funkcjonalne i niefunkcjonalne obu aplikacji {#tab:wymagania}

## Technologie i narzędzia

Aplikacja testowa działa w Pythonie 3.13 (zależności: uv). Backend Bagażomatu to Java 21, Spring Boot 4.1 ze Spring Data JPA, Hibernate i Flyway, a frontend to React z TypeScript, Vite i MapLibre GL. Logowanie obsługuje Keycloak 26.4. Sprawozdanie buduje Pandoc z LibreOffice. @Tab:biblioteki wymienia najważniejsze biblioteki, a pełną listę z wersjami podaje rozdz. M3.

| Biblioteka | Wersja | Zastosowanie |
|---|---|---|
| psycopg, mysql-connector-python, pymongo, neo4j | 3.3.9, 26.10.0, 4.19.0, 6.4.1 | sterowniki czterech SZBD w aplikacji testowej |
| Faker, NumPy, pyarrow, DuckDB | 40.54.0, 2.5.5, 26.0.1, 2.0.1 | generowanie, zapis i kontrola danych |
| docker (Python) | 7.1.0 | sterowanie kontenerami baz i migawkami |
| matplotlib, python-pptx | 3.11.2, 1.0.2 | wykresy i prezentacja |
| spring-boot-starter-data-jpa, spring-boot-starter-flyway | 4.1.3 | dostęp do danych i migracje schematu |
| spring-boot-starter-security-oauth2-resource-server | 4.1.3 | weryfikacja tokenów Keycloak |
| react, react-router, @tanstack/react-query | 19.3.1, 8.5.1, 5.107.1 | interfejs i zapytania do API |
| maplibre-gl | 6.16.0 | mapa automatów |
| testcontainers-junit-jupiter, @playwright/test | 2.0.5, 1.65.1 | testy backendu i testy end-to-end |

: Najważniejsze biblioteki obu aplikacji {#tab:biblioteki}

## Docker Compose

Wszystko działa w Dockerze. Plik `compose.bench.yaml` ma cztery bazy z własnymi woluminami i konfiguracją oraz kontenery `runner` (pomiary) i `report` (wykresy i dokumenty). Plik `compose.app.yaml` uruchamia Bagażomat poleceniem `make app-up`: PostgreSQL z PostGIS, Keycloak, backend i frontend, z healthcheckami i kolejnością startu.

## Opis działania

Aplikacja testowa wykonuje łańcuch kroków `make`: dane → kontrola → ładowanie → weryfikacja → migawki → pomiar → plany → kontrola wyników → H1 → wykresy → dokumenty (rozdz. 10). Scenariusz to moduł Pythona z jednym zapytaniem na SZBD i wspólnym selektorem parametrów, więc każda baza dostaje te same parametry.

W Bagażomacie klient wybiera rozmiar skrytki i czas, a lista i mapa pokazują automaty z ceną i liczbą wolnych skrytek (@fig:app-punkty). Rezerwacja, płatność i otwarcie skrytki zapisują w tej samej transakcji zdarzenie `audit_event_`. Historia zamówienia pokazuje te zdarzenia (@fig:app-historia).

![Wyszukiwanie automatu: lista i mapa z ceną i liczbą wolnych skrytek](report/assets/app/punkty.png){#fig:app-punkty width=13cm}

![Szczegóły zakończonej rezerwacji z historią zamówienia z audit_event_](report/assets/app/historia.png){#fig:app-historia width=13cm}
