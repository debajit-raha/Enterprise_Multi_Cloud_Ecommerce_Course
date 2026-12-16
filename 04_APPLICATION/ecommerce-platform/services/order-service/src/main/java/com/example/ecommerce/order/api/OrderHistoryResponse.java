package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.OrderStatusHistory;

import java.time.Instant;

public record OrderHistoryResponse(
        String orderId,
        String status,
        Instant occurredAt,
        String reason,
        String actorRef) {
    public static OrderHistoryResponse from(OrderStatusHistory history) {
        return new OrderHistoryResponse(
                history.orderId(), history.status(), history.occurredAt(),
                history.reason(), history.actorRef());
    }
}
