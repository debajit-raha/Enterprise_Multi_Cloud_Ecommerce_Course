package com.example.ecommerce.payment.domain;

public class PaymentStateConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public PaymentStateConflictException(String message) {
        super(message);
    }
}
