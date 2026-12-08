"""Build report/HallMatch_Report.docx from the Markdown evidence files.

Sources: report/body.md, tables.md, figures list below, references.md,
appendices.md and EVIDENCE.md. Markers in body.md:
    [[TABLE:n]] [[FIGURE:n]] [[REFERENCES]] [[APPENDICES]]
and inside appendices.md: [[EVIDENCE]].

The document is a plain academic layout: A4, 2.5 cm margins, 11 pt body,
numbered headings, captioned tables and figures, footer page numbers.
No template or pandoc is used (pandoc is absent in this environment).
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.image.image import Image as DImage
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report"

FIGURES = {
    1: ("figures/project-gantt.png", "Planned project calendar. Source: diagrams/project-gantt.puml."),
    2: ("figures/project-wbs.png", "Work breakdown structure. Source: diagrams/project-wbs.puml."),
    3: ("figures/allocation-use-cases.png", "Use case diagram. Source: diagrams/allocation-use-cases.puml."),
    4: ("figures/allocation-classes.png", "Class diagram. Source: diagrams/allocation-classes.puml."),
    5: ("../demo/screenshots/03-proposed-placement.png", "Custodian desk after a proposed placement. Synthetic data, 8 December 2026."),
    6: ("../demo/screenshots/06-mobile-desk.png", "Mobile layout at 390 pixels. Synthetic data, 8 December 2026."),
    7: ("../demo/screenshots/07-scenario-register.png", "Scenario register and audit snapshot. Synthetic data, 8 December 2026."),
    8: ("figures/p5-contrasts.png", "H1 and H2 contrasts with 95% intervals (seeds 501–520). Source: results/p5/local/contrasts.csv."),
}

INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*)")


def add_runs(paragraph, text, size=None, bold=False):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2]); run.bold = True
        elif part.startswith("*") and part.endswith("*"):
            run = paragraph.add_run(part[1:-1]); run.italic = True
        else:
            run = paragraph.add_run(part)
        if size:
            run.font.size = Pt(size)
        if bold:
            run.bold = True


def parse_tables(path):
    tables, caption, rows = {}, None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## Table "):
            if caption and rows:
                tables[int(re.match(r"## Table (\d+)", caption).group(1))] = (caption[3:], rows)
            caption, rows = line, []
        elif line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                continue
            rows.append(cells)
    if caption and rows:
        tables[int(re.match(r"## Table (\d+)", caption).group(1))] = (caption[3:], rows)
    return tables


def add_table(doc, caption, rows):
    if caption:
        cap = doc.add_paragraph()
        cap.paragraph_format.space_before = Pt(8)
        cap.paragraph_format.space_after = Pt(3)
        run = cap.add_run(caption)
        run.bold = True
        run.font.size = Pt(9)
    width = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=width)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    size = 8 if width <= 4 else 7.5

    # Allocate column widths in proportion to the text they must hold, so that
    # short label columns stay narrow and long paths or commands get the room.
    total = 16.0
    weights = []
    for c in range(width):
        lengths = [len(values[c]) for values in rows[1:] if c < len(values)]
        ordered = sorted(lengths)
        typical = ordered[int(len(ordered) * 0.75)] if ordered else 6.0
        weights.append(max(8.0, typical))
    scale = total / sum(weights)
    widths = [max(2.2, w * scale) for w in weights]
    excess = sum(widths) - total
    if excess > 0:
        widths = [max(2.2, w - excess * w / sum(widths)) for w in widths]
    for c, w in enumerate(widths):
        # Setting the column width rewrites w:gridCol; fixed-layout readers
        # such as LibreOffice size columns from the grid, not the cells.
        table.columns[c].width = Cm(w)
        for row in table.rows:
            row.cells[c].width = Cm(w)

    for r, values in enumerate(rows):
        for c in range(width):
            cell = table.cell(r, c)
            cell.text = ""
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            add_runs(paragraph, values[c] if c < len(values) else "", size=size, bold=(r == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_figure(doc, number):
    rel, caption = FIGURES[number]
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(8)
    paragraph.paragraph_format.keep_together = True
    # Cap the height so no figure owns more than one page: the text block is
    # 24.7 cm tall, and the caption shares the paragraph.
    path = REPORT / rel
    intrinsic = DImage.from_file(str(path))
    max_width, max_height = 15.5, 19.0
    width_cm = min(max_width, max_height * intrinsic.width / intrinsic.height)
    paragraph.add_run().add_picture(str(path), width=Cm(round(width_cm, 2)))
    # The caption lives in the same paragraph, after a line break, so that a
    # page break cannot separate it from the image it names.
    cap = paragraph.add_run()
    cap.add_break()
    cap.add_text(f"Figure {number}. {caption}")
    cap.font.size = Pt(9)
    cap.italic = True


def add_page_number(paragraph):
    run = paragraph.add_run()
    for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            element = OxmlElement("w:fldChar")
            element.set(qn("w:fldCharType"), tag)
        else:
            element = OxmlElement("w:instrText")
            element.set(qn("xml:space"), "preserve")
            element.text = text
        run._r.append(element)


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_height, section.page_width = Cm(29.7), Cm(21.0)
    for attr in ("top_margin", "bottom_margin"):
        setattr(section, attr, Cm(2.5))
    section.left_margin = section.right_margin = Cm(2.5)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    for style, size in (("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11.5)):
        doc.styles[style].font.name = "Calibri"
        doc.styles[style].font.size = Pt(size)
        doc.styles[style].font.color.rgb = None

    # Title block (excluded from the word count).
    title = [line.strip() for line in (REPORT / "TITLE_BLOCK.md").read_text(encoding="utf-8").splitlines() if line.strip()]
    heading = doc.add_paragraph()
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = heading.add_run(title[0].lstrip("# ").strip())
    run.bold = True
    run.font.size = Pt(24)
    for line in title[1:]:
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(0)
        add_runs(paragraph, line, size=11)
    doc.add_paragraph()

    tables = parse_tables(REPORT / "tables.md")
    references = [line.strip() for line in (REPORT / "references.md").read_text(encoding="utf-8").splitlines() if line.strip()]
    appendices = (REPORT / "appendices.md").read_text(encoding="utf-8")
    evidence = (REPORT / "EVIDENCE.md").read_text(encoding="utf-8").strip()

    lines = (REPORT / "body.md").read_text(encoding="utf-8").splitlines()
    buffer = []

    def flush():
        if buffer:
            text = " ".join(buffer).strip()
            if text:
                paragraph = doc.add_paragraph()
                paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                add_runs(paragraph, text)
            buffer.clear()

    pipe_rows = []

    def flush_pipe():
        if pipe_rows:
            add_table(doc, None, list(pipe_rows))
            pipe_rows.clear()

    def emit(lines_):
        for line in lines_:
            stripped = line.strip()
            if stripped.startswith("|"):
                flush()
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    continue
                pipe_rows.append(cells)
                continue
            flush_pipe()
            if not stripped:
                flush(); continue
            if stripped.startswith(("[[TABLE:", "[[FIGURE:", "[[REFERENCES]]", "[[APPENDICES]]")):
                flush()
                if stripped.startswith("[[TABLE:"):
                    add_table(doc, *tables[int(stripped[8:-2])])
                elif stripped.startswith("[[FIGURE:"):
                    add_figure(doc, int(stripped[9:-2]))
                elif stripped == "[[REFERENCES]]":
                    for reference in references:
                        paragraph = doc.add_paragraph()
                        paragraph.paragraph_format.left_indent = Cm(1.0)
                        paragraph.paragraph_format.first_line_indent = Cm(-1.0)
                        paragraph.paragraph_format.space_after = Pt(6)
                        add_runs(paragraph, reference, size=10.5)
                else:
                    emit(appendices.replace("[[EVIDENCE]]", evidence).splitlines())
                continue
            match = re.match(r"^(#{1,3})\s+(.*)$", stripped)
            if match:
                flush()
                doc.add_heading(match.group(2), level=len(match.group(1)))
                continue
            buffer.append(stripped)
        flush()
        flush_pipe()

    emit(lines)
    add_page_number(doc.sections[0].footer.paragraphs[0])
    doc.sections[0].footer.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    out = REPORT / "HallMatch_Report.docx"
    doc.save(out)
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    build()
