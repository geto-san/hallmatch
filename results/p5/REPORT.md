# Phase 5 evaluation gate · 2 December 2026

## What changed when priority decided first offers?

Across 20 paired synthetic replications of three admission years, priority mainly changed **who got a bed**. Overall new-applicant coverage under HallMatch was 41.64%, against 41.59% under first-come, first-served (B1). The paired difference was +0.05 percentage points (95% interval −0.05 to +0.16). Private-tier coverage fell by 25.32 points (−26.47 to −24.17). These figures describe the provisional central scenario.

| Registered prediction | Central result in percentage points, HallMatch minus comparator (95% paired interval) |
|---|---|
| H1. Fewer waitlisted applicants see a lower-tier applicant get a first offer in their hall | Supported. Against arrival order (B1), −34.84 [−36.07, −33.61]. Against rotating channel queues with 50% adherence to priority (B2), −22.84 [−24.16, −21.52]. |
| H2. More government-tier applicants receive a bed after backfill | Supported. Against B1, +48.25 [+46.36, +50.15]. Against B2, +21.68 [+19.56, +23.81]. |
| H3. Changing only the lottery within each tier preserves the initial strict-tier envy rate | Supported in every central replication. HallMatch and the within-tier lottery (B3) both recorded zero. The paired difference and both interval endpoints were zero. This measure cannot detect differences between applicants of equal priority. |

**Sensitivity.** Against B2, the initial envy difference was −25.37 points at low capacity, −19.90 at high capacity and −34.33 when intake grew from 2,000 to 4,000. At central capacity the reduction was 35.52 points when channels always served by arrival and 7.75 when each always served its highest tier. Rotating between channels can still leave a higher-tier applicant waiting in another channel. Full intervals, utilisation, no-show waste and coverage by tier are in checks.txt and local/contrasts.csv (E-501).

## Reproduce or inspect the evidence

E-501 | Comparative outcomes | “Three linked synthetic allocation cycles” | results/p5/local/contrasts.csv and cycles.csv | command below | seeds 501–520 | engine and driver SHA-256 in local/inputs.json | SYNTHETIC.

The exact room counts, bed counts and input provenance for each scenario are in local/inputs.json. The student-supplied stock estimates remain unverified. The registered assumptions and metric definitions are in ../PROTOCOL.md. registration.txt holds its pre-run hash. Each seed uses the same applicants across methods. Pooling the three dependent years within each seed gives 20 independent differences for each interval. Ordering time in cycles.csv measures initial decisions only. See ../p4/REPORT.md for the browser benchmark.

From the project root, inspect the saved results without replacing them:

```sh
sha256sum -c results/p5/evidence.sha256
.venv/bin/python scripts/check_phase5.py
```

To regenerate, preserve the local outputs before running the command below, using the original halls configuration, project environment and system Python with PyYAML. Wall times and timestamps vary between runs.

```sh
sha256sum -c results/p4/src.sha256
PYTHONPATH=src .venv/bin/python scripts/phase5_simulation.py
.venv/bin/python scripts/check_phase5.py
```

## Reviewer pass

1. **Unverified practice.** Queue order, category precedence and annual releases await evidence from both halls. Capacity and adherence sensitivity show how conclusions move under some alternatives. Actual MUST performance remains unknown.
2. **Narrow fairness measure.** Strict-tier envy treats beds as interchangeable and ignores ties, accessibility needs and disagreements about tier order. The private-tier coverage loss makes the trade-off visible.
3. **Usability pending.** Synthetic decisions provide no evidence about comprehension. Use the printable session, frozen version and anonymous complete-form count before making any usability claim.

## Five viva questions

1. Why pair the runs? Each method faces the same applicants and attendance draws, reducing unrelated variation in the comparison.
2. Why link years? Someone who remains in a bed reduces the vacancies available to the next intake.
3. Why include B3? It tests whether changing the tie lottery alone affects strict-tier envy.
4. What does the interval measure? Variation across random seeds under these assumptions. Field uncertainty about the rules and stock lies outside it.
5. Would you recommend changing the university's policy now? Fieldwork must establish the actual priorities and exceptions. The experiment shows the placement trade-off if the modelled policy applies.
