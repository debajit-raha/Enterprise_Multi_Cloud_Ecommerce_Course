package com.example.ecommerce.invoice.api;

import java.time.Instant;

public record DownloadUrlResponse(String invoiceId, String downloadUrl, Instant expiresAt) {
}
