#!/bin/sh
set -eu

echo "Waiting for database migrations to become available..."

ATTEMPTS=0
MAX_ATTEMPTS=30

until alembic upgrade head; do
  ATTEMPTS=$((ATTEMPTS + 1))
  if [ "$ATTEMPTS" -ge "$MAX_ATTEMPTS" ]; then
    echo "Alembic migration failed after $MAX_ATTEMPTS attempts."
    exit 1
  fi
  echo "Database not ready yet. Retrying in 2s..."
  sleep 2
done

exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
