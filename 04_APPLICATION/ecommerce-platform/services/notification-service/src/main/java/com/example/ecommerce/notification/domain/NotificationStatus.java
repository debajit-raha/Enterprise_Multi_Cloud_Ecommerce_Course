package com.example.ecommerce.notification.domain;

public enum NotificationStatus {
    SENT,
    FAILED,
    DEAD_LETTERED;

    public boolean isSuccessful() {
        return this == SENT;
    }
}
