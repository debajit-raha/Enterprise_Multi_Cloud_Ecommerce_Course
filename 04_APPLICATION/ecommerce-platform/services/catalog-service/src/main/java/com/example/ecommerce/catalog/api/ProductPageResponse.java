package com.example.ecommerce.catalog.api;

import java.util.List;

public record ProductPageResponse(List<ProductResponse> products, String nextCursor) {
}
