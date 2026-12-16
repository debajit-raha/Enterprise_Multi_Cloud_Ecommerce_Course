-- Append-only transition history for order read API (GET /v1/orders/{orderId}/history).
CREATE TABLE order_status_history (
    id BIGSERIAL PRIMARY KEY,
    order_id VARCHAR(64) NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    status VARCHAR(32) NOT NULL,
    reason VARCHAR(128) NOT NULL,
    actor_ref VARCHAR(128) NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_order_history_status CHECK (
        status IN ('PENDING_PAYMENT', 'CONFIRMED', 'FULFILLING', 'COMPLETED', 'FAILED', 'CANCELLED')
    )
);

CREATE INDEX idx_order_history_order ON order_status_history (order_id, occurred_at, id);

INSERT INTO order_status_history (order_id, status, reason, actor_ref, occurred_at)
SELECT id, status, 'BACKFILL', 'SYSTEM', created_at FROM orders;
