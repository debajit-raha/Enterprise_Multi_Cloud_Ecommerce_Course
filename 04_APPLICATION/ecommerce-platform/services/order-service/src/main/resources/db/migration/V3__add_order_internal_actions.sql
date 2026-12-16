-- Local actor audit trail for service-to-service internal order endpoints.
-- Stores pseudonymous service actor and reason codes only (no tokens, secrets or PII payload).
CREATE TABLE order_internal_actions (
    id UUID PRIMARY KEY,
    order_id VARCHAR(64) NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    action VARCHAR(64) NOT NULL,
    actor_ref VARCHAR(128) NOT NULL,
    actor_subject VARCHAR(128) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    reason VARCHAR(128),
    outcome VARCHAR(64) NOT NULL,
    detail VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_internal_action_type CHECK (action IN ('ORDER_REFERENCE_READ', 'ORDER_COMPENSATE'))
);

CREATE INDEX idx_order_internal_actions_order ON order_internal_actions (order_id, created_at DESC);
