# Automatyzacja (opcja 5.0)

Cały proces, od pustych baz do wykresów, werdyktu H1 i dokumentów, uruchamia jedno polecenie:

```sh
make full
```

Dla każdego rozmiaru łańcuch generuje i sprawdza dane, ładuje je do czterech SZBD i weryfikuje ich zgodność, zapisuje migawki BASE i IDX, mierzy scenariusze, zapisuje plany i kontroluje wyniki. Na końcu wylicza H1, rysuje wykresy i buduje sprawozdanie, materiały dodatkowe i prezentację (@fig:pipeline). Wszystkie kroki działają w kontenerach Docker Compose, a host potrzebuje tylko Dockera z Docker Compose i make; Git służy do pobrania repozytorium (rozdz. M13).

![Łańcuch kroków make full: kroki dla każdego rozmiaru i kroki końcowe; pogrubiona nazwa to cel make, pod nią opis kroku i jego wynik](report/assets/pipeline/pipeline.png){#fig:pipeline width=16cm}

Każdy krok ma klucz wejść, czyli skrót danych, schematu, zapytań i ustawień. Ponowne `make full` pomija kroki wykonane z tym samym kluczem i mierzy tylko brakujące przebiegi, więc przerwany pomiar wystarczy uruchomić jeszcze raz, a zmiana jednego zapytania wymaga ponownego pomiaru tylko jego komórek. Pełny przebieg dla rozmiarów S, M i L trwał łącznie {{ duration() }}, a czas każdego kroku podaje rozdz. M9. Uruchomienie `make full SIZES=XS` na czystym klonie repozytorium, bez wcześniejszych wyników, kończy się kodem 0 (rozdz. M9). Instrukcję uruchomienia zawiera rozdz. M13.
