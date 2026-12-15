package com.example.ecommerce.invoice.domain;

public class InvoiceUploadNotReadyException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceUploadNotReadyException(String invoiceId) {
        super("Uploaded object not found for invoice: " + invoiceId);
    }
}
