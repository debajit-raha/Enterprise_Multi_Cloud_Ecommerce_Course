package com.example.ecommerce.platform.observability;

import org.slf4j.MDC;

import java.security.SecureRandom;
import java.util.HexFormat;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * W3C Trace Context helpers shared by HTTP filters and Kafka publishers/consumers.
 * Uses MDC keys traceId/spanId so Spring Boot structured logs correlate with spans.
 */
public final class TraceContext {
    public static final String TRACEPARENT = "traceparent";
    public static final String TRACE_ID = "traceId";
    public static final String SPAN_ID = "spanId";
    public static final String CORRELATION_ID = "correlationId";
    private static final Pattern TRACEPARENT_PATTERN =
            Pattern.compile("^([0-9a-f]{2})-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})$");
    private static final Pattern HEX = Pattern.compile("^[0-9a-f]+$");
    private static final SecureRandom RANDOM = new SecureRandom();

    private TraceContext() {
    }

    public record ParsedTraceparent(String traceId, String spanId, String flags) {
    }

    public static ParsedTraceparent parse(String traceparent) {
        if (traceparent == null) {
            return null;
        }
        Matcher matcher = TRACEPARENT_PATTERN.matcher(traceparent.trim());
        if (!matcher.matches()) {
            return null;
        }
        String traceId = matcher.group(2);
        String spanId = matcher.group(3);
        if (isAllZero(traceId) || isAllZero(spanId)) {
            return null;
        }
        return new ParsedTraceparent(traceId, spanId, matcher.group(4));
    }

    public static String newTraceparent(String incoming) {
        ParsedTraceparent parsed = parse(incoming);
        String traceId = parsed != null ? parsed.traceId() : randomHex(32);
        String spanId = randomHex(16);
        String flags = parsed != null ? parsed.flags() : "01";
        return "00-" + traceId + "-" + spanId + "-" + flags;
    }

    public static String currentTraceparent() {
        String traceId = MDC.get(TRACE_ID);
        String spanId = MDC.get(SPAN_ID);
        if (isValidHex(traceId, 32) && isValidHex(spanId, 16)
                && !isAllZero(traceId) && !isAllZero(spanId)) {
            return "00-" + traceId + "-" + spanId + "-01";
        }
        String generated = newTraceparent(null);
        ParsedTraceparent parsed = parse(generated);
        if (parsed != null) {
            MDC.put(TRACE_ID, parsed.traceId());
            MDC.put(SPAN_ID, parsed.spanId());
        }
        return generated;
    }

    public static String bindKafkaHeaders(String traceparentHeader, String correlationId) {
        ParsedTraceparent parsed = parse(traceparentHeader);
        if (parsed != null) {
            MDC.put(TRACE_ID, parsed.traceId());
            MDC.put(SPAN_ID, parsed.spanId());
        }
        if (correlationId != null && !correlationId.isBlank()) {
            MDC.put(CORRELATION_ID, correlationId);
        }
        return traceparentHeader;
    }

    public static void clearKafkaBinding() {
        MDC.remove(TRACE_ID);
        MDC.remove(SPAN_ID);
    }

    private static boolean isAllZero(String value) {
        for (int i = 0; i < value.length(); i++) {
            if (value.charAt(i) != '0') {
                return false;
            }
        }
        return true;
    }

    private static boolean isValidHex(String value, int length) {
        return value != null && value.length() == length && HEX.matcher(value).matches();
    }

    private static String randomHex(int bytesOrLength) {
        byte[] bytes = new byte[bytesOrLength / 2];
        RANDOM.nextBytes(bytes);
        return HexFormat.of().formatHex(bytes);
    }
}
