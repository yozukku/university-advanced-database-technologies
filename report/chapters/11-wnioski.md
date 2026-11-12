# Wnioski i rekomendacja

## Wnioski

1. **PostgreSQL jest najszybszy w większości scenariuszy** i ma najmniejszą średnią krotność czasu względem najszybszego SZBD (@tab:summary-L). Wygrywa odczyty ze złączeniami i agregacją oraz odczyt przestrzenny R3, w którym indeks ograniczenia EXCLUDE od razu wskazuje zajęte skrytki.
2. **Model danych decyduje o wyniku tam, gdzie zmienia ilość pracy.** Osadzenie w MongoDB przyspiesza operacje na całym zamówieniu (D5, U3, U4) i przejście po gotowych połączeniach (R8), ale spowalnia dopisywanie i usuwanie pojedynczych wpisów osadzonych (C2, D3). Neo4j nie wygrywa żadnego scenariusza, także zapytania o zasięg sieci R8.
3. **MySQL wygrywa aktualizacje według klucza** (U1, U5, U6), bo InnoDB zmienia tylko wiersz w indeksie klastrowym, a PostgreSQL przy zmianie kolumny z predykatu indeksu zapisuje nowe wpisy we wszystkich indeksach tabeli.
4. **Indeksy przyspieszają odczyty selektywne o rzędy wielkości** (R4, J2), odczyty okien czasu kilkukrotnie, a zapisy zmieniające klucze indeksu spowalniają (U1, U5, J1). W krótkich transakcjach biznesowych ich koszt ginie w rozrzucie pomiaru, dlatego ścisła reguła obala H1 dla każdego SZBD (rozdz. 9).
5. **JSON:** indeksy na ścieżkach JSON dają największy zysk w projekcie (J2, RODO art. 15) i największy koszt zapisu (J1 w MySQL). Neo4j bez map we właściwościach nie obsługuje danych półstrukturalnych.

## Rekomendacja dla Bagażomatu

Wybór PostgreSQL dokonany na podstawie funkcji aplikacji (rozdz. 1) pomiary potwierdzają. PostgreSQL wygrywa odczyty, z których korzysta aplikacja: szczegóły zamówienia R1, „Moje rezerwacje” R2, wyszukiwanie automatów R3 i przesyłki do odbioru R4. Zakaz podwójnej rezerwacji zapewnia ograniczenie EXCLUDE bez kodu aplikacji, a PostGIS i `jsonb` z indeksami obsługują mapę i historię zdarzeń w jednym SZBD. Ceną są wolniejsze aktualizacje zbiorowe U4 i U6, ale wykonują je zadania okresowe, a nie klient czekający na odpowiedź. W PostgreSQL warto zachować IX1, IX3, IX4, JX1 i JX2, a IX2 można pominąć, bo planista go nie używa przy rozmiarze L.

## Zagrożenia trafności

- Jedno stanowisko i maszyna wirtualna: przenosimy proporcje między SZBD, a nie czasy bezwzględne.
- Trzy przebiegi bez testu statystycznego: przy ilorazach bliskich 1 kierunek zależy od rozrzutu.
- Jeden klient: brak pomiaru współbieżności, która może zmienić kolejność w C3 i C4.
- Dane syntetyczne: inne rozkłady zmienią selektywność, a z nią plany (np. R5 w PostgreSQL).
- Nasze modele danych: inne osadzenie w MongoDB albo inny graf w Neo4j mogą dać inne czasy.

Pełną wersję wniosków i zagrożeń zawiera rozdz. M11.
