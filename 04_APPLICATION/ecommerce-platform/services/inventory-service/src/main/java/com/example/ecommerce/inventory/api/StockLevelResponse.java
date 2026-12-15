package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.StockItem;

import java.time.Instant;

public record StockLevelResponse(
        String sku,
        int onHandQuantity,
        int reservedQuantity,
        int availableQuantity,
        Instant updatedAt,
        long version) {

    public static StockLevelResponse from(StockItem item) {
        return new StockLevelResponse(
                item.sku(),
                item.onHandQuantity(),
                item.reservedQuantity(),
                item.availableQuantity(),
                item.updatedAt(),
                item.version());
    }
}
