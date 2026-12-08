## Table 1 — Plan against actual delivery

| Milestone | Planned (2026) | Actual | Evidence |
|---|---|---|---|
| Intake and Task 1 plan | D0–D2, 26–28 Nov | D1–D2 | 00_reconciliation.md, 01_project_plan.md |
| Field kit ready | D2, 28 Nov | D2; not administered | fieldwork/README.md |
| Requirements v0 | D2 | D2 | requirements/v0.md (E-2) |
| Design baseline | D2 | D2 | design/phase2.md, diagrams (E-4) |
| Iteration 1: upload to audit | D2–D4 | D5, one day late | design/phase3.md (E-5) |
| Iteration 2: custodian desk and fees | D5–D8 | D7, before freeze | results/custodian/REVIEW.md (E-10) |
| Functional and performance testing | D6 | D5–D6; suite re-run D12 | results/p4/REPORT.md (E-6, E-7) |
| Comparative evaluation | D8–D10 | D6, after preregistration | results/p5/REPORT.md (E-9) |
| Custodian usability session | D9, 5 Dec | Not held | HUMAN_TASKS.md |
| Assessed report | D10–D11 | D12 | report/HallMatch_Report.docx |
| Demo and talk kit | D11–D12 | D12 | demo/talk-kit.md |
| Submission | D12, 8 Dec | Pending | HUMAN_TASKS.md |

## Table 2 — Requirements baseline (HM-PRD v0, 28 November 2026)

| ID | Requirement (abbreviated) | Target | Case |
|---|---|---|---|
| FUNC.1 | Import an applicant list for a cycle | One applicant per valid synthetic row | TC-1 |
| FUNC.2 | Accept room capacity for each hall | Inventory reflects either hall's setting | TC-2 |
| FUNC.3 | Preserve an entitled resident's place | Every retained claim survives | TC-3 |
| FUNC.4 | Enforce room capacity | Zero rooms exceed usable beds | TC-4 |
| FUNC.5 | Allocate by the configured priority order | Zero lower-tier bypasses before overrides | TC-5 |
| FUNC.6 | Resolve equal priority reproducibly | Identical placements on replay | TC-6 |
| FUNC.7 | Report the decision basis | Every outcome has a status and explanation | TC-7 |
| FUNC.8 | Require a reason for a manual override | Blank reason changes nothing | TC-8 |
| FUNC.9 | Log each accepted override | One audit entry with old and new state | TC-9 |
| FUNC.10 | Record the placement channel | Every placement has an explicit channel | TC-10 |
| FUNC.11 | Distinguish attachment from occupancy | An attached applicant without a bed uses none | TC-11 |
| FUNC.12 | Offer a forfeited bed to the next eligible waiter | First eligible waiter receives the offer | TC-12 |
| PERF.1 | Complete an end-to-end stress allocation | Under 60 s for 3,000 synthetic applicants | TC-13 |
| SEC.1 | Restrict manual changes to the decision role | An unauthorised role cannot alter a placement | TC-14 |
| LEG.1 | Use only synthetic demonstration records | Every input labelled SYNTHETIC | TC-15 |

## Table 3 — Executed test cases by technique

| Case | Requirement | Technique | Result |
|---|---|---|---|
| TC-1 | FUNC.1 | Equivalence classes; duplicate row | Pass |
| TC-2 | FUNC.2 | Boundary: zero, one, two rooms | Pass |
| TC-3 | FUNC.3 | Protected-claim rejection | Pass |
| TC-4 | FUNC.4 | Boundary: withheld slot | Pass |
| TC-5 | FUNC.5 | Priority classes with overlap | Pass |
| TC-6 | FUNC.6 | Metamorphic: reversed input order | Pass |
| TC-7 | FUNC.7 | Outcome classes; persisted audit | Pass |
| TC-8 | FUNC.8 | Invalid class: blank reason | Pass |
| TC-9 | FUNC.9 | State transition; stale revision | Pass |
| TC-10 | FUNC.10 | Provenance classes | Pass |
| TC-11 | FUNC.11 | Attachment without a claim | Pass after fix |
| TC-12 | FUNC.12 | Forfeiture and backfill | Pass |
| TC-13 | PERF.1 | Browser stress, 3,000 applicants | Pass |
| TC-14 | SEC.1 | Role classes | Pass |
| TC-15 | LEG.1 | Input classes; provenance label | Pass |

## Table 4 — Measured software metrics

| Metric | Result | Scope |
|---|---|---|
| Automated tests | 39 passed, 2 third-party deprecation warnings | Full pytest suite, submission build |
| Statement coverage | 279/293 (95.2%) | Production Python, branch tracing |
| Branch coverage | 80/88 (90.9%) | Same scope |
| Maximum cyclomatic complexity | 22 | check_allocation, engine.py (Radon) |
| Property comparisons | 80 successful | Bed-first allocator, Hypothesis |
| Tiny-instance oracle | 50 successful | Exhaustive winner-set search |
| Model-check states | 5,888 scenarios; 10,584 transitions | Three applicants, one slot per hall |
| Stress timing, 3,000 applicants | 0.6684 / 0.6061 / 0.6913 s | Seeds 41–43, one local worker |

## Table 5 — Central comparative results (20 paired replications, seeds 501–520)

| Measure | Against arrival order (B1) | Against channel queues (B2) | Prediction |
|---|---|---|---|
| Justified-envy rate, percentage points | −34.84 [−36.07, −33.61] | −22.84 [−24.16, −21.52] | H1 supported |
| Government-tier coverage, percentage points | +48.25 [+46.36, +50.15] | +21.68 [+19.56, +23.81] | H2 supported |
| Justified envy against within-tier lottery (B3) | 0.00 [0.00, 0.00] | — | H3 supported |
| Overall coverage, percentage points | +0.05 [−0.05, +0.16] | −0.02 [−0.06, +0.03] | Secondary, near zero |
| Private-tier coverage, percentage points | −25.32 [−26.47, −24.17] | −15.16 [−16.43, −13.90] | Secondary trade-off |
