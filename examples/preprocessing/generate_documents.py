"""Build the optional synthetic fixtures from editable text outlines."""

from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from docx import Document
from docx.document import Document as WordDocument
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.oxml.xmlchemy import BaseOxmlElement
from docx.shared import Inches, Pt, RGBColor


def element(tag: str, **attrs: str) -> BaseOxmlElement:
    """Build a namespaced WordprocessingML element with string attributes."""
    node = OxmlElement("w:" + tag)
    for k, v in attrs.items():
        node.set(qn("w:" + k), v)
    return node


def template(title: str, company: str, language: str, revision: str) -> WordDocument:
    """Create the styled document and populate synthetic provenance."""
    doc = Document()
    doc.core_properties.author = company
    doc.core_properties.title = title
    doc.core_properties.comments = ""
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.left_margin = section.right_margin = section.top_margin = (
        section.bottom_margin
    ) = Inches(1)
    for name, size in [
        ("Normal", 12),
        ("Title", 19),
        ("Heading 1", 15),
        ("Heading 2", 13),
        ("List Bullet", 12),
        ("Header", 10),
        ("Footer", 10),
    ]:
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        fonts = style.element.rPr.rFonts
        for key in list(fonts.attrib):
            if "theme" in key.lower():
                del fonts.attrib[key]
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string("000000")
        style.font.bold = name.startswith(("Title", "Heading"))
        fmt = style.paragraph_format
        fmt.line_spacing = 1.1
        fmt.space_before = Pt(12 if name.startswith("Heading") else 0)
        fmt.space_after = Pt(6)
    for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")
    h = section.header.paragraphs[0]
    h.add_run(company.upper()).bold = True
    h.add_run("\t" + title)
    foot = section.footer.paragraphs[0]
    foot.text = (
        ("Beispieldaten" if language == "de" else "Synthetic example")
        + "     /     "
        + revision
        + "\t"
    )
    foot._p.append(element("fldSimple", instr="PAGE"))
    doc.add_heading(title, 0)
    return doc


def table(doc: WordDocument, rows: list[list[str]]) -> None:
    """Render an outline table with a repeating header row."""
    if len(rows) < 2 or any(len(row) != 2 for row in rows):
        raise ValueError("Tables need two columns, a header and at least one data row")
    numeric = all(any(c.isdigit() for c in row[1]) for row in rows[1:])
    grid = doc.add_table(rows=0, cols=2)
    grid.autofit = False
    edges = element("tblBorders")
    for side in ("top", "bottom", "left", "right", "insideH", "insideV"):
        edges.append(element(side, val="single", sz="4", color="D9D9D9"))
    grid._tbl.tblPr.append(edges)
    for i, values in enumerate(rows):
        row = grid.add_row()
        if not i:
            row._tr.get_or_add_trPr().append(element("tblHeader"))
        for j, (cell, value) in enumerate(zip(row.cells, values, strict=True)):
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            if j and numeric:
                p.alignment = 2
            run = p.add_run(value)
            if not i:
                run.bold = True
                p.paragraph_format.keep_with_next = True
                cell._tc.get_or_add_tcPr().append(element("shd", fill="DDE7EE"))


def build(
    outline: Path, destination: Path, company: str, language: str, revision: str
) -> None:
    """Convert an editable outline into a deterministically packaged Word file."""
    title, *lines = outline.read_text(encoding="utf-8").splitlines()
    doc = template(title, company, language, revision)
    first = True
    rows = []
    for line in [*lines, ""]:
        if line.startswith("|"):
            rows.append(line[1:].split("|"))
            continue
        if rows:
            table(doc, rows)
            rows = []
        if line.startswith("# "):
            section = doc.add_heading(line[2:], 1)
            section.paragraph_format.page_break_before = not first
            first = False
        elif line.startswith("## "):
            doc.add_heading(line[3:], 2)
        elif line.startswith("- "):
            doc.add_paragraph(line[2:], "List Bullet")
        elif line:
            doc.add_paragraph(line)
    buffer = BytesIO()
    doc.save(buffer)
    destination.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(buffer) as archive, ZipFile(destination, "w") as out:
        for name in sorted(archive.namelist()):
            out.writestr(ZipInfo(name), archive.read(name), compress_type=ZIP_DEFLATED)
