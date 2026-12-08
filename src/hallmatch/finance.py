"""Housing charge handoff. The local ledger contains synthetic charges only."""

import json
from pathlib import Path

from sqlalchemy import Column, Integer, String, Table, insert, select

from .store import metadata, timestamp

FEE = json.loads(
    (Path(__file__).resolve().parents[2] / "config/residence-fee.json").read_text()
)
charges = Table(
    "housing_fee_outbox",
    metadata,
    Column("reference", String(100), primary_key=True),
    Column("cycle", String(32), nullable=False),
    Column("hall", String(12), nullable=False),
    Column("student", String(24), nullable=False),
    Column("currency", String(3), nullable=False),
    Column("amount", Integer, nullable=False),
    Column("registered_at", String(40), nullable=False),
)


def register_stay(conn, state, cycle, decision):
    """One reference travels with a continuing resident across intake boundaries."""
    registrations = state.setdefault("registrations", {})
    student = decision["id"]
    if student in registrations:
        return registrations[student]
    reference = f"HM:{decision['hall']}:{cycle}:{student}"
    conn.execute(
        insert(charges).values(
            reference=reference,
            cycle=cycle,
            hall=decision["hall"],
            student=student,
            currency=FEE["currency"],
            amount=FEE["amount"],
            registered_at=timestamp(),
        )
    )
    registrations[student] = reference
    return reference


def charge_lines(conn, state):
    references = list(state.get("registrations", {}).values())
    if not references:
        return []
    return [
        dict(row)
        for row in conn.execute(
            select(charges)
            .where(charges.c.reference.in_(references))
            .order_by(charges.c.reference)
        ).mappings()
    ]
