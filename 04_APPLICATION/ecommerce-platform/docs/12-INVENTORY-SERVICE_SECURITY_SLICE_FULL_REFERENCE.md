# 12 — inventory-service — Security Slice (OAuth2 Resource Server, Scopes, Adjustment Actor Integrity and RFC 9457 Security Errors) Full Reference

> **Reference order:** 12 of creation log (follow-up reference 04; first-slice references are 01–08)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/12-INVENTORY-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Service:** `inventory-service`
> **Slice:** FOLLOW-UP UPDATE slice — OAuth2 resource-server security, JWT issuer/audience validation, `inventory.read` / `inventory.write` scopes, deny-by-default, adjustment actor integrity and RFC 9457 401/403 responses
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build` passed; inventory + security/actor-integrity tests all passed)
> **Predecessor references:** `03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` (inventory first slice, immutable) and `11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (latest applied security reference)
> **Successor in follow-up queue:** `13-PAYMENT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** provide the complete self-contained implementation and validation reference for the `inventory-service` security slice. It secures the inventory API with Spring Security OAuth2 resource-server JWT validation against a real local Keycloak 26.8.2 container, enforces `inventory.read` / `inventory.write` scopes with deny-by-default, requires adjustment `actorRef` to match authenticated `actor_ref` to prevent audit spoofing, and returns RFC 9457 Problem Details for 401/403 with correlation IDs. This is a new numbered reference; reference `03` remains immutable.
> **File status marking used by this reference:** Existing inventory-service files changed by this slice are `UPDATED`; new files are `NEW`; unchanged wrapper files are `COPIED`/`REFERENCE CHECK`; lockfiles are `GENERATED`. `gradle/libs.versions.toml` is unchanged by this slice because reference `10` already added the `spring-security-oauth2-resource-server` alias.
> **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later slice (for example `13-PAYMENT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`); never overwrite this document or edit applied files for an unrelated feature slice.
> **Production deployment gate:** no deployment is allowed unless all applicable feature gates pass — unit/integration/contract/smoke/edge-case/chaos/black-box/complete HTTP flow tests with real local dependencies (PostgreSQL 18.7 and Keycloak 26.8.2 Testcontainers) — and a deployment report is generated showing PASS for every required check. A failed or skipped gate must produce a FAILED deployment report and block deployment. No production cloud claim is made from local database/Keycloak results; real AWS/cloud behavior and production identity-provider federation require an approved cloud lab with account/region/budget.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 12)

**Analogy in plain words:** The warehouse guard checks the badge says inventory.write and the name stamp on the adjustment form matches the badge’s actor_ref; a visitor cannot sign as someone else.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Warehouse badge scopes | **inventory.read / inventory.write authorities** | Reads and mutations require distinct scopes. | Read-only users mutate stock. |
| Actor stamp cannot be faked | **actor_ref claim equals body actorRef** | Prevents recording adjustments under another actor name. | Audit attribution spoofing. |
| Deny-by-default routes | **anyRequest denyAll + explicit matchers** | Only approved endpoints accessible. | Unexpected endpoints exposed. |
| Problem Details security responses | **401/403 handlers with correlation ID** | Consistent denial format without secret leakage. | Unclear/unsafe errors. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply inventory SecurityConfig/actor/errors + tests. | Protects warehouse API with scopes/actor integrity. | Build passes. |
| 2 | Run inventory tests with real Keycloak + PostgreSQL 18.7. | Proves 401/403, scope separation and actor spoof rejection. | Inventory tests PASSED. |
| 3 | Try adjustment with actorRef different from token claim. | Verifies actor integrity. | 403 FORBIDDEN. |
| 4 | Try mutate with read-only/wrong audience token. | Verifies scope/audience controls. | 403/401 as expected. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/inventory-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Validate JWT issuer/audience/scope"]:::security
    S2["2. Require inventory.read for GET, inventory.write for mutations"]:::security
    S3["3. Verify actor_ref claim matches requested actorRef"]:::security
    S4["4. Return 401/403 Problem Details on denial"]:::warn
    S5["5. Real Keycloak tests prove all cases"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Why this is a follow-up slice on an applied service

`inventory-service` first slice was applied and validated from reference `03`. Per the immutability
rule, reference `03` and its files are not overwritten; this new numbered reference documents the
complete security update slice and exactly which files are `UPDATED`/`NEW`.

## Important implementation notes (validated)

1. **Real local identity provider, not a mock:** integration tests run the pinned official Keycloak
   image `quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406`
   in `start-dev` mode and configure realm `inventory-proof`, client `inventory-service` (audience
   mapper `inventory-service` plus `actor_ref` mapper sourced from synthetic username), client
   `other-client` (wrong-audience test), client scopes `inventory.read` and `inventory.write`, and
   users `admin_synthetic` (both scopes), `reader_user` (`inventory.read`) and `writer_user`
   (`inventory.write`). Tokens are obtained through the real OIDC password grant endpoint.
2. **Loopback binding is required for HTTP Keycloak 26 dev mode:** Keycloak treats non-loopback
   requests as requiring HTTPS. The test container binds container port `8080` to `127.0.0.1` via
   `withCreateContainerCmdModifier` + `PortBinding(Ports.Binding.bindIp("127.0.0.1"), ...)`. The
   returned container is assigned in the static initializer to avoid ignoring an AutoCloseable
   result (ECJ `-warn:+resource,+unused` reports 0 warnings). Wait strategy uses the real Keycloak
   startup log line `Listening on: http://0.0.0.0:8080` with a 120s timeout.
3. **Issuer normalization:** `SecurityConfig.jwtDecoder` strips a trailing slash from the configured
   issuer, uses `JwtValidators.createDefaultWithIssuer(normalizedIssuer)` (timestamp + issuer) and a
   custom audience validator requiring configured `audience` (`inventory-service`) in `aud`. JWKS is
   loaded from `<issuer>/protocol/openid-connect/certs`.
4. **Scope rules:** Spring Security maps JWT `scope`/`scp` claims to `SCOPE_*` authorities.
   `GET /v1/inventory/*` requires `SCOPE_inventory.read`; `POST /v1/inventory/reservations`,
   `POST /v1/inventory/reservations/*/commit`, `DELETE /v1/inventory/reservations/*` and
   `POST /v1/inventory/adjustments` require `SCOPE_inventory.write`; public routes
   `/health/live`, `/health/ready`, `/actuator/info`; `anyRequest().denyAll()`.
5. **Adjustment actor integrity:** `InventoryActor.from(JwtAuthenticationToken)` extracts the
   `actor_ref` claim. `InventoryService.adjust` requires body `actorRef` to equal the authenticated
   `actor_ref` before hashing/idempotency/stock mutation; mismatch returns
   `InventoryAccessDeniedException` -> `403 FORBIDDEN`. This prevents spoofing another operator in
   adjustment audit/outbox events. Existing tests use admin user `admin_synthetic` with matching
   body `actorRef`.
6. **Problem Details security responses:** `RestAuthenticationEntryPoint` emits
   `401 UNAUTHENTICATED`; `RestAccessDeniedHandler` emits `403 FORBIDDEN`; adjustment actor mismatch
   emits `403 FORBIDDEN` through `ProblemDetailsExceptionHandler`; all use
   `application/problem+json`, include request instance and `correlationId`. Handlers wrap
   `response.getOutputStream()` in try-with-resources for clean ECJ resource analysis without
   suppressions.
7. **Stateless:** CSRF disabled only for this stateless bearer-token API, sessions `STATELESS`; no
   cookies/login form; no default HTTP Basic.
8. **Existing inventory behavior preserved:** existing 3 integration tests now send admin bearer
   tokens and still pass; `ReservationStatusTest` unchanged; health/info public.
9. **No suppressions/workarounds:** no `@SuppressWarnings("resource")`; ECJ
   `-warn:+resource,+unused` reports 0 warnings on inventory-service main + test sources.
10. **Local dependencies are real:** PostgreSQL 18.7 Testcontainer and Keycloak 26.8.2 Testcontainer;
    neither is a mock. Real cloud/IdP federation remains deferred.

## Scope of this security slice

Implemented:

- OAuth2 resource server with JWT verification (JWKS), issuer and audience validation.
- Scope-based authorization: `inventory.read` / `inventory.write`; deny-by-default.
- Adjustment actor integrity (`actor_ref` claim must match body `actorRef`).
- RFC 9457 `401 UNAUTHENTICATED` / `403 FORBIDDEN` with correlation ID.
- Real Keycloak Testcontainers + integration test: no token, malformed token, wrong audience,
  admin adjust/read, reader read allowed but write/reservation denied, writer adjust allowed but
  read denied, actor spoof rejected with stock unchanged, public health without token.
- README security/local Keycloak manual smoke instructions.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- Applying equivalent security slices to payment/invoice/audit/notification/analytics services
  (`13`–`17`).
- Service-to-service internal endpoints/policies, reservation expiry scheduler, outbox Kafka relay,
  Kafka schema registry, production identity-provider federation, BFF cookies/refresh-token flow,
  mTLS/service mesh, WAF, PQC/TLS lab.
- Terraform/Keycloak/IAM IaC, real AWS cloud verification, full OpenAPI contract tests, chaos/
  black-box deployment suite and deployment report generation.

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
    └── inventory-service/
        ├── build.gradle                           # UPDATED: + OAuth2 resource server starter
        ├── README.md                              # UPDATED: security + actor integrity + local Keycloak
        ├── src/main/resources/
        │   └── application.yml                    # UPDATED: ecommerce.security issuer-uri/audience
        ├── src/main/java/com/example/ecommerce/inventory/
        │   ├── api/
        │   │   ├── InventoryController.java       # UPDATED: JwtAuthenticationToken -> InventoryActor
        │   │   └── ProblemDetailsExceptionHandler.java # UPDATED: InventoryAccessDeniedException -> 403
        │   ├── config/
        │   │   └── SecurityConfig.java            # NEW
        │   ├── domain/
        │   │   └── InventoryAccessDeniedException.java # NEW
        │   ├── security/
        │   │   └── InventoryActor.java            # NEW
        │   ├── service/
        │   │   └── InventoryService.java          # UPDATED: adjustment actor ownership check
        │   └── web/
        │       ├── RestAuthenticationEntryPoint.java # NEW
        │       └── RestAccessDeniedHandler.java      # NEW
        ├── src/test/java/com/example/ecommerce/inventory/
        │   └── InventoryServiceIntegrationTests.java # UPDATED: Keycloak + security test + auth headers
        ├── gradlew / gradlew.bat / gradle-wrapper.jar # COPIED unchanged
        ├── gradle/wrapper/gradle-wrapper.properties   # REFERENCE CHECK unchanged
        ├── gradle.lockfile                            # GENERATED by --write-locks
        └── settings-gradle.lockfile                   # GENERATED by --write-locks
```

Unchanged files from reference `03` (not modified by this slice): `InventoryServiceApplication.java`,
`AdjustStockRequest.java`, `CreateReservationRequest.java`, `ReservationLineResponse.java`,
`ReservationResponse.java`, `StockLevelResponse.java`, `ClockConfig.java`,
`IdempotencyConflictException.java`, `InsufficientStockException.java`, `Reservation.java`,
`ReservationLine.java`, `ReservationNotFoundException.java`, `ReservationStateConflictException.java`,
`ReservationStatus.java`, `StockAdjustment.java`, `StockItem.java`, `StockItemNotFoundException.java`,
`InventoryEventFactory.java`, `OutboxEvent.java`, `InventoryRepository.java`,
`JdbcInventoryRepository.java`, `CorrelationIdFilter.java`, `PlatformHealthController.java`,
`ReservationStatusTest.java`, `application-local.yml`, V1 Flyway migration, `settings.gradle`,
`Dockerfile`, wrapper files, and shared `gradle/libs.versions.toml` (alias already introduced by
reference `10`).

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/inventory-service/build.gradle` | UPDATED | Adds `implementation libs.spring.security.oauth2.resource.server` (alias already added by reference 10) so inventory-service is an OAuth2 resource server. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.security.issuer-uri` (`OAUTH_ISSUER_URI`, default local Keycloak `inventory-proof` realm URL) and `ecommerce.security.audience` (`OAUTH_AUDIENCE`, default `inventory-service`), preserving `ecommerce.inventory.reservation-ttl`. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/SecurityConfig.java` | NEW | Stateless Spring Security filter chain: public health/info, `inventory.read` GET stock, `inventory.write` reservations/commit/release/adjustments, deny-all fallback, JWT decoder with issuer + audience validation, RFC 9457 entry point/access-denied handlers. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/security/InventoryActor.java` | NEW | Authenticated actor abstraction for adjustments: extracts `actor_ref` JWT claim (sourced from synthetic username) and enforces body `actorRef` match to prevent audit actor spoofing. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InventoryAccessDeniedException.java` | NEW | Domain exception for actor/authorization failures; mapped to `403 FORBIDDEN` Problem Details. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/RestAuthenticationEntryPoint.java` | NEW | Returns `401 UNAUTHENTICATED` Problem Details with correlation ID for missing/invalid/expired/wrong-audience JWT; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/RestAccessDeniedHandler.java` | NEW | Returns `403 FORBIDDEN` Problem Details with correlation ID when authenticated principal lacks required scope; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java` | UPDATED | Injects `JwtAuthenticationToken` on adjustments and converts to `InventoryActor` so service layer enforces actor identity integrity; other endpoints rely on scope rules in SecurityConfig. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java` | UPDATED | Adjustment use case takes `InventoryActor` and enforces `actor_ref == request.actorRef` before hashing/idempotency/stock mutation; other inventory use cases unchanged. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java` | UPDATED | Adds `InventoryAccessDeniedException` handler returning `403 FORBIDDEN` RFC 9457 Problem Details with correlation ID. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java` | UPDATED | Adds real Keycloak 26.8.2 Testcontainer (loopback-bound port via static block field reassignment), realm/client/scopes/actor_ref mapper/users, bearer headers on existing inventory tests, and security test for 401/403/audience/scope/actor spoof rejection/public health. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/README.md` | UPDATED | Documents scope rules, actor integrity rule, issuer/audience env vars, local PostgreSQL/Keycloak run and authenticated smoke calls. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradlew` | COPIED | Gradle wrapper Unix script unchanged from reference 03. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradlew.bat` | COPIED | Gradle wrapper Windows script unchanged. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar unchanged binary. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle/wrapper/gradle-wrapper.properties` | REFERENCE CHECK | Gradle 9.9.4 wrapper pin unchanged. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle.lockfile` | GENERATED | Updated dependency lock file produced by `--write-locks` after adding OAuth2 resource server starter. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/settings-gradle.lockfile` | GENERATED | Settings/buildscript lock file produced by `--write-locks` (verified unchanged state). |

---

# 2. Updated build, runtime and documentation files

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/build.gradle`

Full path from application repository root:
`services/inventory-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Inventory bounded context service'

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

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml`

Full path from application repository root:
`services/inventory-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: inventory-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/inventory}
    username: ${DB_USERNAME:inventory}
    password: ${DB_PASSWORD:inventory}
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
    name: inventory-service
    description: Inventory bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/inventory-proof}
    audience: ${OAUTH_AUDIENCE:inventory-service}
  inventory:
    reservation-ttl: PT15M
```

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/README.md`

Full path from application repository root:
`services/inventory-service/README.md`

```markdown
# inventory-service — Inventory bounded context

Bounded implementation slice for Inventory with OAuth2 resource-server security:

- `GET /v1/inventory/{sku}` — stock levels (`onHand`, `reserved`, `available`); requires
  `inventory.read`
- `POST /v1/inventory/reservations` — create HELD reservation with `Idempotency-Key`; requires
  `inventory.write`
- `POST /v1/inventory/reservations/{reservationId}/commit` — HELD → COMMITTED; requires
  `inventory.write`
- `DELETE /v1/inventory/reservations/{reservationId}?reason=...` — HELD → RELEASED, idempotent;
  requires `inventory.write`
- `POST /v1/inventory/adjustments` — admin stock adjustment with `Idempotency-Key`; requires
  `inventory.write` and `actorRef` must match authenticated `actor_ref` claim
- PostgreSQL persistence via Flyway, transactional outbox rows for reserved/released/adjusted events
- RFC 9457 Problem Details with correlation ID, `/health/live`, DB-backed `/health/ready`

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `GET /v1/inventory/*` requires `SCOPE_inventory.read`.
- `POST/DELETE /v1/inventory/reservations/**` and `POST /v1/inventory/adjustments` require
  `SCOPE_inventory.write`.
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/inventory-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `inventory-service`). Tokens must contain
  the configured issuer (normalised without a trailing slash) and audience.
- Adjustment audit integrity: `actor_ref` JWT claim (from synthetic username) must match
  `actorRef` in the adjustment request; mismatch is rejected with `403 FORBIDDEN`. This prevents a
  caller from spoofing another operator in adjustment events.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope or
  actor mismatch return `403 FORBIDDEN`; both include the request correlation ID.

Out of scope for this slice: automatic reservation expiry scheduler, outbox Kafka relay, synchronous
order-service callers, list/pagination, production identity-provider federation, cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-inventory-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=inventory \
  -e POSTGRES_USER=inventory \
  -e POSTGRES_PASSWORD=inventory \
  postgres:18.7
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode with loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-inventory-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `inventory-proof`, public client `inventory-service` with
audience mapper `inventory-service` and an `actor_ref` mapper sourced from username, optional scopes
`inventory.read` and `inventory.write`, and synthetic users `admin_synthetic` (both scopes),
`reader_user` (`inventory.read`) and `writer_user` (`inventory.write`).

Run the service:

```bash
cd services/inventory-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/inventory-proof \
OAUTH_AUDIENCE=inventory-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/inventory \
./gradlew --no-daemon bootRun
```

Smoke calls with a bearer token carrying `inventory.read inventory.write` for `admin_synthetic`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/inventory/adjustments \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-adjust-001' \
  -H 'X-Correlation-Id: local-inventory-1' \
  -d '{"sku":"SKU-001","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}'

curl -i http://localhost:8080/v1/inventory/SKU-001 \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/inventory/SKU-001
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.
```

---

# 3. New security Java files

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/SecurityConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/SecurityConfig.java`

Full path from application repository root:
`services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/SecurityConfig.java`

```java
package com.example.ecommerce.inventory.config;

import com.example.ecommerce.inventory.web.RestAccessDeniedHandler;
import com.example.ecommerce.inventory.web.RestAuthenticationEntryPoint;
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
                        .requestMatchers(HttpMethod.GET, "/v1/inventory/*")
                        .hasAuthority("SCOPE_inventory.read")
                        .requestMatchers(HttpMethod.POST, "/v1/inventory/reservations")
                        .hasAuthority("SCOPE_inventory.write")
                        .requestMatchers(HttpMethod.POST, "/v1/inventory/reservations/*/commit")
                        .hasAuthority("SCOPE_inventory.write")
                        .requestMatchers(HttpMethod.DELETE, "/v1/inventory/reservations/*")
                        .hasAuthority("SCOPE_inventory.write")
                        .requestMatchers(HttpMethod.POST, "/v1/inventory/adjustments")
                        .hasAuthority("SCOPE_inventory.write")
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

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/security/InventoryActor.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/security/InventoryActor.java`

Full path from application repository root:
`services/inventory-service/src/main/java/com/example/ecommerce/inventory/security/InventoryActor.java`

```java
package com.example.ecommerce.inventory.security;

import com.example.ecommerce.inventory.domain.InventoryAccessDeniedException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.util.StringUtils;

import java.util.Objects;

public record InventoryActor(String actorRef) {
    public static final String ACTOR_REF_CLAIM = "actor_ref";

    public static InventoryActor from(JwtAuthenticationToken authentication) {
        Objects.requireNonNull(authentication, "authentication");
        String actorRef = authentication.getToken().getClaimAsString(ACTOR_REF_CLAIM);
        return new InventoryActor(StringUtils.hasText(actorRef) ? actorRef.trim() : null);
    }

    public void requireActorRef(String requestedActorRef) {
        if (!StringUtils.hasText(actorRef) || !actorRef.equals(requestedActorRef)) {
            throw new InventoryAccessDeniedException(
                    "Authenticated actor is not allowed to record adjustments for another actor");
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InventoryAccessDeniedException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InventoryAccessDeniedException.java`

Full path from application repository root:
`services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InventoryAccessDeniedException.java`

```java
package com.example.ecommerce.inventory.domain;

public class InventoryAccessDeniedException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InventoryAccessDeniedException(String message) {
        super(message);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/RestAuthenticationEntryPoint.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/RestAuthenticationEntryPoint.java`

Full path from application repository root:
`services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/RestAuthenticationEntryPoint.java`

```java
package com.example.ecommerce.inventory.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/RestAccessDeniedHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/RestAccessDeniedHandler.java`

Full path from application repository root:
`services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/RestAccessDeniedHandler.java`

```java
package com.example.ecommerce.inventory.web;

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

# 4. Updated inventory API, service and integration test (complete files)

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java`

Full path from application repository root:
`services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.security.InventoryActor;
import com.example.ecommerce.inventory.service.InventoryService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/inventory")
public class InventoryController {
    private final InventoryService inventoryService;

    public InventoryController(InventoryService inventoryService) {
        this.inventoryService = inventoryService;
    }

    @GetMapping("/{sku}")
    public StockLevelResponse getStock(@PathVariable("sku") String sku) {
        return StockLevelResponse.from(inventoryService.getStock(sku));
    }

    @PostMapping("/reservations")
    @ResponseStatus(HttpStatus.CREATED)
    public ReservationResponse reserve(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateReservationRequest request) {
        Reservation reservation = inventoryService.reserve(idempotencyKey, request);
        return ReservationResponse.from(reservation);
    }

    @PostMapping("/reservations/{reservationId}/commit")
    public ReservationResponse commit(
            @PathVariable("reservationId") String reservationId,
            @RequestHeader("Idempotency-Key") String idempotencyKey) {
        return ReservationResponse.from(inventoryService.commit(reservationId, idempotencyKey));
    }

    @DeleteMapping("/reservations/{reservationId}")
    public ReservationResponse release(
            @PathVariable("reservationId") String reservationId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @RequestParam(value = "reason", defaultValue = "RELEASED") String reason) {
        return ReservationResponse.from(inventoryService.release(reservationId, idempotencyKey, reason));
    }

    @PostMapping("/adjustments")
    public StockLevelResponse adjust(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody AdjustStockRequest request,
            JwtAuthenticationToken authentication) {
        StockItem item = inventoryService.adjust(idempotencyKey, request, InventoryActor.from(authentication));
        return StockLevelResponse.from(item);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java`

Full path from application repository root:
`services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.IdempotencyConflictException;
import com.example.ecommerce.inventory.domain.InventoryAccessDeniedException;
import com.example.ecommerce.inventory.domain.InsufficientStockException;
import com.example.ecommerce.inventory.domain.ReservationNotFoundException;
import com.example.ecommerce.inventory.domain.ReservationStateConflictException;
import com.example.ecommerce.inventory.domain.StockItemNotFoundException;
import com.example.ecommerce.inventory.web.CorrelationIdFilter;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingRequestHeaderException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.net.URI;
import java.util.List;
import java.util.Map;

@RestControllerAdvice
public class ProblemDetailsExceptionHandler {
    @ExceptionHandler(StockItemNotFoundException.class)
    ProblemDetail handleStockNotFound(StockItemNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Stock item not found", "STOCK_ITEM_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(ReservationNotFoundException.class)
    ProblemDetail handleReservationNotFound(ReservationNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Reservation not found", "RESERVATION_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InsufficientStockException.class)
    ProblemDetail handleInsufficientStock(InsufficientStockException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Insufficient stock", "INSUFFICIENT_STOCK",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InventoryAccessDeniedException.class)
    ProblemDetail handleAccessDenied(InventoryAccessDeniedException ex, HttpServletRequest request) {
        return problem(HttpStatus.FORBIDDEN, "Forbidden", "FORBIDDEN", ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
                ex.getMessage(), request);
    }

    @ExceptionHandler(ReservationStateConflictException.class)
    ProblemDetail handleStateConflict(ReservationStateConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Reservation state conflict", "RESERVATION_STATE_CONFLICT",
                ex.getMessage(), request);
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    ProblemDetail handleValidation(MethodArgumentNotValidException ex, HttpServletRequest request) {
        ProblemDetail detail = problem(HttpStatus.BAD_REQUEST, "Request validation failed",
                "VALIDATION_ERROR", "One or more fields are invalid.", request);
        List<Map<String, String>> errors = ex.getBindingResult().getFieldErrors().stream()
                .map(error -> Map.of(
                        "field", error.getField(),
                        "reason", error.getDefaultMessage() == null ? "INVALID" : error.getDefaultMessage()))
                .toList();
        detail.setProperty("errors", errors);
        return detail;
    }

    @ExceptionHandler(MissingRequestHeaderException.class)
    ProblemDetail handleMissingHeader(MissingRequestHeaderException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Missing required header", "MISSING_HEADER",
                ex.getMessage(), request);
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    ProblemDetail handleUnreadableBody(HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid request body", "INVALID_REQUEST_BODY",
                "Request body could not be parsed.", request);
    }

    @ExceptionHandler(IllegalArgumentException.class)
    ProblemDetail handleIllegalArgument(IllegalArgumentException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid request", "INVALID_REQUEST",
                ex.getMessage(), request);
    }

    private static ProblemDetail problem(
            HttpStatus status, String title, String code, String detail, HttpServletRequest request) {
        ProblemDetail problemDetail = ProblemDetail.forStatusAndDetail(status, detail);
        problemDetail.setTitle(title);
        problemDetail.setInstance(URI.create(request.getRequestURI()));
        problemDetail.setProperty("code", code);
        problemDetail.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        return problemDetail;
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java`

Full path from application repository root:
`services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java`

```java
package com.example.ecommerce.inventory.service;

import com.example.ecommerce.inventory.api.AdjustStockRequest;
import com.example.ecommerce.inventory.api.CreateReservationRequest;
import com.example.ecommerce.inventory.domain.IdempotencyConflictException;
import com.example.ecommerce.inventory.domain.InsufficientStockException;
import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.ReservationNotFoundException;
import com.example.ecommerce.inventory.domain.ReservationStateConflictException;
import com.example.ecommerce.inventory.domain.ReservationStatus;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.domain.StockItemNotFoundException;
import com.example.ecommerce.inventory.outbox.InventoryEventFactory;
import com.example.ecommerce.inventory.outbox.OutboxEvent;
import com.example.ecommerce.inventory.repository.InventoryRepository;
import com.example.ecommerce.inventory.security.InventoryActor;
import com.example.ecommerce.inventory.web.CorrelationIdFilter;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.regex.Pattern;

@Service
public class InventoryService {
    private static final Pattern REASON_PATTERN = Pattern.compile("^[A-Z0-9_]{1,64}$");

    private final InventoryRepository repository;
    private final InventoryEventFactory eventFactory;
    private final Clock clock;
    private final Duration reservationTtl;

    public InventoryService(
            InventoryRepository repository,
            InventoryEventFactory eventFactory,
            Clock clock,
            @Value("${ecommerce.inventory.reservation-ttl:PT15M}") Duration reservationTtl) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.clock = clock;
        this.reservationTtl = reservationTtl;
    }

    @Transactional(readOnly = true)
    public StockItem getStock(String sku) {
        return repository.findStockItem(sku)
                .orElseThrow(() -> new StockItemNotFoundException(sku));
    }

    @Transactional
    public Reservation reserve(String idempotencyKey, CreateReservationRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String orderId = requireNonBlank(request.orderId(), "orderId");
        List<ReservationLine> lines = buildLines(request.lines());
        String requestHash = reservationHash(orderId, lines);

        Optional<Reservation> existing = repository.findReservationByIdempotencyKey(orderId, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different reservation request");
            }
            return existing.get();
        }

        for (ReservationLine line : lines) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            if (item.availableQuantity() < line.quantity()) {
                throw new InsufficientStockException(line.sku(), line.quantity(), item.availableQuantity());
            }
        }

        Instant now = clock.instant();
        String reservationId = "res_" + UUID.randomUUID().toString().replace("-", "");
        Reservation reservation = new Reservation(
                reservationId,
                orderId,
                ReservationStatus.HELD,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                now.plus(reservationTtl),
                now,
                now,
                0,
                lines);
        for (ReservationLine line : lines) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            int newReserved;
            try {
                newReserved = Math.addExact(item.reservedQuantity(), line.quantity());
            } catch (ArithmeticException ex) {
                throw new InsufficientStockException(line.sku(), line.quantity(), item.availableQuantity(), ex);
            }
            StockItem updated = new StockItem(
                    item.sku(), item.onHandQuantity(), newReserved, item.version() + 1, now);
            repository.updateStockItem(updated, item.version());
        }
        List<OutboxEvent> events = eventFactory.stockReserved(reservation);
        repository.insertReservation(reservation, events);
        return reservation;
    }

    @Transactional
    public Reservation commit(String reservationId, String idempotencyKey) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        Reservation current = repository.findReservationForUpdate(reservationId)
                .orElseThrow(() -> new ReservationNotFoundException(reservationId));
        if (current.status() == ReservationStatus.COMMITTED) {
            return current;
        }
        if (!current.status().canCommit()) {
            throw new ReservationStateConflictException(
                    "Reservation " + reservationId + " cannot be committed from state " + current.status());
        }
        Instant now = clock.instant();
        for (ReservationLine line : current.lines()) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            int newOnHand = item.onHandQuantity() - line.quantity();
            int newReserved = item.reservedQuantity() - line.quantity();
            if (newOnHand < 0 || newReserved < 0) {
                throw new IllegalStateException("Inconsistent stock state for SKU " + line.sku());
            }
            StockItem updated = new StockItem(
                    item.sku(), newOnHand, newReserved, item.version() + 1, now);
            repository.updateStockItem(updated, item.version());
        }
        Reservation committed = new Reservation(
                current.id(), current.orderId(), ReservationStatus.COMMITTED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.expiresAt(), current.createdAt(), now, current.version() + 1, current.lines());
        repository.updateReservation(committed, List.of());
        return committed;
    }

    @Transactional
    public Reservation release(String reservationId, String idempotencyKey, String reason) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        String normalizedReason = normalizeReason(reason);
        Reservation current = repository.findReservationForUpdate(reservationId)
                .orElseThrow(() -> new ReservationNotFoundException(reservationId));
        if (current.status() == ReservationStatus.RELEASED) {
            return current;
        }
        if (!current.status().canRelease()) {
            throw new ReservationStateConflictException(
                    "Reservation " + reservationId + " cannot be released from state " + current.status());
        }
        Instant now = clock.instant();
        for (ReservationLine line : current.lines()) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            int newReserved = item.reservedQuantity() - line.quantity();
            if (newReserved < 0) {
                throw new IllegalStateException("Inconsistent stock state for SKU " + line.sku());
            }
            StockItem updated = new StockItem(
                    item.sku(), item.onHandQuantity(), newReserved, item.version() + 1, now);
            repository.updateStockItem(updated, item.version());
        }
        Reservation released = new Reservation(
                current.id(), current.orderId(), ReservationStatus.RELEASED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.expiresAt(), current.createdAt(), now, current.version() + 1, current.lines());
        List<OutboxEvent> events = eventFactory.stockReleased(released, normalizedReason);
        repository.updateReservation(released, events);
        return released;
    }

    @Transactional
    public StockItem adjust(String idempotencyKey, AdjustStockRequest request, InventoryActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String sku = requireNonBlank(request.sku(), "sku");
        int delta = request.delta();
        if (delta == 0) {
            throw new IllegalArgumentException("delta must not be zero");
        }
        String reason = normalizeReason(request.reason());
        String actorRef = requireNonBlank(request.actorRef(), "actorRef");
        actor.requireActorRef(actorRef);
        String requestHash = adjustmentHash(sku, delta, reason, actorRef);

        Optional<StockAdjustment> existing = repository.findAdjustmentByIdempotencyKey(key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different adjustment request");
            }
            return repository.findStockItem(sku)
                    .orElseThrow(() -> new StockItemNotFoundException(sku));
        }

        Instant now = clock.instant();
        Optional<StockItem> locked = repository.findStockItemForUpdate(sku);
        StockItem updated;
        if (locked.isEmpty()) {
            if (delta < 0) {
                throw new StockItemNotFoundException(sku);
            }
            updated = new StockItem(sku, delta, 0, 0, now);
            repository.insertStockItem(updated);
        } else {
            StockItem current = locked.get();
            int newOnHand;
            try {
                newOnHand = Math.addExact(current.onHandQuantity(), delta);
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Stock adjustment overflow for SKU " + sku, ex);
            }
            if (newOnHand < current.reservedQuantity()) {
                throw new InsufficientStockException(sku, Math.abs(delta), current.availableQuantity());
            }
            updated = new StockItem(sku, newOnHand, current.reservedQuantity(),
                    current.version() + 1, now);
            repository.updateStockItem(updated, current.version());
        }

        String correlationId = CorrelationIdFilter.currentCorrelationId();
        StockAdjustment adjustment = new StockAdjustment(
                UUID.randomUUID(), sku, delta, reason, actorRef, key, requestHash, correlationId, now);
        OutboxEvent event = eventFactory.stockAdjusted(updated, delta, reason, actorRef, correlationId);
        repository.insertAdjustment(adjustment, event);
        return updated;
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String normalizeReason(String reason) {
        String trimmed = requireNonBlank(reason, "reason");
        if (!REASON_PATTERN.matcher(trimmed).matches()) {
            throw new IllegalArgumentException("reason must match ^[A-Z0-9_]{1,64}$");
        }
        return trimmed;
    }

    private static List<ReservationLine> buildLines(List<CreateReservationRequest.ReservationLineRequest> requestLines) {
        List<ReservationLine> lines = new ArrayList<>();
        Set<String> skus = new HashSet<>();
        for (CreateReservationRequest.ReservationLineRequest line : requestLines) {
            String sku = line.sku().trim();
            if (!skus.add(sku)) {
                throw new IllegalArgumentException("Duplicate SKU in reservation: " + sku);
            }
            lines.add(new ReservationLine(sku, line.quantity()));
        }
        lines.sort(Comparator.comparing(ReservationLine::sku));
        return lines;
    }

    private static String reservationHash(String orderId, List<ReservationLine> lines) {
        StringBuilder canonical = new StringBuilder(orderId);
        for (ReservationLine line : lines) {
            canonical.append('|').append(line.sku()).append(':').append(line.quantity());
        }
        return sha256(canonical.toString());
    }

    private static String adjustmentHash(String sku, int delta, String reason, String actorRef) {
        return sha256(sku + "|" + delta + "|" + reason + "|" + actorRef);
    }

    private static String sha256(String value) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(value.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte b : digest) {
                hex.append(String.format("%02x", b));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Full path from application repository root:
`services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

```java
package com.example.ecommerce.inventory;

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
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class InventoryServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "inventory-proof";
    private static final String AUDIENCE = "inventory-service";
    private static final String ADMIN_USER = "admin_synthetic";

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
    static String adminToken;
    static String readerToken;
    static String writerToken;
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
        createClientScope(adminAccessToken, "inventory.read");
        createClientScope(adminAccessToken, "inventory.write");
        createClient(adminAccessToken, AUDIENCE, true, List.of("inventory.read", "inventory.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_USER, "admin-pass");
        createUser(adminAccessToken, "reader_user", "reader-pass");
        createUser(adminAccessToken, "writer_user", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_USER, "admin-pass",
                "openid inventory.read inventory.write");
        readerToken = passwordToken(AUDIENCE, "reader_user", "reader-pass", "openid inventory.read");
        writerToken = passwordToken(AUDIENCE, "writer_user", "writer-pass", "openid inventory.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_USER, "admin-pass", "openid");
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

    @Test
    void adjustmentReservationCommitLifecycleAndIdempotencyWork() throws Exception {
        HttpResponse<String> adjust = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-1", """
                {"sku":"SKU-LIFE-1","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(200, adjust.statusCode(), adjust.body());
        assertEquals("SKU-LIFE-1", JsonPath.read(adjust.body(), "$.sku"));
        assertEquals(10, ((Number) JsonPath.read(adjust.body(), "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(adjust.body(), "$.reservedQuantity")).intValue());
        assertEquals(10, ((Number) JsonPath.read(adjust.body(), "$.availableQuantity")).intValue());
        assertEquals("corr-adj-1", adjust.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> adjustReplay = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-2", """
                {"sku":"SKU-LIFE-1","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(200, adjustReplay.statusCode(), adjustReplay.body());
        assertEquals(10, ((Number) JsonPath.read(adjustReplay.body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> adjustConflict = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-3", """
                {"sku":"SKU-LIFE-1","delta":99,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(409, adjustConflict.statusCode(), adjustConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(adjustConflict.body(), "$.code"));

        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-life-1", "corr-res-1", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":3}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        String reservationId = JsonPath.read(reserve.body(), "$.reservationId");
        assertTrue(reservationId.startsWith("res_"));
        assertEquals("HELD", JsonPath.read(reserve.body(), "$.status"));
        assertNotNull(JsonPath.read(reserve.body(), "$.expiresAt"));

        HttpResponse<String> stockAfterReserve = get("/v1/inventory/SKU-LIFE-1");
        assertEquals(200, stockAfterReserve.statusCode(), stockAfterReserve.body());
        assertEquals(10, ((Number) JsonPath.read(stockAfterReserve.body(), "$.onHandQuantity")).intValue());
        assertEquals(3, ((Number) JsonPath.read(stockAfterReserve.body(), "$.reservedQuantity")).intValue());
        assertEquals(7, ((Number) JsonPath.read(stockAfterReserve.body(), "$.availableQuantity")).intValue());

        HttpResponse<String> reserveReplay = post("/v1/inventory/reservations", "res-life-1", "corr-res-2", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":3}]}
                """);
        assertEquals(201, reserveReplay.statusCode(), reserveReplay.body());
        assertEquals(reservationId, JsonPath.read(reserveReplay.body(), "$.reservationId"));
        assertEquals(3, ((Number) JsonPath.read(get("/v1/inventory/SKU-LIFE-1").body(),
                "$.reservedQuantity")).intValue());

        HttpResponse<String> reserveConflict = post("/v1/inventory/reservations", "res-life-1", "corr-res-3", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":4}]}
                """);
        assertEquals(409, reserveConflict.statusCode(), reserveConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(reserveConflict.body(), "$.code"));

        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.adjusted.v1' AND aggregate_id = 'SKU-LIFE-1'
                """, Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.reserved.v1' AND aggregate_id = ?
                """, Integer.class, reservationId));
        String reservedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox WHERE aggregate_id = ? AND event_type = 'inventory.stock.reserved.v1'
                """, String.class, reservationId);
        assertTrue(reservedPayload.contains("SKU-LIFE-1"));
        assertTrue(reservedPayload.contains("ord_life_1"));

        HttpResponse<String> commit = postNoBody("/v1/inventory/reservations/" + reservationId + "/commit",
                "commit-life-1", "corr-commit-1");
        assertEquals(200, commit.statusCode(), commit.body());
        assertEquals("COMMITTED", JsonPath.read(commit.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(commit.body(), "$.version")).longValue());
        HttpResponse<String> stockAfterCommit = get("/v1/inventory/SKU-LIFE-1");
        assertEquals(7, ((Number) JsonPath.read(stockAfterCommit.body(), "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(stockAfterCommit.body(), "$.reservedQuantity")).intValue());
        assertEquals(7, ((Number) JsonPath.read(stockAfterCommit.body(), "$.availableQuantity")).intValue());

        HttpResponse<String> commitReplay = postNoBody("/v1/inventory/reservations/" + reservationId + "/commit",
                "commit-life-2", "corr-commit-2");
        assertEquals(200, commitReplay.statusCode(), commitReplay.body());
        assertEquals("COMMITTED", JsonPath.read(commitReplay.body(), "$.status"));

        HttpResponse<String> releaseCommitted = delete("/v1/inventory/reservations/" + reservationId + "?reason=CUSTOMER_CANCELLED",
                "release-life-1", "corr-release-1");
        assertEquals(409, releaseCommitted.statusCode(), releaseCommitted.body());
        assertEquals("RESERVATION_STATE_CONFLICT", JsonPath.read(releaseCommitted.body(), "$.code"));
    }

    @Test
    void releaseRestoresAvailabilityAndIsIdempotent() throws Exception {
        assertEquals(200, post("/v1/inventory/adjustments", "adj-release-1", "corr-adj-release-1", """
                {"sku":"SKU-REL-1","delta":5,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());
        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-release-1", "corr-res-release-1", """
                {"orderId":"ord_release_1","lines":[{"sku":"SKU-REL-1","quantity":2}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        String reservationId = JsonPath.read(reserve.body(), "$.reservationId");

        HttpResponse<String> release = delete("/v1/inventory/reservations/" + reservationId
                + "?reason=CUSTOMER_CANCELLED", "release-action-1", "corr-release-action-1");
        assertEquals(200, release.statusCode(), release.body());
        assertEquals("RELEASED", JsonPath.read(release.body(), "$.status"));
        assertEquals(5, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.reservedQuantity")).intValue());

        HttpResponse<String> replay = delete("/v1/inventory/reservations/" + reservationId
                + "?reason=CUSTOMER_CANCELLED", "release-action-2", "corr-release-action-2");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals("RELEASED", JsonPath.read(replay.body(), "$.status"));
        assertEquals(0, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.reservedQuantity")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.released.v1' AND aggregate_id = ?
                """, Integer.class, reservationId));
        String releasedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE event_type = 'inventory.stock.released.v1' AND aggregate_id = ?
                """, String.class, reservationId);
        assertTrue(releasedPayload.contains("CUSTOMER_CANCELLED"));
    }

    @Test
    void validationUnknownStockInsufficientStockAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/inventory/reservations"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"orderId":"ord_x","lines":[{"sku":"SKU-X","quantity":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = post("/v1/inventory/reservations", "res-invalid-1", "corr-invalid-1", """
                {"orderId":"","lines":[]}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unknown = post("/v1/inventory/reservations", "res-unknown-1", "corr-unknown-1", """
                {"orderId":"ord_unknown_1","lines":[{"sku":"SKU-MISSING","quantity":1}]}
                """);
        assertEquals(404, unknown.statusCode(), unknown.body());
        assertEquals("STOCK_ITEM_NOT_FOUND", JsonPath.read(unknown.body(), "$.code"));

        assertEquals(200, post("/v1/inventory/adjustments", "adj-ins-1", "corr-adj-ins-1", """
                {"sku":"SKU-INS-1","delta":3,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());
        HttpResponse<String> tooMuch = post("/v1/inventory/reservations", "res-ins-1", "corr-res-ins-1", """
                {"orderId":"ord_ins_1","lines":[{"sku":"SKU-INS-1","quantity":4}]}
                """);
        assertEquals(409, tooMuch.statusCode(), tooMuch.body());
        assertEquals("INSUFFICIENT_STOCK", JsonPath.read(tooMuch.body(), "$.code"));

        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-ins-2", "corr-res-ins-2", """
                {"orderId":"ord_ins_2","lines":[{"sku":"SKU-INS-1","quantity":2}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        HttpResponse<String> badAdjust = post("/v1/inventory/adjustments", "adj-ins-2", "corr-adj-ins-2", """
                {"sku":"SKU-INS-1","delta":-2,"reason":"DAMAGE","actorRef":"admin_synthetic"}
                """);
        assertEquals(409, badAdjust.statusCode(), badAdjust.body());
        assertEquals("INSUFFICIENT_STOCK", JsonPath.read(badAdjust.body(), "$.code"));

        HttpResponse<String> notFoundStock = get("/v1/inventory/SKU-MISSING");
        assertEquals(404, notFoundStock.statusCode(), notFoundStock.body());
        assertEquals("STOCK_ITEM_NOT_FOUND", JsonPath.read(notFoundStock.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("inventory-service"));
    }

    @Test
    void concurrentReservationsDoNotOversell() throws Exception {
        assertEquals(200, post("/v1/inventory/adjustments", "adj-conc-1", "corr-adj-conc-1", """
                {"sku":"SKU-CONC-1","delta":1,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());

        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int i = 0; i < 2; i++) {
                int index = i;
                futures.add(executor.submit(() -> {
                    ready.countDown();
                    start.await();
                    HttpResponse<String> response = post("/v1/inventory/reservations",
                            "res-conc-" + index, "corr-conc-" + index, """
                                    {"orderId":"ord_conc_%d","lines":[{"sku":"SKU-CONC-1","quantity":1}]}
                                    """.formatted(index));
                    return response.statusCode();
                }));
            }
            ready.await();
            start.countDown();
            int created = 0;
            int conflicts = 0;
            for (Future<Integer> future : futures) {
                int status = future.get();
                if (status == 201) {
                    created++;
                } else if (status == 409) {
                    conflicts++;
                }
            }
            assertEquals(1, created);
            assertEquals(1, conflicts);
        }
        HttpResponse<String> stock = get("/v1/inventory/SKU-CONC-1");
        assertEquals(1, ((Number) JsonPath.read(stock.body(), "$.onHandQuantity")).intValue());
        assertEquals(1, ((Number) JsonPath.read(stock.body(), "$.reservedQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(stock.body(), "$.availableQuantity")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM reservation_lines WHERE sku = 'SKU-CONC-1'
                """, Integer.class));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndAdjustmentActorIntegrity() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/inventory/SKU-SEC-1"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/inventory/SKU-SEC-1", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/inventory/SKU-SEC-1", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> adminAdjust = postWithToken("/v1/inventory/adjustments", "adj-sec-1",
                adminToken, "corr-sec-adm-1", """
                        {"sku":"SKU-SEC-1","delta":20,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                        """);
        assertEquals(200, adminAdjust.statusCode(), adminAdjust.body());
        assertEquals(20, ((Number) JsonPath.read(adminAdjust.body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> readerGet = getWithToken("/v1/inventory/SKU-SEC-1", readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        HttpResponse<String> readerAdjust = postWithToken("/v1/inventory/adjustments", "adj-sec-reader",
                readerToken, "corr-sec-reader", """
                        {"sku":"SKU-SEC-1","delta":1,"reason":"RESTOCK","actorRef":"reader_user"}
                        """);
        assertEquals(403, readerAdjust.statusCode(), readerAdjust.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerAdjust.body(), "$.code"));
        HttpResponse<String> readerReserve = postWithToken("/v1/inventory/reservations", "res-sec-reader",
                readerToken, "corr-sec-reader-res", """
                        {"orderId":"ord_sec_reader","lines":[{"sku":"SKU-SEC-1","quantity":1}]}
                        """);
        assertEquals(403, readerReserve.statusCode(), readerReserve.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerReserve.body(), "$.code"));

        HttpResponse<String> writerAdjust = postWithToken("/v1/inventory/adjustments", "adj-sec-writer",
                writerToken, "corr-sec-writer", """
                        {"sku":"SKU-SEC-1","delta":5,"reason":"RESTOCK","actorRef":"writer_user"}
                        """);
        assertEquals(200, writerAdjust.statusCode(), writerAdjust.body());
        assertEquals(25, ((Number) JsonPath.read(writerAdjust.body(), "$.onHandQuantity")).intValue());
        HttpResponse<String> writerGet = getWithToken("/v1/inventory/SKU-SEC-1", writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> spoofed = postWithToken("/v1/inventory/adjustments", "adj-sec-spoof",
                adminToken, "corr-sec-spoof", """
                        {"sku":"SKU-SEC-1","delta":1,"reason":"RESTOCK","actorRef":"another_actor"}
                        """);
        assertEquals(403, spoofed.statusCode(), spoofed.body());
        assertEquals("FORBIDDEN", JsonPath.read(spoofed.body(), "$.code"));
        assertEquals(25, ((Number) JsonPath.read(
                getWithToken("/v1/inventory/SKU-SEC-1", adminToken).body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return postWithToken(path, idempotencyKey, adminToken, correlationId, body);
    }

    private HttpResponse<String> postWithToken(
            String path, String idempotencyKey, String token, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody())
                .build());
    }

    private HttpResponse<String> delete(String path, String idempotencyKey, String correlationId) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .DELETE()
                .build());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, adminToken);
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
                {"name":"%s","description":"Inventory API scope %s","protocol":"openid-connect",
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
                   {"name":"inventory-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}},
                   {"name":"actor-ref","protocol":"openid-connect",
                    "protocolMapper":"oidc-usermodel-property-mapper",
                    "config":{"user.attribute":"username","claim.name":"actor_ref",
                    "jsonType.label":"String","access.token.claim":"true","id.token.claim":"false"}}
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

cd "$APP_ROOT/services/inventory-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

Expected inventory-service test output after applying this slice:

```text
BUILD SUCCESSFUL
ReservationStatusTest > lifecycleAllowsOnlyHeldToTerminalTransition() PASSED
InventoryServiceIntegrationTests > adjustmentReservationCommitLifecycleAndIdempotencyWork() PASSED
InventoryServiceIntegrationTests > releaseRestoresAvailabilityAndIsIdempotent() PASSED
InventoryServiceIntegrationTests > validationUnknownStockInsufficientStockAndHealthContractsWork() PASSED
InventoryServiceIntegrationTests > concurrentReservationsDoNotOversell() PASSED
InventoryServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndAdjustmentActorIntegrity() PASSED
```

Root validation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all 8 services build and test successfully with secured catalog, order and inventory
services. Note that root scripts start real Docker dependencies and may take several minutes; all
mandatory gates must pass before deployment is allowed.

Static diagnostics validation performed in temporary copy:

- Eclipse ECJ `-warn:+resource,+unused` on inventory-service main + test sources: 0 warnings.
- No `@SuppressWarnings("resource")` used anywhere.
- Build/test validated in temporary copy with all 8 services; root `build-all.sh` passed.

## Manual local run and authenticated HTTP flow

Start PostgreSQL:

```bash
docker run --rm -d --name ecom-inventory-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=inventory \
  -e POSTGRES_USER=inventory \
  -e POSTGRES_PASSWORD=inventory \
  postgres:18.7
```

Start Keycloak on loopback HTTP:

```bash
docker run --rm -d --name ecom-inventory-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

Configure realm `inventory-proof`, public client `inventory-service` with audience mapper
`inventory-service` and username-sourced `actor_ref` mapper, optional scopes
`inventory.read`/`inventory.write`, and synthetic users `admin_synthetic`, `reader_user`,
`writer_user` as in the integration test. Obtain a token:

```bash
TOKEN=$(curl -s -X POST \
  http://127.0.0.1:18080/realms/inventory-proof/protocol/openid-connect/token \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=password' \
  --data-urlencode 'client_id=inventory-service' \
  --data-urlencode 'username=admin_synthetic' \
  --data-urlencode 'password=admin-pass' \
  --data-urlencode 'scope=openid inventory.read inventory.write' | jq -r .access_token)
```

Run service:

```bash
cd "$APP_ROOT/services/inventory-service"
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/inventory-proof \
OAUTH_AUDIENCE=inventory-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/inventory \
./gradlew --no-daemon bootRun
```

Authenticated and negative smoke calls:

```bash
curl -i -X POST http://localhost:8080/v1/inventory/adjustments \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-adjust-001' \
  -H 'X-Correlation-Id: local-inventory-1' \
  -d '{"sku":"SKU-001","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}'

curl -i http://localhost:8080/v1/inventory/SKU-001 \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/inventory/SKU-001
# 401 UNAUTHENTICATED Problem Details

curl -i -X POST http://localhost:8080/v1/inventory/adjustments \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-adjust-spoof' \
  -d '{"sku":"SKU-001","delta":1,"reason":"RESTOCK","actorRef":"spoofed_actor"}'
# 403 FORBIDDEN (actor integrity)

curl -i http://localhost:8080/health/live
# 200 without token
```

Cleanup:

```bash
docker rm -f ecom-inventory-postgres ecom-inventory-keycloak
```

## Deployment report gate

For real deployment, the deployment report must be generated only from executed checks and must
record PASS/FAIL for every required category: unit, integration, contract, smoke, complete HTTP
flow, edge case, chaos/failure injection , regression, white box, ad-hoc and black-box tests. Any failure or skipped mandatory check
must mark the deployment report FAILED and block deployment. Local PostgreSQL/Keycloak validation is
a pre-deployment prerequisite, not a cloud deployment result.

## Follow-up queue

This slice is `12`. Next reference in follow-up queue is
`13-PAYMENT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`, then security slices for
invoice/audit/notification/analytics (`14`–`17`), then outbox Kafka relay/schema compatibility
slices (`18+`), then remaining deferred slices. No applied slice may be overwritten; create a new
numbered reference `.md` each time.
