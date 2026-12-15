package com.example.ecommerce.catalog.domain;

public class ProductNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ProductNotFoundException(String identifier) {
        super("Product not found: " + identifier);
    }

    public ProductNotFoundException(String identifier, Throwable cause) {
        super("Product not found: " + identifier, cause);
    }
}
