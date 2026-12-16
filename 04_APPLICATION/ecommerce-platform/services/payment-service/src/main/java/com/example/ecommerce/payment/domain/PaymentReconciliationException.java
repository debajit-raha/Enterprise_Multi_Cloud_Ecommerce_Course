package com.example.ecommerce.payment.domain;

public class PaymentReconciliationException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public PaymentReconciliationException(String message) {
        super(message);
    }
}
