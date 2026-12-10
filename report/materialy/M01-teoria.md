# Teoria: awaryjność, bezpieczeństwo, migracje, integracje i skalowalność

Rozdział rozwija pięć tematów teorii z regulaminu, osobno dla każdego z czterech SZBD. Opis, zalety, wady, udogodnienia, ograniczenia i obszary biznesowe każdego SZBD podaje rozdz. 2 sprawozdania. Opisy opierają się na dokumentacji i stronach producentów, sprawdzonych 20 listopada 2026 r.

## PostgreSQL 17

### Awaryjność

Podstawą jest dziennik zapisu z wyprzedzeniem (WAL). Zmiana trafia do plików danych dopiero po utrwaleniu opisującego ją rekordu WAL, więc po awarii baza odtwarza brakujące zmiany z dziennika. Kopia bazowa z archiwum WAL pozwala odtworzyć stan z dowolnej chwili po wykonaniu kopii (PITR). Replikacja może być asynchroniczna lub synchroniczna. W trybie synchronicznym przełączenie na serwer zapasowy nie traci zatwierdzonych transakcji. PostgreSQL nie zawiera jednak oprogramowania, które wykrywa awarię serwera głównego i powiadamia serwer zapasowy. Sumy kontrolne stron włącza się w initdb albo później, przy zatrzymanym serwerze.

### Bezpieczeństwo

Dostępem zarządzają role. Rola może być użytkownikiem, grupą albo jednym i drugim, jest właścicielem obiektów i nadaje do nich uprawnienia innym rolom. Polityki bezpieczeństwa wierszy (RLS) ograniczają, które wiersze dany użytkownik odczyta lub zmieni. Serwer uwierzytelnia m.in. hasłem, przez GSSAPI (Kerberos, Active Directory), LDAP, RADIUS i certyfikaty. Hasła przechowuje jako skróty, preferując SCRAM. Połączenia szyfruje TLS, a plik pg_hba.conf może wymusić szyfrowanie dla wybranych hostów. Moduł pgcrypto szyfruje wybrane kolumny. Do szyfrowania danych w spoczynku dokumentacja wskazuje szyfrowanie systemu plików lub urządzenia blokowego.

### Migracje

pg_dump tworzy logiczny, spójny zrzut i nie blokuje przy tym zwykłych operacji. Zrzut można wczytać do nowszej wersji i na serwer o innej architekturze. pg_upgrade przenosi pliki danych do nowej wersji głównej bez zrzutu, a z opcją `--link` lub `--clone` prawie bez kopiowania. Replikacja logiczna działa między wersjami głównymi, więc serwer można zaktualizować przez przełączenie na zsynchronizowaną kopię. Przy aktualizacji z wersji 17 nie trzeba już usuwać slotów replikacji logicznej. DDL jest transakcyjny, więc nieudaną migrację schematu, nawet z CREATE TABLE, można wycofać. COPY przenosi dane między tabelami a plikami.

### Integracje

Dystrybucja zawiera biblioteki libpq (C) i ECPG. Pozostałe sterowniki, np. JDBC, to osobne projekty. Opakowania danych obcych (FDW, część standardu SQL/MED) pokazują zewnętrzne źródła jako tabele w zwykłych zapytaniach. LISTEN i NOTIFY przekazują powiadomienia między procesami jednej bazy. Dekodowanie logiczne przesyła strumień zmian do odbiorców zewnętrznych, np. do replikacji lub audytu. Replikacja logiczna działa w modelu publikacji i subskrypcji. PostGIS współpracuje z narzędziami GIS, m.in. QGIS i GeoServer.

### Skalowalność

W pionie PostgreSQL wykorzystuje wiele procesorów. Z wykonaniem równoległym wiele zapytań działa ponad dwa razy szybciej, choć nie każde zapytanie na tym zyskuje. Partycjonowanie dzieli dużą tabelę na mniejsze części fizyczne. Według dokumentacji opłaca się zwykle wtedy, gdy tabela przekracza pamięć RAM serwera. Odczyty skalują się poziomo przez serwery hot standby. Podział danych między serwery i zapytanie na wielu serwerach wymagają aplikacji lub zewnętrznych narzędzi, np. PL/Proxy. Producent podaje, że w produkcji działają klastry z wieloma terabajtami danych, a wyspecjalizowane systemy obsługują petabajty.

## MySQL 8.4 LTS

### Awaryjność

InnoDB zapisuje zmiany w dzienniku redo. Po awarii serwer odtwarza z niego niedokończone zmiany, zanim przyjmie połączenia. Bufor podwójnego zapisu (doublewrite) trzyma kopię strony, więc przerwany zapis strony da się naprawić podczas odtwarzania. Dziennik binarny rejestruje zmiany danych dla replik i dla odtwarzania stanu z wybranej chwili: po przywróceniu kopii serwer wykonuje ponownie zdarzenia zapisane po niej. Replikacja jest domyślnie asynchroniczna. W trybie półsynchronicznym zatwierdzenie czeka, aż co najmniej jedna replika potwierdzi odbiór transakcji. Group Replication uzgadnia kolejność transakcji algorytmem Paxos i sama wykrywa awarię członka grupy. InnoDB Cluster łączy co najmniej trzy serwery z Group Replication, MySQL Router i MySQL Shell, a po awarii serwera głównego sam promuje serwer zapasowy.

### Bezpieczeństwo

Uprawnienia nadaje się kontom i rolom, czyli nazwanym zbiorom uprawnień. Domyślna wtyczka uwierzytelniania caching_sha2_password przechowuje hasło jako skrót SHA-256. Od wersji 8.4.0 przestarzała wtyczka mysql_native_password jest domyślnie wyłączona, a słabych szyfrów TLS nie można już ustawić. Klienci domyślnie próbują połączenia szyfrowanego, a zmienna require_secure_transport każe serwerowi odrzucać połączenia nieszyfrowane. InnoDB szyfruje w spoczynku przestrzenie tabel oraz dzienniki redo i undo. Klucz główny z modułu keyring szyfruje klucze przestrzeni tabel. Każda edycja ma moduł keyring zapisujący klucze w pliku lokalnym, a moduły dla zewnętrznych sejfów kluczy należą do edycji Enterprise.

### Migracje

mysqldump tworzy kopię logiczną: polecenia SQL, które odtwarzają obiekty i dane, także na innym serwerze. Z opcją `--single-transaction` zapisuje spójny stan tabel InnoDB bez blokowania aplikacji. Dokumentacja zastrzega, że przy dużych danych nie jest to rozwiązanie szybkie ani skalowalne, i poleca narzędzia MySQL Shell, które zrzucają dane wieloma wątkami i z kompresją^,^. Wtyczka clone kopiuje fizyczny stan danych InnoDB z innego serwera i służy do zakładania replik. W obrębie serii LTS można aktualizować i cofać wersję w miejscu, a przejście do kolejnej serii LTS nie może żadnej pominąć. Słownik danych i tabele systemowe serwer aktualizuje sam przy starcie. DDL nie jest transakcyjny: każde polecenie DDL niejawnie kończy bieżącą transakcję, więc nieudanej migracji schematu nie wycofa ROLLBACK. Dodanie kolumny domyślnie zmienia tylko metadane, a indeks pomocniczy powstaje bez blokowania zapisów.

### Integracje

Oracle rozwija sterowniki Connector/J (JDBC), Connector/ODBC, Connector/NET, Connector/Python, Connector/C++ i Connector/Node.js oraz API języka C. Inne języki mają sterowniki zewnętrzne. Domyślnie włączony X Plugin obsługuje X Protocol, przez który MySQL Shell i sterowniki używają MySQL jako magazynu dokumentów bez schematu (X DevAPI). Narzędzia zrzutu MySQL Shell zapisują dane do Oracle Cloud Infrastructure Object Storage i sprawdzają zgodność z usługą MySQL HeatWave.

### Skalowalność

W pionie serwer korzysta z wielu wątków. Partycjonowanie dzieli tabelę według reguł RANGE, LIST, HASH lub KEY na najwyżej 8192 partycje^,^. Odczyty skalują się poziomo przez repliki, ale wszystkie zapisy trafiają do serwera źródłowego. Group Replication w trybie wielu serwerów głównych przyjmuje zapisy na każdym członku grupy. Grupa liczy jednak najwyżej 9 serwerów, a ten tryb nie obsługuje kaskadowych kluczy obcych ani, domyślnie, poziomu SERIALIZABLE. Klaster bez współdzielonych zasobów (shared-nothing) z danymi w pamięci daje osobna technologia NDB Cluster.

## MongoDB 8.0

### Awaryjność

Silnik WiredTiger zapisuje punkty kontrolne i dziennik (journal). Po awarii baza wraca do ostatniego punktu kontrolnego i powtarza operacje z dziennika. Dziennik trafia na dysk co 100 ms albo od razu przy zapisie z `j: true`. Zmiany czekające jeszcze w buforze mogą zginąć przy nagłym wyłączeniu serwera. Zbiór replik (replica set) to grupa serwerów z tymi samymi danymi. Gdy serwer główny milczy dłużej niż 10 s, serwer zapasowy ogłasza wybór nowego serwera głównego. Mediana czasu wyboru zwykle nie przekracza 12 s. Od wersji 5.0 domyślne potwierdzenie zapisu to `w: "majority"`. Kopie zapasowe tworzy się migawkami systemu plików, narzędziem `mongodump` albo w Ops Managerze i Cloud Managerze.

### Bezpieczeństwo

Dostęp opiera się na rolach (RBAC). Rola nadaje uprawnienia do akcji na zasobie: bazie, kolekcji lub klastrze. Są role wbudowane i definiowane przez użytkownika. Kontrolę dostępu włącza opcja `security.authorization`. Domyślny mechanizm uwierzytelniania to SCRAM. Edycja Community obsługuje też certyfikaty x.509, a Kerberos, LDAP i OpenID Connect są w edycji Enterprise. Producent zaleca TLS dla wszystkich połączeń. Szyfrowanie w spoczynku (AES-256) obejmuje wszystkie pliki danych, tylko w edycji Enterprise. Queryable Encryption szyfruje pola po stronie klienta i pozwala je przeszukiwać bez ujawniania danych serwerowi. Od wersji 8.0 obsługuje też zapytania zakresowe^,^.

### Migracje

`mongodump` tworzy binarną kopię zawartości bazy, a `mongorestore` ją wczytuje. Producent przeznacza te narzędzia dla małych wdrożeń. `mongoimport` importuje pliki Extended JSON, CSV i TSV. Tak ładujemy dane w projekcie. Do wersji 8.0 przechodzi się z serii 7.0, a starsze wdrożenie aktualizuje się kolejno przez każdą wersję główną. Nowe funkcje 8.0 włącza dopiero zmiana `featureCompatibilityVersion`. Nowe pola można dodawać bez przepisywania dokumentów i bez migracji schematu. Bezpłatny Relational Migrator przenosi dane z Oracle, SQL Server, MySQL i PostgreSQL. Klucze obce może przy tym zamienić na osadzone dokumenty i tablice.

### Integracje

Producent rozwija oficjalne sterowniki dla 13 języków, m.in. C, C#, Go, Javy, Pythona i Rusta. Sterowniki i konektory mają licencję Apache 2.0. Strumienie zmian (change streams) pozwalają subskrybować zmiany kolekcji, bazy lub całego wdrożenia bez ręcznego czytania dziennika operacji (oplog). Działają w zbiorach replik i klastrach z shardingiem. Konektor Apache Kafka zapisuje dane z tematów Kafki w MongoDB i publikuje zmiany z MongoDB do Kafki.

### Skalowalność

MongoDB skaluje się poziomo przez sharding, czyli podział danych i obciążenia między serwery, kosztem bardziej złożonej infrastruktury. Klucz shardingu rozdziela dokumenty kolekcji między shardy, a każdy shard jest zbiorem replik. Router `mongos` kieruje zapytania, a serwery konfiguracyjne trzymają metadane klastra. Podział zakresowy kieruje zapytanie o zakres kluczy tylko do potrzebnych shardów. Podział haszowy równo rozkłada klucze rosnące, ale wtedy zapytania o zakres trafiają do wielu shardów. Wersja 8.0 pozwala cofnąć sharding kolekcji i przenieść kolekcję na inny shard, a resharding trwa w niej wyraźnie krócej. Indeks unikalny działa między shardami tylko wtedy, gdy zaczyna się od klucza shardingu. Odczyty można kierować do serwerów zapasowych, ale replikacja jest asynchroniczna, więc mogą zwrócić nieaktualne dane.

## Neo4j 5.26 Community

### Awaryjność

Dziennik transakcji zapisuje wszystkie zmiany danych, indeksów i ograniczeń. Punkt kontrolny zapisuje oczekujące zmiany z pamięci na dysk, domyślnie co 15 min lub co 100 000 transakcji. Po awarii baza przy starcie powtarza transakcje, których nie utrwalił jeszcze punkt kontrolny. Edycja Community nie ma klastra ani automatycznego przełączania na inny serwer. Kopie zapasowe wykonuje tylko offline^,^. W edycji Enterprise baza przyjmuje zapisy, dopóki działa większość jej serwerów głównych. Trzy takie serwery przetrwają awarię jednego, a pięć – awarię dwóch.

### Bezpieczeństwo

Edycja Community uwierzytelnia użytkowników natywnie, hasłem. Nie ma w niej ról, a każdy użytkownik ma uprawnienia administratora. Kontrola dostępu oparta na rolach i do podgrafu, integracja z LDAP i Active Directory oraz Kerberos są tylko w edycji Enterprise. Połączenia przez Bolt i HTTPS szyfruje TLS.

### Migracje

`neo4j-admin database import` ładuje pliki CSV do nowej, pustej bazy przy wyłączonym serwerze. Użytkownicy bez uprawnień administratora mogą wczytać CSV poleceniem Cypher `LOAD CSV`. W projekcie Neo4j dostaje dane pierwszym sposobem (rozdz. 3 sprawozdania). Edycja Community potrafi też odtworzyć bazę ze zrzutu. Z wersji 5.26 LTS bazę można zaktualizować online do każdej wersji 2025–2026. Przejście z 4.4 na 5.26 wymaga migracji baz na nowy serwer.

### Integracje

Klienci łączą się z bazą protokołem Bolt. Oficjalne sterowniki są dla .NET, Go, Javy, JavaScriptu i Pythona. Interfejs HTTP wykonuje polecenia Cypher przez żądania HTTP, ale dokumentacja zaleca sterownik, jeśli istnieje dla danego języka. Konektor Kafka zapisuje w bazie komunikaty z tematów Kafki i publikuje do nich zmiany z bazy. Jest też konektor Apache Spark. Przechwytywanie zmian (Change Data Capture) jest tylko w edycji Enterprise.

### Skalowalność

Edycja Community działa na jednym serwerze, więc skaluje się tylko w pionie. Pomaga tu duża pamięć podręczna stron. W edycji Enterprise klaster rozkłada odczyty na serwery pomocnicze (secondaries). Bazy złożone (composite databases), także z edycji Enterprise, pozwalają jednym zapytaniem Cypher czytać dane podzielone między wiele baz, np. shardy o wspólnym modelu.
