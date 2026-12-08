#!/usr/bin/env bash
# From the repository root. No changes to saved trials or application data.
set -eu
out=results/verification
sha256sum -c results/p4/src.sha256
sha256sum -c results/p5/evidence.sha256
.venv/bin/python - <<'PY'
from pathlib import Path
import hashlib
for line in Path("results/p4/inputs.sha256").read_text().splitlines():
    expected, name = line.split(maxsplit=1)
    data = Path(name).read_bytes()
    if name == "results/PROTOCOL.md":
        data = data.split(b"## Phase 5")[0].rstrip() + b"\n"
    assert hashlib.sha256(data).hexdigest() == expected, name
print("Historical Phase 4 protocol section, test inputs and browser harness verified.")
PY
.venv/bin/ruff check src tests scripts "$out/check_model.py"
node --check src/hallmatch/static/app.js
.venv/bin/radon cc src/hallmatch -s
PYTHONPATH=src .venv/bin/python "$out/check_model.py"
.venv/bin/python scripts/check_phase5.py
cov=$(mktemp -d)
.venv/bin/coverage run --data-file="$cov/data" --branch --source=src/hallmatch -m pytest -q --hypothesis-show-statistics -o faulthandler_timeout=20
.venv/bin/coverage report --data-file="$cov/data" -m
