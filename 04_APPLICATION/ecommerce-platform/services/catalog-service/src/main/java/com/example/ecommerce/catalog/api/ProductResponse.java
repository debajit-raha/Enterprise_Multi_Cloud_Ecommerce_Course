package com.example.ecommerce.catalog.api;

import com.example.ecommerce.catalog.domain.Product;

import java.time.Instant;

public record ProductResponse(
        String productId,
        String sku,
        String title,
        long priceAmountMinor,
        String currency,
        String category,
        String status,
        long version,
        Instant createdAt,
        Instant updatedAt) {

    public static ProductResponse from(Product product) {
        return new ProductResponse(
                product.productId(),
                product.sku(),
                product.title(),
                product.priceAmountMinor(),
                product.currency(),
                product.category(),
                product.status().name(),
                product.version(),
                product.createdAt(),
                product.updatedAt());
    }
}
