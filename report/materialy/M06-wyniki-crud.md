# Wyniki CRUD

Rozdział pokazuje wyniki 26 scenariuszy podstawowych w konfiguracji IDX, w której mierzymy wszystkie scenariusze (rozdz. M5). Każda wartość to średnia z trzech mierzonych przebiegów (rozdz. M4). Tabele i wykresy powstają z katalogu `results/` przy budowaniu sprawozdania, a czasy podane w tekście pochodzą z tych samych plików. Minimum, maksimum i współczynnik zmienności każdej komórki podaje rozdz. M12.

## Średnie czasy według operacji i rozmiaru

@Tab:C, @tab:R, @tab:U i @tab:D podają średni czas każdego scenariusza dla rozmiarów S, M i L w czterech SZBD. Czas obejmuje cały przebieg: wszystkie zestawy parametrów odczytu albo wszystkie partie zapisu. Liczba operacji jest taka sama dla wszystkich rozmiarów (rozdz. M5). Tabele powtarzają tab. {{ ref("tab:crud-means") }} sprawozdania w podziale na operacje i dodają w nawiasie zakres min–max trzech przebiegów.

### Tworzenie (C)

{{ table("C", "Średnie czasy scenariuszy tworzenia (C) w konfiguracji IDX, w nawiasie min–max") }}

Scenariusze C1–C5 wykonują stałą liczbę operacji, więc ich czasy nie rosną z rozmiarem danych (@tab:C); wahania między rozmiarami omawiają akapit o C2 i podrozdz. „Zapisy w wielu krótkich transakcjach”. C6 nalicza opłaty dla wszystkich zaległych rezerwacji, a ich liczba rośnie razem ze zbiorem danych. Neo4j jest najwolniejszy w C1, C5 i C6, a MongoDB w C2, C3 i C4. W C1 przy rozmiarze L potrzebuje {{ mean("C1", "neo4j", "idx") }} ms, a PostgreSQL {{ mean("C1", "pg", "idx") }} ms. Czas każdego zapisu w Neo4j obejmuje pierwszą kompilację zapytań Cypher na świeżo uruchomionej JVM (rozdz. M4).

W C2 MongoDB potrzebuje {{ mean("C2", "mongo", "idx") }} ms, a PostgreSQL {{ mean("C2", "pg", "idx") }} ms. W modelu dokumentowym wpis dziennika drzwi jest osadzony w dokumencie zamówienia, w tablicy otwarć kodu dostępu (rozdz. M2). C2 nie wstawia więc w MongoDB małych wierszy, tylko zmienia dokumenty zamówień operacją `$push` z filtrami tablic. Selektor rozkłada 100 000 wpisów po kolei na aktywne kody ważne w chwili T0: 3 763 przy S, 5 530 przy M i 37 303 przy L, czyli około 27, 18 i 3 wpisów na kod (rozdz. M5). Przy S te same dokumenty zamówień są więc zmieniane wielokrotnie i rosną. Prawdopodobnie dlatego czas C2 w MongoDB maleje z rozmiarem danych ({{ mean("C2", "mongo", "idx", "S") }}, {{ mean("C2", "mongo", "idx", "M") }} i {{ mean("C2", "mongo", "idx") }} ms), a w PostgreSQL i MySQL, które wstawiają osobne wiersze, takiego spadku nie ma.

### Odczyt (R)

Na @fig:R1 pokazano średni czas odczytu R1 w czterech SZBD z zakresem min–max.

{{ fig("R1", "R1 (szczegóły zamówienia): średni czas z 3 przebiegów, IDX, odcinki min–max, gdy rozrzut wystaje poza znacznik, ×n: krotność względem najszybszego przy L", "12cm") }}

{{ table("R", "Średnie czasy scenariuszy odczytu (R) w konfiguracji IDX, w nawiasie min–max") }}

PostgreSQL jest najszybszy w siedmiu z ośmiu odczytów (@tab:R). Wyjątkiem jest R8, w którym najszybszy jest MongoDB (podrozdz. „Wybrane przypadki”). Największą rozpiętość między SZBD ma odczyt przestrzenny R3. Odczyty R5, R6 i R7 obejmują okno czasu o stałej długości, a liczba zamówień, płatności i otwarć w tym oknie rośnie z rozmiarem danych, więc rośnie też ich czas.

### Aktualizacja (U)

{{ table("U", "Średnie czasy scenariuszy aktualizacji (U) w konfiguracji IDX, w nawiasie min–max") }}

W aktualizacjach żaden SZBD nie wygrywa we wszystkich scenariuszach (@tab:U). Przy rozmiarze L MySQL jest najszybszy w U1 i U6, MongoDB w U3 i U4, a PostgreSQL w U2 i U5. W U5 MySQL ({{ mean("U5", "mysql", "idx") }} ms) remisuje z PostgreSQL ({{ mean("U5", "pg", "idx") }} ms): zakresy min–max obu SZBD się nakładają. U2 to 1000 krótkich transakcji, jedna na użycie kodu, więc jego czas nie rośnie z rozmiarem danych (podrozdz. „Zapisy w wielu krótkich transakcjach”). U3 i U6 zmieniają wszystkie wiersze spełniające warunek daty, a ich liczba rośnie z rozmiarem danych. Przypadek U6 w PostgreSQL omawiamy niżej.

### Usuwanie (D)

{{ table("D", "Średnie czasy scenariuszy usuwania (D) w konfiguracji IDX, w nawiasie min–max") }}

Przy rozmiarze L PostgreSQL jest najszybszy w D1, D2, D3, D4 i D6, a MongoDB w D5 (@tab:D). W D2 MySQL i MongoDB remisują: zakresy ich przebiegów się nakładają (podrozdz. „Zapisy w wielu krótkich transakcjach”). W D4 MongoDB potrzebuje {{ mean("D4", "mongo", "idx") }} ms, a PostgreSQL {{ mean("D4", "pg", "idx") }} ms. D4 szuka klientów bez zamówień. W MongoDB robi to etap `$lookup` z kolekcji `customers` do `orders`, czyli osobne wyszukanie zamówień dla każdego klienta. PostgreSQL i MySQL wykonują jedno zapytanie z antyzłączeniem `not exists`.

## Porównanie SZBD

Mapa krotności na rys. {{ ref("fig:heatmap-L") }} sprawozdania zestawia scenariusze podstawowe przy rozmiarze L. Komórka to średni czas SZBD podzielony przez średni czas najszybszego SZBD w tym samym scenariuszu. Najszybszy SZBD ma ciągłą ramkę z liczbą 1, a przerywana ramka oznacza remis: zakres min–max SZBD nakłada się na zakres najszybszego. Im ciemniejsza komórka, tym większa krotność.

PostgreSQL jest najszybszy w większości scenariuszy podstawowych, w tym we wszystkich odczytach poza R8. MySQL jest najszybszy w U1 i U6, a w U5 remisuje z PostgreSQL. MongoDB jest najszybszy w R8, U3, U4 i D5. Neo4j nie jest najszybszy w żadnym scenariuszu podstawowym. Małe krotności mają zapisy w wielu krótkich transakcjach, najmniejsze D2 i U2, a niewiele większe C3 i C4. Kolejność SZBD jest w nich taka sama przy wszystkich trzech rozmiarach (podrozdz. „Zapisy w wielu krótkich transakcjach”). Największe krotności mają D4 w MongoDB (×{{ multiple("D4", "mongo") }}), R3 w Neo4j (×{{ multiple("R3", "neo4j") }}) i R3 w MySQL (×{{ multiple("R3", "mysql") }}).

## Wybrane przypadki

### R3: najbliższe automaty z wolną skrytką

R3 szuka dziesięciu najbliższych aktywnych automatów w promieniu 5 km, które mają wolną skrytkę danego rozmiaru w wybranym oknie czasu. Przy rozmiarze L PostgreSQL potrzebuje {{ mean("R3", "pg", "idx") }} ms, MongoDB {{ mean("R3", "mongo", "idx") }} ms, MySQL {{ mean("R3", "mysql", "idx") }} ms, a Neo4j {{ mean("R3", "neo4j", "idx") }} ms (rys. {{ ref("fig:R3") }}, {{ ref("fig:plan-R3-pg") }} i {{ ref("fig:plan-R3-mysql") }} sprawozdania).

Plany IDX przy rozmiarze L pokazują, że wszystkie cztery SZBD znajdują automaty w promieniu przez indeks przestrzenny: GiST w PostgreSQL, SPATIAL w MySQL, 2dsphere w MongoDB i indeks punktowy w Neo4j. Różnią się sprawdzeniem, czy skrytka jest wolna w oknie czasu: czy nie jest zajęta po terminie i czy żadna rezerwacja nie nakłada się na okno. Przy L PostgreSQL sprawdza nakładanie indeksem GiST ograniczenia wykluczającego `reservation_no_double_booking__ex` na parze (skrytka, zakres czasu), a zaległe zajęcie przez B-drzewo `reservation_cell_size__idx`, czytając rezerwacje skrytki. MySQL nie ma typu zakresu ani ograniczenia wykluczającego i obie kontrole wykonuje przez B-drzewo `reservation_lockermat_cell__fk`, automatyczny indeks klucza obcego (skrytka, rozmiar), czytając wszystkie rezerwacje skrytki. Przy S plan PostgreSQL nie używa indeksu wykluczającego, a PostgreSQL i tak jest szybszy od MySQL. Czasy kroków w planach nie rozstrzygają przyczyny różnicy, bo plany zapisujemy na świeżo odtworzonej bazie, bez rozgrzewki (rozdz. M4). W planie Neo4j filtr rozmiaru skrytki działa dopiero po sprawdzeniu rezerwacji, więc Neo4j przechodzi relacje `IN_CELL` wszystkich skrytek automatu, a nie tylko skrytek żądanego rozmiaru.

### R8: zasięg sieci przesyłek

R8 wyznacza automaty osiągalne z automatu startowego po połączeniach przesyłek z ostatnich 90 dni, w co najwyżej trzech przeskokach. Przy rozmiarze L najszybszy jest MongoDB: {{ mean("R8", "mongo", "idx") }} ms. PostgreSQL potrzebuje {{ mean("R8", "pg", "idx") }} ms, Neo4j {{ mean("R8", "neo4j", "idx") }} ms, a MySQL {{ mean("R8", "mysql", "idx") }} ms (rys. {{ ref("fig:R8") }} sprawozdania).

MongoDB i Neo4j czytają gotowe połączenia między automatami: kolekcję `shipLinks` z indeksem `(from, at)` i relacje `SHIPS_TO` z datą przesyłki (rozdz. M2). Plan agregacji z `$graphLookup` nie pokazuje odczytu `shipLinks`, więc zapisujemy plan pierwszego przeskoku jako zapytanie `find` w `shipLinks`: odczyt przez ten indeks, {{ examined("R8", "mongo", "idx") }} przejrzanych dokumentów (@fig:plan-R8-mongo). PostgreSQL i MySQL wyznaczają połączenia w kolejnych krokach rekurencyjnego CTE ze złączenia sześciu tabel: przesyłki, zamówienia, dwóch nóg rezerwacji i dwóch skrytek. Model grafowy nie daje tu Neo4j przewagi nad MongoDB. Plan Neo4j składa się z wyszukania automatu startowego w indeksie unikalnym i jednego operatora najkrótszej ścieżki `SHORTEST 1`. Z planów nie wynika, dlaczego ten operator działa wolniej niż `$graphLookup` w MongoDB.

{{ plan("R8", "mongo", "L", "Wyciąg z planu R8 w MongoDB przy rozmiarze L, IDX: plan pierwszego przeskoku (`find` w `shipLinks`)", ("idx",)) }}

### Zapisy w wielu krótkich transakcjach (C3, C4, U2, D2)

C3, C4, U2 i D2 wykonują po 1000 transakcji, każda z trwałym zatwierdzeniem (rozdz. M4). W tych scenariuszach różnice między SZBD są małe, w D2 i U2 jedne z najmniejszych w całym zestawie (rys. {{ ref("fig:heatmap-L") }} sprawozdania), a czasy nie rosną z rozmiarem danych (@tab:scaling). Każda transakcja dotyka kilku wierszy znalezionych przez indeksy, więc jej koszt nie rośnie z liczbą rekordów. SZBD różnią się liczbą wywołań w transakcji (rozdz. M14). W PostgreSQL rezerwacja C3 to jedno polecenie z wyrażeniami `with`, w MySQL pięć poleceń, w MongoDB sześć wywołań, a w Neo4j jedno zapytanie Cypher. Przy rozmiarze L PostgreSQL ma w C3 najkrótszy czas: {{ mean("C3", "pg", "idx") }} ms wobec {{ mean("C3", "mysql", "idx") }} ms w MySQL (@fig:C3). Neo4j z jednym zapytaniem ({{ mean("C3", "neo4j", "idx") }} ms) jest jednak wolniejszy od MySQL z pięcioma poleceniami, więc sama liczba wywołań nie wyznacza kolejności SZBD.

{{ fig("C3", "C3 (rezerwacja skrytki, 1000 transakcji): średni czas z 3 przebiegów, IDX, odcinki min–max, gdy rozrzut wystaje poza znacznik, ×n: krotność względem najszybszego przy L", "12cm") }}

Czasy tych scenariuszy prawie nie zmieniają się między rozmiarami. U2 w MySQL trwa {{ mean("U2", "mysql", "idx", "S") }} ms przy S, {{ mean("U2", "mysql", "idx", "M") }} ms przy M i {{ mean("U2", "mysql", "idx") }} ms przy L, a D2 w PostgreSQL {{ mean("D2", "pg", "idx", "S") }}, {{ mean("D2", "pg", "idx", "M") }} i {{ mean("D2", "pg", "idx") }} ms. Kolejność czterech SZBD w C3, C4, U2 i D2 jest przy S, M i L taka sama: najszybszy jest PostgreSQL, a drugi MySQL. W D2 przy S i L przewaga MySQL nad MongoDB mieści się w rozrzucie przebiegów, np. przy L {{ mean("D2", "mysql", "idx") }} ms wobec {{ mean("D2", "mongo", "idx") }} ms.

Czas tych scenariuszy wyznacza w dużej mierze trwały zapis dziennika przy zatwierdzeniu transakcji, więc zależy od dysku stanowiska. Przed każdym przebiegiem zapisu runner odtwarza migawkę pełną kopią plików bazy (rozdz. M4), a zapis tej kopii na dysk może jeszcze trwać na początku przebiegu. Z tych scenariuszy przenosimy więc na inne stanowiska kolejność SZBD, a nie czasy bezwzględne.

### U6 w PostgreSQL

U6 zmienia status wszystkich przeterminowanych aktywnych kodów dostępu na REVOKED. Przy rozmiarze L PostgreSQL potrzebuje {{ mean("U6", "pg", "idx") }} ms, a MySQL {{ mean("U6", "mysql", "idx") }} ms (@fig:U6). Liczba zmienianych wierszy i liczba partii są we wszystkich SZBD równe, co sprawdza porównanie zapisów (rozdz. M4).

{{ fig("U6", "U6 (unieważnienie przeterminowanych kodów): średni czas z 3 przebiegów, IDX, odcinki min–max, gdy rozrzut wystaje poza znacznik, ×n: krotność względem najszybszego przy L", "12cm") }}

PostgreSQL przy każdej aktualizacji zapisuje nową wersję wiersza. Jeśli zmieniona kolumna występuje w jakimkolwiek indeksie tabeli, także w predykacie indeksu częściowego, aktualizacja nie może być typu HOT i dopisuje nowe wpisy do wszystkich indeksów tabeli. Kolumna `status_` występuje w predykacie ograniczenia wykluczającego `access_code_active_purpose__ex`. Tabela `access_code_` ma cztery indeksy: klucz główny, indeks kolumny `reservation_id_` i dwa indeksy GiST ograniczeń wykluczających. W MySQL ograniczenia wykluczające zastępują wyzwalacze, a żaden indeks pomocniczy `access_code_` nie zawiera kolumny `status_`. InnoDB zmienia więc tylko wiersz w indeksie klastrowym. Planów aktualizacji U6 nie zapisujemy (rozdz. M4), więc to wyjaśnienie wynika ze schematu, a nie z planu.

### Usuwanie zbiorowe D3 i D5

D3 usuwa wpisy dziennika otwarć starsze niż 540 dni, a D5 stare anulowane i wygasłe zamówienia ze wszystkimi zależnymi wierszami. W D3 PostgreSQL potrzebuje {{ mean("D3", "pg", "idx") }} ms, MySQL {{ mean("D3", "mysql", "idx") }} ms, MongoDB {{ mean("D3", "mongo", "idx") }} ms, a Neo4j {{ mean("D3", "neo4j", "idx") }} ms (@fig:D3). W MongoDB wpisy dziennika są osadzone w zamówieniach, więc D3 nie usuwa dokumentów, tylko zmienia dokumenty zamówień operacją `$pull`. W Neo4j każdy wpis to węzeł, który znika razem ze swoimi relacjami.

{{ fig("D3", "D3 (stare wpisy dziennika otwarć): średni czas z 3 przebiegów, IDX, odcinki min–max, gdy rozrzut wystaje poza znacznik, ×n: krotność względem najszybszego przy L", "12cm") }}

W D5 kolejność jest inna: najszybszy jest MongoDB ({{ mean("D5", "mongo", "idx") }} ms), tuż za nim PostgreSQL ({{ mean("D5", "pg", "idx") }} ms), a najwolniejszy Neo4j ({{ mean("D5", "neo4j", "idx") }} ms; rys. {{ ref("fig:D5") }} sprawozdania). Tu osadzenie działa na korzyść MongoDB: usunięcie dokumentu zamówienia usuwa od razu jego rezerwacje, kody, otwarcia i płatności. PostgreSQL i MySQL usuwają wiersze z siedmiu tabel, a Neo4j każdy węzeł zamówienia i jego zależności razem z relacjami.

## Skalowanie z rozmiarem danych

@Tab:scaling podaje wykładnik *b* zależności *t* ≈ *a* · *n*^*b*^, gdzie *t* to średni czas scenariusza, a *n* to liczba rekordów zbioru (500 000, 1 000 000 i 10 000 000). Wykładnik to nachylenie prostej dopasowanej metodą najmniejszych kwadratów do punktów (log *n*, log *t*) dla rozmiarów S, M i L. Wartość bliska 0 oznacza czas niezależny od rozmiaru danych, a wartość bliska 1 czas proporcjonalny do liczby rekordów. Liczba operacji jest stała, ale w zapisach zbiorowych (rozdz. M4) liczba zmienianych wierszy zależy od rozmiaru danych.

{{ dataset("scaling", "Wykładnik skalowania b czasu względem liczby rekordów (S, M, L), konfiguracja IDX") }}

Większość scenariuszy należy do jednej z dwóch grup. Wykładnik bliski 0, co do modułu najwyżej około 0,25, mają we wszystkich SZBD scenariusze, które wykonują stałą liczbę operacji i znajdują wiersze po kluczu lub przez indeks: C1–C5, R1, R2, R4, U1, U2, U4, U5, D1 i D2. Wykładnik od 0,7 do 1,2 mają scenariusze, w których liczba przetwarzanych wierszy rośnie z rozmiarem danych: odczyty okien czasu R5, R6 i R7 oraz zapisy zbiorowe C6, U3, U6, D3 i D5. Wyjątkiem w tej grupie są zapisy w Neo4j, z wykładnikiem od 0,5 do 0,74. Już przy rozmiarze S czasy tych zapisów w Neo4j są wielokrotnie wyższe niż w pozostałych SZBD (@tab:C, @tab:U, @tab:D), więc stała część kosztu przeważa. Scenariusze R3, D4 i D6 nie należą do żadnej grupy, bo ich wykładnik zależy od SZBD, a R8 ma we wszystkich SZBD wykładnik bliski 0, choć liczba przetwarzanych połączeń rośnie z rozmiarem danych.

## Wpływ modelu danych

Trzy scenariusze pokazują różnicę między modelem relacyjnym, dokumentowym i grafowym (średnie czasy: tab. {{ ref("tab:models") }} sprawozdania):

- R1 (szczegóły zamówienia): w PostgreSQL i MySQL złączenie pięciu tabel, w MongoDB odczyt jednego dokumentu `orders` i dokumentów automatów jego etapów, w Neo4j wzorce od węzła zamówienia przez etapy i skrytki do automatów;
- D2 (usunięcie zamówień z zależnymi): w PostgreSQL i MySQL osiem poleceń `delete` w kolejności od dzieci do rodzica w siedmiu tabelach, w MongoDB `deleteOne` dokumentu zamówienia i dwa `deleteMany` w jednej transakcji, w Neo4j `DETACH DELETE` podgrafu zamówienia;
- R8 (automaty osiągalne po połączeniach przesyłek): w PostgreSQL i MySQL rekurencyjne CTE, w MongoDB `$graphLookup` po kolekcji `shipLinks`, w Neo4j `SHORTEST 1` po relacjach `SHIPS_TO`.

W R1 model dokumentowy nie daje MongoDB przewagi. Zamówienie z rezerwacjami, kodami i płatnościami to jeden dokument, ale nazwa i adres automatu leżą w kolekcji `lockermats`. MongoDB wykonuje więc dwa wywołania na zamówienie, a PostgreSQL i MySQL jedno zapytanie. PostgreSQL ({{ mean("R1", "pg", "idx") }} ms) jest szybszy od MongoDB ({{ mean("R1", "mongo", "idx") }} ms) i MySQL ({{ mean("R1", "mysql", "idx") }} ms). Neo4j ({{ mean("R1", "neo4j", "idx") }} ms) jest najwolniejszy, choć cały wynik zbiera jedno zapytanie po relacjach węzła zamówienia.

W D2 MongoDB ({{ mean("D2", "mongo", "idx") }} ms) remisuje z MySQL ({{ mean("D2", "mysql", "idx") }} ms), jest szybszy od Neo4j ({{ mean("D2", "neo4j", "idx") }} ms), ale wolniejszy od PostgreSQL ({{ mean("D2", "pg", "idx") }} ms). Osadzenie zastępuje usuwanie wierszy z sześciu tabel usunięciem jednego dokumentu. Zgłoszenia `incidents` i pochodne połączenia `shipLinks` są jednak osobnymi kolekcjami, więc wymagają dodatkowych wywołań w tej samej transakcji. Kolejność jest taka sama przy wszystkich rozmiarach (@tab:D), więc osadzenie nie wystarcza, żeby MongoDB wyprzedził PostgreSQL w usuwaniu zamówienia z zależnymi.

W R8 model danych decyduje o wyniku najwyraźniej: MongoDB i Neo4j czytają gotowe połączenia między automatami, a model relacyjny wyznacza je złączeniami w każdym kroku rekurencji (podrozdz. „Wybrane przypadki”). W C2, D3 i D5 o wyniku decyduje osadzenie w MongoDB. Przyspiesza usuwanie całych zamówień (D5), ale spowalnia dopisywanie i usuwanie pojedynczych wpisów dziennika drzwi (C2, D3), bo każda taka zmiana jest aktualizacją dokumentu zamówienia, a nie wstawieniem lub usunięciem małego wiersza.

## Wykresy wszystkich scenariuszy

Mapy krotności dla S i M (@fig:heatmap-S i @fig:heatmap-M) wyglądają podobnie jak mapa dla L: PostgreSQL jest najszybszy w większości scenariuszy, a Neo4j w żadnym.

{{ plot("heatmap-S", "16cm") }}

{{ plot("heatmap-M", "16cm") }}

@Fig:group-C, @fig:group-R, @fig:group-U i @fig:group-D pokazują po jednej siatce na operację: średni czas każdego scenariusza podstawowego w konfiguracji IDX dla rozmiarów S, M i L. W siatce obie osie są logarytmiczne i wspólne dla wszystkich scenariuszy operacji, więc nachylenie linii odpowiada wykładnikowi z @tab:scaling.

W C1, C2, C4 i C5 czas prawie nie zależy od rozmiaru: zmienia się od S do L {{ growths(("C1", "C2", "C4", "C5")) }} raza, a najszybszy przy każdym rozmiarze jest PostgreSQL. C6 rośnie {{ growths(("C6",)) }} raza, najmniej w Neo4j, który mimo to pozostaje najwolniejszy.

{{ plot("group-C", "16cm") }}

R2 i R4 zmieniają czas {{ growths(("R2", "R4")) }} raza (najwięcej R2 w MySQL), a R5–R7 rosną {{ growths(("R5", "R6", "R7")) }} raza. W tych odczytach przy każdym rozmiarze najszybszy jest PostgreSQL, a najwolniejszy Neo4j; tylko w R5 przy S i M PostgreSQL remisuje z innymi SZBD (@fig:heatmap-S, @fig:heatmap-M).

{{ plot("group-R", "16cm") }}

U1, U2, U4 i U5 zmieniają czas od S do L w zakresie {{ growths(("U1", "U2", "U4", "U5")) }} raza, a U3 rośnie {{ growths(("U3",)) }} raza. U1 ma przy każdym rozmiarze najkrótszą średnią w MySQL, a U2 i U5 w PostgreSQL; w U1 przy S i M oraz w U5 przy każdym rozmiarze zakresy przebiegów obu SZBD się nakładają (remis na mapach krotności). Zwycięzca U3 i U4 zależy od rozmiaru (rozdz. 6 sprawozdania).

{{ plot("group-U", "16cm") }}

D1 i D2 prawie nie zależą od rozmiaru ({{ growths(("D1", "D2")) }} raza), D4 rośnie {{ growths(("D4",)) }} raza, najmocniej w MongoDB, a D6 {{ growths(("D6",)) }} raza. We wszystkich czterech usunięciach przy każdym rozmiarze najszybszy jest PostgreSQL.

{{ plot("group-D", "16cm") }}
