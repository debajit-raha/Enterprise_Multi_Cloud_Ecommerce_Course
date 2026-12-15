package com.example.ecommerce.notification.repository;

import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.domain.NotificationStatus;
import com.example.ecommerce.notification.outbox.OutboxEvent;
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
public class JdbcNotificationRepository implements NotificationRepository {
    private static final String ATTEMPT_COLUMNS = """
            id, event_id, event_type, aggregate_type, aggregate_id, customer_ref, channel,
            template_ref, target_ref, status, failure_reason, attempts, correlation_id,
            occurred_at, sent_at, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcNotificationRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<NotificationAttempt> findById(String notificationId) {
        List<NotificationAttempt> rows = jdbcTemplate.query(
                "SELECT " + ATTEMPT_COLUMNS + " FROM notification_attempts WHERE id = ?",
                (rs, rowNum) -> mapAttempt(rs), notificationId);
        return rows.stream().findFirst();
    }

    @Override
    public Optional<NotificationAttempt> findByEventId(String eventId) {
        List<NotificationAttempt> rows = jdbcTemplate.query(
                "SELECT " + ATTEMPT_COLUMNS + " FROM notification_attempts WHERE event_id = ?",
                (rs, rowNum) -> mapAttempt(rs), eventId);
        return rows.stream().findFirst();
    }

    @Override
    public Optional<NotificationContact> findContact(String customerRef) {
        List<NotificationContact> rows = jdbcTemplate.query("""
                        SELECT customer_ref, email, display_name, enabled, updated_at
                        FROM notification_contacts WHERE customer_ref = ?
                        """,
                (rs, rowNum) -> new NotificationContact(
                        rs.getString("customer_ref"),
                        rs.getString("email"),
                        rs.getString("display_name"),
                        rs.getBoolean("enabled"),
                        toInstant(rs.getObject("updated_at", OffsetDateTime.class))),
                customerRef);
        return rows.stream().findFirst();
    }

    @Override
    public void insert(NotificationAttempt attempt, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO notification_attempts (
                            id, event_id, event_type, aggregate_type, aggregate_id, customer_ref,
                            channel, template_ref, target_ref, status, failure_reason, attempts,
                            correlation_id, occurred_at, sent_at, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                attempt.id(), attempt.eventId(), attempt.eventType(), attempt.aggregateType(),
                attempt.aggregateId(), attempt.customerRef(), attempt.channel(), attempt.templateRef(),
                attempt.targetRef(), attempt.status().name(), attempt.failureReason(), attempt.attempts(),
                attempt.correlationId(), toOffsetDateTime(attempt.occurredAt()),
                toOffsetDateTime(attempt.sentAt()), toOffsetDateTime(attempt.createdAt()),
                toOffsetDateTime(attempt.updatedAt()), attempt.version());
        jdbcTemplate.update("""
                        INSERT INTO outbox (
                            id, event_id, event_type, aggregate_id, payload, headers, created_at
                        ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
    }

    @Override
    public List<NotificationAttempt> search(
            String status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorId,
            int limit) {
        StringBuilder sql = new StringBuilder("SELECT ").append(ATTEMPT_COLUMNS)
                .append(" FROM notification_attempts WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (status != null) {
            sql.append(" AND status = ?");
            args.add(status);
        }
        if (from != null) {
            sql.append(" AND created_at >= ?");
            args.add(toOffsetDateTime(from));
        }
        if (to != null) {
            sql.append(" AND created_at <= ?");
            args.add(toOffsetDateTime(to));
        }
        if (cursorCreatedAt != null && cursorId != null) {
            sql.append(" AND (created_at, id) < (?, ?)");
            args.add(toOffsetDateTime(cursorCreatedAt));
            args.add(cursorId);
        }
        sql.append(" ORDER BY created_at DESC, id DESC LIMIT ?");
        args.add(limit);
        return jdbcTemplate.query(sql.toString(), (rs, rowNum) -> mapAttempt(rs), args.toArray());
    }

    private static NotificationAttempt mapAttempt(ResultSet rs) throws SQLException {
        return new NotificationAttempt(
                rs.getString("id"),
                rs.getString("event_id"),
                rs.getString("event_type"),
                rs.getString("aggregate_type"),
                rs.getString("aggregate_id"),
                rs.getString("customer_ref"),
                rs.getString("channel"),
                rs.getString("template_ref"),
                rs.getString("target_ref"),
                NotificationStatus.valueOf(rs.getString("status")),
                rs.getString("failure_reason"),
                rs.getInt("attempts"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("occurred_at", OffsetDateTime.class)),
                toInstant(rs.getObject("sent_at", OffsetDateTime.class)),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return instant == null ? null : OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
