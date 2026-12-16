package com.example.ecommerce.notification.outbox;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.Timestamp;
import java.time.Instant;
import java.util.List;
import java.util.UUID;

@Repository
public class OutboxRepository {
    private final JdbcTemplate jdbcTemplate;

    public OutboxRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    // FOR UPDATE SKIP LOCKED lets multiple relay instances claim disjoint due rows when called inside a transaction.
    // Locking prevents duplicate publishers; a publish-then-commit crash can still redeliver and consumers dedupe by eventId.
    public List<OutboxMessage> findDue(int limit, int maxAttempts) {
        return jdbcTemplate.query("""
                SELECT id, event_id, event_type, aggregate_id, payload::text, headers::text,
                       created_at, attempts
                FROM outbox
                WHERE published_at IS NULL AND attempts < ?
                ORDER BY created_at ASC
                LIMIT ?
                FOR UPDATE SKIP LOCKED
                """,
                (rs, rowNum) -> new OutboxMessage(
                        UUID.fromString(rs.getString("id")),
                        UUID.fromString(rs.getString("event_id")),
                        rs.getString("event_type"),
                        rs.getString("aggregate_id"),
                        rs.getString("payload"),
                        rs.getString("headers"),
                        rs.getTimestamp("created_at").toInstant(),
                        rs.getInt("attempts")),
                maxAttempts, limit);
    }

    // Only unpublished rows are updated, keeping the mark idempotent if a row was already finalized.
    public void markPublished(UUID id, Instant publishedAt) {
        jdbcTemplate.update(
                "UPDATE outbox SET published_at = ?, last_error = NULL "
                        + "WHERE id = ? AND published_at IS NULL",
                Timestamp.from(publishedAt), id);
    }

    // Error text is truncated to avoid unbounded database growth from large stack/message strings.
    public void markFailed(UUID id, String error) {
        jdbcTemplate.update(
                "UPDATE outbox SET attempts = attempts + 1, last_error = ? "
                        + "WHERE id = ? AND published_at IS NULL",
                truncate(error), id);
    }

    private static String truncate(String value) {
        if (value == null) {
            return "unknown error";
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }
}
