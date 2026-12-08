# HallMatch intake decision record

Friday 27 November 2026 (D1). The intake question is who may receive a bed when a place opens. A hall attachment alone gives us no evidence of occupancy. The concept note describes residents keeping beds across years and several groups competing for vacancies. Before anyone can audit a decision, we need to know which beds were available, who qualified for each, and which rule decided between eligible applicants. Whether staff use the proposed priority order in either hall remains a field question.

## What the allocator would need to decide

| Issue | Paper analysis and evidence still needed |
|---|---|
| K1 — Trading | Suppose each continuing resident can keep their bed and regards all eligible beds as equivalent. No resident strictly gains by swapping. If indifference is resolved by keeping one's bed, retain incumbents and allocate vacancies in priority order. Other tie rules can still create cycles among indifferent residents. Ask about transfers, preferred rooms and accessible beds before choosing a model. |
| K2 — Packing | With one bed per person and all beds in a hall suitable for each eligible applicant, take the next empty bed in any room. Enumerating slots and filling them takes linear time in slots plus applicants once applicants are ordered. Group requests that must stay together or compatibility constraints change feasibility. Establish which constraints exist before making a complexity claim. |
| K3 — Coverage | For fixed eligible demand and vacancies within one interchangeable pool, every rule filling all possible places houses the same number. Compare the share housed within each priority class, utilisation, no-show waste, justified envy, repeatability of ties and overrides. Predefine denominators and treatment of empty groups in P5. |
| K4 — Envy | Count a possible violation when an unplaced applicant was eligible and available for a contestable bed awarded to someone of strictly lower priority. Compare within the same hall, eligibility pool and allocation round. Exclude valid retained places. Record overrides separately so the final decision can also be audited. |
| K5 — Comparators | B1 uses arrival order. B2 represents the reported custodian, guild and Dean channels, with channel shares and adherence to priority as unknown parameters. B3 draws a lottery within priority tiers. Seek independent accounts in both halls. Only describe B2 outcomes as sensitivity to assumptions. |
| K6 — Annual cycle | Record attachment, assignment, occupancy and release separately. Confirm a continuing occupant's entitlement and programme-specific expected exit, then identify genuine vacancies. Track offered places, deadline, acceptance or forfeiture, and the next eligible waitlisted applicant. Ask who sets deadlines and handles appeals. |
| K7 — Decisions | A placement needs its originating channel. A manual change needs a reason and a record of the previous and resulting assignment. Confirm who may authorise the change and who may see the audit record. |
| K8 — Cover and sources | Use the private title block. Confirm its lecturer entry before submission. The supplied concept PDF ends at section 1.9 without a reference list. Obtain identifiable sources before using its literature claims. |
| K9 — Scale | Use local stock and annual released or already empty places to model available beds. Ask separately for university intake, actual hall applications, first-years placed, finalists releasing beds and no-shows by hall and year. Preserve missing counts in the private configuration. Reserve 2,000–4,000 applicants for synthetic stress scenarios, with the 3,000-applicant, under-60-second target timed end to end. Record the parameters of each run. |

## Objective and research-question triage

The concept note §§1.3–1.4 supplies the objectives and questions. Tiers below follow PHASES.md. A proposed substitution requires the student's decision in DEVIATIONS.md.

| Objective | Evidence to pursue and tier | Question addressed |
|---|---|---|
| OBJ1 — Specify the annual problem | Tier 1 formal model and source-linked requirements. Request three years of aggregate intake and capacity from the Dean. Record any missing years and the resulting limit on validation. | RQ1, representation of entitlement, capacity and priority |
| OBJ2 — Design and justify the allocation rule | Tier 1 feasible retention and vacancy assignment. Tier 2 independent implementations, tiny-instance oracle and property checks. Tier 3 formal arguments under explicit assumptions. Check stability only after defining preferences and eligibility. | RQ2, justified envy, feasibility and packing cost |
| OBJ3 — Build decision support | Tier 1 upload, capacity, run, audit and reasoned override flows. Tier 2 synthetic scenarios varying intake and a timed end-to-end run. Tier 3 API, database integration and roles. | RQ4, operational runtime |
| OBJ4 — Compare mechanisms over at least three cycles | Tier 2 protocol, repeatable synthetic cycles, three baselines and uncertainty estimates. Record both total and per-class outcomes even if differences vanish. | RQ3, coverage and priority compliance |
| OBJ5 — Assess usability and hand over | Tier 1 report, demo and handover evidence. Tier 3 task-based SUS session and conditional release preparation. Record actual participant roles, SUS scores and separate feedback on auditability. The note's 68/100 is a reference target. A small resident sample cannot establish staff acceptance. | RQ5, perceived usability, trust and auditability |

## Course deliverables and planned body words

| Lecture Two task | Evidence to assemble before writing | Words |
|---|---|---:|
| T1 Description | Problem, aims, scope, method comparison and choice, actual work plan, Gantt and WBS | 550 |
| T2 Requirements | Document and field sources, rationale for elicitation, traceable functional and non-functional requirements | 450 |
| T3 Design | Use Case and Class diagrams linked to requirements, with one allocation decision traced through both | 350 |
| T4 Implementation | Clickable core flow and audit output from a reproducible example | 450 |
| T5 Testing | Executed functional and performance cases, boundaries, branches, measured quality metrics | 550 |
| T6 Evaluation | Comparison of tools and methods, observed outcomes, limitations, lessons and recommendations | 650 |
| Total body prose | Figures, tables, references and appendices separate | 3,000 |

## Source decisions

The concept note is VERIFIED as the supplied project proposal. Its descriptions of hall practice still require field evidence. Lecture Two pp. 7–24 sets the report limit and six tasks. Lecture One identifies black-box and white-box testing, debugging and software metrics. Both are VERIFIED-STUDENT-SUPPLIED teaching material. The CITT PRD and problem-statement materials guide T2 and T1 respectively. The scientific-writing slides guide outlining and editing. These are also VERIFIED-STUDENT-SUPPLIED teaching material. Lingard (2015), *Joining a conversation: the problem/gap/hook heuristic*, is VERIFIED against the supplied article (DOI 10.1007/s40037-015-0211-y). The supplied Harvard CSL is a formatting resource.

TO-VERIFY before citation: the note's Gale and Shapley, Irving, Diebold et al., Abdulkadiroğlu and Sönmez (1999 and 2003), Abdulkadiroğlu et al. (2017), Karakaya et al., Hosseini et al., Alfred and Yu, Bristi et al., and the Skiena and Cormen texts. The Makerere 2023/2024 and Guardian 2025 figures need exact publications and denominators. The unnamed 2024 and 2025 studies, Chang via a 2021 review and the unnamed 2022 group-placement article need identifiable originals. Drop unresolved citations. The other supplied workshop, enterprise and visualisation materials offer background only.

## Ownership and reviewer pass

The builder can prepare instruments, model rules, generate labelled synthetic cases and document reproducible work after the relevant gates. The student obtains permission, gathers anonymous accounts and aggregate counts, confirms policy and runs sessions. The builder analyses only the evidence supplied. Formal ethics clearance has not been sought.

| Weak point | Response at intake |
|---|---|
| A Gents' resident's account could be mistaken for policy across both halls. | Keep the configuration private and provisional. Seek independent Ladies' custodian, GRC and resident accounts, recording conflicting evidence. |
| A mathematically feasible bed may be unusable for a particular person. | Made interchangeability conditional in K1–K4. Check accessibility and transfer rules before testing fairness. |
| Simulations and a resident SUS session cannot by themselves validate historical policy or staff usability. | Separate the original validation targets from what the student can obtain. Flag substitutions for approval and limit any conclusions to the actual data and participants. |

## Five viva questions

1. **Why distinguish attachment from occupancy?** A student can belong to a hall without occupying a bed. Counting attachments as assignments would hide vacancies.
2. **When would trading help?** A resident who prefers another suitable room may gain from a swap. With interchangeable places and retention, nobody strictly benefits from moving.
3. **How can two rules fill every bed and differ in fairness?** They can select different people for the same vacancies. Comparing the eligible applicants passed over reveals priority violations.
4. **Why measure annual vacancies?** Each retained bed is already committed. Opening stock, departures and returns determine the places available to new applicants.
5. **What could a fast stress run establish?** It could show the elapsed time for a stated workload and machine. Estimating demand requires actual applications from the halls.
