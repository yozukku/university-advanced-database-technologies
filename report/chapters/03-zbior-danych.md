# Zbiór danych i modele: relacyjny, dokumentowy, grafowy

## Schemat relacyjny

Schemat ma 13 tabel: 12 tabel sieci automatów i tabelę `audit_event_` z historią zdarzeń w JSON (@fig:erd-przeglad). Reguł biznesowych pilnuje baza: klucze główne i obce, CHECK, UNIQUE, częściowe indeksy unikalne i pięć ograniczeń EXCLUDE, np. zakaz nakładania się rezerwacji jednej skrytki. Kod dostępu może otwierać skrytkę wiele razy, ale ma najwyżej jedno oczekujące polecenie otwarcia: pilnuje tego częściowy indeks unikalny `cell_opening_code_pending__uq` w PostgreSQL i funkcyjny indeks unikalny w MySQL, więc liczba indeksów BASE się nie zmienia. Położenie automatu to punkt PostGIS (WGS 84), kwoty mają typ `numeric`, a czas `timestamptz`.

![Diagram ER: 13 tabel z kluczami głównymi i obcymi (pełne kolumny: rozdz. M2)](report/assets/erd/przeglad.png){#fig:erd-przeglad}

## Dane i ich rozmiary

Dane tworzy deterministyczny generator w Pythonie (Faker z lokalizacją `pl_PL`, NumPy, stałe ziarno). Ten sam profil daje zawsze te same pliki Parquet, a generator nadaje wszystkie identyfikatory, więc są one równe w czterech SZBD. Rekord to wiersz jednej z 13 tabel. @Tab:volume podaje liczby wierszy po załadowaniu: łącznie 500 000 (S), 1 000 000 (M) i 10 000 000 (L) rekordów.

{{ dataset("volume", "Liczba rekordów w tabelach zbioru danych według rozmiaru") }}

## Modele dokumentowy i grafowy

MongoDB ma siedem kolekcji. Dokument zamówienia osadza rezerwacje, kody dostępu z otwarciami skrytek, płatności i przesyłkę, bo aplikacja czyta je razem. Automat osadza skrytki, a jego położenie to GeoJSON Point z indeksem 2dsphere. Kolekcja `shipLinks` przechowuje połączenia między automatami dla zapytania o zasięg sieci. Zakaz podwójnej rezerwacji zastępuje transakcja, która najpierw zwiększa licznik skrytki.

W Neo4j wiersz tabeli to węzeł, a klucz obcy to relacja: 13 etykiet i 15 typów relacji (@fig:graf). Relacja `SHIPS_TO` łączy automat nadania z automatem odbioru. Pola JSON zdarzeń są tekstem, bo właściwość nie może być mapą.

![Model grafowy w Neo4j: etykiety węzłów i typy relacji](report/assets/graph/model.png){#fig:graf width=14cm}

MySQL ma te same 13 tabel. Pięć reguł EXCLUDE zastępują pary wyzwalaczy `BEFORE INSERT` i `BEFORE UPDATE` z blokadą wiersza, a indeksy częściowe — indeksy funkcyjne z wyrażeniem `CASE`.

## Zgodność danych w czterech SZBD

Po załadowaniu `make verify` odtwarza z każdej bazy 13 tabel w postaci kanonicznej i porównuje ich skróty SHA-256 z danymi źródłowymi. Wszystkie cztery SZBD mają przy każdym rozmiarze te same skróty wszystkich tabel. @Tab:load podaje czas ładowania i rozmiar bazy na dysku.

{{ dataset("load", "Czas ładowania i rozmiar bazy na dysku według SZBD i rozmiaru danych") }}
