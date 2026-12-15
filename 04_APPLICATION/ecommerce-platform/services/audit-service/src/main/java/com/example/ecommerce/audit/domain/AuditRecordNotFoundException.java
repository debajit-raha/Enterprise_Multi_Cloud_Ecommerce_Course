package com.example.ecommerce.audit.domain;

public class AuditRecordNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public AuditRecordNotFoundException(String recordId) {
        super("Audit record not found: " + recordId);
    }
}
