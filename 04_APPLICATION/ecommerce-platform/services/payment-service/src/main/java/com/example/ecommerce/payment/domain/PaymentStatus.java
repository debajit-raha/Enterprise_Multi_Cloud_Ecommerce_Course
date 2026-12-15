package com.example.ecommerce.payment.domain;

public enum PaymentStatus {
    AUTHORIZED,
    CAPTURED,
    FAILED,
    PARTIALLY_REFUNDED,
    REFUNDED;

    public boolean canCapture() {
        return this == AUTHORIZED;
    }

    public boolean canRefund() {
        return this == CAPTURED || this == PARTIALLY_REFUNDED;
    }

    public boolean isTerminal() {
        return this == FAILED || this == REFUNDED;
    }
}
