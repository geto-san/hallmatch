# Appendix A — Requirement statements

Source: HM-PRD v0, 28 November 2026 (requirements/v0.md). CN denotes the supplied concept note, P denotes PHASES.md and A denotes AGENTS.md. No v1 was issued because no field evidence was collected.

| ID | Requirement |
|---|---|
| FUNC.1 | The system shall import an applicant list for a cycle. Target: each valid synthetic row creates one applicant in that cycle. Source: CN OBJ3. |
| FUNC.2 | The system shall accept room capacity settings for each hall. Target: a change in either hall is reflected in its available bed inventory. Source: CN OBJ3, P Tier 1. |
| FUNC.3 | The system shall preserve a continuing resident's eligible occupied place under the configured retention rule. Target: every entitled occupant retains a single place in the retention fixture. Source: CN OBJ2. |
| FUNC.4 | The system shall enforce room capacity. Target: zero rooms exceed their configured usable beds after a run. Source: CN OBJ2. |
| FUNC.5 | The system shall allocate contestable places by the configured priority order. Target: zero eligible higher-priority applicants bypassed for a lower tier in the same pool before overrides. Source: CN OBJ2, P K4. |
| FUNC.6 | The system shall resolve equal priority reproducibly. Target: same input, rule version and seed give identical placements on repeat. Source: P K3. |
| FUNC.7 | The system shall report the decision basis for each applicant. Target: every synthetic outcome has a status and an explanation. Source: CN OBJ3. |
| FUNC.8 | The system shall require a reason for a manual override. Target: a blank reason leaves assignments unchanged. Source: P K7. |
| FUNC.9 | The system shall log each accepted override. Target: each accepted change has one audit entry showing the previous outcome, new outcome and reason. Source: P Tier 1, K7. |
| FUNC.10 | The system shall record the placement channel. Target: every placement has a channel value; unknown is explicit. Source: P K7. |
| FUNC.11 | The system shall distinguish hall attachment from bed occupancy. Target: an attached applicant without an assignment consumes zero beds. Source: CN §1.1, P K6. |
| FUNC.12 | The system shall offer a forfeited bed to the next eligible waitlisted applicant. Target: in a fixture with a confirmed forfeiture and a nonempty eligible queue, the first eligible applicant receives the new offer. Source: P K6. |
| PERF.1 | The system shall complete an end-to-end stress allocation within the concept target. Target: under 60 seconds for 3,000 synthetic applicants, from submission to audit availability; record hardware and configured capacity. Source: CN OBJ3, P K9. |
| SEC.1 | The system shall restrict manual changes to the configured decision role. Target: an unauthorised role cannot alter a placement. Source: P Tier 3, K7. |
| LEG.1 | The system shall use synthetic applicant records in the demonstration. Target: every demonstration input is labelled SYNTHETIC and contains zero real student records. Source: A R2, R9, R11. |

Open questions for a v1: which eligibility or accessibility constraints distinguish beds; who retains a place and until when; which priority applies when categories overlap; what breaks ties; who may change an outcome; and who may see an explanation. The public MUST guidance adds a competing hypothesis, that applicants with special needs are considered first and the remainder in arrival order (Mbarara University of Science and Technology, no date).

# Appendix B — Executed test register

Build: the SHA-256 manifest in results/custodian/src.sha256. Environment: Python 3.14.10, SQLite 3.54.1, seed 17, bundled synthetic fixture except where a row states a variation. Expected equalled observed in every row below; the full expected/actual strings are in results/p4/REPORT.md. The initial TC-11 run returned HTTP 422 and is preserved in results/p4/baseline.xml; the corrected importer passed.

| Case | Technique and input | Observed |
|---|---|---|
| TC-1 | Equivalence classes. Import the sample, then repeat the last row. | 7 unique decisions; duplicate rejected with HTTP 422. |
| TC-2 | Boundary. Ladies' rooms set to 0, 1 and 2, two beds each. | Offered counts 0, 2 and 3. |
| TC-3 | Protected claim. Override the retained applicant in G001-01. | Rejected with HTTP 422 and the retained bed named. |
| TC-4 | Boundary. Withhold G001-02 with all other example slots usable. | Three claimed beds; zero duplicate claims. |
| TC-5 | Priority classes. Three vacancies; one applicant matches two tiers. | Government tier ordered before disability; private waitlisted. |
| TC-6 | Metamorphic. Set all categories to private and reverse the row order at seed 17. | Identical register of 7 rows. |
| TC-7 | Outcome classes. Clear the categories of one applicant and read the persisted audit. | 7 explained: 1 review, 1 retained, 3 offered, 2 waitlisted. |
| TC-8 | Invalid class. Submit a whitespace-only override reason. | Rejected with HTTP 422; assignments unchanged. |
| TC-9 | State transition. Replace an offered applicant, then retry the stale revision. | One accepted change; retry returned HTTP 409; before/after states recorded. |
| TC-10 | Provenance classes. Read the channel of four placements. | Custodian, guild and explicit unknown all present. |
| TC-11 | Attachment without a claim. Import an attached applicant. | HTTP 200; attachment kept; waitlisted; no bed. |
| TC-12 | Forfeiture. Confirm a forfeiture with two waitlisted applicants. | Forfeited bed reassigned to the first eligible waiter; source marked forfeited. |
| TC-13 | Browser stress. Three submissions of 3,000 applicants, seeds 41–43. | 0.6684, 0.6061 and 0.6913 s; all registers valid. |
| TC-14 | Role classes. Authenticated reviewer reads a run and requests a change. | Read allowed; change denied with HTTP 403. |
| TC-15 | Input classes. Inspect the demo list and submit an invalid provenance label. | SYNTHETIC label present; invalid label rejected with HTTP 422. |

The automated suite also contains property-based and differential checks that extend beyond these fifteen cases: a second allocator that fills beds from the claimant side, an exhaustive winner-set oracle on tiny instances, and invariants for capacity, retention, uniqueness and priority.

# Appendix C — Registered evaluation protocol

Full text: results/PROTOCOL.md; pre-run hashes in results/p4/protocol-registration.txt and results/p5/registration.txt.

**Phase 4.** Question: does the example prototype produce a complete decision register for 3,000 synthetic applicants in under 60 seconds? Conditions: one loopback Uvicorn worker, a fresh SQLite database per invocation, one headless browser, the actual CSV import and run controls. Exactly three measured submissions at 30 and 3,000 applicants, paired order, seeds 41–43, no warm-up discarded. Timing starts before the run control and stops when the register, audit JSON and paint are available; the saved run is verified separately. Failures are preserved. Workloads are stress tests and carry no estimate of MUST demand.

**Phase 5.** Population: all outcomes SYNTHETIC. Capacity read from config/halls.yaml; central, low and high scenarios scale the student-supplied estimates by 1.0 and 0.8/1.2. Twenty paired replications, seeds 501–520, three linked admission years, four methods: HallMatch, arrival order (B1), rotating channel queues (B2, with adherence 0.50 and sensitivity arms 0 and 1) and a within-tier lottery (B3). Common applicant draws per seed and year; 10 per cent no-show; one backfill wave. Primary measures: justified-envy rate, government-tier coverage, and equality of the strict-tier envy rate with B3. Inference: paired seed differences, pooled within replication, 95 per cent two-sided Student t interval with 19 degrees of freedom. A separate stress scenario uses 2,000, 3,000 and 4,000 new applicants in successive cycles.

# Appendix D — Evidence register

Every row is SYNTHETIC unless marked FIELD or DOCUMENT. No FIELD data was collected.

[[EVIDENCE]]

# Appendix E — Crosswalk to the six assessed tasks

| Task | Weight | Where addressed | Evidence |
|---|---:|---|---|
| 1. Project description | 20% | Chapter 1; Tables 1–2 | E-1, E-2 |
| 2. Requirements specification | 20% | Chapter 2; Appendix A | E-2, E-3 |
| 3. Design | 20% | Chapter 3; Figures 3–4 | E-4 |
| 4. Implementation | 20% | Chapter 4; Figures 5–7 | E-10, E-11, E-12 |
| 5. Testing | 10% | Chapter 5; Tables 3–4; Appendix B | E-5 to E-8 |
| 6. Evaluation and conclusion | 10% | Chapter 6; Tables 5, Figure 8; Appendices C–D | E-9, E-13 |
