package com.example.ecommerce.order.domain;

public record OrderLine(String sku, int quantity, long unitPriceMinor, long lineTotalMinor) {
    public OrderLine {
        if (sku == null || sku.isBlank()) {
            throw new IllegalArgumentException("SKU must not be blank");
        }
        if (quantity < 1) {
            throw new IllegalArgumentException("Quantity must be at least 1");
        }
        if (unitPriceMinor < 0) {
            throw new IllegalArgumentException("Unit price must not be negative");
        }
        if (lineTotalMinor != Math.multiplyExact((long) quantity, unitPriceMinor)) {
            throw new IllegalArgumentException("Line total does not equal quantity * unit price");
        }
    }
}
