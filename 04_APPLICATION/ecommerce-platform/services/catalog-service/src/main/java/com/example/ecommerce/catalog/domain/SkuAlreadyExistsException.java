package com.example.ecommerce.catalog.domain;

public class SkuAlreadyExistsException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public SkuAlreadyExistsException(String sku) {
        super("SKU already exists: " + sku);
    }

    public SkuAlreadyExistsException(String sku, Throwable cause) {
        super("SKU already exists: " + sku, cause);
    }
}
