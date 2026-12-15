package com.example.ecommerce.inventory.domain;

public class InventoryAccessDeniedException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InventoryAccessDeniedException(String message) {
        super(message);
    }
}
