package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.Reservation;

import java.time.Instant;
import java.util.List;

public record ReservationResponse(
        String reservationId,
        String orderId,
        String status,
        Instant expiresAt,
        Instant createdAt,
        Instant updatedAt,
        long version,
        List<ReservationLineResponse> lines) {

    public static ReservationResponse from(Reservation reservation) {
        return new ReservationResponse(
                reservation.id(),
                reservation.orderId(),
                reservation.status().name(),
                reservation.expiresAt(),
                reservation.createdAt(),
                reservation.updatedAt(),
                reservation.version(),
                reservation.lines().stream().map(ReservationLineResponse::from).toList());
    }
}
