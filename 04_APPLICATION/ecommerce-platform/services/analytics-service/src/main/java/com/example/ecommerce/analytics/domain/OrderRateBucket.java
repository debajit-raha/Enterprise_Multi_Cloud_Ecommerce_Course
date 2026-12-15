package com.example.ecommerce.analytics.domain;

import java.time.Instant;

public record OrderRateBucket(Instant minute, long orderCount, Instant updatedAt) {
}
