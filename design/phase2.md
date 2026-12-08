# HallMatch design review · Tasks 2 and 3

28 November 2026. Read the [Use Case diagram](../diagrams/allocation-use-cases.svg) for who does what, the [Class diagram](../diagrams/allocation-classes.svg) for the records those actions need, and the [allocation model](allocation-model.md) for the rules across rounds. The [requirements trace](../requirements/phase2.md) connects each document requirement to a proposed check.

## Reading the diagrams

The operator imports synthetic applicants, configures a cycle and runs the allocation. The reviewer reads the generated explanations. An authoriser can change an assignment and must record why. These roles describe responsibilities. Field interviews will establish which officials perform them and which details each may view. Residents and GRC leaders can supply evidence about the process without needing an account in this prototype.

A hall contains rooms and each room contains identifiable bed slots. A student's attachment can exist before they submit an application or receive an offer. A student may have applications in different cycles. There is at most one active application per student and cycle in the base scenario. Each run freezes the cycle's input snapshot, including usable beds, eligibility, starting claims and queue membership. A policy version holds both the tier and overlap rules. Application priority inputs are synthetic in the demonstration.

A Decision belongs to one run and one student. Its optional bed distinguishes an offered, retained or occupied place from a waitlist entry. A retained occupant may have a decision without a fresh application. The many decisions associated with a bed include past runs and rounds; at any instant its current active claim is exclusive. The current state follows the ordered events of the adopted run for that cycle. Alternative scenario runs have their own isolated snapshots. An accepted override affecting more than one decision links their entries with the same change reference. Failure of any eligibility or capacity check leaves the original decisions intact.

**Walkthrough for design review.** Consider a single released bed and two eligible requests in the same synthetic pool. The operator starts a run with the agreed policy snapshot. The engine orders the requests by tier and then the seeded tie key. It issues one offer and records the other request on the waitlist. The reviewer can inspect the released bed, decision basis and placement channel. If the offer expires, the operator checks the forfeiture rule and records any release before the waitlisted applicant can receive the bed. A later manual exception must show the original outcome and a reason. This walkthrough specifies expected behaviour for future tests.

## Reviewer findings

| Weak point | Resolution or limitation |
|---|---|
| An expiring offer could free a bed twice, or displace someone within a grace period. | Separate deadline, recorded forfeiture and backfill. Make a release refer to one current claim. Confirm grace periods and authority in each hall. |
| Always taking the first eligible bed can disadvantage an applicant with fewer suitable choices. | The annex gives a counterexample and limits the coverage argument to interchangeable slots. Ask about accessibility, transfer preferences and groups before finalising the mechanism. |
| A prototype role or tier could be read as an established university rule. | Keep the role names functional, identify the concept-note order as provisional, and reserve v1 for source-coded field revisions. |

## Five viva questions

1. **Why does a student link separately to a hall and a decision?** Hall attachment records an administrative relationship. Only a current claim on a specific bed removes a place from the vacancy pool.
2. **Why snapshot the inputs as well as the seed?** The same seed cannot reproduce an earlier queue if the applicant list, eligibility, available beds or policy have since changed.
3. **When can someone in a higher tier legitimately remain unplaced?** A bed may be retained, unavailable or unsuitable for that applicant. To assess priority, reconstruct the eligible pool when the place was offered.
4. **Why record the no-show before the release?** Staff may allow a grace period or correct an arrival record. The offer reserves the place until the applicable rule authorises its release.
5. **What would make you revise a requirement?** A dated field account or aggregate record could show a different release rule or authority. Keep the old row, document scope and source, and update its design link and planned test.

## Phase status

| Course task | Status at D2 | Evidence or next action |
|---|---|---|
| T2 requirements | BLOCKED-NEEDS-HUMAN | Document analysis and trace are ready. Student to supply anonymised field evidence for v1 with dates and sources, or describe unavailable records and methods so limitations can be recorded. |
| T3 Use Case and Class design | DONE-WITH-EVIDENCE | Both PlantUML sources, SVGs and the annex are available at the links above. Render from project root with the command in results/p2-checks.txt. Revisit affected elements when v1 changes a requirement. |
