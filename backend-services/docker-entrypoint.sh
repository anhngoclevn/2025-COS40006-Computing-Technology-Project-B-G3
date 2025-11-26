#!/usr/bin/env bash
set -euo pipefail

if [ "${RUN_DB_MIGRATIONS:-true}" = "true" ]; then
  echo ">> Running database migrations"
  python -m flask --app app:create_app db upgrade
fi

if [ "${RUN_DB_SEED:-false}" = "true" ]; then
  echo ">> Seeding database"
  python scripts/seed.py
fi

exec "$@"

