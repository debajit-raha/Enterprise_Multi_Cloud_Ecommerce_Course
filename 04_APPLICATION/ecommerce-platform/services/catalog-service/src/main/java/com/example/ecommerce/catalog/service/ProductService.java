package com.example.ecommerce.catalog.service;

import com.example.ecommerce.catalog.api.CreateProductRequest;
import com.example.ecommerce.catalog.api.PatchProductRequest;
import com.example.ecommerce.catalog.api.UpdateProductRequest;
import com.example.ecommerce.catalog.domain.IdempotencyConflictException;
import com.example.ecommerce.catalog.domain.IdempotencyItem;
import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductNotFoundException;
import com.example.ecommerce.catalog.domain.ProductPage;
import com.example.ecommerce.catalog.domain.ProductStatus;
import com.example.ecommerce.catalog.domain.ProductVersionConflictException;
import com.example.ecommerce.catalog.outbox.CatalogEventFactory;
import com.example.ecommerce.catalog.outbox.OutboxRecord;
import com.example.ecommerce.catalog.repository.ProductRepository;
import com.example.ecommerce.catalog.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import java.util.regex.Pattern;

@Service
public class ProductService {
    private static final int MAX_LIMIT = 100;
    private static final Pattern CATEGORY_PATTERN = Pattern.compile("^[A-Za-z0-9._-]{1,64}$");
    private static final Pattern REASON_PATTERN = Pattern.compile("^[A-Za-z0-9._-]{1,64}$");

    private final ProductRepository repository;
    private final CatalogEventFactory eventFactory;
    private final Clock clock;

    public ProductService(ProductRepository repository, CatalogEventFactory eventFactory, Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.clock = clock;
    }

    public Product create(String idempotencyKey, CreateProductRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String sku = requireNonBlank(request.sku(), "sku");
        String title = requireNonBlank(request.title(), "title");
        String currency = requireNonBlank(request.currency(), "currency");
        String category = requireNonBlank(request.category(), "category");
        long price = request.priceAmountMinor();
        String requestHash = createHash(sku, title, price, currency, category);

        var existingIdempotency = repository.findIdempotency(key);
        if (existingIdempotency.isPresent()) {
            if (!existingIdempotency.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different product request");
            }
            return repository.findById(existingIdempotency.get().productId())
                    .orElseThrow(() -> new ProductNotFoundException(existingIdempotency.get().productId()));
        }

        Instant now = clock.instant();
        String productId = "prd_" + UUID.randomUUID().toString().replace("-", "");
        Product product = new Product(
                productId, sku, title, price, currency, category, ProductStatus.ACTIVE,
                0L, now, now);
        IdempotencyItem idempotency = new IdempotencyItem(key, requestHash, productId, now);
        OutboxRecord outbox = eventFactory.created(product, CorrelationIdFilter.currentCorrelationId());
        return repository.create(product, idempotency, outbox);
    }

    public Product getById(String productId) {
        return repository.findById(productId)
                .orElseThrow(() -> new ProductNotFoundException(productId));
    }

    public Product getBySku(String sku) {
        String normalizedSku = requireNonBlank(sku, "sku");
        return repository.findBySku(normalizedSku)
                .orElseThrow(() -> new ProductNotFoundException("sku:" + normalizedSku));
    }

    public ProductPage list(String category, String status, int limit, String cursor) {
        int effectiveLimit = limit;
        if (effectiveLimit < 1 || effectiveLimit > MAX_LIMIT) {
            throw new IllegalArgumentException("limit must be between 1 and " + MAX_LIMIT);
        }
        String normalizedStatus;
        try {
            normalizedStatus = (StringUtils.hasText(status) ? status.trim() : "ACTIVE")
                    .toUpperCase(Locale.ROOT);
            ProductStatus.valueOf(normalizedStatus);
        } catch (IllegalArgumentException ex) {
            throw new IllegalArgumentException("status must be ACTIVE or ARCHIVED", ex);
        }
        String normalizedCategory = null;
        if (StringUtils.hasText(category)) {
            normalizedCategory = category.trim();
            if (!CATEGORY_PATTERN.matcher(normalizedCategory).matches()) {
                throw new IllegalArgumentException("category has an invalid format");
            }
        }
        if (cursor != null && cursor.isBlank()) {
            cursor = null;
        }
        return repository.search(normalizedStatus, normalizedCategory, effectiveLimit, cursor);
    }

    public Product replace(String productId, UpdateProductRequest request) {
        Product current = getById(productId);
        if (current.version() != request.version()) {
            throw new ProductVersionConflictException(productId, request.version());
        }
        String sku = requireNonBlank(request.sku(), "sku");
        String title = requireNonBlank(request.title(), "title");
        String currency = requireNonBlank(request.currency(), "currency");
        String category = requireNonBlank(request.category(), "category");
        long price = request.priceAmountMinor();
        List<String> changedFields = new ArrayList<>();
        if (!current.sku().equals(sku)) {
            changedFields.add("sku");
        }
        if (!current.title().equals(title)) {
            changedFields.add("title");
        }
        if (current.priceAmountMinor() != price) {
            changedFields.add("priceAmountMinor");
        }
        if (!current.currency().equals(currency)) {
            changedFields.add("currency");
        }
        if (!current.category().equals(category)) {
            changedFields.add("category");
        }
        if (current.status() != request.status()) {
            changedFields.add("status");
        }
        if (changedFields.isEmpty()) {
            return current;
        }
        Instant now = clock.instant();
        Product updated = new Product(
                current.productId(), sku, title, price, currency, category, request.status(),
                current.version() + 1, current.createdAt(), now);
        OutboxRecord outbox = eventFactory.updated(
                updated, changedFields, CorrelationIdFilter.currentCorrelationId());
        return repository.update(current, updated, outbox);
    }

    public Product patch(String productId, PatchProductRequest request) {
        Product current = getById(productId);
        if (current.version() != request.version()) {
            throw new ProductVersionConflictException(productId, request.version());
        }
        List<String> changedFields = new ArrayList<>();
        String title = current.title();
        if (request.title() != null) {
            title = requireNonBlank(request.title(), "title");
            if (!title.equals(current.title())) {
                changedFields.add("title");
            }
        }
        long price = current.priceAmountMinor();
        if (request.priceAmountMinor() != null) {
            price = request.priceAmountMinor();
            if (price != current.priceAmountMinor()) {
                changedFields.add("priceAmountMinor");
            }
        }
        String currency = current.currency();
        if (request.currency() != null) {
            currency = requireNonBlank(request.currency(), "currency");
            if (!currency.equals(current.currency())) {
                changedFields.add("currency");
            }
        }
        String category = current.category();
        if (request.category() != null) {
            category = requireNonBlank(request.category(), "category");
            if (!category.equals(current.category())) {
                changedFields.add("category");
            }
        }
        ProductStatus status = current.status();
        if (request.status() != null) {
            status = request.status();
            if (status != current.status()) {
                changedFields.add("status");
            }
        }
        if (changedFields.isEmpty()) {
            throw new IllegalArgumentException("At least one field must be provided for PATCH");
        }
        Instant now = clock.instant();
        Product updated = new Product(
                current.productId(), current.sku(), title, price, currency, category, status,
                current.version() + 1, current.createdAt(), now);
        OutboxRecord outbox = eventFactory.updated(
                updated, changedFields, CorrelationIdFilter.currentCorrelationId());
        return repository.update(current, updated, outbox);
    }

    public Product archive(String productId, String ifMatch, String reason) {
        long expectedVersion = parseVersion(ifMatch, "If-Match");
        String normalizedReason = requireNonBlank(reason, "reason");
        if (!REASON_PATTERN.matcher(normalizedReason).matches()) {
            throw new IllegalArgumentException("reason has an invalid format");
        }
        Product current = getById(productId);
        if (current.status() == ProductStatus.ARCHIVED) {
            return current;
        }
        if (current.version() != expectedVersion) {
            throw new ProductVersionConflictException(productId, expectedVersion);
        }
        Instant now = clock.instant();
        Product archived = new Product(
                current.productId(), current.sku(), current.title(), current.priceAmountMinor(),
                current.currency(), current.category(), ProductStatus.ARCHIVED,
                current.version() + 1, current.createdAt(), now);
        OutboxRecord outbox = eventFactory.archived(
                archived, normalizedReason, CorrelationIdFilter.currentCorrelationId());
        return repository.archive(current, archived, outbox);
    }

    private static long parseVersion(String value, String name) {
        String trimmed = requireNonBlank(value, name).replace("\"", "");
        try {
            return Long.parseLong(trimmed);
        } catch (NumberFormatException ex) {
            throw new IllegalArgumentException(name + " must be a non-negative integer version", ex);
        }
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String createHash(
            String sku, String title, long price, String currency, String category) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest((sku + "|" + title + "|" + price + "|" + currency + "|" + category)
                            .getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
