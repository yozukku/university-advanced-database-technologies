# Pełne wyniki

Rozdział podaje wynik każdej komórki pomiaru: średnią z trzech przebiegów mierzonych i w nawiasie ich minimum i maksimum (rozdz. M3). Wiersz to scenariusz i rozmiar, kolumna to SZBD, a „—” oznacza komórkę, której nie mierzymy. Medianę i współczynnik zmienności każdej komórki zawiera plik `results/qa.json`.

## Konfiguracja IDX

W IDX mierzymy wszystkie scenariusze. @Tab:full-C, @tab:full-R, @tab:full-U i @tab:full-D obejmują scenariusze podstawowe w czterech SZBD, a @tab:full-J scenariusze JSON w PostgreSQL, MySQL i MongoDB.

{{ dataset("full-C", "Średnie czasy scenariuszy tworzenia (C) w konfiguracji IDX, w nawiasie min–max") }}

{{ dataset("full-R", "Średnie czasy scenariuszy odczytu (R) w konfiguracji IDX, w nawiasie min–max") }}

{{ dataset("full-U", "Średnie czasy scenariuszy aktualizacji (U) w konfiguracji IDX, w nawiasie min–max") }}

{{ dataset("full-D", "Średnie czasy scenariuszy usuwania (D) w konfiguracji IDX, w nawiasie min–max") }}

{{ dataset("full-J", "Średnie czasy scenariuszy JSON (J) w konfiguracji IDX, w nawiasie min–max") }}

## Konfiguracja BASE

W BASE mierzymy tylko 15 scenariuszy z flagą BA (rozdz. M4). @Tab:full-base podaje ich wyniki; wyniki IDX tych samych komórek są w tabelach konfiguracji IDX.

{{ dataset("full-base", "Średnie czasy scenariuszy z flagą BA w konfiguracji BASE, w nawiasie min–max") }}
