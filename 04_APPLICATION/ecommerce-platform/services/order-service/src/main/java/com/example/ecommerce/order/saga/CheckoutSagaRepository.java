package com.example.ecommerce.order.saga;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;

@Repository
public class CheckoutSagaRepository {
    private static final String COLUMNS = """
            order_id, status, reservation_id, payment_id, failure_reason, failed_step, last_error,
            created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public CheckoutSagaRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public void insertIfAbsent(String orderId, Instant now) {
        OffsetDateTime timestamp = toOffsetDateTime(now);
        // ON CONFLICT makes idempotent POST /v1/orders replay safe without creating a second saga.
        jdbcTemplate.update("""
                        INSERT INTO checkout_sagas (
                            order_id, status, created_at, updated_at, version
                        ) VALUES (?, 'STARTED', ?, ?, 0)
                        ON CONFLICT (order_id) DO NOTHING
                        """,
                orderId, timestamp, timestamp);
    }

    public Optional<CheckoutSaga> find(String orderId) {
        List<CheckoutSaga> rows = jdbcTemplate.query(
                "SELECT " + COLUMNS + " FROM checkout_sagas WHERE order_id = ?",
                (rs, rowNum) -> map(rs), orderId);
        return rows.stream().findFirst();
    }

    public void update(CheckoutSaga saga, long expectedVersion) {
        int updated = jdbcTemplate.update("""
                        UPDATE checkout_sagas
                        SET status = ?, reservation_id = ?, payment_id = ?, failure_reason = ?,
                            failed_step = ?, last_error = ?, updated_at = ?, version = ?
                        WHERE order_id = ? AND version = ?
                        """,
                saga.status().name(), saga.reservationId(), saga.paymentId(), saga.failureReason(),
                saga.failedStep(), saga.lastError(), toOffsetDateTime(saga.updatedAt()), saga.version(),
                saga.orderId(), expectedVersion);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for checkout saga "
                    + saga.orderId());
        }
    }

    private static CheckoutSaga map(ResultSet rs) throws SQLException {
        return new CheckoutSaga(
                rs.getString("order_id"),
                CheckoutSagaStatus.valueOf(rs.getString("status")),
                rs.getString("reservation_id"),
                rs.getString("payment_id"),
                rs.getString("failure_reason"),
                rs.getString("failed_step"),
                rs.getString("last_error"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
