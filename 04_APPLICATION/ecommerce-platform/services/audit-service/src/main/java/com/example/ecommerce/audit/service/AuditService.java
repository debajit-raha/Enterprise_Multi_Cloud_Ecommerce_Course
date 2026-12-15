package com.example.ecommerce.audit.service;

import com.example.ecommerce.audit.domain.AuditEventMessage;
import com.example.ecommerce.audit.domain.AuditPage;
import com.example.ecommerce.audit.domain.AuditRecord;
import com.example.ecommerce.audit.domain.AuditRecordNotFoundException;
import com.example.ecommerce.audit.domain.IngestionResult;
import com.example.ecommerce.audit.repository.AuditRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.Base64;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Service
public class AuditService {
    private static final int MAX_LIMIT = 200;

    private final AuditRepository repository;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public AuditService(AuditRepository repository, ObjectMapper objectMapper, Clock clock) {
        this.repository = repository;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    /**
     * Internal idempotent ingestion boundary for the future Kafka consumer. There is intentionally
     * no HTTP write endpoint for audit records.
     */
    @Transactional
    public IngestionResult ingest(String envelopeJson) {
        if (!StringUtils.hasText(envelopeJson)) {
            throw new IllegalArgumentException("Audit event envelope must not be blank");
        }
        AuditEventMessage message;
        try {
            message = objectMapper.readValue(envelopeJson, AuditEventMessage.class);
        } catch (RuntimeException ex) {
            throw new IllegalArgumentException("Audit event envelope is not valid JSON: " + ex.getMessage(), ex);
        }
        if (message == null) {
            throw new IllegalArgumentException("Audit event envelope must not be null");
        }
        requireNonBlank(message.eventId(), "eventId");
        requireNonBlank(message.eventType(), "eventType");
        requireNonBlank(message.occurredAt(), "occurredAt");
        requireNonBlank(message.producer(), "producer");
        requireNonBlank(message.aggregateType(), "aggregateType");
        requireNonBlank(message.aggregateId(), "aggregateId");
        requireNonBlank(message.correlationId(), "correlationId");
        requireNonBlank(message.schemaSubject(), "schemaSubject");
        int eventVersion = message.eventVersion() == null ? 1 : message.eventVersion();
        if (eventVersion < 1) {
            throw new IllegalArgumentException("eventVersion must be at least 1");
        }
        Instant occurredAt;
        try {
            occurredAt = Instant.parse(message.occurredAt().trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException("occurredAt must be an ISO-8601 instant", ex);
        }
        Instant now = clock.instant();
        String recordId = "aud_" + UUID.randomUUID().toString().replace("-", "");
        boolean inserted = repository.insertDedupIfAbsent(
                message.eventId().trim(), recordId, occurredAt, now);
        if (!inserted) {
            String existingRecordId = repository.findRecordIdByEventId(message.eventId().trim()).orElse(null);
            return new IngestionResult("DUPLICATE_IGNORED", existingRecordId);
        }
        Map<String, Object> payload = message.payload() == null ? Map.of() : message.payload();
        String payloadJson = writeJson(payload);
        AuditRecord record = new AuditRecord(
                recordId,
                message.eventId().trim(),
                message.eventType().trim(),
                eventVersion,
                occurredAt,
                message.producer().trim(),
                message.aggregateType().trim(),
                message.aggregateId().trim(),
                message.correlationId().trim(),
                trimToNull(message.causationId()),
                trimToNull(message.traceparent()),
                message.schemaSubject().trim(),
                payloadJson,
                envelopeJson,
                now);
        repository.insertRecord(record);
        return new IngestionResult("INGESTED", recordId);
    }

    @Transactional(readOnly = true)
    public AuditPage search(
            String aggregateId, String eventType, String from, String to, int limit, String cursor) {
        if (limit < 1 || limit > MAX_LIMIT) {
            throw new IllegalArgumentException("limit must be between 1 and " + MAX_LIMIT);
        }
        Instant fromInstant = parseOptionalInstant(from, "from");
        Instant toInstant = parseOptionalInstant(to, "to");
        if (fromInstant != null && toInstant != null && fromInstant.isAfter(toInstant)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        Cursor decoded = decodeCursor(cursor);
        int fetchLimit = limit + 1;
        List<AuditRecord> rows = repository.search(
                trimToNull(aggregateId),
                trimToNull(eventType),
                fromInstant,
                toInstant,
                decoded.occurredAt(),
                decoded.recordId(),
                fetchLimit);
        boolean hasMore = rows.size() > limit;
        List<AuditRecord> page = hasMore ? rows.subList(0, limit) : rows;
        String nextCursor = hasMore ? encodeCursor(page.getLast()) : null;
        return new AuditPage(List.copyOf(page), nextCursor);
    }

    @Transactional(readOnly = true)
    public AuditRecord getRecord(String recordId) {
        return repository.findById(recordId)
                .orElseThrow(() -> new AuditRecordNotFoundException(recordId));
    }

    private String writeJson(Object value) {
        try {
            return objectMapper.writeValueAsString(value);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize audit payload", ex);
        }
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String trimToNull(String value) {
        return StringUtils.hasText(value) ? value.trim() : null;
    }

    private static Instant parseOptionalInstant(String value, String name) {
        if (!StringUtils.hasText(value)) {
            return null;
        }
        try {
            return Instant.parse(value.trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO-8601 instant", ex);
        }
    }

    private static String encodeCursor(AuditRecord record) {
        String raw = record.occurredAt().toString() + "|" + record.id();
        return Base64.getUrlEncoder().withoutPadding().encodeToString(raw.getBytes(StandardCharsets.UTF_8));
    }

    private static Cursor decodeCursor(String cursor) {
        if (!StringUtils.hasText(cursor)) {
            return new Cursor(null, null);
        }
        try {
            String raw = new String(Base64.getUrlDecoder().decode(cursor.trim()), StandardCharsets.UTF_8);
            int separator = raw.indexOf('|');
            if (separator <= 0 || separator == raw.length() - 1) {
                throw new IllegalArgumentException("cursor is malformed");
            }
            Instant occurredAt = Instant.parse(raw.substring(0, separator));
            String recordId = raw.substring(separator + 1);
            return new Cursor(occurredAt, recordId);
        } catch (IllegalArgumentException | DateTimeParseException ex) {
            throw new IllegalArgumentException("cursor is invalid", ex);
        }
    }

    private record Cursor(Instant occurredAt, String recordId) {
    }
}
