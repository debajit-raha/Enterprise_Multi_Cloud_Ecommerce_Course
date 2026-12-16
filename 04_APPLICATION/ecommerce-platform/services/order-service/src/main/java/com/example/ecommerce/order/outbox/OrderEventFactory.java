package com.example.ecommerce.order.outbox;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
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
public class OrderEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public OrderEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent orderPlaced(Order order) {
        Map<String, Object> payload = basePayload(order);
        payload.put("placedAt", order.createdAt().toString());
        return build(order, "orders.order.placed.v1", "ecom.orders.v1-orders.order.placed.v1-value", payload);
    }

    public OutboxEvent orderCancelled(Order order, String reason) {
        Map<String, Object> payload = basePayload(order);
        payload.put("reason", reason);
        payload.put("cancelledAt", order.updatedAt().toString());
        return build(order, "orders.order.cancelled.v1", "ecom.orders.v1-orders.order.cancelled.v1-value", payload);
    }

    public OutboxEvent orderConfirmed(Order order, String paymentId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("paymentId", paymentId);
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("confirmedAt", order.updatedAt().toString());
        return build(order, "orders.order.confirmed.v1",
                "ecom.orders.v1-orders.order.confirmed.v1-value", payload);
    }

    public OutboxEvent orderFailed(Order order, String reasonCode, String failedStep) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("reasonCode", reasonCode);
        payload.put("failedStep", failedStep);
        payload.put("failedAt", order.updatedAt().toString());
        return build(order, "orders.order.failed.v1",
                "ecom.orders.v1-orders.order.failed.v1-value", payload);
    }

    private Map<String, Object> basePayload(Order order) {
        List<Map<String, Object>> lines = new ArrayList<>();
        for (OrderLine line : order.lines()) {
            Map<String, Object> lineMap = new LinkedHashMap<>();
            lineMap.put("sku", line.sku());
            lineMap.put("quantity", line.quantity());
            lineMap.put("unitPriceMinor", line.unitPriceMinor());
            lineMap.put("lineTotalMinor", line.lineTotalMinor());
            lines.add(lineMap);
        }
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("lines", lines);
        payload.put("total", Map.of("amountMinor", order.totalAmountMinor(), "currency", order.currency()));
        payload.put("currency", order.currency());
        return payload;
    }

    private OutboxEvent build(Order order, String eventType, String schemaSubject, Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "order-service");
        envelope.put("aggregateType", "Order");
        envelope.put("aggregateId", order.id());
        envelope.put("correlationId", order.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", order.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, order.id(), payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
