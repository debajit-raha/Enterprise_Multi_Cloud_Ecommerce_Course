package com.example.ecommerce.payment.outbox;

import java.time.Instant;
import java.util.UUID;

public record OutboxEvent(
        UUID id,
        UUID eventId,
        String eventType,
        String aggregateId,
        String payloadJson,
        String headersJson,
        Instant createdAt) {
}
