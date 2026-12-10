# Hipoteza badawcza H1

## Hipoteza i reguła rozstrzygnięcia

Przyjmujemy hipotezę z regulaminu: „Zastosowanie indeksów znacząco poprawia wydajność operacji SELECT kosztem spadku wydajności operacji INSERT i UPDATE”. Weryfikujemy ją na rozmiarze L, porównując średnie z trzech przebiegów BASE i IDX dla zbiorów H1-S, H1-I i H1-U (rozdz. 5). Komórka, czyli para scenariusz i SZBD, potwierdza hipotezę, gdy:

- odczyt H1-S w IDX jest szybszy, a jego plan IDX używa dodanego indeksu;
- zapis H1-I lub H1-U w IDX jest wolniejszy.

Hipoteza jest jakościowa, więc reguła nie ma progu liczbowego: słowu „znacząco” nie przypisujemy progu, rozstrzygamy kierunek zmiany czasu, a wielkość zmian omawiamy osobno. Werdykt dla SZBD brzmi *potwierdzona* tylko wtedy, gdy potwierdzają ją wszystkie jego komórki. Werdykty i komórki wylicza aplikacja testowa w `results/h1.json`.

## Wynik

Odczyty potwierdzają hipotezę w {{ h1("H1-S") }} z {{ h1("H1-S", "total") }} komórek, aktualizacje w {{ h1("H1-U") }} z {{ h1("H1-U", "total") }}, a wstawienia w {{ h1("H1-I") }} z {{ h1("H1-I", "total") }} (@fig:h1-L). Odczyty poza R5 w PostgreSQL działają w IDX szybciej, a czas wstawień C2–C4 i C6 zmienia się w IDX od −4% do +10%.

Według reguły hipoteza jest {{ verdicts() }}, więc werdykt ogólny brzmi *obalona*. @Tab:failing-L zestawia komórki, które nie potwierdzają hipotezy. Poza R5 w PostgreSQL to wstawienia, które w IDX działają szybciej o mniej niż 5%, a we wszystkich z nich zakresy min–max przebiegów BASE i IDX się nakładają, więc o ich kierunku decyduje rozrzut przebiegów.

{{ plot("h1-L", "12cm") }}

{{ dataset("failing-L", "Komórki, które nie potwierdzają H1 przy rozmiarze L: zakres przebiegów i ścieżka dostępu IDX") }}

- **PostgreSQL**: R5 nie używa IX2, bo planista zapytań wybiera równoległy `Seq Scan` (rozdz. 7). To jedyna komórka, w której hipotezy nie potwierdza przyczyna strukturalna. W C4 (iloraz {{ ratio("C4", "pg") }}) różnica średnich jest mniejsza od rozrzutu przebiegów. C2, C3 i U5 potwierdzają hipotezę tylko w granicach rozrzutu: zakresy przebiegów BASE i IDX się nakładają (≈ na @fig:h1-L).
- **MySQL**: hipoteza potwierdzona, ale w C3 (iloraz {{ ratio("C3", "mysql") }}) i U5 różnica średnich mieści się w rozrzucie przebiegów, więc kierunek tych komórek jest niepewny. C4 jest w IDX wyraźnie wolniejszy (iloraz {{ ratio("C4", "mysql") }}), a zakresy przebiegów BASE i IDX się nie nakładają.
- **MongoDB**: hipoteza potwierdzona, ale w C4, J1 i U1 różnica mieści się w rozrzucie przebiegów. W C4 (iloraz {{ ratio("C4", "mongo") }}) koszt trzech dodatkowych kluczy indeksów w dokumencie zamówienia jest niewidoczny na tle kosztu transakcji z trwałym zapisem dziennika.
- **Neo4j**: w C3 i C6 różnica średnich jest mniejsza od rozrzutu przebiegów, który zwiększa ponowne uruchomienie JVM przed każdym przebiegiem zapisu, a C2, C4 i U5 potwierdzają hipotezę tylko w granicach rozrzutu.

Wniosek merytoryczny: indeksy znacząco przyspieszają odczyty, które bez nich przeglądają całą tabelę (R4 i J2 ponad dziesięciokrotnie w każdym SZBD), i spowalniają zapisy, które zmieniają wiele kluczy indeksu, najmocniej U1 i J1 w MySQL (ilorazy {{ ratio("U1", "mysql") }} i {{ ratio("J1", "mysql") }}). W części takich komórek spowolnienie nie przekracza jednak 10% (U1 i U5 w PostgreSQL). W krótkich transakcjach biznesowych (C3, C4) koszt dwóch lub trzech wpisów indeksu wynosi mniej niż 10% i w większości komórek mieści się w rozrzucie przebiegów. Ilorazy dla S i M pokazują wykresy par w rozdz. M6.
