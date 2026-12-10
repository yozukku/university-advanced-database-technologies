import contextlib
import math
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import uno
from com.sun.star.beans import PropertyValue
from com.sun.star.connection import NoConnectException
from com.sun.star.lang import DisposedException
from com.sun.star.style.BreakType import NONE as PAGE_NONE
from com.sun.star.style.BreakType import PAGE_BEFORE
from com.sun.star.style.ParagraphAdjust import CENTER

CHAPTER_GAP = 900
CODE_SCALE = 0.9
CODE_STYLE = "Verbatim Char"
CODE_PARAGRAPH = "Source Code"
CAPTION_PARAGRAPH = "Image Caption"
TABLE_CAPTION = "Table Caption"
STUB = 3300
LEAD = 3
SHORT = 200
WHOLE_LISTING = 30
TABLE_GAP = 282
LISTING_GAP = 212
TEXT_WIDTH = 453
TALL = 150
GLYPH = 0.5
LEADING = 1.2
PADDING = 4
GROUPS = ("PostgreSQL", "MySQL", "MongoDB", "Neo4j")
HEAD_PARAGRAPH = ("CharWeight", "CharColor", "CharFontName", "ParaAdjust", "ParaStyleName")


def option(name, value):
    result = PropertyValue()
    result.Name = name
    result.Value = value
    return result


def connect(pipe):
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    deadline = time.monotonic() + 120
    while True:
        try:
            context = resolver.resolve(f"uno:pipe,name={pipe};urp;StarOffice.ComponentContext")
            return context.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", context)
        except NoConnectException:
            if time.monotonic() > deadline:
                raise
            time.sleep(0.2)


def chapters(document):
    found = document.getText().createEnumeration()
    first = True
    while found.hasMoreElements():
        paragraph = found.nextElement()
        if paragraph.supportsService("com.sun.star.text.Paragraph") and paragraph.ParaStyleName == "Heading 1":
            if not first:
                paragraph.setPropertyValue("BreakType", PAGE_NONE)
                paragraph.setPropertyValue("ParaTopMargin", CHAPTER_GAP)
            first = False


def boxed(table):
    if table.getColumns().getCount() != 1 or table.getRows().getCount() != 1:
        return False
    return table.getCellByPosition(0, 0).getText().createEnumeration().nextElement().ParaStyleName == CODE_PARAGRAPH


def spaced(document):
    found = document.getText().createEnumeration()
    after, previous, leading, listing, opening = False, None, None, None, None
    while found.hasMoreElements():
        element = found.nextElement()
        if element.supportsService("com.sun.star.text.TextTable"):
            listing, opening = (element, previous) if boxed(element) else (None, None)
            if opening is not None and opening.ParaStyleName != CAPTION_PARAGRAPH:
                opening.setPropertyValue("ParaKeepTogether", True)
                opening.setPropertyValue("ParaBottomMargin", max(opening.ParaBottomMargin, LISTING_GAP))
            after, previous = True, None
            continue
        if element.supportsService("com.sun.star.text.Paragraph"):
            if after:
                element.setPropertyValue("ParaTopMargin", max(element.ParaTopMargin, TABLE_GAP))
            if listing is not None and element.ParaStyleName == CAPTION_PARAGRAPH:
                listing.setPropertyValue("KeepTogether", True)
                if opening is not None and not opening.ParaStyleName.startswith("Heading"):
                    opening.setPropertyValue("ParaKeepTogether", False)
            listing = None
            starts = element.ParaStyleName == CODE_PARAGRAPH and previous is not None
            if starts and previous.ParaStyleName != CODE_PARAGRAPH:
                previous.setPropertyValue("ParaKeepTogether", True)
                leading = previous
            if element.ParaStyleName == CAPTION_PARAGRAPH and previous is not None \
                    and previous.ParaStyleName == CODE_PARAGRAPH and previous.getString().count("\n") < WHOLE_LISTING:
                previous.setPropertyValue("ParaKeepTogether", True)
                previous.setPropertyValue("ParaSplit", False)
                if leading is not None and not leading.ParaStyleName.startswith("Heading"):
                    leading.setPropertyValue("ParaKeepTogether", False)
            if element.ParaStyleName != CODE_PARAGRAPH:
                leading = None
            previous = element
        after = False


def centered(document):
    graphics = document.getGraphicObjects()
    for position in range(graphics.getCount()):
        for side in ("LeftMargin", "RightMargin"):
            graphics.getByIndex(position).setPropertyValue(side, 0)


def place(view, table, row):
    view.gotoRange(table.getCellByPosition(0, row).getText().getStart(), False)
    return view.getPage(), view.getPosition().Y


def stub(view, table):
    first, rows = table.HeaderRowCount, table.getRows().getCount()
    start, _ = place(view, table, first)
    if place(view, table, rows - 1)[0] == start:
        return False
    tops = []
    for row in range(first, rows):
        found, top = place(view, table, row)
        if found != start:
            break
        tops.append(top)
    return len(tops) < 2 or (tops[-1] - tops[0]) * len(tops) / (len(tops) - 1) < STUB


def opening(recent, table):
    if recent and recent[0].ParaStyleName.startswith("Heading") and len(recent) <= LEAD \
            and all(len(paragraph.getString()) < SHORT for paragraph in recent[1:-1]):
        return recent[0]
    return recent[-1] if recent and recent[-1].ParaStyleName == TABLE_CAPTION else table


def paged(document):
    view = document.getCurrentController().getViewCursor()
    found = document.getText().createEnumeration()
    recent = []
    while found.hasMoreElements():
        element = found.nextElement()
        if element.supportsService("com.sun.star.text.TextTable"):
            if element.Split and stub(view, element):
                opening(recent, element).setPropertyValue("BreakType", PAGE_BEFORE)
            recent = []
        elif element.supportsService("com.sun.star.text.Paragraph"):
            recent = [element] if element.ParaStyleName.startswith("Heading") else [*recent, element]


def estimate(table, size):
    count = table.getColumns().getCount()
    total = table.TableColumnRelativeSum
    separators = table.TableColumnSeparators or ()
    edges = [0, *(separator.Position for separator in separators), total]
    if len(edges) != count + 1:
        edges = [total * column / count for column in range(count + 1)]
    widths = [(right - left) / total * TEXT_WIDTH - PADDING for left, right in zip(edges, edges[1:])]
    found = 0
    for row in range(table.getRows().getCount()):
        lines = max(math.ceil(len(table.getCellByPosition(column, row).getString()) * size * GLYPH / max(width, size))
                    for column, width in enumerate(widths))
        found += max(lines, 1) * size * LEADING + PADDING
    return found


def sized(paragraph, height):
    paragraph.setPropertyValue("CharHeight", height)
    portions = paragraph.createEnumeration()
    while portions.hasMoreElements():
        portion = portions.nextElement()
        if portion.CharStyleName == CODE_STYLE:
            portion.setPropertyValue("CharHeight", round(height * CODE_SCALE, 1))


def spans(table):
    names = [table.getCellByPosition(column, 0).getString() for column in range(table.getColumns().getCount())]
    found = []
    for column, name in enumerate(names):
        group, _, rest = name.partition(" ")
        if group in GROUPS and rest:
            found.append([group, column, column, rest])
        elif found and group not in GROUPS:
            found[-1][2] = column
        elif found:
            return None
    if not found or any(start == end for _, start, end, _ in found) or found[-1][2] != len(names) - 1:
        return None
    return found


def copy(source, target, names):
    target.setPropertyValues(names, source.getPropertyValues(names))


def grouped(table):
    found = spans(table)
    if not found:
        return 1
    table.getRows().insertByIndex(0, 1)
    template = table.getCellByPosition(0, 1)
    paragraph = template.getText().createEnumeration().nextElement()
    for column in range(table.getColumns().getCount()):
        cell = table.getCellByPosition(column, 0)
        cell.setPropertyValue("BackColor", template.getPropertyValue("BackColor"))
        cell.getText().setString("")
        copy(paragraph, cell.getText().createEnumeration().nextElement(), HEAD_PARAGRAPH)
    for group, start, _, rest in found:
        table.getCellByPosition(start, 0).getText().setString(group)
        table.getCellByPosition(start, 0).getText().createEnumeration().nextElement().setPropertyValue("ParaAdjust", CENTER)
        table.getCellByPosition(start, 1).getText().setString(rest)
    for _, start, end, _ in reversed(found):
        cursor = table.createCursorByCellName(table.getCellByPosition(start, 0).CellName)
        cursor.goRight(end - start, True)
        cursor.mergeRange()
    return 2


def convert(desktop, source, docx, pdf, size, wide_size, wide, flow):
    document = desktop.loadComponentFromURL(Path(source).as_uri(), "_blank", 0, (option("Hidden", True),))
    if flow:
        chapters(document)
    indexes = document.getDocumentIndexes()
    if indexes.getCount() == 0:
        sys.exit("Dokument nie ma spisu treści")
    tables = document.getTextTables()
    for position in range(tables.getCount()):
        table = tables.getByIndex(position)
        if boxed(table):
            continue
        height = wide_size if table.getColumns().getCount() >= wide else size
        tall = estimate(table, height) > TALL
        header = grouped(table)
        rows = table.getRows()
        table.setPropertyValue("Split", tall)
        table.setPropertyValue("RepeatHeadline", True)
        table.setPropertyValue("HeaderRowCount", header)
        for row in range(rows.getCount()):
            rows.getByIndex(row).setPropertyValue("IsSplitAllowed", False)
        for name in table.getCellNames():
            paragraphs = table.getCellByName(name).getText().createEnumeration()
            while paragraphs.hasMoreElements():
                sized(paragraphs.nextElement(), height)
    centered(document)
    spaced(document)
    document.refresh()
    paged(document)
    for position in range(indexes.getCount()):
        indexes.getByIndex(position).update()
    document.storeToURL(Path(docx).as_uri(), (option("FilterName", "MS Word 2007 XML"),))
    document.storeToURL(Path(pdf).as_uri(), (option("FilterName", "writer_pdf_Export"),))
    document.close(True)


def main(source, docx, pdf, size, wide_size, wide, flow):
    pipe = f"ztb-report-{os.getpid()}"
    with tempfile.TemporaryDirectory() as profile:
        office = subprocess.Popen(["soffice", "--headless", "--invisible", "--nologo", "--norestore", "--nodefault",
                                   f"--accept=pipe,name={pipe};urp;", f"-env:UserInstallation={Path(profile).as_uri()}"])
        try:
            desktop = connect(pipe)
            try:
                convert(desktop, source, docx, pdf, float(size), float(wide_size), int(wide), flow == "flow")
            finally:
                with contextlib.suppress(DisposedException):
                    desktop.terminate()
            office.wait(60)
        finally:
            if office.poll() is None:
                office.kill()


if __name__ == "__main__":
    main(*sys.argv[1:])
