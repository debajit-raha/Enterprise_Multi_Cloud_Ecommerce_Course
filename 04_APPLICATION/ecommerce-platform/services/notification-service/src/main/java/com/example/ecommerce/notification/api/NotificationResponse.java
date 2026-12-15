package com.example.ecommerce.notification.api;

import com.example.ecommerce.notification.domain.NotificationAttempt;

import java.time.Instant;

public record NotificationResponse(
        String notificationId,
        String eventId,
        String eventType,
        String aggregateType,
        String aggregateId,
        String customerRef,
        String channel,
        String templateRef,
        String targetRef,
        String status,
        String failureReason,
        int attempts,
        String correlationId,
        Instant occurredAt,
        Instant sentAt,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static NotificationResponse from(NotificationAttempt attempt) {
        return new NotificationResponse(
                attempt.id(),
                attempt.eventId(),
                attempt.eventType(),
                attempt.aggregateType(),
                attempt.aggregateId(),
                attempt.customerRef(),
                attempt.channel(),
                attempt.templateRef(),
                attempt.targetRef(),
                attempt.status().name(),
                attempt.failureReason(),
                attempt.attempts(),
                attempt.correlationId(),
                attempt.occurredAt(),
                attempt.sentAt(),
                attempt.createdAt(),
                attempt.updatedAt(),
                attempt.version());
    }
}
