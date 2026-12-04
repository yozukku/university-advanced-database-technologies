import contextlib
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
from com.sun.star.style.ParagraphAdjust import CENTER

WHOLE_ROWS = 15
CHAPTER_GAP = 900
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
        return
    leading = found[0][1]
    table.getRows().insertByIndex(0, 1)
    template = table.getCellByPosition(0, 1)
    paragraph = template.getText().createEnumeration().nextElement()
    for column in range(table.getColumns().getCount()):
        cell = table.getCellByPosition(column, 0)
        cell.setPropertyValue("BackColor", template.getPropertyValue("BackColor"))
        cell.getText().setString("")
        copy(paragraph, cell.getText().createEnumeration().nextElement(), HEAD_PARAGRAPH)
    for column in range(leading):
        table.getCellByPosition(column, 0).getText().setString(table.getCellByPosition(column, 1).getString())
        table.getCellByPosition(column, 1).getText().setString("")
    for group, start, _, rest in found:
        table.getCellByPosition(start, 0).getText().setString(group)
        table.getCellByPosition(start, 0).getText().createEnumeration().nextElement().setPropertyValue("ParaAdjust", CENTER)
        table.getCellByPosition(start, 1).getText().setString(rest)
    for _, start, end, _ in reversed(found):
        cursor = table.createCursorByCellName(table.getCellByPosition(start, 0).CellName)
        cursor.goRight(end - start, True)
        cursor.mergeRange()
    for column in reversed(range(leading)):
        cursor = table.createCursorByCellName(table.getCellByPosition(column, 0).CellName)
        cursor.goDown(1, True)
        cursor.mergeRange()
    table.setPropertyValue("HeaderRowCount", 2)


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
        grouped(table)
        rows = table.getRows()
        table.setPropertyValue("Split", rows.getCount() > WHOLE_ROWS)
        table.setPropertyValue("RepeatHeadline", True)
        for row in range(rows.getCount()):
            rows.getByIndex(row).setPropertyValue("IsSplitAllowed", False)
        height = wide_size if table.getColumns().getCount() >= wide else size
        for name in table.getCellNames():
            paragraphs = table.getCellByName(name).getText().createEnumeration()
            while paragraphs.hasMoreElements():
                paragraphs.nextElement().setPropertyValue("CharHeight", height)
    document.refresh()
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
