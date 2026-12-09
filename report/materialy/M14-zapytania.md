# Teksty zapytań

Dodatek zawiera treść wszystkich zapytań każdego SZBD dla 32 scenariuszy (rozdz. M5) oraz indeksy konfiguracji BASE i polecenia DDL indeksów IDX (rozdz. M7 i M8). Treść pochodzi z katalogu `docs/bench/scenarios.md`, który aplikacja testowa zapisuje z rejestru scenariuszy poleceniem `make catalogue`. Przy każdym scenariuszu podajemy flagi, indeks IDX i ustawienia z `bench/scenarios/ops.yaml`. Wcięcia wyrównujące skracamy do czterech spacji, a wiersze dłuższe niż 80 znaków zawijamy z dodatkowym wcięciem. Uwagi z tekstów zapytań, np. o liczbie transakcji, podajemy kursywą pod blokiem. C5 oznaczamy jako UPSERT: wstawia nowych klientów i zmienia istniejących.

Oznaczenia w zapytaniach: `%(nazwa)s` i `%s` to parametry SQL, `$nazwa` to parametry Cypher, a `:nazwa` to parametry wywołań MongoDB. `{marks}` i `{rows}` to listy znaczników, które adapter MySQL wstawia dla partii. `<…>` oznacza wartość, którą klient wylicza w mierzonej jednostce z wyniku poprzedniego kroku, albo listę pól.

Tabele od @tab:indeksy-base-postgresql do @tab:indeksy-base-neo4j podają indeksy konfiguracji BASE każdego SZBD, a @tab:indeksy-idx indeksy dodane w konfiguracji IDX.

{{ insert("catalogue") }}
