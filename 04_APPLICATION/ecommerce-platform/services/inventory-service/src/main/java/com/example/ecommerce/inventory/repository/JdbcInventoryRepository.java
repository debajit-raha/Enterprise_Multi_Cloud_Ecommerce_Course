package com.example.ecommerce.inventory.repository;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.ReservationStatus;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Repository
public class JdbcInventoryRepository implements InventoryRepository {
    private final JdbcTemplate jdbcTemplate;

    public JdbcInventoryRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<StockItem> findStockItem(String sku) {
        return queryStockItem("SELECT sku, on_hand_quantity, reserved_quantity, version, updated_at"
                + " FROM stock_items WHERE sku = ?", sku);
    }

    @Override
    public Optional<StockItem> findStockItemForUpdate(String sku) {
        return queryStockItem("SELECT sku, on_hand_quantity, reserved_quantity, version, updated_at"
                + " FROM stock_items WHERE sku = ? FOR UPDATE", sku);
    }

    @Override
    public void insertStockItem(StockItem item) {
        jdbcTemplate.update("""
                        INSERT INTO stock_items (
                            sku, on_hand_quantity, reserved_quantity, version, updated_at
                        ) VALUES (?, ?, ?, ?, ?)
                        """,
                item.sku(), item.onHandQuantity(), item.reservedQuantity(), item.version(),
                toOffsetDateTime(item.updatedAt()));
    }

    @Override
    public void updateStockItem(StockItem updated, long expectedVersion) {
        int rows = jdbcTemplate.update("""
                        UPDATE stock_items
                        SET on_hand_quantity = ?, reserved_quantity = ?, version = ?, updated_at = ?
                        WHERE sku = ? AND version = ?
                        """,
                updated.onHandQuantity(), updated.reservedQuantity(), updated.version(),
                toOffsetDateTime(updated.updatedAt()), updated.sku(), expectedVersion);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for stock item " + updated.sku());
        }
    }

    @Override
    public Optional<Reservation> findReservationByIdempotencyKey(String orderId, String idempotencyKey) {
        return queryReservation("""
                SELECT id, order_id, status, idempotency_key, request_hash, correlation_id,
                       expires_at, created_at, updated_at, version
                FROM reservations
                WHERE order_id = ? AND idempotency_key = ?
                """, orderId, idempotencyKey);
    }

    @Override
    public Optional<Reservation> findReservationForUpdate(String reservationId) {
        return queryReservation("""
                SELECT id, order_id, status, idempotency_key, request_hash, correlation_id,
                       expires_at, created_at, updated_at, version
                FROM reservations
                WHERE id = ?
                FOR UPDATE
                """, reservationId);
    }

    @Override
    public Optional<String> findNextExpiredHeldForUpdate(Instant now) {
        List<String> ids = jdbcTemplate.query("""
                        SELECT id FROM reservations
                        WHERE status = 'HELD' AND expires_at <= ?
                        ORDER BY expires_at ASC
                        LIMIT 1
                        FOR UPDATE SKIP LOCKED
                        """,
                (rs, rowNum) -> rs.getString("id"), toOffsetDateTime(now));
        return ids.stream().findFirst();
    }

    @Override
    public void insertReservation(Reservation reservation, List<OutboxEvent> events) {
        OffsetDateTime now = toOffsetDateTime(reservation.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO reservations (
                            id, order_id, status, idempotency_key, request_hash, correlation_id,
                            expires_at, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                reservation.id(), reservation.orderId(), reservation.status().name(),
                reservation.idempotencyKey(), reservation.requestHash(), reservation.correlationId(),
                toOffsetDateTime(reservation.expiresAt()), now, toOffsetDateTime(reservation.updatedAt()),
                reservation.version());
        for (ReservationLine line : reservation.lines()) {
            jdbcTemplate.update("""
                            INSERT INTO reservation_lines (reservation_id, sku, quantity, created_at)
                            VALUES (?, ?, ?, ?)
                            """,
                    reservation.id(), line.sku(), line.quantity(), now);
        }
        insertOutboxEvents(events);
    }

    @Override
    public void updateReservation(Reservation reservation, List<OutboxEvent> events) {
        int rows = jdbcTemplate.update("""
                        UPDATE reservations
                        SET status = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                reservation.status().name(), toOffsetDateTime(reservation.updatedAt()),
                reservation.version(), reservation.id(), reservation.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for reservation " + reservation.id());
        }
        insertOutboxEvents(events);
    }

    @Override
    public Optional<StockAdjustment> findAdjustmentByIdempotencyKey(String idempotencyKey) {
        List<StockAdjustment> adjustments = jdbcTemplate.query("""
                        SELECT id, sku, delta, reason, actor_ref, idempotency_key, request_hash,
                               correlation_id, created_at
                        FROM stock_adjustments
                        WHERE idempotency_key = ?
                        """,
                (rs, rowNum) -> mapAdjustment(rs), idempotencyKey);
        return adjustments.stream().findFirst();
    }

    @Override
    public void insertAdjustment(StockAdjustment adjustment, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO stock_adjustments (
                            id, sku, delta, reason, actor_ref, idempotency_key, request_hash,
                            correlation_id, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                adjustment.id(), adjustment.sku(), adjustment.delta(), adjustment.reason(),
                adjustment.actorRef(), adjustment.idempotencyKey(), adjustment.requestHash(),
                adjustment.correlationId(), toOffsetDateTime(adjustment.createdAt()));
        insertOutboxEvents(List.of(event));
    }

    private Optional<StockItem> queryStockItem(String sql, String sku) {
        List<StockItem> items = jdbcTemplate.query(sql,
                (rs, rowNum) -> new StockItem(
                        rs.getString("sku"),
                        rs.getInt("on_hand_quantity"),
                        rs.getInt("reserved_quantity"),
                        rs.getLong("version"),
                        toInstant(rs.getObject("updated_at", OffsetDateTime.class))),
                sku);
        return items.stream().findFirst();
    }

    private Optional<Reservation> queryReservation(String sql, Object... args) {
        List<ReservationHeader> headers = jdbcTemplate.query(sql,
                (rs, rowNum) -> mapReservationHeader(rs), args);
        if (headers.isEmpty()) {
            return Optional.empty();
        }
        ReservationHeader header = headers.getFirst();
        List<ReservationLine> lines = jdbcTemplate.query("""
                        SELECT sku, quantity FROM reservation_lines
                        WHERE reservation_id = ? ORDER BY sku
                        """,
                (rs, rowNum) -> new ReservationLine(rs.getString("sku"), rs.getInt("quantity")),
                header.id());
        return Optional.of(header.toReservation(lines));
    }

    private static ReservationHeader mapReservationHeader(ResultSet rs) throws SQLException {
        return new ReservationHeader(
                rs.getString("id"),
                rs.getString("order_id"),
                ReservationStatus.valueOf(rs.getString("status")),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("expires_at", OffsetDateTime.class)),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static StockAdjustment mapAdjustment(ResultSet rs) throws SQLException {
        return new StockAdjustment(
                rs.getObject("id", UUID.class),
                rs.getString("sku"),
                rs.getInt("delta"),
                rs.getString("reason"),
                rs.getString("actor_ref"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)));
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

    private record ReservationHeader(
            String id,
            String orderId,
            ReservationStatus status,
            String idempotencyKey,
            String requestHash,
            String correlationId,
            Instant expiresAt,
            Instant createdAt,
            Instant updatedAt,
            long version) {

        Reservation toReservation(List<ReservationLine> lines) {
            return new Reservation(id, orderId, status, idempotencyKey, requestHash, correlationId,
                    expiresAt, createdAt, updatedAt, version, lines);
        }
    }
}
