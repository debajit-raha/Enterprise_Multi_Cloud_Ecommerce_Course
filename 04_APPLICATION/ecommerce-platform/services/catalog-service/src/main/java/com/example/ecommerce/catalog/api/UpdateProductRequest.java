package com.example.ecommerce.catalog.api;

import com.example.ecommerce.catalog.domain.ProductStatus;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record UpdateProductRequest(
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,64}$") String sku,
        @NotBlank @Size(max = 200) String title,
        @NotNull @Min(0) @Max(1_000_000_000L) Long priceAmountMinor,
        @NotBlank @Pattern(regexp = "^[A-Z]{3}$") String currency,
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,64}$") String category,
        @NotNull ProductStatus status,
        @NotNull @Min(0) Long version) {
}
