package com.example.ecommerce.order.domain;

public class OrderStateConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderStateConflictException(String message) {
        super(message);
    }
}
