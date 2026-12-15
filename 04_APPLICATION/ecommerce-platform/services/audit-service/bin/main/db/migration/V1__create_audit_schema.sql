CREATE TABLE audit_event_dedup (
    event_id VARCHAR(128) PRIMARY KEY,
    record_id VARCHAR(64) NOT NULL UNIQUE,
    occurred_at TIMESTAMPTZ NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE audit_records (
    id VARCHAR(64) NOT NULL,
    event_id VARCHAR(128) NOT NULL,
    event_type VARCHAR(128) NOT NULL,
    event_version INTEGER NOT NULL CHECK (event_version >= 1),
    occurred_at TIMESTAMPTZ NOT NULL,
    producer VARCHAR(64) NOT NULL,
    aggregate_type VARCHAR(64) NOT NULL,
    aggregate_id VARCHAR(128) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    causation_id VARCHAR(128),
    traceparent VARCHAR(256),
    schema_subject VARCHAR(256) NOT NULL,
    payload JSONB NOT NULL,
    envelope JSONB NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (id, occurred_at)
) PARTITION BY RANGE (occurred_at);

CREATE TABLE audit_records_2026_11 PARTITION OF audit_records
    FOR VALUES FROM ('2026-11-01 00:00:00+00') TO ('2026-12-01 00:00:00+00');

CREATE TABLE audit_records_2026_12 PARTITION OF audit_records
    FOR VALUES FROM ('2026-12-01 00:00:00+00') TO ('2027-01-01 00:00:00+00');

CREATE TABLE audit_records_2027_01 PARTITION OF audit_records
    FOR VALUES FROM ('2027-01-01 00:00:00+00') TO ('2027-02-01 00:00:00+00');

CREATE TABLE audit_records_default PARTITION OF audit_records DEFAULT;

CREATE INDEX idx_audit_records_aggregate ON audit_records (aggregate_id, occurred_at DESC);
CREATE INDEX idx_audit_records_event_type ON audit_records (event_type, occurred_at DESC);
CREATE INDEX idx_audit_records_cursor ON audit_records (occurred_at DESC, id DESC);
CREATE INDEX idx_audit_records_event_id ON audit_records (event_id);

CREATE OR REPLACE FUNCTION prevent_audit_record_mutation() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'audit_records is append-only: % is not allowed', TG_OP;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_records_no_mutation
    BEFORE UPDATE OR DELETE ON audit_records
    FOR EACH ROW EXECUTE FUNCTION prevent_audit_record_mutation();

CREATE TRIGGER trg_audit_records_no_truncate
    BEFORE TRUNCATE ON audit_records
    FOR EACH STATEMENT EXECUTE FUNCTION prevent_audit_record_mutation();
