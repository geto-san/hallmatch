"""Reproducible one-cycle allocation for a labelled synthetic scenario."""

import hashlib
import json
from collections import deque
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Hall = Literal["gents", "ladies"]
HALLS = ("gents", "ladies")
TIERS = ("government", "disability", "private")
POLICY = "example-priority-v1"
SyntheticID = Annotated[str, StringConstraints(pattern=r"^SYN-[A-Z0-9]{1,16}$")]
BedID = Annotated[str, StringConstraints(pattern=r"^[GL][0-9]{3}-[0-9]{2}$")]


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Stock(InputModel):
    rooms: int = Field(ge=0, le=999)
    beds_per_room: int = Field(ge=1, le=99)
    unavailable: list[BedID] = Field(default_factory=list)


class Applicant(InputModel):
    id: SyntheticID
    hall: Hall
    attachment_hall: Hall | None = None
    categories: list[Literal["government", "disability", "private"]]
    channel: Literal["custodian", "guild", "dean", "other", "unknown"]
    retained_bed: BedID | None = None


class Scenario(InputModel):
    label: Literal["SYNTHETIC"]
    policy: Literal["example-priority-v1"]
    cycle: str = Field(pattern=r"^[A-Za-z0-9_-]{1,32}$")
    seed: int = Field(ge=0, le=2147483647)
    capacity: dict[Hall, Stock]
    applicants: list[Applicant] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_inventory(self):
        if set(self.capacity) != set(HALLS):
            raise ValueError("Enter a capacity for both halls.")
        usable = {hall: set(inventory(hall, self.capacity[hall])) for hall in HALLS}
        ids, retained = set(), set()
        for person in self.applicants:
            if person.id in ids:
                raise ValueError(f"Duplicate applicant ID {person.id}.")
            ids.add(person.id)
            bed = person.retained_bed
            if bed:
                if bed not in usable[person.hall] or bed in retained:
                    raise ValueError(f"Conflicting or unavailable retained bed {bed}.")
                retained.add(bed)
        return self


def inventory(hall, stock):
    slots = [
        f"{hall[0].upper()}{room:03}-{bed:02}"
        for room in range(1, stock.rooms + 1)
        for bed in range(1, stock.beds_per_room + 1)
    ]
    blocked = set(stock.unavailable)
    if blocked.difference(slots):
        raise ValueError(f"Unavailable bed outside the {hall} inventory.")
    return [bed for bed in slots if bed not in blocked]


def priority(person):
    return next(
        (i for i, tier in enumerate(TIERS) if tier in person.categories), len(TIERS)
    )


def order_key(person, scenario):
    payload = json.dumps(
        [str(scenario.seed), scenario.cycle, person.id], separators=(",", ":")
    )
    return priority(person), hashlib.sha256(payload.encode()).digest(), person.id


def allocate(scenario: Scenario):
    retained = {p.retained_bed for p in scenario.applicants if p.retained_bed}
    free = {
        h: deque(b for b in inventory(h, scenario.capacity[h]) if b not in retained)
        for h in HALLS
    }
    decisions = []
    for person in sorted(scenario.applicants, key=lambda p: order_key(p, scenario)):
        rank = priority(person)
        tier = TIERS[rank] if rank < len(TIERS) else "unclassified"
        bed = person.retained_bed
        if bed:
            status, basis = "retained", "Entitled occupant keeps the recorded bed."
        elif tier == "unclassified":
            status, basis = "review", "Eligibility needs review."
        elif free[person.hall]:
            bed = free[person.hall].popleft()
            status, basis = "offered", "Next vacancy in tier and seeded tie order."
        else:
            status, basis = "waitlisted", "No eligible vacancy at this turn."
        decisions.append(
            {
                "id": person.id,
                "hall": person.hall,
                "tier": tier,
                "channel": person.channel,
                "bed": bed,
                "status": status,
                "basis": basis,
            }
        )
    check_allocation(scenario, decisions)
    return decisions


def revise(decisions, action, source_id, target_id):
    """Return a new register and changes. Input order is the original queue order."""
    rows = {row["id"]: row.copy() for row in decisions}
    source = rows.get(source_id)
    if not source or source["status"] != "offered":
        raise ValueError("Choose an active offer. Retained places are protected.")
    queue = [
        r
        for r in rows.values()
        if r["hall"] == source["hall"] and r["status"] == "waitlisted"
    ]
    if action == "override":
        target = rows.get(target_id)
        if not target or target not in queue:
            raise ValueError("Choose a waitlisted applicant from the same hall.")
        new_status, basis = "waitlisted", "Offer reassigned by manual override."
    elif action == "forfeit" and target_id is None:
        target = next(iter(queue), None)
        new_status, basis = "forfeited", "Forfeiture confirmed by the operator."
    else:
        raise ValueError("Invalid change or unexpected replacement.")
    affected = [source] + ([target] if target else [])
    before = [row.copy() for row in affected]
    bed = source["bed"]
    source.update(status=new_status, bed=None, basis=basis)
    if target:
        reason = (
            "Logged manual override."
            if action == "override"
            else "Next eligible applicant after release."
        )
        target.update(status="offered", bed=bed, basis=reason)
        target["channel"] = "manual" if action == "override" else "waitlist"
    return list(rows.values()), {"before": before, "after": affected}


def check_allocation(scenario, decisions):
    people = {p.id: p for p in scenario.applicants}
    if len(decisions) != len(people) or {r["id"] for r in decisions} != people.keys():
        raise ValueError("Incomplete or duplicate decision set.")
    for hall in HALLS:
        slots = set(inventory(hall, scenario.capacity[hall]))
        used, offered, waiting = set(), [], []
        for row in decisions:
            person = people[row["id"]]
            if person.hall != row["hall"]:
                raise ValueError("Decision hall differs from applicant pool.")
            if person.hall != hall:
                continue
            bed = row["bed"]
            if bed is not None:
                if bed not in slots or bed in used:
                    raise ValueError("Invalid or repeated bed.")
                used.add(bed)
            if person.retained_bed:
                valid = bed == person.retained_bed and row["status"] == "retained"
            elif priority(person) == len(TIERS):
                valid = bed is None and row["status"] == "review"
            elif bed:
                valid = row["status"] == "offered"
                offered.append(order_key(person, scenario))
            else:
                valid = row["status"] == "waitlisted"
                waiting.append(order_key(person, scenario))
            if not valid:
                raise ValueError("Decision violates eligibility, retention or status.")
        if waiting and (slots - used or (offered and max(offered) > min(waiting))):
            raise ValueError("Eligible queue bypassed.")
