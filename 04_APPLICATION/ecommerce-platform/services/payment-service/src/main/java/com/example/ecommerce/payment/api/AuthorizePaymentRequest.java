package com.example.ecommerce.payment.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record AuthorizePaymentRequest(
        @NotBlank @Size(max = 128) String orderId,
        @NotNull @Min(1) @Max(1_000_000_000L) Long amountMinor,
        @NotBlank @Pattern(regexp = "^[A-Z]{3}$") String currency,
        @NotBlank @Size(max = 64) String provider,
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9_-]{3,128}$") String paymentMethodToken,
        Boolean capture) {
}
