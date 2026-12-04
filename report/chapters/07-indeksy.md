# Indeksy i plany zapytań

## Czasy przed i po dodaniu indeksów

@Tab:ba-core porównuje średnie czasy scenariuszy podstawowych w konfiguracjach BASE i IDX przy rozmiarze L. Każda para startuje z migawki tych samych danych. Ilorazy IDX / BASE pokazuje @fig:h1-L (rozdz. 9), a wykresy wszystkich par dla S, M i L zawiera rozdz. M7.

{{ dataset("ba-core", "Średni czas z 3 przebiegów [ms] w konfiguracjach BASE i IDX, rozmiar L, scenariusze podstawowe") }}

Odczyty R4–R7 działają w IDX szybciej we wszystkich SZBD poza R5 w PostgreSQL. Największy zysk ma R4, który wybiera przesyłki jednego odbiorcy po telefonie (@fig:R4-ba): bez IX1 każdy SZBD przegląda wszystkie przesyłki, a z IX1 czyta kilka wpisów indeksu. W MongoDB czas spada z {{ mean("R4", "mongo", "base") }} ms do {{ mean("R4", "mongo", "idx") }} ms. R5–R7 zyskują mniej, bo indeks skraca tylko wybór wierszy z okna czasu, a tysiące wybranych wierszy trzeba jeszcze połączyć z rezerwacją i skrytką.

{{ fig("R4-ba", "R4 (przesyłki do odbioru według telefonu): średni czas w BASE i IDX dla S, M i L, nad parą iloraz IDX / BASE; skala logarytmiczna", "12cm") }}

Zapisy płacą za utrzymanie indeksów. U1 i U5 zmieniają kolumnę dodanego indeksu w 5000 wierszy, więc w IDX są wolniejsze we wszystkich SZBD (@fig:U1-ba), najwyraźniej w MySQL: iloraz U1 wynosi {{ ratio("U1", "mysql") }}. W transakcjach C3 i C4 dodane indeksy dostają dwa lub trzy wpisy obok wyszukania skrytek, kilku wstawień i zatwierdzenia na dysk, więc różnica BASE i IDX mieści się w rozrzucie przebiegów. U3 jest wyjątkiem: aktualizacja szuka swoich wierszy po statusie zamówienia, ale PostgreSQL, MySQL i Neo4j nadal używają indeksu częściowego z BASE, więc IX2 dodaje tylko koszt.

{{ fig("U1-ba", "U1 (zamknięcie 5000 opłaconych zamówień): średni czas w BASE i IDX dla S, M i L, nad parą iloraz IDX / BASE; skala logarytmiczna", "12cm") }}

## Plany zapytań

@Tab:access-L zestawia ścieżki dostępu z planów wykonania przy rozmiarze L: pierwszy krok czytania danych w BASE i krok IDX na dodanym indeksie, a pod nimi liczbę przejrzanych wierszy. W BASE odczyty przeglądają całą tabelę, kolekcję albo etykietę (`Seq Scan`, `ALL`, `COLLSCAN`, `NodeByLabelScan`). W IDX każdy SZBD wchodzi przez dodany indeks, z jednym wyjątkiem.

{{ dataset("access-L", "Ścieżka dostępu BASE → IDX i liczba przejrzanych wierszy BASE → IDX w planach wykonania, rozmiar L") }}

@Fig:plan-R4-pg pokazuje wyciąg z planu R4 w PostgreSQL. W BASE `Seq Scan` przegląda całą tabelę `shipment_` i odrzuca filtrem prawie wszystkie wiersze. W IDX `Bitmap Index Scan` na IX1 czyta tylko pasujące wpisy, a dalsze kroki planu są takie same.

{{ plan("R4", "pg", "L", "Wyciąg z planu R4 w PostgreSQL przy rozmiarze L: BASE i IDX (rows: wiersze na wykonanie, loops: liczba wykonań)") }}

R5 w PostgreSQL to jedyny odczyt, którego plan IDX nie używa dodanego indeksu. Warunek wybiera około 9% zamówień, a planista ocenia równoległy `Seq Scan` z dwoma procesami jako tańszy od odczytu przez IX2. Przy S ten sam odczyt używa IX2. Wyciągi planów R4 i R5 we wszystkich SZBD oraz czas budowy i rozmiar indeksów zawiera rozdz. M7.
