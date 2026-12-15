package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;

import java.time.Instant;

public record InvoiceResponse(
        String invoiceId,
        String orderId,
        String status,
        String fileName,
        String contentType,
        long sizeBytes,
        String sha256,
        String objectKey,
        Instant uploadExpiresAt,
        Instant uploadedAt,
        Instant processedAt,
        String failureReason,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static InvoiceResponse from(Invoice invoice) {
        return new InvoiceResponse(
                invoice.id(),
                invoice.orderId(),
                invoice.status().name(),
                invoice.fileName(),
                invoice.contentType(),
                invoice.expectedSizeBytes(),
                invoice.expectedSha256(),
                invoice.objectKey(),
                invoice.uploadExpiresAt(),
                invoice.uploadedAt(),
                invoice.processedAt(),
                invoice.failureReason(),
                invoice.correlationId(),
                invoice.createdAt(),
                invoice.updatedAt(),
                invoice.version());
    }
}
