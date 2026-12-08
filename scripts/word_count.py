"""Render report/body.md to plain text and count body words (AGENTS.md R7).

Usage: .venv/bin/python scripts/word_count.py
Writes report/body.txt and prints the count. Markdown markers are removed;
headings, paragraphs and list items are kept. Tables and figures live in
separate files and are excluded.
"""
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
text = (root / "report" / "body.md").read_text(encoding="utf-8")

# Drop insertion markers for tables, figures, references and appendices.
text = re.sub(r"^\[\[[A-Z]+:\d+\]\]$", "", text, flags=re.MULTILINE)
# Remove heading hashes but keep heading words.
text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
# Drop emphasis and inline code markers.
text = text.replace("**", "").replace("*", "").replace("`", "")
# Collapse whitespace.
text = re.sub(r"[ \t]+", " ", text)
text = re.sub(r"\n{3,}", "\n\n", text).strip()

(root / "report" / "body.txt").write_text(text + "\n", encoding="utf-8")
words = len(text.split())
print(f"body words: {words}")
