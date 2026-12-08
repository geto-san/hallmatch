# Annex · Annual allocation of hall beds

Working specification for Phase 2, 28 November 2026. The concept note (§§1.1, 1.3–1.4) motivates retention, priority and room capacity. K1–K7 and K9 in PHASES.md qualify the model. The choices below define a reproducible synthetic scenario. Field evidence is needed before applying these rules to either hall.

## Inventory and inputs

| Symbol | Meaning at cycle t and offer round k |
|---|---|
| H, R, B | Halls, rooms and individually identified bed slots. Each bed belongs to one room, each room to one hall. U(t) is the subset of physical slots available for use in the cycle. |
| S, A(t,k) | Students represented by synthetic IDs, and applicants actively seeking a place at this round. Each seeks at most one place across the cycle. The same ID links a continuing occupant across cycles. |
| attach(s), E(t,k) | Optional administrative attachment, and an eligibility relation between a student and an available bed. Eligibility covers the hall's admission rule and any required bed features. Attachment alone gives no place. |
| O(t−1), K(t) | The previous closing occupancy is a partial one-to-one assignment of students to beds. K(t) contains the pairs from it that qualify to retain their bed. |
| L(t,k) | Active claims on usable beds at the start of a round, including retained or confirmed occupants and outstanding or accepted offers. Define Q(t,k) as beds held out for unresolved inventory or claims. The vacancy set is U(t) minus the range of L(t,k) and minus Q(t,k). |
| P(t), z | Versioned policy snapshot (eligibility, priority tiers, overlap treatment, retention, offer deadlines, forfeiture and queue rules) and recorded tie seed. |
| D(t,k), J | Per-student decisions for the round and their ordered audit events. Record placement channel with an explicit unknown value where necessary. |

Each run freezes the applicant and inventory inputs, previous occupancy, policy version and seed. Record the source and period of each capacity figure in the private configuration. Intake, hall applications, expected finalists and actual exits have different units. For programme p, let d(p) be its duration in academic years (student to confirm). If a scenario counts entry as year one, its expected final academic year starts in entry year + d(p) − 1. Record the convention used for every scenario. An expected exit prompts verification. Only a confirmed release frees the physical bed. An unknown room count has no numeric default. A simulation using a guessed range must select and label a specific scenario in its protocol.

## From one admission cycle to the next

1. **Reconcile inventory.** Enumerate usable slots. Resolve duplicate claims, uncertain releases and retained occupants whose beds have closed before offering affected beds. Carry unresolved occupied places as unavailable for new offers. A change in a room count cannot itself evict someone.
2. **Carry occupancy forward.** Preserve each eligible, entitled continuing occupant in K(t). Release places for recorded exits or relinquishments. Reserve outstanding offers. Form a set of vacant bed IDs once, from usable inventory less active claims and unresolved holds. A finalist's release and the resulting empty bed refer to the same slot.
3. **Form the queue.** Consider active, eligible applicants without a current claim. For the concept-note scenario, apply the first matching tier in the proposed order: government-sponsored applicants, students with disabilities, then remaining eligible privately sponsored applicants. First match is a modelling choice for overlap. Hold unclassified cases for review. Determine hall eligibility and any bed constraints separately. Keep application channel as provenance; channel counts as a priority only in a scenario explicitly modelling it.
4. **Break ties and offer.** Within each tier, order by a reproducible seeded key. One proposed convention is lexicographic SHA-256 of a UTF-8 JSON array of strings [seed, cycle ID, student ID], serialised without optional whitespace, followed by student ID on a digest collision. Use canonical IDs and the same key for backfill rounds. Visit candidates in order. Offer the first eligible vacancy in stable bed-ID order. An outstanding offer reserves that slot. Keep eligible applicants lacking a compatible vacancy on the waitlist.
5. **Close or reopen an offer.** Record acceptance against the offer and record occupancy when confirmed. An accepted place stays reserved until check-in or an authorised release. At the recorded deadline, a missing arrival can be flagged as a no-show. Apply the configured grace period and forfeiture decision before releasing the slot. Record a refusal or confirmed forfeiture once. For backfill, exclude the applicant who declined or forfeited that offer for that slot in this round, and offer it to the first still-active eligible applicant in queue order. A vacant slot with no eligible taker stays vacant. Record the round and the relevant candidate pool.
6. **Review and close the cycle.** Present initial decisions and subsequent changes. An authorised override requires a reason, the previous decision and proposed replacement, and the affected students and bed. Reject a change violating physical capacity, eligibility or a protected retained claim. Apply accepted changes and their linked audit entries together. Record priority exceptions for review. Carry confirmed closing occupancy into the next cycle and explicitly reconcile any outstanding reservations.

## Properties to check later

| Property | Check and scope |
|---|---|
| Feasibility and uniqueness | At each snapshot every active claim uses one usable, eligible bed. At most one student claims each bed and each student has at most one active claim. Room use cannot exceed its available slots. Unresolved holds block offers. |
| Retention | Every pair in K(t) survives automatic allocation and backfill until a recorded valid release. Flag conflicts with closed or newly unsuitable beds for human resolution. |
| Priority on contestable beds | For a bed offered to j, a witness to justified envy is an active, still-unplaced i eligible for that bed, in the same decision pool and round, ahead of j by strict tier when the bed was offered. Valid retained beds are outside the contest. Check the automatic run and subsequently overridden outcomes separately against the applicable decision snapshot. |
| Within-tier reproducibility | Replaying the same snapshot, policy and seed yields the same queue, bed choices and waitlist even if input rows are reordered. Equal-tier cases test tie order separately from strict-tier envy. |
| Work conservation | After a round, an active unplaced applicant and a vacant bed they could accept should not coexist. With interchangeable places within disjoint halls the queue fills up to the smaller of available places and eligible demand in each hall. |
| Auditability | Follow each decision from issue to its latest status, including the responsible role, channel, ordered event, old/new state and reason for an override. A repeated release event cannot create an additional vacancy. |

**Boundary of the design argument.** Under indifference between suitable beds, retaining an entitled occupant gives them no reason to seek a strictly better bed through a trade. Within a single interchangeable pool, each offer removes one applicant and one vacant slot. With pre-enumerated slots, sorting n applicants and filling b slots takes O(n log n + b) time for that initial round under bounded-size keys. Suitability checks across heterogeneous beds can require O(n × b) scans and the same greedy rule can miss a larger matching. For example, if one applicant can use either of two beds and another can use only the first, giving the first bed to the flexible applicant leaves the other unplaced. This is a paper counterexample. Confirm restricted beds, room preferences, group requests and transfer rights in both halls before claiming maximum coverage, stability or a need for trading. No experimental result is implied.

## Competing accounts of priority · D7

The concept note (VERIFIED as a supplied document) puts government-sponsored students first, then students with a disability, then privately sponsored students. The synthetic prototype implements this hypothesis as `example-priority-v1` with a seeded tie rule. Phase 5 measured this mechanism.

MUST's accommodation page (VERIFIED as a published source, checked 3 December 2026) gives priority to students it describes as having “special needs” and uses first come, first served for the remainder. Its wording leaves the scope of access needs and the event establishing queue position open. Treat this as a second hypothesis for the two halls. [MUST, Accommodation and Student Housing](https://www.must.ac.ug/accommodation-and-student-housing/)

Ask the custodian and GRC leader independently how the last vacancy was assigned. Follow up on the event that establishes arrival order, how overlapping claims are handled and any differences by hall or intake. Keep the source accounts separate until field evidence supports a revision.
