-- Audit archive integrity/retention metadata. Audit record tables remain append-only;
-- archiving only reads rows and optionally detaches/drops a fully verified old partition.
CREATE TABLE audit_archive_runs (
    id UUID PRIMARY KEY,
    partition_name VARCHAR(128) NOT NULL,
    object_key VARCHAR(512) NOT NULL,
    row_count BIGINT NOT NULL CHECK (row_count >= 0),
    sha256 CHAR(64) NOT NULL,
    status VARCHAR(32) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ NULL,
    last_error VARCHAR(1000),
    CONSTRAINT ck_audit_archive_status CHECK (status IN ('VERIFIED', 'DROPPED', 'FAILED'))
);

CREATE INDEX idx_audit_archive_runs_created ON audit_archive_runs (created_at DESC);
