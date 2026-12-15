CREATE TABLE notification_contacts (
    customer_ref VARCHAR(128) PRIMARY KEY,
    email VARCHAR(256) NOT NULL,
    display_name VARCHAR(128) NOT NULL,
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE notification_attempts (
    id VARCHAR(64) PRIMARY KEY,
    event_id VARCHAR(128) NOT NULL UNIQUE,
    event_type VARCHAR(128) NOT NULL,
    aggregate_type VARCHAR(64) NOT NULL,
    aggregate_id VARCHAR(128) NOT NULL,
    customer_ref VARCHAR(128),
    channel VARCHAR(32) NOT NULL,
    template_ref VARCHAR(128) NOT NULL,
    target_ref VARCHAR(256) NOT NULL,
    status VARCHAR(32) NOT NULL,
    failure_reason VARCHAR(64),
    attempts INTEGER NOT NULL CHECK (attempts >= 0),
    correlation_id VARCHAR(128) NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL,
    sent_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT ck_notification_channel CHECK (channel IN ('EMAIL')),
    CONSTRAINT ck_notification_status CHECK (status IN ('SENT', 'FAILED'))
);

CREATE INDEX idx_notification_attempts_status ON notification_attempts (status, created_at DESC);
CREATE INDEX idx_notification_attempts_customer ON notification_attempts (customer_ref);
CREATE INDEX idx_notification_attempts_cursor ON notification_attempts (created_at DESC, id DESC);

CREATE TABLE outbox (
    id UUID PRIMARY KEY,
    event_id UUID NOT NULL UNIQUE,
    event_type TEXT NOT NULL,
    aggregate_id TEXT NOT NULL,
    payload JSONB NOT NULL,
    headers JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    published_at TIMESTAMPTZ NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT NULL
);

CREATE INDEX idx_outbox_unpublished ON outbox (created_at) WHERE published_at IS NULL;
