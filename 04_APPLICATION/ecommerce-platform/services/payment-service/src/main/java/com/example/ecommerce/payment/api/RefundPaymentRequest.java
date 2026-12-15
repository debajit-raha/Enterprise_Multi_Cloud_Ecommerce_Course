package com.example.ecommerce.payment.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record RefundPaymentRequest(
        @NotNull @Min(1) @Max(1_000_000_000L) Long amountMinor,
        @NotBlank @Size(max = 64) String reason) {
}
