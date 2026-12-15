package com.example.ecommerce.inventory.domain;

public class StockItemNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public StockItemNotFoundException(String sku) {
        super("Stock item not found: " + sku);
    }
}
