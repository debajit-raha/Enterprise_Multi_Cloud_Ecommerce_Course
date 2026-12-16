package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;

import java.time.Instant;

/**
 * Minimal order reference returned to trusted internal callers (for example invoice-service).
 * Deliberately excludes order lines and other data not needed for reference validation.
 */
public record OrderReferenceResponse(
        String orderId,
        String customerRef,
        String status,
        long totalAmountMinor,
        String currency,
        Instant createdAt,
        Instant updatedAt) {

    public static OrderReferenceResponse from(Order order) {
        return new OrderReferenceResponse(
                order.id(),
                order.customerRef(),
                order.status().name(),
                order.totalAmountMinor(),
                order.currency(),
                order.createdAt(),
                order.updatedAt());
    }
}
