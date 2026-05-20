-- ─────────────────────────────────────────────────────────────
-- PostgreSQL Initialization Script
-- Runs once on first container start via docker-entrypoint-initdb.d
-- Alembic handles all schema migrations; this file only bootstraps
-- extensions and tunes system-level settings.
-- ─────────────────────────────────────────────────────────────

-- ── Extensions ────────────────────────────────────────────────
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";      -- UUID generation
CREATE EXTENSION IF NOT EXISTS "pg_trgm";        -- Trigram full-text search
CREATE EXTENSION IF NOT EXISTS "btree_gin";      -- GIN index support for standard types
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements"; -- Query performance tracking

-- ── Timezone ──────────────────────────────────────────────────
SET timezone = 'UTC';

-- ── Performance Tuning (persisted via ALTER SYSTEM) ───────────
-- Values tuned for a container with ~2 GB RAM allocation.
-- Adjust shared_buffers / effective_cache_size for larger hosts.

ALTER SYSTEM SET max_connections            = '200';
ALTER SYSTEM SET shared_buffers             = '256MB';
ALTER SYSTEM SET effective_cache_size       = '768MB';
ALTER SYSTEM SET maintenance_work_mem       = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = '0.9';
ALTER SYSTEM SET wal_buffers               = '16MB';
ALTER SYSTEM SET default_statistics_target = '100';
ALTER SYSTEM SET random_page_cost          = '1.1';   -- SSD-optimised
ALTER SYSTEM SET effective_io_concurrency  = '200';   -- SSD-optimised
ALTER SYSTEM SET work_mem                  = '4MB';
ALTER SYSTEM SET min_wal_size             = '1GB';
ALTER SYSTEM SET max_wal_size             = '4GB';

-- Enable pg_stat_statements for query monitoring
ALTER SYSTEM SET shared_preload_libraries  = 'pg_stat_statements';
ALTER SYSTEM SET pg_stat_statements.track  = 'all';

-- ── Application Role (least privilege) ────────────────────────
-- The main app user is already created via POSTGRES_USER env var.
-- Create a read-only analytics role for reporting queries.

DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'recruit_readonly') THEN
        CREATE ROLE recruit_readonly WITH LOGIN PASSWORD 'change-me-readonly-password';
    END IF;
END
$$;

-- ── Schema hints (Alembic will create tables) ─────────────────
-- GRANT SELECT ON ALL TABLES IN SCHEMA public TO recruit_readonly;
-- The GRANT above should be run after Alembic migrations complete.
-- Add it to your post-migration runbook or a separate SQL script.
