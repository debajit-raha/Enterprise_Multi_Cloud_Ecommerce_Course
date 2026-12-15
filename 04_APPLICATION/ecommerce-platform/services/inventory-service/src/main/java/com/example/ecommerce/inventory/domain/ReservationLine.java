package com.example.ecommerce.inventory.domain;

public record ReservationLine(String sku, int quantity) {
    public ReservationLine {
        if (sku == null || sku.isBlank()) {
            throw new IllegalArgumentException("SKU must not be blank");
        }
        if (quantity < 1) {
            throw new IllegalArgumentException("Quantity must be at least 1");
        }
    }
}
