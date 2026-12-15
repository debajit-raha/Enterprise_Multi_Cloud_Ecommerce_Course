package com.example.ecommerce.audit.repository;

import com.example.ecommerce.audit.domain.AuditRecord;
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
public class JdbcAuditRepository implements AuditRepository {
    private static final String RECORD_COLUMNS = """
            id, event_id, event_type, event_version, occurred_at, producer, aggregate_type,
            aggregate_id, correlation_id, causation_id, traceparent, schema_subject,
            payload::text AS payload_json, envelope::text AS envelope_json, recorded_at
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcAuditRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public boolean insertDedupIfAbsent(String eventId, String recordId, Instant occurredAt, Instant ingestedAt) {
        int rows = jdbcTemplate.update("""
                        INSERT INTO audit_event_dedup (event_id, record_id, occurred_at, ingested_at)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT (event_id) DO NOTHING
                        """,
                eventId, recordId, toOffsetDateTime(occurredAt), toOffsetDateTime(ingestedAt));
        return rows == 1;
    }

    @Override
    public Optional<String> findRecordIdByEventId(String eventId) {
        List<String> ids = jdbcTemplate.query(
                "SELECT record_id FROM audit_event_dedup WHERE event_id = ?",
                (rs, rowNum) -> rs.getString("record_id"),
                eventId);
        return ids.stream().findFirst();
    }

    @Override
    public void insertRecord(AuditRecord record) {
        jdbcTemplate.update("""
                        INSERT INTO audit_records (
                            id, event_id, event_type, event_version, occurred_at, producer,
                            aggregate_type, aggregate_id, correlation_id, causation_id, traceparent,
                            schema_subject, payload, envelope, recorded_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                record.id(), record.eventId(), record.eventType(), record.eventVersion(),
                toOffsetDateTime(record.occurredAt()), record.producer(), record.aggregateType(),
                record.aggregateId(), record.correlationId(), record.causationId(),
                record.traceparent(), record.schemaSubject(), record.payloadJson(),
                record.envelopeJson(), toOffsetDateTime(record.recordedAt()));
    }

    @Override
    public Optional<AuditRecord> findById(String recordId) {
        List<AuditRecord> records = jdbcTemplate.query(
                "SELECT " + RECORD_COLUMNS + " FROM audit_records WHERE id = ? LIMIT 1",
                (rs, rowNum) -> mapRecord(rs), recordId);
        return records.stream().findFirst();
    }

    @Override
    public List<AuditRecord> search(
            String aggregateId,
            String eventType,
            Instant from,
            Instant to,
            Instant cursorOccurredAt,
            String cursorId,
            int limit) {
        StringBuilder sql = new StringBuilder("SELECT ").append(RECORD_COLUMNS)
                .append(" FROM audit_records WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (aggregateId != null) {
            sql.append(" AND aggregate_id = ?");
            args.add(aggregateId);
        }
        if (eventType != null) {
            sql.append(" AND event_type = ?");
            args.add(eventType);
        }
        if (from != null) {
            sql.append(" AND occurred_at >= ?");
            args.add(toOffsetDateTime(from));
        }
        if (to != null) {
            sql.append(" AND occurred_at <= ?");
            args.add(toOffsetDateTime(to));
        }
        if (cursorOccurredAt != null && cursorId != null) {
            sql.append(" AND (occurred_at, id) < (?, ?)");
            args.add(toOffsetDateTime(cursorOccurredAt));
            args.add(cursorId);
        }
        sql.append(" ORDER BY occurred_at DESC, id DESC LIMIT ?");
        args.add(limit);
        return jdbcTemplate.query(sql.toString(), (rs, rowNum) -> mapRecord(rs), args.toArray());
    }

    private static AuditRecord mapRecord(ResultSet rs) throws SQLException {
        return new AuditRecord(
                rs.getString("id"),
                rs.getString("event_id"),
                rs.getString("event_type"),
                rs.getInt("event_version"),
                toInstant(rs.getObject("occurred_at", OffsetDateTime.class)),
                rs.getString("producer"),
                rs.getString("aggregate_type"),
                rs.getString("aggregate_id"),
                rs.getString("correlation_id"),
                rs.getString("causation_id"),
                rs.getString("traceparent"),
                rs.getString("schema_subject"),
                rs.getString("payload_json"),
                rs.getString("envelope_json"),
                toInstant(rs.getObject("recorded_at", OffsetDateTime.class)));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return instant == null ? null : OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
