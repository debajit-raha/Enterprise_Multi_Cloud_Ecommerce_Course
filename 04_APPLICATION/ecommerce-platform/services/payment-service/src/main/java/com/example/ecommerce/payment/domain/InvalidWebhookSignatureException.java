package com.example.ecommerce.payment.domain;

public class InvalidWebhookSignatureException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvalidWebhookSignatureException() {
        super("Webhook signature verification failed");
    }
}
