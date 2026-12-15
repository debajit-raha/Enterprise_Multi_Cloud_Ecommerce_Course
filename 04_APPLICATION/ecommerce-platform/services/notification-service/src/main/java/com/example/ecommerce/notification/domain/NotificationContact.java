package com.example.ecommerce.notification.domain;

import java.time.Instant;

public record NotificationContact(
        String customerRef,
        String email,
        String displayName,
        boolean enabled,
        Instant updatedAt) {
}
