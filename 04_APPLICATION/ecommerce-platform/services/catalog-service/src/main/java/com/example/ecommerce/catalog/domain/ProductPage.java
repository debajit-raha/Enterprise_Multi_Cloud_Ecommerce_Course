package com.example.ecommerce.catalog.domain;

import java.util.List;

public record ProductPage(List<Product> products, String nextCursor) {
}
