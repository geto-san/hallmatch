# HallMatch · Task 1 working plan

28 November 2026 · D2. Use this plan to guide the work. At report assembly, compare the planned milestones with the dated artefacts actually delivered.

## Problem statement

| Step | Working statement |
|---|---|
| Ideal | A hall official should be able to explain which beds are available this cycle, who is entitled to keep a place and how the remaining applicants were considered. |
| Reality | The concept note distinguishes hall attachment from physical occupancy. It proposes retention and priority rules. The student's account suggests that several channels arrange beds. Evidence from both halls is still needed to establish how requests actually reach a decision. |
| Consequence | If two channels use different vacancy lists, two applicants could be offered the same place. If a released bed goes to a lower-priority applicant, a reviewer needs the eligibility and decision record to judge the choice. These are risks to investigate. |
| Gap | We lack a field-checked account linking annual releases, eligibility, ties, expiry of offers and discretionary changes to decisions an applicant can understand. |
| Hook | The point at which a bed becomes available gives us a concrete decision to investigate. We can then replay that decision with synthetic applicants and inspect who receives a place under each rule. |
| Objective | Specify, prototype and evaluate an auditable way to allocate available bed spaces in the two halls while respecting confirmed eligibility, capacity and retention rules. |

## Objectives and scope

1. Describe the annual cycle from attachment to occupancy and release. Seek historical aggregates and record their coverage (OBJ1).
2. Specify a priority rule, a reproducible tie rule and conditions for retaining or releasing a bed. Check each proposed guarantee against examples and independent checks (OBJ2).
3. Demonstrate applicant upload, capacity configuration, allocation, audit and a reasoned manual override in a local prototype (OBJ3).
4. Compare allocations over at least three synthetic cycles and time the stated stress workload. Record scale, variation and assumptions before drawing conclusions (OBJ4).
5. Evaluate usability with the people actually available, record which intended users took part, and prepare the report, demo and handover (OBJ5).

The core deliverables are the five prototype flows, requirements, diagrams, executed tests, evaluation and assessed report and presentation. The verified engine and baseline comparisons are the next priority. Roles, live database integration, formal proofs and release preparation depend on time and clearance as set out in PHASES.md. Exclusions include live placement decisions, identifiable student records and expansion beyond the two halls. Public distribution requires CITT clearance. Access to eligible participants, annual records, the two-week timetable and the 3,000-word body budget constrain the evidence we can present. Any reduction in an objective stays open for approval in DEVIATIONS.md.

## Development approach

A sequential requirements–design–build plan would give a stable specification if hall rules were already documented. It would postpone the first executable check while fieldwork was still under way. A single rapid mock-up could quickly expose confusing screens, but would leave little evidence about allocation correctness. Two short iterations allow the student to gather accounts while the builder exercises the core flow on labelled synthetic cases. Each ends with something that can be inspected.

Iteration 1 (D2–D4, after the relevant gate) aims to take a tiny synthetic upload through allocation to an audit output. Iteration 2 (D5–D8) uses emerging requirements to refine capacity, overrides and verification. Freeze features on D8 and record defects separately. Document review and kit preparation are complete. Both iterations are planned. Record actual dates, changes and checks at their gates before describing the method in the report.

## Calendar, resources and handoffs

The [Gantt chart](diagrams/project-gantt.svg) shows planned dates, including weekends. The [work breakdown](diagrams/project-wbs.svg) groups deliverables. Parallel bars show the project timetable. The builder works on one authorised phase at a time. Time for the D4 milestone narrows if a prerequisite gate slips.

| Window (2026) | Owner and resources | Handoff or decision |
|---|---|---|
| D0–D2, 26–28 Nov | Builder with student review, course materials, concept note | Intake completed D1. Phase 1 authorised and kit prepared D2. |
| D3–D7, 29 Nov–3 Dec | Student, printed kit, sealed return box, two halls | Return anonymised accounts and permitted aggregate figures as available. Builder revises requirements and design using the supplied evidence. |
| D2–D4, 28–30 Nov | Builder, Python and SQLite, synthetic fixtures | Dependency is an approved design sufficient for the first flow. If the flow fails end to end by D4, raise the agreed web-layer fallback for decision. |
| D5–D8, 1–4 Dec | Builder and student reviewer, prototype and test tools | Core flows first, then engine cross-checks. Freeze on D8. |
| D6–D10, 2–6 Dec | Builder, test results and preregistered simulation protocol. Student, printed SUS forms on D9 | Record functional and performance evidence. Run comparisons after protocol. Student returns anonymous scores from frozen prototype. |
| D10–D12, 6–8 Dec | Builder prepares evidence; student reviews and submits | Finish report, demo, talk and final QA by D12. Internal submission Tuesday 8 Dec via LMS and backup email. |
| D13, Wed 9 Dec | Student | Official cutoff before 18:00 Uganda time. No buffer day. |

If the D12 submission is threatened, cut remaining release preparation first, then additional proof work, then deeper role-based access, then the live MySQL run. Keep SQLite, the MySQL-compatible schema, Tier 1, Tier 2 findings, the usability session and the demo and talk kit. Record any actual demotion in DEVIATIONS.md.

## Why these field methods

Use semi-structured interviews to follow one vacancy through staff, leadership and resident accounts. A short anonymous paper survey lets residents describe their experience without speaking in front of an official. Observation can check the sequence of steps, while dated aggregate records can check recalled quantities. Record conflicts by source and hall. The student lives in Gents' hall. Invite Ladies' hall participants independently and check each hall's account before combining findings. The purposive sample can identify differences for follow-up. It cannot estimate campus prevalence. Formal ethics clearance has not been sought.

**Sources.** The supplied concept note §§1.3–1.4 gives the objectives. Lecture Two pp. 7–16 specifies the T1 and T2 deliverables. CITT's *Problem Statement* and Lingard's supplied 2015 problem/gap/hook article guide the problem statement. The PRD teaching material guides the requirements format. Source status is recorded in 00_reconciliation.md.

## Reviewer pass and viva

| Weak point | Action taken or open limit |
|---|---|
| A question that states the proposed priority order could bias the answers. | Each guide elicits the actual sequence first, then probes ties and overlapping categories. The aggregate sheet contains no suggested values. |
| A hall leader may recall the same source as the custodian. | Record provenance and seek the underlying dated aggregate. Two accounts based on one register count as one documentary source. |
| The build and fieldwork windows overlap. | Separate provisional document requirements from field revisions. Keep the D4 and D8 checkpoints visible and report any slippage at the gate. |

1. **Why follow a vacancy?** Its release identifies the point at which applicants can compete and the records needed to explain the outcome.
2. **Why two iterations?** A thin end-to-end run tests integration early. The next iteration can incorporate field evidence and test edge cases before the freeze.
3. **How will you handle conflicting counts?** Keep the original units, period, source and precision. Check whether one source counts attached students or unavailable rooms. Retain unresolved differences.
4. **Why invite residents as well as officials?** Staff can explain intended steps. Residents can say which steps and reasons were visible to applicants. Neither account alone establishes the full process.
5. **What can the survey establish?** It can describe the experiences reported by respondents and suggest questions for follow-up. Recruitment across two halls does not make it a representative sample.
