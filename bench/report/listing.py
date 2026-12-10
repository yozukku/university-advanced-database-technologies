import re
from xml.sax.saxutils import escape

PLAIN, KEY, STRING, NUMBER, COMMENT, KEYWORD = "222222", "1F4E79", "237F6C", "B84C71", "7A7876", "5B45B0"
RAINBOW = ("B8860B", "B83DBA", "1F8FBF", "D2691E", "2E9E5B", "C0392B")
OPENING = "([{"
BORDER = "BFBFBF"
WIDTH = 9060
MARGINS = {"top": 60, "left": 108, "bottom": 40, "right": 108}
SIZE = 17
WHOLE = 30
PARAGRAPH_STYLE, RUN_STYLE = "SourceCode", "VerbatimChar"
FORMAT = "openxml"

QUOTED = r"'(?:\\.|''|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\""
AHEAD = r"(?=[ \t]*:(?:[ \t]|$))"
DIGITS = r"\b\d+(?:\.\d+)?\b"
NAME = r"[A-Za-z_][\w$]*"
BRACKET = r"[()\[\]{}]"
DOTS = "…"
LINE = r"(?<![:\w/])//[^\n]*"
BLOCK = r"/\*.*?\*/"
SQL_WORDS = ("add all alter analyze and any array as asc between by case cast character check collate column columns "
             "conflict constraint create cross default delete desc distinct div do drop duplicate else end except exists "
             "false fetch filter for foreign from full group having if ignore in index inner insert intersect interval into "
             "is join key lateral left like limit locked member not nothing null nulls of offset on only or order outer over "
             "partition primary recursive references returning right select set skip table then true union unique update "
             "using values view when where window with")
CYPHER_WORDS = ("ALL AND AS ASC BY CALL CASE CONSTRAINT CONTAINS COUNT CREATE DELETE DESC DETACH DISTINCT ELSE END ENDS "
                "EXISTS FALSE FOR FOREACH IF IN INDEX IS LIMIT MATCH MERGE NOT NULL ON OPTIONAL OR ORDER REMOVE REQUIRE "
                "RETURN SET SHORTEST SKIP STARTS THEN TRUE UNION UNWIND USING WHEN WHERE WITH XOR YIELD")
CYPHER_SCHEMA = "call create for index on point range"


def words(found, flag=""):
    return rf"(?<![\w.$:%])(?{flag}:{'|'.join(found.split())})(?![\w(.]|[ \t]*:)"


def lexer(*rules):
    pattern = re.compile("|".join(f"(?P<t{index}>{rule})" for index, (_, rule) in enumerate(rules)),
                         re.MULTILINE | re.DOTALL)
    return pattern, [style for style, _ in rules]


COMMON = (("number", DIGITS), ("key", NAME + AHEAD), ("bracket", BRACKET), ("dots", DOTS))
TEXT = lexer(("comment", LINE), ("key", f"(?:{QUOTED}){AHEAD}"), ("string", QUOTED), ("number", DIGITS),
             ("key", rf"^[ \t]*[A-Za-z_][\w ]*{AHEAD}"), ("key", NAME + AHEAD), ("key", rf"{NAME}(?==[\w'\"-])"), ("bracket", BRACKET), ("dots", DOTS))
LEXERS = {
    "sql": lexer(("comment", rf"--[^\n]*|{BLOCK}"), ("string", QUOTED), ("number", r"%\(\w+\)s|%s"),
                 ("number", DIGITS), ("keyword", rf"(?<![\w.$:%])(?i:{'|'.join(SQL_WORDS.split())})(?!\w)"),
                 ("bracket", BRACKET), ("dots", DOTS)),
    "cypher": lexer(("comment", rf"{LINE}|{BLOCK}"), ("string", QUOTED), ("number", rf"\${NAME}"),
                    ("number", DIGITS), ("keyword", words(CYPHER_WORDS)), ("keyword", words(CYPHER_SCHEMA)), *COMMON),
    "javascript": lexer(("comment", rf"{LINE}|{BLOCK}"), ("keyword", rf"(?:'\$\w+'|\"\$\w+\"){AHEAD}"),
                        ("key", f"(?:{QUOTED}){AHEAD}"), ("string", QUOTED), ("keyword", r"(?<![\w.$])\$[A-Za-z]\w*"),
                        ("number", rf"(?<=[\s\[({{,]):{NAME}"), *COMMON),
    "sh": lexer(("comment", r"(?:^|(?<=\s))#[^\n]*"), ("string", QUOTED), ("keyword", r"^[\w./-]+"),
                ("key", rf"{NAME}(?==)"), ("number", DIGITS), ("bracket", BRACKET), ("dots", DOTS)),
}
LEXERS["json"] = LEXERS["javascript"]
COLOURS = {"comment": COMMENT, "string": STRING, "number": NUMBER, "keyword": KEYWORD, "key": KEY, "dots": COMMENT}


def tokens(code, language=None):
    pattern, styles = LEXERS.get(language, TEXT)
    depth, position = 0, 0
    for match in pattern.finditer(code):
        if match.start() > position:
            yield code[position:match.start()], PLAIN, ""
        position = match.end()
        style = styles[int(match.lastgroup[1:])]
        if style != "bracket":
            yield match.group(), COLOURS[style], "i" if style == "comment" else ""
            continue
        if match.group() in OPENING:
            depth += 1
        yield match.group(), RAINBOW[max(depth - 1, 0) % len(RAINBOW)], "b"
        if match.group() not in OPENING:
            depth = max(depth - 1, 0)
    if position < len(code):
        yield code[position:], PLAIN, ""


def lines(code, language=None):
    found = [[]]
    for value, colour, mark in tokens(code, language):
        for index, piece in enumerate(value.split("\n")):
            if index:
                found.append([])
            if not piece:
                continue
            if found[-1] and found[-1][-1][1:] == (colour, mark):
                found[-1][-1] = (found[-1][-1][0] + piece, colour, mark)
            else:
                found[-1].append((piece, colour, mark))
    return found


def run(value, colour, mark):
    marks = "".join(f"<w:{name}/><w:{name}Cs/>" for name in mark)
    return (f'<w:r><w:rPr><w:rStyle w:val="{RUN_STYLE}"/>{marks}<w:color w:val="{colour}"/><w:sz w:val="{SIZE}"/>'
            f'<w:szCs w:val="{SIZE}"/></w:rPr><w:t xml:space="preserve">{escape(value)}</w:t></w:r>')


def paragraph(runs):
    return (f'<w:p><w:pPr><w:pStyle w:val="{PARAGRAPH_STYLE}"/><w:spacing w:before="0" w:after="20" w:line="240" '
            f'w:lineRule="auto"/><w:jc w:val="left"/><w:rPr><w:sz w:val="{SIZE}"/><w:szCs w:val="{SIZE}"/></w:rPr></w:pPr>'
            f'{"".join(run(*found) for found in runs)}</w:p>')


def table(code, language=None):
    found = lines(code, language)
    borders = "".join(f'<w:{side} w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
                      for side in ("top", "left", "bottom", "right"))
    inner = "".join(f'<w:{side} w:val="nil"/>' for side in ("insideH", "insideV"))
    margins = "".join(f'<w:{side} w:w="{value}" w:type="dxa"/>' for side, value in MARGINS.items())
    whole = "<w:trPr><w:cantSplit/></w:trPr>" if len(found) < WHOLE else ""
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{WIDTH}" w:type="dxa"/><w:jc w:val="center"/>'
            f'<w:tblBorders>{borders}{inner}</w:tblBorders><w:tblLayout w:type="fixed"/>'
            f'<w:tblCellMar>{margins}</w:tblCellMar><w:tblLook w:val="0000" w:firstRow="0" w:lastRow="0" '
            f'w:firstColumn="0" w:lastColumn="0" w:noHBand="1" w:noVBand="1"/></w:tblPr>'
            f'<w:tblGrid><w:gridCol w:w="{WIDTH}"/></w:tblGrid><w:tr>{whole}<w:tc><w:tcPr><w:tcW w:w="{WIDTH}" '
            f'w:type="dxa"/></w:tcPr>{"".join(map(paragraph, found))}</w:tc></w:tr></w:tbl>')


def boxed(nodes):
    for node in nodes:
        if node["t"] == "CodeBlock":
            (_, classes, _), code = node["c"]
            node["t"], node["c"] = "RawBlock", [FORMAT, table(code, classes[0] if classes else None)]
