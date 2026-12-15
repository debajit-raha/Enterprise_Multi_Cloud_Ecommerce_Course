package com.example.ecommerce.catalog.domain;

import java.time.Instant;

public record Product(
        String productId,
        String sku,
        String title,
        long priceAmountMinor,
        String currency,
        String category,
        ProductStatus status,
        long version,
        Instant createdAt,
        Instant updatedAt) {
}
