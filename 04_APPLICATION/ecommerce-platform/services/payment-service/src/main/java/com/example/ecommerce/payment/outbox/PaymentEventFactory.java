package com.example.ecommerce.payment.outbox;

import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

@Component
public class PaymentEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public PaymentEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent authorized(PaymentTransaction payment) {
        Map<String, Object> payload = basePayload(payment);
        payload.put("providerReference", payment.providerReference());
        payload.put("authorizedAt", payment.createdAt().toString());
        return build(payment, "payments.payment.authorized.v1",
                "ecom.payments.v1-payments.payment.authorized.v1-value", payload);
    }

    public OutboxEvent captured(PaymentTransaction payment) {
        Map<String, Object> payload = basePayload(payment);
        payload.put("providerReference", payment.providerReference());
        payload.put("capturedAt", payment.updatedAt().toString());
        return build(payment, "payments.payment.captured.v1",
                "ecom.payments.v1-payments.payment.captured.v1-value", payload);
    }

    public OutboxEvent failed(PaymentTransaction payment) {
        Map<String, Object> payload = basePayload(payment);
        payload.put("reasonCode", payment.failureReason());
        payload.put("failedAt", payment.updatedAt().toString());
        return build(payment, "payments.payment.failed.v1",
                "ecom.payments.v1-payments.payment.failed.v1-value", payload);
    }

    public OutboxEvent refunded(PaymentTransaction payment, PaymentRefund refund) {
        Map<String, Object> payload = basePayload(payment);
        payload.put("refundId", refund.id());
        payload.put("refundAmountMinor", refund.amountMinor());
        payload.put("reason", refund.reason());
        payload.put("refundedAt", refund.createdAt().toString());
        return build(payment, "payments.payment.refunded.v1",
                "ecom.payments.v1-payments.payment.refunded.v1-value", payload);
    }

    private Map<String, Object> basePayload(PaymentTransaction payment) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("paymentId", payment.id());
        payload.put("orderId", payment.orderId());
        payload.put("status", payment.status().name());
        payload.put("amount", Map.of("amountMinor", payment.amountMinor(), "currency", payment.currency()));
        payload.put("currency", payment.currency());
        payload.put("provider", payment.provider());
        return payload;
    }

    private OutboxEvent build(PaymentTransaction payment, String eventType, String schemaSubject,
                              Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "payment-service");
        envelope.put("aggregateType", "Payment");
        envelope.put("aggregateId", payment.id());
        envelope.put("correlationId", payment.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", payment.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, payment.id(),
                    payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
