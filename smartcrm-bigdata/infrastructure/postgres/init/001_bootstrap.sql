CREATE SCHEMA IF NOT EXISTS crm;
CREATE SCHEMA IF NOT EXISTS audit;

CREATE TABLE IF NOT EXISTS audit.infrastructure_probe (
    id BIGSERIAL PRIMARY KEY,
    probe_value TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE audit.infrastructure_probe IS 'Non-business table used by Sprint 1 health and persistence tests.';

