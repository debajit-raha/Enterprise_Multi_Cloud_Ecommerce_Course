package com.example.ecommerce.catalog.outbox;

import java.time.Instant;
import java.util.UUID;

public record OutboxRecord(
        UUID eventId,
        String eventType,
        String aggregateId,
        String payloadJson,
        String headersJson,
        Instant createdAt) {
}
