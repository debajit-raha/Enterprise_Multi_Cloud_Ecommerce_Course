package com.example.ecommerce.payment.api;

import com.example.ecommerce.payment.domain.PaymentTransaction;

import java.time.Instant;

public record PaymentResponse(
        String paymentId,
        String orderId,
        String status,
        String provider,
        String providerReference,
        long amountMinor,
        long refundedAmountMinor,
        String currency,
        String failureReason,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static PaymentResponse from(PaymentTransaction payment) {
        return new PaymentResponse(
                payment.id(),
                payment.orderId(),
                payment.status().name(),
                payment.provider(),
                payment.providerReference(),
                payment.amountMinor(),
                payment.refundedAmountMinor(),
                payment.currency(),
                payment.failureReason(),
                payment.correlationId(),
                payment.createdAt(),
                payment.updatedAt(),
                payment.version());
    }
}
