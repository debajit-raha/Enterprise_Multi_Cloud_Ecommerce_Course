package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.domain.OrderStatusHistory;
import com.example.ecommerce.order.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface OrderRepository {
    Optional<Order> findById(String orderId);

    Optional<Order> findByIdForUpdate(String orderId);

    Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey);

    List<Order> search(
            String customerRef,
            OrderStatus status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorOrderId,
            int limit);

    List<OrderStatusHistory> findHistory(String orderId);

    void insert(Order order, OutboxEvent event);

    void updateCancellation(Order order, OutboxEvent event, String reason, String actorRef);

    void updateConfirmation(Order order, OutboxEvent event, String actorRef);

    void updateFailure(Order order, OutboxEvent event, String reason, String actorRef);
}
