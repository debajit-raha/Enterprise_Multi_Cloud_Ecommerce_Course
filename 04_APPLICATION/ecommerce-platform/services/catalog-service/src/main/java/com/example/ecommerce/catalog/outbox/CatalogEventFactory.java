package com.example.ecommerce.catalog.outbox;

import com.example.ecommerce.catalog.domain.Product;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Component
public class CatalogEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public CatalogEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxRecord created(Product product, String correlationId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("productId", product.productId());
        payload.put("sku", product.sku());
        payload.put("title", product.title());
        payload.put("price", Map.of("amountMinor", product.priceAmountMinor(), "currency", product.currency()));
        payload.put("currency", product.currency());
        payload.put("category", product.category());
        payload.put("status", product.status().name());
        payload.put("version", product.version());
        return build(product, correlationId, "catalog.product.created.v1",
                "ecom.catalog.v1-catalog.product.created.v1-value", payload);
    }

    public OutboxRecord updated(Product product, List<String> changedFields, String correlationId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("productId", product.productId());
        payload.put("changedFields", new ArrayList<>(changedFields));
        payload.put("version", product.version());
        payload.put("status", product.status().name());
        return build(product, correlationId, "catalog.product.updated.v1",
                "ecom.catalog.v1-catalog.product.updated.v1-value", payload);
    }

    public OutboxRecord archived(Product product, String reason, String correlationId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("productId", product.productId());
        payload.put("reason", reason);
        payload.put("version", product.version());
        return build(product, correlationId, "catalog.product.archived.v1",
                "ecom.catalog.v1-catalog.product.archived.v1-value", payload);
    }

    private OutboxRecord build(Product product, String correlationId, String eventType,
                               String schemaSubject, Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "catalog-service");
        envelope.put("aggregateType", "Product");
        envelope.put("aggregateId", product.productId());
        envelope.put("correlationId", correlationId);
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", correlationId);
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxRecord(eventId, eventType, product.productId(), payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize catalog outbox event", ex);
        }
    }
}
