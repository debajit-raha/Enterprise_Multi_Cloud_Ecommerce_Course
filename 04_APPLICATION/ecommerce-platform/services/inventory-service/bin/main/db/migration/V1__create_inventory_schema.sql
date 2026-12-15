CREATE TABLE stock_items (
    sku VARCHAR(128) PRIMARY KEY,
    on_hand_quantity INTEGER NOT NULL CHECK (on_hand_quantity >= 0),
    reserved_quantity INTEGER NOT NULL DEFAULT 0 CHECK (reserved_quantity >= 0),
    version BIGINT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_stock_reserved_le_on_hand CHECK (reserved_quantity <= on_hand_quantity)
);

CREATE TABLE reservations (
    id VARCHAR(64) PRIMARY KEY,
    order_id VARCHAR(128) NOT NULL,
    status VARCHAR(32) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT uq_reservations_order_idem UNIQUE (order_id, idempotency_key),
    CONSTRAINT ck_reservations_status CHECK (status IN ('HELD', 'COMMITTED', 'RELEASED'))
);

CREATE TABLE reservation_lines (
    id BIGSERIAL PRIMARY KEY,
    reservation_id VARCHAR(64) NOT NULL REFERENCES reservations (id) ON DELETE CASCADE,
    sku VARCHAR(128) NOT NULL REFERENCES stock_items (sku),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    created_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT uq_reservation_lines_res_sku UNIQUE (reservation_id, sku)
);

CREATE INDEX idx_reservation_lines_reservation_id ON reservation_lines (reservation_id);
CREATE INDEX idx_reservations_status_expires ON reservations (status, expires_at);
CREATE INDEX idx_reservations_order_id ON reservations (order_id);

CREATE TABLE stock_adjustments (
    id UUID PRIMARY KEY,
    sku VARCHAR(128) NOT NULL REFERENCES stock_items (sku),
    delta INTEGER NOT NULL CHECK (delta <> 0),
    reason VARCHAR(64) NOT NULL,
    actor_ref VARCHAR(128) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL UNIQUE,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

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
