package com.example.ecommerce.order.api;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record CompensateOrderRequest(
        @NotBlank @Size(max = 64) @Pattern(regexp = "^[A-Z0-9_]{3,64}$") String reason) {
}
