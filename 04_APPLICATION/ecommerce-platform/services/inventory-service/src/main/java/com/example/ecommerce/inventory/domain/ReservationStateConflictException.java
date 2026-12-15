package com.example.ecommerce.inventory.domain;

public class ReservationStateConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ReservationStateConflictException(String message) {
        super(message);
    }
}
