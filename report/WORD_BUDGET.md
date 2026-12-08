# Word budget

Body prose is counted with `.venv/bin/python scripts/word_count.py`, which renders `report/body.md` to `report/body.txt` and runs the equivalent of `wc -w`. Figures, tables, references and appendices live in separate files and are excluded.

| Reading | Words | Command |
|---|---:|---|
| `body.md` plain text, headings and appendix signpost included (R7 count) | 2,888 | `.venv/bin/python scripts/word_count.py` |
| `HallMatch_Report.docx` body prose, excluding title block, headings and captions | 2,804 | `.venv/bin/python scripts/check_report.py` |
| All paragraph text in the docx before the References heading (harshest reading) | 2,997 | same |
| Whole document including references and appendices | 5,379 | `pdftotext report/HallMatch_Report.pdf - \| wc -w` |

The examination brief allows a maximum of 3,000 typed words. The body prose count is 2,804. The harshest reading, which also counts the title block, every heading and every caption, reaches 2,997, so no reading exceeds the limit. Appendices are excluded from the count because they hold the requirement set, test register, protocol and evidence register rather than argument. The brief does not expressly say whether appendix prose is excluded, so this assumption is recorded here and flagged to the student.

## Allocation by assessed task

| Task | Planned | Actual (prose) | Section |
|---|---:|---:|---|
| T1 Project description | 550 | 648 | 1.1–1.2 |
| T2 Requirements | 450 | 375 | 2.1–2.3 |
| T3 Design | 350 | 412 | 3 |
| T4 Implementation | 450 | 295 | 4 |
| T5 Testing | 550 | 360 | 5 |
| T6 Evaluation and conclusion | 650 | 711 | 6.1–6.6 |

Actual figures are section word counts of `body.md` excluding heading lines; they sum to 2,804. The plan moved words from T2 and T5 into T1, T3 and T6 because the field-method limitations, the model boundary and the null coverage result needed explanation.

## Changes during assembly

The first build exceeded the limit once captions and the title block were counted. Two corrective passes was reduced in net terms while adding the literature citations, and eight figure captions were shortened. No table content was removed, because tables are excluded from the count.
