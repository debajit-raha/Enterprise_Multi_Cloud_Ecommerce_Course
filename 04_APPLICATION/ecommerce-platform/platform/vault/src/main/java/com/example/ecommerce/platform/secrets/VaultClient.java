package com.example.ecommerce.platform.secrets;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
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

/**
 * Minimal Vault HTTP API client using only JDK HttpClient and Jackson.
 * Never logs tokens, dynamic passwords, or response bodies.
 */
public class VaultClient {
    private static final Logger log = LoggerFactory.getLogger(VaultClient.class);
    private final String baseUrl;
    private final String token;
    private final HttpClient httpClient;
    private final ObjectMapper objectMapper;

    public VaultClient(String baseUrl, String token) {
        if (baseUrl == null || baseUrl.isBlank()) {
            throw new IllegalArgumentException("Vault address must not be blank");
        }
        if (token == null || token.isBlank()) {
            throw new IllegalArgumentException("Vault token must not be blank");
        }
        this.baseUrl = baseUrl.endsWith("/") ? baseUrl.substring(0, baseUrl.length() - 1) : baseUrl;
        this.token = token;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(3))
                .build();
        this.objectMapper = new ObjectMapper();
    }

    public String readKvValue(String kvDataPath, String key) {
        String path = normalizePath(kvDataPath);
        JsonNode root = get(path, null);
        JsonNode valueNode = root.path("data").path("data").path(key);
        if (!valueNode.isString() || valueNode.asString().isBlank()) {
            throw new VaultSecretException("Vault KV secret is missing required key: " + key);
        }
        return valueNode.asString();
    }

    public DatabaseCredentials readDatabaseCredentials(String role) {
        String path = "database/creds/" + URLEncoder.encode(role, StandardCharsets.UTF_8);
        JsonNode root = get(path, null);
        JsonNode data = root.path("data");
        String username = data.path("username").asString("");
        String password = data.path("password").asString("");
        String leaseId = root.path("lease_id").asString("");
        long leaseDuration = root.path("lease_duration").asLong(0L);
        if (username.isBlank() || password.isBlank() || leaseId.isBlank()) {
            throw new VaultSecretException("Vault database credential response is incomplete");
        }
        return new DatabaseCredentials(username, password, leaseId, leaseDuration);
    }

    public void revokeLease(String leaseId) {
        if (leaseId == null || leaseId.isBlank()) {
            throw new IllegalArgumentException("leaseId must not be blank");
        }
        String body = objectMapper.writeValueAsString(java.util.Map.of("lease_id", leaseId));
        send("POST", "sys/leases/revoke", body);
    }

    public boolean isHealthy() {
        HttpRequest request = HttpRequest.newBuilder(URI.create(baseUrl + "/v1/sys/health"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            return response.statusCode() == 200;
        } catch (IOException ex) {
            log.debug("Vault health request failed: {}", ex.getClass().getSimpleName());
            return false;
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            log.debug("Vault health request interrupted: {}", ex.getClass().getSimpleName());
            return false;
        }
    }

    private JsonNode get(String path, String query) {
        String url = baseUrl + "/v1/" + path + (query == null ? "" : "?" + query);
        return send("GET", url, null);
    }

    private JsonNode send(String method, String pathOrUrl, String bodyOrNull) {
        String url = pathOrUrl.startsWith("http") ? pathOrUrl : baseUrl + "/v1/" + pathOrUrl;
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(url))
                .timeout(Duration.ofSeconds(10))
                .header("X-Vault-Token", token)
                .header("Accept", "application/json");
        if ("POST".equals(method)) {
            builder.header("Content-Type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(bodyOrNull == null ? "{}" : bodyOrNull));
        } else {
            builder.GET();
        }
        try {
            HttpResponse<String> response = httpClient.send(builder.build(), HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new VaultSecretException(
                        "Vault request failed with HTTP " + response.statusCode() + " for path " + redactUrl(url));
            }
            if (response.body() == null || response.body().isBlank()) {
                return objectMapper.readTree("{}");
            }
            return objectMapper.readTree(response.body());
        } catch (IOException ex) {
            throw new VaultSecretException("Vault endpoint unavailable: " + ex.getClass().getSimpleName());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new VaultSecretException("Vault request interrupted: " + ex.getClass().getSimpleName());
        }
    }

    private static String normalizePath(String path) {
        if (path == null || path.isBlank()) {
            throw new IllegalArgumentException("Vault path must not be blank");
        }
        String normalized = path.trim();
        while (normalized.startsWith("/")) {
            normalized = normalized.substring(1);
        }
        if (normalized.startsWith("v1/")) {
            normalized = normalized.substring(3);
        }
        return normalized;
    }

    private static String redactUrl(String url) {
        int query = url.indexOf('?');
        return query >= 0 ? url.substring(0, query) : url;
    }

    public record DatabaseCredentials(String username, String password, String leaseId, long leaseDurationSeconds) {
    }

    public static class VaultSecretException extends RuntimeException {
        private static final long serialVersionUID = 1L;

        public VaultSecretException(String message) {
            super(message);
        }
    }
}
