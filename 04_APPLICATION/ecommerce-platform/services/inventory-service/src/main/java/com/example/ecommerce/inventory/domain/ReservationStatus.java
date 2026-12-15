package com.example.ecommerce.inventory.domain;

public enum ReservationStatus {
    HELD,
    COMMITTED,
    RELEASED;

    public boolean canCommit() {
        return this == HELD;
    }

    public boolean canRelease() {
        return this == HELD;
    }

    public boolean isTerminal() {
        return this == COMMITTED || this == RELEASED;
    }
}
