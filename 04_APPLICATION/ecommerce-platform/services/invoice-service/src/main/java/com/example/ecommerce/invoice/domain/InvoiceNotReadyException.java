package com.example.ecommerce.invoice.domain;

public class InvoiceNotReadyException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceNotReadyException(String invoiceId, String status) {
        super("Invoice " + invoiceId + " is not ready for download; status=" + status);
    }
}
