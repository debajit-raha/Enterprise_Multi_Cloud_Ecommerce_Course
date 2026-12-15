package com.example.ecommerce.invoice.domain;

import java.time.Instant;

public record Document(
        String id,
        String invoiceId,
        String objectKey,
        String fileName,
        String contentType,
        long actualSizeBytes,
        String actualSha256,
        Instant createdAt) {
}
