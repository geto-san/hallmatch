# Phase 4 · Task 5 evidence register

**DONE-WITH-EVIDENCE · 2 December 2026 (D6).** Executed against the document baseline and example-priority-v1. The functional suite used SQLite, seed 17 and the bundled synthetic fixture except where a row specifies a variation. The date and source version for the measured build are in the test XML, benchmark JSON and SHA-256 manifests. The protocol was recorded before timing.

## Requirement cases

| ID | Requirement | Technique | Input | Expected | Actual | Result |
|---|---|---|---|---|---|---|
| TC-1 | FUNC.1 | Equivalence classes | Import sample and submit; repeat last CSV row. | {"unique decisions": 7, "duplicate HTTP": 422} | {"unique decisions": 7, "duplicate HTTP": 422} | Pass |
| TC-2 | FUNC.2 | Boundary | Vary Ladies’ rooms from zero through one to two; two beds each. | [0, 2, 3] | [0, 2, 3] | Pass |
| TC-3 | FUNC.3 | Protected claim | Try to override SYN-001 in retained G001-01. | [422, "retained", "G001-01"] | [422, "retained", "G001-01"] | Pass |
| TC-4 | FUNC.4 | Boundary | Withhold G001-02; all other example slots usable. | {"claimed": ["G001-01", "L001-01", "L001-02"], "duplicate claims": 0} | {"claimed": ["G001-01", "L001-01", "L001-02"], "duplicate claims": 0} | Pass |
| TC-5 | FUNC.5 | Priority classes | Compete for three vacancies; SYN-005 matches two tiers. | {"SYN-002": "government", "SYN-005": "government", "SYN-006": "disability"} | {"SYN-005": "government", "SYN-002": "government", "SYN-006": "disability"} | Pass |
| TC-6 | FUNC.6 | Metamorphic | Set all categories to private; reverse input order at seed 17. | {"identical full registers": true, "rows": 7} | {"identical full registers": true, "rows": 7} | Pass |
| TC-7 | FUNC.7 | Outcome classes | Clear SYN-007 categories; read the persisted audit. | {"explained": 7, "states": {"review": 1, "retained": 1, "offered": 3, "waitlisted": 2}} | {"explained": 7, "states": {"offered": 3, "waitlisted": 2, "retained": 1, "review": 1}} | Pass |
| TC-8 | FUNC.8 | Invalid class | Submit a whitespace-only override reason. | [422, true] | [422, true] | Pass |
| TC-9 | FUNC.9 | State transition | Replace SYN-002 with SYN-004; retry stale revision. | [1, 409, "Synthetic reassignment", [["SYN-002", "offered"], ["SYN-004", "waitlisted"]], [["SYN-002", "waitlisted"], ["SYN-004", "offered"]]] | [1, 409, "Synthetic reassignment", [["SYN-002", "offered"], ["SYN-004", "waitlisted"]], [["SYN-002", "waitlisted"], ["SYN-004", "offered"]]] | Pass |
| TC-10 | FUNC.10 | Provenance classes | Read channels for all four example placements. | {"SYN-001": "custodian", "SYN-002": "guild", "SYN-005": "custodian", "SYN-006": "unknown"} | {"SYN-005": "custodian", "SYN-002": "guild", "SYN-006": "unknown", "SYN-001": "custodian"} | Pass |
| TC-11 | FUNC.11 | Attachment without a claim | Import SYN-004 attached to Gents’; preserve its attachment with zero assigned beds. | {"import HTTP": 200, "attachment": "gents", "status": "waitlisted", "bed": null} | {"import HTTP": 200, "attachment": "gents", "status": "waitlisted", "bed": null} | Pass |
| TC-12 | FUNC.12 | State transition | Confirm forfeiture by SYN-002 with two waitlisted Gents’ applicants. | {"SYN-002": ["forfeited", null], "SYN-003": ["offered", "G001-02"]} | {"SYN-002": ["forfeited", null], "SYN-003": ["offered", "G001-02"]} | Pass |
| TC-13 | PERF.1 | Browser stress | 3,000 synthetic applicants per submission | All three valid registers available in under 60 s | 0.6684 s, 0.6061 s, 0.6913 s | Pass |
| TC-14 | SEC.1 | Role classes | Authenticated reviewer reads a run and requests an override. | [200, 403, true] | [200, 403, true] | Pass |
| TC-15 | LEG.1 | Input classes | Inspect the generated demo list and submit an invalid provenance label. | ["SYNTHETIC", true, 422] | ["SYNTHETIC", true, 422] | Pass |

The initial TC-11 import returned HTTP 422. The import schema could record a requested hall but could not preserve a separate administrative attachment. The optional attachment_hall field now survives import and persistence without reserving a bed. Original CSVs still work. See [first run](baseline.xml), [fix](attachment-fix.patch) and [final suite](tests.xml). All 33 pytest cases passed on the final run.

## Timing and software metrics

| Applicants | Elapsed milliseconds, seeds 41 / 42 / 43 | Median ms | Maximum ms |
|---:|---|---:|---:|
| 30 | 39.2 / 50.9 / 40.6 | 40.6 | 50.9 |
| 3000 | 668.4 / 606.1 / 691.3 | 668.4 | 691.3 |

Runs used one local Uvicorn worker, SQLite and headless Chrome on an Intel Core i5-8350U with eight logical CPUs. Synthetic capacity was 8 × 2 and 6 × 3, with one unavailable and one retained slot per hall. The timer covered submission through browser rendering. Each saved register was then checked separately. Full counts, workload hashes and browser version are in [raw trials](browser-trials.json).

| Software metric | Result | Scope |
|---|---:|---|
| Statement coverage | 279/293 (95.2%) | Production Python, full pytest suite |
| Branch coverage | 80/88 (90.9%) | Same scope, measured with branch tracing |
| Maximum cyclomatic complexity | 22 | check_allocation in engine.py, Radon |

Five white-box cases injected an invalid decision register to exercise the duplicate-bed, wrong-hall, lost-retention, skipped-priority and missing-row guards. Each raised the expected error. See [coverage detail](coverage.json) and [complexity output](complexity.json).

## Reproduction

Run from the repository root. The baseline.xml predates the fix and corresponds to ../p3-src.sha256. src.sha256 identifies the final build. inputs.sha256 identifies tests, fixtures, harness and protocol at measurement. Repeating the commands produces new timestamps and timings.

```sh
sha256sum -c results/p4/src.sha256
.venv/bin/coverage run --data-file=/tmp/hallmatch-p4-coverage --branch --source=src/hallmatch -m pytest -q --hypothesis-show-statistics -o junit_family=legacy --junitxml=results/p4/tests.xml
.venv/bin/coverage json --data-file=/tmp/hallmatch-p4-coverage -o results/p4/coverage.json
.venv/bin/radon cc src/hallmatch -j > results/p4/complexity.json
.venv/bin/python scripts/benchmark_phase4.py
```

The restarted local demo also passed the existing browser smoke check on D6 via `node scripts/browser_smoke.mjs` (seed 17, Gents’ 1 × 2, Ladies’ 2 × 2, revision 1).

## Reviewer pass

1. **Timing scope.** Three repetitions share a local worker. The maximum captures the slowest measured run; network deployment, concurrent load and file import time remain outside this measurement.
2. **Coverage scope.** Coverage measures executed paths. Assertions, the independent allocator and the exhaustive tiny-instance oracle check outcomes. Python coverage excludes browser JavaScript.
3. **Policy validity.** Attachment, retention and priority checks establish behaviour against the example policy. Revisit the affected cases when field accounts establish the rules.

## Viva

1. **Why test zero rooms?** It exposes accidental allocations when a hall has no capacity.
2. **Why time the browser?** The operator needs a readable register. A timer around the engine alone misses database and rendering costs.
3. **Why check the saved audit after timing?** A quick response is insufficient if it omits applicants or double-books a bed.
4. **What did the failed case reveal?** A valid administrative attachment could not be entered independently. The corrected importer accepts it while leaving allocation rights unchanged.
5. **Why examine branch coverage?** Executing a conditional line can cover only one outcome. Branch tracing identifies alternative paths the suite still missed.
