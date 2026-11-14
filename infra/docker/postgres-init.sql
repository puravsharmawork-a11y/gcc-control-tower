-- =============================================================================
-- GCC Control Tower — PostgreSQL initialisation script
-- Runs once when the postgres container is first created.
-- =============================================================================

-- Useful extensions ---------------------------------------------------------

-- UUID generation (uuid_generate_v4())
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Cryptographic functions (crypt, gen_salt) for password hashing fallback
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Trigram-based fuzzy text search (pg_trgm) for fast ILIKE / similarity queries
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Case-insensitive text type (useful for email fields)
CREATE EXTENSION IF NOT EXISTS "citext";

-- Additional statistics for the query planner
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Schemas --------------------------------------------------------------------

-- Application schema (all application tables live here)
CREATE SCHEMA IF NOT EXISTS app;

-- Dagster metadata schema (Dagster will manage this itself)
CREATE SCHEMA IF NOT EXISTS dagster;

-- dbt audit schema
CREATE SCHEMA IF NOT EXISTS dbt_audit;

-- Grants ---------------------------------------------------------------------

-- Ensure the app user owns the schemas it needs
GRANT ALL PRIVILEGES ON SCHEMA app TO gcc_user;
GRANT USAGE ON SCHEMA dagster TO gcc_user;
GRANT ALL PRIVILEGES ON SCHEMA dbt_audit TO gcc_user;

-- Default privileges: future tables in app schema accessible to app user
ALTER DEFAULT PRIVILEGES IN SCHEMA app GRANT ALL ON TABLES TO gcc_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA app GRANT ALL ON SEQUENCES TO gcc_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA app GRANT EXECUTE ON FUNCTIONS TO gcc_user;

-- Utility function: auto-update updated_at column -------------------------

CREATE OR REPLACE FUNCTION app.set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Read-only role used by BI tools / dbt grants (login disabled until a password is set).
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'readonly_user') THEN
        CREATE ROLE readonly_user NOLOGIN;
    END IF;
END
$$;
