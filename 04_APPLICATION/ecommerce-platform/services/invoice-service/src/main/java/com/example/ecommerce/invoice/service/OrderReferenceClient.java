package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.config.OrderReferenceProperties;
import com.example.ecommerce.invoice.domain.OrderReferenceRejectedException;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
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
import java.util.Base64;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class OrderReferenceClient {
    private final OrderReferenceProperties properties;
    private final ObjectMapper objectMapper;
    private final HttpClient httpClient;
    private final Map<String, CachedToken> tokenCache = new ConcurrentHashMap<>();

    public OrderReferenceClient(OrderReferenceProperties properties, ObjectMapper objectMapper) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))
                .build();
    }

    public void validateOrderReference(String orderId, String ownerRef) {
        if (!properties.isEnabled()) {
            return;
        }
        String token = serviceToken();
        HttpRequest request = HttpRequest.newBuilder(URI.create(
                        properties.getBaseUrl() + "/internal/v1/orders/" + encode(orderId) + "/reference"))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Bearer " + token)
                .header("Accept", "application/json")
                .header("X-Correlation-Id", CorrelationIdFilter.currentCorrelationId())
                .GET()
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() == 404) {
                throw new OrderReferenceRejectedException("Order not found: " + orderId);
            }
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new OrderReferenceRejectedException(
                        "Order reference validation failed with HTTP " + response.statusCode());
            }
            JsonNode body = objectMapper.readTree(response.body());
            String status = body.path("status").asString("");
            if (!properties.getRequiredStatus().equals(status)) {
                throw new OrderReferenceRejectedException(
                        "Order " + orderId + " status " + status + " is not valid for invoice creation");
            }
            String customerRef = body.path("customerRef").asString("");
            if (properties.isValidateOwner() && ownerRef != null && !ownerRef.equals(customerRef)) {
                throw new OrderReferenceRejectedException(
                        "Order " + orderId + " does not belong to invoice owner");
            }
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new OrderReferenceRejectedException("Interrupted validating order reference", ex);
        } catch (IOException ex) {
            throw new OrderReferenceRejectedException(
                    "Order reference service unavailable: " + ex.getClass().getSimpleName(), ex);
        } catch (RuntimeException ex) {
            if (ex instanceof OrderReferenceRejectedException) {
                throw ex;
            }
            throw new OrderReferenceRejectedException("Invalid order reference response", ex);
        }
    }

    private String serviceToken() {
        long now = System.currentTimeMillis();
        CachedToken cached = tokenCache.get(properties.getClientId());
        if (cached != null && cached.expiresAtMillis() > now + 10_000L) {
            return cached.value();
        }
        synchronized (tokenCache) {
            cached = tokenCache.get(properties.getClientId());
            if (cached != null && cached.expiresAtMillis() > System.currentTimeMillis() + 10_000L) {
                return cached.value();
            }
            CachedToken fetched = fetchToken();
            tokenCache.put(properties.getClientId(), fetched);
            return fetched.value();
        }
    }

    private CachedToken fetchToken() {
        String basic = Base64.getEncoder().encodeToString(
                (properties.getClientId() + ":" + properties.getClientSecret())
                        .getBytes(StandardCharsets.UTF_8));
        String form = "grant_type=client_credentials&scope="
                + URLEncoder.encode(properties.getScope(), StandardCharsets.UTF_8);
        HttpRequest request = HttpRequest.newBuilder(URI.create(properties.getTokenUri()))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Basic " + basic)
                .header("Content-Type", "application/x-www-form-urlencoded")
                .header("Accept", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new OrderReferenceRejectedException(
                        "Order reference token request failed with HTTP " + response.statusCode());
            }
            JsonNode body = objectMapper.readTree(response.body());
            String token = body.path("access_token").asString("");
            if (token.isBlank()) {
                throw new OrderReferenceRejectedException("Order reference token response missing access_token");
            }
            long expiresIn = body.path("expires_in").asLong(60L);
            return new CachedToken(token, System.currentTimeMillis() + expiresIn * 1000L);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new OrderReferenceRejectedException("Interrupted requesting order reference token", ex);
        } catch (IOException ex) {
            throw new OrderReferenceRejectedException(
                    "Order reference token endpoint unavailable: " + ex.getClass().getSimpleName(), ex);
        } catch (RuntimeException ex) {
            if (ex instanceof OrderReferenceRejectedException) {
                throw ex;
            }
            throw new OrderReferenceRejectedException("Invalid order reference token response", ex);
        }
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

    private record CachedToken(String value, long expiresAtMillis) {
    }
}
