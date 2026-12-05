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
