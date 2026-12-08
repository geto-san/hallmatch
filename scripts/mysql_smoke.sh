#!/usr/bin/env bash
# Run from the project root with HALLMATCH_DATABASE_URL in the private .env.
set -eu
set -a
. ./.env
set +a
PYTHONPATH=src .venv/bin/python - <<'PY'
import os
from sqlalchemy import Column, MetaData, Table, create_engine, insert, select
from sqlalchemy.engine import make_url
from hallmatch.store import runs
url = make_url(os.environ["HALLMATCH_DATABASE_URL"])
if url.get_backend_name() not in {"mysql", "mariadb"}:
    raise SystemExit("Supply a MySQL or MariaDB URL in .env.")
probe = Table("hallmatch_smoke", MetaData(),
              *(Column(c.name, c.type, primary_key=c.primary_key, nullable=c.nullable) for c in runs.c),
              prefixes=["TEMPORARY"])
with create_engine(url).begin() as conn:
    probe.create(conn)
    conn.execute(insert(probe).values(id="smoke", created="SYNTHETIC", revision=0,
                                      scenario={"label":"SYNTHETIC"}, decisions=[], events=[]))
    assert conn.scalar(select(probe.c.scenario)) == {"label":"SYNTHETIC"}
    print("Temporary table and synthetic JSON round trip passed.")
PY
