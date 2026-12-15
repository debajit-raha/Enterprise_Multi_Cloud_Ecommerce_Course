package com.example.ecommerce.invoice.domain;

public class InvoiceAccessDeniedException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceAccessDeniedException(String message) {
        super(message);
    }
}
