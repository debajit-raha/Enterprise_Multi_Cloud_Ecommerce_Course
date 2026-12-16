package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.domain.OrderStatusHistory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Repository
public class JdbcOrderRepository implements OrderRepository {
    private static final String ORDER_COLUMNS = """
            id, customer_ref, status, total_amount_minor, currency, idempotency_key, request_hash,
            correlation_id, cancel_idempotency_key, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcOrderRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<Order> findById(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ?", orderId);
    }

    @Override
    public Optional<Order> findByIdForUpdate(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ? FOR UPDATE", orderId);
    }

    @Override
    public Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey) {
        return findOne("SELECT " + ORDER_COLUMNS
                + " FROM orders WHERE customer_ref = ? AND idempotency_key = ?", customerRef, idempotencyKey);
    }

    @Override
    public void insert(Order order, OutboxEvent event) {
        OffsetDateTime now = toOffsetDateTime(order.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO orders (
                            id, customer_ref, status, total_amount_minor, currency, idempotency_key,
                            request_hash, correlation_id, cancel_idempotency_key, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                order.id(), order.customerRef(), order.status().name(), order.totalAmountMinor(),
                order.currency(), order.idempotencyKey(), order.requestHash(), order.correlationId(),
                order.cancelIdempotencyKey(), now, toOffsetDateTime(order.updatedAt()), order.version());
        for (OrderLine line : order.lines()) {
            jdbcTemplate.update("""
                            INSERT INTO order_lines (
                                order_id, sku, quantity, unit_price_minor, currency, line_total_minor, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?)
                            """,
                    order.id(), line.sku(), line.quantity(), line.unitPriceMinor(), order.currency(),
                    line.lineTotalMinor(), now);
        }
        insertHistory(order.id(), order.status().name(), "CREATED", order.customerRef(), order.createdAt());
        insertOutbox(event);
    }

    @Override
    public void updateCancellation(Order order, OutboxEvent event, String reason, String actorRef) {
        int updated = jdbcTemplate.update("""
                        UPDATE orders
                        SET status = ?, cancel_idempotency_key = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                order.status().name(), order.cancelIdempotencyKey(), toOffsetDateTime(order.updatedAt()),
                order.version(), order.id(), order.version() - 1);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for order " + order.id());
        }
        insertHistory(order.id(), order.status().name(), reason, actorRef, order.updatedAt());
        insertOutbox(event);
    }

    @Override
    public void updateConfirmation(Order order, OutboxEvent event, String actorRef) {
        updateStatus(order, event, "CHECKOUT_CONFIRMED", actorRef);
    }

    @Override
    public void updateFailure(Order order, OutboxEvent event, String reason, String actorRef) {
        updateStatus(order, event, reason, actorRef);
    }

    private void updateStatus(Order order, OutboxEvent event, String reason, String actorRef) {
        int updated = jdbcTemplate.update("""
                        UPDATE orders
                        SET status = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                order.status().name(), toOffsetDateTime(order.updatedAt()),
                order.version(), order.id(), order.version() - 1);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for order " + order.id());
        }
        insertHistory(order.id(), order.status().name(), reason, actorRef, order.updatedAt());
        insertOutbox(event);
    }

    @Override
    public List<Order> search(
            String customerRef,
            OrderStatus status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorOrderId,
            int limit) {
        StringBuilder sql = new StringBuilder("SELECT " + ORDER_COLUMNS + " FROM orders WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (customerRef != null) {
            sql.append(" AND customer_ref = ?");
            args.add(customerRef);
        }
        if (status != null) {
            sql.append(" AND status = ?");
            args.add(status.name());
        }
        if (from != null) {
            sql.append(" AND created_at >= ?");
            args.add(toOffsetDateTime(from));
        }
        if (to != null) {
            sql.append(" AND created_at <= ?");
            args.add(toOffsetDateTime(to));
        }
        if (cursorCreatedAt != null && cursorOrderId != null) {
            sql.append(" AND (created_at, id) < (?, ?)");
            args.add(toOffsetDateTime(cursorCreatedAt));
            args.add(cursorOrderId);
        }
        sql.append(" ORDER BY created_at DESC, id DESC LIMIT ?");
        args.add(limit);
        List<OrderHeader> headers = jdbcTemplate.query(sql.toString(),
                (rs, rowNum) -> mapHeader(rs), args.toArray());
        List<Order> orders = new ArrayList<>();
        for (OrderHeader header : headers) {
            List<OrderLine> lines = jdbcTemplate.query("""
                            SELECT sku, quantity, unit_price_minor, line_total_minor
                            FROM order_lines WHERE order_id = ? ORDER BY id
                            """,
                    (rs, rowNum) -> new OrderLine(
                            rs.getString("sku"), rs.getInt("quantity"),
                            rs.getLong("unit_price_minor"), rs.getLong("line_total_minor")),
                    header.id());
            orders.add(header.toOrder(lines));
        }
        return orders;
    }

    @Override
    public List<OrderStatusHistory> findHistory(String orderId) {
        return jdbcTemplate.query("""
                        SELECT order_id, status, occurred_at, reason, actor_ref
                        FROM order_status_history
                        WHERE order_id = ?
                        ORDER BY occurred_at ASC, id ASC
                        """,
                (rs, rowNum) -> new OrderStatusHistory(
                        rs.getString("order_id"),
                        rs.getString("status"),
                        toInstant(rs.getObject("occurred_at", OffsetDateTime.class)),
                        rs.getString("reason"),
                        rs.getString("actor_ref")),
                orderId);
    }

    private void insertHistory(
            String orderId, String status, String reason, String actorRef, Instant occurredAt) {
        jdbcTemplate.update("""
                        INSERT INTO order_status_history (order_id, status, reason, actor_ref, occurred_at)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                orderId, status, truncate(reason, 128), truncate(actorRef, 128),
                toOffsetDateTime(occurredAt));
    }

    private static String truncate(String value, int max) {
        if (value == null || value.isBlank()) {
            return "UNKNOWN";
        }
        return value.length() <= max ? value : value.substring(0, max);
    }

    private Optional<Order> findOne(String sql, Object... args) {
        List<OrderHeader> headers = jdbcTemplate.query(sql, (rs, rowNum) -> mapHeader(rs), args);
        if (headers.isEmpty()) {
            return Optional.empty();
        }
        OrderHeader header = headers.getFirst();
        List<OrderLine> lines = jdbcTemplate.query("""
                        SELECT sku, quantity, unit_price_minor, line_total_minor
                        FROM order_lines
                        WHERE order_id = ?
                        ORDER BY id
                        """,
                (rs, rowNum) -> new OrderLine(
                        rs.getString("sku"),
                        rs.getInt("quantity"),
                        rs.getLong("unit_price_minor"),
                        rs.getLong("line_total_minor")),
                header.id());
        return Optional.of(header.toOrder(lines));
    }

    private static OrderHeader mapHeader(ResultSet rs) throws SQLException {
        return new OrderHeader(
                rs.getString("id"),
                rs.getString("customer_ref"),
                OrderStatus.valueOf(rs.getString("status")),
                rs.getLong("total_amount_minor"),
                rs.getString("currency"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                rs.getString("cancel_idempotency_key"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private void insertOutbox(OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO outbox (
                            id, event_id, event_type, aggregate_id, payload, headers, created_at
                        ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }

    private record OrderHeader(
            String id,
            String customerRef,
            OrderStatus status,
            long totalAmountMinor,
            String currency,
            String idempotencyKey,
            String requestHash,
            String correlationId,
            String cancelIdempotencyKey,
            Instant createdAt,
            Instant updatedAt,
            long version) {

        Order toOrder(List<OrderLine> lines) {
            return new Order(id, customerRef, status, totalAmountMinor, currency, idempotencyKey,
                    requestHash, correlationId, cancelIdempotencyKey, createdAt, updatedAt, version, lines);
        }
    }
}
