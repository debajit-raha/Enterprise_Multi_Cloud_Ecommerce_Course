package com.example.ecommerce.invoice.domain;

import java.time.Instant;

public record Invoice(
        String id,
        String orderId,
        String ownerRef,
        InvoiceStatus status,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        String fileName,
        String contentType,
        long expectedSizeBytes,
        String expectedSha256,
        String objectKey,
        Instant uploadExpiresAt,
        Instant uploadedAt,
        Instant processedAt,
        String failureReason,
        Instant createdAt,
        Instant updatedAt,
        long version) {
}
