# Indeksy i plany zapytań

## Czasy przed i po dodaniu indeksów

@Tab:ba-core porównuje średnie czasy scenariuszy podstawowych w konfiguracjach BASE i IDX przy rozmiarze L. Oba pomiary każdej pary BASE i IDX startują z migawki tych samych danych. Zmianę czasu w IDX dla komórek H1 pokazuje @fig:h1-L (rozdz. 9): dla odczytów krotność przyspieszenia [×], dla zapisów zmianę w procentach. Wykresy pozostałych par dla S, M i L zawiera rozdz. M6.

{{ dataset("ba-core", "Średni czas z 3 przebiegów [ms] w konfiguracjach BASE i IDX, rozmiar L, scenariusze podstawowe") }}

Odczyty R4–R7 działają w IDX szybciej we wszystkich SZBD poza R5 w PostgreSQL. Największy zysk ma R4, który wybiera przesyłki jednego odbiorcy po telefonie (@fig:R4-ba): bez IX1 każdy SZBD przegląda wszystkie przesyłki, a z IX1 czyta kilka wpisów indeksu. W MongoDB czas spada z {{ ms("R4", "mongo", "base") }} ms do {{ ms("R4", "mongo", "idx") }} ms. R5–R7 zyskują mniej, bo indeks skraca tylko wybór wierszy z przedziału czasu, a tysiące wybranych wierszy trzeba jeszcze połączyć z rezerwacją i skrytką.

Zapisy płacą za utrzymanie indeksów. U1 i U5 zmieniają kolumnę dodanego indeksu w 5000 wierszy, więc ich średnie w IDX są wyższe we wszystkich SZBD (@fig:U1-ba), najwyraźniej w MySQL: iloraz U1 wynosi {{ ratio("U1", "mysql") }}. Przy L w 4 z 8 komórek U1 i U5 różnica mieści się jednak w rozrzucie przebiegów (≈ na @fig:h1-L). W transakcjach C3 i C4 dodane indeksy dostają dwa lub trzy wpisy obok wyszukania skrytek, kilku wstawień i zatwierdzenia na dysk, więc średnie BASE i IDX różnią się o mniej niż 10%, w obie strony. U3 nie należy do zbiorów H1, ale szuka swoich wierszy po statusie zamówienia, pierwszej kolumnie klucza IX2. PostgreSQL, MySQL i Neo4j nadal wyszukują je przez indeks `order_awaiting_payment__idx` z BASE (w PostgreSQL częściowy, w MySQL funkcyjny z wyrażeniem `CASE`, w Neo4j zakresowy na terminie płatności), więc IX2 dodaje im tylko koszt aktualizacji. MongoDB wybiera w IDX IX2, który przegląda {{ examined("U3", "mongo", "idx") }} kluczy wobec {{ examined("U3", "mongo", "base") }} w indeksie z BASE, a każda zmiana statusu przenosi też wpis IX2, więc U3 zwalnia u niego z {{ ms("U3", "mongo", "base") }} ms do {{ ms("U3", "mongo", "idx") }} ms.

{{ fig("R4-ba", "R4 (przesyłki do odbioru według telefonu): iloraz IDX / BASE dla S, M i L (słupek), obok iloraz i średnie czasy BASE → IDX [ms]", "11.5cm") }}

{{ fig("U1-ba", "U1 (zakończenie 5000 opłaconych zamówień): iloraz IDX / BASE dla S, M i L (słupek), obok iloraz i średnie czasy BASE → IDX [ms]", "11.5cm") }}

## Plany zapytań

@Tab:access-L zestawia ścieżki dostępu z planów wykonania przy rozmiarze L: pierwszy krok czytania danych w BASE i krok IDX na dodanym indeksie, a pod nimi liczbę przejrzanych wierszy. Jest to suma wierszy odczytanych przez wszystkie kroki dostępu planu we wszystkich tabelach, w PostgreSQL razem z wierszami odrzuconymi przez filtr, w MongoDB liczba przejrzanych dokumentów. Dlatego R4 w PostgreSQL ma w BASE {{ examined("R4", "pg", "base") }} przejrzanych wierszy, więcej niż tabela `shipment_` (@tab:volume): to wszystkie przesyłki i po jednym wierszu skrytki i automatu. W BASE odczyty przeglądają całą tabelę, kolekcję albo etykietę (`Seq Scan`, `ALL`, `COLLSCAN`, `NodeByLabelScan`), a J4 w MySQL cały indeks (`index`). W IDX każdy SZBD wchodzi przez dodany indeks, z jednym wyjątkiem.

{{ dataset("access-L", "Ścieżka dostępu BASE → IDX i liczba przejrzanych wierszy BASE → IDX w planach wykonania, rozmiar L") }}

@Fig:plan-R4-pg pokazuje wyciąg z planu R4 w PostgreSQL. W BASE `Seq Scan` przegląda całą tabelę `shipment_` i odrzuca filtrem prawie wszystkie wiersze. W IDX `Bitmap Index Scan` na IX1 czyta tylko pasujące wpisy, a dalsze kroki planu są takie same.

{{ plan("R4", "pg", "L", "Wyciąg z planu R4 w PostgreSQL przy rozmiarze L: BASE i IDX (rows: wiersze na wykonanie, loops: liczba wykonań)") }}

R5 w PostgreSQL to jedyny odczyt, którego plan IDX nie używa dodanego indeksu. Warunek wybiera około 9% zamówień, a planista zapytań ocenia równoległy `Seq Scan` jako tańszy od odczytu przez IX2. Przy S ten sam odczyt używa IX2. Wyciągi planów R4 i R5 we wszystkich SZBD zawiera rozdz. M6.
