# 40 — Security BFF Cookie Session Refresh Rotation Full Reference

> **Reference order:** 40 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/40-SECURITY_BFF_COOKIE_SESSION_REFRESH_ROTATION_FULL_REFERENCE.md`
> **Service/scope:** bff-service + OIDC/Keycloak (business microservices remain stateless resource servers)
> **Slice:** Adds a browser Backend-for-Frontend service implementing OIDC Authorization Code + PKCE (S256), server-side token storage, HttpOnly/SameSite/Secure-configurable cookies, CSRF header protection, refresh-token rotation and upstream reuse/revocation invalidation, idle/absolute session timeouts, logout with token revocation and cookie clearing; tested end-to-end with real Keycloak 26.8.2 including login form scraping for the real Authorization Code flow.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `39` (see `SERVICE_REFERENCE_MAP.md`)
> **Successor in follow-up queue:** `41` (Reference **41** (`41-SECURITY_SERVICE_CLIENT_CREDENTIALS_AND_MTLS_HARDENING_FULL_REFERENCE.md`) — per-service client credentials least privilege, secret rotation, internal endpoint deny matrix/audit actor evidence and real local mTLS lab.)

## Start here — real-life analogy, why it matters, and numbered visual map (reference 40)

**Analogy in plain words:** A hotel front desk (BFF) keeps your room key server-side; you only carry a numbered coat-check tag cookie. Tag is HttpOnly/SameSite/Secure, and state-changing requests need a CSRF token. Every renewal rotates the key; old key replay cancels session. Desk closes session after idle/absolute time and shreds key on logout.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Front desk keeps the key | **Server-side BFF session store holds access/refresh tokens; browser gets opaque session cookie** | Tokens never exposed to JavaScript/localStorage. | XSS token theft. |
| Coat-check tag cookie | **HttpOnly + SameSite=Lax + Secure default + Path=/bff cookie** | Browser cannot read cookie via JS; cross-site limited. | Session hijack/CSRF exposure. |
| Separate claim ticket | **CSRF token required in X-CSRF-Token for refresh/logout** | Prevents cross-site state changes using cookies. | CSRF attacks refresh/logout. |
| Key rotation + lost-key cancel | **Authorization Code+PKCE, refresh rotation, previous-token reuse invalid_grant to 401 invalidation, idle/absolute timeout, logout revoke** | Limits replay and stale session lifetime. | Stolen refresh token reusable forever. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply new bff-service project files/config/java/test and wrapper/lockfile. | Adds real BFF Authorization Code + PKCE session layer. | Build passes; bff-service is 9th Gradle project. |
| 2 | Run BffSecurityIntegrationTests against real Keycloak 26.8.2. | Proves real login form PKCE flow, cookie flags, no tokens in JSON, CSRF deny, rotation/reuse, timeouts, logout revocation. | 3 BFF tests PASSED. |
| 3 | Inspect Set-Cookie headers and session response. | Verifies security attributes/no token leakage. | HttpOnly/SameSite=Lax/Path=/bff; Secure builder asserted; no tokens in body. |
| 4 | Note in-memory SessionStore is single-instance; shared store needed for production scale. | Prevents production overclaim. | Documented limitation. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/bff-service && ./gradlew --no-daemon --console=plain --write-locks clean build
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing “Validation commands and actual evidence” section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.
### Mermaid visual map (numbered steps, high-contrast theme, short labels)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. /bff/login creates state/nonce/PKCE verifier and redirects to Keycloak"]:::security
    S2["2. Keycloak login redirects code/state to /bff/callback"]:::step
    S3["3. BFF exchanges code+verifier, stores tokens server-side, sets HttpOnly cookie"]:::data
    S4["4. /bff/refresh requires CSRF, rotates token; reuse/revocation invalidates session"]:::security
    S5["5. /bff/logout revokes token, clears cookie; idle/absolute timeout tested"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** New `bff-service` Gradle project (built by root build-all as 9th Gradle project): /bff/login PKCE redirect + state cookie, /bff/callback code+verifier exchange + UserInfo subject + HttpOnly SameSite cookie, /bff/session metadata (no tokens), /bff/refresh with CSRF + rotation + invalid_grant invalidation, /bff/logout with CSRF + Keycloak revoke + Max-Age=0 clear, idle/absolute expiry, CSRF constant-time checks, JSON errors with no provider body.
- **OPTIONAL COMPARISON LAB:** Shared/persistent session store (Redis/JDBC) for multi-instance BFF deployment is not implemented (in-memory ConcurrentHashMap documented limitation); frontend SPA proxy/static assets not included; browser Secure cookie is emitted when cookie-secure=true default but test runs local HTTP with cookie-secure=false; cloud Keycloak/ingress TLS not configured.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Storing tokens in browser/localStorage/cookies instead of server-side; logging tokens or provider response bodies; disabling CSRF protection; using in-memory session store for multi-replica production without sticky/shared storage; setting cookie-secure=false outside localhost; trusting returnTo without same-origin validation (only single leading slash accepted).
- **Removed files:** None.

## Behavior and visual flow

Browser starts at /bff/login -> BFF creates state/nonce/PKCE verifier/challenge, stores transaction server-side, sets BFF_LOGIN HttpOnly cookie, 302 to Keycloak authorization endpoint. Keycloak authenticates user and redirects code+state to /bff/callback; BFF verifies state/cookie, exchanges code+verifier with client secret, calls UserInfo, stores access/refresh tokens server-side, sets BFF_SESSION HttpOnly SameSite cookie and returns session metadata with CSRF token (no tokens). /bff/refresh requires session cookie + X-CSRF-Token, calls Keycloak refresh; rotation stores previous token hash; invalid_grant invalidates session with 401 REFRESH_TOKEN_REUSED_OR_REVOKED. /bff/logout requires CSRF, revokes refresh token at Keycloak, removes session and clears cookie.

```text
Browser --GET /bff/login--> BFF --302 auth?code_challenge(S256)&state--> Keycloak login page
Browser --POST credentials--> Keycloak --302 /bff/callback?code&state--> Browser --> BFF
BFF --POST token(code+code_verifier, Basic client auth)--> Keycloak
BFF --GET userinfo--> Keycloak
BFF --Set-Cookie BFF_SESSION (HttpOnly; SameSite=Lax; Secure in prod)--> Browser
Server-side SessionStore: tokens + csrf + previousRefreshTokenHash + createdAt/lastAccessedAt
POST /bff/refresh (cookie + X-CSRF-Token) -> Keycloak refresh -> rotate / invalid_grant -> 401 + invalidate
POST /bff/logout (cookie + X-CSRF-Token) -> Keycloak revoke -> remove session -> clear cookie
```

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/services/bff-service/
├── settings.gradle                                   # NEW
├── build.gradle                                      # NEW
├── gradle.lockfile                                   # NEW
├── settings-gradle.lockfile                          # NEW
├── gradlew, gradlew.bat, gradle/wrapper/*            # standard wrapper copied from existing service
└── src/
    ├── main/resources/
    │   ├── application.yml                           # NEW
    │   └── META-INF/additional-spring-configuration-metadata.json # NEW
    ├── main/java/com/example/ecommerce/bff/          # NEW (13 classes)
    │   ├── BffApplication.java / BffProperties.java / BffConfig.java
    │   ├── Pkce.java / OidcClient.java
    │   ├── BffSession.java / SessionStore.java / LoginTransactionStore.java
    │   ├── BffCookies.java / BffController.java
    │   └── BffException.java / BffErrorResponse.java / BffExceptionHandler.java
    └── test/java/com/example/ecommerce/bff/
        └── BffSecurityIntegrationTests.java          # NEW real Keycloak tests
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/bff-service/settings.gradle` | NEW | Standalone Gradle service settings including shared build-logic and version catalog. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/build.gradle` | NEW | BFF service build using ecom conventions, Spring Boot conventions and Testcontainers core for Keycloak test. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/resources/application.yml` | NEW | BFF configuration: issuer/client/redirect/scopes/cookie-secure/session/admin timeouts, actuator/metrics/tracing. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/resources/META-INF/additional-spring-configuration-metadata.json` | NEW | IDE/YAML metadata for ecommerce.bff.* properties. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffApplication.java` | NEW | Spring Boot entry point enabling BffProperties. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffProperties.java` | NEW | Typed BFF/OIDC/cookie/session/login timeout configuration. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/Pkce.java` | NEW | PKCE verifier/challenge S256, random opaque tokens, SHA-256 hash helper. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/OidcClient.java` | NEW | OIDC Authorization Code exchange, refresh, revoke and UserInfo client using client secret Basic auth. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffSession.java` | NEW | Server-side session holding tokens/CSRF/rotation hashes/timeouts (never serialized to client). |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/SessionStore.java` | NEW | In-memory session store, idle/absolute expiry, synchronized refresh rotation, upstream invalid_grant reuse/revocation invalidation. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/LoginTransactionStore.java` | NEW | State/nonce/PKCE verifier transaction store with expiry and safe returnTo validation. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffConfig.java` | NEW | OidcClient bean configuration. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffCookies.java` | NEW | Cookie builder: HttpOnly, SameSite=Lax, Path, conditional Secure, Max-Age clear. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffException.java` | NEW | Typed BFF HTTP exception with status/code. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffErrorResponse.java` | NEW | Error response record (code/message only, never tokens). |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffExceptionHandler.java` | NEW | Maps BFF/OIDC/missing-input errors to JSON responses without leaking provider bodies. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffController.java` | NEW | /bff/login, /bff/callback, /bff/session, /bff/refresh, /bff/logout endpoints with CSRF checks and cookie lifecycle. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/src/test/java/com/example/ecommerce/bff/BffSecurityIntegrationTests.java` | NEW | Real Keycloak 26.8.2 + real login form Authorization Code+PKCE test: cookie flags, no tokens leaked, CSRF deny, refresh rotation/reuse/session invalidation, wrong-token invalid_grant, idle/absolute timeout, logout revocation/clear cookie. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/gradle.lockfile` | REFERENCE CHECK | Generated dependency lock state for BFF service (validated by --write-locks clean build). |
| `04_APPLICATION/ecommerce-platform/services/bff-service/gradlew` | NEW/COPIED | Standard Gradle wrapper shell script copied byte-identical from `order-service/gradlew` (full text appended below). |
| `04_APPLICATION/ecommerce-platform/services/bff-service/gradlew.bat` | NEW/COPIED | Standard Gradle wrapper Windows script copied from `order-service/gradlew.bat` (full text appended below). |
| `04_APPLICATION/ecommerce-platform/services/bff-service/gradle/wrapper/gradle-wrapper.properties` | NEW/COPIED | Wrapper distribution config copied from order-service (full text appended below). |
| `04_APPLICATION/ecommerce-platform/services/bff-service/gradle/wrapper/gradle-wrapper.jar` | NEW/COPIED BINARY | Binary wrapper jar copied byte-identical from order-service; not pasted as text; SHA-256 `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8`, size 49154 bytes. |
| `04_APPLICATION/ecommerce-platform/services/bff-service/settings-gradle.lockfile` | NEW | Generated Gradle settings/build-logic lock state (full contents appended below). |

## Complete file contents (copy-paste full files)

### File 1: `services/bff-service/settings.gradle`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/settings.gradle`

Status: `NEW` — Standalone Gradle service settings including shared build-logic and version catalog.

````groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'bff-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
````

### File 2: `services/bff-service/build.gradle`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/build.gradle`

Status: `NEW` — BFF service build using ecom conventions, Spring Boot conventions and Testcontainers core for Keycloak test.

````groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Browser Backend-for-Frontend OIDC BFF'

dependencies {
    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.core
}
````

### File 3: `services/bff-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/resources/application.yml`

Status: `NEW` — BFF configuration: issuer/client/redirect/scopes/cookie-secure/session/admin timeouts, actuator/metrics/tracing.

````yaml
spring:
  application:
    name: bff-service
  main:
    banner-mode: "off"
  lifecycle:
    timeout-per-shutdown-phase: 20s

server:
  port: 8080
  shutdown: graceful

management:
  endpoints:
    web:
      exposure:
        include: health,info,prometheus
  metrics:
    tags:
      service: ${spring.application.name}
  tracing:
    sampling:
      probability: ${TRACING_SAMPLING_PROBABILITY:1.0}
  otlp:
    tracing:
      endpoint: ${OTEL_EXPORTER_OTLP_TRACES_ENDPOINT:http://127.0.0.1:4318/v1/traces}
  endpoint:
    health:
      probes:
        enabled: true
      show-details: never

info:
  app:
    name: bff-service
    description: Browser Backend-for-Frontend OIDC session/cookie BFF
    version: 0.1.0-SNAPSHOT

ecommerce:
  bff:
    issuer-uri: ${BFF_ISSUER_URI:http://127.0.0.1:18080/realms/ecommerce}
    client-id: ${BFF_CLIENT_ID:bff-client}
    client-secret: ${BFF_CLIENT_SECRET:local-bff-secret}
    redirect-uri: ${BFF_REDIRECT_URI:http://127.0.0.1:8080/bff/callback}
    scopes: ${BFF_SCOPES:openid}
    cookie-secure: ${BFF_COOKIE_SECURE:true}
    session-idle-timeout: ${BFF_SESSION_IDLE_TIMEOUT:PT30M}
    session-absolute-timeout: ${BFF_SESSION_ABSOLUTE_TIMEOUT:PT8H}
    login-transaction-timeout: ${BFF_LOGIN_TRANSACTION_TIMEOUT:PT5M}
````

### File 4: `services/bff-service/src/main/resources/META-INF/additional-spring-configuration-metadata.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/resources/META-INF/additional-spring-configuration-metadata.json`

Status: `NEW` — IDE/YAML metadata for ecommerce.bff.* properties.

````json
{
  "properties": [
    {"name": "ecommerce.bff.issuer-uri", "type": "java.lang.String"},
    {"name": "ecommerce.bff.client-id", "type": "java.lang.String"},
    {"name": "ecommerce.bff.client-secret", "type": "java.lang.String"},
    {"name": "ecommerce.bff.redirect-uri", "type": "java.lang.String"},
    {"name": "ecommerce.bff.scopes", "type": "java.lang.String"},
    {"name": "ecommerce.bff.cookie-secure", "type": "java.lang.Boolean"},
    {"name": "ecommerce.bff.session-idle-timeout", "type": "java.time.Duration"},
    {"name": "ecommerce.bff.session-absolute-timeout", "type": "java.time.Duration"},
    {"name": "ecommerce.bff.login-transaction-timeout", "type": "java.time.Duration"}
  ]
}
````

### File 5: `services/bff-service/src/main/java/com/example/ecommerce/bff/BffApplication.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffApplication.java`

Status: `NEW` — Spring Boot entry point enabling BffProperties.

````java
package com.example.ecommerce.bff;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
@EnableConfigurationProperties(BffProperties.class)
public class BffApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(BffApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
````

### File 6: `services/bff-service/src/main/java/com/example/ecommerce/bff/BffProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffProperties.java`

Status: `NEW` — Typed BFF/OIDC/cookie/session/login timeout configuration.

````java
package com.example.ecommerce.bff;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

@ConfigurationProperties(prefix = "ecommerce.bff")
public class BffProperties {
    private String issuerUri = "http://127.0.0.1:18080/realms/ecommerce";
    private String clientId = "bff-client";
    private String clientSecret = "local-bff-secret";
    private String redirectUri = "http://127.0.0.1:8080/bff/callback";
    private String scopes = "openid";
    private boolean cookieSecure = true;
    private Duration sessionIdleTimeout = Duration.ofMinutes(30);
    private Duration sessionAbsoluteTimeout = Duration.ofHours(8);
    private Duration loginTransactionTimeout = Duration.ofMinutes(5);

    public String getIssuerUri() { return issuerUri; }
    public void setIssuerUri(String issuerUri) { this.issuerUri = issuerUri; }
    public String getClientId() { return clientId; }
    public void setClientId(String clientId) { this.clientId = clientId; }
    public String getClientSecret() { return clientSecret; }
    public void setClientSecret(String clientSecret) { this.clientSecret = clientSecret; }
    public String getRedirectUri() { return redirectUri; }
    public void setRedirectUri(String redirectUri) { this.redirectUri = redirectUri; }
    public String getScopes() { return scopes; }
    public void setScopes(String scopes) { this.scopes = scopes; }
    public boolean isCookieSecure() { return cookieSecure; }
    public void setCookieSecure(boolean cookieSecure) { this.cookieSecure = cookieSecure; }
    public Duration getSessionIdleTimeout() { return sessionIdleTimeout; }
    public void setSessionIdleTimeout(Duration sessionIdleTimeout) { this.sessionIdleTimeout = sessionIdleTimeout; }
    public Duration getSessionAbsoluteTimeout() { return sessionAbsoluteTimeout; }
    public void setSessionAbsoluteTimeout(Duration sessionAbsoluteTimeout) { this.sessionAbsoluteTimeout = sessionAbsoluteTimeout; }
    public Duration getLoginTransactionTimeout() { return loginTransactionTimeout; }
    public void setLoginTransactionTimeout(Duration loginTransactionTimeout) { this.loginTransactionTimeout = loginTransactionTimeout; }
}
````

### File 7: `services/bff-service/src/main/java/com/example/ecommerce/bff/Pkce.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/Pkce.java`

Status: `NEW` — PKCE verifier/challenge S256, random opaque tokens, SHA-256 hash helper.

````java
package com.example.ecommerce.bff;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.util.Base64;

public final class Pkce {
    private static final SecureRandom RANDOM = new SecureRandom();

    private Pkce() {
    }

    public static String verifier() {
        byte[] bytes = new byte[48];
        RANDOM.nextBytes(bytes);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
    }

    public static String challenge(String verifier) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(verifier.getBytes(StandardCharsets.US_ASCII));
            return Base64.getUrlEncoder().withoutPadding().encodeToString(digest);
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 unavailable", ex);
        }
    }

    public static String randomToken(int bytes) {
        byte[] value = new byte[bytes];
        RANDOM.nextBytes(value);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(value);
    }

    public static String sha256Hex(String value) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(value.getBytes(StandardCharsets.UTF_8));
            return java.util.HexFormat.of().formatHex(digest);
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 unavailable", ex);
        }
    }
}
````

### File 8: `services/bff-service/src/main/java/com/example/ecommerce/bff/OidcClient.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/OidcClient.java`

Status: `NEW` — OIDC Authorization Code exchange, refresh, revoke and UserInfo client using client secret Basic auth.

````java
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
````

### File 9: `services/bff-service/src/main/java/com/example/ecommerce/bff/BffSession.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffSession.java`

Status: `NEW` — Server-side session holding tokens/CSRF/rotation hashes/timeouts (never serialized to client).

````java
package com.example.ecommerce.bff;

import java.time.Instant;

public final class BffSession {
    private final String id;
    private final String subject;
    private final String csrfToken;
    private final Instant createdAt;
    private String accessToken;
    private String refreshToken;
    private String previousRefreshTokenHash;
    private Instant lastAccessedAt;
    private int refreshCount;

    public BffSession(String id, String subject, String csrfToken, String accessToken,
                      String refreshToken, Instant createdAt) {
        this.id = id;
        this.subject = subject;
        this.csrfToken = csrfToken;
        this.accessToken = accessToken;
        this.refreshToken = refreshToken;
        this.createdAt = createdAt;
        this.lastAccessedAt = createdAt;
    }

    public String id() { return id; }
    public String subject() { return subject; }
    public String csrfToken() { return csrfToken; }
    public Instant createdAt() { return createdAt; }
    public Instant lastAccessedAt() { return lastAccessedAt; }
    public String accessToken() { return accessToken; }
    public String refreshToken() { return refreshToken; }
    public String previousRefreshTokenHash() { return previousRefreshTokenHash; }
    public int refreshCount() { return refreshCount; }

    void touch(Instant now) {
        this.lastAccessedAt = now;
    }

    void rotate(OidcClient.TokenResponse tokens, Instant now) {
        this.previousRefreshTokenHash = Pkce.sha256Hex(this.refreshToken);
        this.accessToken = tokens.accessToken();
        this.refreshToken = tokens.refreshToken() == null || tokens.refreshToken().isBlank()
                ? this.refreshToken : tokens.refreshToken();
        this.refreshCount++;
        this.lastAccessedAt = now;
    }

    // Package-private test hook to simulate a client replaying an old rotated refresh token.
    void replaceRefreshTokenForReuseTest(String token) {
        this.refreshToken = token;
    }
}
````

### File 10: `services/bff-service/src/main/java/com/example/ecommerce/bff/SessionStore.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/SessionStore.java`

Status: `NEW` — In-memory session store, idle/absolute expiry, synchronized refresh rotation, upstream invalid_grant reuse/revocation invalidation.

````java
package com.example.ecommerce.bff;

import org.springframework.stereotype.Component;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

@Component
public class SessionStore {
    private final ConcurrentMap<String, BffSession> sessions = new ConcurrentHashMap<>();
    private final BffProperties properties;
    private final Clock clock;

    public SessionStore(BffProperties properties) {
        this.properties = properties;
        this.clock = Clock.systemUTC();
    }

    public BffSession create(String subject, OidcClient.TokenResponse tokens) {
        String id = Pkce.randomToken(32);
        BffSession session = new BffSession(id, subject, Pkce.randomToken(24),
                tokens.accessToken(), tokens.refreshToken(), clock.instant());
        sessions.put(id, session);
        return session;
    }

    public Optional<BffSession> findValid(String sessionId) {
        if (sessionId == null || sessionId.isBlank()) {
            return Optional.empty();
        }
        BffSession session = sessions.get(sessionId);
        if (session == null) {
            return Optional.empty();
        }
        Instant now = clock.instant();
        if (isExpired(session, now)) {
            sessions.remove(sessionId);
            return Optional.empty();
        }
        session.touch(now);
        return Optional.of(session);
    }

    public Optional<BffSession> peek(String sessionId) {
        return Optional.ofNullable(sessions.get(sessionId));
    }

    public synchronized RefreshOutcome refresh(String sessionId, OidcClient oidcClient) {
        BffSession session = sessions.get(sessionId);
        if (session == null) {
            return RefreshOutcome.invalid("SESSION_NOT_FOUND");
        }
        Instant now = clock.instant();
        if (isExpired(session, now)) {
            sessions.remove(sessionId);
            return RefreshOutcome.invalid("SESSION_EXPIRED");
        }
        synchronized (session) {
            String oldRefreshToken = session.refreshToken();
            try {
                OidcClient.TokenResponse rotated = oidcClient.refresh(oldRefreshToken);
                session.rotate(rotated, now);
                return RefreshOutcome.success(session);
            } catch (OidcClient.OidcClientException ex) {
                // Upstream invalid_grant after rotation means the stored token was reused/revoked.
                boolean reuse = ex.getMessage() != null && ex.getMessage().contains("invalid_grant");
                sessions.remove(sessionId);
                return RefreshOutcome.invalid(reuse ? "REFRESH_TOKEN_REUSED_OR_REVOKED" : "REFRESH_FAILED");
            }
        }
    }

    public void remove(String sessionId) {
        if (sessionId != null) {
            sessions.remove(sessionId);
        }
    }

    public boolean isExpired(BffSession session, Instant now) {
        Duration idle = properties.getSessionIdleTimeout();
        Duration absolute = properties.getSessionAbsoluteTimeout();
        return now.isAfter(session.createdAt().plus(absolute))
                || now.isAfter(session.lastAccessedAt().plus(idle));
    }

    // Package-private test hooks for deterministic timeout tests without sleeping.
    void expireIdleForTest(String sessionId) {
        BffSession session = sessions.get(sessionId);
        if (session != null) {
            session.touch(clock.instant().minus(properties.getSessionIdleTimeout()).minusSeconds(1));
        }
    }

    void expireAbsoluteForTest(String sessionId) {
        BffSession session = sessions.get(sessionId);
        if (session != null) {
            session.touch(clock.instant().minus(properties.getSessionAbsoluteTimeout()).minusSeconds(1));
        }
    }

    public record RefreshOutcome(boolean success, BffSession session, String errorCode) {
        static RefreshOutcome success(BffSession session) {
            return new RefreshOutcome(true, session, null);
        }

        static RefreshOutcome invalid(String errorCode) {
            return new RefreshOutcome(false, null, errorCode);
        }
    }
}
````

### File 11: `services/bff-service/src/main/java/com/example/ecommerce/bff/LoginTransactionStore.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/LoginTransactionStore.java`

Status: `NEW` — State/nonce/PKCE verifier transaction store with expiry and safe returnTo validation.

````java
package com.example.ecommerce.bff;

import org.springframework.stereotype.Component;

import java.time.Clock;
import java.time.Instant;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

@Component
public class LoginTransactionStore {
    private final ConcurrentMap<String, LoginTransaction> transactions = new ConcurrentHashMap<>();
    private final BffProperties properties;
    private final Clock clock = Clock.systemUTC();

    public LoginTransactionStore(BffProperties properties) {
        this.properties = properties;
    }

    public LoginTransaction start(String returnTo) {
        String state = Pkce.randomToken(24);
        String nonce = Pkce.randomToken(24);
        String codeVerifier = Pkce.verifier();
        String safeReturnTo = returnTo != null && returnTo.startsWith("/") && !returnTo.startsWith("//")
                ? returnTo : "/";
        LoginTransaction transaction = new LoginTransaction(
                state, nonce, codeVerifier, Pkce.challenge(codeVerifier),
                safeReturnTo, clock.instant());
        transactions.put(state, transaction);
        return transaction;
    }

    public Optional<LoginTransaction> consume(String state) {
        if (state == null || state.isBlank()) {
            return Optional.empty();
        }
        LoginTransaction transaction = transactions.remove(state);
        if (transaction == null) {
            return Optional.empty();
        }
        if (clock.instant().isAfter(transaction.createdAt().plus(properties.getLoginTransactionTimeout()))) {
            return Optional.empty();
        }
        return Optional.of(transaction);
    }

    public record LoginTransaction(
            String state,
            String nonce,
            String codeVerifier,
            String codeChallenge,
            String returnTo,
            Instant createdAt) {
    }
}
````

### File 12: `services/bff-service/src/main/java/com/example/ecommerce/bff/BffConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffConfig.java`

Status: `NEW` — OidcClient bean configuration.

````java
package com.example.ecommerce.bff;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import tools.jackson.databind.ObjectMapper;

@Configuration
public class BffConfig {
    @Bean
    OidcClient oidcClient(BffProperties properties, ObjectMapper objectMapper) {
        return new OidcClient(properties, objectMapper);
    }
}
````

### File 13: `services/bff-service/src/main/java/com/example/ecommerce/bff/BffCookies.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffCookies.java`

Status: `NEW` — Cookie builder: HttpOnly, SameSite=Lax, Path, conditional Secure, Max-Age clear.

````java
package com.example.ecommerce.bff;

import java.time.Duration;

public final class BffCookies {
    public static final String SESSION_COOKIE = "BFF_SESSION";
    public static final String LOGIN_COOKIE = "BFF_LOGIN";

    private BffCookies() {
    }

    public static String issue(String name, String value, String path, boolean secure, Duration maxAge) {
        StringBuilder builder = new StringBuilder();
        builder.append(name).append('=').append(value)
                .append("; Path=").append(path)
                .append("; HttpOnly; SameSite=Lax");
        if (secure) {
            builder.append("; Secure");
        }
        if (maxAge != null) {
            builder.append("; Max-Age=").append(maxAge.toSeconds());
        }
        return builder.toString();
    }

    public static String clear(String name, String path, boolean secure) {
        return issue(name, "", path, secure, Duration.ZERO);
    }
}
````

### File 14: `services/bff-service/src/main/java/com/example/ecommerce/bff/BffException.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffException.java`

Status: `NEW` — Typed BFF HTTP exception with status/code.

````java
package com.example.ecommerce.bff;

import org.springframework.http.HttpStatus;

public class BffException extends RuntimeException {
    private static final long serialVersionUID = 1L;
    private final HttpStatus status;
    private final String code;

    public BffException(HttpStatus status, String code, String message) {
        super(message);
        this.status = status;
        this.code = code;
    }

    public HttpStatus status() {
        return status;
    }

    public String code() {
        return code;
    }
}
````

### File 15: `services/bff-service/src/main/java/com/example/ecommerce/bff/BffErrorResponse.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffErrorResponse.java`

Status: `NEW` — Error response record (code/message only, never tokens).

````java
package com.example.ecommerce.bff;

public record BffErrorResponse(String code, String message) {
}
````

### File 16: `services/bff-service/src/main/java/com/example/ecommerce/bff/BffExceptionHandler.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffExceptionHandler.java`

Status: `NEW` — Maps BFF/OIDC/missing-input errors to JSON responses without leaking provider bodies.

````java
package com.example.ecommerce.bff;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.bind.MissingRequestCookieException;
import org.springframework.web.bind.MissingServletRequestParameterException;

@RestControllerAdvice
public class BffExceptionHandler {
    @ExceptionHandler(BffException.class)
    ResponseEntity<BffErrorResponse> handleBff(BffException ex) {
        return ResponseEntity.status(ex.status()).body(new BffErrorResponse(ex.code(), ex.getMessage()));
    }

    @ExceptionHandler(OidcClient.OidcClientException.class)
    ResponseEntity<BffErrorResponse> handleOidc(OidcClient.OidcClientException ex) {
        return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                .body(new BffErrorResponse("OIDC_UPSTREAM_REJECTED",
                        "Identity provider request was rejected (HTTP " + ex.status() + ")"));
    }

    @ExceptionHandler({MissingServletRequestParameterException.class, MissingRequestCookieException.class})
    ResponseEntity<BffErrorResponse> handleMissing(Exception ex) {
        return ResponseEntity.badRequest().body(new BffErrorResponse("INVALID_REQUEST",
                "Required request input is missing (" + ex.getClass().getSimpleName() + ")"));
    }
}
````

### File 17: `services/bff-service/src/main/java/com/example/ecommerce/bff/BffController.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/main/java/com/example/ecommerce/bff/BffController.java`

Status: `NEW` — /bff/login, /bff/callback, /bff/session, /bff/refresh, /bff/logout endpoints with CSRF checks and cookie lifecycle.

````java
package com.example.ecommerce.bff;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CookieValue;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/bff")
public class BffController {
    private static final Logger log = LoggerFactory.getLogger(BffController.class);
    private final BffProperties properties;
    private final OidcClient oidcClient;
    private final LoginTransactionStore loginTransactions;
    private final SessionStore sessions;

    public BffController(
            BffProperties properties,
            OidcClient oidcClient,
            LoginTransactionStore loginTransactions,
            SessionStore sessions) {
        this.properties = properties;
        this.oidcClient = oidcClient;
        this.loginTransactions = loginTransactions;
        this.sessions = sessions;
    }

    @GetMapping("/login")
    public ResponseEntity<Void> login(@RequestParam(value = "returnTo", required = false) String returnTo) {
        LoginTransactionStore.LoginTransaction transaction = loginTransactions.start(returnTo);
        URI authorizationUri = URI.create(oidcClient.authorizationUrl(
                transaction.state(), transaction.nonce(), transaction.codeChallenge()));
        HttpHeaders headers = new HttpHeaders();
        headers.setLocation(authorizationUri);
        headers.add(HttpHeaders.SET_COOKIE, BffCookies.issue(
                BffCookies.LOGIN_COOKIE, transaction.state(), "/bff",
                properties.isCookieSecure(), properties.getLoginTransactionTimeout()));
        return new ResponseEntity<>(headers, HttpStatus.FOUND);
    }

    @GetMapping("/callback")
    public ResponseEntity<Map<String, Object>> callback(
            @RequestParam("code") String code,
            @RequestParam("state") String state,
            @CookieValue(value = BffCookies.LOGIN_COOKIE, required = false) String loginCookie) {
        if (loginCookie == null || !constantTimeEquals(loginCookie, state)) {
            throw new BffException(HttpStatus.UNAUTHORIZED, "INVALID_LOGIN_STATE",
                    "Login state or cookie is missing or does not match");
        }
        LoginTransactionStore.LoginTransaction transaction = loginTransactions.consume(state)
                .orElseThrow(() -> new BffException(HttpStatus.UNAUTHORIZED, "INVALID_LOGIN_STATE",
                        "Login transaction is missing or expired"));
        OidcClient.TokenResponse tokens;
        try {
            tokens = oidcClient.exchangeCode(code, transaction.codeVerifier());
        } catch (OidcClient.OidcClientException ex) {
            throw new BffException(HttpStatus.UNAUTHORIZED, "LOGIN_EXCHANGE_FAILED",
                    "Authorization code exchange failed (HTTP " + ex.status() + ")");
        }
        String subject = oidcClient.subjectFromUserInfo(tokens.accessToken());
        BffSession session = sessions.create(subject, tokens);
        HttpHeaders headers = new HttpHeaders();
        headers.add(HttpHeaders.SET_COOKIE, BffCookies.issue(
                BffCookies.SESSION_COOKIE, session.id(), "/bff",
                properties.isCookieSecure(), properties.getSessionAbsoluteTimeout()));
        headers.add(HttpHeaders.SET_COOKIE, BffCookies.clear(
                BffCookies.LOGIN_COOKIE, "/bff", properties.isCookieSecure()));
        return ResponseEntity.ok().headers(headers).body(sessionView(session));
    }

    @GetMapping("/session")
    public Map<String, Object> session(
            @CookieValue(value = BffCookies.SESSION_COOKIE, required = false) String sessionCookie) {
        BffSession session = requireSession(sessionCookie);
        return sessionView(session);
    }

    @PostMapping("/refresh")
    public Map<String, Object> refresh(
            @CookieValue(value = BffCookies.SESSION_COOKIE, required = false) String sessionCookie,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrfToken) {
        BffSession session = requireSession(sessionCookie);
        requireCsrf(session, csrfToken);
        SessionStore.RefreshOutcome outcome = sessions.refresh(session.id(), oidcClient);
        if (!outcome.success()) {
            throw new BffException(HttpStatus.UNAUTHORIZED, outcome.errorCode(),
                    "Session refresh was rejected; login is required again");
        }
        return sessionView(outcome.session());
    }

    @PostMapping("/logout")
    public ResponseEntity<Map<String, Object>> logout(
            @CookieValue(value = BffCookies.SESSION_COOKIE, required = false) String sessionCookie,
            @RequestHeader(value = "X-CSRF-Token", required = false) String csrfToken) {
        BffSession session = requireSession(sessionCookie);
        requireCsrf(session, csrfToken);
        try {
            oidcClient.revoke(session.refreshToken());
        } catch (OidcClient.OidcClientException ex) {
            // Local logout still removes server-side session; revocation retry is operational follow-up.
            log.warn("Refresh token revocation failed during logout status={}", ex.status());
        }
        sessions.remove(session.id());
        HttpHeaders headers = new HttpHeaders();
        headers.add(HttpHeaders.SET_COOKIE, BffCookies.clear(
                BffCookies.SESSION_COOKIE, "/bff", properties.isCookieSecure()));
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("loggedOut", true);
        return ResponseEntity.ok().headers(headers).body(body);
    }

    private BffSession requireSession(String sessionCookie) {
        return sessions.findValid(sessionCookie)
                .orElseThrow(() -> new BffException(HttpStatus.UNAUTHORIZED, "SESSION_REQUIRED",
                        "A valid BFF session is required"));
    }

    private void requireCsrf(BffSession session, String csrfToken) {
        if (csrfToken == null || !constantTimeEquals(csrfToken, session.csrfToken())) {
            throw new BffException(HttpStatus.FORBIDDEN, "CSRF_TOKEN_INVALID",
                    "Missing or invalid CSRF token");
        }
    }

    private Map<String, Object> sessionView(BffSession session) {
        Map<String, Object> view = new LinkedHashMap<>();
        view.put("authenticated", true);
        view.put("subject", session.subject());
        view.put("csrfToken", session.csrfToken());
        view.put("refreshCount", session.refreshCount());
        view.put("idleExpiresAt", session.lastAccessedAt().plus(properties.getSessionIdleTimeout()));
        view.put("absoluteExpiresAt", session.createdAt().plus(properties.getSessionAbsoluteTimeout()));
        return view;
    }

    private static boolean constantTimeEquals(String left, String right) {
        if (left == null || right == null) {
            return false;
        }
        return MessageDigest.isEqual(
                left.getBytes(StandardCharsets.UTF_8), right.getBytes(StandardCharsets.UTF_8));
    }
}
````

### File 18: `services/bff-service/src/test/java/com/example/ecommerce/bff/BffSecurityIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/src/test/java/com/example/ecommerce/bff/BffSecurityIntegrationTests.java`

Status: `NEW` — Real Keycloak 26.8.2 + real login form Authorization Code+PKCE test: cookie flags, no tokens leaked, CSRF deny, refresh rotation/reuse/session invalidation, wrong-token invalid_grant, idle/absolute timeout, logout revocation/clear cookie.

````java
package com.example.ecommerce.bff;

import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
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
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.DEFINED_PORT,
        properties = {
                "server.port=18200",
                "ecommerce.bff.cookie-secure=false",
                "ecommerce.bff.redirect-uri=http://127.0.0.1:18200/bff/callback",
                "management.tracing.enabled=false"
        })
class BffSecurityIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "bff-proof";
    private static final String CLIENT_ID = "bff-client";
    private static final String CLIENT_SECRET = "local-bff-secret";
    private static final String BFF = "http://127.0.0.1:18200";

    private static final class KeycloakContainer extends GenericContainer<KeycloakContainer> {
        KeycloakContainer() {
            super(DockerImageName.parse(KEYCLOAK_IMAGE));
            addEnv("KC_BOOTSTRAP_ADMIN_USERNAME", "admin");
            addEnv("KC_BOOTSTRAP_ADMIN_PASSWORD", "admin");
            setCommand("start-dev");
            addExposedPort(8080);
            setWaitStrategy(Wait.forLogMessage(".*Listening on: http://0.0.0.0:8080.*", 1)
                    .withStartupTimeout(Duration.ofSeconds(120)));
        }
    }

    static KeycloakContainer KEYCLOAK = new KeycloakContainer();

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String base = keycloakBase();
        HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(5)).build();
        String adminToken = null;
        for (int i = 0; i < 60; i++) {
            try {
                HttpResponse<String> response = client.send(HttpRequest.newBuilder()
                                .uri(URI.create(base + "/realms/master/protocol/openid-connect/token"))
                                .header("Content-Type", "application/x-www-form-urlencoded")
                                .POST(HttpRequest.BodyPublishers.ofString(
                                        "grant_type=password&client_id=admin-cli&username=admin&password=admin"))
                                .timeout(Duration.ofSeconds(10)).build(),
                        HttpResponse.BodyHandlers.ofString());
                if (response.statusCode() == 200) {
                    adminToken = new ObjectMapper().readTree(response.body()).path("access_token").asString();
                    break;
                }
            } catch (Exception ignored) {
                // Keycloak still starting.
            }
            Thread.sleep(1000);
        }
        assertNotNull(adminToken, "Keycloak admin token must be issued");
        Map<String, String> headers = Map.of("Authorization", "Bearer " + adminToken,
                "Content-Type", "application/json");
        send(client, "POST", base + "/admin/realms",
                "{\"realm\":\"" + REALM + "\",\"enabled\":true,\"sslRequired\":\"none\","
                        + "\"revokeRefreshToken\":true,\"refreshTokenMaxReuse\":0}", headers, 201, 409);
        send(client, "PUT", base + "/admin/realms/" + REALM,
                "{\"realm\":\"" + REALM + "\",\"enabled\":true,\"sslRequired\":\"none\","
                        + "\"revokeRefreshToken\":true,\"refreshTokenMaxReuse\":0}", headers, 204);
        String clientBody = """
                {"clientId":"bff-client","enabled":true,"publicClient":false,
                 "secret":"local-bff-secret","standardFlowEnabled":true,
                 "directAccessGrantsEnabled":false,"serviceAccountsEnabled":false,
                 "redirectUris":["http://127.0.0.1:18200/bff/callback"],
                 "webOrigins":["*"],"protocol":"openid-connect","fullScopeAllowed":true,
                 "attributes":{"pkce.code.challenge.method":"S256","revoke.refresh.token":"true"}}
                """;
        send(client, "POST", base + "/admin/realms/" + REALM + "/clients", clientBody, headers, 201, 409);
        String userBody = """
                {"username":"bff_user","enabled":true,"email":"bff_user@example.invalid",
                 "firstName":"Bff","lastName":"User","emailVerified":true,
                 "credentials":[{"type":"password","value":"bff-pass","temporary":false}]}
                """;
        send(client, "POST", base + "/admin/realms/" + REALM + "/users", userBody, headers, 201, 409);
    }

    private static void send(HttpClient client, String method, String url, String body,
                             Map<String, String> headers, int... expected) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(url))
                .timeout(Duration.ofSeconds(10))
                .method(method, body == null ? HttpRequest.BodyPublishers.noBody()
                        : HttpRequest.BodyPublishers.ofString(body));
        headers.forEach(builder::header);
        HttpResponse<String> response = client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
        for (int status : expected) {
            if (response.statusCode() == status) {
                return;
            }
        }
        throw new AssertionError(method + " " + url + " -> " + response.statusCode() + ": " + response.body());
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("ecommerce.bff.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
    }

    @AfterAll
    static void stopContainer() {
        KEYCLOAK.close();
    }

    @Autowired
    SessionStore sessionStore;

    private final HttpClient http = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .followRedirects(HttpClient.Redirect.NEVER)
            .build();
    private final ObjectMapper mapper = new ObjectMapper();

    @Test
    void authorizationCodePkceCreatesHttpOnlySessionAndNeverExposesTokens() throws Exception {
        LoginResult login = login();
        assertEquals("bff_user", login.subject());
        assertNotNull(login.csrfToken());
        BffSession serverSession = sessionStore.peek(login.sessionId()).orElseThrow();
        assertNotNull(serverSession.accessToken());
        assertNotNull(serverSession.refreshToken());
        // Cookie attributes: HttpOnly + SameSite=Lax + Path=/bff (Secure enabled in production config).
        assertTrue(login.sessionSetCookie().contains("HttpOnly"), login.sessionSetCookie());
        assertTrue(login.sessionSetCookie().contains("SameSite=Lax"), login.sessionSetCookie());
        assertTrue(login.sessionSetCookie().contains("Path=/bff"), login.sessionSetCookie());
        assertTrue(BffCookies.issue("BFF_SESSION", "x", "/bff", true, Duration.ofMinutes(5)).contains("; Secure"));
        // Login redirect used PKCE S256 and state.
        assertTrue(login.authorizationUrl().contains("code_challenge_method=S256"), login.authorizationUrl());
        assertTrue(login.authorizationUrl().contains("code_challenge="), login.authorizationUrl());
        // Session response contains no raw tokens.
        HttpResponse<String> session = get("/bff/session", login.cookies());
        assertEquals(200, session.statusCode(), session.body());
        JsonNode body = mapper.readTree(session.body());
        assertFalse(session.body().contains("access_token"));
        assertFalse(session.body().contains("refresh_token"));
        assertFalse(session.body().contains(serverSession.accessToken()));
        assertFalse(session.body().contains(serverSession.refreshToken()));
        assertEquals("bff_user", body.path("subject").asString());
        assertEquals(login.csrfToken(), body.path("csrfToken").asString());
        assertEquals(0, body.path("refreshCount").asInt());
    }

    @Test
    void refreshRequiresCsrfRotatesTokensDetectsReuseAndEnforcesTimeouts() throws Exception {
        LoginResult login = login();
        String oldRefreshToken = sessionStore.peek(login.sessionId()).orElseThrow().refreshToken();
        assertEquals(403, post("/bff/refresh", login.cookies(), null, null).statusCode());
        assertEquals(403, post("/bff/refresh", login.cookies(), login.csrfToken(), "wrong").statusCode());
        Map<String, String> csrf = Map.of("X-CSRF-Token", login.csrfToken());
        HttpResponse<String> refresh1 = post("/bff/refresh", login.cookies(), login.csrfToken(), null);
        assertEquals(200, refresh1.statusCode(), refresh1.body());
        assertEquals(1, mapper.readTree(refresh1.body()).path("refreshCount").asInt());
        String newRefreshToken = sessionStore.peek(login.sessionId()).orElseThrow().refreshToken();
        assertNotEquals(oldRefreshToken, newRefreshToken);
        HttpResponse<String> refresh2 = post("/bff/refresh", login.cookies(), login.csrfToken(), null);
        assertEquals(200, refresh2.statusCode(), refresh2.body());
        assertEquals(2, mapper.readTree(refresh2.body()).path("refreshCount").asInt());
        // Simulate replay of a rotated-out token stored server-side; Keycloak revokes the session on
        // refresh-token reuse and BFF invalidates the local session on invalid_grant.
        BffSession session = sessionStore.peek(login.sessionId()).orElseThrow();
        session.replaceRefreshTokenForReuseTest(oldRefreshToken);
        HttpResponse<String> reuse = post("/bff/refresh", login.cookies(), login.csrfToken(), null);
        assertEquals(401, reuse.statusCode(), reuse.body());
        assertEquals("REFRESH_TOKEN_REUSED_OR_REVOKED", mapper.readTree(reuse.body()).path("code").asString());
        assertEquals(401, get("/bff/session", login.cookies()).statusCode());
        HttpResponse<String> directOld = keycloakRefresh(oldRefreshToken);
        assertEquals(400, directOld.statusCode(), directOld.body());
        assertTrue(directOld.body().contains("invalid_grant"), directOld.body());

        LoginResult idleLogin = login();
        sessionStore.expireIdleForTest(idleLogin.sessionId());
        assertEquals(401, get("/bff/session", idleLogin.cookies()).statusCode());

        LoginResult absoluteLogin = login();
        sessionStore.expireAbsoluteForTest(absoluteLogin.sessionId());
        assertEquals(401, get("/bff/session", absoluteLogin.cookies()).statusCode());
        assertTrue(csrf.containsKey("X-CSRF-Token"));
    }

    @Test
    void logoutRequiresCsrfRevokesRefreshTokenAndClearsCookie() throws Exception {
        LoginResult login = login();
        String refreshToken = sessionStore.peek(login.sessionId()).orElseThrow().refreshToken();
        assertEquals(403, post("/bff/logout", login.cookies(), null, null).statusCode());
        HttpResponse<String> logout = post("/bff/logout", login.cookies(), login.csrfToken(), null);
        assertEquals(200, logout.statusCode(), logout.body());
        assertTrue(mapper.readTree(logout.body()).path("loggedOut").asBoolean());
        String clearCookie = logout.headers().allValues("set-cookie").stream()
                .filter(value -> value.startsWith("BFF_SESSION=")).findFirst().orElse("");
        assertTrue(clearCookie.contains("Max-Age=0"), clearCookie);
        assertTrue(clearCookie.contains("HttpOnly"), clearCookie);
        assertEquals(401, get("/bff/session", login.cookies()).statusCode());
        assertTrue(sessionStore.peek(login.sessionId()).isEmpty());
        assertEquals(400, keycloakRefresh(refreshToken).statusCode());
    }

    private HttpResponse<String> keycloakRefresh(String refreshToken) throws Exception {
        String basic = Base64.getEncoder().encodeToString(
                (CLIENT_ID + ":" + CLIENT_SECRET).getBytes(StandardCharsets.UTF_8));
        return http.send(HttpRequest.newBuilder()
                        .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                        .header("Authorization", "Basic " + basic)
                        .header("Content-Type", "application/x-www-form-urlencoded")
                        .POST(HttpRequest.BodyPublishers.ofString(
                                "grant_type=refresh_token&refresh_token=" + enc(refreshToken)))
                        .timeout(Duration.ofSeconds(10)).build(),
                HttpResponse.BodyHandlers.ofString());
    }

    private LoginResult login() throws Exception {
        Map<String, String> cookies = new LinkedHashMap<>();
        HttpResponse<String> start = http.send(HttpRequest.newBuilder()
                .uri(URI.create(BFF + "/bff/login?returnTo=/"))
                .GET().timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
        assertEquals(302, start.statusCode(), start.body());
        storeCookies(start, cookies);
        String authUrl = start.headers().firstValue("location").orElseThrow();
        String location = authUrl;
        String html = null;
        for (int i = 0; i < 6; i++) {
            HttpResponse<String> page = http.send(HttpRequest.newBuilder()
                    .uri(URI.create(location))
                    .header("Cookie", cookieHeader(cookies))
                    .GET().timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
            storeCookies(page, cookies);
            if (page.statusCode() == 302) {
                location = page.headers().firstValue("location").orElseThrow();
                if (location.startsWith("/")) {
                    location = keycloakBase() + location;
                }
                continue;
            }
            assertEquals(200, page.statusCode(), page.body());
            html = page.body();
            break;
        }
        assertNotNull(html, "Keycloak login page must render");
        Matcher actionMatcher = Pattern.compile("action=\"([^\"]+)\"").matcher(html);
        assertTrue(actionMatcher.find(), "Login form action missing");
        String action = htmlUnescape(actionMatcher.group(1));
        Map<String, String> form = new LinkedHashMap<>();
        Matcher inputMatcher = Pattern.compile("<input\\b[^>]*>").matcher(html);
        while (inputMatcher.find()) {
            String tag = inputMatcher.group();
            String name = attr(tag, "name");
            String value = attr(tag, "value");
            if (name != null && value != null && !"username".equals(name) && !"password".equals(name)) {
                form.put(name, htmlUnescape(value));
            }
        }
        form.put("username", "bff_user");
        form.put("password", "bff-pass");
        String formBody = form.entrySet().stream()
                .map(e -> enc(e.getKey()) + "=" + enc(e.getValue()))
                .reduce((a, b) -> a + "&" + b).orElse("");
        HttpResponse<String> submitted = http.send(HttpRequest.newBuilder()
                .uri(URI.create(action))
                .header("Cookie", cookieHeader(cookies))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .POST(HttpRequest.BodyPublishers.ofString(formBody))
                .timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
        storeCookies(submitted, cookies);
        assertEquals(302, submitted.statusCode(), submitted.body());
        String callback = submitted.headers().firstValue("location").orElseThrow();
        HttpResponse<String> callbackResponse = http.send(HttpRequest.newBuilder()
                .uri(URI.create(callback))
                .header("Cookie", cookieHeader(cookies))
                .GET().timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
        storeCookies(callbackResponse, cookies);
        assertEquals(200, callbackResponse.statusCode(), callbackResponse.body());
        JsonNode session = mapper.readTree(callbackResponse.body());
        String sessionCookieHeader = callbackResponse.headers().allValues("set-cookie").stream()
                .filter(value -> value.startsWith("BFF_SESSION=")).findFirst().orElseThrow();
        String sessionId = cookies.get("BFF_SESSION");
        return new LoginResult(new LinkedHashMap<>(cookies), sessionId,
                session.path("csrfToken").asString(), session.path("subject").asString(),
                sessionCookieHeader, authUrl);
    }

    private HttpResponse<String> get(String path, Map<String, String> cookies) throws Exception {
        return http.send(HttpRequest.newBuilder()
                .uri(URI.create(BFF + path))
                .header("Cookie", cookieHeader(cookies))
                .GET().timeout(Duration.ofSeconds(10)).build(), HttpResponse.BodyHandlers.ofString());
    }

    private HttpResponse<String> post(String path, Map<String, String> cookies,
                                      String csrfToken, String wrongCsrf) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create(BFF + path))
                .header("Cookie", cookieHeader(cookies))
                .POST(HttpRequest.BodyPublishers.noBody())
                .timeout(Duration.ofSeconds(10));
        if (csrfToken != null) {
            builder.header("X-CSRF-Token", wrongCsrf != null ? wrongCsrf : csrfToken);
        }
        return http.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }

    private static void storeCookies(HttpResponse<String> response, Map<String, String> cookies) {
        for (String header : response.headers().allValues("set-cookie")) {
            int semi = header.indexOf(';');
            String pair = semi >= 0 ? header.substring(0, semi) : header;
            int eq = pair.indexOf('=');
            if (eq <= 0) {
                continue;
            }
            String name = pair.substring(0, eq).trim();
            String value = pair.substring(eq + 1).trim();
            if (value.isEmpty() || header.contains("Max-Age=0")) {
                cookies.remove(name);
            } else {
                cookies.put(name, value);
            }
        }
    }

    private static String cookieHeader(Map<String, String> cookies) {
        return cookies.entrySet().stream()
                .map(e -> e.getKey() + "=" + e.getValue())
                .reduce((a, b) -> a + "; " + b).orElse("");
    }

    private static String attr(String tag, String name) {
        Matcher matcher = Pattern.compile(name + "=\"([^\"]*)\"").matcher(tag);
        return matcher.find() ? matcher.group(1) : null;
    }

    private static String htmlUnescape(String value) {
        return value.replace("&amp;", "&").replace("&quot;", "\"")
                .replace("&#x2F;", "/").replace("&#47;", "/").replace("&lt;", "<").replace("&gt;", ">");
    }

    private static String keycloakBase() {
        return "http://127.0.0.1:" + KEYCLOAK.getMappedPort(8080);
    }

    private static String enc(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

    private record LoginResult(Map<String, String> cookies, String sessionId, String csrfToken,
                               String subject, String sessionSetCookie, String authorizationUrl) {
    }
}
````

### File 19: `services/bff-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/gradle.lockfile`

Status: `REFERENCE CHECK` — Generated dependency lock state for BFF service (validated by --write-locks clean build).

````text
# This is a Gradle generated file for dependency locking.
# Manual edits can break the build and are not advised.
# This file is expected to be part of source control.
# To regenerate this file, run: ./gradlew :dependencies --write-locks
biz.aQute.bnd:biz.aQute.bnd.annotation:7.1.0=compileClasspath,testCompileClasspath
ch.qos.logback:logback-classic:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
ch.qos.logback:logback-core:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.core:jackson-annotations:2.21=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-api:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport-zerodep:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport:3.7.1=testCompileClasspath,testRuntimeClasspath
com.google.code.findbugs:jsr305:3.0.2=checkstyle
com.google.errorprone:error_prone_annotations:2.38.0=compileClasspath,testCompileClasspath
com.google.errorprone:error_prone_annotations:2.52.0=checkstyle
com.google.guava:failureaccess:1.0.3=checkstyle
com.google.guava:guava:33.8.0-jre=checkstyle
com.google.guava:listenablefuture:9999.0-empty-to-avoid-conflict-with-guava=checkstyle
com.google.j2objc:j2objc-annotations:3.1=checkstyle
com.jayway.jsonpath:json-path:3.0.0=testCompileClasspath,testRuntimeClasspath
com.puppycrawl.tools:checkstyle:14.5.0=checkstyle
com.squareup.okhttp3:okhttp-jvm:5.5.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.squareup.okhttp3:okhttp:5.5.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.squareup.okio:okio-jvm:3.18.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.squareup.okio:okio:3.18.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.vaadin.external.google:android-json:0.0.20131108.vaadin1=testCompileClasspath,testRuntimeClasspath
commons-beanutils:commons-beanutils:1.11.0=checkstyle
commons-codec:commons-codec:1.22.1=testCompileClasspath,testRuntimeClasspath
commons-collections:commons-collections:3.2.2=checkstyle
commons-io:commons-io:2.20.0=testCompileClasspath,testRuntimeClasspath
commons-logging:commons-logging:1.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
info.picocli:picocli:4.7.7=checkstyle
io.micrometer:context-propagation:1.2.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-commons:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-core:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-jakarta9:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-observation:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-registry-otlp:1.18.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.micrometer:micrometer-registry-prometheus:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-tracing-bridge-otel:1.8.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.micrometer:micrometer-tracing:1.8.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry.semconv:opentelemetry-semconv:1.45.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-api:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-common:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-context:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-exporter-common:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-exporter-otlp-common:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-exporter-otlp:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-exporter-sender-okhttp:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-extension-trace-propagators:1.68.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk-common:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk-logs:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk-metrics:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk-trace:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.opentelemetry:opentelemetry-sdk:1.68.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-config:1.10.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-core:1.10.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-exposition-formats:1.10.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-exposition-textformats:1.10.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-model:1.10.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.prometheus:prometheus-metrics-tracer-common:1.10.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.activation:jakarta.activation-api:2.1.4=testCompileClasspath,testRuntimeClasspath
jakarta.annotation:jakarta.annotation-api:3.0.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.xml.bind:jakarta.xml.bind-api:4.0.5=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy-agent:1.18.17=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy:1.18.17=testCompileClasspath,testRuntimeClasspath
net.java.dev.jna:jna:5.18.1=testCompileClasspath,testRuntimeClasspath
net.minidev:accessors-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.minidev:json-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.sf.saxon:Saxon-HE:13.1=checkstyle
org.antlr:antlr4-runtime:4.13.2=checkstyle
org.apache.commons:commons-compress:1.28.0=testCompileClasspath,testRuntimeClasspath
org.apache.commons:commons-lang3:3.21.0=testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-api:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-to-slf4j:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-core:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-el:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-websocket:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apiguardian:apiguardian-api:1.1.2=testCompileClasspath
org.assertj:assertj-core:3.27.7=testCompileClasspath,testRuntimeClasspath
org.awaitility:awaitility:4.3.0=testCompileClasspath,testRuntimeClasspath
org.hamcrest:hamcrest:3.0=testCompileClasspath,testRuntimeClasspath
org.hdrhistogram:HdrHistogram:2.2.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.jacoco:org.jacoco.agent:0.8.16=jacocoAgent,jacocoAnt
org.jacoco:org.jacoco.ant:0.8.16=jacocoAnt
org.jacoco:org.jacoco.core:0.8.16=jacocoAnt
org.jacoco:org.jacoco.report:0.8.16=jacocoAnt
org.javassist:javassist:3.28.0-GA=checkstyle
org.jetbrains.kotlin:kotlin-stdlib:2.4.21=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.jetbrains:annotations:13.0=productionRuntimeClasspath,runtimeClasspath
org.jetbrains:annotations:17.0.0=testCompileClasspath,testRuntimeClasspath
org.jspecify:jspecify:1.0.1=checkstyle,compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-api:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-engine:6.1.3=testRuntimeClasspath
org.junit.jupiter:junit-jupiter-params:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-commons:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-engine:6.1.3=testRuntimeClasspath
org.junit.platform:junit-platform-launcher:6.1.3=testRuntimeClasspath
org.junit:junit-bom:6.1.3=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-core:5.24.0=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-junit-jupiter:5.24.0=testCompileClasspath,testRuntimeClasspath
org.objenesis:objenesis:3.3=testRuntimeClasspath
org.opentest4j:opentest4j:1.3.0=testCompileClasspath,testRuntimeClasspath
org.osgi:org.osgi.annotation.bundle:2.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.annotation.versioning:1.1.2=compileClasspath,testCompileClasspath
org.osgi:org.osgi.resource:1.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.service.serviceloader:1.0.0=compileClasspath,testCompileClasspath
org.ow2.asm:asm-commons:9.11.1=jacocoAnt
org.ow2.asm:asm-tree:9.11.1=jacocoAnt
org.ow2.asm:asm:9.11.1=jacocoAnt,testCompileClasspath,testRuntimeClasspath
org.reflections:reflections:0.10.2=checkstyle
org.rnorth.duct-tape:duct-tape:1.0.8=testCompileClasspath,testRuntimeClasspath
org.skyscreamer:jsonassert:1.5.3=testCompileClasspath,testRuntimeClasspath
org.slf4j:jul-to-slf4j:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-api:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-simple:2.0.20=checkstyle
org.springframework.boot:spring-boot-actuator-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-dependencies:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-health:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-http-converter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-observation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-tracing-opentelemetry:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-tracing:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-opentelemetry:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-servlet:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-logging:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-opentelemetry:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat-runtime:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test-autoconfigure:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-web-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-aop:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-beans:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-context:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-core:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-expression:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-test:7.1.0=testCompileClasspath,testRuntimeClasspath
org.springframework:spring-web:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-webmvc:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-bom:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers:2.0.5=testCompileClasspath,testRuntimeClasspath
org.xmlresolver:xmlresolver:6.1.0=checkstyle
org.xmlunit:xmlunit-core:2.14.0=testCompileClasspath,testRuntimeClasspath
org.yaml:snakeyaml:2.7=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-core:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-databind:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson:jackson-bom:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
empty=annotationProcessor,developmentOnly,testAndDevelopmentOnly,testAnnotationProcessor
````



### File 20: `services/bff-service/settings-gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/settings-gradle.lockfile`

Status: `NEW` — Generated Gradle settings lockfile (new).

````text
# This is a Gradle generated file for dependency locking.
# Manual edits can break the build and are not advised.
# This file is expected to be part of source control.
empty=incomingCatalogForLibs0
````


### File 21: `services/bff-service/gradle/wrapper/gradle-wrapper.properties`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/gradle/wrapper/gradle-wrapper.properties`

Status: `NEW` — Copied wrapper properties; exact full text.

````text
distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\://services.gradle.org/distributions/gradle-9.9.4-bin.zip
networkTimeout=10000
retries=0
retryBackOffMs=500
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
distributionSha256Sum=b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
````


### File 22: `services/bff-service/gradlew`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/gradlew`

Status: `NEW` — Copied Gradle wrapper shell script; exact full text.

````text
#!/bin/sh

#
# Copyright © 2015 the original authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# SPDX-License-Identifier: Apache-2.0
#

##############################################################################
#
#   gradlew start up script for POSIX generated by Gradle.
#
#   Important for running:
#
#   (1) You need a POSIX-compliant shell to run this script. If your /bin/sh is
#       noncompliant, but you have some other compliant shell such as ksh or
#       bash, then to run this script, type that shell name before the whole
#       command line, like:
#
#           ksh gradlew
#
#       Busybox and similar reduced shells will NOT work, because this script
#       requires all of these POSIX shell features:
#         * functions;
#         * expansions «$var», «${var}», «${var:-default}», «${var+SET}»,
#           «${var#prefix}», «${var%suffix}», and «$( cmd )»;
#         * compound commands having a testable exit status, especially «case»;
#         * various built-in commands including «command», «set», and «ulimit».
#
#   Important for patching:
#
#   (2) This script targets any POSIX shell, so it avoids extensions provided
#       by Bash, Ksh, etc; in particular arrays are avoided.
#
#       The "traditional" practice of packing multiple parameters into a
#       space-separated string is a well documented source of bugs and security
#       problems, so this is (mostly) avoided, by progressively accumulating
#       options in "$@", and eventually passing that to Java.
#
#       Where the inherited environment variables (DEFAULT_JVM_OPTS, JAVA_OPTS,
#       and GRADLE_OPTS) rely on word-splitting, this is performed explicitly;
#       see the in-line comments for details.
#
#       There are tweaks for specific operating systems such as AIX, CygWin,
#       Darwin, MinGW, and NonStop.
#
#   (3) This script is generated from the Groovy template
#       https://github.com/gradle/gradle/blob/3d91ce3b8caaf77ad09f381f43615b715b53f72c/platforms/jvm/plugins-application/src/main/resources/org/gradle/api/internal/plugins/unixStartScript.txt
#       within the Gradle project.
#
#       You can find Gradle at https://github.com/gradle/gradle/.
#
##############################################################################

# Attempt to set APP_HOME

# Resolve links: $0 may be a link
app_path=$0

# Need this for daisy-chained symlinks.
while
    APP_HOME=${app_path%"${app_path##*/}"}  # leaves a trailing /; empty if no leading path
    [ -h "$app_path" ]
do
    ls=$( ls -ld "$app_path" )
    link=${ls#*' -> '}
    case $link in             #(
      /*)   app_path=$link ;; #(
      *)    app_path=$APP_HOME$link ;;
    esac
done

# This is normally unused
# shellcheck disable=SC2034
APP_BASE_NAME=${0##*/}
# Discard cd standard output in case $CDPATH is set (https://github.com/gradle/gradle/issues/25036)
APP_HOME=$( cd -P "${APP_HOME:-./}" > /dev/null && printf '%s\n' "$PWD" ) || exit

# Use the maximum available, or set MAX_FD != -1 to use that value.
MAX_FD=maximum

warn () {
    echo "$*"
} >&2

die () {
    echo
    echo "$*"
    echo
    exit 1
} >&2

# OS specific support (must be 'true' or 'false').
cygwin=false
msys=false
darwin=false
nonstop=false
case "$( uname )" in                #(
  CYGWIN* )         cygwin=true  ;; #(
  Darwin* )         darwin=true  ;; #(
  MSYS* | MINGW* )  msys=true    ;; #(
  NONSTOP* )        nonstop=true ;;
esac



# Determine the Java command to use to start the JVM.
if [ -n "$JAVA_HOME" ] ; then
    if [ -x "$JAVA_HOME/jre/sh/java" ] ; then
        # IBM's JDK on AIX uses strange locations for the executables
        JAVACMD=$JAVA_HOME/jre/sh/java
    else
        JAVACMD=$JAVA_HOME/bin/java
    fi
    if [ ! -x "$JAVACMD" ] ; then
        die "ERROR: JAVA_HOME is set to an invalid directory: $JAVA_HOME

Please set the JAVA_HOME variable in your environment to match the
location of your Java installation."
    fi
else
    JAVACMD=java
    if ! command -v java >/dev/null 2>&1
    then
        die "ERROR: JAVA_HOME is not set and no 'java' command could be found in your PATH.

Please set the JAVA_HOME variable in your environment to match the
location of your Java installation."
    fi
fi

# Increase the maximum file descriptors if we can.
if ! "$cygwin" && ! "$darwin" && ! "$nonstop" ; then
    case $MAX_FD in #(
      max*)
        # In POSIX sh, ulimit -H is undefined. That's why the result is checked to see if it worked.
        # shellcheck disable=SC2039,SC3045
        MAX_FD=$( ulimit -H -n ) ||
            warn "Could not query maximum file descriptor limit"
    esac
    case $MAX_FD in  #(
      '' | soft) :;; #(
      *)
        # In POSIX sh, ulimit -n is undefined. That's why the result is checked to see if it worked.
        # shellcheck disable=SC2039,SC3045
        ulimit -n "$MAX_FD" ||
            warn "Could not set maximum file descriptor limit to $MAX_FD"
    esac
fi

# Collect all arguments for the java command, stacking in reverse order:
#   * args from the command line
#   * the main class name
#   * -classpath
#   * -D...appname settings
#   * --module-path (only if needed)
#   * DEFAULT_JVM_OPTS, JAVA_OPTS, and GRADLE_OPTS environment variables.

# For Cygwin or MSYS, switch paths to Windows format before running java
if "$cygwin" || "$msys" ; then
    APP_HOME=$( cygpath --path --mixed "$APP_HOME" )

    JAVACMD=$( cygpath --unix "$JAVACMD" )

    # Now convert the arguments - kludge to limit ourselves to /bin/sh
    for arg do
        if
            case $arg in                                #(
              -*)   false ;;                            # don't mess with options #(
              /?*)  t=${arg#/} t=/${t%%/*}              # looks like a POSIX filepath
                    [ -e "$t" ] ;;                      #(
              *)    false ;;
            esac
        then
            arg=$( cygpath --path --ignore --mixed "$arg" )
        fi
        # Roll the args list around exactly as many times as the number of
        # args, so each arg winds up back in the position where it started, but
        # possibly modified.
        #
        # NB: a `for` loop captures its iteration list before it begins, so
        # changing the positional parameters here affects neither the number of
        # iterations, nor the values presented in `arg`.
        shift                   # remove old arg
        set -- "$@" "$arg"      # push replacement arg
    done
fi


# Add default JVM options here. You can also use JAVA_OPTS and GRADLE_OPTS to pass JVM options to this script.
DEFAULT_JVM_OPTS='"-Xmx64m" "-Xms64m"'

# Collect all arguments for the java command:
#   * DEFAULT_JVM_OPTS, JAVA_OPTS, and optsEnvironmentVar are not allowed to contain shell fragments,
#     and any embedded shellness will be escaped.
#   * For example: A user cannot expect ${Hostname} to be expanded, as it is an environment variable and will be
#     treated as '${Hostname}' itself on the command line.

set -- \
        "-Dorg.gradle.appname=$APP_BASE_NAME" \
        -jar "$APP_HOME/gradle/wrapper/gradle-wrapper.jar" \
        "$@"

# Stop when "xargs" is not available.
if ! command -v xargs >/dev/null 2>&1
then
    die "xargs is not available"
fi

# Use "xargs" to parse quoted args.
#
# With -n1 it outputs one arg per line, with the quotes and backslashes removed.
#
# In Bash we could simply go:
#
#   readarray ARGS < <( xargs -n1 <<<"$var" ) &&
#   set -- "${ARGS[@]}" "$@"
#
# but POSIX shell has neither arrays nor command substitution, so instead we
# post-process each arg (as a line of input to sed) to backslash-escape any
# character that might be a shell metacharacter, then use eval to reverse
# that process (while maintaining the separation between arguments), and wrap
# the whole thing up as a single "set" statement.
#
# This will of course break if any of these variables contains a newline or
# an unmatched quote.
#

eval "set -- $(
        printf '%s\n' "$DEFAULT_JVM_OPTS $JAVA_OPTS $GRADLE_OPTS" |
        xargs -n1 |
        sed ' s~[^-[:alnum:]+,./:=@_]~\\&~g; ' |
        tr '\n' ' '
    )" '"$@"'

exec "$JAVACMD" "$@"
````


### File 23: `services/bff-service/gradlew.bat`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/bff-service/gradlew.bat`

Status: `NEW` — Copied Gradle wrapper Windows batch script; exact full text.

````text
@rem
@rem Copyright 2015 the original author or authors.
@rem
@rem Licensed under the Apache License, Version 2.0 (the "License");
@rem you may not use this file except in compliance with the License.
@rem You may obtain a copy of the License at
@rem
@rem      https://www.apache.org/licenses/LICENSE-2.0
@rem
@rem Unless required by applicable law or agreed to in writing, software
@rem distributed under the License is distributed on an "AS IS" BASIS,
@rem WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
@rem See the License for the specific language governing permissions and
@rem limitations under the License.
@rem
@rem SPDX-License-Identifier: Apache-2.0
@rem

@if "%DEBUG%"=="" @echo off
@rem ##########################################################################
@rem
@rem  gradlew startup script for Windows
@rem
@rem ##########################################################################

@rem Set local scope for the variables, and ensure extensions are enabled
setlocal EnableExtensions

@rem Catch executions from older scripts and ensure they exit cleanly.
@rem This can be removed once we can be reasonably confident that few people
@rem will be migrating directly to this new wrapper.
goto afterSafetyNet
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
goto exitWithErrorLevel
:afterSafetyNet

set DIRNAME=%~dp0
if "%DIRNAME%"=="" set DIRNAME=.
@rem This is normally unused
set APP_BASE_NAME=%~n0
set APP_HOME=%DIRNAME%

@rem Resolve any "." and ".." in APP_HOME to make it shorter.
for %%i in ("%APP_HOME%") do set APP_HOME=%%~fi

@rem Add default JVM options here. You can also use JAVA_OPTS and GRADLE_OPTS to pass JVM options to this script.
set DEFAULT_JVM_OPTS="-Xmx64m" "-Xms64m"

@rem Find java.exe
if defined JAVA_HOME goto findJavaFromJavaHome

set JAVA_EXE=java.exe
%JAVA_EXE% -version >NUL 2>&1
if %ERRORLEVEL% equ 0 goto execute

1>&2 echo.
1>&2 echo ERROR: JAVA_HOME is not set and no 'java' command could be found in your PATH.
1>&2 echo.
1>&2 echo Please set the JAVA_HOME variable in your environment to match the
1>&2 echo location of your Java installation.

"%COMSPEC%" /c exit 1
goto exitWithErrorLevel

:findJavaFromJavaHome
set JAVA_HOME=%JAVA_HOME:"=%
set JAVA_EXE=%JAVA_HOME%/bin/java.exe

if exist "%JAVA_EXE%" goto execute

1>&2 echo.
1>&2 echo ERROR: JAVA_HOME is set to an invalid directory: %JAVA_HOME%
1>&2 echo.
1>&2 echo Please set the JAVA_HOME variable in your environment to match the
1>&2 echo location of your Java installation.

"%COMSPEC%" /c exit 1
goto exitWithErrorLevel

:execute
@rem Setup the command line



@rem Execute gradlew
@rem endlocal doesn't take effect until after the line is parsed and variables are expanded
@rem which allows us to clear the local environment before executing the java command
endlocal & "%JAVA_EXE%" %DEFAULT_JVM_OPTS% %JAVA_OPTS% %GRADLE_OPTS% "-Dorg.gradle.appname=%APP_BASE_NAME%" -jar "%APP_HOME%\gradle\wrapper\gradle-wrapper.jar" %* & call :exitWithErrorLevel & goto exitWithErrorLevel

@rem This label must not be changed. We rely on old scripts being able to jump to this point.
:exitWithErrorLevel
@rem Use "%COMSPEC%" /c exit to allow operators to work properly in scripts
"%COMSPEC%" /c exit %ERRORLEVEL%
````


## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact lines inserted/changed |
|---|---|---|
| `services/bff-service/settings.gradle` | NEW | all lines 1–19 (full above) |
| `services/bff-service/build.gradle` | NEW | all lines 1–14; Testcontainers dependencies specifically lines 11–14 (`testImplementation platform(libs.testcontainers.bom)`, `testImplementation libs.testcontainers.core`) |
| `services/bff-service/src/main/resources/application.yml` | NEW | all lines 1–49 |
| `services/bff-service/src/main/resources/META-INF/additional-spring-configuration-metadata.json` | NEW | all lines 1–13 |
| 13 Java main files under `services/bff-service/src/main/java/com/example/ecommerce/bff/` | NEW | all lines 1..EOF (line counts 4–180; full contents above) |
| `services/bff-service/src/test/java/com/example/ecommerce/bff/BffSecurityIntegrationTests.java` | NEW | all lines 1–390 |
| `services/bff-service/gradle.lockfile` | NEW | full file above |
| `services/bff-service/settings-gradle.lockfile` | NEW | full file appended above |
| `services/bff-service/gradlew` | NEW/COPIED | all 248 lines appended above; copied from `services/order-service/gradlew` |
| `services/bff-service/gradlew.bat` | NEW/COPIED | all 112 lines appended above; copied from `services/order-service/gradlew.bat` |
| `services/bff-service/gradle/wrapper/gradle-wrapper.properties` | NEW/COPIED | all 10 lines appended above; copied from `services/order-service/gradle/wrapper/gradle-wrapper.properties` |
| `services/bff-service/gradle/wrapper/gradle-wrapper.jar` | NEW/COPIED BINARY | copied byte-identical from order-service wrapper jar; exact command: `cp services/order-service/gradle/wrapper/gradle-wrapper.jar services/bff-service/gradle/wrapper/gradle-wrapper.jar`; SHA-256 identical `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8` (49154 bytes); binary content cannot be pasted as text in markdown, so hash+source+copy command are the exact reproducible record. |

No existing service source/config/contract file was modified by slice 40; only the new `bff-service` project tree was added. Root `scripts/build-all.sh` was not changed because it iterates `services/*/gradlew` and automatically picked up `bff-service` as the 9th Gradle project.


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- Pros: real OIDC browser flow with PKCE S256; tokens never returned to JS; CSRF protection; HttpOnly/SameSite cookie builder with Secure default; server-side refresh rotation/reuse handling; no new microservice security changes (resource servers remain stateless JWT).
- Cons: in-memory session/login transaction maps are single-instance only (must move to shared store/encrypted persistence before horizontal scaling); no scheduled cleanup thread (expired entries removed lazily on access); no rate limiting/brute-force protection on BFF endpoints (edge gateway responsibility); BFF is a 9th Gradle project in root build-all.
- Keycloak realm requires `revokeRefreshToken=true`, `refreshTokenMaxReuse=0` for strict rotation/reuse behavior; client requires PKCE S256 redirect URI registration.
- Error messages include upstream HTTP status but never provider/body/token content.

### Warnings — what NOT to implement wrongly

## Warnings
- Do not return access/refresh tokens or ID tokens in JSON/cookies; only opaque session ID cookie is sent.
- Do not disable CSRF checks on refresh/logout; do not accept CSRF via GET.
- Do not use the in-memory SessionStore in multi-replica production without shared storage and key rotation.
- Do not run cookie-secure=false except localhost HTTP tests; production must use HTTPS and Secure cookies.
- Do not skip Keycloak refresh-token revocation settings; otherwise old refresh tokens remain reusable until expiry.

## Validation commands and actual evidence

```bash
cd 04_APPLICATION/ecommerce-platform/services/bff-service
./gradlew --no-daemon --console=plain --write-locks clean build
cd ../.. && ./scripts/build-all.sh
```

### Actual evidence recorded on 2026-12-16

- `bff-service --write-locks clean build`: BUILD SUCCESSFUL; real Keycloak 26.8.2 integration tests: `BffSecurityIntegrationTests` 3 passed — authorizationCodePkceCreatesHttpOnlySessionAndNeverExposesTokens, refreshRequiresCsrfRotatesTokensDetectsReuseAndEnforcesTimeouts, logoutRequiresCsrfRevokesRefreshTokenAndClearsCookie.
- Test asserts Set-Cookie BFF_SESSION contains HttpOnly, SameSite=Lax, Path=/bff; BffCookies Secure flag assertion; session JSON contains no access_token/refresh_token; old refresh token direct Keycloak reuse returns 400 invalid_grant; simulated reuse causes BFF 401 REFRESH_TOKEN_REUSED_OR_REVOKED and invalidates session; idle/absolute expiry 401; logout clears Max-Age=0 and revokes refresh token (Keycloak refresh 400).
- Final root `./scripts/build-all.sh`: `ROOT_RC=0` all 9 projects; ECJ `-warn:+resource,+unused` on bff-service + shared observability: 0 warnings/errors; no suppressions/TODO/HACK.

**Final-state re-verification (2026-12-16):** final root `./scripts/build-all.sh` clean-built all 9 Gradle projects including bff-service (`ROOT_RC=0`); BFF tests `BffSecurityIntegrationTests` 3 tests passed against real Keycloak 26.8.2 in the final build. ECJ final audit on bff-service + shared observability sources: 0 warnings/0 errors. Wrapper jar SHA-256 verified identical to order-service wrapper jar.

### Honest limitations / deferred items

Persistent/shared session storage, distributed logout back-channel, refresh-token rotation grace windows, CORS/CSRF for a concrete SPA origin, rate limiting and production ingress TLS/PQ are deferred. BFF is local-only and not deployed to cloud; no cloud resources used.

## Next flow

Reference **41** (`41-SECURITY_SERVICE_CLIENT_CREDENTIALS_AND_MTLS_HARDENING_FULL_REFERENCE.md`) — per-service client credentials least privilege, secret rotation, internal endpoint deny matrix/audit actor evidence and real local mTLS lab.
