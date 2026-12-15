package com.example.ecommerce.catalog.repository;

import com.example.ecommerce.catalog.domain.IdempotencyItem;
import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductPage;
import com.example.ecommerce.catalog.outbox.OutboxRecord;

import java.util.Optional;

public interface ProductRepository {
    Optional<Product> findById(String productId);

    Optional<Product> findBySku(String sku);

    Optional<IdempotencyItem> findIdempotency(String idempotencyKey);

    Product create(Product product, IdempotencyItem idempotency, OutboxRecord outbox);

    Product update(Product current, Product updated, OutboxRecord outbox);

    Product archive(Product current, Product archived, OutboxRecord outbox);

    ProductPage search(String status, String category, int limit, String cursor);
}
