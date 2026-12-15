package com.example.ecommerce.notification.domain;

public enum NotificationStatus {
    SENT,
    FAILED;

    public boolean isSuccessful() {
        return this == SENT;
    }
}
