package com.example.ecommerce.inventory.domain;

public class InsufficientStockException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InsufficientStockException(String sku, int requested, int available) {
        super("Insufficient stock for SKU " + sku + ": requested " + requested + ", available " + available);
    }

    public InsufficientStockException(String sku, int requested, int available, Throwable cause) {
        super("Insufficient stock for SKU " + sku + ": requested " + requested + ", available " + available, cause);
    }
}
