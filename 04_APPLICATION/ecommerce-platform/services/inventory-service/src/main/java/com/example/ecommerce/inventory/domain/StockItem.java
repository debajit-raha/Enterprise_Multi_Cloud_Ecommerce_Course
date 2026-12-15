package com.example.ecommerce.inventory.domain;

import java.time.Instant;

public record StockItem(
        String sku,
        int onHandQuantity,
        int reservedQuantity,
        long version,
        Instant updatedAt) {

    public int availableQuantity() {
        return onHandQuantity - reservedQuantity;
    }
}
