# Dane półstrukturalne JSON (opcja 5.0)

Historia zdarzeń `audit_event_` ma dwie kolumny JSON: `actor_` to migawka wykonawcy z polem `kind` i danymi znanymi w chwili zdarzenia (np. e-mail klienta, telefon odbiorcy), a `changes_` to tablica zmienionych pól `{f, old, new}`. Struktura zależy od rodzaju zdarzenia, więc nie pasuje do stałych kolumn. Kwit zapisuje zdarzenie w tej samej transakcji co zmianę, a jego API udostępnia historię zamówienia. Scenariusze J1–J6 odpowiadają obowiązkom RODO (dostęp do danych osoby, pseudonimizacja) i usuwaniu zdarzeń po okresie przechowywania.

- **PostgreSQL**: typ `jsonb`; JX1 to indeksy B-drzewa na wyrażeniach `actor_ ->> 'email'` i `'phone'`, a JX2 indeks GIN `jsonb_path_ops` dla operatora zawierania `@>`.
- **MySQL**: typ `JSON`; JX1 to indeksy funkcyjne, które działają tylko z identycznym wyrażeniem (`CAST`, `COLLATE`), a JX2 indeks wielowartościowy dla `MEMBER OF`.
- **MongoDB**: dokument BSON w kolekcji `auditEvents`; JX1 to indeksy częściowe na `actor.email` i `actor.phone`, a JX2 indeks wielokluczowy `{changes.f, changes.new}`.
- **Neo4j**: właściwość węzła nie może być mapą, więc migawka i lista zmian są tekstem JSON. Cypher bez biblioteki APOC nie czyta klucza z tekstu, a indeks obejmuje całą wartość, więc Neo4j nie wykonuje scenariuszy JSON.

{{ dataset("ba-json", "Średni czas z 3 przebiegów [ms] scenariuszy JSON w konfiguracjach BASE i IDX, rozmiar L; J3 i J6 mierzone tylko w IDX") }}

@Tab:ba-json pokazuje, że J2 ma największy zysk z indeksu w całym projekcie (@fig:J2-ba). W BASE każdy SZBD przegląda całą historię zdarzeń, aby znaleźć nieliczne zdarzenia jednej osoby: {{ ms("J2", "mysql", "base") }} ms w MySQL. Z JX1 czyta tylko te zdarzenia, a iloraz IDX / BASE wynosi {{ ratio("J2", "pg") }} w PostgreSQL, {{ ratio("J2", "mysql") }} w MySQL i {{ ratio("J2", "mongo") }} w MongoDB. J4 zyskuje mniej, bo JX2 nie zawiera daty i zwraca zdarzenia ze wszystkich miesięcy. Ceną jest zapis: J1 dodaje wpisy JX1 i po kilka wpisów JX2 na zdarzenie, więc w MySQL działa w IDX wyraźnie dłużej (iloraz {{ ratio("J1", "mysql") }}).

{{ fig("J2-ba", "J2 (RODO art. 15: zdarzenia osoby według e-maila lub telefonu): iloraz IDX / BASE dla S, M i L (słupek), obok iloraz i średnie czasy BASE → IDX [ms]", "12cm") }}

@Tab:json-means podaje średnie czasy J1–J6 w konfiguracji IDX dla trzech rozmiarów. Przy L PostgreSQL jest najszybszy w J2, J3 i J6, a MongoDB, który przechowuje dokumenty natywnie, w J1 i J4. W J5 MongoDB ({{ ms("J5", "mongo", "idx") }} ms) i MySQL ({{ ms("J5", "mysql", "idx") }} ms) remisują: zakresy ich przebiegów ({{ span("J5", "mongo", "idx") }} i {{ span("J5", "mysql", "idx") }} ms) się nakładają, a oba są szybsze od PostgreSQL. Przy S i M najkrótszą średnią w J5 ma PostgreSQL, a w pozostałych scenariuszach najszybsze są te same SZBD co przy L. Wykres czasów J1–J6 dla S, M i L zawiera rozdz. M5, a wykresy pozostałych par rozdz. M6.

{{ dataset("json-means", "Średni czas z 3 przebiegów [ms] scenariuszy JSON, IDX, rozmiary S, M i L; pogrubienie: najkrótsza średnia przy danym rozmiarze, w J5 przy L remis MongoDB i MySQL") }}
