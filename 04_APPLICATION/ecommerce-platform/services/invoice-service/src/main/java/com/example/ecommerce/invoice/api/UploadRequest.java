package com.example.ecommerce.invoice.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record UploadRequest(
        @NotBlank @Size(max = 128) String orderId,
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,128}$") String fileName,
        @NotBlank @Size(max = 128) String contentType,
        @NotNull @Min(1) @Max(1_000_000_000L) Long sizeBytes,
        @NotBlank @Pattern(regexp = "^[a-f0-9]{64}$") String sha256) {
}
