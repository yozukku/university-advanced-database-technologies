# Hipoteza badawcza H1

## Hipoteza i reguła rozstrzygnięcia

Przyjmujemy hipotezę z regulaminu: „Zastosowanie indeksów znacząco poprawia wydajność operacji SELECT kosztem spadku wydajności operacji INSERT i UPDATE”. Weryfikujemy ją na rozmiarze L, porównując średnie z trzech przebiegów BASE i IDX dla zbiorów H1-S, H1-I i H1-U (rozdz. 5). Komórka, czyli para scenariusz i SZBD, potwierdza hipotezę, gdy:

- odczyt H1-S w IDX jest szybszy, a jego plan IDX używa dodanego indeksu;
- zapis H1-I lub H1-U w IDX jest wolniejszy.

Hipoteza jest jakościowa, więc reguła nie ma progu liczbowego. Werdykt dla SZBD brzmi *potwierdzona* tylko wtedy, gdy potwierdzają ją wszystkie jego komórki. Werdykty i komórki wylicza aplikacja testowa w `results/h1.json`.

## Wynik

Odczyty potwierdzają hipotezę w {{ h1("H1-S") }} z {{ h1("H1-S", "total") }} komórek, aktualizacje w {{ h1("H1-U") }} z {{ h1("H1-U", "total") }}, a wstawienia w {{ h1("H1-I") }} z {{ h1("H1-I", "total") }} (@fig:h1-L). Ilorazy odczytów leżą wyraźnie poniżej 1, a ilorazy prawie wszystkich zapisów tuż przy 1.

{{ fig("h1-L", "Iloraz IDX / BASE komórek H1 przy rozmiarze L; poniżej 1 IDX działa szybciej, pusty znacznik: komórka nie potwierdza H1; skala logarytmiczna", "12cm") }}

Według reguły werdykt ogólny brzmi *{{ verdict() }}*. Werdykty SZBD to: PostgreSQL — *{{ verdict("pg") }}*, MySQL — *{{ verdict("mysql") }}*, MongoDB — *{{ verdict("mongo") }}*, Neo4j — *{{ verdict("neo4j") }}*. @Tab:failing-L zestawia komórki, które nie potwierdzają hipotezy. Poza R5 w PostgreSQL to zapisy z ilorazem między 0,9 a 1, a w większości z nich zakresy min–max przebiegów BASE i IDX się nakładają.

{{ dataset("failing-L", "Komórki, które nie potwierdzają H1 przy rozmiarze L: zakres przebiegów i ścieżka dostępu IDX") }}

- **PostgreSQL**: R5 nie używa IX2, bo planista wybiera równoległy `Seq Scan` (rozdz. 7); w C4 jeden krótszy przebieg IDX odwraca kierunek średniej.
- **MySQL**: C3 i C4 są w IDX szybsze o kilka procent, ale w osobnej sesji diagnostycznej IDX było wolniejsze w sześciu z ośmiu par, więc odczytujemy to jako zmienność przebiegów (rozdz. M7).
- **MongoDB**: w C4 trzy dodatkowe klucze indeksów w dokumencie zamówienia giną w koszcie transakcji z zapisem dziennika.
- **Neo4j**: w C3 i C6 różnica średnich jest mniejsza od rozrzutu przebiegów, który zwiększa świeża JVM w każdym przebiegu zapisu.

Wniosek merytoryczny: indeksy znacząco przyspieszają odczyty, które bez nich przeglądają całą tabelę (R4 i J2 ponad dziesięciokrotnie w każdym SZBD), i spowalniają zapisy, które zmieniają wiele kluczy indeksu, najmocniej J1 i U1 w MySQL (ilorazy {{ ratio("J1", "mysql") }} i {{ ratio("U1", "mysql") }}). W części takich komórek spowolnienie wynosi jednak tylko kilka procent (U1 w PostgreSQL, U5 w MongoDB). W krótkich transakcjach biznesowych (C3, C4) koszt dwóch lub trzech wpisów indeksu jest mniejszy od dokładności pomiaru. Analizę dla rozmiarów S i M zawiera rozdz. M10.
