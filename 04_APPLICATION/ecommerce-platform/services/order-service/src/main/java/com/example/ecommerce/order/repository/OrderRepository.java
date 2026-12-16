package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.outbox.OutboxEvent;

import java.util.Optional;

public interface OrderRepository {
    Optional<Order> findById(String orderId);

    Optional<Order> findByIdForUpdate(String orderId);

    Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey);

    void insert(Order order, OutboxEvent event);

    void updateCancellation(Order order, OutboxEvent event);

    void updateConfirmation(Order order, OutboxEvent event);

    void updateFailure(Order order, OutboxEvent event);
}
