package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;

import java.time.Instant;

public record UploadRequestResponse(
        String invoiceId,
        String orderId,
        String status,
        String objectKey,
        String uploadUrl,
        String contentType,
        long sizeBytes,
        String sha256,
        Instant expiresAt,
        Instant createdAt) {

    public static UploadRequestResponse from(Invoice invoice, String uploadUrl) {
        return new UploadRequestResponse(
                invoice.id(),
                invoice.orderId(),
                invoice.status().name(),
                invoice.objectKey(),
                uploadUrl,
                invoice.contentType(),
                invoice.expectedSizeBytes(),
                invoice.expectedSha256(),
                invoice.uploadExpiresAt(),
                invoice.createdAt());
    }
}
