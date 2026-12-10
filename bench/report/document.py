import ast
import functools
import json
import re
import subprocess
from pathlib import Path

from matplotlib import font_manager
from PIL import ImageFont

from bench.analysis.common import BOTH, DODGED, LOG_NOTE
from bench.report import cite, closing, compact, crud, dataset, indexes, listing

CHAPTERS = Path("report/chapters")
METADATA = Path("report/metadata.yaml")
DOCUMENTS = {"sprawozdanie": (CHAPTERS, METADATA, True, False),
             "materialy-dodatkowe": (Path("report/materialy"), Path("report/metadata-materialy.yaml"), False, True)}
NOTE = re.compile(r"^\[\^([^\]]+)\]:\s*(.+?)\s*$\n?", re.MULTILINE)
NOTE_MARK = re.compile(r"\[\^([^\]]+)\](?!:)")
NOTE_JOIN = "\\]^,^\\["
REFERENCE = Path("report/reference.docx")
SYNTAX = Path("report/cypher.xml")
OFFICE = Path(__file__).with_name("office.py")
MISSING = "brak danych"
EMPTY_TABLE = f"| {MISSING} |\n|---|"
MARKER = re.compile(r"\{\{\s*(\w+)\((.*?)\)\s*\}\}")
LEFTOVER = re.compile(r"\{\{.*?\}\}", re.DOTALL)
UNDERSCORES = re.compile(r"_+(?=[^_\s])")
CAPTION_ID = re.compile(r"\{#((?:fig|tab):[^\s{}]+)\}")
CAPTIONS = {"Figure": ("fig", "Rys."), "Table": ("tab", "Tab.")}
REFERENCES = {"fig": "rys.", "tab": "tab."}
KINDS = {word: kind for kind, word in REFERENCES.items()}
CROSS = re.compile(r"\b(rys\.|tab\.)\s+(\d+\.\d+(?:(?:,\s*|\s+i\s+)\d+\.\d+)*)", re.IGNORECASE)
NUMBERS = re.compile(r"\d+\.\d+")
TEXT_WIDTH, CELL_PADDING = 453, 13
NARROW = 0.4
TABLE_SIZE, WIDE_SIZE, WIDE = 9, 8, 8
FONTS = {"head": ("Carlito", "bold", 10), "body": ("Carlito", "normal", 10), "code": ("DejaVu Sans Mono", "normal", 9)}
BLOCKS = ("Table", "BulletList", "OrderedList")
AFTER_BLOCK = ["", [], [["custom-style", "After Block"]]]
ORPHAN = re.compile(r"(?:^|[(„])(?:[aiouwzAIOUWZ]|rozdz\.|tab\.|rys\.)$")
UNTIED = ("Header", "CodeBlock")
TABLES = dataset.TABLES | crud.TABLES | indexes.TABLES | closing.TABLES | compact.TABLES


class ReportError(Exception):
    pass


def captions(results):
    path = Path(results) / "charts" / "captions.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def drawn(results, name, caption, width):
    chart = Path(results) / "charts" / f"{name}.png"
    size = f"{{width={width}}}" if width else ""
    body = f"![](<{chart}>){size}" if chart.is_file() else MISSING
    return f"::: {{#fig:{name} .figure}}\n{body}\n\n{caption}\n:::"


def suffix(generated):
    scale = f"; {BOTH}" if BOTH in generated else f"; {LOG_NOTE}" if LOG_NOTE in generated else ""
    return (DODGED if DODGED in generated else "") + scale


def figure(results, name, caption, width=None):
    if LOG_NOTE in caption or DODGED in caption:
        raise ReportError(f"podpis {name}: dopiski o skali i rozsunięciu punktów dodaje kod wykresu, a nie tekst")
    return drawn(results, name, caption + suffix(captions(results).get(name, "")), width)


def plot(results, name, width=None):
    return drawn(results, name, captions(results).get(name, MISSING).removesuffix("."), width)


def captioned(body, name, caption):
    return f"{body or EMPTY_TABLE}\n\n: {caption} {{#tab:{name}}}"


def table(results, name, caption):
    fragment = Path(results) / "tables" / f"{name}.md"
    body = fragment.read_text(encoding="utf-8").strip() if fragment.is_file() else None
    return captioned(body or (crud.operation(results, name) if name in crud.OPS else None), name, caption)


def data(results, name, caption):
    return captioned(TABLES[name](results), name, caption)


def sample(results, name, caption, fields=None):
    return f"::: {{#fig:{name} .figure .listing}}\n```\n{dataset.sample(name, fields)}\n```\n\n{caption}\n:::"


def insert(results, name, *arguments):
    return closing.TEXTS[name](*arguments)


def inline(function):
    return lambda results, *arguments: function(results, *arguments) or MISSING


MARKERS = {"fig": figure, "plot": plot, "table": table, "dataset": data, "sample": sample, "insert": insert,
           "plan": cite.plan,
           **{name: inline(function) for name, function in (indexes.VALUES | cite.VALUES | compact.VALUES | dataset.VALUES).items()}}


def cross_markers(main):
    return MARKERS if main is None else MARKERS | {"ref": lambda results, key: main[key]}


def cross_check(source, main, path):
    known = {(key.partition(":")[0], number) for key, number in main.items()}
    for match in CROSS.finditer(source):
        word = match.group(1).lower()
        for number in NUMBERS.findall(match.group(2)):
            if (KINDS[word], number) not in known:
                line = source.count("\n", 0, match.start()) + 1
                raise ReportError(f"{path}:{line}: nieznane odwołanie do sprawozdania {word} {number}")


def resolve(text, results, source, markers=MARKERS):
    def replace(match):
        name, arguments = match.groups()
        line = text.count("\n", 0, match.start()) + 1
        try:
            return markers[name](results, *(ast.literal_eval(f"({arguments},)") if arguments.strip() else ()))
        except (KeyError, SyntaxError, TypeError, ValueError) as error:
            raise ReportError(f"{source}:{line}: nierozwiązany znacznik {match.group()}") from error

    resolved = MARKER.sub(replace, text)
    leftover = LEFTOVER.search(resolved)
    if leftover:
        raise ReportError(f"{source}: nierozwiązany znacznik {leftover.group()}")
    return resolved


def nodes(value):
    if isinstance(value, dict):
        if "t" in value:
            yield value
        for item in value.values():
            yield from nodes(item)
    elif isinstance(value, list):
        for item in value:
            yield from nodes(item)


def text(value):
    return {"t": "Str", "c": value}


def as_figure(node):
    (identifier, classes, attributes), content = node["c"]
    node["t"] = "Figure"
    node["c"] = [[identifier, [name for name in classes if name != "figure"], attributes],
                 [None, [{"t": "Plain", "c": content[-1]["c"]}]], content[:-1]]


def as_listing(node):
    attributes, (_, caption), content = node["c"]
    style = ["", [], [["custom-style", "Image Caption"]]]
    node["t"] = "Div"
    node["c"] = [attributes, [*content, {"t": "Div", "c": [style, [{"t": "Para", "c": caption[0]["c"]}]]}]]


def number_header(node, label, sections, source):
    level, attributes, inlines = node["c"]
    if level > 3 or "unnumbered" in attributes[1]:
        return
    if level == 1:
        if sections[0] is not None:
            raise ReportError(f"{source}: rozdział ma więcej niż jeden nagłówek pierwszego poziomu")
        sections[:] = [0, 0, 0]
    elif sections[0] is None:
        raise ReportError(f"{source}: rozdział musi zaczynać się nagłówkiem pierwszego poziomu")
    else:
        sections[level - 1] += 1
        sections[level:] = [0] * (3 - level)
    inlines[:0] = [text(".".join([label, *map(str, sections[1:level])]) + "."), {"t": "Space"}]
    if attributes[0]:
        attributes[0] = f"{label}-{attributes[0]}"


def number_caption(node, label, counts, targets, source):
    kind, word = CAPTIONS[node["t"]]
    attributes, (_, blocks) = node["c"][:2]
    if not blocks:
        return
    inlines = blocks[0]["c"]
    found = inlines and inlines[-1]["t"] == "Str" and CAPTION_ID.fullmatch(inlines[-1]["c"])
    if found:
        attributes[0] = found.group(1)
        del inlines[-1]
        while inlines and inlines[-1]["t"] == "Space":
            del inlines[-1]
    counts[kind] += 1
    number = f"{label}.{counts[kind]}"
    inlines[:0] = [text(f"{word}\u00a0{number}."), {"t": "Space"}]
    if attributes[0]:
        if attributes[0] in targets:
            raise ReportError(f"{source}: powtórzony identyfikator {attributes[0]}")
        targets[attributes[0]] = number


def number(blocks, label, targets, source):
    sections = [None, 0, 0]
    counts = {"fig": 0, "tab": 0}
    for node in nodes(blocks):
        if node["t"] == "Div" and "figure" in node["c"][0][1]:
            as_figure(node)
        if node["t"] == "Header":
            number_header(node, label, sections, source)
        elif node["t"] in CAPTIONS:
            number_caption(node, label, counts, targets, source)
            if "listing" in node["c"][0][1]:
                as_listing(node)


def link(blocks, targets):
    for node in nodes(blocks):
        if node["t"] != "Cite":
            continue
        keys = [citation["citationId"] for citation in node["c"][0]]
        if keys[0].partition(":")[0].lower() not in REFERENCES:
            continue
        labels = []
        for key in keys:
            kind, _, name = key.partition(":")
            target = targets.get(f"{kind.lower()}:{name}")
            if kind.lower() not in REFERENCES or target is None:
                raise ReportError(f"nieznane odwołanie @{key}")
            word = REFERENCES[kind.lower()]
            labels.append(f"{word.capitalize() if kind[0].isupper() else word}\u00a0{target}")
        node["t"], node["c"] = "Str", ", ".join(labels)


@functools.cache
def typeface(kind):
    family, weight, size = FONTS[kind]
    found = font_manager.findfont(font_manager.FontProperties(family=family, weight=weight), fallback_to_default=False)
    return ImageFont.truetype(found, size * 10)


def span(value, kind):
    return typeface(kind).getlength(value) / 10


def words(cell, kind):
    found, current = [], 0.0
    for node in nodes(cell):
        if node["t"] in ("Space", "SoftBreak", "LineBreak"):
            found.append(current)
            current = 0.0
        elif node["t"] in ("Str", "Code"):
            first, *rest = (node["c"] if node["t"] == "Str" else node["c"][1]).split(" ")
            current += span(first, "code" if node["t"] == "Code" else kind)
            for piece in rest:
                found.append(current)
                current = span(piece, "code")
    return found + [current]


def heading(cell):
    found = words(cell, "head")
    first = next((node["c"] for node in nodes(cell) if node["t"] == "Str"), "")
    return found[1:] if len(found) > 1 and first in dataset.ENGINES.values() else found


def share(header, needs, most, limit=TEXT_WIDTH):
    if sum(most) <= limit:
        return most
    longest = [max([value, *column]) for value, column in zip(header, needs)]
    chosen = (longest if sum(longest) <= limit else list(header) if sum(header) <= limit
              else [limit * value / sum(header) for value in header])
    while True:
        steps = [(sum(chosen[position] < need <= target for need in column) / (target - chosen[position]),
                  position, target)
                 for position, column in enumerate(needs) for target in set(column)
                 if target > chosen[position] and sum(chosen) - chosen[position] + target <= limit]
        if not steps:
            break
        _, position, target = max(steps)
        chosen[position] = target
    for position in sorted(range(len(chosen)), key=lambda index: most[index] - chosen[index]):
        fits = most[position] - chosen[position] <= limit - sum(chosen)
        if len(most) == 2 and most[position] <= limit * NARROW and fits:
            chosen[position] = most[position]
    spare = [high - low for low, high in zip(chosen, most)]
    return [low + (limit - sum(chosen)) * extra / sum(spare) for low, extra in zip(chosen, spare)]


def breakable(cell, room):
    for node in nodes(cell):
        if node["t"] == "Code" and max(span(piece, "code") for piece in node["c"][1].split(" ")) > room:
            node["c"][1] = UNDERSCORES.sub("\\g<0>\u200b", node["c"][1])


def widths(blocks):
    for node in nodes(blocks):
        if node["t"] != "Table":
            continue
        _, _, columns, head, bodies, foot = node["c"]
        body = [row for part in bodies for row in part[2] + part[3]] + foot[1]
        cells = [[heading(row[1][position][4]) if line < len(head[1]) else words(row[1][position][4], "body")
                  for line, row in enumerate(head[1] + body)] for position in range(len(columns))]
        size = WIDE_SIZE if len(columns) >= WIDE else TABLE_SIZE
        padding = CELL_PADDING * TABLE_SIZE / size
        needs = [[max(found) + padding for found in column] for column in cells]
        header = [max(column[:len(head[1])], default=0) for column in needs]
        most = [max(sum(found) + span(" ", "body") * (len(found) - 1) for found in column) + padding
                for column in cells]
        limit = TEXT_WIDTH * FONTS["body"][2] / size
        shares = share(header, [column[len(head[1]):] for column in needs], most, limit)
        node["c"][2] = [[align, {"t": "ColWidth", "c": part / sum(shares)}] for (align, _), part in zip(columns, shares)]
        for position, part in enumerate(shares):
            for row in body:
                breakable(row[1][position][4], limit * part / sum(shares) - padding)


def separate(value):
    if isinstance(value, dict):
        for item in value.values():
            separate(item)
    elif isinstance(value, list):
        for position, item in enumerate(value):
            separate(item)
            previous = value[position - 1] if position else None
            if isinstance(item, dict) and item.get("t") == "Para" and isinstance(previous, dict) and previous.get(
                    "t") in BLOCKS:
                value[position] = {"t": "Div", "c": [AFTER_BLOCK, [item]]}


def tie(value):
    if isinstance(value, dict):
        if value.get("t") not in UNTIED:
            tie(value.get("c"))
    elif isinstance(value, list):
        for position, item in enumerate(value):
            previous = value[position - 1] if position else None
            if item == {"t": "Space"} and isinstance(previous, dict) and previous.get("t") == "Str" \
                    and ORPHAN.search(previous["c"]):
                value[position] = text(" ")
            tie(item)


def pandoc(arguments, source):
    result = subprocess.run(["pandoc", "--fail-if-warnings", *arguments], input=source, capture_output=True,
                            text=True, encoding="utf-8")
    if result.returncode:
        raise ReportError(f"pandoc: {result.stderr.strip()}")
    return result.stdout


def chapter_label(path):
    return re.sub(r"^([A-Z]?)0*", r"\1", path.name.split("-", 1)[0])


def numbered(text):
    numbers = {entry: index for index, entry in enumerate(closing.entries(), 1)}
    keys = {key: numbers[entry] for key, entry in NOTE.findall(text)}
    text = NOTE_MARK.sub(lambda match: f"\u00a0\\[{keys[match.group(1)]}\\]", NOTE.sub("", text))
    return text.replace(NOTE_JOIN + "\u00a0\\[", ", ").replace(NOTE_JOIN, ", ")


def build(results, out):
    main = compose(results, out, "sprawozdanie", *DOCUMENTS["sprawozdanie"])
    compose(results, out, "materialy-dodatkowe", *DOCUMENTS["materialy-dodatkowe"], main)


def compose(results, out, name, chapters, metadata, citations, listings, main=None):
    work = out / "report-build" / name
    work.mkdir(parents=True, exist_ok=True)
    targets = {}
    document = None
    markers = cross_markers(main)
    for path in sorted(chapters.glob("*.md")):
        source = path.read_text(encoding="utf-8")
        if main is not None:
            cross_check(source, main, path)
        resolved = resolve(numbered(source) if citations else source, results, path, markers)
        (work / path.name).write_text(resolved, encoding="utf-8")
        parsed = json.loads(pandoc(["-f", "markdown", "-t", "json"], resolved))
        number(parsed["blocks"], chapter_label(path), targets, path)
        if document is None:
            document = parsed
        else:
            document["blocks"] += parsed["blocks"]
    link(document["blocks"], targets)
    tie(document["blocks"])
    widths(document["blocks"])
    separate(document["blocks"])
    if listings:
        listing.boxed(nodes(document["blocks"]))
    draft = work / f"{name}.docx"
    pandoc(["-f", "json", "-t", "docx", "--toc", "--toc-depth=2", f"--reference-doc={REFERENCE}",
            f"--syntax-definition={SYNTAX}", f"--metadata-file={metadata}", f"--output={draft}"], json.dumps(document))
    office = subprocess.run(["/usr/bin/python3", str(OFFICE), str(draft.resolve()),
                             str((out / f"{name}.docx").resolve()), str((out / f"{name}.pdf").resolve()),
                             *map(str, (TABLE_SIZE, WIDE_SIZE, WIDE)), "flow" if citations else "pages"],
                            capture_output=True, text=True)
    if office.returncode:
        raise ReportError(f"LibreOffice: {office.stderr.strip()}")
    return targets
