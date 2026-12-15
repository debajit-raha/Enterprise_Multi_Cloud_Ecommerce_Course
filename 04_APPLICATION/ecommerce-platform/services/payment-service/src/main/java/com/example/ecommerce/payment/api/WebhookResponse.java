package com.example.ecommerce.payment.api;

public record WebhookResponse(String status, String provider, String eventId) {
}
