package com.example.ecommerce.invoice.outbox;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

@Component
public class InvoiceEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public InvoiceEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent uploadRequested(Invoice invoice) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("orderId", invoice.orderId());
        payload.put("objectKey", invoice.objectKey());
        payload.put("expiresAt", invoice.uploadExpiresAt().toString());
        payload.put("contentType", invoice.contentType());
        payload.put("sizeBytes", invoice.expectedSizeBytes());
        return build(invoice, "invoices.invoice.upload_requested.v1",
                "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value", payload);
    }

    public OutboxEvent processed(Invoice invoice, Document document) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("orderId", invoice.orderId());
        payload.put("documentId", document.id());
        payload.put("objectKey", document.objectKey());
        payload.put("status", invoice.status().name());
        payload.put("contentType", document.contentType());
        payload.put("sizeBytes", document.actualSizeBytes());
        payload.put("processedAt", invoice.processedAt().toString());
        return build(invoice, "invoices.invoice.processed.v1",
                "ecom.invoices.v1-invoices.invoice.processed.v1-value", payload);
    }

    public OutboxEvent failed(Invoice invoice) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("orderId", invoice.orderId());
        payload.put("reasonCode", invoice.failureReason());
        payload.put("quarantineReference", invoice.objectKey());
        payload.put("failedAt", invoice.uploadedAt().toString());
        return build(invoice, "invoices.invoice.failed.v1",
                "ecom.invoices.v1-invoices.invoice.failed.v1-value", payload);
    }

    private OutboxEvent build(Invoice invoice, String eventType, String schemaSubject,
                              Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "invoice-service");
        envelope.put("aggregateType", "Invoice");
        envelope.put("aggregateId", invoice.id());
        envelope.put("correlationId", invoice.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", invoice.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, invoice.id(),
                    payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
