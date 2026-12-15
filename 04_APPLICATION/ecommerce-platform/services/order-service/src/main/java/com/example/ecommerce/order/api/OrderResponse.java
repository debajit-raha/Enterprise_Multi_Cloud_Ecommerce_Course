package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;

import java.time.Instant;
import java.util.List;

public record OrderResponse(
        String orderId,
        String customerRef,
        String status,
        long totalAmountMinor,
        String currency,
        List<OrderLineResponse> lines,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static OrderResponse from(Order order) {
        return new OrderResponse(
                order.id(),
                order.customerRef(),
                order.status().name(),
                order.totalAmountMinor(),
                order.currency(),
                order.lines().stream().map(OrderLineResponse::from).toList(),
                order.correlationId(),
                order.createdAt(),
                order.updatedAt(),
                order.version());
    }
}
