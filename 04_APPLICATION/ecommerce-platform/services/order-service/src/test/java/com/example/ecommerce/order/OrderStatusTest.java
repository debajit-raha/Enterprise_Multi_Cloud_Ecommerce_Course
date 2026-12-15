package com.example.ecommerce.order;

import com.example.ecommerce.order.domain.OrderStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class OrderStatusTest {
    @Test
    void lifecycleAllowsOnlyDefinedTransitions() {
        assertTrue(OrderStatus.PENDING_PAYMENT.canTransitionTo(OrderStatus.CONFIRMED));
        assertTrue(OrderStatus.PENDING_PAYMENT.canTransitionTo(OrderStatus.CANCELLED));
        assertTrue(OrderStatus.CONFIRMED.canTransitionTo(OrderStatus.CANCELLED));
        assertFalse(OrderStatus.CANCELLED.canTransitionTo(OrderStatus.CONFIRMED));
        assertFalse(OrderStatus.COMPLETED.canTransitionTo(OrderStatus.CANCELLED));
        assertTrue(OrderStatus.COMPLETED.isTerminal());
    }
}
