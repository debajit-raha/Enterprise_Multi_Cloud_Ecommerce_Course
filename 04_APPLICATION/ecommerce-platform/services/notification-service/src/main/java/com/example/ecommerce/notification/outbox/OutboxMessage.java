package com.example.ecommerce.notification.outbox;

import java.time.Instant;
import java.util.UUID;

// Internal relay projection only; never exposed through HTTP APIs.
public record OutboxMessage(
        UUID id,
        UUID eventId,
        String eventType,
        String aggregateId,
        String payloadJson,
        String headersJson,
        Instant createdAt,
        int attempts) {
}
