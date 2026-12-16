package com.example.ecommerce.notification.api;

public record NotificationReceiptResponse(
        String status,
        String provider,
        String eventId,
        String notificationId) {
}
