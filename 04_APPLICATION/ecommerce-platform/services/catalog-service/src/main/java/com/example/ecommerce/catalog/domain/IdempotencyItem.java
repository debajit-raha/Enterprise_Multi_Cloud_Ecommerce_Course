package com.example.ecommerce.catalog.domain;

import java.time.Instant;

public record IdempotencyItem(
        String idempotencyKey,
        String requestHash,
        String productId,
        Instant createdAt) {
}
