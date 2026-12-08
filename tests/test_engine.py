import hashlib
import io
import itertools
import json
from contextlib import redirect_stdout
from unittest.mock import patch

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from pydantic import ValidationError

from hallmatch.__main__ import main
from hallmatch.engine import Applicant, Scenario, Stock, allocate, revise


@st.composite
def scenarios(draw, tiny=False):
    limit = 4 if tiny else 20
    count = draw(st.integers(1, limit))
    beds = {
        h: Stock(
            rooms=draw(st.integers(0, 2 if tiny else 5)), beds_per_room=1 if tiny else 2
        )
        for h in ("gents", "ladies")
    }
    people = []
    available = {
        h: [
            f"{h[0].upper()}{r:03}-{b:02}"
            for r in range(1, stock.rooms + 1)
            for b in range(1, stock.beds_per_room + 1)
        ]
        for h, stock in beds.items()
    }
    for i in range(count):
        h = draw(st.sampled_from(list(beds)))
        categories = draw(
            st.lists(
                st.sampled_from(["government", "disability", "private"]),
                unique=True,
                max_size=3,
            )
        )
        retained = None
        if available[h] and draw(st.booleans()):
            slot = available[h].pop()
            if draw(st.booleans()):
                retained = slot
            else:
                beds[h].unavailable.append(slot)
        people.append(
            Applicant(
                id=f"SYN-{i}",
                hall=h,
                channel="unknown",
                categories=categories,
                retained_bed=retained,
            )
        )
    return Scenario(
        label="SYNTHETIC",
        policy="example-priority-v1",
        cycle="test",
        seed=draw(st.integers(0, 99)),
        capacity=beds,
        applicants=people,
    )


def spec_key(p, s):
    rank = min(
        (["government", "disability", "private"].index(t) for t in p.categories),
        default=3,
    )
    encoded = json.dumps([str(s.seed), s.cycle, p.id], separators=(",", ":")).encode()
    return rank, hashlib.sha256(encoded).hexdigest(), p.id


def reference(s):
    """Bed-first implementation: each vacancy chooses its highest-ranked remaining claimant."""
    assignments = {p.id: p.retained_bed for p in s.applicants}
    for hall, stock in s.capacity.items():
        queue = [
            p
            for p in s.applicants
            if p.hall == hall and p.categories and not p.retained_bed
        ]
        for room in range(1, stock.rooms + 1):
            for slot in range(1, stock.beds_per_room + 1):
                bed = f"{hall[0].upper()}{room:03}-{slot:02}"
                if (
                    queue
                    and bed not in assignments.values()
                    and bed not in stock.unavailable
                ):
                    best = min(queue, key=lambda p: spec_key(p, s))
                    assignments[best.id] = bed
                    queue.remove(best)
    return assignments


@settings(max_examples=80, derandomize=True, deadline=None)
@given(scenarios())
def test_independent_allocation_and_replay(s):
    result = allocate(s)
    assert {r["id"]: r["bed"] for r in result} == reference(s)
    assert (
        allocate(s.model_copy(update={"applicants": list(reversed(s.applicants))}))
        == result
    )


@settings(max_examples=50, derandomize=True, deadline=None)
@given(scenarios(tiny=True))
def test_exhaustive_tiny_oracle(s):
    # Exhaust all sets of winners, maximising coverage, then precedence in the queue.
    result = allocate(s)
    for hall, stock in s.capacity.items():
        residents = [p for p in s.applicants if p.hall == hall and p.retained_bed]
        queue = sorted(
            (
                p
                for p in s.applicants
                if p.hall == hall and p.categories and not p.retained_bed
            ),
            key=lambda p: spec_key(p, s),
        )
        space = (
            stock.rooms * stock.beds_per_room - len(stock.unavailable) - len(residents)
        )
        feasible = [
            bits
            for bits in itertools.product([0, 1], repeat=len(queue))
            if sum(bits) <= space
        ]
        optimum = max(feasible, key=lambda bits: (sum(bits), bits))
        assert {p.id for p, take in zip(queue, optimum) if take} == {
            r["id"] for r in result if r["hall"] == hall and r["status"] == "offered"
        }


def test_cli_and_invalid_retention(example):
    with (
        patch("sys.stdin", io.StringIO(json.dumps(example))),
        redirect_stdout(io.StringIO()) as out,
    ):
        assert main() == 0
        assert json.loads(out.getvalue())["scenario"]["seed"] == example["seed"]
    example["capacity"]["gents"]["rooms"] = 0
    with pytest.raises(ValidationError, match="retained bed"):
        Scenario.model_validate(example)


def test_no_backfill_recipient_and_protected_claim(example):
    s = Scenario.model_validate(example)
    rows = allocate(s)
    with pytest.raises(ValueError, match="protected"):
        revise(rows, "forfeit", "SYN-001", None)
    offered = next(r for r in rows if r["status"] == "offered")
    revised, event = revise([offered], "forfeit", offered["id"], None)
    assert revised[0]["status"] == "forfeited" and revised[0]["bed"] is None
    assert len(event["after"]) == 1 and offered["bed"] is not None
