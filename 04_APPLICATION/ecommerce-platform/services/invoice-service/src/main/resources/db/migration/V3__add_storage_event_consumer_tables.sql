-- Durable storage-event dedup/retry/DLQ ledger. Stores metadata only; never document bytes.
CREATE TABLE storage_events (
    id UUID PRIMARY KEY,
    event_id VARCHAR(128) NOT NULL UNIQUE,
    event_type VARCHAR(128) NOT NULL,
    invoice_id VARCHAR(64),
    object_key VARCHAR(512),
    bucket VARCHAR(255),
    etag VARCHAR(128),
    size_bytes BIGINT,
    content_type VARCHAR(128),
    status VARCHAR(32) NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error VARCHAR(1000),
    received_at TIMESTAMPTZ NOT NULL,
    processed_at TIMESTAMPTZ NULL,
    CONSTRAINT ck_storage_events_status CHECK (
        status IN ('RECEIVED', 'PROCESSED', 'QUARANTINED', 'RETRY_PENDING', 'DEAD_LETTERED')
    )
);

CREATE INDEX idx_storage_events_status ON storage_events (status, received_at);
CREATE INDEX idx_storage_events_invoice ON storage_events (invoice_id);
