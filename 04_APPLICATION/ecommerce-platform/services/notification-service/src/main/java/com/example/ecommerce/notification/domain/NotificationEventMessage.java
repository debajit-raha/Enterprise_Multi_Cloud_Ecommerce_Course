package com.example.ecommerce.notification.domain;

import java.util.Map;

public record NotificationEventMessage(
        String eventId,
        String eventType,
        Integer eventVersion,
        String occurredAt,
        String producer,
        String aggregateType,
        String aggregateId,
        String correlationId,
        String causationId,
        String traceparent,
        String schemaSubject,
        Map<String, Object> payload) {
}
