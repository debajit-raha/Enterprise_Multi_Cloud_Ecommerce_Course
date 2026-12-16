# 17 — analytics-service — Security Slice (OAuth2 Resource Server, Analytics Read Scope, Read-Only HTTP Boundary and RFC 9457 Security Errors) Full Reference

> **Reference order:** 17 of creation log (follow-up reference 09; first-slice references are 01–08)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/17-ANALYTICS-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Service:** `analytics-service`
> **Slice:** FOLLOW-UP UPDATE slice — OAuth2 resource-server security, JWT issuer/audience validation, `analytics.read` scope, deny-by-default read-only HTTP boundary (no write route) and RFC 9457 401/403 responses
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-16 (`./gradlew --write-locks clean build` passed; analytics + security/read-only tests all passed)
> **Predecessor references:** `08-ANALYTICS-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` (analytics first slice, immutable) and `16-NOTIFICATION-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (latest applied security reference)
> **Successor in follow-up queue:** `18-...` outbox Kafka relay/schema-compatibility slice (assign sequential number when created; no unnumbered/out-of-order references)
> **Purpose of this document:** provide the complete self-contained implementation and validation reference for the `analytics-service` security slice. It secures the analytics read-only query API with Spring Security OAuth2 resource-server JWT validation against a real local Keycloak 26.8.2 container, enforces `analytics.read` with deny-by-default, keeps the HTTP surface strictly read-only (all write attempts denied), and returns RFC 9457 Problem Details for 401/403 with correlation IDs. This is a new numbered reference; reference `08` remains immutable.
> **File status marking used by this reference:** Existing analytics-service files changed by this slice are `UPDATED`; new files are `NEW`; unchanged wrapper files are `COPIED`/`REFERENCE CHECK`; lockfiles are `GENERATED`. `gradle/libs.versions.toml` is unchanged by this slice because reference `10` already added the `spring-security-oauth2-resource-server` alias.
> **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later slice (for example `18-...` outbox Kafka relay slice); never overwrite this document or edit applied files for an unrelated feature slice.
> **Production deployment gate:** no deployment is allowed unless all applicable feature gates pass — unit/integration/contract/smoke/edge-case/chaos/black-box/complete HTTP flow tests with real local dependencies (PostgreSQL 18.7 and Keycloak 26.8.2 Testcontainers) — and a deployment report is generated showing PASS for every required check. A failed or skipped gate must produce a FAILED deployment report and block deployment. No production cloud claim is made from local database/Keycloak results; real AWS/cloud behavior, Flink deployment and production identity-provider federation require an approved cloud lab with account/region/budget.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 17)

**Analogy in plain words:** The manager dashboard key (analytics.read) opens only the glass viewing window; it cannot write on whiteboards. Only Flink/repository code writes read models.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Dashboard key | **analytics.read scope on GET analytics routes** | Only authorized readers see sales/order-rate/failure data. | Business metrics exposed. |
| Glass window only | **read-only HTTP API; deny write/unknown routes** | No client can mutate read models. | Fake reports/analytics corruption. |
| Validated filters | **parameter checks return 400 INVALID_REQUEST/MISSING_PARAMETER** | Protects DB and gives predictable errors. | Unbounded/invalid queries. |
| Safe errors | **Problem Details without internals/secrets** | Consistent denial format. | Leakage/confusion. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply analytics SecurityConfig/error handlers/test updates. | Protects analytics query API. | Build passes. |
| 2 | Run analytics tests with real Keycloak + PostgreSQL 18.7. | Proves audience/scope, read-only boundary and validation. | Analytics tests PASSED. |
| 3 | Try POST/PUT/DELETE with valid analytics.read token. | Confirms no write route. | 403/405 denied. |
| 4 | Query without token/wrong audience/wrong scope. | Verifies 401/403 cases. | 401/403 as expected. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/analytics-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Validate JWT issuer/audience"]:::security
    S2["2. Require analytics.read on GET analytics endpoints"]:::security
    S3["3. Deny POST/PUT/DELETE and unknown routes"]:::security
    S4["4. Validate query params/ranges"]:::verify
    S5["5. Real Keycloak/Postgres tests prove read-only boundary"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Why this is a follow-up slice on an applied service

`analytics-service` first slice was applied and validated from reference `08`. Per the immutability
rule, reference `08` and its files are not overwritten; this new numbered reference documents the
complete security update slice and exactly which files are `UPDATED`/`NEW`.

## Analytics-specific security notes (validated)

1. **Strictly read-only HTTP boundary preserved:** analytics read models are written only by Flink
   projection jobs (separate streaming slice). `SecurityConfig` permits only GET
   `/v1/analytics/sales-summary`, `/v1/analytics/order-rate` and `/v1/analytics/failures` with
   `analytics.read`; `anyRequest().denyAll()` blocks every write method. Integration tests verify
   anonymous POST -> `401 UNAUTHENTICATED`, authenticated POST/PUT/DELETE -> `403 FORBIDDEN` with
   `FORBIDDEN` Problem Details code, and existing analytics query/aggregation behavior is unchanged.
2. **Least-privilege read scope:** only `SCOPE_analytics.read` can query read models. This aligns
   with roles `auditor`/`ops` in `SECURITY_AND_INGRESS.md`; no write scope is exposed over HTTP.
3. **No projection misuse boundary changed:** no outbox, no Kafka producer/consumer, no HTTP write
   API; Flink remains the sole projection-owner boundary. Security filter rejects before query
   validation/controller mapping for unauthenticated/unauthorized calls.
4. **Problem Details security responses:** `RestAuthenticationEntryPoint` emits
   `401 UNAUTHENTICATED`; `RestAccessDeniedHandler` emits `403 FORBIDDEN`; all use
   `application/problem+json`, include request instance and `correlationId`, and contain no analytics
   data or token contents. Handlers wrap `response.getOutputStream()` in try-with-resources for
   clean ECJ resource analysis without suppressions.
5. **Real local identity provider, not a mock:** integration tests run the pinned official Keycloak
   image `quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406`
   in `start-dev` mode and configure realm `analytics-proof`, client `analytics-service` (audience
   mapper `analytics-service`), client `other-client` (wrong-audience test), client scope
   `analytics.read`, and users `analytics_reader` (`analytics.read`) and `analytics_limited` (no
   analytics scope). Tokens use the real OIDC password grant.
6. **Loopback binding is required for HTTP Keycloak 26 dev mode:** Keycloak treats non-loopback
   requests as requiring HTTPS. The test container binds container port `8080` to `127.0.0.1` via
   `withCreateContainerCmdModifier` + `PortBinding(Ports.Binding.bindIp("127.0.0.1"), ...)`. The
   returned container is assigned in the static initializer to avoid ignoring an AutoCloseable
   result (ECJ `-warn:+resource,+unused` reports 0 warnings). Wait strategy uses the real Keycloak
   startup log line `Listening on: http://0.0.0.0:8080` with a 120s timeout.
7. **Issuer normalization:** `SecurityConfig.jwtDecoder` strips a trailing slash from the configured
   issuer, uses `JwtValidators.createDefaultWithIssuer(normalizedIssuer)` (timestamp + issuer) and a
   custom audience validator requiring configured `audience` (`analytics-service`) in `aud`. JWKS
   is loaded from `<issuer>/protocol/openid-connect/certs`.
8. **Stateless / no resource suppressions:** CSRF disabled only for this stateless bearer-token
   API, sessions `STATELESS`; no cookies/login form/Basic; no `@SuppressWarnings("resource")`;
   ECJ `-warn:+resource,+unused` reports 0 warnings on analytics-service main + test sources.
9. **Existing analytics behavior preserved:** existing 3 integration tests now send bearer tokens
   for reads and still pass; write-method loop now expects authenticated `403 FORBIDDEN` instead of
   old unauthenticated 405 and still proves the read-only boundary.

## Scope of this security slice

Implemented:

- OAuth2 resource server with JWT verification (JWKS), issuer and audience validation.
- Scope-based authorization: `analytics.read`; deny-by-default; read-only HTTP surface.
- RFC 9457 `401 UNAUTHENTICATED` / `403 FORBIDDEN` with correlation ID.
- Real Keycloak Testcontainers + integration test: no token, malformed token, wrong audience,
  token without analytics.read -> 403, reader sales-summary/order-rate/failures allowed (and
  validation/missing-parameter behavior preserved for authorized callers), POST without token -> 401,
  authenticated POST/PUT/DELETE -> 403, public health without token.
- README security/local Keycloak/manual smoke + denied-write proofs.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- Outbox Kafka relay/schema-compatibility slices (`18+`) and Flink job implementation/deployment.
- Production IdP federation, BFF cookies/refresh-token flow, mTLS/service mesh, WAF, PQC/TLS lab,
  Vault/Terraform/IaC, cloud deployment, full OpenAPI contract tests, chaos/black-box deployment
  suite and deployment report generation.

## Absolute base path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All files below are under `$APP_ROOT`. Every heading gives workspace-root-relative and
application-repository-relative paths.

## File tree for this update slice (status-marked)

Status legend: `NEW` created by this slice; `UPDATED` existing applied file changed by this slice;
`COPIED` unchanged copied wrapper; `GENERATED` Gradle lockfile; `REFERENCE CHECK` unchanged.

```text
04_APPLICATION/ecommerce-platform/
└── services/
    └── analytics-service/
        ├── build.gradle                           # UPDATED: + OAuth2 resource server starter
        ├── README.md                              # UPDATED: security + read-only boundary + local Keycloak
        ├── src/main/resources/
        │   └── application.yml                    # UPDATED: ecommerce.security issuer-uri/audience
        ├── src/main/java/com/example/ecommerce/analytics/
        │   ├── config/
        │   │   └── SecurityConfig.java            # NEW
        │   └── web/
        │       ├── RestAuthenticationEntryPoint.java # NEW
        │       └── RestAccessDeniedHandler.java      # NEW
        ├── src/test/java/com/example/ecommerce/analytics/
        │   └── AnalyticsServiceIntegrationTests.java # UPDATED: Keycloak + security test + auth headers
        ├── gradlew / gradlew.bat / gradle-wrapper.jar # COPIED unchanged
        ├── gradle/wrapper/gradle-wrapper.properties   # REFERENCE CHECK unchanged
        ├── gradle.lockfile                            # GENERATED by --write-locks
        └── settings-gradle.lockfile                   # GENERATED by --write-locks
```

Unchanged files from reference `08` (not modified by this slice): `AnalyticsServiceApplication.java`,
`AnalyticsController.java`, `FailuresResponse.java`, `OrderRateResponse.java`,
`ProblemDetailsExceptionHandler.java`, `SalesSummaryResponse.java`, `FailureSignal.java`,
`OrderRateBucket.java`, `SalesDaily.java`, `AnalyticsRepository.java`,
`JdbcAnalyticsRepository.java`, `AnalyticsQueryService.java`, `CorrelationIdFilter.java`,
`PlatformHealthController.java`, `application-local.yml`, `V1__create_analytics_read_models.sql`,
`settings.gradle`, `Dockerfile`, wrapper files, and shared `gradle/libs.versions.toml` (alias already
introduced by reference `10`).

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/analytics-service/build.gradle` | UPDATED | Adds `implementation libs.spring.security.oauth2.resource.server` (alias already added by reference 10) so analytics-service is an OAuth2 resource server. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.security.issuer-uri` (`OAUTH_ISSUER_URI`, default local Keycloak `analytics-proof` realm URL) and `ecommerce.security.audience` (`OAUTH_AUDIENCE`, default `analytics-service`). |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/SecurityConfig.java` | NEW | Stateless Spring Security filter chain: public health/info, `analytics.read` for sales-summary/order-rate/failures GETs, deny-all fallback (read-only HTTP boundary, no write routes), JWT decoder with issuer + audience validation, RFC 9457 entry point/access-denied handlers. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/RestAuthenticationEntryPoint.java` | NEW | Returns `401 UNAUTHENTICATED` Problem Details with correlation ID for missing/invalid/expired/wrong-audience JWT; writes ServletOutputStream in try-with-resources; never includes analytics data or token contents. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/RestAccessDeniedHandler.java` | NEW | Returns `403 FORBIDDEN` Problem Details with correlation ID when authenticated principal lacks required scope or attempts a non-allowed method; writes ServletOutputStream in try-with-resources; never includes analytics data. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/test/java/com/example/ecommerce/analytics/AnalyticsServiceIntegrationTests.java` | UPDATED | Adds real Keycloak 26.8.2 Testcontainer (loopback-bound port via static block field reassignment), realm/client/scope/users, bearer headers on existing analytics query tests, write-method expectations updated to 403 FORBIDDEN, and security test for 401/403/audience/scope/read-only/public health. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/README.md` | UPDATED | Documents scope rules, read-only HTTP boundary, issuer/audience env vars, local PostgreSQL/Keycloak run, authenticated smoke and denied write calls. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradlew` | COPIED | Gradle wrapper Unix script unchanged from reference 08. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradlew.bat` | COPIED | Gradle wrapper Windows script unchanged. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar unchanged binary. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradle/wrapper/gradle-wrapper.properties` | REFERENCE CHECK | Gradle 9.9.4 wrapper pin unchanged. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradle.lockfile` | GENERATED | Updated dependency lock file produced by `--write-locks` after adding OAuth2 resource server starter. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/settings-gradle.lockfile` | GENERATED | Settings/buildscript lock file produced by `--write-locks` (verified unchanged state). |

---

# 2. Updated build, runtime and documentation files

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/build.gradle`

Full path from application repository root:
`services/analytics-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Analytics bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.security.oauth2.resource.server
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/application.yml`

Full path from application repository root:
`services/analytics-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: analytics-service
  main:
    banner-mode: "off"
  profiles:
    default: local
  lifecycle:
    timeout-per-shutdown-phase: 20s
  web:
    error:
      include-message: never
      include-stacktrace: never
      include-binding-errors: never
      include-exception: false
  datasource:
    url: ${DB_URL:jdbc:postgresql://localhost:5432/analytics}
    username: ${DB_USERNAME:analytics}
    password: ${DB_PASSWORD:analytics}
    hikari:
      maximum-pool-size: 10
      connection-timeout: 3000
  flyway:
    enabled: true
    locations: classpath:db/migration
    baseline-on-migrate: false

server:
  port: 8080
  shutdown: graceful

management:
  endpoints:
    web:
      exposure:
        include: health,info
  endpoint:
    health:
      probes:
        enabled: true
      show-details: never
  info:
    env:
      enabled: true

info:
  app:
    name: analytics-service
    description: Analytics bounded context read-only query service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/analytics-proof}
    audience: ${OAUTH_AUDIENCE:analytics-service}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/README.md`

Full path from application repository root:
`services/analytics-service/README.md`

```markdown
# analytics-service — Analytics bounded context

Bounded implementation slice for Analytics as a **read-only query service** over PostgreSQL
read models with OAuth2 resource-server security.

## Flink boundary (important)

`analytics-service` is NOT the projection writer and is NOT a Kafka consumer in the Flink profile.
Flink jobs (`sales-daily-v1`, `order-rate-v1`, `failure-signals-v1`) own projection writes to the
read-model tables in the production target architecture (ADR-0016). This slice provides:

- Flyway-managed read-model schema (`sales_daily`, `order_rate`, `failure_signals`)
- read-only query API secured by `analytics.read`
- integration tests that insert synthetic projection rows directly to simulate Flink output
- no HTTP write API, no outbox, no Kafka producer/consumer

The Flink job implementation and deployment are a separate streaming slice and are not claimed as
implemented here.

## Read API

- `GET /v1/analytics/sales-summary?from=YYYY-MM-DD&to=YYYY-MM-DD&currency=USD`
- `GET /v1/analytics/order-rate?from=ISO-INSTANT&to=ISO-INSTANT`
- `GET /v1/analytics/failures?from=YYYY-MM-DD&to=YYYY-MM-DD&source=PAYMENT`
  (`source` optional: `PAYMENT`, `INVOICE`, `INVENTORY`)

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- All three `/v1/analytics/*` GET endpoints require `SCOPE_analytics.read`.
- Every other route and HTTP method (including POST/PUT/DELETE on analytics paths) is denied by
  default (`anyRequest().denyAll()`); anonymous write attempts get `401 UNAUTHENTICATED`,
  authenticated write attempts get `403 FORBIDDEN`.
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/analytics-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `analytics-service`). Tokens must
  contain the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope or
  denied write method returns `403 FORBIDDEN`; both include the request correlation ID.

Out of scope: Flink job code, Kafka consumption, scheduled projection rebuild, list pagination beyond
bounded date/time ranges, production IdP federation, BFF cookies/refresh-token flow, mTLS/service
mesh, WAF, PQC/TLS lab, Vault/Terraform/IaC, cloud deployment and Docker image digest pinning.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-analytics-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=analytics \
  -e POSTGRES_USER=analytics \
  -e POSTGRES_PASSWORD=analytics \
  postgres:18.7
```

Start Keycloak on loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-analytics-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `analytics-proof`, public client `analytics-service` with
audience mapper `analytics-service`, optional scope `analytics.read`, and synthetic users
`analytics_reader` (`analytics.read`) and `analytics_limited` (no analytics scope).

Run the service:

```bash
cd services/analytics-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/analytics-proof \
OAUTH_AUDIENCE=analytics-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/analytics \
./gradlew --no-daemon bootRun
```

Smoke query with a bearer token carrying `analytics.read` for `analytics_reader`:

```bash
TOKEN='<access-token>'
curl -i 'http://localhost:8080/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD' \
  -H "Authorization: Bearer $TOKEN"

curl -i 'http://localhost:8080/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD'
# -> 401 UNAUTHENTICATED Problem Details without Authorization

curl -i -X POST 'http://localhost:8080/v1/analytics/sales-summary' \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{}'
# -> 403 FORBIDDEN (read-only service)

curl -i http://localhost:8080/health/live
# -> 200 with no token
```

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.
```

---

# 3. New security Java files

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/SecurityConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/SecurityConfig.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/config/SecurityConfig.java`

```java
package com.example.ecommerce.analytics.config;

import com.example.ecommerce.analytics.web.RestAccessDeniedHandler;
import com.example.ecommerce.analytics.web.RestAuthenticationEntryPoint;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.core.OAuth2Error;
import org.springframework.security.oauth2.core.OAuth2TokenValidator;
import org.springframework.security.oauth2.core.OAuth2TokenValidatorResult;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtValidators;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
@EnableWebSecurity
public class SecurityConfig {
    @Bean
    SecurityFilterChain securityFilterChain(
            HttpSecurity http,
            RestAuthenticationEntryPoint authenticationEntryPoint,
            RestAccessDeniedHandler accessDeniedHandler) throws Exception {
        http
                .csrf(AbstractHttpConfigurer::disable)
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(authorize -> authorize
                        .requestMatchers("/health/live", "/health/ready", "/actuator/info").permitAll()
                        .requestMatchers(HttpMethod.GET, "/v1/analytics/sales-summary")
                        .hasAuthority("SCOPE_analytics.read")
                        .requestMatchers(HttpMethod.GET, "/v1/analytics/order-rate")
                        .hasAuthority("SCOPE_analytics.read")
                        .requestMatchers(HttpMethod.GET, "/v1/analytics/failures")
                        .hasAuthority("SCOPE_analytics.read")
                        .anyRequest().denyAll())
                .exceptionHandling(exceptions -> exceptions
                        .authenticationEntryPoint(authenticationEntryPoint)
                        .accessDeniedHandler(accessDeniedHandler))
                .oauth2ResourceServer(oauth2 -> oauth2
                        .jwt(Customizer.withDefaults())
                        .authenticationEntryPoint(authenticationEntryPoint)
                        .accessDeniedHandler(accessDeniedHandler));
        return http.build();
    }

    @Bean
    JwtDecoder jwtDecoder(
            @Value("${ecommerce.security.issuer-uri}") String issuerUri,
            @Value("${ecommerce.security.audience}") String audience) {
        String normalizedIssuer = issuerUri.endsWith("/")
                ? issuerUri.substring(0, issuerUri.length() - 1) : issuerUri;
        String jwkSetUri = normalizedIssuer + "/protocol/openid-connect/certs";
        NimbusJwtDecoder decoder = NimbusJwtDecoder.withJwkSetUri(jwkSetUri).build();
        OAuth2TokenValidator<Jwt> issuerValidator = JwtValidators.createDefaultWithIssuer(normalizedIssuer);
        OAuth2TokenValidator<Jwt> audienceValidator = jwt -> {
            if (jwt.getAudience() != null && jwt.getAudience().contains(audience)) {
                return OAuth2TokenValidatorResult.success();
            }
            return OAuth2TokenValidatorResult.failure(
                    new OAuth2Error("invalid_token", "The required audience is missing", null));
        };
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(issuerValidator, audienceValidator));
        return decoder;
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/RestAuthenticationEntryPoint.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/RestAuthenticationEntryPoint.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/RestAuthenticationEntryPoint.java`

```java
package com.example.ecommerce.analytics.web;

import jakarta.servlet.ServletOutputStream;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ProblemDetail;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;

@Component
public class RestAuthenticationEntryPoint implements AuthenticationEntryPoint {
    private final ObjectMapper objectMapper;

    public RestAuthenticationEntryPoint(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public void commence(
            HttpServletRequest request,
            HttpServletResponse response,
            AuthenticationException authException) throws IOException {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(
                HttpStatus.UNAUTHORIZED, "Authentication is required to access this resource");
        problem.setTitle("Unauthorized");
        problem.setInstance(URI.create(request.getRequestURI()));
        problem.setProperty("code", "UNAUTHENTICATED");
        problem.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        response.setStatus(HttpStatus.UNAUTHORIZED.value());
        response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE);
        try (ServletOutputStream outputStream = response.getOutputStream()) {
            objectMapper.writeValue(outputStream, problem);
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/RestAccessDeniedHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/RestAccessDeniedHandler.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/RestAccessDeniedHandler.java`

```java
package com.example.ecommerce.analytics.web;

import jakarta.servlet.ServletOutputStream;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ProblemDetail;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.web.access.AccessDeniedHandler;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;

@Component
public class RestAccessDeniedHandler implements AccessDeniedHandler {
    private final ObjectMapper objectMapper;

    public RestAccessDeniedHandler(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public void handle(
            HttpServletRequest request,
            HttpServletResponse response,
            AccessDeniedException accessDeniedException) throws IOException {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(
                HttpStatus.FORBIDDEN, "The authenticated principal lacks the required scope");
        problem.setTitle("Forbidden");
        problem.setInstance(URI.create(request.getRequestURI()));
        problem.setProperty("code", "FORBIDDEN");
        problem.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        response.setStatus(HttpStatus.FORBIDDEN.value());
        response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE);
        try (ServletOutputStream outputStream = response.getOutputStream()) {
            objectMapper.writeValue(outputStream, problem);
        }
    }
}
```

---

# 4. Updated integration test (complete file)

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/test/java/com/example/ecommerce/analytics/AnalyticsServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/test/java/com/example/ecommerce/analytics/AnalyticsServiceIntegrationTests.java`

Full path from application repository root:
`services/analytics-service/src/test/java/com/example/ecommerce/analytics/AnalyticsServiceIntegrationTests.java`

```java
package com.example.ecommerce.analytics;

import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class AnalyticsServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "analytics-proof";
    private static final String AUDIENCE = "analytics-service";

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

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
    static String readerToken;
    static String limitedToken;
    static String wrongAudienceToken;

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        POSTGRES.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "analytics.read");
        createClient(adminAccessToken, AUDIENCE, true, List.of("analytics.read"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "analytics_reader", "reader-pass");
        createUser(adminAccessToken, "analytics_limited", "limited-pass");
        readerToken = passwordToken(AUDIENCE, "analytics_reader", "reader-pass",
                "openid analytics.read");
        limitedToken = passwordToken(AUDIENCE, "analytics_limited", "limited-pass", "openid");
        wrongAudienceToken = passwordToken("other-client", "analytics_reader", "reader-pass", "openid");
    }

    @DynamicPropertySource
    static void datasourceAndSecurityProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @BeforeEach
    void seedReadModels() {
        jdbcTemplate.update("DELETE FROM sales_daily");
        jdbcTemplate.update("DELETE FROM order_rate");
        jdbcTemplate.update("DELETE FROM failure_signals");
        jdbcTemplate.update("""
                INSERT INTO sales_daily (day, currency, order_count, gross_minor, updated_at)
                VALUES (DATE '2026-12-14', 'USD', 2, 5000, TIMESTAMPTZ '2026-12-14T23:00:00Z'),
                       (DATE '2026-12-15', 'USD', 3, 7500, TIMESTAMPTZ '2026-12-15T23:00:00Z'),
                       (DATE '2026-12-15', 'EUR', 1, 1000, TIMESTAMPTZ '2026-12-15T23:00:00Z')
                """);
        jdbcTemplate.update("""
                INSERT INTO order_rate (minute, order_count, updated_at)
                VALUES (TIMESTAMPTZ '2026-12-15T12:00:00Z', 1, TIMESTAMPTZ '2026-12-15T12:01:00Z'),
                       (TIMESTAMPTZ '2026-12-15T12:01:00Z', 2, TIMESTAMPTZ '2026-12-15T12:02:00Z'),
                       (TIMESTAMPTZ '2026-12-15T13:00:00Z', 5, TIMESTAMPTZ '2026-12-15T13:01:00Z')
                """);
        jdbcTemplate.update("""
                INSERT INTO failure_signals (day, source, reason_code, failure_count, updated_at)
                VALUES (DATE '2026-12-15', 'PAYMENT', 'PROVIDER_DECLINED', 2, TIMESTAMPTZ '2026-12-15T12:00:00Z'),
                       (DATE '2026-12-15', 'INVOICE', 'MAGIC_BYTES_MISMATCH', 1, TIMESTAMPTZ '2026-12-15T12:00:00Z'),
                       (DATE '2026-12-14', 'PAYMENT', 'PROVIDER_DECLINED', 1, TIMESTAMPTZ '2026-12-14T12:00:00Z')
                """);
    }

    @Test
    void readOnlyAnalyticsQueriesReturnAggregatedReadModels() throws Exception {
        HttpResponse<String> sales = get(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD");
        assertEquals(200, sales.statusCode(), sales.body());
        assertEquals(5, ((Number) JsonPath.read(sales.body(), "$.totalOrderCount")).intValue());
        assertEquals(12500, ((Number) JsonPath.read(sales.body(), "$.totalGrossMinor")).intValue());
        assertEquals(2, ((List<?>) JsonPath.read(sales.body(), "$.days")).size());
        assertEquals("2026-12-14", JsonPath.read(sales.body(), "$.days[0].day"));
        assertEquals(7500, ((Number) JsonPath.read(sales.body(), "$.days[1].grossMinor")).intValue());
        assertEquals("USD", JsonPath.read(sales.body(), "$.currency"));

        HttpResponse<String> eurSales = get(
                "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=EUR");
        assertEquals(200, eurSales.statusCode(), eurSales.body());
        assertEquals(1, ((Number) JsonPath.read(eurSales.body(), "$.totalOrderCount")).intValue());
        assertEquals(1000, ((Number) JsonPath.read(eurSales.body(), "$.totalGrossMinor")).intValue());

        HttpResponse<String> rate = get(
                "/v1/analytics/order-rate?from=2026-12-15T12:00:00Z&to=2026-12-15T12:01:00Z");
        assertEquals(200, rate.statusCode(), rate.body());
        assertEquals(3, ((Number) JsonPath.read(rate.body(), "$.totalOrderCount")).intValue());
        assertEquals(2, ((List<?>) JsonPath.read(rate.body(), "$.buckets")).size());
        assertEquals(2, ((Number) JsonPath.read(rate.body(), "$.buckets[1].orderCount")).intValue());

        HttpResponse<String> failures = get(
                "/v1/analytics/failures?from=2026-12-14&to=2026-12-15");
        assertEquals(200, failures.statusCode(), failures.body());
        assertEquals(4, ((Number) JsonPath.read(failures.body(), "$.totalFailures")).intValue());
        assertEquals(3, ((List<?>) JsonPath.read(failures.body(), "$.signals")).size());

        HttpResponse<String> paymentFailures = get(
                "/v1/analytics/failures?from=2026-12-14&to=2026-12-15&source=payment");
        assertEquals(200, paymentFailures.statusCode(), paymentFailures.body());
        assertEquals(3, ((Number) JsonPath.read(paymentFailures.body(), "$.totalFailures")).intValue());
        assertEquals("PAYMENT", JsonPath.read(paymentFailures.body(), "$.source"));
    }

    @Test
    void emptyReadModelsReturnZeroTotals() throws Exception {
        jdbcTemplate.update("DELETE FROM sales_daily");
        HttpResponse<String> sales = get(
                "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=GBP");
        assertEquals(200, sales.statusCode(), sales.body());
        assertEquals(0, ((Number) JsonPath.read(sales.body(), "$.totalOrderCount")).intValue());
        assertEquals(0, ((Number) JsonPath.read(sales.body(), "$.totalGrossMinor")).intValue());
        assertEquals(0, ((List<?>) JsonPath.read(sales.body(), "$.days")).size());
    }

    @Test
    void validationNoWriteEndpointsAndHealthContractsWork() throws Exception {
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/sales-summary?from=bad&to=2026-12-15&currency=USD").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-14&currency=USD").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=usd").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/failures?from=2026-12-15&to=2026-12-15&source=UNKNOWN").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/analytics/order-rate?from=2026-12-01T00:00:00Z&to=2026-12-15T00:00:00Z").body(),
                "$.code"));
        HttpResponse<String> missingParam = get("/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15");
        assertEquals(400, missingParam.statusCode(), missingParam.body());
        assertEquals("MISSING_PARAMETER", JsonPath.read(missingParam.body(), "$.code"));

        for (String method : List.of("POST", "PUT", "DELETE")) {
            HttpRequest.Builder builder = HttpRequest.newBuilder()
                    .uri(URI.create("http://localhost:" + port + "/v1/analytics/sales-summary"))
                    .header("Content-Type", "application/json")
                    .header("Authorization", "Bearer " + readerToken)
                    .timeout(Duration.ofSeconds(5));
            if ("POST".equals(method)) {
                builder.POST(HttpRequest.BodyPublishers.ofString("{}"));
            } else if ("PUT".equals(method)) {
                builder.PUT(HttpRequest.BodyPublishers.ofString("{}"));
            } else {
                builder.DELETE();
            }
            HttpResponse<String> response = client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
            assertEquals(403, response.statusCode(), method + " body=" + response.body());
            assertEquals("FORBIDDEN", JsonPath.read(response.body(), "$.code"));
        }

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("analytics-service"));
        assertNotNull(live.headers().firstValue("X-Correlation-Id").orElse(null));
    }


    @Test
    void securityEnforcesJwtAudienceScopeAndKeepsAnalyticsReadOnlyBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port
                        + "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> limited = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD", limitedToken);
        assertEquals(403, limited.statusCode(), limited.body());
        assertEquals("FORBIDDEN", JsonPath.read(limited.body(), "$.code"));

        HttpResponse<String> sales = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD", readerToken);
        assertEquals(200, sales.statusCode(), sales.body());
        assertEquals(12500, ((Number) JsonPath.read(sales.body(), "$.totalGrossMinor")).intValue());

        HttpResponse<String> failures = getWithToken(
                "/v1/analytics/failures?from=2026-12-14&to=2026-12-15", readerToken);
        assertEquals(200, failures.statusCode(), failures.body());
        HttpResponse<String> rate = getWithToken(
                "/v1/analytics/order-rate?from=2026-12-15T12:00:00Z&to=2026-12-15T13:00:00Z", readerToken);
        assertEquals(200, rate.statusCode(), rate.body());

        HttpResponse<String> missingParam = getWithToken(
                "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15", readerToken);
        assertEquals(400, missingParam.statusCode(), missingParam.body());
        assertEquals("MISSING_PARAMETER", JsonPath.read(missingParam.body(), "$.code"));

        HttpResponse<String> postWithoutToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/analytics/sales-summary"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{}"))
                .build());
        assertEquals(401, postWithoutToken.statusCode(), postWithoutToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(postWithoutToken.body(), "$.code"));

        HttpResponse<String> postWithReader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/analytics/sales-summary"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{}"))
                .build());
        assertEquals(403, postWithReader.statusCode(), postWithReader.body());
        assertEquals("FORBIDDEN", JsonPath.read(postWithReader.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, readerToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }

    private static HttpResponse<String> send(HttpRequest request) throws Exception {
        try (HttpClient staticClient = HttpClient.newHttpClient()) {
            return staticClient.send(request, HttpResponse.BodyHandlers.ofString());
        }
    }
    private static String keycloakBase() {
        return "http://127.0.0.1:" + KEYCLOAK.getMappedPort(8080);
    }

    private static HttpResponse<String> sendStatic(HttpRequest request) throws Exception {
        try (HttpClient staticClient = HttpClient.newHttpClient()) {
            return staticClient.send(request, HttpResponse.BodyHandlers.ofString());
        }
    }

    private static String masterAdminToken() throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/master/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "grant_type=password&client_id=admin-cli&username=admin&password=admin"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static void createRealm(String token) throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "{\"realm\":\"" + REALM + "\",\"enabled\":true}"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClientScope(String token, String scopeName) throws Exception {
        String body = """
                {"name":"%s","description":"Analytics API scope %s","protocol":"openid-connect",
                 "attributes":{"include.in.token.scope":"true","display.on.consent.screen":"false"}}
                """.formatted(scopeName, scopeName);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/client-scopes"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClient(
            String token, String clientId, boolean withAudience, List<String> optionalScopes)
            throws Exception {
        String scopesJson = optionalScopes.stream()
                .map(scope -> "\"" + scope + "\"")
                .collect(java.util.stream.Collectors.joining(","));
        String mappers = withAudience
                ? """
                  "protocolMappers":[
                   {"name":"analytics-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}}
                  ],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mappers);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/clients"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createUser(String token, String username, String password) throws Exception {
        String body = """
                {"username":"%s","enabled":true,"email":"%s@example.invalid",
                 "firstName":"Synthetic","lastName":"User","emailVerified":true,
                 "credentials":[{"type":"password","value":"%s","temporary":false}]}
                """.formatted(username, username, password);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/users"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static String passwordToken(
            String clientId, String username, String password, String scope) throws Exception {
        String form = "grant_type=password&client_id=" + encode(clientId)
                + "&username=" + encode(username)
                + "&password=" + encode(password)
                + "&scope=" + encode(scope);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

}
```

---

# 5. Environment, commands and validation

## Real local dependency images (pinned)

```text
postgres:18.7
quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406
```

Keycloak runs `start-dev` with loopback port binding; PostgreSQL 18.7 runs via Testcontainers.
Both are real local services used by integration tests (no mocks).

## Run tests/build in temporary copy or after applying

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/analytics-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

Expected analytics-service test output after applying this slice:

```text
BUILD SUCCESSFUL
AnalyticsServiceIntegrationTests > readOnlyAnalyticsQueriesReturnAggregatedReadModels() PASSED
AnalyticsServiceIntegrationTests > emptyReadModelsReturnZeroTotals() PASSED
AnalyticsServiceIntegrationTests > validationNoWriteEndpointsAndHealthContractsWork() PASSED
AnalyticsServiceIntegrationTests > securityEnforcesJwtAudienceScopeAndKeepsAnalyticsReadOnlyBoundary() PASSED
```

Root validation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all 8 services build and test successfully with all eight services now protected by OAuth2
resource-server security. Note that root scripts start real Docker dependencies and may take several
minutes; all mandatory gates must pass before deployment is allowed.

Static diagnostics validation performed in temporary copy:

- Eclipse ECJ `-warn:+resource,+unused` on analytics-service main + test sources: 0 warnings.
- No `@SuppressWarnings("resource")` used anywhere.
- Build/test validated in temporary copy with all 8 services; root `build-all.sh` passed.

## Manual local run and authenticated HTTP flow

Start PostgreSQL:

```bash
docker run --rm -d --name ecom-analytics-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=analytics \
  -e POSTGRES_USER=analytics \
  -e POSTGRES_PASSWORD=analytics \
  postgres:18.7
```

Start Keycloak on loopback HTTP:

```bash
docker run --rm -d --name ecom-analytics-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

Configure realm `analytics-proof`, public client `analytics-service` with audience mapper
`analytics-service`, optional scope `analytics.read`, and synthetic users
`analytics_reader`/`analytics_limited` as in the integration test. Obtain a token:

```bash
TOKEN=$(curl -s -X POST \
  http://127.0.0.1:18080/realms/analytics-proof/protocol/openid-connect/token \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=password' \
  --data-urlencode 'client_id=analytics-service' \
  --data-urlencode 'username=analytics_reader' \
  --data-urlencode 'password=reader-pass' \
  --data-urlencode 'scope=openid analytics.read' | jq -r .access_token)
```

Run service:

```bash
cd "$APP_ROOT/services/analytics-service"
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/analytics-proof \
OAUTH_AUDIENCE=analytics-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/analytics \
./gradlew --no-daemon bootRun
```

Authenticated and negative smoke calls:

```bash
curl -i 'http://localhost:8080/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD' \
  -H "Authorization: Bearer $TOKEN"

curl -i 'http://localhost:8080/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD'
# 401 UNAUTHENTICATED Problem Details

curl -i -X POST 'http://localhost:8080/v1/analytics/sales-summary' \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{}'
# 403 FORBIDDEN (read-only service)

curl -i http://localhost:8080/health/live
# 200 without token
```

Cleanup:

```bash
docker rm -f ecom-analytics-postgres ecom-analytics-keycloak
```

## Deployment report gate

For real deployment, the deployment report must be generated only from executed checks and must
record PASS/FAIL for every required category: unit, integration, contract, smoke, complete HTTP
flow, edge case, chaos/failure injection and black-box tests. Any failure or skipped mandatory check
must mark the deployment report FAILED and block deployment. Local PostgreSQL/Keycloak validation is
a pre-deployment prerequisite, not a cloud deployment result.

## Follow-up queue

This slice is `17`, completing the security-slice sequence for all eight services. Next references
are outbox Kafka relay/schema-compatibility slices (`18+`, one new `.md` per applicable service in
service order when reached) and remaining deferred slices. No applied slice may be overwritten;
create a new numbered reference `.md` each time.
