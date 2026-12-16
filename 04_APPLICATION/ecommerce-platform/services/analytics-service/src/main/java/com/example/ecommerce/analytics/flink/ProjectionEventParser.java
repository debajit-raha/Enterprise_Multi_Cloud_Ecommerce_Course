package com.example.ecommerce.analytics.flink;

import org.apache.flink.api.common.functions.FlatMapFunction;
import org.apache.flink.util.Collector;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.time.Instant;

/**
 * Parses versioned event envelopes into ProjectionEvent POJOs. Unsupported
 * event types are ignored; malformed JSON is ignored so one poison record
 * cannot stop a partition. Production deployments should add a DLQ side
 * output (documented as a limitation of this slice).
 */
public class ProjectionEventParser implements FlatMapFunction<String, ProjectionEvent> {
    private static final Logger log = LoggerFactory.getLogger(ProjectionEventParser.class);
    private static final long serialVersionUID = 1L;
    private transient ObjectMapper mapper;

    @Override
    public void flatMap(String value, Collector<ProjectionEvent> out) {
        JsonNode root;
        try {
            root = mapper().readTree(value);
        } catch (RuntimeException ex) {
            log.debug("Skipping malformed analytics event JSON: {}", ex.getClass().getSimpleName());
            return;
        }
        if (root == null || !root.isObject()) {
            return;
        }
        String eventType = text(root, "eventType");
        JsonNode payload = root.get("payload");
        if (eventType == null || payload == null || !payload.isObject()) {
            return;
        }
        long occurredAtMillis;
        switch (eventType) {
            case "orders.order.placed.v1" -> {
                occurredAtMillis = parseMillis(firstText(payload, "placedAt", root, "occurredAt"));
                if (occurredAtMillis <= 0) {
                    return;
                }
                String currency = text(payload, "currency");
                if (currency == null && payload.get("total") != null) {
                    currency = text(payload.get("total"), "currency");
                }
                long amountMinor = longValue(payload.get("total"), "amountMinor");
                if (currency == null || amountMinor < 0) {
                    return;
                }
                out.collect(new ProjectionEvent(
                        "ORDER_PLACED", occurredAtMillis, currency, amountMinor, null, null));
            }
            case "payments.payment.failed.v1" -> {
                occurredAtMillis = parseMillis(firstText(payload, "failedAt", root, "occurredAt"));
                if (occurredAtMillis <= 0) {
                    return;
                }
                String reason = text(payload, "reasonCode");
                out.collect(new ProjectionEvent(
                        "FAILURE", occurredAtMillis, null, 0L, "PAYMENT",
                        reason == null || reason.isBlank() ? "UNKNOWN" : reason));
            }
            case "invoices.invoice.failed.v1" -> {
                occurredAtMillis = parseMillis(firstText(payload, "failedAt", root, "occurredAt"));
                if (occurredAtMillis <= 0) {
                    return;
                }
                String reason = text(payload, "reasonCode");
                out.collect(new ProjectionEvent(
                        "FAILURE", occurredAtMillis, null, 0L, "INVOICE",
                        reason == null || reason.isBlank() ? "UNKNOWN" : reason));
            }
            case "orders.order.failed.v1" -> {
                String failedStep = text(payload, "failedStep");
                if (failedStep == null || !failedStep.startsWith("INVENTORY")) {
                    return;
                }
                occurredAtMillis = parseMillis(firstText(payload, "failedAt", root, "occurredAt"));
                if (occurredAtMillis <= 0) {
                    return;
                }
                String reason = text(payload, "reasonCode");
                out.collect(new ProjectionEvent(
                        "FAILURE", occurredAtMillis, null, 0L, "INVENTORY",
                        reason == null || reason.isBlank() ? "UNKNOWN" : reason));
            }
            default -> {
                // Unsupported event types are not part of analytics projections.
            }
        }
    }

    private ObjectMapper mapper() {
        if (mapper == null) {
            mapper = new ObjectMapper();
        }
        return mapper;
    }

    private static String firstText(JsonNode payload, String payloadField, JsonNode root, String rootField) {
        String value = text(payload, payloadField);
        return value != null ? value : text(root, rootField);
    }

    private static String text(JsonNode node, String field) {
        if (node == null) {
            return null;
        }
        JsonNode child = node.get(field);
        if (child == null || child.isNull() || !child.isString()) {
            return null;
        }
        return child.asString();
    }

    private static long longValue(JsonNode node, String field) {
        if (node == null) {
            return -1L;
        }
        JsonNode child = node.get(field);
        if (child == null || !child.isNumber()) {
            return -1L;
        }
        return child.asLong();
    }

    private static long parseMillis(String value) {
        if (value == null || value.isBlank()) {
            return -1L;
        }
        try {
            return Instant.parse(value.trim()).toEpochMilli();
        } catch (RuntimeException ex) {
            log.debug("Skipping event with invalid ISO timestamp: {}", ex.getClass().getSimpleName());
            return -1L;
        }
    }
}
