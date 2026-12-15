package com.example.ecommerce.payment.domain;

public class PaymentNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public PaymentNotFoundException(String paymentId) {
        super("Payment not found: " + paymentId);
    }
}
