package com.example.ecommerce.audit.api;

import com.example.ecommerce.audit.domain.AuditRecord;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.ObjectMapper;

import java.time.Instant;
import java.util.Map;

public record AuditRecordResponse(
        String recordId,
        String eventId,
        String eventType,
        int eventVersion,
        Instant occurredAt,
        String producer,
        String aggregateType,
        String aggregateId,
        String correlationId,
        String causationId,
        String traceparent,
        String schemaSubject,
        Map<String, Object> payload,
        Instant recordedAt) {

    private static final TypeReference<Map<String, Object>> PAYLOAD_MAP = new TypeReference<>() { };

    public static AuditRecordResponse from(AuditRecord record, ObjectMapper objectMapper) {
        return new AuditRecordResponse(
                record.id(),
                record.eventId(),
                record.eventType(),
                record.eventVersion(),
                record.occurredAt(),
                record.producer(),
                record.aggregateType(),
                record.aggregateId(),
                record.correlationId(),
                record.causationId(),
                record.traceparent(),
                record.schemaSubject(),
                parsePayload(record.payloadJson(), objectMapper),
                record.recordedAt());
    }

    private static Map<String, Object> parsePayload(String payloadJson, ObjectMapper objectMapper) {
        try {
            return objectMapper.readValue(payloadJson, PAYLOAD_MAP);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Stored audit payload is not valid JSON", ex);
        }
    }
}
