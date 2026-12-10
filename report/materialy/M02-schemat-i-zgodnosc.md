# Schemat i zgodność danych

Rozdział podaje pełne kolumny schematu relacyjnego, odwzorowanie schematu w MySQL, przykład zdarzenia audytowego w MongoDB i dowód, że cztery SZBD przechowują te same dane. Modele danych opisuje rozdz. 3 sprawozdania. Kod generatora danych jest w katalogu `bench/gen/` repozytorium projektu: <https://github.com/yozukku/university-advanced-database-technologies>.

## Schemat relacyjny

Schemat ma 13 tabel: 12 tabel sieci przechowalni i tabelę `audit_event_` z dziennikiem zdarzeń w JSON. Tabele z kluczami pokazuje rys. {{ ref("fig:erd-przeglad") }} sprawozdania, a pełne kolumny diagramy pięciu stref, od @fig:erd-siec do @fig:erd-dziennik. @Fig:erd-legenda objaśnia oznaczenia. Źródłem schematu jest plik `docs/design/schema.sql` w składni PostgreSQL.

![Legenda diagramów ERD](report/assets/erd/legenda.png){#fig:erd-legenda}

![Diagram ERD: sieć automatów](report/assets/erd/siec-automatow.png){#fig:erd-siec}

![Diagram ERD: klient i pieniądze](report/assets/erd/klient-i-pieniadze.png){#fig:erd-klient}

![Diagram ERD: zamówienie i rezerwacja](report/assets/erd/zamowienie-i-rezerwacja.png){#fig:erd-zamowienie}

![Diagram ERD: dostęp i incydenty](report/assets/erd/dostep-i-incydenty.png){#fig:erd-dostep}

![Diagram ERD: dziennik zdarzeń (JSON)](report/assets/erd/dziennik-zdarzen.png){#fig:erd-dziennik}

## Odwzorowanie schematu w MySQL

MySQL ma te same 13 tabel z tymi samymi nazwami kolumn. Inaczej niż w PostgreSQL działa pięć elementów:

- Każdą regułę EXCLUDE zastępuje para wyzwalaczy `BEFORE INSERT` i `BEFORE UPDATE`. Wyzwalacz blokuje wiersz porządkujący (`SELECT … FOR UPDATE` na skrytce albo rezerwacji), szuka kolizji przez indeks i przy kolizji zgłasza błąd `SIGNAL SQLSTATE '45000'`. Dwie reguły nie mają wiersza nadrzędnego, więc blokują wiersz pomocniczej tabeli `excl_guard_`, która nie należy do zbioru danych.
- Indeks częściowy staje się indeksem funkcyjnym na wyrażeniu `CASE WHEN <warunek> THEN <klucz> END`. Zapytanie, które ma z niego korzystać, powtarza to samo wyrażenie.
- Położenie to `POINT SRID 4326` z indeksem SPATIAL. Wyszukiwanie w promieniu filtruje najpierw prostokątem (`MBRContains`), a potem odległością `ST_Distance_Sphere`.
- Kolumny wyliczane w złożonych kluczach obcych mają postać `GENERATED ALWAYS AS … STORED`. Kolumna `id_` nie ma `AUTO_INCREMENT`, bo kolumna wyliczana nie może od niej zależeć; identyfikatory nadaje generator.
- Tabela `audit_event_` ma dodatkową kolumnę pochodną `changes_new_` z wartościami `new` tablicy zmian. Na niej działa indeks wielowartościowy JX2.

## Zdarzenie audytowe w MongoDB

@Fig:audit pokazuje zdarzenie z kolekcji `auditEvents`: aktor to obiekt z polem `kind` i danymi znanymi w chwili zdarzenia, a lista zmian to tablica obiektów `{f, old, new}`.

{{ sample("audit", "Zdarzenie audytowe w kolekcji auditEvents (dane XS)") }}

## Zgodność danych w czterech SZBD

Po załadowaniu `make verify` odtwarza z każdej bazy 13 tabel w postaci kanonicznej. Wartości przechodzą normalizację: czas to milisekundy UTC, kwoty to grosze, skrót kodu to tekst szesnastkowy, punkt to długość i szerokość geograficzna, a JSON jest parsowany. Skrót SHA-256 tabeli to suma skrótów jej wierszy modulo 2^256, więc kolejność wierszy i kluczy JSON nie ma znaczenia.

@Tab:parity podaje początek skrótu każdej tabeli. Skrót w komórce oznacza, że PostgreSQL, MySQL, MongoDB i Neo4j dały ten sam skrót co dane kanoniczne z plików Parquet; każda różnica przerywa `make verify` błędem. Weryfikacja sprawdza też dane pochodne: `shipLinks` i id automatów w MongoDB, `SHIPS_TO` w Neo4j oraz `changes_new_` w MySQL. Ostatni wiersz podaje odległość Kraków Główny – Warszawa Centralna, którą każda baza liczy własną funkcją; wynik musi mieścić się w przedziale 250–253 km.

{{ dataset("parity", "Skróty SHA-256 tabel (pierwsze 12 znaków) równe w czterech SZBD") }}
