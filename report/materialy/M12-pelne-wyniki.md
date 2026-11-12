# Pełne tabele wyników

Dodatek podaje dla każdej komórki pomiaru średnią, medianę, minimum, maksimum i współczynnik zmienności CV z trzech przebiegów mierzonych (rozdz. M4). Tabele powstają z `results/qa.json`, osobno dla każdego rozmiaru i konfiguracji indeksów. W konfiguracji IDX mierzymy wszystkie scenariusze, a w BASE tylko scenariusze z flagą BA (rozdz. M5). CV to odchylenie standardowe z próby trzech przebiegów podzielone przez ich średnią. Tabele od @tab:full-S-idx do @tab:full-L-base podają wyniki kolejno dla rozmiarów S, M i L.

## Rozmiar S

{{ dataset("full-S-idx", "Pełne wyniki dla rozmiaru S, konfiguracja IDX") }}

{{ dataset("full-S-base", "Pełne wyniki dla rozmiaru S, konfiguracja BASE") }}

## Rozmiar M

{{ dataset("full-M-idx", "Pełne wyniki dla rozmiaru M, konfiguracja IDX") }}

{{ dataset("full-M-base", "Pełne wyniki dla rozmiaru M, konfiguracja BASE") }}

## Rozmiar L

{{ dataset("full-L-idx", "Pełne wyniki dla rozmiaru L, konfiguracja IDX") }}

{{ dataset("full-L-base", "Pełne wyniki dla rozmiaru L, konfiguracja BASE") }}
