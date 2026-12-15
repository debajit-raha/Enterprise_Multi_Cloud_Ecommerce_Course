package com.example.ecommerce.payment.domain;

import java.time.Instant;

public record PaymentRefund(
        String id,
        String paymentId,
        long amountMinor,
        String reason,
        String idempotencyKey,
        String requestHash,
        String providerRefundReference,
        String correlationId,
        Instant createdAt) {
}
