import json
import re
import subprocess
import zipfile
from pathlib import Path

import pytest
import yaml
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from bench.report import closing, document, slides
from bench.report.document import MISSING, ReportError

FIXTURE = Path(__file__).with_name("results-S")
MAIN_MISSING = 21
EXTRA_MISSING = 32


def parse(markdown, label="3"):
    parsed = json.loads(document.pandoc(["-f", "markdown", "-t", "json"], markdown))
    targets = {}
    document.number(parsed["blocks"], label, targets, "test.md")
    document.link(parsed["blocks"], targets)
    return parsed["blocks"]


def strings(blocks):
    return [node["c"] for node in document.nodes(blocks) if node["t"] == "Str"]


def joined(blocks):
    return "".join(" " if node["t"] == "Space" else node["c"] for node in document.nodes(blocks)
                   if node["t"] in ("Str", "Space"))


def docx_text(path):
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")
        media = [name for name in archive.namelist() if name.startswith("word/media/")]
    paragraphs = []
    for paragraph in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
        style = re.search(r'<w:pStyle w:val="([^"]+)"', paragraph)
        paragraphs.append((style.group(1) if style else "", "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", paragraph))))
    return paragraphs, media


def opens(path, tmp_path):
    subprocess.run(["soffice", "--headless", f"-env:UserInstallation={(tmp_path / 'profile').as_uri()}",
                    "--convert-to", "pdf", "--outdir", str(tmp_path / "opened"), str(path)],
                   check=True, capture_output=True, timeout=300)
    return (tmp_path / "opened" / f"{path.stem}.pdf").read_bytes().startswith(b"%PDF")


def test_markers_render_missing_inputs_as_brak_danych(tmp_path):
    text = document.resolve('{{ fig("R1", "Podpis") }}\n\n{{ table("R-S", "Tabela") }}\n', tmp_path, "x.md")
    assert text.count(MISSING) == 2
    assert "{#fig:R1 .figure}" in text and "{#tab:R-S}" in text


def test_markers_include_existing_inputs():
    text = document.resolve('{{ fig("R1", "Podpis") }}\n{{ table("R", "Tabela") }}', FIXTURE, "x.md")
    assert f"![](<{FIXTURE / 'charts' / 'R1.png'}>)" in text
    assert "| R1 | 1,2 |" in text and MISSING not in text


@pytest.mark.parametrize("marker", ['{{ chart("R1", "x") }}', '{{ fig(R1, "x") }}', '{{ fig("R1") }}', '{{ fig "R1" }}'])
def test_unresolved_markers_fail(marker, tmp_path):
    with pytest.raises(ReportError, match="nierozwiązany znacznik"):
        document.resolve(f"# Rozdział\n\n{marker}\n", tmp_path, "x.md")


def test_numbering_of_sections_captions_and_references(tmp_path):
    markdown = document.resolve("\n".join([
        "# Wyniki", "", "Na @fig:R1 i @Tab:R widać [@fig:R1; @tab:inna].", "", "## Odczyt", "", "### R1", "",
        '{{ fig("R1", "Wykres") }}', "", '{{ table("R", "Tabela") }}', "", "| a |", "|---|", "| 1 |", "",
        ": Inna {#tab:inna}", "", "## Zapis {-}", "", "## Usuwanie"]), FIXTURE, "x.md")
    found = strings(parse(markdown))
    assert {"3.", "3.1.", "3.1.1.", "3.2.", "Rys.\u00a03.1.", "Tab.\u00a03.1.", "Tab.\u00a03.2."} <= set(found)
    assert {"rys.\u00a03.1", "Tab.\u00a03.1", "rys.\u00a03.1, tab.\u00a03.2"} <= set(found)
    assert "3.3." not in found and not [text for text in found if text.startswith("{#")]


def test_unknown_reference_fails():
    with pytest.raises(ReportError, match="nieznane odwołanie @fig:brak"):
        parse("# Wyniki\n\nZob. @fig:brak.\n")


def test_chapter_needs_one_top_heading():
    with pytest.raises(ReportError, match="więcej niż jeden"):
        parse("# Jeden\n\n# Dwa\n")


def test_single_letter_words_keep_the_next_word_in_text_tables_and_captions_but_not_in_headings():
    blocks = parse("\n".join([
        "# Zbiór i modele", "", "Czas w ms.", "", "| Kolumna |", "|---|", "| średnia z 3 prób |", "",
        ": Czas w ms i liczba {#tab:czas}", "", "::: {#fig:wykres .figure}", "![](wykres.png)", "", "Wykres w skali",
        ":::"]))
    document.tie(blocks)
    found = joined(blocks)
    assert "3. Zbiór i modele" in found and "Czas w\u00a0ms." in found and "średnia z\u00a03 prób" in found
    assert "Tab.\u00a03.1. Czas w\u00a0ms i\u00a0liczba" in found and "Rys.\u00a03.1. Wykres w\u00a0skali" in found


def test_ref_marker_takes_the_number_from_the_main_report():
    markers = document.cross_markers({"fig:R3": "6.2", "tab:models": "6.4"})
    text = 'rys. {{ ref("fig:R3") }} i tab. {{ ref("tab:models") }} sprawozdania'
    assert document.resolve(text, FIXTURE, "x.md", markers) == "rys. 6.2 i tab. 6.4 sprawozdania"


def test_catalogue_keeps_the_chosen_scenarios_and_the_idx_scripts():
    headings = re.findall(r"^(#{2,3}) (\S+)", closing.catalogue(("J4", "C2")), re.MULTILINE)
    assert headings == [("##", "Scenariusze"), ("###", "C2"), ("##", "Scenariusze"), ("###", "J4"), ("##", "Indeksy"),
                        ("###", "PostgreSQL"), ("###", "MySQL"), ("###", "MongoDB"), ("###", "Neo4j")]
    assert len(re.findall(r"^### ", closing.catalogue(), re.MULTILINE)) == 36
    text = document.resolve('{{ insert("catalogue", ("R4",)) }}', FIXTURE, "x.md")
    assert "### R4 — odczyt (SELECT)" in text and "### R5" not in text and "```cypher" in text
    with pytest.raises(ReportError, match="nierozwiązany znacznik"):
        document.resolve('{{ insert("catalogue", ("R9",)) }}', FIXTURE, "x.md")


@pytest.mark.parametrize("main", [None, {"fig:R8": "6.3"}])
def test_ref_marker_fails_without_its_target_in_the_main_report(main):
    with pytest.raises(ReportError, match="nierozwiązany znacznik"):
        document.resolve('rys. {{ ref("fig:R3") }}', FIXTURE, "x.md", document.cross_markers(main))


def test_hand_written_numbers_must_name_a_figure_or_table_of_the_main_report():
    main = {"fig:R3": "6.2", "fig:R8": "6.3", "tab:models": "6.4"}
    document.cross_check("Rys. 6.2, 6.3 sprawozdania, tab. 6.4 sprawozdania i rys. M6.9.", main, "x.md")
    with pytest.raises(ReportError, match=r"x\.md:2: nieznane odwołanie do sprawozdania rys\. 6\.5"):
        document.cross_check("Wstęp.\nZob. rys. 6.2 i 6.5 sprawozdania.", main, "x.md")
    with pytest.raises(ReportError, match=r"tab\. 6\.2"):
        document.cross_check("Zob. tab. 6.2 sprawozdania.", main, "x.md")


def test_report_builds_from_s_only_results(tmp_path):
    document.build(FIXTURE, tmp_path)
    paragraphs, media = docx_text(tmp_path / "sprawozdanie.docx")
    texts = [text for _, text in paragraphs]
    toc = [text for style, text in paragraphs if style.startswith("TOC") or style.startswith("Contents")]
    assert any(text.startswith("Spis treści") for text in texts)
    assert any(text.startswith("3. Zbiór danych i modele: relacyjny, dokumentowy, grafowy") for text in toc)
    assert any(text.startswith("6. Wyniki CRUD") for text in toc)
    assert any(text.startswith("12. Harmonogram i podział prac") for text in toc)
    assert any(text.startswith("Rys.\u00a03.1. Diagram ER: 13 tabel") for text in texts)
    assert any(text.startswith("Rys.\u00a03.3. Model grafowy w\u00a0Neo4j") for text in texts)
    assert any(text.startswith("Tab.\u00a03.1. Liczba rekordów") for text in texts)
    assert any(text.startswith("Tab.\u00a06.1. Średni czas z\u00a03 przebiegów") for text in texts)
    assert any(text.startswith("Politechnika Krakowska, „Zaawansowane") for text in texts)
    assert "500\u00a0000" in texts and "`" not in "".join(texts) and len(media) == 5
    assert texts.count(MISSING) == MAIN_MISSING
    assert not [text for text in texts if "{{" in text or "@fig:" in text or "@tab:" in text or "[^" in text]
    assert (tmp_path / "sprawozdanie.pdf").read_bytes().startswith(b"%PDF")
    assert opens(tmp_path / "sprawozdanie.docx", tmp_path)
    paragraphs, media = docx_text(tmp_path / "materialy-dodatkowe.docx")
    texts = [text for _, text in paragraphs]
    toc = [text for style, text in paragraphs if style.startswith("TOC") or style.startswith("Contents")]
    assert any(text.startswith("M5. Wykresy wszystkich scenariuszy") for text in toc)
    assert any(text.startswith("M6. BASE i IDX: wykresy par i plany") for text in toc)
    assert any(text.startswith("M9. Teksty zapytań i DDL indeksów IDX") for text in toc)
    assert any(text.startswith("Rys.\u00a0M2.2. Diagram ERD: sieć automatów") for text in texts)
    assert any(text.startswith("Tab.\u00a0M7.2. Średnie czasy scenariuszy odczytu") for text in texts)
    assert "R2" in texts and len(media) == 6 and texts.count(MISSING) == EXTRA_MISSING
    assert (tmp_path / "materialy-dodatkowe.pdf").read_bytes().startswith(b"%PDF")


def test_report_without_results_renders_brak_danych(tmp_path):
    document.build(tmp_path / "missing", tmp_path)
    counts = [[text for _, text in docx_text(tmp_path / f"{name}.docx")[0]].count(MISSING)
              for name in ("sprawozdanie", "materialy-dodatkowe")]
    assert counts == [MAIN_MISSING + 4, EXTRA_MISSING + 1]


def test_presentation_opens(tmp_path):
    target = tmp_path / "prezentacja.pptx"
    slides.build(FIXTURE, target)
    deck = Presentation(str(target))
    spec = yaml.safe_load(slides.SLIDES.read_text(encoding="utf-8"))
    assert len(deck.slides) == 1 + len(spec["slides"]) + 47
    assert all(slide.shapes.title.text for slide in deck.slides)
    assert any(shape.shape_type == MSO_SHAPE_TYPE.PICTURE for slide in deck.slides for shape in slide.shapes)
    assert opens(target, tmp_path)


@pytest.mark.parametrize("item", [{"title": "T" * 61, "bullets": ["a"]}, {"title": "T", "bullets": ["a"] * 7}])
def test_presentation_limits_fail(item, tmp_path, monkeypatch):
    spec = yaml.safe_load(slides.SLIDES.read_text(encoding="utf-8"))
    source = tmp_path / "slides.yaml"
    source.write_text(yaml.safe_dump({**spec, "slides": [*spec["slides"], item]}, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr(slides, "SLIDES", source)
    with pytest.raises(ReportError, match="limit"):
        slides.build(FIXTURE, tmp_path / "prezentacja.pptx")
