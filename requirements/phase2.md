# HallMatch product requirements · Phase 2 working record

| Document control | Entry |
|---|---|
| Document and date | HM-PRD, 28 November 2026 |
| Owner and preparation | Student project owner, drafted with Codex |
| Review | Phase 2 authorised. Stakeholder review pending fieldwork. |
| Current specification | The [v0 requirements table](v0.md) is the normative document baseline. It contains the requirement, acceptance target, source and planned verification case for each row. |
| Intended use | A hall allocation operator prepares a cycle. A reviewer inspects recommendations and a designated authoriser records justified changes. The people who may act in these roles remain to be confirmed. |

## Elicitation record

Document analysis is the method used so far. The supplied concept note identifies the intended users, annual decisions and evaluation questions. Lecture Two (pp. 15–18) establishes the requirements and design deliverables. The CITT PRD teaching material specifies measurable targets, document control and traceability. AGENTS.md and PHASES.md supply the project privacy and scope constraints. Reviewing those sources gave each v0 requirement an identifiable basis before field collection. The sources are VERIFIED as supplied documents; institutional practice remains unverified.

The student lives in the Gents' hall. Familiarity with the local process can help identify terms but can also lead the interviewer to take one channel or hall's rules for granted. Seek separate accounts from the Ladies' hall and ask about open steps before prompting about priorities. The prepared interviews can trace exceptions, the anonymous survey can show which explanations reached residents, and an observation can distinguish an enacted step from a described one. Dated aggregate figures can qualify estimates. Record which methods actually occur, who participated in aggregate, any limitations and contradictions. Formal ethics clearance has not been sought.

## Trace from requirement to design and planned check

| ID | Use case | Design element or decision | Planned verification |
|---|---|---|---|
| FUNC.1 | Import applicant list | Cycle, Student and Application; identity within cycle | TC-1 |
| FUNC.2 | Configure usable beds and cycle rules | Hall, Room, Bed and the run's inventory snapshot | TC-2 |
| FUNC.3 | Run allocation | Prior confirmed Decision and retention in PolicyVersion | TC-3 |
| FUNC.4 | Run allocation | Distinct Bed per active claim in the run | TC-4 |
| FUNC.5 | Run allocation | PolicyVersion and eligible contestable pool | TC-5 |
| FUNC.6 | Run allocation | AllocationRun seed and stable tie order | TC-6 |
| FUNC.7 | Inspect outcomes and reasons | Decision status, basis and AuditEvent history | TC-7 |
| FUNC.8 | Apply reasoned override | Mandatory AuditEvent reason | TC-8 |
| FUNC.9 | Record change in audit history | Ordered AuditEvent per affected Decision | TC-9 |
| FUNC.10 | Inspect outcomes and reasons | Application channel and actual placement channel on Decision | TC-10 |
| FUNC.11 | Run allocation | Student attachment and optional bed on Decision | TC-11 |
| FUNC.12 | Resolve expired offers and backfill | Offer deadline, valid release event, eligible waitlist and next round | TC-12 |
| PERF.1 | Run allocation through inspect outcomes | Time from submission to audit availability on the specified synthetic workload | TC-13 |
| SEC.1 | Apply reasoned override | Authoriser role at the application boundary (Tier 3) | TC-14 |
| LEG.1 | Import applicant list | Synthetic demonstration inputs and their provenance | TC-15 |

## Revision history and field decisions

| Version | Date | Change | Basis and approval state |
|---|---|---|---|
| v0 | 28 Nov 2026 | Established FUNC.1–12, PERF.1, SEC.1 and LEG.1. | Document baseline from P1, all acceptance tests planned. |
| Working record for v0 | 28 Nov 2026 | Linked baseline IDs to both diagrams and the allocation model. | Phase 2 document review. No field revisions issued. |

Issue v1 after the student supplies anonymised evidence. For each changed row keep the ID, old and revised wording or target, source code, date, hall or scope, reason, affected design element and planned test. For each retained row record whether fieldwork supports it, contradicts it or did not address it. Distinguish a project constraint such as synthetic demo data from a stakeholder preference. Conflicting accounts stay attributed and open until the relevant scope or source resolves them.

| Evidence needed | Affected decisions | Source to seek |
|---|---|---|
| Usable inventory, accessibility, annual turnover and programme exit convention | Capacity, eligibility, retention and release | Custodian and GRC accounts in both halls, with dated records and permitted aggregate counts where available |
| Priority precedence, overlap and treatment of ties | Ordering within each eligible pool | Open account first, then specific prompts to staff and residents; record any written rule |
| Offer deadlines, grace periods, queue entry and expiry | No-show status, forfeiture, backfill and appeals | Dated process accounts and permitted observation |
| Placement channels, override authority and visibility | Decision provenance, audit access, role boundaries | Compare operator and resident accounts of one decision path without identifying a person |
