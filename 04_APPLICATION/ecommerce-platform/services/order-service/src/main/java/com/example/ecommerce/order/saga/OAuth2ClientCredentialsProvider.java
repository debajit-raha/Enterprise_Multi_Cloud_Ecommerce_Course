package com.example.ecommerce.order.saga;

import org.springframework.stereotype.Component;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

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
public class OAuth2ClientCredentialsProvider {
    private final CheckoutSagaProperties properties;
    private final ObjectMapper objectMapper;
    private final HttpClient httpClient;
    private final Map<String, CachedToken> tokens = new ConcurrentHashMap<>();

    public OAuth2ClientCredentialsProvider(CheckoutSagaProperties properties, ObjectMapper objectMapper) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))
                .build();
    }

    public String token(String downstream, String clientId, String clientSecret, String scope) {
        String cacheKey = clientId + "|" + scope;
        long now = System.currentTimeMillis();
        CachedToken cached = tokens.get(cacheKey);
        if (cached != null && cached.expiresAtMillis() > now + 10_000L) {
            return cached.value();
        }
        synchronized (tokens) {
            cached = tokens.get(cacheKey);
            if (cached != null && cached.expiresAtMillis() > System.currentTimeMillis() + 10_000L) {
                return cached.value();
            }
            CachedToken fetched = fetchToken(downstream, clientId, clientSecret, scope);
            tokens.put(cacheKey, fetched);
            return fetched.value();
        }
    }

    private CachedToken fetchToken(String downstream, String clientId, String clientSecret, String scope) {
        String basic = Base64.getEncoder().encodeToString(
                (clientId + ":" + clientSecret).getBytes(StandardCharsets.UTF_8));
        String form = "grant_type=client_credentials&scope="
                + URLEncoder.encode(scope, StandardCharsets.UTF_8);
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
                boolean retryable = response.statusCode() >= 500 || response.statusCode() == 429;
                throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",
                        "Token endpoint returned HTTP " + response.statusCode(), retryable);
            }
            JsonNode body = objectMapper.readTree(response.body());
            String accessToken = body.path("access_token").asString("");
            if (accessToken.isBlank()) {
                throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",
                        "Token endpoint response did not include access_token", true);
            }
            long expiresIn = body.path("expires_in").asLong(60L);
            return new CachedToken(accessToken, System.currentTimeMillis() + expiresIn * 1000L);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",
                    "Interrupted while requesting service token", true, ex);
        } catch (java.io.IOException ex) {
            throw new CheckoutDependencyException(downstream, "TOKEN_UNAVAILABLE",
                    "Token endpoint request failed: " + ex.getClass().getSimpleName(), true, ex);
        }
    }

    private record CachedToken(String value, long expiresAtMillis) {
    }
}
