-- Checkout saga state is owned by order-service. Each row tracks the synchronous
-- orchestrator's progress and enough identifiers to resume/compensate safely.
CREATE TABLE checkout_sagas (
    order_id VARCHAR(64) PRIMARY KEY REFERENCES orders (id) ON DELETE CASCADE,
    status VARCHAR(32) NOT NULL,
    reservation_id VARCHAR(128),
    payment_id VARCHAR(128),
    failure_reason VARCHAR(128),
    failed_step VARCHAR(64),
    last_error VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT ck_checkout_saga_status CHECK (
        status IN ('STARTED', 'INVENTORY_RESERVED', 'PAYMENT_AUTHORIZED', 'COMPLETED',
                   'COMPENSATING', 'COMPENSATED', 'FAILED')
    )
);

CREATE INDEX idx_checkout_sagas_status_updated ON checkout_sagas (status, updated_at);
