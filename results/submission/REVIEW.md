# Submission verification · 8 December 2026 (D12)

Phase 6 and 7 assembly record. The report and the demo kit were built from existing evidence; no experiment was re-designed and no result was recomputed except the checks listed here. All records are SYNTHETIC. No field data exists.

The Word file is the submission artefact; the PDF is a layout preview made with LibreOffice because pandoc is absent. Tables are real Word tables, not pipe text, and every figure caption shares a paragraph with its image so a page break cannot separate them.

## Build identity

`sha256sum -c results/custodian/src.sha256` returned OK for all 17 listed files against the checked-out source. The manifest itself hashes to `8428826e8ecbee940742139b9115fc6ec953457008518e6cd7368291631be260`. The tested build is therefore the build in this workspace.

Environment: Python 3.14.10, SQLite 3.54.1, Linux 7.3.7-2-cachyos, Node 26.14.0. The checkout arrived with an empty `venv/` and no `.venv`; both were rebuilt from `requirements.txt` (pytest 9.2.0, Hypothesis 6.170.17, FastAPI 0.165.0, SQLAlchemy 2.1.9, python-docx 1.2.0). `venv` is symlinked as `.venv` so the documented commands run unchanged.

## What was re-run today

| Check | Command | Result | File |
|---|---|---|---|
| Regression suite | `.venv/bin/pytest -q` | 39 passed, 2 third-party deprecation warnings, 9.18 s (11.03 s on the first run) | tests.txt |
| Lint | `.venv/bin/ruff check src tests scripts --ignore EXE002` | All checks passed | ruff.txt |
| Report build | `.venv/bin/python scripts/build_report.py` | 9 tables (5 numbered in the body, 4 in appendices), 8 figures, 10 references | report/HallMatch_Report.docx |
| Report check | `.venv/bin/python scripts/check_report.py` | 2,804 body-prose words; 2,997 including captions, headings and title block; no unresolved reference | report/BUILD_CHECK.txt |
| PDF conversion | `soffice --headless --convert-to pdf` | 24 A4 pages | report/HallMatch_Report.pdf |
| Desk screenshots | `scripts/capture_demo.py` on a disposable SQLite server | 6 captures, sign-in to registered fee | demo/screenshots/ |
| Register screenshot | `scripts/capture_register.py` | 1 capture, example run with audit | demo/screenshots/07-scenario-register.png |
| Hashes | `sha256sum report/… demo/…` | recorded | report.sha256 |

`ruff` reports EXE002 for every Python file in this checkout because the archive lost its executable bits; `--ignore EXE002` isolates that file-mode artefact. No code finding is suppressed.

## What was not re-run, and why

- **Browser journeys.** `scripts/browser_*.mjs` launch `google-chrome-stable`, which is absent here. The recorded D7 journeys in `results/custodian/browser.txt` and `results/hall-desk/REVIEW.md` stand as the registered browser evidence. The Playwright capture above independently exercised sign-in, directory lookup, saving, finalisation, registration and the fee on a different driver; it is a screenshot aid, not a replacement for the registered harness.
- **Performance.** The 3,000-applicant timings remain the recorded Phase 4 runs (seeds 41–43). Re-timing needs the Chrome harness.
- **Coverage and complexity.** Values are the recorded Phase 4 measurements; the suite that produced them was re-run, but coverage was not re-measured today.
- **MariaDB.** Still BLOCKED-NEEDS-HUMAN. The smoke script is `scripts/mysql_smoke.sh`.
- **Fieldwork.** No custodian, resident or official participated. No interviews, survey responses, observation notes or SUS scores exist.

## Deliverables

| Artefact | Path |
|---|---|
| Assessed report (Word) | report/HallMatch_Report.docx |
| Assessed report (PDF preview) | report/HallMatch_Report.pdf |
| Body, tables, references, appendices | report/body.md, tables.md, references.md, appendices.md |
| Evidence register | report/EVIDENCE.md |
| Word budget | report/WORD_BUDGET.md |
| Demo and talk kit | demo/talk-kit.md |
| Fallback screenshots | demo/screenshots/ |

## Remaining human actions

1. Confirm the lecturer line in the private title block and remove `[confirm]`.
2. Read the report once for voice and factual agreement, then submit via LMS and send the email backup before 18:00 on 9 December.
3. Decide whether appendices travel inside the same file; the brief does not say whether appendix prose counts toward the 3,000-word maximum.
4. If time allows, run `bash scripts/mysql_smoke.sh` and paste the output.
