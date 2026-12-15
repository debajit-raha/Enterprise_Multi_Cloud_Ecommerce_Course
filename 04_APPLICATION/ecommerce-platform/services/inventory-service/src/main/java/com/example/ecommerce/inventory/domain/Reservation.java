package com.example.ecommerce.inventory.domain;

import java.time.Instant;
import java.util.List;

public record Reservation(
        String id,
        String orderId,
        ReservationStatus status,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        Instant expiresAt,
        Instant createdAt,
        Instant updatedAt,
        long version,
        List<ReservationLine> lines) {

    public Reservation {
        lines = List.copyOf(lines);
    }
}
