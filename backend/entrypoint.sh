#!/bin/bash
set -e

echo "=== Starting Customer Churn & Price Elasticity Backend Container ==="

# Wait for PostgreSQL database readiness
echo "Waiting for PostgreSQL database to be ready..."
python -c "
import time, os, psycopg
db_url = os.getenv('DATABASE_URL', 'postgresql+psycopg://postgres:postgres@postgres:5432/churn_engine')
# Convert alchemy URL format to psycopg format if needed
psycopg_url = db_url.replace('postgresql+psycopg://', 'postgresql://')
if psycopg_url.startswith('postgres://'):
    psycopg_url = psycopg_url.replace('postgres://', 'postgresql://', 1)
for i in range(30):
    try:
        conn = psycopg.connect(psycopg_url)
        conn.close()
        print('PostgreSQL database connection successful!')
        break
    except Exception as e:
        print(f'Waiting for PostgreSQL... ({i+1}/30) - {e}')
        time.sleep(2)
"

# Run Alembic Database Migrations
echo "Running Alembic database schema migrations..."
alembic upgrade head

# Run Idempotent CSV Data Ingestion
echo "Running initial database CSV data loader..."
python -m database.loader

# Start FastAPI Uvicorn Server
PORT="${PORT:-8000}"
echo "Starting FastAPI Uvicorn application server on 0.0.0.0:${PORT}..."
exec uvicorn backend.main:app --host 0.0.0.0 --port "${PORT}"

