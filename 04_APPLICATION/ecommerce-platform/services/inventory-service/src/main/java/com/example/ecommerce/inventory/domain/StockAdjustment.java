package com.example.ecommerce.inventory.domain;

import java.time.Instant;
import java.util.UUID;

public record StockAdjustment(
        UUID id,
        String sku,
        int delta,
        String reason,
        String actorRef,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        Instant createdAt) {
}
