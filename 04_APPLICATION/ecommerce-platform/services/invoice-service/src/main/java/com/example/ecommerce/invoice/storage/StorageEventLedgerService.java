package com.example.ecommerce.invoice.storage;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Service
public class StorageEventLedgerService {
    private final JdbcTemplate jdbcTemplate;

    public StorageEventLedgerService(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Transactional
    public LedgerRecord registerIfAbsent(StorageEventEnvelope event, Instant now) {
        StorageEventEnvelope.StorageObjectPayload payload = event.payload();
        jdbcTemplate.update("""
                        INSERT INTO storage_events (
                            id, event_id, event_type, invoice_id, object_key, bucket, etag,
                            size_bytes, content_type, status, attempts, received_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'RECEIVED', 0, ?)
                        ON CONFLICT (event_id) DO NOTHING
                        """,
                UUID.randomUUID(), event.eventId(), event.eventType(),
                payload == null ? null : payload.invoiceId(),
                payload == null ? null : payload.objectKey(),
                payload == null ? null : payload.bucket(),
                payload == null ? null : payload.etag(),
                payload == null ? null : payload.sizeBytes(),
                payload == null ? null : payload.contentType(),
                OffsetDateTime.ofInstant(now, ZoneOffset.UTC));
        return find(event.eventId()).orElseThrow(() ->
                new IllegalStateException("Storage event ledger row was not created for " + event.eventId()));
    }

    @Transactional(readOnly = true)
    public Optional<LedgerRecord> find(String eventId) {
        List<LedgerRecord> rows = jdbcTemplate.query("""
                        SELECT event_id, status, attempts, last_error
                        FROM storage_events WHERE event_id = ?
                        """,
                (rs, rowNum) -> new LedgerRecord(
                        rs.getString("event_id"), rs.getString("status"),
                        rs.getInt("attempts"), rs.getString("last_error")),
                eventId);
        return rows.stream().findFirst();
    }

    @Transactional
    public void markOutcome(String eventId, String status, Instant now) {
        jdbcTemplate.update("""
                        UPDATE storage_events
                        SET status = ?, last_error = NULL, processed_at = ?
                        WHERE event_id = ?
                        """,
                status, OffsetDateTime.ofInstant(now, ZoneOffset.UTC), eventId);
    }

    @Transactional
    public int recordRetry(String eventId, String error) {
        jdbcTemplate.update("""
                        UPDATE storage_events
                        SET attempts = attempts + 1, last_error = ?, status = 'RETRY_PENDING'
                        WHERE event_id = ?
                        """,
                truncate(error), eventId);
        return find(eventId).map(LedgerRecord::attempts).orElse(0);
    }

    @Transactional
    public void markDeadLettered(String eventId, String error, Instant now) {
        jdbcTemplate.update("""
                        UPDATE storage_events
                        SET status = 'DEAD_LETTERED', last_error = ?, processed_at = ?
                        WHERE event_id = ?
                        """,
                truncate(error), OffsetDateTime.ofInstant(now, ZoneOffset.UTC), eventId);
    }

    private static String truncate(String value) {
        if (value == null || value.isBlank()) {
            return "unknown error";
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }

    public record LedgerRecord(String eventId, String status, int attempts, String lastError) {
        public boolean isTerminal() {
            return "PROCESSED".equals(status) || "QUARANTINED".equals(status)
                    || "DEAD_LETTERED".equals(status);
        }
    }
}
