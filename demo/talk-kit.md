# HallMatch demo and talk kit

For the SWE 4106 assessment. No slides are required. The kit has a talk outline that cuts to any length, a demo script with recovery steps, fallback screenshots and a 20-question viva pack. Every number here is already in the report's evidence register; introduce nothing else.

## 1. Pre-flight (do this 10 minutes before)

```sh
cd "…/Software engineering industrial mini project II"
set -a; . ./.env; set +a
# Fresh disposable demo database, so your live desk stays clean
HALLMATCH_DATABASE_URL=sqlite:////tmp/hallmatch-demo.sqlite3 \
  .venv/bin/uvicorn --app-dir src hallmatch.web:app --port 8876
```

Open <http://127.0.0.1:8876/> and keep the operator key from `.env` to hand. Check in this order:

1. The sign-in screen loads and the hall name reads *Kihumuro Hall · Boys*.
2. Signing in shows four indicators: vacant, occupied, reserved and waitlisted.
3. `python -V` is 3.14.10 and `sqlite3 --version` is 3.54.1, matching the report.
4. Have `demo/screenshots/` open in a file manager in case the live demo fails.

If the server will not start, run `bash scripts/start_custodian.sh` from the project root instead; it sources `.env` itself. If the port is busy, change `HALLMATCH_PORT`.

## 2. Talk outline

Core path, 8–10 minutes. Each block has one message.

| Time | Block | One message | What you show |
|---:|---|---|---|
| 0:30 | Opening | A released bed is a decision nobody currently has to explain. | Title, one sentence of problem |
| 1:30 | Problem and aim | Attachment is not occupancy; two priority accounts compete. | Chapter 1 problem statement; MUST page vs concept note |
| 1:00 | Method | Two iterations, document evidence, preregistered synthetic evaluation; fieldwork did not happen. | Table 1; say the limitation first |
| 4:00 | Demo | The custodian records, reviews, finalises and registers; every change is attributable. | Live core path below |
| 2:00 | Evidence | Priority changes who is housed, not how many; the private tier pays. | Figure 8 and Table 5 |
| 1:00 | Limits and close | Tested prototype, unvalidated institution; next step is field evidence, not features. | Chapter 6.5–6.6 |

Extensions if you are given longer:

- **+3 minutes:** the defect story (TC-11: attachment without a claim returned HTTP 422) and what it says about requirement boundaries.
- **+3 minutes:** independent verification: bed-first allocator, exhaustive oracle, bounded model check, coverage and complexity.
- **+3 minutes:** the finance handoff and the institutional boundary: directory view, outbox, no live posting.

If cut to three minutes: one sentence of problem, run the scenario register example, show Figure 8, state the limitation.

## 3. Demo script (core path)

Use synthetic records only. Say "synthetic" once, then stop repeating it.

1. **Sign in.** Enter the operator key. Point at the hall name: this desk serves one hall.
   Expected: dashboard with vacant, occupied, reserved and waitlisted counts.
2. **Open a new intake.** Intake ID `demo-2026`. Leave the default stock.
   Say: the inventory and the tie seed are frozen into the run, so the same inputs give the same answer.
3. **Record a student.** Open *Record student*, enter `SYN-002`, click *Look up student*.
   Expected: "Matched", government sponsorship. Say: the custodian transcribes a request that arrived by email; HallMatch never reads the inbox.
4. **Save.** Source *By email*, then *Save student and calculate placement*.
   Expected: a proposed placement for SYN-002 and an explanation line. Say: the proposal is immediate and the basis is stored with it.
5. **Finalise allocations.** Expected: status changes to offers published, reserved count rises, vacant count falls.
6. **Register residence.** On the student's row choose register/check in, give the reason "Synthetic residence confirmed", submit.
   Expected: one residence fee appears; a waitlisted or merely offered student would create none.
7. **Residence fees.** Show the UGX 350,000 demo charge and *Download finance handoff*.
   Say: the handoff is an outbox for a finance system that must approve it; no university account is posted.
8. **Rooms.** Show physical occupancy per room.
9. **Mobile.** Narrow the window or show screenshot 06. Say the desk was checked at 390 pixels.
10. **Scenario register (optional, 90 seconds).** Open `/register`, unlock with the key, *Load example*, *Run allocation*.
    Say: this is the comparative workspace; the audit snapshot is downloadable and every decision names its basis.
11. **Sign out.**

### Recovery steps

| Failure | Do this | Say this |
|---|---|---|
| Page will not load | Show screenshot 01, then restart the server | "The server is local; here is the recorded screen." |
| Key rejected | Re-read the key from `.env`; it is held only in memory | "Keys are held in the browser session, not stored." |
| Placement not proposed | Check the intake is open and stock exists; open a new intake | "This is the empty-inventory state." |
| Fee does not appear | Confirm you registered residence, not just published offers | "A fee follows registration, not an offer." |
| Anything else | Switch to screenshots 03–07 and continue the talk | No apology beyond one sentence |

## 4. Fallback screenshots

All were captured on 8 December 2026 from the submission build on a disposable database with synthetic records (`scripts/capture_demo.py`, `scripts/capture_register.py`).

| File | Shows |
|---|---|
| `demo/screenshots/01-sign-in.png` | Custodian sign-in and hall identity |
| `demo/screenshots/02-desk-empty.png` | Indicators before an intake |
| `demo/screenshots/03-proposed-placement.png` | Application saved, placement proposed |
| `demo/screenshots/04-offers-published.png` | Offers finalised |
| `demo/screenshots/05-residence-fee.png` | Residence registered, fee ledger |
| `demo/screenshots/06-mobile-desk.png` | 390-pixel layout |
| `demo/screenshots/07-scenario-register.png` | Two-hall scenario run and audit snapshot |

## 5. Viva pack

1. **Why is this not a database problem?** A database stores decisions. The project decides which eligible applicant receives a scarce bed, under retention and priority, and must justify the choice. The hard part is the rule and its evidence, not the tables.
2. **What exactly is allocated?** One bed space per student for an academic year, inside a hall, from the set released by finalists and withdrawals plus any bed left empty.
3. **What is house allocation with existing tenants?** A model in which some agents already hold an object and may keep it while new agents compete for what is released (Mandre, 2026).
4. **Why not claim Top Trading Cycles?** With interchangeable beds and retention, an incumbent gains nothing by trading. The mechanism reduces to keeping entitled occupants and filling vacancies in priority order, so trading would be an unsupported claim.
5. **How do you define justified envy?** A waitlisted applicant in the same hall and round sees a strictly lower-tier new applicant receive a first offer for a bed the first applicant was eligible for. Retained beds are outside the contest.
6. **Why was overall coverage flat?** Any rule that fills every usable bed houses the same number. The measured difference was 0.05 points with an interval spanning zero, which is exactly what the design predicted.
7. **Then what changed?** Who was housed. Government-tier coverage rose 48.25 points against arrival order and private-tier coverage fell 25.32 points. The policy is redistributive, not expansionary.
8. **Why does the envy result move with channel adherence?** The comparator changes. When channels always serve arrival order the contrast is 35.52 points; when every channel always serves its highest tier the gap narrows to 7.75.
9. **Which policy does the software implement?** `example-priority-v1`: government, then disability, then private, with a seeded tie rule. MUST's published page says special needs first, then arrival order. Both are labelled hypotheses; only the first was measured.
10. **How are ties broken, and why care?** By SHA-256 of the seed, cycle and student ID. It makes replay exact and removes discretion, but a hash is not a fair lottery; the seed must be chosen openly.
11. **What does an audit event prove?** That an authorised change happened with a reason and before/after states, stored with the decision. It cannot prove the reason was true or that the original input was honest.
12. **How did you check the allocator independently?** A second allocator fills beds from the claimant side, an exhaustive oracle searches every winner set on tiny instances, and a bounded model check compared 10,584 transitions with an independently computed state.
13. **What did coverage not tell you?** Whether the executed lines were asserted correctly. That is why the differential and oracle checks matter; coverage is a gap-finder, not a correctness proof.
14. **What was the defect?** TC-11: an applicant attached to a hall but not claiming a bed could not be stored; the import returned HTTP 422. The schema conflated attachment with a claim. An optional field fixed it.
15. **How did 3,000 applicants finish in under a second?** Sorting dominates, and the run is a single in-process pass over enumerated slots. The 60-second target was met at 0.61–0.69 seconds in the browser, but only on one local worker and SQLite.
16. **What would field data change?** The priority order, overlap rules, accessibility constraints, retention entitlement, release timing, no-show rate and channel shares. Each is an input, not a line of code, except precedence, which needs a policy version.
17. **Why is there no usability score?** Custodians were unavailable, so no one operated the frozen build. A SUS score needs real responses; inventing one would be fraud. The instrument and scoring script are ready.
18. **What is the database status?** Tests and the demo run on SQLite 3.54.1 with a MySQL-compatible schema. MariaDB 13.0.2 is installed, but the socket check failed and no live run was completed; the smoke script is ready.
19. **What are the ethics arrangements?** Minimal-risk protocol, voluntary and anonymous, codes not names, aggregates only, no recordings without consent, raw notes deleted after submission. No clearance was sought and no data was collected, which is stated in the report.
20. **What would you do with two more weeks?** Confirm the rules with both custodians, run the usability session and report its real n, complete the MariaDB check, then shadow one live intake with a parallel register before any pilot.

## 6. Do not claim

- A SUS score, custodian approval or observed task performance.
- That MUST uses the concept-note priority order.
- That the software improves coverage or houses more students.
- That the finance or directory integration is live.
- That MariaDB or a deployed network was tested.
- That the synthetic hall sizes are real.
