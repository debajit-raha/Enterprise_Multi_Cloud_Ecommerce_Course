package com.example.ecommerce.invoice.domain;

public enum InvoiceStatus {
    UPLOAD_REQUESTED,
    PROCESSED,
    QUARANTINED;

    public boolean isTerminal() {
        return this == PROCESSED || this == QUARANTINED;
    }
}
