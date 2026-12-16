package com.example.ecommerce.invoice.storage;

public class StorageEventRetryableException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public StorageEventRetryableException(String message) {
        super(message);
    }

    public StorageEventRetryableException(String message, Throwable cause) {
        super(message, cause);
    }
}
