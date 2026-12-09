# Wnioski, rekomendacja i zagrożenia trafności

Rozdział zbiera wnioski z rozdz. M6–M10, rekomenduje SZBD dla Bagażomatu i wymienia ograniczenia, które wpływają na trafność wyników. Liczby tego rozdziału, podobnie jak w rozdz. M6–M10, powstają z katalogu `results/` przy budowaniu sprawozdania.

## Porównanie SZBD

Tab. {{ ref("tab:summary") }} sprawozdania podsumowuje konfigurację IDX przy rozmiarach S, M i L: dla każdego SZBD liczbę scenariuszy, w których jest najszybszy, i średnią geometryczną krotności czasu względem najszybszego SZBD w tym samym scenariuszu, czyli wartości z mapy krotności uśrednione po 26 scenariuszach podstawowych. Najszybszy SZBD ma krotność 1. Wnioski poniżej dotyczą rozmiaru L.

- PostgreSQL jest najszybszy w większości scenariuszy i ma najmniejszą średnią krotność. Wygrywa odczyty ze złączeniami i agregacją (R1, R2, R4–R7), zapytanie przestrzenne R3, wszystkie scenariusze tworzenia C1–C6, w tym krótkie transakcje C3 i C4, oraz większość usunięć. Najwolniejszy z czterech SZBD jest w aktualizacjach zbiorowych U4 i U6 (@tab:U).
- MySQL wygrywa aktualizację według klucza U1 i zbiorowe unieważnienie kodów U6, a w U5 remisuje z PostgreSQL. W krótkich transakcjach C3, C4, U2 i D2 jest drugi po PostgreSQL przy każdym rozmiarze (rozdz. M6).
- MongoDB wygrywa aktualizacje zbiorowe U3 i U4 oraz usunięcie D5. W tych scenariuszach jedna operacja na dokumencie zmienia albo usuwa razem z nim dane osadzone: etapy i kody zamówienia albo skrytki automatu. Wygrywa też R8, bo przechodzi po kolekcji połączeń `shipLinks` wyliczonej przy ładowaniu (rozdz. M2), oraz zapis J1 i scenariusz JSON J4, a w J5 przy L remisuje z MySQL (rozdz. 8 sprawozdania).
- Neo4j nie jest najszybszy w żadnym scenariuszu podstawowym, także w przejściu po połączeniach przesyłek R8. Każdy przebieg zapisu w Neo4j obejmuje kompilację zapytań na świeżo uruchomionej JVM (rozdz. M4). Neo4j nie wykonuje scenariuszy JSON, bo nie przechowuje zagnieżdżonych map we właściwościach (rozdz. M8).

Model danych wyjaśnia część różnic (tab. {{ ref("tab:models") }} sprawozdania). Zamówienie osadzone w jednym dokumencie MongoDB przyspiesza operacje na całym zamówieniu, a model relacyjny z indeksami na kluczach obcych wygrywa odczyty, które łączą wiele tabel i agregują dane.

## Indeksy i hipoteza H1

Werdykt ogólny H1 brzmi *obalona*. Hipoteza jest {{ verdicts() }} (@tab:h1-verdicts). Według reguły z rozdz. M10 wystarcza jedna komórka, która nie potwierdza hipotezy. Obraz poszczególnych części hipotezy jest jednak różny (@tab:h1-L):

- SELECT: {{ h1("H1-S") }} z {{ h1("H1-S", "total") }} komórek odczytu potwierdza hipotezę. Plan IDX używa dodanego indeksu, a czas spada. W R4 i J2 odczyt jest w IDX ponad dziesięciokrotnie szybszy we wszystkich SZBD. Indeks zastępuje tam skan całej tabeli lub kolekcji odczytem kilku wierszy (@tab:access-core-L, @tab:access-json-L).
- UPDATE: {{ h1("H1-U") }} z {{ h1("H1-U", "total") }} komórek potwierdza hipotezę. Zmiana kolumny z kluczem indeksu wymaga usunięcia starego i wstawienia nowego wpisu indeksu, więc U1 i U5 działają w IDX wolniej.
- INSERT: {{ h1("H1-I") }} z {{ h1("H1-I", "total") }} komórek potwierdza hipotezę. Wyraźny koszt widać w J1, gdzie każde zdarzenie audytu dodaje kilka wpisów indeksów JSON. Trzy komórki, które nie potwierdzają hipotezy, to C4 w PostgreSQL oraz C3 i C6 w Neo4j.

Tab. {{ ref("tab:failing-L") }} sprawozdania zestawia dla każdej komórki, która nie potwierdza hipotezy, zakres min–max trzech przebiegów BASE i IDX i ścieżkę dostępu IDX: plan odczytu, a dla C6 plan wyszukania wierszy do zapisu.

### PostgreSQL: R5 i C4

R5 to jedyny odczyt, który nie potwierdza hipotezy. Plan IDX w PostgreSQL nie używa IX2 i jest taki sam jak plan BASE: równoległy skan sekwencyjny tabel `order_` i `reservation_` ze złączeniem haszującym, z tą samą liczbą przejrzanych wierszy (@tab:access-core-L). Warunek na statusie i dacie utworzenia wybiera około 9% zamówień, a zapytanie i tak łączy je z etapami z tabeli `reservation_`. Optymalizator ocenia, że przy takiej selektywności skan sekwencyjny jest tańszy od odczytu przez indeks. Średnie BASE i IDX są prawie równe (iloraz {{ ratio("R5", "pg") }}), bo oba przebiegi wykonują ten sam plan. Ten sam plan bez indeksu daje w R5 najkrótszy czas z czterech SZBD (@tab:R). W pozostałych trzech SZBD plan IDX używa IX2 i odczyt działa szybciej.

C4 wstawia w jednej transakcji dziewięć wierszy w pięciu tabelach, a dodane indeksy IX1, IX2 i IX3 dostają po jednym wpisie. Czas transakcji wyznaczają wyszukanie dwóch wolnych skrytek, kontrola nakładania rezerwacji przez ograniczenie wykluczające i zatwierdzenie z zapisem dziennika na dysk. Zakres przebiegów IDX leży wewnątrz zakresu BASE. Koszt utrzymania trzech wpisów indeksu jest więc mniejszy od rozrzutu przebiegów i pomiar nie rozstrzyga kierunku.

### MySQL i MongoDB: komórki w granicach rozrzutu

W MySQL i MongoDB wszystkie komórki potwierdzają hipotezę, ale nie z jednakową siłą. W granicach rozrzutu przebiegów są C3 i U5 w MySQL oraz C4, J1 i U1 w MongoDB. C3 w MySQL i C4 w MongoDB mają przy tym iloraz bliski 1, tak jak C4 w PostgreSQL. Przy S obie komórki mają iloraz poniżej 1 (@tab:h1-S), więc ich kierunek zależy od rozrzutu, a nie od indeksów. W MongoDB indeksy IX1, IX2 i IX3 leżą w kolekcji `orders`, bo przesyłka i płatności są osadzone w dokumencie zamówienia (rozdz. M7), więc C4 dodaje do każdej transakcji trzy klucze indeksów w jednym dokumencie. Wyraźny koszt w krótkich transakcjach widać tylko w C4 w MySQL ({{ ratio("C4", "mysql") }}) i w C3 w MongoDB ({{ ratio("C3", "mongo") }}): IDX jest wolniejsze, a zakresy przebiegów się nie nakładają.

### Neo4j: C3 i C6

C3 w Neo4j ma iloraz bliski 1, a zakresy przebiegów BASE i IDX się nakładają, tak jak w C4 w PostgreSQL. C6 dopisuje opłaty za przetrzymanie bagażu w kilku dużych transakcjach. Wyszukanie wierszy do zapisu ma w BASE i IDX ten sam plan na indeksie `reservation_overdue__idx` (@tab:access-core-L). Przebiegi C6 w Neo4j mają w obu konfiguracjach największy rozrzut z czterech SZBD, a średnie różnią się o mniej niż rozrzut. Każdy przebieg zapisu w Neo4j zaczyna się na świeżej JVM (rozdz. M4), co zwiększa rozrzut czasów.

### Ocena wyniku

Wynik nie oznacza, że indeksy nie kosztują zapisów. Koszt utrzymania widać tam, gdzie indeks dostaje wiele wpisów w stosunku do pozostałej pracy zapisu: w J1 we wszystkich trzech SZBD oraz w sześciu z ośmiu komórek U1 i U5 iloraz wynosi co najmniej 1,1. W transakcjach C3 i C4 dodane indeksy dostają dwa lub trzy wpisy na transakcję, a czas wyznacza reszta pracy transakcji. Wtedy kierunek zmiany średniej rozstrzyga rozrzut przebiegów. Ta sama przyczyna sprawia, że kilka komórek potwierdza hipotezę tylko formalnie, z ilorazem między 1,00 a 1,02: C2 w PostgreSQL i Neo4j, C3 w PostgreSQL i MySQL oraz C4 w MongoDB i Neo4j.

Jakościowa reguła bez progu (rozdz. M10) jest więc wrażliwa na rozrzut przebiegów przy ilorazach bliskich 1. Wniosek merytoryczny brzmi: indeksy znacząco przyspieszają odczyty, które bez nich skanują całą tabelę, i spowalniają zapisy, które zmieniają wiele kluczy indeksu. W krótkich transakcjach biznesowych koszt indeksów jest zwykle mniejszy od dokładności naszego pomiaru. Wyjątkami są C4 w MySQL i C3 w MongoDB.

## Dane JSON

Indeksy JSON dają największe przyspieszenie odczytu w całym projekcie. J2, czyli wyszukanie zdarzeń osoby według e-maila lub telefonu na potrzeby RODO, w BASE przegląda cały dziennik zdarzeń, a w IDX odczytuje tylko zdarzenia tej osoby (@tab:access-json-L). Te same indeksy najbardziej spowalniają zapis: J1 w MySQL ma najwyższy iloraz IDX / BASE wśród wstawień mierzonych w BASE i IDX (@tab:ba-json-L), a wśród wszystkich zapisów wyższy ma tylko aktualizacja U1 w MySQL. PostgreSQL jest najszybszy w J2, J3 i J6, a MongoDB, który przechowuje dokumenty natywnie, w J1 i J4. W J5 MongoDB remisuje z MySQL. W Neo4j przechowujemy JSON jako tekst, bez indeksów ścieżek, co wyklucza ten SZBD z analizy danych półstrukturalnych.

## Rekomendacja dla Bagażomatu

Dla Bagażomatu rekomendujemy PostgreSQL. Przemawiają za tym trzy powody:

- Wydajność: przy rozmiarze L PostgreSQL jest najszybszy w większości scenariuszy i ma najmniejszą średnią krotność względem najszybszego SZBD (tab. {{ ref("tab:summary") }} sprawozdania). Wygrywa odczyty, których używa aplikacja: szczegóły zamówienia R1, „Moje rezerwacje” R2, wyszukiwanie automatów z wolną skrytką R3 i przesyłki do odbioru R4.
- Integralność w bazie: ograniczenie wykluczające wyklucza nakładanie się rezerwacji jednej skrytki bez kodu aplikacji. MySQL potrzebuje do tego wyzwalaczy z blokadą, a MongoDB i Neo4j nie mają takich ograniczeń (rozdz. M1 i M2).
- Komplet funkcji w jednym SZBD: PostGIS obsługuje wyszukiwanie najbliższych automatów, a `jsonb` z indeksami GIN i indeksami wyrażeń obsługuje dziennik zdarzeń i żądania RODO.

Aplikację Bagażomat zbudowaliśmy na PostgreSQL przed pomiarami (rozdz. M3). Wyniki potwierdzają ten wybór. Rekomendacja ma też koszty. MySQL jest szybszy w aktualizacji według klucza U1 i w unieważnieniu kodów U6, a w U5 remisuje z PostgreSQL (rozdz. M6). PostgreSQL jest najwolniejszy w aktualizacjach zbiorowych U4 i U6. Te zapisy wykonują jednak zadania okresowe i administracyjne, a nie klient czekający na odpowiedź. PostgreSQL nie ma wbudowanego shardingu (rozdz. M1), ale przy rozmiarze L wszystkie scenariusze działają na jednym serwerze w czasie poniżej limitu.

Z analizy indeksów wynika wniosek dla schematu Bagażomatu: w PostgreSQL żaden plan IDX zapisany przy rozmiarze L nie używa IX2 (@tab:access-core-L). IX2 można więc pominąć w PostgreSQL. Pozostałe indeksy IDX skracają w PostgreSQL odczyty, które obsługują (R4, R6, R7, J2 i J4), i warto je zachować.

## Zagrożenia trafności

- Jedno stanowisko. Wszystkie pomiary pochodzą z jednego komputera (rozdz. M4). Czasy bezwzględne zależą od procesora, dysku, systemu plików i warstwy Dockera, więc przenosimy na inne środowiska tylko proporcje między SZBD, a nie wartości.
- Trzy przebiegi. Średnia z trzech przebiegów nie pozwala na test statystyczny. Kilka komórek ma współczynnik zmienności powyżej 15% (rozdz. M12). Przy ilorazach bliskich 1 rozstrzygnięcie H1 zależy od rozrzutu, co pokazuje tab. {{ ref("tab:failing-L") }} sprawozdania.
- Jeden klient. Nie mierzymy pracy wielu równoczesnych klientów. Blokady, konflikty transakcji i rywalizacja o zasoby mogą zmienić kolejność SZBD, zwłaszcza w zapisach C3 i C4 i w MySQL, który zastępuje ograniczenia wykluczające wyzwalaczami z blokadą.
- Dane syntetyczne. Generator tworzy dane według rozkładów, które przyjęliśmy (rozdz. M2). Inne udziały statusów albo dat zmienią selektywność warunków, a od selektywności zależy plan, na przykład wybór skanu sekwencyjnego w R5 w PostgreSQL.
- Plany. Plan zapisujemy dla pierwszego zestawu parametrów scenariusza i tylko dla rozmiarów S i L. Inne parametry mogą dać inny plan. Planów zapytań wewnątrz transakcji zapisu nie zapisujemy (rozdz. M4).
- Kolejność przebiegów. W każdej parze BASE i IDX runner mierzy najpierw BASE, a zaraz potem IDX (rozdz. M4). Kolejność nie jest równoważona, więc przy ilorazach bliskich 1 kierunek może od niej zależeć.
- Sesje pomiarowe i odtwarzanie migawek. Każdy rozmiar mierzyliśmy w osobnej sesji. W scenariuszach z 1000 krótkich transakcji (C3, C4, U2, D2) czas wyznacza głównie trwałe zatwierdzenie, którego opóźnienie zależy od dysku stanowiska. Przed każdym przebiegiem zapisu runner odtwarza migawkę pełną kopią plików bazy i nie czeka na zapis tej kopii na dysk (rozdz. M4). Zapis kopii może więc nakładać się na rozgrzewkę i pomiar przebiegu zapisu, a skopiowane pliki leżą w pamięci podręcznej systemu hosta. Oba efekty dotyczą BASE i IDX jednakowo, ale zwiększają rozrzut przebiegów zapisu.
- Konfiguracja SZBD. Ustawienia opierają się na wspólnych zasadach, a nie na osobnym strojeniu każdego SZBD (rozdz. M4). W MySQL konfiguracja IDX ma nową próbkę statystyk tabel z indeksami IX1–IX4, więc BASE i IDX różnią się w MySQL nie tylko indeksami.
- Modele danych. Wyniki dotyczą naszych modeli: osadzenia w MongoDB, kolekcji `shipLinks`, węzłów i relacji w Neo4j oraz wyzwalaczy w MySQL (rozdz. M2). Inny model w tym samym SZBD może dać inne czasy.
- Pomiar po stronie klienta. Czas obejmuje sterownik języka Python i sieć Dockera. Sterowniki czterech SZBD mają różny narzut, który wchodzi do wyniku.
