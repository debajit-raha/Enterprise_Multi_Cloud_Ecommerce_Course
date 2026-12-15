package com.example.ecommerce.order.domain;

import java.time.Instant;
import java.util.List;

public record Order(
        String id,
        String customerRef,
        OrderStatus status,
        long totalAmountMinor,
        String currency,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        String cancelIdempotencyKey,
        Instant createdAt,
        Instant updatedAt,
        long version,
        List<OrderLine> lines) {

    public Order {
        lines = List.copyOf(lines);
    }
}
