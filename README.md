# Bagażomat

Projekt z przedmiotu Zaawansowane Technologie Bazodanowe na Politechnice Krakowskiej. Porównujemy operacje CRUD w PostgreSQL, MySQL, MongoDB i Neo4j na wspólnym zbiorze danych sieci przechowalni bagażu.

Zespół: Anton Gorokh ([yozukku](https://github.com/yozukku)) i Tomasz Gruszka ([TomTee557](https://github.com/TomTee557)).

`make help` wyświetla dostępne polecenia. `make check` uruchamia kontrole repozytorium i wymaga Pythona 3.

Po sklonowaniu uruchom `git config core.hooksPath tools/hooks`, aby włączyć kontrolę komunikatów commitów.

## Aplikacja

Aplikacja „Kwit” (`app/`) obsługuje sieć skrytek: przechowanie bagażu z kodem i przedłużeniem, wysyłkę paczki do innego punktu i odbiór paczki po numerze telefonu. Najpierw zdefiniowaliśmy jej funkcje, potem wybraliśmy dla niej PostgreSQL (JSON i pozycja geograficzna). Kod aplikacji zna tylko porty operacji dziedziny, a PostgreSQL jest jedynym adapterem. Do porównania silników wybraliśmy przypadki użycia, które obsługują wszystkie cztery bazy. `make app-up` uruchamia całość, a `http://localhost:5173` otwiera aplikację (konta `anna` i `jan`, hasło `demo`). Wolumen bazy z wcześniejszej wersji nie przejdzie walidacji Flyway, bo migracje V1 i V2 się zmieniły; usuń go poleceniem `docker compose -p ztb-app -f compose.app.yaml down -v`. Szczegóły są w [opisie stosu](docs/STACK.md).

[Model relacyjny](docs/design/schema.sql) · [Reguły obsługi](docs/design/NOTES.md) · [Harmonogram](report/chapters/12-harmonogram.md)

## Środowisko pomiarowe

Na hoście ARM64 z Docker Compose uruchom `make up ENGINE=pg`, a następnie `make ping ENGINE=pg`. Dostępne silniki to `pg`, `mysql`, `mongo` i `neo4j`. Przed zmianą silnika zatrzymaj bieżący przez `make down ENGINE=pg`. Bazy są dostępne wewnątrz sieci Compose.

`docker/copy-volume SOURCE_VOLUME TARGET_VOLUME auto` kopiuje zawartość jednego zatrzymanego woluminu do drugiego i zastępuje zawartość docelową. Tryb `always` wymaga kopii reflink, a `never` wymusza pełną kopię.

## Zapytania scenariuszy

Tabela prowadzi od scenariusza do miejsca w kodzie, w którym zdefiniowano tekst jego zapytania dla danego SZBD; odnośniki z numerami to kolejne fragmenty, z których scenariusz składa instrukcje. Pełne teksty instrukcji z parametrami są też w [katalogu scenariuszy](docs/bench/scenarios.md), a tabelę odświeża `tools/check-queries --write`.

<!-- zapytania:start -->
| Id | Scenariusz | PostgreSQL | MySQL | MongoDB | Neo4j |
|---|---|---|---|---|---|
| C1 | rejestracja 10 000 klientów | [SQL](bench/scenarios/create/customers.py#L10-L14) | [SQL](bench/scenarios/create/customers.py#L15-L18) | [MQL](bench/scenarios/create/customers.py#L19-L20) | [Cypher](bench/scenarios/create/customers.py#L21-L25) |
| C2 | 100 000 nieudanych otwarć skrytek | [SQL](bench/scenarios/create/door_journal.py#L15-L19) | [SQL](bench/scenarios/create/door_journal.py#L20-L23) | [MQL](bench/scenarios/create/door_journal.py#L24-L27) | [Cypher](bench/scenarios/create/door_journal.py#L28-L32) |
| C3 | rezerwacja skrytki ×1000 | [SQL](bench/scenarios/create/booking.py#L18-L55) | [SQL](bench/scenarios/create/booking.py#L56-L92) | [MQL](bench/scenarios/create/booking.py#L93-L106) | [Cypher](bench/scenarios/create/booking.py#L107-L136) |
| C4 | nadanie przesyłki ×1000 | [SQL](bench/scenarios/create/shipment.py#L17-L66) | [1](bench/scenarios/create/shipment.py#L67-L92) [2](bench/scenarios/create/booking.py#L56-L69) [3](bench/scenarios/create/booking.py#L82-L87) | [MQL](bench/scenarios/create/shipment.py#L93-L118) | [Cypher](bench/scenarios/create/shipment.py#L119-L169) |
| C5 | synchronizacja 10 000 klientów, upsert | [SQL](bench/scenarios/create/upsert.py#L12-L18) | [SQL](bench/scenarios/create/upsert.py#L19-L24) | [MQL](bench/scenarios/create/upsert.py#L25-L27) | [Cypher](bench/scenarios/create/upsert.py#L28-L33) |
| C6 | naliczenie opłat za przetrzymanie | [SQL](bench/scenarios/create/overstay.py#L8-L17) | [SQL](bench/scenarios/create/overstay.py#L18-L30) | [MQL](bench/scenarios/create/overstay.py#L31-L46) | [Cypher](bench/scenarios/create/overstay.py#L47-L60) |
| R1 | szczegóły zamówienia | [SQL](bench/scenarios/read/order_detail.py#L26-L45) | [SQL](bench/scenarios/read/order_detail.py#L26-L45) | [MQL](bench/scenarios/read/order_detail.py#L46-L56) | [Cypher](bench/scenarios/read/order_detail.py#L57-L65) |
| R2 | 3. strona „Moich rezerwacji” | [SQL](bench/scenarios/read/customer_orders.py#L9-L15) | [SQL](bench/scenarios/read/customer_orders.py#L9-L15) | [MQL](bench/scenarios/read/customer_orders.py#L16-L18) | [Cypher](bench/scenarios/read/customer_orders.py#L19-L24) |
| R3 | 10 najbliższych automatów z wolną skrytką | [SQL](bench/scenarios/read/nearby_lockers.py#L13-L27) | [SQL](bench/scenarios/read/nearby_lockers.py#L28-L44) | [MQL](bench/scenarios/read/nearby_lockers.py#L45-L65) | [Cypher](bench/scenarios/read/nearby_lockers.py#L66-L82) |
| R4 | przesyłki do odbioru według telefonu | [SQL](bench/scenarios/read/incoming_shipments.py#L15-L22) | [SQL](bench/scenarios/read/incoming_shipments.py#L15-L22) | [MQL](bench/scenarios/read/incoming_shipments.py#L23-L36) | [Cypher](bench/scenarios/read/incoming_shipments.py#L37-L41) |
| R5 | ranking automatów z 30 dni | [SQL](bench/scenarios/read/locker_ranking.py#L8-L18) | [SQL](bench/scenarios/read/locker_ranking.py#L8-L18) | [MQL](bench/scenarios/read/locker_ranking.py#L19-L28) | [Cypher](bench/scenarios/read/locker_ranking.py#L29-L35) |
| R6 | przychód automatów w miesiącu | [SQL](bench/scenarios/read/locker_revenue.py#L16-L23) | [SQL](bench/scenarios/read/locker_revenue.py#L16-L23) | [MQL](bench/scenarios/read/locker_revenue.py#L24-L36) | [Cypher](bench/scenarios/read/locker_revenue.py#L37-L43) |
| R7 | otwarcia i błędy drzwi z 24 h | [SQL](bench/scenarios/read/door_activity.py#L15-L23) | [SQL](bench/scenarios/read/door_activity.py#L24-L32) | [MQL](bench/scenarios/read/door_activity.py#L33-L44) | [Cypher](bench/scenarios/read/door_activity.py#L45-L50) |
| R8 | automaty osiągalne w ≤ 3 przesyłkach | [SQL](bench/scenarios/read/ship_reach.py#L17-L41) | [1](bench/scenarios/read/ship_reach.py#L17-L27) [2](bench/scenarios/read/ship_reach.py#L42-L55) | [MQL](bench/scenarios/read/ship_reach.py#L56-L66) | [Cypher](bench/scenarios/read/ship_reach.py#L67-L71) |
| U1 | zakończenie 5000 opłaconych zamówień | [SQL](bench/scenarios/update/closing.py#L5-L8) | [SQL](bench/scenarios/update/closing.py#L9-L12) | [MQL](bench/scenarios/update/closing.py#L13-L16) | [Cypher](bench/scenarios/update/closing.py#L17-L22) |
| U2 | nadanie paczki kodem ×1000 | [SQL](bench/scenarios/update/redemption.py#L18-L43) | [SQL](bench/scenarios/update/redemption.py#L44-L62) | [MQL](bench/scenarios/update/redemption.py#L64-L77) | [Cypher](bench/scenarios/update/redemption.py#L78-L90) |
| U3 | anulowanie nieopłaconych po terminie | [SQL](bench/scenarios/update/expiry.py#L5-L15) | [SQL](bench/scenarios/update/expiry.py#L16-L24) | [MQL](bench/scenarios/update/expiry.py#L26-L32) | [Cypher](bench/scenarios/update/expiry.py#L33-L46) |
| U4 | wyłączenie 20 automatów z użytku | [SQL](bench/scenarios/update/decommission.py#L13-L29) | [SQL](bench/scenarios/update/decommission.py#L30-L37) | [MQL](bench/scenarios/update/decommission.py#L38-L50) | [Cypher](bench/scenarios/update/decommission.py#L51-L66) |
| U5 | zmiana telefonu odbiorcy ×5000 | [SQL](bench/scenarios/update/correction.py#L8-L12) | [SQL](bench/scenarios/update/correction.py#L13-L17) | [MQL](bench/scenarios/update/correction.py#L18-L20) | [Cypher](bench/scenarios/update/correction.py#L21-L25) |
| U6 | unieważnienie przeterminowanych kodów | [SQL](bench/scenarios/update/revocation.py#L4-L5) | [1](bench/scenarios/update/revocation.py#L4) [2](bench/scenarios/update/revocation.py#L6) | [MQL](bench/scenarios/update/revocation.py#L8-L18) | [Cypher](bench/scenarios/update/revocation.py#L19-L29) |
| D1 | usunięcie 1000 wpisów dziennika otwarć | [SQL](bench/scenarios/delete/journal.py#L8) | [SQL](bench/scenarios/delete/journal.py#L9) | [1](bench/scenarios/delete/journal.py#L13) [2](bench/scenarios/delete/journal.py#L36-L42) [3](bench/scenarios/delete/journal.py#L63) | [Cypher](bench/scenarios/delete/journal.py#L10) |
| D2 | usunięcie 1000 zamówień z zależnymi | [SQL](bench/scenarios/delete/orders.py#L14-L26) | [SQL](bench/scenarios/delete/orders.py#L27-L39) | [MQL](bench/scenarios/delete/orders.py#L40-L41) | [Cypher](bench/scenarios/delete/orders.py#L42-L53) |
| D3 | usunięcie wpisów dziennika starszych niż 540 dni | [1](bench/scenarios/delete/journal.py#L8) [2](bench/scenarios/delete/journal.py#L11) | [1](bench/scenarios/delete/journal.py#L9) [2](bench/scenarios/delete/journal.py#L11) | [1](bench/scenarios/delete/journal.py#L13) [2](bench/scenarios/delete/journal.py#L36-L64) | [1](bench/scenarios/delete/journal.py#L10) [2](bench/scenarios/delete/journal.py#L12) |
| D4 | usunięcie klientów bez zamówień | [1](bench/scenarios/delete/purge.py#L10-L12) [2](bench/scenarios/delete/purge.py#L20) [3](bench/scenarios/delete/purge.py#L356) | [1](bench/scenarios/delete/purge.py#L10-L12) [2](bench/scenarios/delete/purge.py#L21) [3](bench/scenarios/delete/purge.py#L358) | [1](bench/scenarios/delete/purge.py#L7) [2](bench/scenarios/delete/purge.py#L13-L18) [3](bench/scenarios/delete/purge.py#L342-L344) [4](bench/scenarios/delete/purge.py#L360) | [1](bench/scenarios/delete/purge.py#L19) [2](bench/scenarios/delete/purge.py#L22) |
| D5 | usunięcie starych anulowanych zamówień z zależnymi | [1](bench/scenarios/delete/purge.py#L24) [2](bench/scenarios/delete/orders.py#L14-L26) | [1](bench/scenarios/delete/purge.py#L24) [2](bench/scenarios/delete/orders.py#L27-L39) | [1](bench/scenarios/delete/purge.py#L8) [2](bench/scenarios/delete/purge.py#L26) [3](bench/scenarios/delete/purge.py#L219-L220) [4](bench/scenarios/delete/purge.py#L342-L344) [5](bench/scenarios/delete/purge.py#L376) | [1](bench/scenarios/delete/purge.py#L25) [2](bench/scenarios/delete/orders.py#L42-L53) |
| D6 | usunięcie nieużywanych automatów ze skrytkami | [1](bench/scenarios/delete/purge.py#L28-L35) [2](bench/scenarios/delete/purge.py#L49-L53) | [1](bench/scenarios/delete/purge.py#L28-L35) [2](bench/scenarios/delete/purge.py#L54-L58) | [1](bench/scenarios/delete/purge.py#L7) [2](bench/scenarios/delete/purge.py#L36-L45) [3](bench/scenarios/delete/purge.py#L342-L344) [4](bench/scenarios/delete/purge.py#L392) | [1](bench/scenarios/delete/purge.py#L46-L48) [2](bench/scenarios/delete/purge.py#L59-L63) |
| J1 | dopisanie 10 000 zdarzeń audytu | [SQL](bench/scenarios/json/append.py#L16-L20) | [SQL](bench/scenarios/json/append.py#L21-L24) | [MQL](bench/scenarios/json/append.py#L25-L27) | — |
| J2 | RODO art. 15: zdarzenia osoby | [SQL](bench/scenarios/json/person_events.py#L23-L28) | [SQL](bench/scenarios/json/person_events.py#L29-L35) | [MQL](bench/scenarios/json/person_events.py#L36-L42) | — |
| J3 | zdarzenia według kluczy JSON | [SQL](bench/scenarios/json/actor_keys.py#L5-L11) | [SQL](bench/scenarios/json/actor_keys.py#L12-L18) | [MQL](bench/scenarios/json/actor_keys.py#L19-L27) | — |
| J4 | zdarzenia anulowania w tablicy zmian | [SQL](bench/scenarios/json/status_changes.py#L17-L23) | [SQL](bench/scenarios/json/status_changes.py#L24-L31) | [MQL](bench/scenarios/json/status_changes.py#L32-L37) | — |
| J5 | RODO art. 17: pseudonimizacja | [1](bench/scenarios/json/pseudonymise.py#L13-L18) [2](bench/scenarios/json/pseudonymise.py#L26-L32) | [1](bench/scenarios/json/pseudonymise.py#L19-L25) [2](bench/scenarios/json/pseudonymise.py#L33-L37) [3](bench/scenarios/json/pseudonymise.py#L146) | [MQL](bench/scenarios/json/pseudonymise.py#L38-L48) | — |
| J6 | usuwanie zdarzeń starszych niż 18 mies. | [SQL](bench/scenarios/json/retention.py#L7-L8) | [1](bench/scenarios/json/retention.py#L7) [2](bench/scenarios/json/retention.py#L9) | [MQL](bench/scenarios/json/retention.py#L10-L11) | — |
<!-- zapytania:end -->
