package com.example.ecommerce.analytics.domain;

import java.time.Instant;
import java.time.LocalDate;

public record SalesDaily(
        LocalDate day,
        String currency,
        long orderCount,
        long grossMinor,
        Instant updatedAt) {
}
