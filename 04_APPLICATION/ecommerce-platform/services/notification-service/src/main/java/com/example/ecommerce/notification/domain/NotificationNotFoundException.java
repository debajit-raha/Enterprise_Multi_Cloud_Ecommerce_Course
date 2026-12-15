package com.example.ecommerce.notification.domain;

public class NotificationNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public NotificationNotFoundException(String notificationId) {
        super("Notification not found: " + notificationId);
    }
}
