-- Analytics read models are written by Flink jobs in the target architecture (ADR-0016).
-- analytics-service only reads these tables; there is no write API in this service.

CREATE TABLE sales_daily (
    day DATE NOT NULL,
    currency CHAR(3) NOT NULL,
    order_count BIGINT NOT NULL CHECK (order_count >= 0),
    gross_minor BIGINT NOT NULL CHECK (gross_minor >= 0),
    updated_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (day, currency),
    CONSTRAINT ck_sales_daily_currency CHECK (currency ~ '^[A-Z]{3}$')
);

CREATE INDEX idx_sales_daily_currency_day ON sales_daily (currency, day);

CREATE TABLE order_rate (
    minute TIMESTAMPTZ NOT NULL PRIMARY KEY,
    order_count BIGINT NOT NULL CHECK (order_count >= 0),
    updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE failure_signals (
    day DATE NOT NULL,
    source VARCHAR(32) NOT NULL,
    reason_code VARCHAR(64) NOT NULL,
    failure_count BIGINT NOT NULL CHECK (failure_count >= 0),
    updated_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (day, source, reason_code),
    CONSTRAINT ck_failure_source CHECK (source IN ('PAYMENT', 'INVOICE', 'INVENTORY'))
);

CREATE INDEX idx_failure_signals_day ON failure_signals (day);
