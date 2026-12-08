# HallMatch housing workflow · D7, 3 December 2026

The student portal accepts one synthetic application per intake and returns a private receipt. The custodian publishes the allocation once, records arrivals and departures, and can inspect which resident holds a bed. The calendar allows one active intake across both halls. Closing it archives its outcomes. Opening the next intake reserves the previous occupied and retained beds. The existing scenario register remains independently accessible at /register and does not change operational occupancy.

## Decisions and evidence

- One active intake prevents two concurrent official cycles allocating the same physical inventory. A database transaction updates the calendar pointer, creates the intake and carries forward occupancy. A desk revision guards updates against stale submissions.
- The same allocator orders both individual and CSV applications. A batch validates the combined inventory and claims before committing. The desk retains application channels, blocked beds, continuing claims and before/after records for transfers. Initial offers and waiting lists follow example-priority-v1.
- The receipt provides per-student lookup and offer response. Only its digest is stored. Staff receive receipts for a batch once and must distribute them privately. Desk access uses the established operator/reviewer keys; the default configuration is for a local single-operator demonstration.
- E-601 · New functional suite and regression cases · tests.txt · command below · synthetic version in src.sha256. The complete suite passed 36 cases, with one test-client deprecation warning. The housing cases exercise roles, duplicate applications, invalid receipts, backfill, manual reassignment, check-in and check-out, archival, carry-forward and reopening the database.
- E-602 · Browser task walkthrough · browser-workflow.txt · isolated launcher below · synthetic seed 17. Chrome completed application, offer, acceptance and check-in. The occupied bed persisted across reload and the desk fitted the 390-pixel viewport.
- E-603 · Existing scenario-register workload · browser-trials.json · isolated benchmark below · seeds 41–43. Each 3,000-applicant trial met the preregistered 60-second target. The stored times cover the scenario register. No bulk-load or remote-deployment timing claim is made for the new desk.

From the project root:

```sh
sha256sum -c results/housing/src.sha256
.venv/bin/pytest -q --hypothesis-show-statistics
.venv/bin/ruff check src tests scripts
node --check src/hallmatch/static/housing.js
.venv/bin/python scripts/benchmark_phase4.py --housing-workflow
.venv/bin/python scripts/benchmark_phase4.py /tmp/hallmatch-current-browser-trials.json
```

The browser commands start an isolated server with a temporary SQLite database. prior-src.zip preserves the earlier source and the original three affected test harness files. To validate the previously measured source, extract the archive into a temporary directory and run the earlier src.sha256 manifest from that directory. Historical timings and proofs describe their recorded builds and domains.

## Reviewer findings

1. Occupancy and eligibility differ. Carry-forward assumes a continuing resident keeps the bed until a custodian confirms departure. Fieldwork must establish entitlement, priority, accessibility constraints and how no-shows are confirmed in each hall.
2. The prototype uses synthetic identities and bearer receipts. Demonstrating distinct staff permissions requires both staff keys. Real university identity, document verification and a process for lost receipts remain outside the tested workflow.
3. Each desk transaction persists a whole intake snapshot. Compare-and-set prevents lost updates. Load under many concurrent applicants, real-user usability and live MariaDB behaviour remain unmeasured.

## Viva notes

1. Why one intake at a time? A unique database calendar entry gives one intake control of both halls’ beds.
2. Why distinguish an accepted offer from occupancy? Only the custodian’s check-in records actual arrival.
3. How does a release affect the waiting list? The system transfers the same physical bed to the next eligible waiter in that hall, or leaves it vacant.
4. Why retain the scenario register? Experiments and policy comparisons can run independently of student-facing offers.
5. What evidence would change the implementation? A confirmed need for bed-specific accessibility, a different priority order or a different rule for continuing residents would change the eligibility or ordering model.
