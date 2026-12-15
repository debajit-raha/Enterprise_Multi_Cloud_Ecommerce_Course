package com.example.ecommerce.catalog.domain;

public class ProductVersionConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ProductVersionConflictException(String productId, long expectedVersion) {
        super("Product " + productId + " version conflict; expected version " + expectedVersion);
    }

    public ProductVersionConflictException(String productId, long expectedVersion, Throwable cause) {
        super("Product " + productId + " version conflict; expected version " + expectedVersion, cause);
    }
}
