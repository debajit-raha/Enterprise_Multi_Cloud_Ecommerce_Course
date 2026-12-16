package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Component
public class InventoryPaymentClient {
    private static final Logger log = LoggerFactory.getLogger(InventoryPaymentClient.class);
    private final CheckoutSagaProperties properties;
    private final ObjectMapper objectMapper;
    private final OAuth2ClientCredentialsProvider tokenProvider;
    private final SimpleCircuitBreaker circuitBreaker;
    private final HttpClient httpClient;

    public InventoryPaymentClient(
            CheckoutSagaProperties properties,
            ObjectMapper objectMapper,
            OAuth2ClientCredentialsProvider tokenProvider,
            SimpleCircuitBreaker circuitBreaker) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.tokenProvider = tokenProvider;
        this.circuitBreaker = circuitBreaker;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))
                .build();
    }

    public Reservation reserveInventory(Order order) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("orderId", order.id());
        List<Map<String, Object>> lines = new ArrayList<>();
        for (OrderLine line : order.lines()) {
            lines.add(Map.of("sku", line.sku(), "quantity", line.quantity()));
        }
        body.put("lines", lines);
        JsonNode response = withRetry("inventory", () -> sendJson(
                "inventory", "POST", properties.getInventoryBaseUrl(),
                "/v1/inventory/reservations", order, "reserve", body));
        String reservationId = response.path("reservationId").asString("");
        String status = response.path("status").asString("");
        if (reservationId.isBlank() || !"HELD".equals(status)) {
            throw new CheckoutDependencyException("INVENTORY", "INVALID_RESPONSE",
                    "Inventory reservation response missing HELD reservation", false);
        }
        return new Reservation(reservationId, status);
    }

    public void commitReservation(String reservationId, String orderId, String correlationId) {
        JsonNode response = withRetry("inventory", () -> sendJson(
                "inventory", "POST", properties.getInventoryBaseUrl(),
                "/v1/inventory/reservations/" + reservationId + "/commit",
                orderId, correlationId, "commit", null));
        String status = response.path("status").asString("");
        if (!"COMMITTED".equals(status)) {
            throw new CheckoutDependencyException("INVENTORY", "COMMIT_FAILED",
                    "Inventory reservation did not reach COMMITTED", false);
        }
    }

    public void releaseReservation(String reservationId, String orderId, String correlationId, String reason) {
        String encodedReason = URLEncoder.encode(reason, StandardCharsets.UTF_8);
        withRetry("inventory", () -> sendJson(
                "inventory", "DELETE", properties.getInventoryBaseUrl(),
                "/v1/inventory/reservations/" + reservationId + "?reason=" + encodedReason,
                orderId, correlationId, "release", null));
    }

    public Payment authorizePayment(Order order) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("orderId", order.id());
        body.put("amountMinor", order.totalAmountMinor());
        body.put("currency", order.currency());
        body.put("provider", "synthetic");
        body.put("paymentMethodToken", properties.getPaymentMethodToken());
        body.put("capture", true);
        JsonNode response = withRetry("payment", () -> sendJson(
                "payment", "POST", properties.getPaymentBaseUrl(),
                "/v1/payments/authorize", order, "payment", body));
        String paymentId = response.path("paymentId").asString("");
        String status = response.path("status").asString("");
        String failureReason = response.path("failureReason").isNull()
                ? "" : response.path("failureReason").asString("");
        if (paymentId.isBlank() || status.isBlank()) {
            throw new CheckoutDependencyException("PAYMENT", "INVALID_RESPONSE",
                    "Payment response missing paymentId/status", false);
        }
        return new Payment(paymentId, status, failureReason);
    }

    public void refundPayment(String paymentId, Order order, String reason) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("amountMinor", order.totalAmountMinor());
        body.put("reason", reason);
        withRetry("payment", () -> sendJson(
                "payment", "POST", properties.getPaymentBaseUrl(),
                "/v1/payments/" + paymentId + "/refund",
                order, "refund", body));
    }

    private JsonNode withRetry(String downstream, DownstreamCall call) {
        int attempts = Math.max(1, properties.getMaxAttempts());
        CheckoutDependencyException last = null;
        for (int attempt = 1; attempt <= attempts; attempt++) {
            circuitBreaker.beforeCall(downstream);
            try {
                JsonNode result = call.execute();
                circuitBreaker.onSuccess(downstream);
                return result;
            } catch (CheckoutDependencyException ex) {
                circuitBreaker.onFailure(downstream);
                last = ex;
                if (!ex.retryable() || attempt == attempts) {
                    throw ex;
                }
                sleepBackoff(attempt, ex);
            }
        }
        throw last == null
                ? new CheckoutDependencyException(downstream, "UNKNOWN", "Downstream call failed", true)
                : last;
    }

    private void sleepBackoff(int attempt, CheckoutDependencyException cause) {
        try {
            Thread.sleep(properties.getRetryBackoffMs() * attempt);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new CheckoutDependencyException(cause.step(), cause.reasonCode(),
                    "Interrupted during retry backoff", true, ex);
        }
    }

    private JsonNode sendJson(
            String downstream,
            String method,
            String baseUrl,
            String path,
            Order order,
            String operation,
            Object body) {
        return sendJson(downstream, method, baseUrl, path, order.id(), order.correlationId(),
                operation, body);
    }

    private JsonNode sendJson(
            String downstream,
            String method,
            String baseUrl,
            String path,
            String orderId,
            String correlationId,
            String operation,
            Object body) {
        String clientId = "inventory".equals(downstream)
                ? properties.getInventoryClientId() : properties.getPaymentClientId();
        String clientSecret = "inventory".equals(downstream)
                ? properties.getInventoryClientSecret() : properties.getPaymentClientSecret();
        String scope = "inventory".equals(downstream)
                ? properties.getInventoryScope() : properties.getPaymentScope();
        String token = tokenProvider.token(downstream, clientId, clientSecret, scope);
        String idempotencyKey = "saga:" + orderId + ":" + operation;
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(baseUrl + path))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Bearer " + token)
                .header("Accept", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId);
        String payload;
        try {
            payload = body == null ? null : objectMapper.writeValueAsString(body);
        } catch (RuntimeException ex) {
            throw new CheckoutDependencyException(downstream, "SERIALIZATION_ERROR",
                    "Failed to serialize downstream request", false, ex);
        }
        if (payload != null) {
            builder.header("Content-Type", "application/json");
        }
        switch (method) {
            case "POST" -> builder.POST(HttpRequest.BodyPublishers.ofString(payload == null ? "" : payload));
            case "DELETE" -> builder.DELETE();
            default -> throw new IllegalArgumentException("Unsupported downstream method " + method);
        }
        HttpResponse<String> response;
        try {
            response = httpClient.send(builder.build(), HttpResponse.BodyHandlers.ofString());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new CheckoutDependencyException(downstream, "NETWORK_ERROR",
                    "Interrupted calling downstream " + downstream, true, ex);
        } catch (IOException ex) {
            throw new CheckoutDependencyException(downstream, "NETWORK_ERROR",
                    "Network error calling downstream " + downstream + ": "
                            + ex.getClass().getSimpleName(), true, ex);
        }
        int status = response.statusCode();
        if (status >= 200 && status < 300) {
            try {
                return response.body() == null || response.body().isBlank()
                        ? objectMapper.readTree("{}") : objectMapper.readTree(response.body());
            } catch (RuntimeException ex) {
                throw new CheckoutDependencyException(downstream, "INVALID_RESPONSE",
                        "Downstream " + downstream + " returned invalid JSON", false, ex);
            }
        }
        boolean retryable = status >= 500 || status == 408 || status == 429;
        String code = extractProblemCode(response.body(), "DOWNSTREAM_" + status);
        throw new CheckoutDependencyException(downstream, code,
                "Downstream " + downstream + " returned HTTP " + status + " code " + code, retryable);
    }

    private String extractProblemCode(String body, String fallback) {
        if (body == null || body.isBlank()) {
            return fallback;
        }
        try {
            JsonNode node = objectMapper.readTree(body);
            String code = node.path("code").asString("");
            return code.isBlank() ? fallback : code;
        } catch (RuntimeException ex) {
            log.debug("Downstream error body was not valid ProblemDetails JSON: {}",
                    ex.getClass().getSimpleName());
            return fallback;
        }
    }

    @FunctionalInterface
    private interface DownstreamCall {
        JsonNode execute();
    }

    public record Reservation(String reservationId, String status) {
    }

    public record Payment(String paymentId, String status, String failureReason) {
    }
}
