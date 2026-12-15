package com.example.ecommerce.order.api;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

import java.util.List;

public record CreateOrderRequest(
        @NotBlank @Size(max = 128) String customerRef,
        @NotBlank @Pattern(regexp = "^[A-Z]{3}$") String currency,
        @NotEmpty @Size(max = 100) List<@Valid OrderLineRequest> lines) {

    public record OrderLineRequest(
            @NotBlank @Size(max = 128) String sku,
            @NotNull @Min(1) @Max(100_000) Integer quantity,
            @NotNull @Min(0) Long unitPriceMinor) {
    }
}
