"""Persist each synthetic run and its ordered revisions atomically."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import (
    JSON,
    Column,
    Integer,
    MetaData,
    String,
    Table,
    insert,
    select,
    update,
)

from .engine import allocate, revise

metadata = MetaData()
runs = Table(
    "allocation_runs",
    metadata,
    Column("id", String(32), primary_key=True),
    Column("created", String(40), nullable=False),
    Column("revision", Integer, nullable=False),
    Column("scenario", JSON, nullable=False),
    Column("decisions", JSON, nullable=False),
    Column("events", JSON, nullable=False),
)


def timestamp():
    return datetime.now(UTC).isoformat(timespec="seconds")


def create_run(db, scenario):
    row = {
        "id": uuid4().hex,
        "created": timestamp(),
        "revision": 0,
        "scenario": scenario.model_dump(),
        "decisions": allocate(scenario),
        "events": [],
    }
    with db.begin() as conn:
        conn.execute(insert(runs).values(**row))
    return row


def read_run(conn, run_id):
    row = conn.execute(select(runs).where(runs.c.id == run_id)).mappings().one_or_none()
    if row is None:
        raise KeyError(run_id)
    return dict(row)


class StaleRevision(Exception):
    pass


def change_run(db, run_id, change):
    with db.begin() as conn:
        row = read_run(conn, run_id)
        if row["revision"] != change.revision:
            raise StaleRevision()
        decisions, edits = revise(
            row["decisions"], change.action, change.source, change.target
        )
        revision = change.revision + 1
        event = dict(
            revision=revision,
            action=change.action,
            at=timestamp(),
            role="operator",
            reason=change.reason,
            **edits,
        )
        values = {
            "revision": revision,
            "decisions": decisions,
            "events": [*row["events"], event],
        }
        result = conn.execute(
            update(runs)
            .where(runs.c.id == run_id, runs.c.revision == change.revision)
            .values(**values)
        )
        if result.rowcount != 1:
            raise StaleRevision()
        return {**row, **values}
