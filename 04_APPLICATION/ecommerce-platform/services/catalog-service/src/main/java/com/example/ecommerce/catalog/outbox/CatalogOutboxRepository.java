package com.example.ecommerce.catalog.outbox;

import com.example.ecommerce.catalog.config.CatalogDynamoDbProperties;
import org.springframework.stereotype.Repository;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.PutItemRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanResponse;
import software.amazon.awssdk.services.dynamodb.model.UpdateItemRequest;

import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Repository
public class CatalogOutboxRepository {
    private static final String OUTBOX_PK_PREFIX = "OUTBOX#";

    private final DynamoDbClient dynamoDbClient;
    private final String tableName;

    public CatalogOutboxRepository(DynamoDbClient dynamoDbClient, CatalogDynamoDbProperties properties) {
        this.dynamoDbClient = dynamoDbClient;
        this.tableName = properties.getTableName();
    }

    // Local slice uses a filtered Scan; for high-volume production prefer a dedicated outbox GSI/Streams or lease-based claim.
    // The PUBLISHED_AT condition makes markPublished idempotent under a duplicate relay attempt.
    public List<OutboxMessage> findDue(int limit, int maxAttempts) {
        List<OutboxMessage> messages = new ArrayList<>();
        Map<String, AttributeValue> exclusiveStartKey = null;
        while (messages.size() < limit) {
            ScanRequest.Builder builder = ScanRequest.builder()
                    .tableName(tableName)
                    .filterExpression("begins_with(PK, :prefix) AND attribute_not_exists(PUBLISHED_AT) "
                            + "AND (attribute_not_exists(ATTEMPTS) OR ATTEMPTS < :maxAttempts)")
                    .expressionAttributeValues(Map.of(
                            ":prefix", string(OUTBOX_PK_PREFIX),
                            ":maxAttempts", number(maxAttempts)))
                    .limit(limit);
            if (exclusiveStartKey != null) {
                builder.exclusiveStartKey(exclusiveStartKey);
            }
            ScanResponse response = dynamoDbClient.scan(builder.build());
            for (Map<String, AttributeValue> item : response.items()) {
                messages.add(mapMessage(item));
                if (messages.size() >= limit) {
                    break;
                }
            }
            if (!response.hasLastEvaluatedKey() || response.lastEvaluatedKey().isEmpty()) {
                break;
            }
            exclusiveStartKey = response.lastEvaluatedKey();
        }
        return messages;
    }

    public void markPublished(UUID eventId, Instant publishedAt) {
        Map<String, AttributeValue> key = outboxKey(eventId);
        dynamoDbClient.updateItem(UpdateItemRequest.builder()
                .tableName(tableName)
                .key(key)
                .updateExpression("SET PUBLISHED_AT = :publishedAt, #status = :status REMOVE LAST_ERROR")
                .conditionExpression("attribute_exists(PK) AND attribute_not_exists(PUBLISHED_AT)")
                .expressionAttributeNames(Map.of("#status", "STATUS"))
                .expressionAttributeValues(Map.of(
                        ":publishedAt", string(publishedAt.toString()),
                        ":status", string("PUBLISHED")))
                .build());
    }

    public void markFailed(UUID eventId, String error) {
        Map<String, AttributeValue> key = outboxKey(eventId);
        dynamoDbClient.updateItem(UpdateItemRequest.builder()
                .tableName(tableName)
                .key(key)
                .updateExpression("SET ATTEMPTS = if_not_exists(ATTEMPTS, :zero) + :one, "
                        + "LAST_ERROR = :error, #status = :status")
                .conditionExpression("attribute_exists(PK) AND attribute_not_exists(PUBLISHED_AT)")
                .expressionAttributeNames(Map.of("#status", "STATUS"))
                .expressionAttributeValues(Map.of(
                        ":zero", number(0),
                        ":one", number(1),
                        ":error", string(truncate(error)),
                        ":status", string("RETRY_PENDING")))
                .build());
    }

    public void putOutboxItem(OutboxRecord outbox) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string(OUTBOX_PK_PREFIX + outbox.eventId()));
        item.put("SK", string("EVENT"));
        item.put("EVENT_ID", string(outbox.eventId().toString()));
        item.put("EVENT_TYPE", string(outbox.eventType()));
        item.put("AGGREGATE_ID", string(outbox.aggregateId()));
        item.put("PAYLOAD", string(outbox.payloadJson()));
        item.put("HEADERS", string(outbox.headersJson()));
        item.put("CREATED_AT", string(outbox.createdAt().toString()));
        dynamoDbClient.putItem(PutItemRequest.builder().tableName(tableName).item(item).build());
    }

    public Map<String, AttributeValue> getOutboxItem(UUID eventId) {
        return dynamoDbClient.getItem(software.amazon.awssdk.services.dynamodb.model.GetItemRequest.builder()
                        .tableName(tableName)
                        .key(outboxKey(eventId))
                        .build())
                .item();
    }

    private OutboxMessage mapMessage(Map<String, AttributeValue> item) {
        UUID eventId = UUID.fromString(item.get("EVENT_ID").s());
        return new OutboxMessage(
                UUID.fromString(item.get("PK").s().substring(OUTBOX_PK_PREFIX.length())),
                eventId,
                item.get("EVENT_TYPE").s(),
                item.get("AGGREGATE_ID").s(),
                item.get("PAYLOAD").s(),
                item.containsKey("HEADERS") ? item.get("HEADERS").s() : "{}",
                Instant.parse(item.get("CREATED_AT").s()),
                attributeInt(item.get("ATTEMPTS")));
    }

    private static Map<String, AttributeValue> outboxKey(UUID eventId) {
        return Map.of("PK", string(OUTBOX_PK_PREFIX + eventId), "SK", string("EVENT"));
    }

    private static int attributeInt(AttributeValue value) {
        return value == null || value.n() == null ? 0 : Integer.parseInt(value.n());
    }

    private static String truncate(String value) {
        if (value == null) {
            return "unknown error";
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }

    private static AttributeValue string(String value) {
        return AttributeValue.builder().s(value).build();
    }

    private static AttributeValue number(long value) {
        return AttributeValue.builder().n(Long.toString(value)).build();
    }
}
