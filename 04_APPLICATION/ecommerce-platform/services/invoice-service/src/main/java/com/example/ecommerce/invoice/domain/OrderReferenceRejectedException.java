package com.example.ecommerce.invoice.domain;

public class OrderReferenceRejectedException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderReferenceRejectedException(String message) {
        super(message);
    }

    public OrderReferenceRejectedException(String message, Throwable cause) {
        super(message, cause);
    }
}
