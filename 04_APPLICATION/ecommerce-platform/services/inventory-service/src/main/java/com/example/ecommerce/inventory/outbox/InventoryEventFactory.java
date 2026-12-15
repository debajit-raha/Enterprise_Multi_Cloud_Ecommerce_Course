package com.example.ecommerce.inventory.outbox;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.StockItem;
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
public class InventoryEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public InventoryEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public List<OutboxEvent> stockReserved(Reservation reservation) {
        List<OutboxEvent> events = new ArrayList<>();
        for (ReservationLine line : reservation.lines()) {
            Map<String, Object> payload = new LinkedHashMap<>();
            payload.put("reservationId", reservation.id());
            payload.put("orderId", reservation.orderId());
            payload.put("sku", line.sku());
            payload.put("quantity", line.quantity());
            payload.put("status", reservation.status().name());
            events.add(build(reservation.id(), reservation.correlationId(),
                    "inventory.stock.reserved.v1",
                    "ecom.inventory.v1-inventory.stock.reserved.v1-value", payload));
        }
        return events;
    }

    public List<OutboxEvent> stockReleased(Reservation reservation, String reason) {
        List<OutboxEvent> events = new ArrayList<>();
        for (ReservationLine line : reservation.lines()) {
            Map<String, Object> payload = new LinkedHashMap<>();
            payload.put("reservationId", reservation.id());
            payload.put("orderId", reservation.orderId());
            payload.put("sku", line.sku());
            payload.put("quantity", line.quantity());
            payload.put("reason", reason);
            events.add(build(reservation.id(), reservation.correlationId(),
                    "inventory.stock.released.v1",
                    "ecom.inventory.v1-inventory.stock.released.v1-value", payload));
        }
        return events;
    }

    public OutboxEvent stockAdjusted(
            StockItem stockItem, int delta, String reason, String actorRef, String correlationId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("sku", stockItem.sku());
        payload.put("delta", delta);
        payload.put("reason", reason);
        payload.put("actorRef", actorRef);
        payload.put("onHandQuantity", stockItem.onHandQuantity());
        payload.put("reservedQuantity", stockItem.reservedQuantity());
        payload.put("availableQuantity", stockItem.availableQuantity());
        return build(stockItem.sku(), correlationId,
                "inventory.stock.adjusted.v1",
                "ecom.inventory.v1-inventory.stock.adjusted.v1-value", payload);
    }

    private OutboxEvent build(
            String aggregateId, String correlationId, String eventType, String schemaSubject,
            Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "inventory-service");
        envelope.put("aggregateType", "Inventory");
        envelope.put("aggregateId", aggregateId);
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
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, aggregateId,
                    payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
