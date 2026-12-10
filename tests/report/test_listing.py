import json
from pathlib import Path
from xml.etree import ElementTree

from bench.report import document, listing

RESULTS = Path("results")
MATERIALS = Path("report/materialy")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
LANGUAGES = {"sql", "javascript", "json", "cypher", "sh", None}


def blocks():
    markers = document.MARKERS | {"ref": lambda results, key: "1.1"}
    found = []
    for path in sorted(MATERIALS.glob("*.md")):
        resolved = document.resolve(path.read_text(encoding="utf-8"), RESULTS, path, markers)
        parsed = json.loads(document.pandoc(["-f", "markdown", "-t", "json"], resolved))
        found += [(node["c"][0][1][0] if node["c"][0][1] else None, node["c"][1])
                  for node in document.nodes(parsed["blocks"]) if node["t"] == "CodeBlock"]
    return found


def rows(xml):
    table = ElementTree.fromstring(f'<w:document xmlns:w="{W}">{xml}</w:document>')[0]
    return [[(run.find(f"{{{W}}}t").text, run.find(f"{{{W}}}rPr/{{{W}}}color").get(f"{{{W}}}val"))
             for run in line.iter(f"{{{W}}}r")] for line in table.iter(f"{{{W}}}p")]


def brackets(code, language=None):
    return [(value, colour) for value, colour, mark in listing.tokens(code, language) if mark == "b"]


def test_styled_listing_text_equals_the_source_for_every_code_block_of_the_materials():
    found = blocks()
    assert {language for language, _ in found} == LANGUAGES
    for language, code in found:
        styled = rows(listing.table(code, language))
        assert "\n".join("".join(value for value, _ in line) for line in styled) == code
        assert len(styled) == code.count("\n") + 1


def test_table_has_one_bordered_cell_and_keeps_short_listings_whole():
    short, long = listing.table("a\nb"), listing.table("\n".join(["a"] * listing.WHOLE))
    assert short.count("<w:tc>") == long.count("<w:tc>") == 1 and short.count("<w:p>") == 2
    assert all(f'<w:{side} w:val="single"' in short for side in ("top", "left", "bottom", "right"))
    assert "<w:cantSplit/>" in short and "<w:cantSplit/>" not in long


def test_brackets_take_the_colour_of_their_depth_and_pairs_match():
    first, second, third = listing.RAINBOW[:3]
    assert brackets("f(a[{1}], (2))") == [("(", first), ("[", second), ("{", third), ("}", third), ("]", second),
                                          ("(", second), (")", second), (")", first)]
    deep = brackets("(" * 7 + ")" * 7)
    assert deep[6] == ("(", first) and deep[7] == (")", first) and deep[-1] == (")", first)


def test_depth_resets_for_every_listing_and_survives_unbalanced_brackets():
    assert brackets("((") == [("(", listing.RAINBOW[0]), ("(", listing.RAINBOW[1])]
    assert brackets(")](") == [(")", listing.RAINBOW[0]), ("]", listing.RAINBOW[0]), ("(", listing.RAINBOW[0])]


def test_brackets_in_strings_and_comments_are_not_counted():
    assert brackets("select '(' || \"[\" -- {\nfrom t /* ( */ where a in (1)", "sql") == [
        ("(", listing.RAINBOW[0]), (")", listing.RAINBOW[0])]
    assert brackets("f('{', \"[\") // (\n/* [ */ g()", "javascript")[2:] == [("(", listing.RAINBOW[0]),
                                                                             (")", listing.RAINBOW[0])]
    assert brackets("RETURN '(' // [\n", "cypher") == [] and brackets("echo '(' # [", "sh") == []
    assert brackets("{ a: '}' } // {") == [("{", listing.RAINBOW[0]), ("}", listing.RAINBOW[0])]


def test_token_colours_per_language():
    def colours(code, language=None):
        return {value: colour for value, colour, _ in listing.tokens(code, language)}

    sql = colours("select id_ from order_ o where o.status_ = 'PAID' and n > %(limit)s -- uwaga", "sql")
    assert sql["select"] == sql["from"] == sql["where"] == sql["and"] == listing.KEYWORD
    assert sql["'PAID'"] == listing.STRING and sql["%(limit)s"] == listing.NUMBER and sql["-- uwaga"] == listing.COMMENT
    cypher = colours("MATCH (o:Order {id: $id}) WHERE o.at > 5 RETURN o // uwaga", "cypher")
    assert cypher["MATCH"] == cypher["WHERE"] == cypher["RETURN"] == sql["select"]
    assert cypher["id"] == listing.KEY and cypher["$id"] == listing.NUMBER and cypher["5"] == listing.NUMBER
    mongo = colours("orders.find({status: 'PAID', 'a.b': {$in: [1, :ids]}, \"$or\": 1}) // uwaga", "javascript")
    assert mongo["status"] == mongo["'a.b'"] == listing.KEY and mongo["$in"] == mongo['"$or"'] == listing.KEYWORD
    assert mongo["'PAID'"] == listing.STRING and mongo[":ids"] == listing.NUMBER and mongo["// uwaga"] == listing.COMMENT
    plan = colours("BASE:\n  Seq Scan on order_ o  rows=26982 loops=3")
    assert plan["BASE"] == plan["rows"] == plan["loops"] == listing.KEY and plan["26982"] == listing.NUMBER
    shell = colours("git clone https://example.test/repo.git\nmake full SIZES=XS", "sh")
    assert shell["git"] == shell["make"] == listing.KEYWORD and shell["SIZES"] == listing.KEY
    assert listing.COMMENT not in shell.values()


def test_boxed_replaces_every_code_block_with_a_raw_table():
    parsed = json.loads(document.pandoc(["-f", "markdown", "-t", "json"], "Tekst\n\n```sql\nselect 1\n```\n\n```\nx\n```\n"))
    listing.boxed(document.nodes(parsed["blocks"]))
    found = [node for node in document.nodes(parsed["blocks"]) if node["t"] in ("CodeBlock", "RawBlock")]
    assert [node["t"] for node in found] == ["RawBlock", "RawBlock"]
    assert all(node["c"][0] == "openxml" and node["c"][1].startswith("<w:tbl>") for node in found)
