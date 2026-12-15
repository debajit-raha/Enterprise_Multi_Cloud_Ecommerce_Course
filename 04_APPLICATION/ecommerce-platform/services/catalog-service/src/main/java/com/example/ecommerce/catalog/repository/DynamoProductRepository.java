package com.example.ecommerce.catalog.repository;

import com.example.ecommerce.catalog.config.CatalogDynamoDbProperties;
import com.example.ecommerce.catalog.domain.IdempotencyConflictException;
import com.example.ecommerce.catalog.domain.IdempotencyItem;
import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductNotFoundException;
import com.example.ecommerce.catalog.domain.ProductPage;
import com.example.ecommerce.catalog.domain.ProductStatus;
import com.example.ecommerce.catalog.domain.ProductVersionConflictException;
import com.example.ecommerce.catalog.domain.SkuAlreadyExistsException;
import com.example.ecommerce.catalog.outbox.OutboxRecord;
import org.springframework.stereotype.Repository;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.Delete;
import software.amazon.awssdk.services.dynamodb.model.GetItemRequest;
import software.amazon.awssdk.services.dynamodb.model.GetItemResponse;
import software.amazon.awssdk.services.dynamodb.model.Put;
import software.amazon.awssdk.services.dynamodb.model.QueryRequest;
import software.amazon.awssdk.services.dynamodb.model.QueryResponse;
import software.amazon.awssdk.services.dynamodb.model.TransactionCanceledException;
import software.amazon.awssdk.services.dynamodb.model.TransactWriteItem;
import software.amazon.awssdk.services.dynamodb.model.TransactWriteItemsRequest;
import software.amazon.awssdk.services.dynamodb.model.Update;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

@Repository
public class DynamoProductRepository implements ProductRepository {
    private static final String GSI1 = "GSI1";

    private final DynamoDbClient dynamoDbClient;
    private final String tableName;

    public DynamoProductRepository(DynamoDbClient dynamoDbClient, CatalogDynamoDbProperties properties) {
        this.dynamoDbClient = dynamoDbClient;
        this.tableName = properties.getTableName();
    }

    @Override
    public Optional<Product> findById(String productId) {
        GetItemResponse response = dynamoDbClient.getItem(GetItemRequest.builder()
                .tableName(tableName)
                .key(productKey(productId))
                .build());
        return response.hasItem() && !response.item().isEmpty()
                ? Optional.of(mapProduct(response.item()))
                : Optional.empty();
    }

    @Override
    public Optional<Product> findBySku(String sku) {
        GetItemResponse response = dynamoDbClient.getItem(GetItemRequest.builder()
                .tableName(tableName)
                .key(skuKey(sku))
                .build());
        if (!response.hasItem() || response.item().isEmpty() || !response.item().containsKey("PRODUCT_ID")) {
            return Optional.empty();
        }
        return findById(response.item().get("PRODUCT_ID").s());
    }

    @Override
    public Optional<IdempotencyItem> findIdempotency(String idempotencyKey) {
        GetItemResponse response = dynamoDbClient.getItem(GetItemRequest.builder()
                .tableName(tableName)
                .key(idempotencyKey(idempotencyKey))
                .build());
        if (!response.hasItem() || response.item().isEmpty()) {
            return Optional.empty();
        }
        Map<String, AttributeValue> item = response.item();
        return Optional.of(new IdempotencyItem(
                idempotencyKey,
                item.get("REQUEST_HASH").s(),
                item.get("PRODUCT_ID").s(),
                Instant.parse(item.get("CREATED_AT").s())));
    }

    @Override
    public Product create(Product product, IdempotencyItem idempotency, OutboxRecord outbox) {
        List<TransactWriteItem> items = List.of(
                putItem(productItem(product), "attribute_not_exists(PK)"),
                putItem(skuItem(product.sku(), product.productId(), product.createdAt()),
                        "attribute_not_exists(PK)"),
                putItem(idempotencyItem(idempotency), "attribute_not_exists(PK)"),
                putItem(outboxItem(outbox), "attribute_not_exists(PK)"));
        try {
            dynamoDbClient.transactWriteItems(TransactWriteItemsRequest.builder()
                    .transactItems(items)
                    .build());
            return product;
        } catch (TransactionCanceledException ex) {
            Optional<IdempotencyItem> existing = findIdempotency(idempotency.idempotencyKey());
            if (existing.isPresent()) {
                if (existing.get().requestHash().equals(idempotency.requestHash())) {
                    return findById(existing.get().productId())
                            .orElseThrow(() -> new ProductNotFoundException(existing.get().productId(), ex));
                }
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different product request", ex);
            }
            if (findBySku(product.sku()).isPresent()) {
                throw new SkuAlreadyExistsException(product.sku(), ex);
            }
            throw new IllegalStateException("Product creation transaction was cancelled", ex);
        }
    }

    @Override
    public Product update(Product current, Product updated, OutboxRecord outbox) {
        List<TransactWriteItem> items = new ArrayList<>();
        Map<String, AttributeValue> values = new HashMap<>();
        values.put(":sku", string(updated.sku()));
        values.put(":title", string(updated.title()));
        values.put(":price", number(updated.priceAmountMinor()));
        values.put(":currency", string(updated.currency()));
        values.put(":category", string(updated.category()));
        values.put(":status", string(updated.status().name()));
        values.put(":newVersion", number(updated.version()));
        values.put(":expectedVersion", number(current.version()));
        values.put(":updatedAt", string(updated.updatedAt().toString()));
        values.put(":gsi1pk", string(gsi1Pk(updated.status())));
        values.put(":gsi1sk", string(gsi1Sk(updated)));
        Map<String, String> names = new HashMap<>();
        names.put("#pk", "PK");
        names.put("#sku", "SKU");
        names.put("#title", "TITLE");
        names.put("#price", "PRICE_AMOUNT_MINOR");
        names.put("#currency", "CURRENCY");
        names.put("#category", "CATEGORY");
        names.put("#status", "STATUS");
        names.put("#version", "VERSION");
        names.put("#updatedAt", "UPDATED_AT");
        names.put("#gsi1pk", "GSI1PK");
        names.put("#gsi1sk", "GSI1SK");
        items.add(TransactWriteItem.builder()
                .update(Update.builder()
                        .tableName(tableName)
                        .key(productKey(updated.productId()))
                        .updateExpression("SET #sku = :sku, #title = :title, #price = :price, "
                                + "#currency = :currency, #category = :category, #status = :status, "
                                + "#version = :newVersion, #updatedAt = :updatedAt, "
                                + "#gsi1pk = :gsi1pk, #gsi1sk = :gsi1sk")
                        .conditionExpression("attribute_exists(#pk) AND #version = :expectedVersion")
                        .expressionAttributeNames(names)
                        .expressionAttributeValues(values)
                        .build())
                .build());
        if (!current.sku().equals(updated.sku())) {
            items.add(TransactWriteItem.builder()
                    .delete(Delete.builder()
                            .tableName(tableName)
                            .key(skuKey(current.sku()))
                            .conditionExpression("attribute_exists(#pk) AND #productId = :productId")
                            .expressionAttributeNames(Map.of("#pk", "PK", "#productId", "PRODUCT_ID"))
                            .expressionAttributeValues(Map.of(":productId", string(updated.productId())))
                            .build())
                    .build());
            items.add(putItem(skuItem(updated.sku(), updated.productId(), updated.createdAt()),
                    "attribute_not_exists(PK)"));
        }
        items.add(putItem(outboxItem(outbox), "attribute_not_exists(PK)"));
        try {
            dynamoDbClient.transactWriteItems(TransactWriteItemsRequest.builder()
                    .transactItems(items)
                    .build());
            return updated;
        } catch (TransactionCanceledException ex) {
            Optional<Product> currentNow = findById(updated.productId());
            if (currentNow.isEmpty()) {
                throw new ProductNotFoundException(updated.productId(), ex);
            }
            if (!current.sku().equals(updated.sku()) && findBySku(updated.sku()).isPresent()) {
                throw new SkuAlreadyExistsException(updated.sku(), ex);
            }
            throw new ProductVersionConflictException(updated.productId(), current.version(), ex);
        }
    }

    @Override
    public Product archive(Product current, Product archived, OutboxRecord outbox) {
        Map<String, AttributeValue> values = new HashMap<>();
        values.put(":status", string(archived.status().name()));
        values.put(":newVersion", number(archived.version()));
        values.put(":expectedVersion", number(current.version()));
        values.put(":updatedAt", string(archived.updatedAt().toString()));
        values.put(":gsi1pk", string(gsi1Pk(archived.status())));
        values.put(":gsi1sk", string(gsi1Sk(archived)));
        Map<String, String> names = new HashMap<>();
        names.put("#pk", "PK");
        names.put("#status", "STATUS");
        names.put("#version", "VERSION");
        names.put("#updatedAt", "UPDATED_AT");
        names.put("#gsi1pk", "GSI1PK");
        names.put("#gsi1sk", "GSI1SK");
        List<TransactWriteItem> items = List.of(
                TransactWriteItem.builder()
                        .update(Update.builder()
                                .tableName(tableName)
                                .key(productKey(archived.productId()))
                                .updateExpression("SET #status = :status, #version = :newVersion, "
                                        + "#updatedAt = :updatedAt, #gsi1pk = :gsi1pk, #gsi1sk = :gsi1sk")
                                .conditionExpression("attribute_exists(#pk) AND #version = :expectedVersion")
                                .expressionAttributeNames(names)
                                .expressionAttributeValues(values)
                                .build())
                        .build(),
                putItem(outboxItem(outbox), "attribute_not_exists(PK)"));
        try {
            dynamoDbClient.transactWriteItems(TransactWriteItemsRequest.builder()
                    .transactItems(items)
                    .build());
            return archived;
        } catch (TransactionCanceledException ex) {
            Optional<Product> currentNow = findById(archived.productId());
            if (currentNow.isPresent() && currentNow.get().status() == ProductStatus.ARCHIVED) {
                return currentNow.get();
            }
            throw new ProductVersionConflictException(archived.productId(), current.version(), ex);
        }
    }

    @Override
    public ProductPage search(String status, String category, int limit, String cursor) {
        Map<String, AttributeValue> values = new HashMap<>();
        values.put(":statusPartition", string(gsi1Pk(ProductStatus.valueOf(status))));
        String keyCondition = "GSI1PK = :statusPartition";
        if (category != null) {
            keyCondition += " AND begins_with(GSI1SK, :categoryPrefix)";
            values.put(":categoryPrefix", string("CATEGORY#" + category + "#"));
        }
        QueryRequest.Builder builder = QueryRequest.builder()
                .tableName(tableName)
                .indexName(GSI1)
                .keyConditionExpression(keyCondition)
                .expressionAttributeValues(values)
                .limit(limit)
                .scanIndexForward(true);
        if (cursor != null) {
            builder.exclusiveStartKey(decodeCursor(cursor));
        }
        QueryResponse response = dynamoDbClient.query(builder.build());
        List<Product> products = response.items().stream().map(this::mapProduct).toList();
        String nextCursor = response.hasLastEvaluatedKey() && !response.lastEvaluatedKey().isEmpty()
                ? encodeCursor(response.lastEvaluatedKey())
                : null;
        return new ProductPage(products, nextCursor);
    }

    private TransactWriteItem putItem(Map<String, AttributeValue> item, String conditionExpression) {
        return TransactWriteItem.builder()
                .put(Put.builder()
                        .tableName(tableName)
                        .item(item)
                        .conditionExpression(conditionExpression)
                        .build())
                .build();
    }

    private Map<String, AttributeValue> productItem(Product product) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string(productKeyValue(product.productId())));
        item.put("SK", string("METADATA"));
        item.put("PRODUCT_ID", string(product.productId()));
        item.put("SKU", string(product.sku()));
        item.put("TITLE", string(product.title()));
        item.put("PRICE_AMOUNT_MINOR", number(product.priceAmountMinor()));
        item.put("CURRENCY", string(product.currency()));
        item.put("CATEGORY", string(product.category()));
        item.put("STATUS", string(product.status().name()));
        item.put("VERSION", number(product.version()));
        item.put("CREATED_AT", string(product.createdAt().toString()));
        item.put("UPDATED_AT", string(product.updatedAt().toString()));
        item.put("GSI1PK", string(gsi1Pk(product.status())));
        item.put("GSI1SK", string(gsi1Sk(product)));
        return item;
    }

    private Map<String, AttributeValue> skuItem(String sku, String productId, Instant createdAt) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string("SKU#" + sku));
        item.put("SK", string("UNIQUENESS"));
        item.put("PRODUCT_ID", string(productId));
        item.put("SKU", string(sku));
        item.put("CREATED_AT", string(createdAt.toString()));
        return item;
    }

    private Map<String, AttributeValue> idempotencyItem(IdempotencyItem idempotency) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string("IDEMPOTENCY#" + idempotency.idempotencyKey()));
        item.put("SK", string("REQUEST"));
        item.put("REQUEST_HASH", string(idempotency.requestHash()));
        item.put("PRODUCT_ID", string(idempotency.productId()));
        item.put("CREATED_AT", string(idempotency.createdAt().toString()));
        return item;
    }

    private Map<String, AttributeValue> outboxItem(OutboxRecord outbox) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string("OUTBOX#" + outbox.eventId()));
        item.put("SK", string("EVENT"));
        item.put("EVENT_ID", string(outbox.eventId().toString()));
        item.put("EVENT_TYPE", string(outbox.eventType()));
        item.put("AGGREGATE_ID", string(outbox.aggregateId()));
        item.put("PAYLOAD", string(outbox.payloadJson()));
        item.put("HEADERS", string(outbox.headersJson()));
        item.put("CREATED_AT", string(outbox.createdAt().toString()));
        return item;
    }

    private Product mapProduct(Map<String, AttributeValue> item) {
        return new Product(
                item.get("PRODUCT_ID").s(),
                item.get("SKU").s(),
                item.get("TITLE").s(),
                Long.parseLong(item.get("PRICE_AMOUNT_MINOR").n()),
                item.get("CURRENCY").s(),
                item.get("CATEGORY").s(),
                ProductStatus.valueOf(item.get("STATUS").s()),
                Long.parseLong(item.get("VERSION").n()),
                Instant.parse(item.get("CREATED_AT").s()),
                Instant.parse(item.get("UPDATED_AT").s()));
    }

    private static Map<String, AttributeValue> productKey(String productId) {
        return Map.of("PK", string(productKeyValue(productId)), "SK", string("METADATA"));
    }

    private static Map<String, AttributeValue> skuKey(String sku) {
        return Map.of("PK", string("SKU#" + sku), "SK", string("UNIQUENESS"));
    }

    private static Map<String, AttributeValue> idempotencyKey(String idempotencyKey) {
        return Map.of("PK", string("IDEMPOTENCY#" + idempotencyKey), "SK", string("REQUEST"));
    }

    private static String productKeyValue(String productId) {
        return "PRODUCT#" + productId;
    }

    private static String gsi1Pk(ProductStatus status) {
        return "STATUS#" + status.name();
    }

    private static String gsi1Sk(Product product) {
        return "CATEGORY#" + product.category() + "#" + product.createdAt() + "#" + product.productId();
    }

    private static AttributeValue string(String value) {
        return AttributeValue.builder().s(value).build();
    }

    private static AttributeValue number(long value) {
        return AttributeValue.builder().n(Long.toString(value)).build();
    }

    private static String encodeCursor(Map<String, AttributeValue> key) {
        String raw = valueOf(key, "PK") + "|" + valueOf(key, "SK") + "|"
                + valueOf(key, "GSI1PK") + "|" + valueOf(key, "GSI1SK");
        return Base64.getUrlEncoder().withoutPadding().encodeToString(raw.getBytes(StandardCharsets.UTF_8));
    }

    private static Map<String, AttributeValue> decodeCursor(String cursor) {
        try {
            String raw = new String(Base64.getUrlDecoder().decode(cursor), StandardCharsets.UTF_8);
            String[] parts = raw.split("\\|", -1);
            if (parts.length != 4 || parts[0].isBlank() || parts[1].isBlank()) {
                throw new IllegalArgumentException("cursor is malformed");
            }
            return Map.of(
                    "PK", string(parts[0]),
                    "SK", string(parts[1]),
                    "GSI1PK", string(parts[2]),
                    "GSI1SK", string(parts[3]));
        } catch (IllegalArgumentException ex) {
            throw new IllegalArgumentException("cursor is invalid", ex);
        }
    }

    private static String valueOf(Map<String, AttributeValue> item, String attribute) {
        AttributeValue value = item.get(attribute);
        return value != null && value.s() != null ? value.s() : "";
    }
}
