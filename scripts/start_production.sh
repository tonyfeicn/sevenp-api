#!/bin/sh
set -e

if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

export UVICORN_WORKERS=${UVICORN_WORKERS:-2}
export PORT=${SEVENP_PORT:-8001}
export HOST=${HOST:-0.0.0.0}

exec uvicorn tools.sevenp_api_server:app --host "$HOST" --port "$PORT" --workers "$UVICORN_WORKERS" --log-level info
