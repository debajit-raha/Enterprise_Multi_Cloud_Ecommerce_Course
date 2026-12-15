package com.example.ecommerce.audit.domain;

import java.time.Instant;

public record AuditRecord(
        String id,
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
        String payloadJson,
        String envelopeJson,
        Instant recordedAt) {
}
