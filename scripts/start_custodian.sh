#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$0")/.."
set -a
if [[ -f .env ]]; then source ./.env; fi
set +a
: "${HALLMATCH_OPERATOR_KEY:?Set HALLMATCH_OPERATOR_KEY in the private .env file}"
exec .venv/bin/uvicorn --app-dir src hallmatch.web:app --host 127.0.0.1 --port "${HALLMATCH_PORT:-8876}"
