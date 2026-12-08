"""Persistent synthetic housing intakes and the student offer lifecycle."""

from functools import partial
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import Field, model_validator
from sqlalchemy import JSON, Column, Integer, String, Table, insert, select, update
from sqlalchemy.exc import IntegrityError

from .engine import (
    HALLS,
    POLICY,
    Applicant,
    BedID,
    Hall,
    InputModel,
    Scenario,
    Stock,
    SyntheticID,
    allocate,
    inventory,
    revise,
)
from .finance import charge_lines, register_stay
from .imports import parse_csv
from .store import metadata, timestamp

intakes = Table(
    "housing_intakes",
    metadata,
    Column("cycle", String(32), primary_key=True),
    Column("revision", Integer, nullable=False),
    Column("state", JSON, nullable=False),
)
active_intake = Table(
    "housing_calendar",
    metadata,
    Column("slot", Integer, primary_key=True),
    Column("cycle", String(32), nullable=False),
)
# The two desks have independent cycle namespaces, including when sharing a database.
hall_tables = {
    hall: (
        intakes.to_metadata(metadata, name=f"housing_{hall}_intakes"),
        active_intake.to_metadata(metadata, name=f"housing_{hall}_calendar"),
    )
    for hall in HALLS
}
EMPTY_STOCK = {"rooms": 0, "beds_per_room": 1, "unavailable": []}


def migrate_hall(db, hall):
    """Copy this hall's portion of legacy joint intakes once; preserve original evidence."""
    target, calendar = hall_tables[hall]
    with db.begin() as conn:
        previous = conn.scalar(select(active_intake.c.cycle))
        if not previous or conn.scalar(select(calendar.c.cycle)):
            return
        # Claim the calendar first. A concurrent initializer can retry after commit.
        conn.execute(insert(calendar).values(slot=1, cycle=previous))
        for row in conn.execute(select(intakes)).mappings():
            state = row["state"]
            applicants = [p for p in state["applicants"] if p["hall"] == hall]
            ids = {p["id"] for p in applicants}
            state["applicants"] = applicants
            state["decisions"] = [d for d in state["decisions"] if d["hall"] == hall]
            state["capacity"] = {hall: state["capacity"][hall]}
            state["registrations"] = {
                k: v for k, v in state.get("registrations", {}).items() if k in ids
            }
            state["receipts"] = {
                k: v for k, v in state.get("receipts", {}).items() if v in ids
            }
            events = []
            for event in state["events"]:
                if event.get("student") and event["student"] not in ids:
                    continue
                if "capacity" in event:
                    event["capacity"] = {hall: event["capacity"][hall]}
                if "count" in event:
                    event.pop(
                        "count"
                    )  # Joint historic totals cannot be attributed to a hall.
                events.append(event)
            state["events"] = events
            conn.execute(
                insert(target).values(
                    cycle=row["cycle"], revision=row["revision"], state=state
                )
            )


def engine_capacity(capacity):
    return {hall: capacity.get(hall, EMPTY_STOCK) for hall in HALLS}


CycleID = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9-]{0,31}$")]


class Capacity(InputModel):
    capacity: dict[Hall, Stock]

    @model_validator(mode="after")
    def usable_slots(self):
        if not self.capacity:
            raise ValueError("Supply room capacity.")
        for hall, stock in self.capacity.items():
            inventory(hall, stock)
        return self


class NewIntake(Capacity):
    cycle: CycleID
    seed: int = Field(ge=0, le=2147483647)


class Application(InputModel):
    id: SyntheticID
    hall: Hall
    sponsorship: Literal["government", "private"]
    access_needs: bool
    channel: Literal["custodian", "guild", "dean", "other", "unknown"] = "custodian"
    source: Literal["manual", "email"] = "manual"


class Batch(InputModel):
    csv: str


class DeskAction(InputModel):
    action: Literal["retain", "check-in", "check-out", "forfeit", "override"]
    id: SyntheticID
    target: SyntheticID | None = None
    bed: BedID | None = None
    reason: str = Field(min_length=1, max_length=500)


def conflict(detail):
    return HTTPException(409, detail)


def load_intake(intakes, conn, cycle):
    row = (
        conn.execute(select(intakes).where(intakes.c.cycle == cycle)).mappings().first()
    )
    if row is None:
        raise HTTPException(404, "Intake not found.")
    return row


def save_intake(intakes, conn, row, action, person=None, **details):
    state = row["state"]
    if state.get("closed") and action != "close intake":
        raise conflict("This intake is archived.")
    version = row["revision"] + 1
    state["events"].append(
        {
            "revision": version,
            "at": timestamp(),
            "action": action,
            "student": person,
            **details,
        }
    )
    result = conn.execute(
        update(intakes)
        .where(intakes.c.cycle == row["cycle"], intakes.c.revision == row["revision"])
        .values(revision=version, state=state)
    )
    if result.rowcount != 1:
        raise conflict("Another change was saved. Refresh and try again.")


def intake_open(state):
    if state["published"] or state.get("closed"):
        raise conflict("This intake has already published its offers.")


def find_person(rows, person):
    return next((r for r in rows if r["id"] == person), None)


def allocation(state, cycle):
    if not state["applicants"]:
        return []
    return allocate(
        Scenario(
            cycle=cycle,
            capacity=engine_capacity(state["capacity"]),
            **{k: state[k] for k in ("policy", "seed", "applicants", "label")},
        )
    )


def release(state, person, action, target=None):
    # A confirmed occupied or accepted place also releases to the original queue.
    rows = [r.copy() for r in state["decisions"]]
    source = find_person(rows, person)
    previous = source.copy()
    source["status"] = "offered"
    rows, event = revise(
        rows, "override" if action == "override" else "forfeit", person, target
    )
    event["before"][0] = previous
    if action in {"check-out", "decline"}:
        find_person(rows, person).update(
            status={"check-out": "departed", "decline": "declined"}[action],
            bed=None,
            basis="Checked out by custodian."
            if action == "check-out"
            else "Offer declined by student.",
        )
    state["decisions"] = rows
    return event


def housing_router(db, operator, hall=None):
    records, calendar = hall_tables[hall] if hall else (intakes, active_intake)
    load = partial(load_intake, records)
    save = partial(save_intake, records)

    def check_capacity(capacity):
        if set(capacity) != ({hall} if hall else set(HALLS)):
            raise HTTPException(422, "Inventory must match the assigned hall.")

    staff = [Depends(operator)]
    api = APIRouter(prefix="/api/housing", dependencies=staff)

    @api.get("")
    def list_intakes():
        with db.connect() as conn:
            # Only identifiers and publication status leave the public endpoint.
            return [
                {
                    "cycle": c,
                    "published": s["published"],
                    "closed": s.get("closed", False),
                }
                for c, s in conn.execute(
                    select(records.c.cycle, records.c.state).order_by(
                        records.c.cycle.desc()
                    )
                )
            ]

    @api.post("", status_code=201)
    def create(body: NewIntake):
        check_capacity(body.capacity)
        state = {
            **body.model_dump(exclude={"cycle"}),
            "label": "SYNTHETIC",
            "policy": POLICY,
            "published": False,
            "applicants": [],
            "registrations": {},
            "decisions": [],
            "events": [],
        }
        try:
            with db.begin() as conn:
                previous = conn.scalar(
                    select(calendar.c.cycle).where(calendar.c.slot == 1)
                )
                if previous is None:
                    conn.execute(insert(calendar).values(slot=1, cycle=body.cycle))
                else:
                    prior = load(conn, previous)["state"]
                    if not prior.get("closed"):
                        raise conflict(
                            "Close the active intake before starting another."
                        )
                    slots = {
                        h: set(inventory(h, stock))
                        for h, stock in body.capacity.items()
                    }
                    occupants = {
                        r["id"]: r["bed"]
                        for r in prior["decisions"]
                        if r["status"] in {"retained", "occupied"}
                    }
                    for p in prior["applicants"]:
                        if p["id"] in occupants:
                            bed = occupants[p["id"]]
                            if bed not in slots[p["hall"]]:
                                raise conflict(
                                    "The new inventory must include every occupied bed."
                                )
                            state["applicants"].append({**p, "retained_bed": bed})
                    state["registrations"] = {
                        k: v
                        for k, v in prior.get("registrations", {}).items()
                        if k in occupants
                    }
                    state["events"].append(
                        {
                            "revision": 0,
                            "at": timestamp(),
                            "action": "carry forward occupancy",
                            "from": previous,
                            "count": len(occupants),
                        }
                    )
                    moved = conn.execute(
                        update(calendar)
                        .where(calendar.c.slot == 1, calendar.c.cycle == previous)
                        .values(cycle=body.cycle)
                    )
                    if moved.rowcount != 1:
                        raise conflict(
                            "Another intake has just opened. Refresh the desk."
                        )
                conn.execute(
                    insert(records).values(cycle=body.cycle, revision=0, state=state)
                )
        except IntegrityError as exc:
            raise conflict("This intake already exists.") from exc
        return {"cycle": body.cycle}

    @api.post("/{cycle}/close")
    def close(cycle: CycleID, x_desk_revision: int = Header(ge=0)):
        with db.begin() as conn:
            row = load(conn, cycle)
            state = row["state"]
            if row["revision"] != x_desk_revision or state.get("closed"):
                raise conflict("Refresh the desk to see the current intake.")
            if not state["published"] and state["applicants"]:
                raise conflict("Publish decisions before closing this intake.")
            if any(r["status"] in {"offered", "accepted"} for r in state["decisions"]):
                raise conflict(
                    "Resolve outstanding offers and check-ins before closing."
                )
            for r in state["decisions"]:
                if r["status"] in {"waitlisted", "review"}:
                    r.update(
                        status="closed", basis="Intake closed without a placement."
                    )
            state["closed"] = True
            save(conn, row, "close intake")
        return {"closed": True}

    @api.get("/{cycle}")
    def desk(cycle: CycleID):
        with db.connect() as conn:
            row = load(conn, cycle)
            state = row["state"]
            return {
                "proposals": []
                if state["published"] or state.get("closed")
                else allocation(state, cycle),
                "charges": charge_lines(conn, state),
                "cycle": cycle,
                "revision": row["revision"],
                **{k: v for k, v in row["state"].items() if k != "receipts"},
            }

    @api.put("/{cycle}/capacity")
    def set_stock(cycle: CycleID, body: Capacity, x_desk_revision: int = Header(ge=0)):
        with db.begin() as conn:
            row = load(conn, cycle)
            if row["revision"] != x_desk_revision:
                raise conflict("The intake changed. Refresh the desk before saving.")
            state = row["state"]
            intake_open(state)
            check_capacity(body.capacity)
            usable = {h: set(inventory(h, s)) for h, s in body.capacity.items()}
            if any(
                p["retained_bed"] and p["retained_bed"] not in usable[p["hall"]]
                for p in state["applicants"]
            ):
                raise conflict("A continuing resident holds one of the removed beds.")
            state["capacity"] = body.model_dump()["capacity"]
            save(conn, row, "update capacity", capacity=state["capacity"])
        return {"saved": True}

    @api.post("/{cycle}/applications", status_code=201)
    def apply(cycle: CycleID, body: Application):
        with db.begin() as conn:
            row = load(conn, cycle)
            state = row["state"]
            intake_open(state)
            if hall and body.hall != hall:
                raise HTTPException(422, "Choose the assigned hall.")
            if find_person(state["applicants"], body.id):
                raise conflict("This student already applied for this intake.")
            categories = [body.sponsorship] + (
                ["disability"] if body.access_needs else []
            )
            person = Applicant(
                id=body.id, hall=body.hall, categories=categories, channel=body.channel
            )
            state["applicants"].append(person.model_dump())
            save(conn, row, "record application", body.id, source=body.source)
            return {"id": body.id, "source": body.source}

    @api.post("/{cycle}/import")
    def import_list(cycle: CycleID, body: Batch, x_desk_revision: int = Header(ge=0)):
        with db.begin() as conn:
            row = load(conn, cycle)
            if row["revision"] != x_desk_revision:
                raise conflict("The intake changed. Refresh the desk before saving.")
            state = row["state"]
            intake_open(state)
            try:
                people = parse_csv(body.csv)
                if hall and any(p.hall != hall for p in people):
                    raise ValueError("All CSV applicants must belong to this hall.")
                # Validate the combined claims before saving any part of the batch.
                Scenario(
                    cycle=cycle,
                    policy=POLICY,
                    label="SYNTHETIC",
                    seed=state["seed"],
                    capacity=engine_capacity(state["capacity"]),
                    applicants=[*state["applicants"], *people],
                )
            except ValueError as exc:
                raise HTTPException(422, str(exc)) from exc
            state["applicants"].extend(p.model_dump() for p in people)
            save(conn, row, "import applications", count=len(people))
            return {"count": len(people)}

    @api.post("/{cycle}/publish")
    def publish(cycle: CycleID, x_desk_revision: int = Header(ge=0)):
        with db.begin() as conn:
            row = load(conn, cycle)
            if row["revision"] != x_desk_revision:
                raise conflict("The intake changed. Refresh the desk before saving.")
            state = row["state"]
            intake_open(state)
            if not state["applicants"]:
                raise conflict("At least one application is needed.")
            state["decisions"] = allocation(state, cycle)
            state["published"] = True
            save(conn, row, "publish")
        return {"published": True}

    @api.post("/{cycle}/actions")
    def desk_action(
        cycle: CycleID, body: DeskAction, x_desk_revision: int = Header(ge=0)
    ):
        with db.begin() as conn:
            row = load(conn, cycle)
            if row["revision"] != x_desk_revision:
                raise conflict("The intake changed. Refresh the desk before saving.")
            state = row["state"]
            reason = body.reason.strip()
            if not reason:
                raise HTTPException(422, "Enter a reason.")
            applicant = find_person(state["applicants"], body.id)
            if not applicant:
                raise HTTPException(404, "Unknown application.")
            action = body.action
            details = {}
            if action == "retain":
                intake_open(state)
                valid = inventory(
                    applicant["hall"], Stock(**state["capacity"][applicant["hall"]])
                )
                if body.bed not in valid or any(
                    p["id"] != body.id and p["retained_bed"] == body.bed
                    for p in state["applicants"]
                ):
                    raise conflict(
                        "Choose a usable, unclaimed bed in this student's hall."
                    )
                details = {"previous_bed": applicant["retained_bed"], "bed": body.bed}
                applicant["retained_bed"] = body.bed
            else:
                decision = find_person(state["decisions"], body.id)
                allowed = {
                    "check-in": {"offered", "accepted", "occupied", "retained"},
                    "check-out": {"occupied", "retained"},
                    "forfeit": {"offered", "accepted"},
                    "override": {"offered"},
                }
                if not decision or decision["status"] not in allowed[action]:
                    raise conflict("This action does not apply to the current status.")
                if action == "check-in":
                    if body.id in state.get("registrations", {}):
                        raise conflict("This stay is already registered.")
                    try:
                        details["charge_reference"] = register_stay(
                            conn, state, cycle, decision
                        )
                    except IntegrityError as exc:
                        raise conflict(
                            "Registration changed. Refresh before retrying."
                        ) from exc
                    decision.update(
                        status="occupied", basis="Residence registered by custodian."
                    )
                else:
                    try:
                        details = release(state, body.id, action, body.target)
                    except ValueError as exc:
                        raise HTTPException(422, str(exc)) from exc
            save(conn, row, action, body.id, reason=reason, **details)
        return {"saved": True}

    return api
