"""Three linked SYNTHETIC admission cycles. See results/PROTOCOL.md."""

import csv
import hashlib
import json
import math
import random
import statistics
import subprocess
from collections import Counter, defaultdict, deque
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from hallmatch.engine import (
    HALLS,
    TIERS,
    Applicant,
    Scenario,
    Stock,
    allocate,
    inventory,
)

OUT = Path("results/p5/local")
CHANNELS = ("custodian", "guild", "dean")
METHODS = ("HallMatch", "B1", "B2", "B3", "B2-p0", "B2-p1")


def capacities():
    # Arch system Python provides the YAML reader; the engine uses the project venv.
    config = json.loads(
        subprocess.check_output(
            [
                "/usr/bin/python",
                "-c",
                "import yaml,json; print(json.dumps(yaml.safe_load(open('config/halls.yaml'))))",
            ]
        )
    )
    halls = config["halls"]
    gents = halls["gents"]["rooms"]["estimate"]
    ladies = halls["ladies"]["rooms"]["guessed_range"]
    middle = (ladies["min"] + ladies["max"]) / 2
    scenarios = {}
    for label, g, l in [
        ("central", gents, middle),
        ("low", 0.8 * gents, 0.8 * ladies["min"]),
        ("high", 1.2 * gents, 1.2 * ladies["max"]),
        ("stress", gents, middle),
    ]:
        scenarios[label] = {
            h: Stock(
                rooms=math.floor(n + 0.5),
                beds_per_room=halls[h]["beds_per_room"]["value"],
            )
            for h, n in zip(HALLS, (g, l), strict=True)
        }
    return scenarios, config


def cohort(seed, year, n):
    rng = random.Random(f"p5-{seed}-{year}")
    people, draws = [], {}
    for i in range(n):
        tier = rng.choices(TIERS, weights=(25, 10, 65))[0]
        channel = rng.choices(CHANNELS, weights=(50, 30, 20))[0]
        p = Applicant(
            id=f"SYN-Y{year}A{i}", hall=HALLS[i % 2], categories=[tier], channel=channel
        )
        people.append(p)
        draws[p.id] = (rng.random(), rng.random(), rng.random(), rng.random() >= 0.1)
    return people, draws


def channel_order(pool, draws, adherence):
    ordered = []
    channels = []
    for channel in CHANNELS:
        members = [p for p in pool if p.channel == channel]
        arrival = deque(sorted(members, key=lambda p: draws[p.id][0]))
        priority = deque(
            sorted(
                members, key=lambda p: (TIERS.index(p.categories[0]), draws[p.id][0])
            )
        )
        channels.append((arrival, priority, deque(draws[p.id][2] for p in members)))
    selected = set()
    while len(ordered) < len(pool):
        for arrival, priority, coins in channels:
            if not coins:
                continue
            queue = priority if coins.popleft() < adherence else arrival
            while queue[0].id in selected:
                queue.popleft()
            p = queue.popleft()
            ordered.append(p)
            selected.add(p.id)
    return ordered


def evaluate(method, stock, slots, old, people, draws, seed, year):
    retained = {
        bed: p
        for h in HALLS
        for j, bed in enumerate(slots[h])
        if (p := old.get(bed)) is not None and j % 4 != (year - 1) % 4
    }
    if method == "HallMatch":
        incumbents = [
            p.model_copy(update={"retained_bed": b}) for b, p in retained.items()
        ]
        scenario = Scenario(
            label="SYNTHETIC",
            policy="example-priority-v1",
            cycle=f"p5-{year}",
            seed=seed,
            capacity=stock,
            applicants=incumbents + people,
        )
    start = perf_counter()
    initial = {}
    waiting = {h: [] for h in HALLS}
    if method == "HallMatch":
        decisions = allocate(scenario)
        by_id = {p.id: p for p in people}
        for row in decisions:
            if row["status"] == "offered":
                initial[row["bed"]] = by_id[row["id"]]
            elif row["status"] == "waitlisted":
                waiting[row["hall"]].append(by_id[row["id"]])
        elapsed = perf_counter() - start
        assert decisions == allocate(scenario)
    else:
        for h in HALLS:
            pool = [p for p in people if p.hall == h]
            if method == "B1":
                queue = sorted(pool, key=lambda p: draws[p.id][0])
            elif method == "B3":
                queue = sorted(
                    pool, key=lambda p: (TIERS.index(p.categories[0]), draws[p.id][1])
                )
            else:
                queue = channel_order(
                    pool, draws, {"B2": 0.5, "B2-p0": 0, "B2-p1": 1}[method]
                )
            free = [bed for bed in slots[h] if bed not in retained]
            initial.update(zip(free, queue))
            waiting[h] = queue[len(free) :]
        elapsed = perf_counter() - start
    wait_count = sum(map(len, waiting.values()))
    envy = 0
    for h in HALLS:
        worst = max(
            (TIERS.index(p.categories[0]) for p in initial.values() if p.hall == h),
            default=-1,
        )
        envy += sum(TIERS.index(p.categories[0]) < worst for p in waiting[h])
    queue = {h: deque(waiting[h]) for h in HALLS}
    close = retained.copy()
    missed = backfill = waste = 0
    for bed, p in initial.items():
        if not draws[p.id][3]:
            missed += 1
            if not queue[p.hall]:
                waste += 1
                continue
            p = queue[p.hall].popleft()
            backfill += 1
            if not draws[p.id][3]:
                waste += 1
                continue
        close[bed] = p
    total = sum(map(len, slots.values()))
    assert len(initial) + wait_count == len(people)
    assert {p.id for p in initial.values()}.isdisjoint(
        p.id for pool in waiting.values() for p in pool
    )
    assert len({p.id for p in close.values()}) == len(close)
    assert all(b in slots[p.hall] for b, p in close.items())
    assert all(close[b].id == p.id for b, p in retained.items())
    assert len(close) == len(retained) + len(initial) - waste and len(close) <= total
    counts = {
        "demand": len(people),
        "stock": total,
        "exits": len(old) - len(retained),
        "retained": len(retained),
        "vacancies": total - len(retained),
        "first_offers": len(initial),
        "waitlisted": wait_count,
        "envy": envy,
        "missed": missed,
        "backfill": backfill,
        "waste": waste,
        "occupied": len(close),
        "new": len(close) - len(retained),
        "overrides": 0,
        "ordering_seconds": elapsed,
    }
    admitted = Counter(p.categories[0] for b, p in close.items() if b not in retained)
    demand = Counter(p.categories[0] for p in people)
    for tier in TIERS:
        counts[tier] = admitted[tier]
        counts[tier + "_demand"] = demand[tier]
    return close, counts


def save_csv(name, rows):
    with (OUT / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summarise(raw):
    totals = defaultdict(Counter)
    for r in raw:
        totals[r["scenario"], r["seed"], r["method"]].update(
            {
                k: v
                for k, v in r.items()
                if k not in ("scenario", "seed", "method", "year")
            }
        )
    metrics = {
        "coverage": ("new", "demand"),
        "envy": ("envy", "waitlisted"),
        "utilisation": ("occupied", "stock"),
        "waste": ("waste", "vacancies"),
        **{t: (t, t + "_demand") for t in TIERS},
    }
    rows = []
    for scenario in ("central", "low", "high", "stress"):
        for method in METHODS[1:]:
            for metric, (num, den) in metrics.items():
                hm, other = [], []
                for seed in range(501, 521):
                    a, b = (totals[scenario, seed, m] for m in ("HallMatch", method))
                    if a[den] and b[den]:
                        hm.append(100 * a[num] / a[den])
                        other.append(100 * b[num] / b[den])
                diff = [x - y for x, y in zip(hm, other, strict=True)]
                assert len(diff) == 20
                mean = statistics.mean(diff)
                radius = 2.093 * statistics.stdev(diff) / math.sqrt(len(diff))
                rows.append(
                    {
                        "scenario": scenario,
                        "baseline": method,
                        "metric": metric,
                        "n": len(diff),
                        "hallmatch_pct": statistics.mean(hm),
                        "baseline_pct": statistics.mean(other),
                        "diff_pp": mean,
                        "lower": mean - radius,
                        "upper": mean + radius,
                    }
                )
    save_csv("contrasts.csv", rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    scenarios, config = capacities()
    central = sum(s.rooms * s.beds_per_room for s in scenarios["central"].values())
    inputs = {
        "label": "SYNTHETIC",
        "input_status": "STUDENT-SUPPLIED, UNVERIFIED capacity anchor",
        "config": config,
        "capacity": {
            k: {h: s.model_dump() for h, s in v.items()} for k, v in scenarios.items()
        },
        "command": "PYTHONPATH=src .venv/bin/python scripts/phase5_simulation.py",
        "date": datetime.now(UTC).isoformat(),
        "seeds": [501, 520],
    }
    for name, path in [
        ("src_manifest", "results/p4/src.sha256"),
        ("protocol", "results/PROTOCOL.md"),
        ("driver", __file__),
    ]:
        inputs[name] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    (OUT / "inputs.json").write_text(json.dumps(inputs, indent=2))
    raw = []
    for label, stock in scenarios.items():
        slots = {h: inventory(h, s) for h, s in stock.items()}
        start = {
            b: Applicant(
                id="SYN-I" + b.replace("-", ""),
                hall=h,
                categories=["private"],
                channel="unknown",
            )
            for h in HALLS
            for b in slots[h]
        }
        for seed in range(501, 521):
            history = {m: start for m in METHODS}
            for year in range(1, 4):
                n = (
                    1000 * (year + 1)
                    if label == "stress"
                    else math.floor(0.6 * central + 0.5)
                )
                people, draws = cohort(seed, year, n)
                for method in METHODS:
                    history[method], result = evaluate(
                        method, stock, slots, history[method], people, draws, seed, year
                    )
                    raw.append(
                        dict(
                            scenario=label,
                            seed=seed,
                            year=year,
                            method=method,
                            **result,
                        )
                    )
    save_csv("cycles.csv", raw)
    summarise(raw)
    print(f"{len(raw)} SYNTHETIC method-cycle records. All checks passed.")


if __name__ == "__main__":
    main()
