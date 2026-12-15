package com.example.ecommerce.payment.domain;

import java.time.Instant;

public record PaymentTransaction(
        String id,
        String orderId,
        String idempotencyKey,
        String requestHash,
        String provider,
        String providerReference,
        long amountMinor,
        long refundedAmountMinor,
        String currency,
        PaymentStatus status,
        String failureReason,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public long remainingRefundableAmountMinor() {
        return amountMinor - refundedAmountMinor;
    }
}
