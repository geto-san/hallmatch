"""Check the saved synthetic panel and print the registered contrasts."""

import csv
from pathlib import Path

from score_sus import score, summarise

base = Path("results/p5/local")
with (base / "cycles.csv").open() as file:
    cycles = list(csv.DictReader(file))
panel = {}
methods = {"HallMatch", "B1", "B2", "B3", "B2-p0", "B2-p1"}
for r in cycles:
    scenario, method = r["scenario"], r["method"]
    seed, year = int(r["seed"]), int(r["year"])
    assert scenario in {"central", "low", "high", "stress"} and method in methods
    assert seed in range(501, 521) and year in range(1, 4)
    key = (scenario, method, seed, year)
    assert key not in panel
    panel[key] = r
assert len(panel) == 1440
for (scenario, method, seed, year), r in panel.items():
    counts = {
        k: int(v)
        for k, v in r.items()
        if k not in {"scenario", "method", "ordering_seconds"}
    }
    c = counts
    prev = (
        int(panel[scenario, method, seed, year - 1]["occupied"])
        if year > 1
        else c["stock"]
    )
    assert prev - c["exits"] == c["retained"]
    assert c["occupied"] == c["retained"] + c["new"] <= c["stock"]
    assert c["new"] == c["first_offers"] - c["waste"]
    assert c["demand"] == c["first_offers"] + c["waitlisted"]
    for tier in ("government", "disability", "private"):
        assert (
            r[tier + "_demand"]
            == panel[scenario, "HallMatch", seed, year][tier + "_demand"]
        )
    assert c["overrides"] == 0
assert [score(x) for x in ([1, 5] * 5, [3] * 10, [5, 1] * 5)] == [0, 50, 100]
assert summarise(Path("fieldwork/usability/responses.csv"))["forms"] == 0
print(
    "1440 unique synthetic method-cycles passed continuity and accounting checks. SUS scoring anchors and empty template passed."
)
with (base / "contrasts.csv").open() as file:
    contrasts = list(csv.DictReader(file))
assert len(contrasts) == 140 and all(int(r["n"]) == 20 for r in contrasts)
print("Scenario | Baseline | Measure | Paired difference, percentage points [95% CI]")
for r in contrasts:
    if (r["scenario"] == "central" and r["baseline"] in {"B1", "B2", "B3"}) or (
        r["baseline"] in {"B2", "B2-p0", "B2-p1"} and r["metric"] == "envy"
    ):
        print(
            f"{r['scenario']} | {r['baseline']} | {r['metric']} | {float(r['diff_pp']):.2f} [{float(r['lower']):.2f}, {float(r['upper']):.2f}]"
        )
