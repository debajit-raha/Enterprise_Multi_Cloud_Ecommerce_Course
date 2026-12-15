package com.example.ecommerce.notification.domain;

import java.time.Instant;

public record NotificationAttempt(
        String id,
        String eventId,
        String eventType,
        String aggregateType,
        String aggregateId,
        String customerRef,
        String channel,
        String templateRef,
        String targetRef,
        NotificationStatus status,
        String failureReason,
        int attempts,
        String correlationId,
        Instant occurredAt,
        Instant sentAt,
        Instant createdAt,
        Instant updatedAt,
        long version) {
}
