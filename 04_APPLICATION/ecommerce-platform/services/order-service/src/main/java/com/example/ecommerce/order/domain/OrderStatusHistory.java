package com.example.ecommerce.order.domain;

import java.time.Instant;

public record OrderStatusHistory(
        String orderId,
        String status,
        Instant occurredAt,
        String reason,
        String actorRef) {
}
