package com.example.ecommerce.order.saga;

import java.time.Instant;

public record CheckoutSaga(
        String orderId,
        CheckoutSagaStatus status,
        String reservationId,
        String paymentId,
        String failureReason,
        String failedStep,
        String lastError,
        Instant createdAt,
        Instant updatedAt,
        long version) {
}
