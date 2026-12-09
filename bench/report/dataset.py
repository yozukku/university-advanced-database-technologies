import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path

SIZES = ("XS", "S", "M", "L")
ENGINES = {"pg": "PostgreSQL", "mysql": "MySQL", "mongo": "MongoDB", "neo4j": "Neo4j"}
SCHEMA = Path("docs/design/schema.sql")
INDEXES = Path("docs/bench/indexes.yaml")
DDL = {engine: Path(f"bench/ddl/{engine}/base/tables.sql") for engine in ("pg", "mysql")}
CATALOGUE = Path("docs/bench/scenarios.md")
TRANSFORM = Path("bench/transform/neo4j/transform.py")
RELATION = re.compile(r'\("([A-Z_]+)", "(\w+_)", \("\w+", "(\w+_)"\), \("\w+", "(\w+_)"\)\)')
TABLE_BODY = re.compile(r"create table (\w+)\s*\(\n(.*?)\n\);", re.DOTALL)
SCHEMA_COLUMN = re.compile(r"^ {4}(\w+_)\s+(.*)$")
EXACTLY_ONE = re.compile(r"num_nonnulls\((\w+_), (\w+_)\) = 1")
SAMPLES = {"order": Path("bench/load/tests/golden/shipment_order.json"),
           "audit": Path("bench/load/tests/golden/audit_event.json")}
CREATE_TABLE = re.compile(r"^create table (\w+)", re.MULTILINE)
COLUMN = re.compile(r"^ {4}(\w+_)\s+(.+?)(?=\s+(?:not null|null|default|generated|srid|primary key)\b|,?\s*$)")
SRID = re.compile(r"\bsrid (\d+)")
KINDS = {
    "exclude": "EXCLUDE", "btree": "indeks B-drzewo", "unique": "UNIQUE", "gist": "indeks GiST", "gin": "indeks GIN",
    "functional": "indeks funkcyjny", "fulltext": "indeks FULLTEXT", "spatial": "indeks SPATIAL",
    "multi_valued": "indeks wielowartościowy", "trigger": "wyzwalacz", "table": "tabela", "column": "kolumna",
    "primary": "klucz główny",
}
INLINE = 72
NBSP = " "
BOUND = re.compile(r"(?<=\d) (?=\d{3}\b|h\b)")
COLLECTIONS = {"lockermats": "lockermat_", "tariffs": "tariff_", "customers": "customer_", "orders": "order_",
               "incidents": "incident_", "auditEvents": "audit_event_", "shipLinks": None}


def bound(text):
    return BOUND.sub(NBSP, text)


def number(value, digits=0):
    return f"{value:,.{digits}f}".replace(",", NBSP).replace(".", ",")


def significant(value):
    if value >= 1000:
        return number(round(value, 2 - int(math.floor(math.log10(value)))))
    if value >= 100:
        return number(value)
    return number(value, 1 if value >= 10 else 2)


def markdown(header, rows, widths=None):
    separator = widths or ["---"] + ["--:"] * (len(header) - 1)
    lines = [header, separator, *rows]
    return "\n".join("| " + " | ".join(cells) + " |" for cells in lines)


def loads(results):
    found = {}
    for size in SIZES:
        path = Path(results) / "load" / f"{size}.json"
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            if "canonical" in data:
                found[size] = data
    return found


def tables():
    return CREATE_TABLE.findall(SCHEMA.read_text(encoding="utf-8"))


def volume(results):
    found = loads(results)
    if not found:
        return None
    rows = [[f"`{table}`", *(number(data["canonical"]["tables"][table]["rows"]) for data in found.values())]
            for table in tables()]
    totals = [sum(data["canonical"]["tables"][table]["rows"] for table in tables()) for data in found.values()]
    rows.append(["**Razem**", *(f"**{number(total)}**" for total in totals)])
    return markdown(["Tabela", *(f"{size} [rekordy]" for size in found)], rows)


def agreement(data, table):
    expected = data["canonical"]["tables"][table]["hash"]
    differ = [name for engine, name in ENGINES.items()
              if data.get("engines", {}).get(engine, {}).get("tables", {}).get(table, {}).get("hash") != expected]
    return f"różne: {', '.join(differ)}" if differ else f"`{expected[:12]}`"


def distance(data):
    values = [data["engines"][engine]["distance_km"] for engine in ENGINES
              if data.get("engines", {}).get(engine, {}).get("distance_km") is not None]
    return f"{number(min(values), 1)}–{number(max(values), 1)}" if values else "—"


def parity(results):
    found = loads(results)
    if not found:
        return None
    rows = [[f"`{table}`", *(agreement(data, table) for data in found.values())] for table in tables()]
    rows.append(["Odległość Kraków Główny – Warszawa Centralna [km]", *(distance(data) for data in found.values())])
    return markdown(["Tabela", *found], rows, ["---"] * (len(found) + 1))


def measured(data, engine, key, scale, digits):
    value = data.get("engines", {}).get(engine, {}).get(key)
    return "—" if value is None else number(value / scale, digits)


def loading(results):
    found = loads(results)
    if not found:
        return None
    header = ["SZBD"]
    for size in found:
        header += [f"{size}: ładowanie [s]", f"{size}: dysk [MB]"]
    rows = []
    for engine, name in ENGINES.items():
        cells = [name]
        for data in found.values():
            cells += [measured(data, engine, "load_seconds", 1, 1), measured(data, engine, "disk_bytes", 1_000_000, 1)]
        rows.append(cells)
    return markdown(header, rows)


def documents(data, collection):
    table = COLLECTIONS[collection]
    return data["canonical"]["tables"][table]["rows"] if table else data["canonical"]["derived"]["shipLinks"]["rows"]


def nodes(data):
    return sum(table["rows"] for name, table in data["canonical"]["tables"].items() if name != "shipment_")


def stored(results):
    found = {size: data for size, data in loads(results).items() if "derived" in data["canonical"]}
    if not found:
        return None
    rows = [[f"`{collection}`" + (" (dane pochodne)" if COLLECTIONS[collection] is None else ""),
             *(number(documents(data, collection)) for data in found.values())] for collection in COLLECTIONS]
    rows.append(["**Razem**",
                 *(f"**{number(sum(documents(data, collection) for collection in COLLECTIONS))}**"
                   for data in found.values())])
    return markdown(["Kolekcja MongoDB", *(f"{size} [dokumenty]" for size in found)], rows)


def required():
    found, pairs = {}, {}
    for name, body in TABLE_BODY.findall(SCHEMA.read_text(encoding="utf-8")):
        for line in body.splitlines():
            if column := SCHEMA_COLUMN.match(line):
                found[name, column.group(1)] = bool(re.search(r"not null|primary key", column.group(2)))
        for first, second in EXACTLY_ONE.findall(body):
            pairs[name, first] = pairs[name, second] = (first, second)
    return found, pairs


def relations():
    found = []
    for kind, table, start, end in RELATION.findall(TRANSFORM.read_text(encoding="utf-8")):
        found.append((kind, table, start if start != "id_" else end))
    return found


def optional(mandatory, pairs, key):
    if mandatory[key]:
        return ""
    return " (jeden z dwóch kluczy)" if key in pairs else " (klucz opcjonalny)"


def graph(results):
    found = {size: data for size, data in loads(results).items() if "relations" in data["canonical"]}
    if not found:
        return None
    mandatory, pairs = required()
    rows = [["Węzły 13 etykiet", *(number(nodes(data)) for data in found.values())]]
    counted = lambda kind: [number(data["canonical"]["relations"][kind]) for data in found.values()]
    rows += [[f"`{kind}`{optional(mandatory, pairs, (table, column))}", *counted(kind)]
             for kind, table, column in relations()]
    rows.append(["`SHIPS_TO` (dane pochodne)", *counted("SHIPS_TO")])
    return markdown(["Węzły i typy relacji Neo4j", *(f"{size} [liczba]" for size in found)], rows)


def loaded(results, engine, size, phase=None):
    entry = loads(results).get(size, {}).get("engines", {}).get(engine, {})
    value = entry.get("load_phases", {}).get(phase) if phase else entry.get("load_seconds")
    return None if value is None else number(value, 1)


def columns(engine):
    found, table = {}, None
    for line in DDL[engine].read_text(encoding="utf-8").splitlines():
        if created := CREATE_TABLE.match(line):
            table = created.group(1)
        elif column := COLUMN.match(line):
            srid = SRID.search(line)
            found[table, column.group(1)] = column.group(2) + (f" srid {srid.group(1)}" if srid else "")
    return found


def types(results):
    pg, mysql = columns("pg"), columns("mysql")
    pairs = {}
    for key, source in pg.items():
        target = mysql[key]
        if source.replace(" ", "").lower() != target.replace(" ", "").lower():
            pairs[source, target] = pairs.get((source, target), 0) + 1
    rows = [[f"`{source}`", f"`{target}`", number(count)] for (source, target), count in pairs.items()]
    return markdown(["PostgreSQL 17", "MySQL 8.4", "Kolumny"], rows, ["---", "---", "--:"])


def kind(item):
    words = KINDS.get(item["kind"], item["kind"])
    if item["kind"] == "functional" and item.get("unique"):
        words = "unikalny indeks funkcyjny"
    if item["kind"] == "trigger":
        words += f" {item['event'].upper()}"
    if item.get("parser"):
        words += f" ({item['parser']})"
    if item.get("opclass"):
        words += f" ({item['opclass']})"
    if item.get("predicate") and item["kind"] in ("btree", "unique", "exclude"):
        words += " z warunkiem WHERE"
    return f"`{item['name']}` {words}"


def automatic(index, item):
    for candidate in index["mysql_fk_support"].values():
        if candidate["scope"] == item["scope"] and candidate["keys"][0] == item["keys"][0]:
            return f"`{candidate['name']}` automatyczny indeks klucza obcego"
    return "—"


def objects(results):
    index = json.loads(INDEXES.read_text(encoding="utf-8"))
    entries = [*index["base"].values(), *index["base_extras"].values(),
               *(entry["engines"] for entry in index["idx"].values())]
    rows = []
    for entry in entries:
        pg, mysql = entry["pg"], entry["mysql"]
        if isinstance(pg, dict) and isinstance(mysql, dict):
            continue
        if isinstance(pg, list) and isinstance(mysql, list) and [item["kind"] for item in pg] == [
                item["kind"] for item in mysql] and not any(item.get("predicate") for item in pg):
            continue
        scope = (pg if isinstance(pg, list) else mysql)[0]["scope"]
        source = ", ".join(map(kind, pg)) if isinstance(pg, list) else "—"
        target = ", ".join(map(kind, mysql)) if isinstance(mysql, list) else automatic(index, pg[0])
        rows.append([f"`{scope}`", source, target])
    return markdown(["Tabela", "PostgreSQL 17", "MySQL 8.4"], rows, ["----", "------", "-------"])


def instant(milliseconds):
    moment = datetime.fromtimestamp(int(milliseconds) / 1000, tz=timezone.utc)
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def scalar(value):
    if isinstance(value, dict):
        if "$numberLong" in value:
            return value["$numberLong"]
        if "$numberInt" in value:
            return value["$numberInt"]
        if "$date" in value:
            return f"ISODate('{instant(value['$date']['$numberLong'])}')"
        if "$binary" in value:
            return f"BinData({int(value['$binary']['subType'], 16)}, '{value['$binary']['base64']}')"
        return None
    if isinstance(value, list):
        return "[]" if not value else None
    if value is None:
        return "null"
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, str):
        return "'" + value.replace("'", "\\'") + "'"
    return str(value)


def shell(value, depth=0):
    simple = scalar(value)
    if simple is not None:
        return simple
    pad = "  " * depth
    if isinstance(value, list):
        lines = [f"{pad}  {shell(value[0], depth + 1)}"]
        if len(value) > 1:
            lines[0] += ","
            lines.append(f"{pad}  … (jeszcze {len(value) - 1})")
        return "[\n" + "\n".join(lines) + f"\n{pad}]"
    items = [(key, scalar(item)) for key, item in value.items()]
    if all(text is not None for _, text in items):
        inline = "{ " + ", ".join(f"{key}: {text}" for key, text in items) + " }"
        if len(pad) + len(inline) <= INLINE:
            return inline
    lines = [f"{pad}  {key}: {shell(item, depth + 1)}" for key, item in value.items()]
    return "{\n" + ",\n".join(lines) + f"\n{pad}}}"


def compact(value, fields, depth=0):
    simple = scalar(value)
    if simple is not None:
        return simple
    pad = "  " * (depth + 1)
    if isinstance(value, list):
        more = [f"… (jeszcze {len(value) - 1})"] if len(value) > 1 else []
        return "[" + ", ".join([compact(value[0], fields, depth), *more]) + "]"
    kept = [key for key in value if scalar(value[key]) is not None][:fields]
    nested = [key for key in value if scalar(value[key]) is None]
    parts = [*([", ".join(f"{key}: {scalar(value[key])}" for key in kept)] if kept else []),
             *(f"{key}: {compact(value[key], fields, depth + 1)}" for key in nested)]
    more = ["…"] if len(kept) + len(nested) < len(value) else []
    if not nested:
        return "{ " + ", ".join([*parts, *more]) + " }"
    return "{ " + f",\n{pad}".join([*parts, *more]) + " }"


def sample(name, fields=None):
    found = json.loads(SAMPLES[name].read_text(encoding="utf-8"))
    return shell(found) if fields is None else compact(found, fields)


def environments(results):
    path = Path(results) / "env.json"
    found = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return {size: found[size] for size in SIZES if size in found}


def gibibytes(value):
    return number(int(value) / 2 ** 30, 1)


def image(entry):
    digests = entry.get("repo_digests") or []
    digest = digests[0].partition("@sha256:")[2][:12] if digests else "—"
    return f"`{entry['reference'].partition('@')[0]}` (`{digest}`)"


def orbstack(value):
    found = re.search(r"Version: (\S+)", value)
    return found.group(1) if found else value


def present(value):
    return bool(value) and value != "—"


MODEL_WORDS = ((" w/ ", " z "), ("boost off", "boost wyłączony"))
TRANSPORTS = {"nvme": "NVMe", "virtio": "virtio"}


def model(text):
    for english, polish in MODEL_WORDS:
        text = text.replace(english, polish)
    name, _, mode = text.partition("; quiet mode: ")
    return f"{name}, tryb cichy ({mode})" if mode else name


def drive(entry):
    found = entry.get("disk") or {}
    if not found.get("model"):
        return None
    transport = found.get("transport") or ""
    return f"{TRANSPORTS.get(transport, transport.upper())} {found['model']}".strip(), found["filesystem"]


def stand(results):
    found = environments(results)
    if not found:
        return None
    entry = found.get("L") or list(found.values())[-1]
    host, docker = entry["host"], entry["docker"]
    parts = [model(host["model"])]
    if present(host.get("macos")):
        parts.append(f"macOS {host['macos']}")
    if present(host.get("orbstack")):
        parts.append(f"maszyna wirtualna OrbStack {orbstack(host['orbstack'])}")
        parts.append(f"Docker Engine {docker['server_version']} ({docker['architecture']})")
    else:
        parts.append(f"Docker Engine {docker['server_version']} na {docker['operating_system']} ({docker['architecture']})")
    if docker.get("memory_bytes"):
        parts.append(f"{gibibytes(docker['memory_bytes'])}{NBSP}GiB pamięci operacyjnej dostępnej dla Dockera")
    if drive(entry):
        name, filesystem = drive(entry)
        parts.append(f"katalog Dockera na dysku {name} z systemem plików {filesystem}")
    return ", ".join(parts)


def limit(results, kind):
    found = environments(results)
    services = {entry["engines"][engine]["service"]["cpus" if kind == "cpus" else "mem_limit"]
                for entry in found.values() for engine in ENGINES}
    if len(services) != 1:
        return None
    value = services.pop()
    return str(value) if kind == "cpus" else number(int(value) / 2 ** 30)


def env(results):
    found = environments(results)
    if not found:
        return None
    rows = [
        ("Komputer", lambda e: model(e["host"]["model"])),
        ("macOS", lambda e: e["host"]["macos"]),
        ("OrbStack", lambda e: orbstack(e["host"]["orbstack"])),
        ("Docker Engine", lambda e: e["docker"]["server_version"]),
        ("System Dockera", lambda e: f"{e['docker']['operating_system']}, {e['docker']['architecture']}"),
        ("Jądro Linuksa", lambda e: e["docker"]["kernel"]),
        ("Procesory dostępne dla Dockera", lambda e: str(e["docker"]["cpus"])),
        ("Pamięć dostępna dla Dockera [GiB]", lambda e: gibibytes(e["docker"]["memory_bytes"])),
        ("Dysk katalogu Dockera", lambda e: ", ".join(drive(e)) if drive(e) else "—"),
        ("Kopia migawki reflink", lambda e: "tak" if e["reflink"] else "nie"),
        ("Python runnera", lambda e: e["runner"]["python"]),
        ("Limit procesorów runnera", lambda e: str(e["runner"]["service"]["cpus"])),
        *((f"Sterownik {driver}", lambda e, driver=driver: e["runner"]["drivers"][driver])
          for driver in ("psycopg", "mysql-connector-python", "pymongo", "neo4j")),
        ("Przebiegi odrzucane i mierzone", lambda e: f"{e['policy']['discarded_runs']} + {e['policy']['measured_runs']}"),
        ("Limit czasu przebiegu [s]", lambda e: number(e["policy"]["timeout_seconds"])),
    ]
    for engine, name in ENGINES.items():
        rows += [
            (f"{name}: wersja", lambda e, engine=engine: e["engines"][engine].get("version") or "—"),
            (f"{name}: obraz", lambda e, engine=engine: image(e["engines"][engine]["image"])),
            (f"{name}: limit procesorów", lambda e, engine=engine: str(e["engines"][engine]["service"]["cpus"])),
            (f"{name}: limit pamięci [GiB]",
             lambda e, engine=engine: gibibytes(e["engines"][engine]["service"]["mem_limit"])),
        ]
    body = [[label, *values] for label, values in ((label, [read(entry) for entry in found.values()])
                                                     for label, read in rows) if any(map(present, values))]
    if len(found) == 1:
        return markdown(["Parametr", *found], body, ["---", "---"])
    rows = [[label, values[0] if len(set(values)) == 1 else "; ".join(f"{size}: {value}" for size, value in
                                                                     zip(found, values))] for label, *values in body]
    return markdown(["Parametr", f"Wartość ({', '.join(found)})"], rows, ["---", "---"])


def scenarios(json_series):
    lines = CATALOGUE.read_text(encoding="utf-8").split("## Przegląd", 1)[1].split("\n## ", 1)[0].strip().splitlines()
    rows = [bound(line) for line in lines[2:] if line.startswith("| J") == json_series]
    return "\n".join([lines[0], "|----|--------|--------------------------------------|----------|--------|", *rows])


VALUES = {"stand": stand, "limit": limit, "loaded": loaded}
TABLES = {"volume": volume, "parity": parity, "load": loading, "stored": stored, "graph": graph, "types": types,
          "objects": objects, "env": env,
          "scenarios-core": lambda results: scenarios(False), "scenarios-json": lambda results: scenarios(True)}
