# 15 — audit-service — Security Slice (OAuth2 Resource Server, Audit Read Scope, Read-Only HTTP Boundary and RFC 9457 Security Errors) Full Reference

> **Reference order:** 15 of creation log (follow-up reference 07; first-slice references are 01–08)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/15-AUDIT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Service:** `audit-service`
> **Slice:** FOLLOW-UP UPDATE slice — OAuth2 resource-server security, JWT issuer/audience validation, `audit.read` scope, deny-by-default read-only HTTP boundary (no write route) and RFC 9457 401/403 responses
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build` passed; audit + security/read-only-boundary tests all passed)
> **Predecessor references:** `06-AUDIT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` (audit first slice, immutable) and `14-INVOICE-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (latest applied security reference)
> **Successor in follow-up queue:** `16-NOTIFICATION-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** provide the complete self-contained implementation and validation reference for the `audit-service` security slice. It secures the audit query API with Spring Security OAuth2 resource-server JWT validation against a real local Keycloak 26.8.2 container, enforces `audit.read` with deny-by-default, keeps the HTTP surface strictly read-only (all write attempts denied and no audit row written over HTTP), and returns RFC 9457 Problem Details for 401/403 with correlation IDs. This is a new numbered reference; reference `06` remains immutable.
> **File status marking used by this reference:** Existing audit-service files changed by this slice are `UPDATED`; new files are `NEW`; unchanged wrapper files are `COPIED`/`REFERENCE CHECK`; lockfiles are `GENERATED`. `gradle/libs.versions.toml` is unchanged by this slice because reference `10` already added the `spring-security-oauth2-resource-server` alias.
> **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later slice (for example `16-NOTIFICATION-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`); never overwrite this document or edit applied files for an unrelated feature slice.
> **Production deployment gate:** no deployment is allowed unless all applicable feature gates pass — unit/integration/contract/smoke/edge-case/chaos/black-box/complete HTTP flow tests with real local dependencies (PostgreSQL 18.7 and Keycloak 26.8.2 Testcontainers) — and a deployment report is generated showing PASS for every required check. A failed or skipped gate must produce a FAILED deployment report and block deployment. No production cloud claim is made from local database/Keycloak results; real AWS/cloud behavior and production identity-provider federation require an approved cloud lab with account/region/budget.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 15)

**Analogy in plain words:** The archive room gives out a reading pass (audit.read) only; there is no eraser and no intake window on the public side. Records arrive through the internal mailroom only, and readers page through records with a bookmark.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Reading pass | **audit.read scope required for GET records/detail** | Only authorized readers view audit entries. | Confidential audit data exposed. |
| No eraser or intake window | **anyRequest denyAll; no HTTP write endpoint** | HTTP clients cannot create/update/delete audit records. | Audit tampering/fabrication. |
| Bookmark paging | **cursor pagination + filters; validation errors 400** | Safe efficient read access with clear error codes. | Broken/unsafe pagination. |
| Secret-safe errors | **Problem Details via rest handlers** | Consistent denial without internals. | Information leakage. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply audit SecurityConfig/error handlers/test updates. | Adds OAuth2 read-only boundary. | Build passes. |
| 2 | Run audit tests with real Keycloak + PostgreSQL 18.7. | Proves audience/scope/no-HTTP-write plus append-only DB. | Audit tests PASSED. |
| 3 | Try POST/PUT/DELETE with valid audit.read token. | Confirms no write API. | 403/405 denied; no record created. |
| 4 | Read without token/wrong audience/without scope. | Verifies authentication/authorization split. | 401/403 as expected. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/audit-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S2["2. Require audit.read scope for GET routes"]:::security
    S3["3. Deny all write methods/unknown paths"]:::security
    S4["4. Validate filters/cursor and return Problem Details"]:::verify
    S5["5. Real Keycloak/Postgres tests prove read-only boundary"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Why this is a follow-up slice on an applied service

`audit-service` first slice was applied and validated from reference `06`. Per the immutability
rule, reference `06` and its files are not overwritten; this new numbered reference documents the
complete security update slice and exactly which files are `UPDATED`/`NEW`.

## Audit-specific security notes (validated)

1. **Strictly read-only HTTP boundary preserved:** audit records are written only through the
   internal `AuditService.ingest(String envelopeJson)` boundary used by the future Kafka consumer.
   `SecurityConfig` permits only `GET /v1/audit/records` and `GET /v1/audit/records/*` with
   `audit.read`; `anyRequest().denyAll()` blocks every write method. Integration tests verify
   anonymous POST -> `401 UNAUTHENTICATED`, authenticated POST -> `403 FORBIDDEN`, and no
   `audit_records` row is created for HTTP write attempts.
2. **Least-privilege read scope:** only `SCOPE_audit.read` can query or fetch audit records.
   There is no service write scope exposed over HTTP; ingestion remains an internal event-consumer
   boundary, consistent with audit integrity/append-only requirements.
3. **Append-only database controls unchanged:** monthly-partitioned `audit_records`, DB triggers
   blocking UPDATE/DELETE/TRUNCATE, `audit_event_dedup` idempotency, filtering/cursor pagination
   and existing query behavior remain unchanged and still tested.
4. **No audit payload exposure to unauthenticated/unauthorized callers:** security filter rejects
   before controller mapping; 401/403 responses are RFC 9457 Problem Details containing only
   status/title/detail/instance/code/correlationId, never audit records or token contents.
5. **Real local identity provider, not a mock:** integration tests run the pinned official Keycloak
   image `quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406`
   in `start-dev` mode and configure realm `audit-proof`, client `audit-service` (audience mapper
   `audit-service`), client `other-client` (wrong-audience test), client scope `audit.read`, and
   users `audit_reader` (`audit.read`) and `audit_limited` (no audit scope). Tokens use the real
   OIDC password grant.
6. **Loopback binding is required for HTTP Keycloak 26 dev mode:** Keycloak treats non-loopback
   requests as requiring HTTPS. The test container binds container port `8080` to `127.0.0.1` via
   `withCreateContainerCmdModifier` + `PortBinding(Ports.Binding.bindIp("127.0.0.1"), ...)`. The
   returned container is assigned in the static initializer to avoid ignoring an AutoCloseable
   result (ECJ `-warn:+resource,+unused` reports 0 warnings). Wait strategy uses the real Keycloak
   startup log line `Listening on: http://0.0.0.0:8080` with a 120s timeout.
7. **Issuer normalization:** `SecurityConfig.jwtDecoder` strips a trailing slash from the configured
   issuer, uses `JwtValidators.createDefaultWithIssuer(normalizedIssuer)` (timestamp + issuer) and a
   custom audience validator requiring configured `audience` (`audit-service`) in `aud`. JWKS is
   loaded from `<issuer>/protocol/openid-connect/certs`.
8. **Problem Details security responses:** `RestAuthenticationEntryPoint` emits
   `401 UNAUTHENTICATED`; `RestAccessDeniedHandler` emits `403 FORBIDDEN`; all use
   `application/problem+json`, include request instance and `correlationId`. Handlers wrap
   `response.getOutputStream()` in try-with-resources for clean ECJ resource analysis without
   suppressions.
9. **Stateless / no resource suppressions:** CSRF disabled only for this stateless bearer-token
   API, sessions `STATELESS`; no cookies/login form/Basic; no `@SuppressWarnings("resource")`
   introduced; ECJ `-warn:+resource,+unused` reports 0 warnings on audit-service main + test
   sources. (The pre-existing unrelated unchecked-map parse helper in `AuditRecordResponse` from
   reference `06` is unchanged.)
10. **Existing audit behavior preserved:** existing 3 integration tests now send bearer tokens for
    reads and still pass; POST attempt now expects `403 FORBIDDEN` (authenticated deny-by-default
    instead of old unauthenticated 405) and still proves no row is written.

## Scope of this security slice

Implemented:

- OAuth2 resource server with JWT verification (JWKS), issuer and audience validation.
- Scope-based authorization: `audit.read`; deny-by-default; read-only HTTP surface.
- RFC 9457 `401 UNAUTHENTICATED` / `403 FORBIDDEN` with correlation ID.
- Real Keycloak Testcontainers + integration test: no token, malformed token, wrong audience,
  token without audit.read -> 403, reader list/get allowed (404 for missing record), POST without
  token -> 401, POST with reader token -> 403 and no row inserted, public health without token.
- README security/local Keycloak/manual smoke + denied-write proofs.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- Applying equivalent security slices to notification/analytics services (`16`–`17`).
- Kafka listener wiring/retry/DLQ using the internal ingestion boundary, partition maintenance job,
  object-storage archive, production IdP federation, BFF cookies/refresh-token flow, mTLS/service
  mesh, WAF, PQC/TLS lab, Vault/Terraform/IaC, cloud deployment, full OpenAPI contract tests,
  chaos/black-box deployment suite and deployment report generation.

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
    └── audit-service/
        ├── build.gradle                           # UPDATED: + OAuth2 resource server starter
        ├── README.md                              # UPDATED: security + read-only boundary + local Keycloak
        ├── src/main/resources/
        │   └── application.yml                    # UPDATED: ecommerce.security issuer-uri/audience
        ├── src/main/java/com/example/ecommerce/audit/
        │   ├── config/
        │   │   └── SecurityConfig.java            # NEW
        │   └── web/
        │       ├── RestAuthenticationEntryPoint.java # NEW
        │       └── RestAccessDeniedHandler.java      # NEW
        ├── src/test/java/com/example/ecommerce/audit/
        │   └── AuditServiceIntegrationTests.java  # UPDATED: Keycloak + security test + auth headers
        ├── gradlew / gradlew.bat / gradle-wrapper.jar # COPIED unchanged
        ├── gradle/wrapper/gradle-wrapper.properties   # REFERENCE CHECK unchanged
        ├── gradle.lockfile                            # GENERATED by --write-locks
        └── settings-gradle.lockfile                   # GENERATED by --write-locks
```

Unchanged files from reference `06` (not modified by this slice): `AuditServiceApplication.java`,
`AuditController.java`, `AuditPageResponse.java`, `AuditRecordResponse.java`,
`ProblemDetailsExceptionHandler.java`, `ClockConfig.java`, `AuditEventMessage.java`, `AuditPage.java`,
`AuditRecord.java`, `AuditRecordNotFoundException.java`, `IngestionResult.java`,
`AuditRepository.java`, `JdbcAuditRepository.java`, `AuditService.java`, `CorrelationIdFilter.java`,
`PlatformHealthController.java`, `application-local.yml`, `V1__create_audit_schema.sql`,
`settings.gradle`, `Dockerfile`, wrapper files, and shared `gradle/libs.versions.toml` (alias already
introduced by reference `10`).

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/audit-service/build.gradle` | UPDATED | Adds `implementation libs.spring.security.oauth2.resource.server` (alias already added by reference 10) so audit-service is an OAuth2 resource server. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.security.issuer-uri` (`OAUTH_ISSUER_URI`, default local Keycloak `audit-proof` realm URL) and `ecommerce.security.audience` (`OAUTH_AUDIENCE`, default `audit-service`). |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/SecurityConfig.java` | NEW | Stateless Spring Security filter chain: public health/info, `audit.read` for audit record list/get GETs, deny-all fallback (read-only HTTP boundary, no write routes), JWT decoder with issuer + audience validation, RFC 9457 entry point/access-denied handlers. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/RestAuthenticationEntryPoint.java` | NEW | Returns `401 UNAUTHENTICATED` Problem Details with correlation ID for missing/invalid/expired/wrong-audience JWT; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/RestAccessDeniedHandler.java` | NEW | Returns `403 FORBIDDEN` Problem Details with correlation ID when authenticated principal lacks required scope or attempts a non-allowed method; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java` | UPDATED | Adds real Keycloak 26.8.2 Testcontainer (loopback-bound port via static block field reassignment), realm/client/scope/users, bearer headers on existing query tests, POST read-only boundary expectation updated to 403 FORBIDDEN, and security test for 401/403/audience/scope/no-HTTP-write/public health. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/README.md` | UPDATED | Documents scope rules, read-only HTTP boundary, issuer/audience env vars, local PostgreSQL/Keycloak run and authenticated smoke + denied write calls. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradlew` | COPIED | Gradle wrapper Unix script unchanged from reference 06. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradlew.bat` | COPIED | Gradle wrapper Windows script unchanged. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar unchanged binary. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradle/wrapper/gradle-wrapper.properties` | REFERENCE CHECK | Gradle 9.9.4 wrapper pin unchanged. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradle.lockfile` | GENERATED | Updated dependency lock file produced by `--write-locks` after adding OAuth2 resource server starter. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/settings-gradle.lockfile` | GENERATED | Settings/buildscript lock file produced by `--write-locks` (verified unchanged state). |

---

# 2. Updated build, runtime and documentation files

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/build.gradle`

Full path from application repository root:
`services/audit-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Audit bounded context service'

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

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application.yml`

Full path from application repository root:
`services/audit-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: audit-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/audit}
    username: ${DB_USERNAME:audit}
    password: ${DB_PASSWORD:audit}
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
    name: audit-service
    description: Audit bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/audit-proof}
    audience: ${OAUTH_AUDIENCE:audit-service}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/README.md`

Full path from application repository root:
`services/audit-service/README.md`

```markdown
# audit-service — Audit bounded context

Bounded implementation slice for Audit with OAuth2 resource-server security:

- Append-only PostgreSQL `audit_records` partitioned by month (`occurred_at`) plus
  `audit_event_dedup` for global eventId idempotency.
- Database trigger blocks UPDATE and DELETE on `audit_records` (append-only enforcement).
- Internal idempotent ingestion boundary `AuditService.ingest(String envelopeJson)` for future
  Kafka consumers (shared event envelope); **no HTTP write endpoint** exists and all non-GET
  methods are denied by default.
- Read API:
  - `GET /v1/audit/records?aggregateId=&eventType=&from=&to=&limit=&cursor=` — cursor pagination,
    ordered by `occurredAt DESC, id DESC`; requires `audit.read`
  - `GET /v1/audit/records/{recordId}` — single audit record; requires `audit.read`
- RFC 9457 Problem Details, correlation ID filter, `/health/live`, DB-backed `/health/ready`,
  `/actuator/info`.

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `GET /v1/audit/records` and `GET /v1/audit/records/{recordId}` require `SCOPE_audit.read`.
- Every other route and HTTP method (including POST/PUT/PATCH/DELETE on `/v1/audit/records`) is
  denied by default (`anyRequest().denyAll()`); authenticated callers get `403 FORBIDDEN`,
  unauthenticated callers get `401 UNAUTHENTICATED`. The read-only HTTP boundary is tested to
  ensure no audit row can be written over HTTP.
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/audit-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `audit-service`). Tokens must contain
  the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope
  returns `403 FORBIDDEN`; both include the request correlation ID.
- Internal ingestion remains a non-HTTP service boundary for the Kafka consumer slice; audit records
  are never writable through the public API.

Out of scope for this slice: Kafka listener wiring and retry/DLQ handling (ingestion boundary is
provided for the streaming slice), automatic monthly partition maintenance job, object-storage
archive (D-058 deferred), production IdP federation, BFF cookies/refresh-token flow, mTLS/service
mesh, WAF, PQC/TLS lab, Vault/Terraform/IaC, cloud deployment and Docker image digest pinning.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-audit-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=audit \
  -e POSTGRES_USER=audit \
  -e POSTGRES_PASSWORD=audit \
  postgres:18.7
```

Start Keycloak on loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-audit-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `audit-proof`, public client `audit-service` with audience
mapper `audit-service`, optional scope `audit.read`, and synthetic users `audit_reader`
(`audit.read`) and `audit_limited` (no audit scope).

Run the service:

```bash
cd services/audit-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/audit-proof \
OAUTH_AUDIENCE=audit-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/audit \
./gradlew --no-daemon bootRun
```

Smoke query with a bearer token carrying `audit.read` for `audit_reader`:

```bash
TOKEN='<access-token>'
curl -i 'http://localhost:8080/v1/audit/records?limit=5' \
  -H "Authorization: Bearer $TOKEN"

curl -i 'http://localhost:8080/v1/audit/records?limit=5'
# -> 401 UNAUTHENTICATED Problem Details without Authorization

curl -i -X POST http://localhost:8080/v1/audit/records \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"eventId":"evt_http_write"}'
# -> 403 FORBIDDEN (no HTTP write endpoint)

curl -i http://localhost:8080/health/live
# -> 200 with no token
```

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.
```

---

# 3. New security Java files

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/SecurityConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/SecurityConfig.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/config/SecurityConfig.java`

```java
package com.example.ecommerce.audit.config;

import com.example.ecommerce.audit.web.RestAccessDeniedHandler;
import com.example.ecommerce.audit.web.RestAuthenticationEntryPoint;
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
                        .requestMatchers(HttpMethod.GET, "/v1/audit/records")
                        .hasAuthority("SCOPE_audit.read")
                        .requestMatchers(HttpMethod.GET, "/v1/audit/records/*")
                        .hasAuthority("SCOPE_audit.read")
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

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/RestAuthenticationEntryPoint.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/RestAuthenticationEntryPoint.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/web/RestAuthenticationEntryPoint.java`

```java
package com.example.ecommerce.audit.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/RestAccessDeniedHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/RestAccessDeniedHandler.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/web/RestAccessDeniedHandler.java`

```java
package com.example.ecommerce.audit.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java`

Full path from application repository root:
`services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java`

```java
package com.example.ecommerce.audit;

import com.example.ecommerce.audit.domain.AuditRecord;
import com.example.ecommerce.audit.domain.IngestionResult;
import com.example.ecommerce.audit.service.AuditService;
import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataAccessException;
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
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class AuditServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "audit-proof";
    private static final String AUDIENCE = "audit-service";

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
        createClientScope(adminAccessToken, "audit.read");
        createClient(adminAccessToken, AUDIENCE, true, List.of("audit.read"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "audit_reader", "reader-pass");
        createUser(adminAccessToken, "audit_limited", "limited-pass");
        readerToken = passwordToken(AUDIENCE, "audit_reader", "reader-pass", "openid audit.read");
        limitedToken = passwordToken(AUDIENCE, "audit_limited", "limited-pass", "openid");
        wrongAudienceToken = passwordToken("other-client", "audit_reader", "reader-pass", "openid");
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
    private AuditService auditService;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void ingestionIsIdempotentAndQueryApiSupportsFiltersAndCursorPagination() throws Exception {
        String eventOne = eventJson("evt_audit_1", "orders.order.placed.v1",
                "2026-12-15T10:00:00Z", "ord_audit_1", "corr_audit_1");
        IngestionResult first = auditService.ingest(eventOne);
        assertEquals("INGESTED", first.status());
        assertTrue(first.recordId().startsWith("aud_"));

        IngestionResult duplicate = auditService.ingest(eventOne);
        assertEquals("DUPLICATE_IGNORED", duplicate.status());
        assertEquals(first.recordId(), duplicate.recordId());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE event_id = 'evt_audit_1'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_event_dedup WHERE event_id = 'evt_audit_1'", Integer.class));

        IngestionResult second = auditService.ingest(eventJson("evt_audit_2", "orders.order.confirmed.v1",
                "2026-12-15T11:00:00Z", "ord_audit_1", "corr_audit_2"));
        assertEquals("INGESTED", second.status());
        IngestionResult other = auditService.ingest(eventJson("evt_audit_3", "payments.payment.captured.v1",
                "2026-12-15T12:00:00Z", "ord_audit_2", "corr_audit_3"));
        assertEquals("INGESTED", other.status());

        HttpResponse<String> pageOne = get("/v1/audit/records?aggregateId=ord_audit_1&limit=1");
        assertEquals(200, pageOne.statusCode(), pageOne.body());
        assertEquals(1, ((java.util.List<?>) JsonPath.read(pageOne.body(), "$.records")).size());
        assertEquals("evt_audit_2", JsonPath.read(pageOne.body(), "$.records[0].eventId"));
        String cursor = JsonPath.read(pageOne.body(), "$.nextCursor");
        assertNotNull(cursor);

        HttpResponse<String> pageTwo = get("/v1/audit/records?aggregateId=ord_audit_1&limit=1&cursor=" + cursor);
        assertEquals(200, pageTwo.statusCode(), pageTwo.body());
        assertEquals("evt_audit_1", JsonPath.read(pageTwo.body(), "$.records[0].eventId"));
        assertNull(JsonPath.read(pageTwo.body(), "$.nextCursor"));

        HttpResponse<String> filtered = get(
                "/v1/audit/records?eventType=payments.payment.captured.v1&from=2026-12-15T11:30:00Z&to=2026-12-15T13:00:00Z");
        assertEquals(200, filtered.statusCode(), filtered.body());
        assertEquals(1, ((java.util.List<?>) JsonPath.read(filtered.body(), "$.records")).size());
        assertEquals("evt_audit_3", JsonPath.read(filtered.body(), "$.records[0].eventId"));
        assertEquals("ord_audit_2", JsonPath.read(filtered.body(), "$.records[0].aggregateId"));
        assertEquals("value-1", JsonPath.read(filtered.body(), "$.records[0].payload.proof"));

        HttpResponse<String> one = get("/v1/audit/records/" + first.recordId());
        assertEquals(200, one.statusCode(), one.body());
        assertEquals("evt_audit_1", JsonPath.read(one.body(), "$.eventId"));
        assertEquals("orders.order.placed.v1", JsonPath.read(one.body(), "$.eventType"));
        assertEquals("corr_audit_1", JsonPath.read(one.body(), "$.correlationId"));

        AuditRecord stored = auditService.getRecord(first.recordId());
        assertEquals(first.recordId(), stored.id());
        assertEquals("evt_audit_1", stored.eventId());
    }

    @Test
    void auditRecordsAreAppendOnlyAtDatabaseLevel() throws Exception {
        IngestionResult result = auditService.ingest(eventJson("evt_append_1", "invoices.invoice.processed.v1",
                "2026-12-15T13:00:00Z", "inv_audit_1", "corr_append_1"));
        String recordId = result.recordId();

        assertThrows(DataAccessException.class, () -> jdbcTemplate.update(
                "UPDATE audit_records SET aggregate_id = 'tampered' WHERE id = ?", recordId));
        assertThrows(DataAccessException.class, () -> jdbcTemplate.update(
                "DELETE FROM audit_records WHERE id = ?", recordId));
        assertThrows(DataAccessException.class, () -> jdbcTemplate.execute("TRUNCATE TABLE audit_records"));

        assertEquals("inv_audit_1", jdbcTemplate.queryForObject(
                "SELECT aggregate_id FROM audit_records WHERE id = ?", String.class, recordId));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE aggregate_id = 'tampered'", Integer.class));
    }

    @Test
    void validationCursorErrorsNoWriteEndpointAndHealthContractsWork() throws Exception {
        assertThrows(IllegalArgumentException.class, () -> auditService.ingest("not-json"));
        assertThrows(IllegalArgumentException.class, () -> auditService.ingest("""
                {"eventId":"evt_bad","eventType":"x","occurredAt":"not-a-time","producer":"p",
                 "aggregateType":"A","aggregateId":"a","correlationId":"c","schemaSubject":"s"}
                """));
        assertThrows(IllegalArgumentException.class, () -> auditService.ingest("""
                {"eventId":"","eventType":"x","occurredAt":"2026-12-15T10:00:00Z","producer":"p",
                 "aggregateType":"A","aggregateId":"a","correlationId":"c","schemaSubject":"s"}
                """));

        HttpResponse<String> badCursor = get("/v1/audit/records?cursor=bm90LWEtY3Vyc29y");
        assertEquals(400, badCursor.statusCode(), badCursor.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badCursor.body(), "$.code"));

        HttpResponse<String> badFrom = get("/v1/audit/records?from=not-a-time");
        assertEquals(400, badFrom.statusCode(), badFrom.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badFrom.body(), "$.code"));

        HttpResponse<String> badLimit = get("/v1/audit/records?limit=0");
        assertEquals(400, badLimit.statusCode(), badLimit.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badLimit.body(), "$.code"));

        HttpResponse<String> missing = get("/v1/audit/records/aud_missing");
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("AUDIT_RECORD_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postAttempt = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write\"}"))
                .build());
        assertEquals(403, postAttempt.statusCode(), postAttempt.body());
        assertEquals("FORBIDDEN", JsonPath.read(postAttempt.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE event_id = 'evt_http_write'", Integer.class));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("audit-service"));
        assertFalse(live.body().isBlank());
    }


    @Test
    void securityEnforcesJwtAudienceScopeAndKeepsAuditReadOnlyBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/audit/records", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/audit/records", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> limited = getWithToken("/v1/audit/records", limitedToken);
        assertEquals(403, limited.statusCode(), limited.body());
        assertEquals("FORBIDDEN", JsonPath.read(limited.body(), "$.code"));

        HttpResponse<String> reader = getWithToken("/v1/audit/records?limit=5", readerToken);
        assertEquals(200, reader.statusCode(), reader.body());
        assertNotNull(JsonPath.read(reader.body(), "$.records"));

        HttpResponse<String> missing = getWithToken("/v1/audit/records/aud_missing", readerToken);
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("AUDIT_RECORD_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postWithoutToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_anon\"}"))
                .build());
        assertEquals(401, postWithoutToken.statusCode(), postWithoutToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(postWithoutToken.body(), "$.code"));

        HttpResponse<String> postWithReader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/audit/records"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_reader\"}"))
                .build());
        assertEquals(403, postWithReader.statusCode(), postWithReader.body());
        assertEquals("FORBIDDEN", JsonPath.read(postWithReader.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM audit_records WHERE event_id IN ('evt_http_write_anon','evt_http_write_reader')",
                Integer.class));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private static String eventJson(
            String eventId, String eventType, String occurredAt, String aggregateId, String correlationId) {
        return """
                {
                  "eventId": "%s",
                  "eventType": "%s",
                  "eventVersion": 1,
                  "occurredAt": "%s",
                  "producer": "order-service",
                  "aggregateType": "Order",
                  "aggregateId": "%s",
                  "correlationId": "%s",
                  "causationId": null,
                  "traceparent": null,
                  "schemaSubject": "ecom.orders.v1-%s-value",
                  "payload": {"proof": "value-1", "aggregateId": "%s"}
                }
                """.formatted(eventId, eventType, occurredAt, aggregateId, correlationId, eventType, aggregateId);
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
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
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
                {"name":"%s","description":"Audit API scope %s","protocol":"openid-connect",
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
                   {"name":"audit-audience","protocol":"openid-connect",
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

cd "$APP_ROOT/services/audit-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

Expected audit-service test output after applying this slice:

```text
BUILD SUCCESSFUL
AuditServiceIntegrationTests > ingestionIsIdempotentAndQueryApiSupportsFiltersAndCursorPagination() PASSED
AuditServiceIntegrationTests > auditRecordsAreAppendOnlyAtDatabaseLevel() PASSED
AuditServiceIntegrationTests > validationCursorErrorsNoWriteEndpointAndHealthContractsWork() PASSED
AuditServiceIntegrationTests > securityEnforcesJwtAudienceScopeAndKeepsAuditReadOnlyBoundary() PASSED
```

Root validation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all 8 services build and test successfully with secured catalog, order, inventory, payment,
invoice and audit services. Note that root scripts start real Docker dependencies and may take
several minutes; all mandatory gates must pass before deployment is allowed.

Static diagnostics validation performed in temporary copy:

- Eclipse ECJ `-warn:+resource,+unused` on audit-service main + test sources: 0 warnings.
- No `@SuppressWarnings("resource")` used anywhere.
- Build/test validated in temporary copy with all 8 services; root `build-all.sh` passed.

## Manual local run and authenticated HTTP flow

Start PostgreSQL:

```bash
docker run --rm -d --name ecom-audit-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=audit \
  -e POSTGRES_USER=audit \
  -e POSTGRES_PASSWORD=audit \
  postgres:18.7
```

Start Keycloak on loopback HTTP:

```bash
docker run --rm -d --name ecom-audit-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

Configure realm `audit-proof`, public client `audit-service` with audience mapper `audit-service`,
optional scope `audit.read`, and synthetic users `audit_reader`/`audit_limited` as in the
integration test. Obtain a token:

```bash
TOKEN=$(curl -s -X POST \
  http://127.0.0.1:18080/realms/audit-proof/protocol/openid-connect/token \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=password' \
  --data-urlencode 'client_id=audit-service' \
  --data-urlencode 'username=audit_reader' \
  --data-urlencode 'password=reader-pass' \
  --data-urlencode 'scope=openid audit.read' | jq -r .access_token)
```

Run service:

```bash
cd "$APP_ROOT/services/audit-service"
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/audit-proof \
OAUTH_AUDIENCE=audit-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/audit \
./gradlew --no-daemon bootRun
```

Authenticated and negative smoke calls:

```bash
curl -i 'http://localhost:8080/v1/audit/records?limit=5' \
  -H "Authorization: Bearer $TOKEN"

curl -i 'http://localhost:8080/v1/audit/records?limit=5'
# 401 UNAUTHENTICATED Problem Details

curl -i -X POST http://localhost:8080/v1/audit/records \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"eventId":"evt_http_write"}'
# 403 FORBIDDEN (no HTTP write endpoint; no row written)

curl -i http://localhost:8080/health/live
# 200 without token
```

Cleanup:

```bash
docker rm -f ecom-audit-postgres ecom-audit-keycloak
```

## Deployment report gate

For real deployment, the deployment report must be generated only from executed checks and must
record PASS/FAIL for every required category: unit, integration, contract, smoke, complete HTTP
flow, edge case, chaos/failure injection and black-box tests. Any failure or skipped mandatory check
must mark the deployment report FAILED and block deployment. Local PostgreSQL/Keycloak validation is
a pre-deployment prerequisite, not a cloud deployment result.

## Follow-up queue

This slice is `15`. Next reference in follow-up queue is
`16-NOTIFICATION-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`, then security slice for analytics
(`17`), then outbox Kafka relay/schema compatibility slices (`18+`), then remaining deferred
slices. No applied slice may be overwritten; create a new numbered reference `.md` each time.
