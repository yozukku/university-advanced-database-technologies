# Wnioski i rekomendacja

## Wnioski

1. **PostgreSQL jest najszybszy w większości scenariuszy** i ma najmniejszą średnią krotność czasu względem najszybszego SZBD przy każdym rozmiarze (@tab:summary). Wygrywa odczyty ze złączeniami i agregacją oraz odczyt przestrzenny R3 (rozdz. 6).
2. **Model danych decyduje o wyniku tam, gdzie zmienia ilość pracy.** Osadzenie w MongoDB przyspiesza operacje, w których jedna zmiana dokumentu obejmuje też dane osadzone (D5, U3, U4) i przejście po gotowych połączeniach (R8), ale spowalnia dopisywanie i usuwanie pojedynczych wpisów osadzonych (C2, D3). Neo4j nie wygrywa żadnego scenariusza, także zapytania o zasięg sieci R8.
3. **MySQL wygrywa aktualizacje wielu wierszy jednej tabeli** (U1, U6; w U5 remisuje z PostgreSQL), bo InnoDB zmienia wiersz w miejscu i dopisuje wpisy tylko w indeksach, których klucz się zmienia, a PostgreSQL przy zmianie kolumny z predykatu indeksu zapisuje nową wersję wiersza z wpisami we wszystkich indeksach tabeli.
4. **Indeksy przyspieszają odczyty selektywne o rzędy wielkości** (R4, J2), odczyty z przedziału czasu R5–R7 słabiej, a zapisy zmieniające klucze indeksu spowalniają (U1, U5, J1). Ścisła reguła obala jednak H1 dla PostgreSQL i Neo4j, a więc także ogólnie (rozdz. 9). Jedyna przyczyna strukturalna to R5 w PostgreSQL, w którym planista zapytań nie używa IX2. W pozostałych takich komórkach (C3, C4, C6) koszt indeksów jest mniejszy od rozrzutu przebiegów. W MySQL i MongoDB hipoteza się potwierdza, ale część ich komórek zapisu też mieści się w tym rozrzucie.
5. **JSON:** indeksy na ścieżkach JSON dają największy zysk w projekcie (J2, RODO art. 15) i największy koszt wstawienia (J1 w MySQL). Neo4j bez map we właściwościach nie obsługuje danych półstrukturalnych.

## Rekomendacja dla Bagażomatu

Pomiary potwierdzają wybór PostgreSQL dokonany na podstawie funkcji aplikacji (rozdz. 1). PostgreSQL wygrywa odczyty, z których korzysta aplikacja: szczegóły zamówienia R1, lista „Moje” R2, wyszukiwanie automatów R3 i przesyłki do odbioru R4. Zakaz podwójnej rezerwacji zapewnia ograniczenie EXCLUDE bez kodu aplikacji, a PostGIS i `jsonb` z indeksami obsługują mapę i historię zdarzeń w jednym SZBD. Ceną są wolniejsze aktualizacje wielu wierszy U1, U4 i U6, ale wykonują je zadania okresowe, a nie klient czekający na odpowiedź. W PostgreSQL warto zachować IX1, IX3, IX4, JX1 i JX2, a IX2 można pominąć, bo planista go nie używa przy rozmiarze L.

## Zagrożenia trafności

- Jedno stanowisko: przenosimy proporcje między SZBD, a nie czasy bezwzględne. Neo4j przed każdym przebiegiem zapisu uruchamia od nowa maszynę wirtualną Javy (JVM), co zawyża jego czasy zapisu względem długo działającego serwera.
- Trzy przebiegi bez testu statystycznego: przy ilorazach bliskich 1 kierunek zależy od rozrzutu.
- Jeden klient: brak pomiaru współbieżności, która może zmienić kolejność w C3 i C4.
- Dane syntetyczne: inne rozkłady zmienią selektywność, a z nią plany (np. R5 w PostgreSQL).
- Nasze modele danych: inne osadzenie w MongoDB albo inny graf w Neo4j mogą dać inne czasy. Każdy model działa w innym SZBD, więc wpływu modelu nie oddzielamy od wpływu silnika, a dane pochodne `shipLinks` i `SHIPS_TO` to denormalizacja, której model relacyjny nie ma.

Ograniczenia protokołu pomiaru opisuje rozdz. M3.
