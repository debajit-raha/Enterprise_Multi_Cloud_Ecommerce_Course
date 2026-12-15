package com.example.ecommerce.order.domain;

public enum OrderStatus {
    PENDING_PAYMENT,
    CONFIRMED,
    FULFILLING,
    COMPLETED,
    FAILED,
    CANCELLED;

    public boolean canTransitionTo(OrderStatus target) {
        return switch (this) {
            case PENDING_PAYMENT -> target == CONFIRMED || target == FAILED || target == CANCELLED;
            case CONFIRMED -> target == FULFILLING || target == CANCELLED;
            case FULFILLING -> target == COMPLETED;
            case COMPLETED, FAILED, CANCELLED -> false;
        };
    }

    public boolean isTerminal() {
        return this == COMPLETED || this == FAILED || this == CANCELLED;
    }
}
