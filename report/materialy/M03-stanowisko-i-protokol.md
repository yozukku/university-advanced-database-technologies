# Protokół pomiaru

Rozdział podaje protokół przebiegów, w tym ograniczenia, które trzeba znać przy czytaniu wyników. Wszystkie kroki wykonuje aplikacja testowa w kontenerze `runner`. Stanowisko opisuje rozdz. 5 sprawozdania, a ustawienia SZBD leżą w katalogu `docker/conf/` repozytorium.

- Czas mierzy klient funkcją `time.perf_counter_ns()`, od pierwszego polecenia do pobrania ostatniego wiersza i potwierdzenia zatwierdzenia. Obejmuje więc sterownik języka Python i sieć Dockera, a różny narzut sterowników czterech SZBD wchodzi do wyniku.
- Przebieg obejmuje cały scenariusz: wszystkie zestawy parametrów odczytu albo wszystkie partie zapisu. Zapisy punktowe wykonują jedną transakcję na partię, a zapisy zbiorowe partie do 5000 kluczy celu z jednym zatwierdzeniem na partię. Wyszukanie celów zapisu odbywa się wewnątrz mierzonego czasu.
- Przed odczytami runner odtwarza migawkę, uruchamia bazę i ją rozgrzewa. Każdy odczyt wykonuje raz bez zapisu wyniku, a potem trzy razy z pomiarem, z tymi samymi parametrami.
- Każdy z trzech przebiegów zapisu zaczyna się od odtworzenia migawki pełną kopią plików, uruchomienia bazy i rozgrzewki. Po pomiarze runner sprawdza skutki zapisu i zatrzymuje bazę poleceniem `docker kill`. W Neo4j każdy przebieg zapisu trafia więc na świeżą JVM i obejmuje pierwszą kompilację zapytań Cypher.
- Scenariusze z flagą BA runner mierzy parami: najpierw BASE, zaraz potem IDX. Kolejność nie jest równoważona, więc przy ilorazach bliskich 1 kierunek zmiany może od niej zależeć.
- Każdy rozmiar mierzyliśmy w osobnej sesji. Wynikiem komórki jest średnia z trzech przebiegów; minimum i maksimum podaje rozdz. M7.

Plany zapytań zapisujemy w osobnym kroku po pomiarach, tylko dla odczytów, na świeżo odtworzonej bazie bez rozgrzewki (`bench/scenarios/explain.py`, pliki w `results/explain/`). Kod rozgrzewki jest w katalogu `bench/runner/`, kontroli danych w `bench/check/`, a kontroli zgodności wyników między SZBD (`make qa`) w pliku `bench/analysis/qa.py` repozytorium projektu: <https://github.com/yozukku/university-advanced-database-technologies>.
