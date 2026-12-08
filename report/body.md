# 1. Project description

## 1.1 The problem

A hall bed is a fixed, indivisible place that must be given to one student for a whole academic year. At Mbarara University of Science and Technology (MUST) the university reports four residences holding about 500 undergraduates across both campuses, two of them at Kihumuro (Mbarara University of Science and Technology, no date). The joining instructions confirm separate Gents' and Ladies' provision under the Dean of Students (Mbarara University of Science and Technology, 2024). The supplied concept note describes the Kihumuro halls as Gents' flats with two beds per room and Ladies' flats with four (Mandre, 2026). Students are attached to a hall administratively, but attachment does not guarantee a bed. Each year only places released by departing finalists and withdrawals can be offered.

Two accounts of the priority rule compete. The concept note states that government-sponsored students are considered first, then students with disabilities, then privately sponsored applicants, and that privately sponsored places are chosen ad hoc (Mandre, 2026). MUST's published housing guidance gives priority to students with special needs and considers the remaining applicants in arrival order (Mbarara University of Science and Technology, no date). Neither account says how a tie is broken, who may change an outcome, or what record an applicant can inspect. The student lives in the Gents' hall, so his experience can suggest questions but cannot settle the Ladies' hall account.

The consequence is an audit problem rather than a shortage problem. If a custodian, the guild and the Dean's office each arrange beds, two channels can promise the same place, and a released bed can pass to a lower-priority applicant with no record of why. The gap is a codified, repeatable and auditable link between the beds that became free, the applicants who were eligible, the rule that ordered them and the decision issued. A released bed is therefore the unit of study: a real decision that can be replayed with synthetic applicants.

The aim was to specify, build and evaluate decision support for allocating released bed spaces in the two Kihumuro halls, while preserving continuing residents and recording every change. Five objectives followed: specify the annual problem; design and justify an allocation rule with reproducible ties; implement the decision-support flows; compare mechanisms over at least three cycles; and assess usability and prepare handover.

## 1.2 Scope, constraints and method

The scope covers the two Kihumuro halls and one annual cycle repeated across years. In scope are applicant entry, capacity configuration, automatic allocation, a reasoned override, an audit record, residence registration and a synthetic finance handoff. Out of scope are live placement decisions, identifiable student records, deployment to a university server and a public release. A national health or education dataset would not represent a single hall's released beds, so no external dataset was substituted for the missing hall register. Public MUST documents supply institutional context only.

Field access to custodians did not materialise, no historical register was supplied and no ethics clearance was sought. With a 3,000-word body and two weeks, claims are limited to the software and to synthetic populations, and the report says so wherever a result appears.

The method was two timeboxed iterations with evidence recorded at each gate. Iteration one took a synthetic applicant list through upload, allocation and an audit register. Iteration two added residence registration, a directory lookup and a finance handoff on synthetic data, after the student authorised a custodian-facing revision. Document analysis supplied the requirements baseline; the prepared interview, survey and observation instruments were not administered. A preregistered simulation compared allocation rules, and the problem statement follows the problem/gap/hook structure (Lingard, 2015). Table 1 compares the plan with what happened, and Figures 1 and 2 show the planned calendar and work breakdown.

[[TABLE:1]]
[[FIGURE:1]]
[[FIGURE:2]]

The plan assumed fieldwork between D3 and D9; it did not occur, so requirements version 1 and the usability session were not produced. The build, tests and evaluation were completed and are reproducible from the repository.

# 2. Requirements

## 2.1 Elicitation

Document analysis was the only elicitation method with a result to report. Sources were the concept note, the CITT product-requirement teaching material, the two SWE 4106 lectures, the project constraints and, from 7 December, public MUST and Makerere University housing pages (Mbarara University of Science and Technology, no date; Makerere University, no date). Documentary analysis counts as elicitation, but it yields no interviews, no observed task performance and no usability scores. The custodian questionnaire, resident survey and observation log remain unused instruments in the repository.

Positionality shaped the reading. As a Gents' resident the student knows one hall's routines and may take its channels for granted, so the Ladies' hall was treated as a separate account to be sought rather than inferred. Ethics followed a minimal-risk protocol: voluntary and anonymous participation, participant codes, aggregate counts only and no recordings without consent. No clearance was obtained and no participant data exists, so the protocol is reported as prepared, not executed.

## 2.2 Specification

The baseline is HM-PRD v0 of 28 November 2026. It states twelve functional requirements, one performance requirement, one security requirement and one legal constraint, each with a measurable target, a document source and a planned verification case. Table 2 summarises them; the full wording is in Appendix A. The design uses 'shall' statements, one idea per row and a traceable identifier, following the product-requirement format in the course material (Mbarara University of Science and Technology, 2026).

[[TABLE:2]]

Two non-functional targets carried the design. The performance target requires an end-to-end stress allocation for 3,000 synthetic applicants in under 60 seconds, measured from submission to an available audit register (PERF.1). The security target restricts manual changes to a configured decision role (SEC.1). A privacy constraint requires every demonstration record to be labelled synthetic (LEG.1).

## 2.3 What the evidence changed

Public housing guidance added a second policy hypothesis rather than a requirement: MUST's published order differs from the concept note's, and the software implements only the latter as `example-priority-v1`. The published rule is now a separate hypothesis for field confirmation, not a silent change to the product. No v1 was issued: without field evidence it would restate v0. The open questions are recorded: which beds are unsuitable for which applicants, who certifies a retained place, what event starts the arrival clock and who may override.

# 3. Design

The design separates a pure allocation engine from storage and HTTP, so the rule can be tested without a browser. Figure 3 shows the use cases: import applicants, configure usable beds, run allocation, inspect decisions, apply a reasoned override, register residence and hand over a charge. Figure 4 shows the classes. A Hall contains Rooms, each Room contains Beds. A Student holds an optional attachment, an Application holds the stated categories and channel, and a Run freezes the inventory, policy version and tie seed. Each Decision records a status, a bed or null, a basis and an ordered AuditEvent list; a Charge is created only when residence is registered.

[[FIGURE:3]]
[[FIGURE:4]]

The formal model defines the annual cycle in six steps: reconcile inventory, carry eligible occupancy forward, form the queue, break ties and offer, close or reopen an offer, then review and close the cycle. Priority applies to contestable beds only. With interchangeable beds inside a hall, admitting occupants who keep their place gives them no reason to trade, so the mechanism reduces to retention plus a priority-ordered fill of vacancies. That is why the prototype claims auditability and feasibility, not sophisticated exchange. The design is informed by published accounts of large-scale assignment systems (Budish et al., 2017) and the lesson from roommate allocation that domain constraints dominate the model (Fidan and Erdem, 2021), while existing hostel systems manage records and room choice rather than priority and retention (Odili and Obiunu, 2022; Downing College JCR, 2018).

One decision can be traced through both diagrams. In the bundled fixture three applicants compete for one usable Gents' bed. SYN-005 matches government and disability categories, and SYN-006 records disability. The Application objects enter the queue; the policy takes the first matching tier, so SYN-005 is ordered as government and receives the bed, while SYN-006 is waitlisted. The Decision rows and their basis strings are what the custodian sees, and the same rows are the audit record. Requiring the first matching tier is a design choice for overlapping categories, and field evidence could reverse it.

Three design decisions carry most of the value. The engine is a pure function of a frozen scenario, so a replay cannot depend on wall-clock time or a database row changing underneath it. The audit event is stored with the decision it changes, not in a separate log that can drift. And a revision must carry the revision number the operator was shown, so two custodians cannot act on the same stale offer.

# 4. Implementation

The prototype is a FastAPI application serving server-rendered HTML and a small JavaScript desk, backed by SQLAlchemy with a MySQL-compatible schema and a pure-Python engine. Three entry points share one engine: the custodian desk, a scenario register for comparative runs, and a JSON command line. Figure 7 shows that register after a two-hall run. The custodian signs in with an operator key held in browser memory. A new intake records the cycle, tie seed and usable inventory; recording an application calculates a proposed placement immediately.

The flows were built around the custodian's real sequence. A request arrives in person or by email, the custodian transcribes the synthetic identifier, optionally looks up sponsorship and access needs from a read-only directory view, and saves the record. Finalising allocations publishes offers. Confirming that a student has moved in creates one residence-fee entry in the same database transaction as the registration, so an offer or a waitlisted applicant produces no charge. A forfeited place is offered to the next eligible waiter only after the custodian confirms it and gives a reason. Figure 5 shows the desk after a placement was proposed, and Figure 6 shows the mobile layout.

[[FIGURE:5]]
[[FIGURE:6]]

The institutional boundary is explicit: the directory is a local CSV or a staging view that accepts only synthetic identifiers, and the finance handoff is an outbox exported on demand, so no university account is posted. The UGX 350,000 amount and the one-charge-per-stay assumption are student-supplied and await finance confirmation. Each hall runs its own desk and intake calendar, so a custodian sees only the assigned hall, while the scenario register still evaluates both halls together. Hall isolation is enforced by the operational API rather than by hiding controls, and a migration test checks that publishing in one hall leaves the other intake open.

[[FIGURE:7]]

# 5. Testing

Testing combined black-box cases, white-box measurement and property-based checks. Fifteen documented cases cover the twelve functional requirements and the performance, security and privacy targets (Table 3; Appendix B holds the full register). Cases were chosen by equivalence class and boundary value, using the black-box and white-box techniques taught in Lecture One (Mbarara University of Science and Technology, 2026): zero, one and two rooms; a duplicate row; a retained bed that cannot be overridden; a blank override reason; and a stale revision. One defect was found and fixed: the importer could not preserve an administrative attachment that did not claim a bed, so TC-11 first returned HTTP 422. An optional field fixed it and the case passed on the corrected build.

[[TABLE:3]]

The automated suite passed 39 tests on the submission build, with two third-party deprecation warnings. The suite includes a second, bed-first allocator that checks the production result from the opposite direction, and an exhaustive oracle that enumerates every feasible winner set on tiny instances; the earlier verification run, then 33 cases, recorded 80 property comparisons and 50 oracle comparisons. A bounded model check enumerated 5,888 three-person scenarios and checked 10,584 permitted transitions against an independently computed expected state. That matters because the production checker shares helpers with the allocator, so a shared mistake could pass both.

[[TABLE:4]]

White-box measurement gave 95.2 per cent statement coverage (279 of 293 statements) and 90.9 per cent branch coverage (80 of 88 branches) for production Python. The highest cyclomatic complexity is 22 in the allocation checker, which carries most of the validation branches; it is a known maintenance cost rather than a correctness failure. Linting with ruff passed on the tested build; in the archived copy the only findings are file-mode artefacts, where executable bits were lost in transit, not code defects.

The performance case met its target by a wide margin. Three browser submissions of 3,000 synthetic applicants each produced a complete register in 0.6684, 0.6061 and 0.6913 seconds, against a 60-second target, timing submission through rendering and then verifying the saved audit separately. The workload is a stress test, not MUST demand, and the timing covers one local worker and SQLite, not a network.

# 6. Evaluation and conclusion

## 6.1 Tools and techniques

The most valuable technique was independent checking. Hypothesis generated cases that a hand-written table would miss, and the bed-first allocator and the exhaustive oracle turned "the tests pass" into "two different computations agree". Coverage.py then showed what had not executed, and the bounded model check covered state transitions that example tests cannot. Static analysis was cheap but caught only style defects. The cost was time: the oracle and second allocator match the engine's size.

## 6.2 Comparative findings

The comparative evaluation used 20 paired replications of three linked admission years under four scenarios, all synthetic, with the rules registered before the run. Table 5 and Figure 8 give the central contrasts.

[[FIGURE:8]]
[[TABLE:5]]

H1 predicted less justified envy, and it fell by 34.84 percentage points against arrival order and 22.84 against rotating channel queues. H2 predicted higher government-tier coverage, which rose by 48.25 and 21.68 points respectively. H3 predicted that the within-tier lottery alone would not change strict-tier envy, and both mechanisms recorded zero.

The decisive result did not move. Overall coverage was 41.64 per cent against 41.59 per cent, a difference of 0.05 points with an interval spanning zero. Any rule that fills every usable bed houses the same number, so the headline hides redistribution: private-tier coverage fell by 25.32 points. HallMatch changes who is housed, not how many, at a measurable cost to the lowest tier. Sensitivity runs show the size of the envy reduction depends on how strongly the competing channels follow priority: 35.52 points when channels always serve arrival order, 7.75 points when every channel always serves its highest tier. The intervals describe seed variation under the assumptions, not MUST's real rules.

## 6.3 Lessons

Three lessons stand out. First, the boundary between attachment and occupancy is easy to state and easy to break: a real defect appeared at exactly that point, and only an explicit case found it. Second, preregistration protected the conclusion. Because the coverage hypothesis was registered as a possible null, the report can present a near-zero overall effect as a finding instead of forcing a story onto it. Third, a working prototype is not evidence of institutional fit. The two policy accounts differ, the crucial inputs are unverified and no custodian has yet used the desk, so the strongest honest claim is that the mechanism behaves as specified on stated assumptions.

The challenges were mostly not algorithmic. Access to custodians did not happen, so the field half of the project stalled while the software half advanced. The checkout also lost its documented environment: the virtual environment held no packages and the browser harness expects a Chrome binary that is absent here, so the suite was rebuilt from the pinned requirements and the browser evidence comes from earlier recorded runs. Rebuilding it showed how easily a 'passed' claim becomes unreproducible, so the record now names the command, build and date for every run.

## 6.4 Recommendations

Before any placement is real, the custodian and a Ladies' hall counterpart should confirm the priority order, overlap handling, access requirements, retention entitlement and override authority. A small usability session on the frozen build should report the System Usability Scale with its actual sample size, and the MariaDB check should run once on a disposable database. One live intake should then be shadowed: the custodian decides, HallMatch records a parallel register, and the two are compared.

## 6.5 Limitations

The evaluation is synthetic: it shows the mechanism does what the model says under stated assumptions, not MUST's demand, no-show rate or rules. No custodian or resident was observed, so usability, trust and auditability for staff are untested. No historical aggregate was obtained, so OBJ1 validation is partial. Live MariaDB behaviour, network latency and concurrent operators were not exercised. The simulation assumes interchangeable beds within a hall, a single backfill wave and category draws that may not reflect the applicant pool. Formal ethics clearance was not sought and no field data was collected.

## 6.6 Conclusion

HallMatch delivers a tested, reproducible prototype that turns a released bed into an explained, recordable decision, and a comparative result that separates its fairness effect from its coverage effect. The project met its software objectives and did not meet its field objectives. The software is ready for a supervised pilot; the claims are not ready for institutional use. The next step is evidence from the two halls, not more features.

# References

[[REFERENCES]]

# Appendices

Appendix A holds the full requirement statements, Appendix B the executed test register, Appendix C the registered protocol, Appendix D the evidence register and Appendix E the crosswalk to the six assessed tasks.

[[APPENDICES]]
