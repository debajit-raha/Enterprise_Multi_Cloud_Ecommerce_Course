-- Retry scheduling/DLQ and provider delivery-receipt reconciliation support.
ALTER TABLE notification_attempts ADD COLUMN next_attempt_at TIMESTAMPTZ NULL;
ALTER TABLE notification_attempts DROP CONSTRAINT ck_notification_status;
ALTER TABLE notification_attempts ADD CONSTRAINT ck_notification_status CHECK (status IN ('SENT', 'FAILED', 'DEAD_LETTERED'));
CREATE INDEX idx_notification_attempts_retry ON notification_attempts (next_attempt_at, created_at)
    WHERE status = 'FAILED';

CREATE TABLE notification_dlq (
    notification_id VARCHAR(64) PRIMARY KEY REFERENCES notification_attempts (id) ON DELETE CASCADE,
    event_id VARCHAR(128) NOT NULL,
    reason VARCHAR(64) NOT NULL,
    attempts INTEGER NOT NULL,
    last_error VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE notification_receipt_events (
    provider VARCHAR(64) NOT NULL,
    event_id VARCHAR(128) NOT NULL,
    notification_id VARCHAR(64) NOT NULL,
    outcome VARCHAR(64) NOT NULL,
    received_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (provider, event_id)
);
