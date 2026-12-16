package com.example.ecommerce.payment.repository;

import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentStatus;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.OutboxEvent;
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
public class JdbcPaymentRepository implements PaymentRepository {
    private static final String PAYMENT_COLUMNS = """
            id, order_id, idempotency_key, request_hash, provider, provider_reference,
            amount_minor, refunded_amount_minor, currency, status, failure_reason,
            correlation_id, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcPaymentRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<PaymentTransaction> findById(String paymentId) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS + " FROM payment_transactions WHERE id = ?", paymentId);
    }

    @Override
    public Optional<PaymentTransaction> findByIdForUpdate(String paymentId) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS
                + " FROM payment_transactions WHERE id = ? FOR UPDATE", paymentId);
    }

    @Override
    public Optional<PaymentTransaction> findByProviderReferenceForUpdate(
            String provider, String providerReference) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS
                + " FROM payment_transactions WHERE provider = ? AND provider_reference = ? FOR UPDATE",
                provider, providerReference);
    }

    @Override
    public Optional<PaymentTransaction> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS
                + " FROM payment_transactions WHERE order_id = ? AND idempotency_key = ?",
                orderId, idempotencyKey);
    }

    @Override
    public Optional<PaymentRefund> findRefundByIdempotencyKey(String idempotencyKey) {
        List<PaymentRefund> refunds = jdbcTemplate.query("""
                        SELECT id, payment_id, amount_minor, reason, idempotency_key, request_hash,
                               provider_refund_reference, correlation_id, created_at
                        FROM payment_refunds WHERE idempotency_key = ?
                        """,
                (rs, rowNum) -> new PaymentRefund(
                        rs.getString("id"),
                        rs.getString("payment_id"),
                        rs.getLong("amount_minor"),
                        rs.getString("reason"),
                        rs.getString("idempotency_key"),
                        rs.getString("request_hash"),
                        rs.getString("provider_refund_reference"),
                        rs.getString("correlation_id"),
                        toInstant(rs.getObject("created_at", OffsetDateTime.class))),
                idempotencyKey);
        return refunds.stream().findFirst();
    }

    @Override
    public void insert(PaymentTransaction payment, List<OutboxEvent> events) {
        OffsetDateTime now = toOffsetDateTime(payment.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO payment_transactions (
                            id, order_id, idempotency_key, request_hash, provider, provider_reference,
                            amount_minor, refunded_amount_minor, currency, status, failure_reason,
                            correlation_id, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                payment.id(), payment.orderId(), payment.idempotencyKey(), payment.requestHash(),
                payment.provider(), payment.providerReference(), payment.amountMinor(),
                payment.refundedAmountMinor(), payment.currency(), payment.status().name(),
                payment.failureReason(), payment.correlationId(), now,
                toOffsetDateTime(payment.updatedAt()), payment.version());
        insertOutboxEvents(events);
    }

    @Override
    public void update(PaymentTransaction payment, List<OutboxEvent> events) {
        int rows = jdbcTemplate.update("""
                        UPDATE payment_transactions
                        SET provider_reference = ?, refunded_amount_minor = ?, status = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                payment.providerReference(), payment.refundedAmountMinor(), payment.status().name(),
                payment.failureReason(), toOffsetDateTime(payment.updatedAt()), payment.version(),
                payment.id(), payment.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for payment " + payment.id());
        }
        insertOutboxEvents(events);
    }

    @Override
    public void insertRefund(PaymentRefund refund, PaymentTransaction payment, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO payment_refunds (
                            id, payment_id, amount_minor, reason, idempotency_key, request_hash,
                            provider_refund_reference, correlation_id, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                refund.id(), refund.paymentId(), refund.amountMinor(), refund.reason(),
                refund.idempotencyKey(), refund.requestHash(), refund.providerRefundReference(),
                refund.correlationId(), toOffsetDateTime(refund.createdAt()));
        update(payment, List.of(event));
    }

    private Optional<PaymentTransaction> queryPayment(String sql, Object... args) {
        List<PaymentTransaction> payments = jdbcTemplate.query(sql,
                (rs, rowNum) -> mapPayment(rs), args);
        return payments.stream().findFirst();
    }

    private static PaymentTransaction mapPayment(ResultSet rs) throws SQLException {
        return new PaymentTransaction(
                rs.getString("id"),
                rs.getString("order_id"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("provider"),
                rs.getString("provider_reference"),
                rs.getLong("amount_minor"),
                rs.getLong("refunded_amount_minor"),
                rs.getString("currency"),
                PaymentStatus.valueOf(rs.getString("status")),
                rs.getString("failure_reason"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private void insertOutboxEvents(List<OutboxEvent> events) {
        for (OutboxEvent event : events) {
            jdbcTemplate.update("""
                            INSERT INTO outbox (
                                id, event_id, event_type, aggregate_id, payload, headers, created_at
                            ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                            """,
                    event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                    event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
        }
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
