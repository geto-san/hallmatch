"""Finite-state refinement check for the HallMatch initial and revision functions."""

import hashlib
import json
from itertools import product

from hallmatch.engine import Applicant, Scenario, Stock, allocate, revise

HALLS = ("gents", "ladies")
BEDS = ("G001-01", "L001-01")
TIERS = ("government", "disability", "private", None)
IDS = tuple(f"SYN-{i}" for i in range(3))


def project(rows):
    return {r["id"]: (r["status"], r["bed"]) for r in rows}


def check_graph(initial, order, halls):
    pending = [initial]
    seen = set()
    edges = 0
    while pending:
        rows = pending.pop()
        states = project(rows)
        signature = tuple(states[i] for i in IDS)
        if signature in seen:
            continue
        seen.add(signature)
        for source in IDS:
            if states[source][0] != "offered":
                continue
            queue = [
                i
                for i in order
                if halls[i] == halls[source] and states[i][0] == "waitlisted"
            ]
            for action, target in [
                ("forfeit", None),
                *(("override", i) for i in queue),
            ]:
                before = [r.copy() for r in rows]
                new, event = revise(rows, action, source, target)
                expected = states.copy()
                expected[source] = (
                    "forfeited" if action == "forfeit" else "waitlisted",
                    None,
                )
                receiver = target or next(iter(queue), None)
                affected = [source]
                if receiver:
                    expected[receiver] = states[source]
                    affected.append(receiver)
                assert project(new) == expected and rows == before
                assert [r["id"] for r in new] == order
                for label, snapshot in (("before", rows), ("after", new)):
                    by_id = {r["id"]: r for r in snapshot}
                    assert event[label] == [by_id[i] for i in affected]
                pending.append(new)
                edges += 1
    return len(seen), edges


def run():
    totals = [0, 0, 0]
    for pools in product(HALLS, repeat=3):
        halls = dict(zip(IDS, pools, strict=True))
        for usable in product((False, True), repeat=2):
            stocks = {
                h: Stock(rooms=1, beds_per_room=1, unavailable=[] if ok else [b])
                for h, b, ok in zip(HALLS, BEDS, usable, strict=True)
            }
            holders = [
                [None] + [i for i in IDS if halls[i] == h and ok]
                for h, ok in zip(HALLS, usable, strict=True)
            ]
            for owners in product(*holders):
                retained = {p: b for p, b in zip(owners, BEDS, strict=True) if p}
                for tiers in product(TIERS, repeat=3):
                    ranks = {p: TIERS.index(t) for p, t in zip(IDS, tiers, strict=True)}

                    def key(p, ranks=ranks):
                        data = json.dumps(
                            ["17", "check", p], separators=(",", ":")
                        ).encode()
                        return ranks[p], hashlib.sha256(data).hexdigest(), p

                    order = sorted(IDS, key=key)
                    people = [
                        Applicant(
                            id=p,
                            hall=halls[p],
                            categories=[t] if t else [],
                            channel="unknown",
                            retained_bed=retained.get(p),
                        )
                        for p, t in zip(IDS, tiers, strict=True)
                    ]
                    rows = allocate(
                        Scenario(
                            label="SYNTHETIC",
                            policy="example-priority-v1",
                            cycle="check",
                            seed=17,
                            capacity=stocks,
                            applicants=people,
                        )
                    )
                    expected = {
                        p: ("retained", retained[p])
                        if p in retained
                        else ("review" if ranks[p] == 3 else "waitlisted", None)
                        for p in IDS
                    }
                    for h, b, ok in zip(HALLS, BEDS, usable, strict=True):
                        eligible = [
                            p
                            for p in order
                            if halls[p] == h and expected[p][0] == "waitlisted"
                        ]
                        if ok and b not in retained.values() and eligible:
                            expected[eligible[0]] = ("offered", b)
                    assert [r["id"] for r in rows] == order and project(
                        rows
                    ) == expected
                    nodes, edges = check_graph(rows, order, halls)
                    totals[0] += 1
                    totals[1] += nodes
                    totals[2] += edges
    print(
        "Validated scenarios, reachable states summed over scenarios, checked transitions:",
        *totals,
    )


if __name__ == "__main__":
    run()
