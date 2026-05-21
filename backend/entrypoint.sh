#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."
python wait_for_db.py

echo "Running database migrations..."
alembic upgrade head

echo "Seeding database..."
python seed.py

echo "Starting application..."
exec "$@"
