"""Structural check of report/HallMatch_Report.docx.

Reports headings, tables, figures, reference cross-checks and two word counts:
body prose (excluding the title block, headings, table and figure captions and
everything from References onward) and all paragraph text before References.
Writes report/BUILD_CHECK.txt.
"""
import re
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parent.parent
doc = Document(ROOT / "report" / "HallMatch_Report.docx")
paragraphs = list(doc.paragraphs)

headings = [(p.style.name, p.text) for p in paragraphs if p.style.name.startswith("Heading")]
ref_index = next(i for i, p in enumerate(paragraphs) if p.text.strip() == "References")

# Title block: the centred lines before the first Heading 1.
first_heading = next(i for i, p in enumerate(paragraphs) if p.style.name.startswith("Heading"))
prose, apparatus = 0, 0
for p in paragraphs[first_heading:ref_index]:
    text = p.text.strip()
    if not text:
        continue
    if p.style.name.startswith("Heading") or re.match(r"^(Table|Figure) \d+", text):
        apparatus += len(text.split())
        continue
    prose += len(text.split())

all_before_refs = sum(len(p.text.split()) for p in paragraphs[:ref_index])

reference_lines = []
for p in paragraphs[ref_index + 1:]:
    if p.text.strip().startswith("Appendi"):
        break
    if p.text.strip():
        reference_lines.append(p.text.strip())

reference_keys = []
for line in reference_lines:
    match = re.match(r"([A-Z][A-Za-z'\-]+).*?\((\d{4}|no date)\)", line)
    if match:
        reference_keys.append((match.group(1), match.group(2)))

body_text = "\n".join(p.text for p in paragraphs[:ref_index])
uncited = []
for surname, year in reference_keys:
    positions = [m.start() for m in re.finditer(re.escape(surname), body_text)]
    if not any(year in body_text[pos:pos + 90] for pos in positions):
        uncited.append(f"{surname} ({year})")

year_mentions = len(re.findall(r"\b(?:19|20)\d{2}\b", body_text))
lines = [
    "HallMatch report build check",
    f"headings: {len(headings)}",
    f"tables: {len(doc.tables)}",
    f"figures: {len(doc.inline_shapes)}",
    f"references: {len(reference_lines)}",
    f"body prose words (excludes title block, captions, apparatus): {prose}",
    f"heading and caption words: {apparatus}",
    f"all paragraph words before References: {all_before_refs}",
    f"years mentioned in body (context for citation check): {year_mentions}",
    "reference keys not cited within 90 characters on any occurrence: " + (", ".join(uncited) or "none"),
    "",
    "headings:",
]
lines += [f"  {style}: {text}" for style, text in headings]
lines += ["", "reference lines:"]
lines += [f"  {i+1}. {line[:120]}" for i, line in enumerate(reference_lines)]

(ROOT / "report" / "BUILD_CHECK.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines[:10]))
