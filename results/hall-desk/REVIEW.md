# Single-hall custodian desk · 3 December 2026

The default dashboard serves Kihumuro Hall · Boys. The server operator sets HALLMATCH_HALL to gents or ladies when starting a desk. Intake calendars, applicant receipts, publication, changes and report downloads use the assigned hall's records. On first launch against an older installation, the desk copies that hall's historical applicants, decisions and receipts from the joint intake. The historical joint data stays intact. Historical import counts covering both halls are omitted from the scoped event history. The separate scenario register still handles synthetic experiments across both halls.

## What the indicators count

| Indicator | Meaning in the displayed intake |
|---|---|
| Vacant beds | Usable physical beds less occupied and reserved beds. A blocked bed is excluded. |
| Occupied beds | Checked-in students and protected continuing residents. Before publication, retained claims count here. |
| Reserved beds | Outstanding offers and accepted offers awaiting check-in. |
| Waiting list | Students whose current decision is waitlisted. |

A dash indicates there is no selected intake snapshot. Counts refresh when the desk loads, when the custodian saves changes, or when the custodian clicks Refresh. The navy, gold and green treatment takes its colour cues from MUST's public institutional materials. The interface uses application-specific typography and controls. [MUST strategic plan cover](https://www.must.ac.ug/downloads/3YearStrategicPlanMUST.pdf#page=1)

## Reproduction

Run from the project root. The executable browser journey opens an isolated SQLite database, seed 17, one synthetic room with two usable beds, and three synthetic applicants in the boys' hall. It checks the metric values before publication, after publication, and after check-in, verifies persisted occupancy, and checks the 390-pixel mobile layout.

```sh
sha256sum -c results/hall-desk/src.sha256
.venv/bin/pytest -q
.venv/bin/ruff check src tests scripts
node --check src/hallmatch/static/housing.js
.venv/bin/python scripts/benchmark_phase4.py --housing-workflow
```

The suite returned **37 passed, 1 warning** (existing TestClient deprecation). The final Chrome journey passed. Publication produced zero vacant, zero occupied, two reserved beds and one waiter. After check-in there were zero vacant, one occupied, one reserved and one waiter. The archived source in previous-build.zip belongs to the preceding housing version. Its identity can be checked against results/housing/src.sha256.

## Reviewer findings

- Hall isolation is enforced by the operational API, including CSV imports and receipt lookup. The new test migrates a joint intake, publishes in one hall, checks that the other stays open and reopens the database to verify persistence.
- The figures describe the selected intake snapshot. An off-screen student action appears after a desk refresh. User comprehension still needs the planned session.
- Kihumuro Hall · Boys is the working display name supplied for this design. Formal naming, priority rules and real capacity still need field confirmation.
