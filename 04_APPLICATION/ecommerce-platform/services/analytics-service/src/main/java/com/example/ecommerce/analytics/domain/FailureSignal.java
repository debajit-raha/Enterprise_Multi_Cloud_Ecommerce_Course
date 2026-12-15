package com.example.ecommerce.analytics.domain;

import java.time.Instant;
import java.time.LocalDate;

public record FailureSignal(
        LocalDate day,
        String source,
        String reasonCode,
        long failureCount,
        Instant updatedAt) {
}
