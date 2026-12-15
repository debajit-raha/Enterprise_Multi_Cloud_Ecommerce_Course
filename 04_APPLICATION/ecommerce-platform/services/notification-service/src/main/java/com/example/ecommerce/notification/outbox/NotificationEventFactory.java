package com.example.ecommerce.notification.outbox;

import com.example.ecommerce.notification.domain.NotificationAttempt;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

@Component
public class NotificationEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public NotificationEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent sent(NotificationAttempt attempt) {
        Map<String, Object> payload = basePayload(attempt);
        return build(attempt, "notifications.notification.sent.v1",
                "ecom.notifications.v1-notifications.notification.sent.v1-value", payload);
    }

    public OutboxEvent failed(NotificationAttempt attempt) {
        Map<String, Object> payload = basePayload(attempt);
        payload.put("reasonCode", attempt.failureReason());
        return build(attempt, "notifications.notification.failed.v1",
                "ecom.notifications.v1-notifications.notification.failed.v1-value", payload);
    }

    private Map<String, Object> basePayload(NotificationAttempt attempt) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("notificationId", attempt.id());
        payload.put("channel", attempt.channel());
        payload.put("templateRef", attempt.templateRef());
        payload.put("targetRef", attempt.targetRef());
        payload.put("attempts", attempt.attempts());
        payload.put("status", attempt.status().name());
        return payload;
    }

    private OutboxEvent build(NotificationAttempt attempt, String eventType, String schemaSubject,
                              Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "notification-service");
        envelope.put("aggregateType", "Notification");
        envelope.put("aggregateId", attempt.id());
        envelope.put("correlationId", attempt.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", attempt.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, attempt.id(),
                    payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
