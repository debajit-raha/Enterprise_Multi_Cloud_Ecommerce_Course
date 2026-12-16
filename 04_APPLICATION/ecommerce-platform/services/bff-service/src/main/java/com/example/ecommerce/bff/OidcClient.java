package com.example.ecommerce.bff;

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

public class OidcClient {
    private final BffProperties properties;
    private final ObjectMapper objectMapper;
    private final HttpClient httpClient;

    public OidcClient(BffProperties properties, ObjectMapper objectMapper) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(3))
                .build();
    }

    public String authorizationEndpoint() {
        return normalizedIssuer() + "/protocol/openid-connect/auth";
    }

    public String authorizationUrl(String state, String nonce, String codeChallenge) {
        return authorizationEndpoint()
                + "?response_type=code"
                + "&client_id=" + enc(properties.getClientId())
                + "&redirect_uri=" + enc(properties.getRedirectUri())
                + "&scope=" + enc(properties.getScopes())
                + "&state=" + enc(state)
                + "&nonce=" + enc(nonce)
                + "&code_challenge=" + enc(codeChallenge)
                + "&code_challenge_method=S256";
    }

    public TokenResponse exchangeCode(String code, String codeVerifier) {
        String form = "grant_type=authorization_code"
                + "&code=" + enc(code)
                + "&redirect_uri=" + enc(properties.getRedirectUri())
                + "&code_verifier=" + enc(codeVerifier);
        return tokenRequest(form);
    }

    public TokenResponse refresh(String refreshToken) {
        String form = "grant_type=refresh_token&refresh_token=" + enc(refreshToken);
        return tokenRequest(form);
    }

    public void revoke(String refreshToken) {
        String form = "token=" + enc(refreshToken) + "&token_type_hint=refresh_token";
        HttpRequest request = HttpRequest.newBuilder(URI.create(normalizedIssuer() + "/protocol/openid-connect/revoke"))
                .timeout(Duration.ofSeconds(5))
                .header("Authorization", basicAuth())
                .header("Content-Type", "application/x-www-form-urlencoded")
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new OidcClientException(response.statusCode(), "Token revocation failed");
            }
        } catch (IOException ex) {
            throw new OidcClientException(503, "Token revocation endpoint unavailable: " + ex.getClass().getSimpleName());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new OidcClientException(503, "Interrupted during token revocation: " + ex.getClass().getSimpleName());
        }
    }

    public String subjectFromUserInfo(String accessToken) {
        HttpRequest request = HttpRequest.newBuilder(URI.create(normalizedIssuer() + "/protocol/openid-connect/userinfo"))
                .timeout(Duration.ofSeconds(5))
                .header("Authorization", "Bearer " + accessToken)
                .GET()
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() != 200) {
                throw new OidcClientException(response.statusCode(), "UserInfo request failed");
            }
            JsonNode body = objectMapper.readTree(response.body());
            String subject = body.path("preferred_username").asString("");
            if (subject.isBlank()) {
                subject = body.path("sub").asString("");
            }
            if (subject.isBlank()) {
                throw new OidcClientException(502, "UserInfo response missing sub");
            }
            return subject;
        } catch (IOException ex) {
            throw new OidcClientException(503, "UserInfo endpoint unavailable: " + ex.getClass().getSimpleName());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new OidcClientException(503, "Interrupted during UserInfo request: " + ex.getClass().getSimpleName());
        }
    }

    private TokenResponse tokenRequest(String form) {
        HttpRequest request = HttpRequest.newBuilder(URI.create(normalizedIssuer() + "/protocol/openid-connect/token"))
                .timeout(Duration.ofSeconds(5))
                .header("Authorization", basicAuth())
                .header("Content-Type", "application/x-www-form-urlencoded")
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() != 200) {
                String errorCode = "token_error";
                try {
                    JsonNode error = objectMapper.readTree(response.body());
                    errorCode = error.path("error").asString(errorCode);
                } catch (RuntimeException parseError) {
                    // Keep generic error code; never echo provider response body.
                    errorCode = errorCode + "_" + parseError.getClass().getSimpleName();
                }
                throw new OidcClientException(response.statusCode(), "Token endpoint rejected request: " + errorCode);
            }
            JsonNode body = objectMapper.readTree(response.body());
            String accessToken = body.path("access_token").asString("");
            String refreshToken = body.path("refresh_token").asString("");
            if (accessToken.isBlank() || refreshToken.isBlank()) {
                throw new OidcClientException(502, "Token response missing access_token or refresh_token");
            }
            return new TokenResponse(accessToken, refreshToken,
                    body.path("expires_in").asLong(60L),
                    body.path("refresh_expires_in").asLong(1800L),
                    body.path("token_type").asString("Bearer"));
        } catch (IOException ex) {
            throw new OidcClientException(503, "Token endpoint unavailable: " + ex.getClass().getSimpleName());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new OidcClientException(503, "Interrupted during token request: " + ex.getClass().getSimpleName());
        }
    }

    private String normalizedIssuer() {
        String issuer = properties.getIssuerUri();
        return issuer.endsWith("/") ? issuer.substring(0, issuer.length() - 1) : issuer;
    }

    private String basicAuth() {
        String value = properties.getClientId() + ":" + properties.getClientSecret();
        return "Basic " + Base64.getEncoder().encodeToString(value.getBytes(StandardCharsets.UTF_8));
    }

    private static String enc(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

    public record TokenResponse(
            String accessToken,
            String refreshToken,
            long expiresInSeconds,
            long refreshExpiresInSeconds,
            String tokenType) {
    }

    public static class OidcClientException extends RuntimeException {
        private static final long serialVersionUID = 1L;
        private final int status;

        public OidcClientException(int status, String message) {
            super(message);
            this.status = status;
        }

        public int status() {
            return status;
        }
    }
}
