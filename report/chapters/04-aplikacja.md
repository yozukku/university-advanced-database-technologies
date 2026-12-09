# Aplikacja testowa i aplikacja Kwit

Projekt ma dwie aplikacje. Aplikacja testowa (katalog `bench/`) generuje dane, ładuje je do czterech SZBD, mierzy scenariusze i buduje wyniki. Kwit (katalog `app/`) to aplikacja kliencka sieci Bagażomat działająca na PostgreSQL.

## Wymagania

@Tab:wymagania zestawia wymagania funkcjonalne i niefunkcjonalne obu aplikacji. Wymagania Kwitu podajemy nazwami sekcji interfejsu.

| Rodzaj | Aplikacja testowa | Kwit |
|---|---|---|
| Funkcjonalne | generowanie i kontrola danych; ładowanie czterech SZBD i kontrola równości 13 tabel; migawki BASE i IDX; pomiar 32 scenariuszy; plany EXPLAIN; wykresy, ocena H1 i dokumenty | logowanie przez Keycloak; **Przechowaj**: wybór automatu na liście lub mapie, rozmiaru skrytki i czasu, symulowana płatność kartą lub BLIK, kod dostępu z kodem QR; **Wyślij**: paczka do innego automatu dla odbiorcy wskazanego numerem telefonu; **Odbiór** (ekran „Do odbioru”): paczki do klienta z kodem odbioru; **Moje**: skrytki i paczki klienta, zdalne otwarcie skrytki, także „Tylko coś wyjmuję” bez kończenia przechowania, przedłużenie o pełne doby, anulowanie przed włożeniem bagażu |
| Niefunkcjonalne | powtarzalność (stałe ziarno generatora i stała data odniesienia); jedna baza naraz z jednakowymi limitami zasobów; limit przebiegu 600 s; wznawianie przerwanego pomiaru; host potrzebuje tylko Dockera z Docker Compose i make | interfejs po polsku, motyw jasny i ciemny, układ dla telefonu i komputera; klient widzi tylko swoje dane, a nadawca nie widzi kodu odbiorcy; kod przechowywany tylko jako skrót HMAC; poza godzinami otwarcia automatu rezerwacja jest odrzucana; reguły rezerwacji pilnuje baza; zdarzenie historii zapisywane w tej samej transakcji co zmiana; dostęp do danych tylko przez porty dziedziny |

: Wymagania funkcjonalne i niefunkcjonalne obu aplikacji {#tab:wymagania}

## Technologie i narzędzia

Aplikacja testowa działa w Pythonie 3.13 (zależności: uv). Backend Kwitu to Java 21 i Spring Boot 4.1 ze Spring Data JPA, Hibernate i Flyway. Frontend to moduły ES budowane przez Vite 8, bez frameworka interfejsu, z mapą MapLibre GL na kafelkach OpenFreeMap. Logowanie obsługuje Keycloak 26.4 (OpenID Connect z PKCE). Sprawozdanie buduje Pandoc z LibreOffice. @Tab:biblioteki wymienia najważniejsze biblioteki, a pełną listę z wersjami podaje rozdz. M3.

| Biblioteka | Wersja | Zastosowanie |
|---|---|---|
| psycopg, mysql-connector-python, pymongo, neo4j | 3.3.9, 26.10.0, 4.19.0, 6.4.1 | sterowniki czterech SZBD w aplikacji testowej |
| Faker, NumPy, pyarrow, DuckDB | 40.54.0, 2.5.5, 26.0.1, 2.0.1 | generowanie, zapis i kontrola danych |
| docker (Python) | 7.1.0 | sterowanie kontenerami baz i migawkami |
| matplotlib, python-pptx | 3.11.2, 1.0.2 | wykresy i prezentacja |
| spring-boot-starter-data-jpa, spring-boot-starter-flyway | 4.1.3 | adapter PostgreSQL i migracje schematu |
| spring-boot-starter-webmvc, spring-boot-starter-security-oauth2-resource-server | 4.1.3 | REST API i weryfikacja tokenów Keycloak |
| postgresql (JDBC) | 42.7.14 | sterownik PostgreSQL backendu |
| oidc-client-ts | 3.5.0 | logowanie w przeglądarce |
| maplibre-gl, qrcode-generator | 6.16.0, 2.0.4 | mapa automatów i kod QR |
| vite, typescript | 8.3.8, 6.0.3 | budowanie frontendu |
| testcontainers-junit-jupiter, @playwright/test | 2.0.5, 1.65.1 | testy backendu i testy end-to-end |

: Najważniejsze biblioteki obu aplikacji {#tab:biblioteki}

## Architektura Kwitu: porty i adapter PostgreSQL

Serwisy Kwitu znają tylko porty, czyli interfejsy operacji dziedziny w pakietach funkcji, np. `LockerDirectory` (automaty z wolną skrytką blisko punktu, godziny otwarcia, taryfy), `ReservationStore` (rezerwacja, przedłużenie, kontrola nakładania), `AccessCodeStore`, `DoorJournal` (dziennik otwarć) i `AuditLog`. Jedynym adapterem jest PostgreSQL w pakiecie `postgres`: encje JPA i repozytoria `Pg*Repository`, które implementują porty zapytaniami natywnymi. Test `PortBoundaryTests` sprawdza, że poza adapterem nie ma importów JPA, Hibernate, Spring Data ani JDBC. Inny SZBD wymagałby implementacji tych samych portów. Pomiary nie przechodzą przez Kwit: aplikacja testowa wykonuje scenariusze własnymi sterownikami każdego SZBD (@tab:biblioteki).

## Docker Compose

Wszystko działa w Dockerze. Plik `compose.bench.yaml` ma cztery bazy z własnymi woluminami i konfiguracją oraz kontenery `runner` (pomiary) i `report` (wykresy i dokumenty). Plik `compose.app.yaml` uruchamia Kwit poleceniem `make app-up`: PostgreSQL z PostGIS, Keycloak, backend i frontend, z healthcheckami i kolejnością startu.

## Opis działania

Aplikacja testowa wykonuje łańcuch kroków `make`: dane → kontrola → ładowanie → weryfikacja → migawki → pomiar → plany → kontrola wyników → H1 → wykresy → dokumenty (rozdz. 10). Scenariusz to moduł Pythona z jednym zapytaniem na SZBD i wspólnym selektorem parametrów, więc każda baza dostaje te same parametry.

Kwit ma cztery sekcje: Przechowaj, Wyślij, Odbiór i Moje. W sekcji Przechowaj klient wybiera automat, rozmiar skrytki i czas, a cena zmienia się od razu (@fig:app-przechowaj). Po płatności dostaje kod dostępu z kodem QR. W sekcji Moje otwiera skrytkę z telefonu i może przedłużyć przechowanie, a odbiorca paczki widzi w sekcji Odbiór jej kod odbioru (@fig:app-moje-odbior). Rezerwacja, płatność, otwarcie i przedłużenie zapisują w tej samej transakcji zdarzenie `audit_event_`.

![Sekcja Przechowaj: wybór automatu, rozmiaru skrytki i czasu z ceną (konto anna)](report/assets/app/przechowaj.png){#fig:app-przechowaj width=12cm}

![Sekcja Moje: bagaż w skrytce, kod dostępu z QR, przyciski Otwórz skrytkę i Przedłuż (konto anna, komputer); sekcja Odbiór: kod odbioru paczki (konto jan, telefon)](report/assets/app/moje-odbior.png){#fig:app-moje-odbior width=14.5cm}
