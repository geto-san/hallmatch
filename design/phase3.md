# Phase 3 · Prototype review

**D5, 1 December 2026.** The D4 checkpoint passed while implementation was awaiting authorisation. On D5 the upload-to-audit path ran in the agreed FastAPI stack. The design baseline remains the document-based v0. Keep the written field kit and v1 revision open on the student track.

| Phase 3 deliverable | Status | Evidence and reproduction from the root |
|---|---|---|
| T4 / Tier 1 synthetic core flows and minimal engine | DONE-WITH-EVIDENCE | Start the server as in README.md, then run `node scripts/browser_smoke.mjs`. The public UI supports CSV upload, hall configuration, allocation, audit and a reasoned override. The independent CLI accepts JSON via standard input. |
| Tier 2 verification of the example engine | DONE-WITH-EVIDENCE | `.venv/bin/pytest -q tests/test_engine.py --hypothesis-show-statistics`. Production visits applicants in order. A separate bed-first implementation selects the best remaining claimant for each slot. On tiny inputs an exhaustive subset oracle checks the winners. Automatic runs also check capacity, retention, occupancy uniqueness, priority and use of vacancies. These checks cover interchangeable places within each hall. |
| Tier 3 REST API, SQLite persistence, basic operator/reviewer permissions and audit | DONE-WITH-EVIDENCE | `.venv/bin/pytest -q tests/test_web.py` covers the API, role boundary, persistent audit and conflicting edits. The default loopback demonstration uses a single operator. |
| Tier 3 live database compatibility | BLOCKED-NEEDS-HUMAN | Student to set the test database URL in the private .env and run `bash scripts/mysql_smoke.sh`, then share the sanitised result. The temporary-table probe covers table creation and JSON storage. |

The verification run and version manifest are in results/. Later phases own performance benchmarking, comparative experiments and the SUS session. Field observations and empirical results will be reported when available.

## Decision notes and reviewer pass

The operator can start from a small synthetic register or supply a list. Showing the saved cycle, capacity, seed, policy and revision above each report ties the explanations to the run that produced them. Each scenario is independent, so the operator can change the workload while keeping earlier audits readable. A revision check and a single database transaction protect the register and its audit history when two operators attempt to change the same offer.

| Weak point | Fix or open limit |
|---|---|
| A deterministic answer can look like an authoritative hall rule. | The UI labels the workspace synthetic and displays the example tier order. Restricted-room needs, actual prioritisation and retention entitlement require field evidence before use for a real placement. |
| A second operator could act on an outdated offer. | Guard the write with the revision shown in the register and commit the audit and resulting decisions together. The competing-edit check verifies one accepted write and one conflict. |
| A missed check-in could be mistaken for forfeiture. | Backfill requires explicit operator confirmation and a reason. Programme exits, deadlines, grace periods and prior claims must be reconciled outside the demo before a release is entered. |

## Five viva questions

1. **Where did the demonstration's capacity come from?** The synthetic settings file supplies the starting room counts. The operator can change them, and each run stores the chosen values.
2. **Why does an applicant sometimes receive a waitlist decision even when another hall has a vacancy?** Each synthetic applicant belongs to one eligible hall pool. A place in the other hall cannot satisfy that request.
3. **How can you reproduce a tie?** Replay the saved scenario. The engine hashes the seed, cycle and synthetic applicant ID and uses that key within the tier.
4. **How did you check the allocation logic independently?** The second implementation fills each bed from its remaining claimants. The tiny oracle enumerates possible sets of winners and selects the best feasible set by size and precedence.
5. **Can an override break a retention right?** The operation accepts only an active offer as its source. It requires a waitlisted replacement in the same hall and records both affected decisions.
