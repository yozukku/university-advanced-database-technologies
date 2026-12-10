# Wybrane systemy zarządzania bazami danych

## Opis czterech SZBD

**PostgreSQL 17** to obiektowo-relacyjny SZBD rozwijany przez społeczność na licencji podobnej do BSD[^pg-whatis]. Współbieżność opiera się na wielowersyjności (MVCC), więc odczyt nie blokuje zapisu[^pg-mvcc]. Oprócz kluczy, UNIQUE i CHECK ma ograniczenia wykluczające EXCLUDE, które z typami zakresowymi wyrażają regułę „przedziały jednego obiektu się nie nakładają”[^pg-constraints]. Rozszerzenia dodają m.in. dane przestrzenne PostGIS[^postgis], a typ `jsonb` przechowuje JSON w postaci binarnej z indeksami[^pg-json].

**MySQL 8.4 LTS** to relacyjny SZBD firmy Oracle na licencji GPL albo komercyjnej. Domyślny silnik InnoDB spełnia ACID, a dane tabeli porządkuje indeks klastrowy klucza głównego[^my-innodb]. CHECK nie może zawierać podzapytań, a indeks nie ma predykatu WHERE[^my-check], więc regułę wielu wierszy realizuje się wyzwalaczami. Typ JSON ma indeksy funkcyjne i wielowartościowe[^my-json].

**MongoDB 8.0** to dokumentowa baza danych. Rekord to dokument BSON z osadzonymi dokumentami i tablicami[^mg-intro]. Zasada modelowania brzmi: dane czytane razem przechowuj razem. Operacja na jednym dokumencie jest atomowa, a transakcje na wielu dokumentach wymagają zbioru replik[^mg-tx]. Sharding i replikacja z automatycznym przełączaniem są wbudowane[^mg-shard]. Serwer Community ma licencję SSPL[^mg-sspl].

**Neo4j 5.26 Community** to grafowa baza danych w modelu grafu właściwości. Węzeł wskazuje bezpośrednio swoich sąsiadów, więc przejście po relacji nie wymaga indeksu[^neo-native]. Zapytania pisze się w języku Cypher[^neo-cypher]. Edycja Community na licencji GPLv3 działa na jednym serwerze, nie ma ról ani kopii online, a spośród ograniczeń integralności obsługuje tylko unikalność właściwości[^neo-constraints]. Właściwość nie może być mapą[^neo-types].

## Zalety, wady, udogodnienia i ograniczenia

@Tab:zalety zestawia zalety, wady, udogodnienia i ograniczenia czterech SZBD.

| Cecha | PostgreSQL 17 | MySQL 8.4 LTS | MongoDB 8.0 | Neo4j 5.26 Community |
|---|---|---|---|---|
| Zalety | MVCC, EXCLUDE i typy zakresowe, 6 typów indeksów, indeksy częściowe, rozszerzalność | dojrzały InnoDB, indeks klastrowy, prosta replikacja, popularność | elastyczny schemat, osadzanie bez złączeń, wbudowany sharding | natywne relacje, krótkie zapytania o ścieżki, czytelny Cypher |
| Wady | VACUUM po UPDATE i DELETE, proces na połączenie, aktualizacja wersji przez pg_upgrade | brak indeksów częściowych i EXCLUDE, audyt tylko w Enterprise | reguły wielu dokumentów pilnuje aplikacja, powielanie danych, RBAC domyślnie wyłączony | Community bez ról, klastra i kopii online, brak CHECK i map we właściwościach |
| Udogodnienia | PostGIS, `jsonb` z GIN, transakcyjny DDL, EXPLAIN ANALYZE | JSON z indeksem wielowartościowym, SPATIAL, indeksy niewidoczne, EXPLAIN ANALYZE | potok agregacji, `$lookup`, `$graphLookup`, indeks 2dsphere, `explain()` | `SHORTEST`, typ POINT z indeksem, `PROFILE`, biblioteka APOC |
| Ograniczenia | tabela do 32 TB, 1600 kolumn, zapisy tylko na serwerze głównym | 1017 kolumn w InnoDB, partycje bez kluczy obcych | dokument do 16 MiB, transakcje tylko w zbiorze replik | jeden serwer i jedna baza użytkownika, zrzut tylko offline |

: Zalety, wady, udogodnienia i ograniczenia czterech SZBD. Źródło: opracowanie własne na podstawie dokumentacji producentów {#tab:zalety}

## Awaryjność, bezpieczeństwo, migracje, integracje i skalowalność

@Tab:teoria zestawia część teoretyczną: model i transakcje, awaryjność, bezpieczeństwo, migracje, integracje i skalowalność.

| Cecha | PostgreSQL 17 | MySQL 8.4 LTS | MongoDB 8.0 | Neo4j 5.26 Community |
|---|---|---|---|---|
| Model i transakcje | obiektowo-relacyjny; ACID, domyślnie READ COMMITTED | relacyjny; ACID w InnoDB, domyślnie REPEATABLE READ | dokumentowy (BSON); atomowy dokument, ACID na wielu dokumentach | graf właściwości; ACID |
| Awaryjność | WAL, PITR, replikacja synchroniczna; przełączanie narzędziem zewnętrznym[^pg-wal] | dziennik redo, doublewrite, binlog; InnoDB Cluster przełącza sam[^my-redo] | dziennik i punkty kontrolne; zbiór replik przełącza sam[^mg-journal] | dziennik transakcji; kopia tylko offline[^neo-txlog] |
| Bezpieczeństwo | role, RLS, SCRAM, TLS[^pg-roles] | role, SHA-256, TLS, szyfrowanie InnoDB[^my-roles] | RBAC, SCRAM, TLS; szyfrowanie plików i audyt w Enterprise[^mg-authz] | użytkownicy bez ról, TLS[^neo-users] |
| Migracje | pg_dump, pg_upgrade, transakcyjny DDL[^pg-dump] | mysqldump, MySQL Shell, clone; atomowy, ale nietransakcyjny DDL[^my-dump] | mongodump, mongoimport, Relational Migrator[^mg-dump] | import CSV i zrzut offline[^neo-import] |
| Integracje | libpq, FDW, dekodowanie logiczne[^pg-fdw] | sterowniki Connector, X DevAPI[^my-conn] | sterowniki, strumienie zmian, Kafka[^mg-cs] | Bolt, HTTP, Kafka, Spark[^neo-kafka] |
| Skalowalność | zapytania równoległe, partycje, repliki do odczytu[^pg-parallel] | partycje, repliki, Group Replication[^my-gr] | wbudowany sharding, repliki do odczytu[^mg-shard] | jeden serwer, tylko w pionie[^neo-cluster] |

: Awaryjność, bezpieczeństwo, migracje, integracje i skalowalność czterech SZBD {#tab:teoria}

Rozszerzony opis awaryjności, bezpieczeństwa, migracji, integracji i skalowalności każdego SZBD zawiera rozdz. M1.

## Obszary biznesowe

@Tab:obszary podaje typowe obszary biznesowych zastosowań każdego SZBD i jego rolę w projekcie.

| Cecha | PostgreSQL 17 | MySQL 8.4 LTS | MongoDB 8.0 | Neo4j 5.26 Community |
|---|---|---|---|---|
| Obszary biznesowe | systemy transakcyjne, rezerwacje, GIS[^pg-about] | serwisy WWW, SaaS, LAMP[^my-why] | katalogi, treści, IoT, aplikacje mobilne[^mg-usecases] | oszustwa, rekomendacje, sieci, grafy wiedzy[^neo-usecases] |
| Rola w projekcie | pomiary i aplikacja Kwit | pomiary | pomiary | pomiary bez scenariuszy JSON |

: Obszary biznesowe czterech SZBD i ich rola w projekcie {#tab:obszary}

Z @tab:teoria i @tab:obszary wynika podział ról. PostgreSQL i MySQL dają pełne bezpieczeństwo oparte na rolach i dojrzałe narzędzia migracji, więc pasują do systemów transakcyjnych. MongoDB jako jedyny skaluje zapis wbudowanym shardingiem i sam przełącza repliki po awarii. Neo4j Community działa tylko na jednym serwerze, bez replikacji i bez ról, więc nadaje się do analiz sieci, a nie do głównej bazy usługi. Dla Bagażomatu, który potrzebuje transakcji, reguł integralności i danych przestrzennych, najlepiej pasuje PostgreSQL.

[^pg-whatis]: Dokumentacja PostgreSQL 17, rozdz. 1, <https://www.postgresql.org/docs/17/intro-whatis.html>.
[^pg-mvcc]: Dokumentacja PostgreSQL 17, rozdz. 13.1, <https://www.postgresql.org/docs/17/mvcc-intro.html>.
[^pg-constraints]: Dokumentacja PostgreSQL 17, rozdz. 5.5, <https://www.postgresql.org/docs/17/ddl-constraints.html>.
[^postgis]: PostGIS, strona projektu, <https://postgis.net/>.
[^pg-json]: Dokumentacja PostgreSQL 17, rozdz. 8.14, <https://www.postgresql.org/docs/17/datatype-json.html>.
[^my-innodb]: Dokumentacja MySQL 8.4, rozdz. 17.1, <https://dev.mysql.com/doc/refman/8.4/en/innodb-introduction.html>.
[^my-check]: Dokumentacja MySQL 8.4, rozdz. 15.1.20.6, <https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html>.
[^my-json]: Dokumentacja MySQL 8.4, rozdz. 13.5, <https://dev.mysql.com/doc/refman/8.4/en/json.html>.
[^mg-intro]: Dokumentacja MongoDB 8.0, „What is MongoDB?”, <https://www.mongodb.com/docs/v8.0/>.
[^mg-tx]: Dokumentacja MongoDB 8.0, „Transactions”, <https://www.mongodb.com/docs/v8.0/core/transactions/>.
[^mg-shard]: Dokumentacja MongoDB 8.0, „Sharding”, <https://www.mongodb.com/docs/v8.0/sharding/>.
[^mg-sspl]: MongoDB, „Server Side Public License FAQ”, <https://www.mongodb.com/legal/licensing/server-side-public-license/faq>.
[^neo-native]: Neo4j, „Native vs. Non-Native Graph Database”, <https://neo4j.com/blog/cypher-and-gql/native-vs-non-native-graph-technology/>.
[^neo-cypher]: Dokumentacja Neo4j 5, Cypher Manual, „Cypher overview”, <https://neo4j.com/docs/cypher-manual/5/introduction/cypher-overview/>.
[^neo-constraints]: Dokumentacja Neo4j 5, Cypher Manual, „Constraints”, <https://neo4j.com/docs/cypher-manual/5/constraints/>.
[^neo-types]: Dokumentacja Neo4j 5, Cypher Manual, „Property, structural, and constructed values”, <https://neo4j.com/docs/cypher-manual/5/values-and-types/property-structural-constructed/>.
[^pg-wal]: Dokumentacja PostgreSQL 17, rozdz. 28.3, <https://www.postgresql.org/docs/17/wal-intro.html>.
[^my-redo]: Dokumentacja MySQL 8.4, rozdz. 17.6.5, <https://dev.mysql.com/doc/refman/8.4/en/innodb-redo-log.html>.
[^mg-journal]: Dokumentacja MongoDB 8.0, „Journaling”, <https://www.mongodb.com/docs/v8.0/core/journaling/>.
[^neo-txlog]: Dokumentacja Neo4j 5, Operations Manual, „Transaction logging”, <https://neo4j.com/docs/operations-manual/5/database-internals/transaction-logs/>.
[^pg-roles]: Dokumentacja PostgreSQL 17, rozdz. 21, <https://www.postgresql.org/docs/17/user-manag.html>.
[^my-roles]: Dokumentacja MySQL 8.4, rozdz. 8.2.10, <https://dev.mysql.com/doc/refman/8.4/en/roles.html>.
[^mg-authz]: Dokumentacja MongoDB 8.0, „Role-Based Access Control”, <https://www.mongodb.com/docs/v8.0/core/authorization/>.
[^neo-users]: Dokumentacja Neo4j 5, Operations Manual, „Manage users”, <https://neo4j.com/docs/operations-manual/5/authentication-authorization/manage-users/>.
[^pg-dump]: Dokumentacja PostgreSQL 17, rozdz. 25.1, <https://www.postgresql.org/docs/17/backup-dump.html>.
[^my-dump]: Dokumentacja MySQL 8.4, rozdz. 6.5.4, <https://dev.mysql.com/doc/refman/8.4/en/mysqldump.html>.
[^mg-dump]: Dokumentacja MongoDB Database Tools, „mongodump”, <https://www.mongodb.com/docs/database-tools/mongodump/>.
[^neo-import]: Dokumentacja Neo4j 5, Operations Manual, „Import”, <https://neo4j.com/docs/operations-manual/5/tools/neo4j-admin/neo4j-admin-import/>.
[^pg-fdw]: Dokumentacja PostgreSQL 17, rozdz. 5.13, <https://www.postgresql.org/docs/17/ddl-foreign-data.html>.
[^my-conn]: Dokumentacja MySQL 8.4, rozdz. 31, <https://dev.mysql.com/doc/refman/8.4/en/connectors-apis.html>.
[^mg-cs]: Dokumentacja MongoDB 8.0, „Change Streams”, <https://www.mongodb.com/docs/v8.0/changestreams/>.
[^neo-kafka]: Neo4j, „Neo4j Connector for Kafka”, <https://neo4j.com/docs/kafka/current/>.
[^pg-parallel]: Dokumentacja PostgreSQL 17, rozdz. 15, <https://www.postgresql.org/docs/17/parallel-query.html>.
[^my-gr]: Dokumentacja MySQL 8.4, rozdz. 20.1, <https://dev.mysql.com/doc/refman/8.4/en/group-replication-background.html>.
[^neo-cluster]: Dokumentacja Neo4j 5, Operations Manual, „Clustering: Introduction”, <https://neo4j.com/docs/operations-manual/5/clustering/introduction/>.
[^pg-about]: PostgreSQL, „About”, <https://www.postgresql.org/about/>.
[^my-why]: MySQL, „Why MySQL?”, <https://www.mysql.com/why-mysql/>.
[^mg-usecases]: MongoDB, „Use Cases”, <https://www.mongodb.com/solutions/use-cases>.
[^neo-usecases]: Neo4j, „Use Cases”, <https://neo4j.com/use-cases/>.
