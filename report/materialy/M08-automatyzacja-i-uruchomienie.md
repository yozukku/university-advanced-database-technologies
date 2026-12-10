# Automatyzacja i uruchomienie

Polecenie `make full` wykonuje cały łańcuch od pustych baz do wyników, werdyktu H1 i wykresów (rozdz. 10 sprawozdania). Rozdział podaje dowód uruchomienia na czystym klonie repozytorium i instrukcję uruchomienia. Czas każdego wywołania kroku zawiera plik `results/full-run.jsonl` w repozytorium projektu.

## Uruchomienie z czystego klonu

Automatyzację sprawdzamy na świeżym klonie repozytorium: `git clone` zatwierdzonej wersji do pustego katalogu i `make full SIZES=XS` z osobną nazwą projektu Docker Compose, bez wcześniejszych woluminów, migawek i wyników. @Tab:clean-clone podaje sprawdzoną wersję, datę, kod wyjścia i łączny czas tego uruchomienia z `results/clean-clone.json`.

{{ dataset("clean-clone", "Uruchomienie make full SIZES=XS na czystym klonie repozytorium") }}

## Instrukcja uruchomienia

Host potrzebuje:

- Dockera z Docker Compose v2 na procesorze ARM64 lub x86-64, GNU Make i Gita; generator, bazy, pomiary i dokumenty działają w kontenerach;
- co najmniej 16 GB pamięci RAM dla Dockera, bo kontener SZBD ma limit 8 GiB, a obok działają `runner` i `report`;
- miejsca na woluminy: około 15 GB dla S lub M, 30 GB dla L i 6,5 GB na obrazy. Najlepiej na systemie plików z reflinkiem, bo bez niego każda migawka jest pełną kopią.

```sh
git clone https://github.com/yozukku/university-advanced-database-technologies.git
cd university-advanced-database-technologies
make full SIZES=XS
make full
```

`make full SIZES=XS` sprawdza stanowisko na najmniejszym zbiorze danych i zapisuje wyniki w `out/xs/results/`, a dokumenty w `out/xs/`. `make full` mierzy kolejno rozmiary S, M i L. Wyniki trafiają do katalogu `results/`, a dokumenty do `out/`: `sprawozdanie.docx`, `sprawozdanie.pdf`, `materialy-dodatkowe.docx`, `materialy-dodatkowe.pdf` i `prezentacja.pptx`.

`make app-up` uruchamia aplikację Kwit z bazą PostgreSQL, serwerem Keycloak, backendem i frontendem pod adresem `http://localhost:5173`, z kontami demonstracyjnymi `anna` i `jan` (hasło `demo`). `make app-down` zatrzymuje aplikację.
