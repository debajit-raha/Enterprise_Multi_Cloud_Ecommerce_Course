# 11 — order-service — Security Slice (OAuth2 Resource Server, Scopes, Order Ownership / IDOR Protection and RFC 9457 Security Errors) Full Reference

> **Reference order:** 11 of creation log (follow-up reference 03; first-slice references are 01–08)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Service:** `order-service`
> **Slice:** FOLLOW-UP UPDATE slice — OAuth2 resource-server security, JWT issuer/audience validation, `orders.write` / `orders.read.own` / `orders.read.all` scopes, deny-by-default, object-level order ownership enforcement and RFC 9457 401/403 responses
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build` passed; order + security/ownership tests all passed)
> **Predecessor references:** `02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` (order first slice, immutable) and `10-CATALOG-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (latest applied security reference introducing the shared OAuth2 resource-server dependency alias)
> **Successor in follow-up queue:** `12-INVENTORY-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** provide the complete self-contained implementation and validation reference for the `order-service` security slice. It secures the order API with Spring Security OAuth2 resource-server JWT validation against a real local Keycloak 26.8.2 container, enforces `orders.write` / `orders.read.own` / `orders.read.all` scopes with deny-by-default, enforces customer ownership on create/get/cancel to block IDOR, and returns RFC 9457 Problem Details for 401/403 with correlation IDs. This is a new numbered reference; reference `02` remains immutable.
> **File status marking used by this reference:** Existing order-service files changed by this slice are `UPDATED`; new files are `NEW`; unchanged wrapper files are `COPIED`/`REFERENCE CHECK`; lockfiles are `GENERATED`. `gradle/libs.versions.toml` is unchanged by this slice because reference `10` already added the `spring-security-oauth2-resource-server` alias.
> **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later slice (for example `12-INVENTORY-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`); never overwrite this document or edit applied files for an unrelated feature slice.
> **Production deployment gate:** no deployment is allowed unless all applicable feature gates pass — unit/integration/contract/smoke/edge-case/chaos/black-box/complete HTTP flow tests with real local dependencies (PostgreSQL 18.7 and Keycloak 26.8.2 Testcontainers) — and a deployment report is generated showing PASS for every required check. A failed or skipped gate must produce a FAILED deployment report and block deployment. No production cloud claim is made from local database/Keycloak results; real AWS/cloud behavior and production identity-provider federation require an approved cloud lab with account/region/budget.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 11)

**Analogy in plain words:** A hotel clerk must not hand room keys to a guest who knows another guest’s room number. The wristband proves who you are (issuer/audience/scope); the room label (customerRef) must match the name on the wristband.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Wristband check | **OAuth2 resource server JWT validation** | Reject missing/invalid/wrong-audience tokens with 401. | Anyone could call order APIs. |
| Your own room only | **Ownership via customer_id claim + read.own/read.all** | Customers see/cancel only their orders; admin read.all reads all. | IDOR: customer reads another customer order. |
| Name on form matches badge | **customerRef in body equals token customer identity** | Stops spoofing orders under another customer. | Fake orders for other users. |
| Security error etiquette | **401 UNAUTHENTICATED / 403 FORBIDDEN Problem Details** | Consistent, non-leaky errors with correlation ID. | Token internals/stack traces leak. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply order SecurityConfig/error handlers/actor + test updates. | Makes order API a stateless OAuth2 resource server. | Build passes. |
| 2 | Run order tests with real Keycloak 26.8.2 + PostgreSQL 18.7. | Proves audience/scope/ownership and cross-customer IDOR rejection. | Order tests PASSED. |
| 3 | Test customer A token reading/cancelling customer B order. | Verifies IDOR control. | 403 FORBIDDEN Problem Details. |
| 4 | Test wrong audience and missing scope. | Confirms authentication vs authorization split. | Wrong audience 401; missing scope 403. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/order-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Validate JWT issuer/audience/signature"]:::security
    S2["2. Require orders.write/read scopes"]:::security
    S3["3. Compare token customer claim with order owner/body"]:::security
    S4["4. Allow read.all for admin role only"]:::verify
    S5["5. Real Keycloak tests prove 401/403/IDOR blocks"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Why this is a follow-up slice on an applied service

`order-service` first slice was applied and validated from reference `02`. Per the immutability rule,
reference `02` and its files are not overwritten; this new numbered reference documents the complete
security update slice and exactly which files are `UPDATED`/`NEW`.

## Important implementation notes (validated)

1. **Real local identity provider, not a mock:** integration tests run the pinned official Keycloak
   image `quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406`
   in `start-dev` mode and configure realm `orders-proof`, client `order-service` (audience mapper
   `order-service` plus `customer_id` mapper sourced from the synthetic username), client
   `other-client` (wrong-audience test), client scopes `orders.write`, `orders.read.own`,
   `orders.read.all`, and users `cust_admin_001`, `cust_security_a`, `cust_security_b`,
   `cust_auditor`, `cust_writer`. Tokens are obtained through the real OIDC password grant endpoint.
2. **Loopback binding is required for HTTP Keycloak 26 dev mode:** Keycloak treats non-loopback
   requests as requiring HTTPS. The test container binds container port `8080` to `127.0.0.1` via
   `withCreateContainerCmdModifier` + `PortBinding(Ports.Binding.bindIp("127.0.0.1"), ...)`. The
   returned container is assigned in the static initializer to avoid ignoring an AutoCloseable
   result (ECJ `-warn:+resource,+unused` reports 0 warnings). Wait strategy uses the real Keycloak
   startup log line `Listening on: http://0.0.0.0:8080` with a 120s timeout.
3. **Issuer normalization:** `SecurityConfig.jwtDecoder` strips a trailing slash from the configured
   issuer, uses `JwtValidators.createDefaultWithIssuer(normalizedIssuer)` (timestamp + issuer) and a
   custom audience validator requiring configured `audience` (`order-service`) in `aud`. JWKS is
   loaded from `<issuer>/protocol/openid-connect/certs`.
4. **Scope rules:** Spring Security maps JWT `scope`/`scp` claims to `SCOPE_*` authorities.
   `POST /v1/orders` and `POST /v1/orders/*/cancel` require `SCOPE_orders.write`;
   `GET /v1/orders/*` requires `SCOPE_orders.read.own` or `SCOPE_orders.read.all`; public routes
   `/health/live`, `/health/ready`, `/actuator/info`; `anyRequest().denyAll()`.
5. **Object-level ownership / IDOR protection:** `OrderActor.from(JwtAuthenticationToken)` extracts
   `customer_id` (fallback `sub`) and `canReadAll`. `OrderService`:
   - create: requires `actor.customerRef == request.customerRef` before idempotency lookup/insert
     (mismatch -> `OrderAccessDeniedException` -> `403 FORBIDDEN`);
   - get: requires `canReadAll` or ownership (else `403 FORBIDDEN`);
   - cancel: requires ownership of target order before state/idempotency mutation (else `403 FORBIDDEN`).
   Cross-customer read and cancel attempts are validated in the integration test and the order stays
   `PENDING_PAYMENT`.
6. **Problem Details security responses:** `RestAuthenticationEntryPoint` emits
   `401 UNAUTHENTICATED`; `RestAccessDeniedHandler` emits `403 FORBIDDEN`; controller/service
   ownership failure emits `403 FORBIDDEN` through `ProblemDetailsExceptionHandler`; all use
   `application/problem+json`, include request instance and `correlationId`. Handlers wrap
   `response.getOutputStream()` in try-with-resources for clean ECJ resource analysis without
   suppressions.
7. **Stateless:** CSRF disabled only for this stateless bearer-token API, sessions `STATELESS`; no
   cookies/login form; no default HTTP Basic.
8. **Existing order behavior preserved:** existing 3 integration tests now send admin bearer tokens
   (`cust_admin_001` customer identity) and still pass; `OrderStatusTest` remains unchanged; health
   and info remain public.
9. **No suppressions/workarounds:** no `@SuppressWarnings("resource")`; ECJ
   `-warn:+resource,+unused` reports 0 warnings on order-service main + test sources.
10. **Local dependencies are real:** PostgreSQL 18.7 Testcontainer and Keycloak 26.8.2 Testcontainer;
    neither is a mock. Real cloud/IdP federation remains deferred.

## Scope of this security slice

Implemented:

- OAuth2 resource server with JWT verification (JWKS), issuer and audience validation.
- Scope-based authorization: `orders.write`, `orders.read.own`, `orders.read.all`; deny-by-default.
- Object-level ownership enforcement for order create, read and cancel (IDOR protection).
- RFC 9457 `401 UNAUTHENTICATED` / `403 FORBIDDEN` with correlation ID.
- Real Keycloak Testcontainers + integration test: no token, malformed token, wrong audience,
  customer A own create/read, customer B read/cancel of A's order denied, cross-customer create
  denied, `read.all` auditor can read but cannot create, `orders.write` writer-only can create but
  cannot read with `read.own` absent, public health without token.
- README security/local Keycloak manual smoke instructions.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- Applying equivalent security slices to inventory/payment/invoice/audit/notification/analytics
  services (`12`–`17`).
- Internal service endpoints (`/internal/**`) and service-to-service client-credentials policies;
  order history/list endpoints; checkout saga/inventory/payment integration.
- Production identity-provider federation (Cognito/Entra/Keycloak production realm), refresh-token
  rotation/BFF cookies for browsers (not applicable to this stateless API resource-server slice),
  mTLS/service mesh, rate limiting/WAF, PQC/TLS lab.
- Outbox Kafka relay/schema registry, Terraform/Keycloak/IAM IaC, real AWS cloud verification, full
  OpenAPI contract tests, chaos/black-box deployment suite and deployment report generation.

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
    └── order-service/
        ├── build.gradle                           # UPDATED: + OAuth2 resource server starter
        ├── README.md                              # UPDATED: security + ownership + local Keycloak
        ├── src/main/resources/
        │   └── application.yml                    # UPDATED: ecommerce.security issuer-uri/audience
        ├── src/main/java/com/example/ecommerce/order/
        │   ├── api/
        │   │   ├── OrderController.java           # UPDATED: JwtAuthenticationToken -> OrderActor
        │   │   └── ProblemDetailsExceptionHandler.java # UPDATED: OrderAccessDeniedException -> 403
        │   ├── config/
        │   │   └── SecurityConfig.java            # NEW
        │   ├── domain/
        │   │   └── OrderAccessDeniedException.java # NEW
        │   ├── security/
        │   │   └── OrderActor.java                # NEW
        │   ├── service/
        │   │   └── OrderService.java              # UPDATED: ownership checks before mutation/read
        │   └── web/
        │       ├── RestAuthenticationEntryPoint.java # NEW
        │       └── RestAccessDeniedHandler.java      # NEW
        ├── src/test/java/com/example/ecommerce/order/
        │   └── OrderServiceIntegrationTests.java  # UPDATED: Keycloak + security/IDOR test + auth headers
        ├── gradlew / gradlew.bat / gradle-wrapper.jar # COPIED unchanged
        ├── gradle/wrapper/gradle-wrapper.properties   # REFERENCE CHECK unchanged
        ├── gradle.lockfile                            # GENERATED by --write-locks
        └── settings-gradle.lockfile                   # GENERATED by --write-locks
```

Unchanged files from reference `02` (not modified by this slice): `OrderServiceApplication.java`,
`CancelOrderRequest.java`, `CreateOrderRequest.java`, `OrderLineResponse.java`, `OrderResponse.java`,
`ClockConfig.java`, `Order.java`, `OrderLine.java`, `OrderNotFoundException.java`,
`OrderStateConflictException.java`, `OrderStatus.java`, `OrderEventFactory.java`, `OutboxEvent.java`,
`JdbcOrderRepository.java`, `OrderRepository.java`, `CorrelationIdFilter.java`,
`PlatformHealthController.java`, `OrderStatusTest.java`, `application-local.yml`, V1 Flyway
migration, `settings.gradle`, `Dockerfile`, wrapper files, and shared `gradle/libs.versions.toml`
(alias already introduced by reference `10`).

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/order-service/build.gradle` | UPDATED | Adds `implementation libs.spring.security.oauth2.resource.server` (alias already added by reference 10) so order-service is an OAuth2 resource server. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.security.issuer-uri` (`OAUTH_ISSUER_URI`, default local Keycloak `orders-proof` realm URL) and `ecommerce.security.audience` (`OAUTH_AUDIENCE`, default `order-service`). |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java` | NEW | Stateless Spring Security filter chain: public health/info, `orders.write` POST create/cancel, `orders.read.own`/`orders.read.all` GET order, deny-all fallback, JWT decoder with issuer + audience validation, RFC 9457 entry point/access-denied handlers. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/security/OrderActor.java` | NEW | Authenticated actor abstraction: extracts `customer_id` JWT claim (fallback `sub`) and `SCOPE_orders.read.all`; enforces create/cancel ownership match and own-vs-all read access. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderAccessDeniedException.java` | NEW | Domain exception for object-level authorization failures; mapped to `403 FORBIDDEN` Problem Details. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/RestAuthenticationEntryPoint.java` | NEW | Returns `401 UNAUTHENTICATED` Problem Details with correlation ID for missing/invalid/expired/wrong-audience JWT; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/RestAccessDeniedHandler.java` | NEW | Returns `403 FORBIDDEN` Problem Details with correlation ID when authenticated principal lacks required scope; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java` | UPDATED | Injects `JwtAuthenticationToken` and converts to `OrderActor` for create/get/cancel so service layer enforces ownership on every order operation. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java` | UPDATED | Enforces ownership before create (body customerRef must match actor), on get (own or read.all, else 403) and on cancel (own target order, else 403) before idempotency/state mutation. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java` | UPDATED | Adds `OrderAccessDeniedException` handler returning `403 FORBIDDEN` RFC 9457 Problem Details with correlation ID. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java` | UPDATED | Adds real Keycloak 26.8.2 Testcontainer (loopback-bound port via static block field reassignment), realm/client/scopes/customer_id mapper/users, bearer headers on existing order tests, and security/IDOR test for 401/403/audience/scope/ownership/public health. |
| `04_APPLICATION/ecommerce-platform/services/order-service/README.md` | UPDATED | Documents scope rules, ownership model, issuer/audience env vars, local PostgreSQL/Keycloak run and authenticated smoke calls. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradlew` | COPIED | Gradle wrapper Unix script unchanged from reference 02. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradlew.bat` | COPIED | Gradle wrapper Windows script unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar unchanged binary. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle/wrapper/gradle-wrapper.properties` | REFERENCE CHECK | Gradle 9.9.4 wrapper pin unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile` | GENERATED | Updated dependency lock file produced by `--write-locks` after adding OAuth2 resource server starter. |
| `04_APPLICATION/ecommerce-platform/services/order-service/settings-gradle.lockfile` | GENERATED | Settings/buildscript lock file produced by `--write-locks` (verified unchanged state). |

---

# 2. Updated build, runtime and documentation files

## File: `04_APPLICATION/ecommerce-platform/services/order-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/build.gradle`

Full path from application repository root:
`services/order-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Ordering bounded context service'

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

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application.yml`

Full path from application repository root:
`services/order-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: order-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/orders}
    username: ${DB_USERNAME:orders}
    password: ${DB_PASSWORD:orders}
    hikari:
      maximum-pool-size: 10
      connection-timeout: 3000
  flyway:
    enabled: true
    locations: classpath:db/migration
    baseline-on-migrate: false

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/orders-proof}
    audience: ${OAUTH_AUDIENCE:order-service}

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
    name: order-service
    description: Ordering bounded context service
    version: 0.1.0-SNAPSHOT
```

## File: `04_APPLICATION/ecommerce-platform/services/order-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/README.md`

Full path from application repository root:
`services/order-service/README.md`

```markdown
# order-service — Ordering bounded context

Bounded implementation slice for the Ordering service with OAuth2 resource-server security:

- `POST /v1/orders` — creates a `PENDING_PAYMENT` order with `Idempotency-Key`; requires
  `orders.write` and the request `customerRef` must match the authenticated customer identity
- `GET /v1/orders/{orderId}` — returns the order and lines; requires `orders.read.own` for the
  owning customer or `orders.read.all` for staff/service readers
- `POST /v1/orders/{orderId}/cancel` — cancels an allowed state with `Idempotency-Key`; requires
  `orders.write` and ownership of the target order
- PostgreSQL persistence via Flyway migration
- transactional outbox row written atomically with the order mutation
- RFC 9457 Problem Details error responses with correlation ID
- `/health/live`, `/health/ready` and `/actuator/info`

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `POST /v1/orders` and `POST /v1/orders/{orderId}/cancel` require `SCOPE_orders.write`.
- `GET /v1/orders/{orderId}` requires `SCOPE_orders.read.own` or `SCOPE_orders.read.all`.
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/orders-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `order-service`). Tokens must contain the
  configured issuer (normalised without a trailing slash) and audience.
- Customer identity comes from JWT claim `customer_id` (falling back to `sub`). Creating orders or
  cancelling orders for a different `customerRef` is rejected with `403 FORBIDDEN`. Reading another
  customer's order requires `orders.read.all` and is otherwise rejected with `403 FORBIDDEN`.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope or
  ownership failures return `403 FORBIDDEN`; both include the request correlation ID.

Out of scope for this slice: synchronous calls to inventory and payment, outbox Kafka relay, order
history/list endpoints, production identity-provider federation, real payment/cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-orders-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=orders \
  -e POSTGRES_USER=orders \
  -e POSTGRES_PASSWORD=orders \
  postgres:18.7
```

Run the service:

```bash
cd services/order-service
./gradlew --no-daemon bootRun
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode with loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-orders-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `orders-proof`, public client `order-service` with audience
mapper `order-service`, a `customer_id` mapper sourced from username, optional scopes `orders.write`,
`orders.read.own` and `orders.read.all`, and synthetic users whose usernames are customer references
(`cust_admin_001`, `cust_security_a`, `cust_security_b`, `cust_auditor`, `cust_writer`).

Run service with security configuration:

```bash
cd services/order-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/orders-proof \
OAUTH_AUDIENCE=order-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/orders \
./gradlew --no-daemon bootRun
```

Smoke create with a bearer token carrying `orders.write` and username `cust_security_a`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/orders \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-order-001' \
  -H 'X-Correlation-Id: local-orders-1' \
  -d '{"customerRef":"cust_security_a","currency":"USD","lines":[{"sku":"SKU-001","quantity":1,"unitPriceMinor":1299}]}'

curl -i http://localhost:8080/v1/orders/<ORDER_ID>
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

DynamoDB is not used by order-service; PostgreSQL 18.7 and Keycloak 26.8.2 are real local
dependencies, not mocks. Cloud behavior remains unverified until the approved cloud lab runs.
```

---

# 3. New security Java files

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java`

Full path from application repository root:
`services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java`

```java
package com.example.ecommerce.order.config;

import com.example.ecommerce.order.web.RestAccessDeniedHandler;
import com.example.ecommerce.order.web.RestAuthenticationEntryPoint;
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
                        .requestMatchers(HttpMethod.POST, "/v1/orders").hasAuthority("SCOPE_orders.write")
                        .requestMatchers(HttpMethod.POST, "/v1/orders/*/cancel")
                        .hasAuthority("SCOPE_orders.write")
                        .requestMatchers(HttpMethod.GET, "/v1/orders/*")
                        .hasAnyAuthority("SCOPE_orders.read.own", "SCOPE_orders.read.all")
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

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/security/OrderActor.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/security/OrderActor.java`

Full path from application repository root:
`services/order-service/src/main/java/com/example/ecommerce/order/security/OrderActor.java`

```java
package com.example.ecommerce.order.security;

import com.example.ecommerce.order.domain.OrderAccessDeniedException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.util.StringUtils;

import java.util.Objects;

public record OrderActor(String customerRef, boolean canReadAll) {
    public static final String CUSTOMER_ID_CLAIM = "customer_id";
    private static final String SCOPE_PREFIX = "SCOPE_";

    public static OrderActor from(JwtAuthenticationToken authentication) {
        Objects.requireNonNull(authentication, "authentication");
        String customerId = authentication.getToken().getClaimAsString(CUSTOMER_ID_CLAIM);
        String subject = authentication.getToken().getSubject();
        String resolvedCustomerRef = StringUtils.hasText(customerId) ? customerId.trim() : subject;
        boolean readAll = authentication.getAuthorities().stream()
                .anyMatch(authority -> (SCOPE_PREFIX + "orders.read.all").equals(authority.getAuthority()));
        return new OrderActor(resolvedCustomerRef, readAll);
    }

    public void requireOwnership(String targetCustomerRef) {
        if (!StringUtils.hasText(customerRef) || !customerRef.equals(targetCustomerRef)) {
            throw new OrderAccessDeniedException(
                    "Authenticated customer is not allowed to modify orders for another customer");
        }
    }

    public void requireReadAccess(String orderCustomerRef) {
        if (!canReadAll && (customerRef == null || !customerRef.equals(orderCustomerRef))) {
            throw new OrderAccessDeniedException("Authenticated customer cannot access this order");
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderAccessDeniedException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderAccessDeniedException.java`

Full path from application repository root:
`services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderAccessDeniedException.java`

```java
package com.example.ecommerce.order.domain;

public class OrderAccessDeniedException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderAccessDeniedException(String message) {
        super(message);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/RestAuthenticationEntryPoint.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/RestAuthenticationEntryPoint.java`

Full path from application repository root:
`services/order-service/src/main/java/com/example/ecommerce/order/web/RestAuthenticationEntryPoint.java`

```java
package com.example.ecommerce.order.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/RestAccessDeniedHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/RestAccessDeniedHandler.java`

Full path from application repository root:
`services/order-service/src/main/java/com/example/ecommerce/order/web/RestAccessDeniedHandler.java`

```java
package com.example.ecommerce.order.web;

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

# 4. Updated order API, service and integration test (complete files)

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Full path from application repository root:
`services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.security.OrderActor;
import com.example.ecommerce.order.service.OrderService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/orders")
public class OrderController {
    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public OrderResponse createOrder(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.createOrder(request, idempotencyKey, OrderActor.from(authentication));
        return OrderResponse.from(order);
    }

    @GetMapping("/{orderId}")
    public OrderResponse getOrder(
            @PathVariable("orderId") String orderId,
            JwtAuthenticationToken authentication) {
        return OrderResponse.from(orderService.getOrder(orderId, OrderActor.from(authentication)));
    }

    @PostMapping("/{orderId}/cancel")
    public OrderResponse cancelOrder(
            @PathVariable("orderId") String orderId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CancelOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.cancelOrder(orderId, idempotencyKey, request, OrderActor.from(authentication));
        return OrderResponse.from(order);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

Full path from application repository root:
`services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.IdempotencyConflictException;
import com.example.ecommerce.order.domain.OrderAccessDeniedException;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.web.CorrelationIdFilter;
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
    @ExceptionHandler(OrderNotFoundException.class)
    ProblemDetail handleNotFound(OrderNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Order not found", "ORDER_NOT_FOUND", ex.getMessage(), request);
    }

    @ExceptionHandler(OrderAccessDeniedException.class)
    ProblemDetail handleAccessDenied(OrderAccessDeniedException ex, HttpServletRequest request) {
        return problem(HttpStatus.FORBIDDEN, "Forbidden", "FORBIDDEN", ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
                ex.getMessage(), request);
    }

    @ExceptionHandler(OrderStateConflictException.class)
    ProblemDetail handleStateConflict(OrderStateConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Order state conflict", "ORDER_STATE_CONFLICT",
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

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

Full path from application repository root:
`services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

```java
package com.example.ecommerce.order.service;

import com.example.ecommerce.order.api.CancelOrderRequest;
import com.example.ecommerce.order.api.CreateOrderRequest;
import com.example.ecommerce.order.domain.IdempotencyConflictException;
import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OrderEventFactory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import com.example.ecommerce.order.repository.OrderRepository;
import com.example.ecommerce.order.security.OrderActor;
import com.example.ecommerce.order.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

@Service
public class OrderService {
    private final OrderRepository repository;
    private final OrderEventFactory eventFactory;
    private final Clock clock;

    public OrderService(OrderRepository repository, OrderEventFactory eventFactory, Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.clock = clock;
    }

    @Transactional
    public Order createOrder(CreateOrderRequest request, String idempotencyKey, OrderActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String customerRef = request.customerRef().trim();
        actor.requireOwnership(customerRef);
        String currency = request.currency().trim();
        List<OrderLine> lines = buildLines(request.lines());
        long totalAmountMinor = total(lines);
        String requestHash = requestHash(customerRef, currency, lines);

        Optional<Order> existing = repository.findByCustomerRefAndIdempotencyKey(customerRef, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different request payload");
            }
            return existing.get();
        }

        Instant now = clock.instant();
        Order order = new Order(
                "ord_" + UUID.randomUUID().toString().replace("-", ""),
                customerRef,
                OrderStatus.PENDING_PAYMENT,
                totalAmountMinor,
                currency,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                null,
                now,
                now,
                0,
                lines);
        OutboxEvent event = eventFactory.orderPlaced(order);
        repository.insert(order, event);
        return order;
    }

    @Transactional(readOnly = true)
    public Order getOrder(String orderId, OrderActor actor) {
        Order order = repository.findById(orderId).orElseThrow(() -> new OrderNotFoundException(orderId));
        actor.requireReadAccess(order.customerRef());
        return order;
    }

    @Transactional
    public Order cancelOrder(
            String orderId, String idempotencyKey, CancelOrderRequest request, OrderActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        Order current = repository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        actor.requireOwnership(current.customerRef());
        if (current.status() == OrderStatus.CANCELLED && key.equals(current.cancelIdempotencyKey())) {
            return current;
        }
        if (!current.status().canTransitionTo(OrderStatus.CANCELLED)) {
            throw new OrderStateConflictException(
                    "Order " + orderId + " cannot be cancelled from state " + current.status());
        }
        Instant now = clock.instant();
        Order cancelled = new Order(
                current.id(),
                current.customerRef(),
                OrderStatus.CANCELLED,
                current.totalAmountMinor(),
                current.currency(),
                current.idempotencyKey(),
                current.requestHash(),
                current.correlationId(),
                key,
                current.createdAt(),
                now,
                current.version() + 1,
                current.lines());
        OutboxEvent event = eventFactory.orderCancelled(cancelled, request.reason().trim());
        repository.updateCancellation(cancelled, event);
        return cancelled;
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static List<OrderLine> buildLines(List<CreateOrderRequest.OrderLineRequest> requestLines) {
        List<OrderLine> lines = new ArrayList<>();
        Set<String> skus = new HashSet<>();
        for (CreateOrderRequest.OrderLineRequest requestLine : requestLines) {
            String sku = requestLine.sku().trim();
            if (!skus.add(sku)) {
                throw new IllegalArgumentException("Duplicate SKU in order: " + sku);
            }
            long lineTotal;
            try {
                lineTotal = Math.multiplyExact((long) requestLine.quantity(), requestLine.unitPriceMinor());
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Line total overflow for SKU " + sku, ex);
            }
            lines.add(new OrderLine(sku, requestLine.quantity(), requestLine.unitPriceMinor(), lineTotal));
        }
        return lines;
    }

    private static long total(List<OrderLine> lines) {
        long total = 0;
        for (OrderLine line : lines) {
            try {
                total = Math.addExact(total, line.lineTotalMinor());
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Order total overflow", ex);
            }
        }
        return total;
    }

    private static String requestHash(String customerRef, String currency, List<OrderLine> lines) {
        StringBuilder canonical = new StringBuilder(customerRef).append('|').append(currency);
        for (OrderLine line : lines) {
            canonical.append('|')
                    .append(line.sku())
                    .append(':')
                    .append(line.quantity())
                    .append(':')
                    .append(line.unitPriceMinor());
        }
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(canonical.toString().getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full path from application repository root:
`services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

```java
package com.example.ecommerce.order;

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
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class OrderServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "orders-proof";
    private static final String AUDIENCE = "order-service";
    private static final String ADMIN_CUSTOMER_REF = "cust_admin_001";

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
    static String customerAToken;
    static String customerBToken;
    static String auditorToken;
    static String writerOnlyToken;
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
        createClientScope(adminAccessToken, "orders.write");
        createClientScope(adminAccessToken, "orders.read.own");
        createClientScope(adminAccessToken, "orders.read.all");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("orders.write", "orders.read.own", "orders.read.all"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_CUSTOMER_REF, "admin-pass");
        createUser(adminAccessToken, "cust_security_a", "customer-a-pass");
        createUser(adminAccessToken, "cust_security_b", "customer-b-pass");
        createUser(adminAccessToken, "cust_auditor", "auditor-pass");
        createUser(adminAccessToken, "cust_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",
                "openid orders.write orders.read.own orders.read.all");
        customerAToken = passwordToken(AUDIENCE, "cust_security_a", "customer-a-pass",
                "openid orders.write orders.read.own");
        customerBToken = passwordToken(AUDIENCE, "cust_security_b", "customer-b-pass",
                "openid orders.write orders.read.own");
        auditorToken = passwordToken(AUDIENCE, "cust_auditor", "auditor-pass", "openid orders.read.all");
        writerOnlyToken = passwordToken(AUDIENCE, "cust_writer", "writer-pass", "openid orders.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");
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
    void createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() throws Exception {
        String payload = """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [
                    {"sku": "SKU-001", "quantity": 2, "unitPriceMinor": 1299},
                    {"sku": "SKU-002", "quantity": 1, "unitPriceMinor": 500}
                  ]
                }
                """;
        HttpResponse<String> first = post("/v1/orders", "idem-create-1", "corr-create-1", payload);
        assertEquals(201, first.statusCode(), first.body());
        assertEquals("corr-create-1", first.headers().firstValue("X-Correlation-Id").orElse(null));
        String orderId = JsonPath.read(first.body(), "$.orderId");
        assertTrue(orderId.startsWith("ord_"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(first.body(), "$.status"));
        assertEquals(3098, ((Number) JsonPath.read(first.body(), "$.totalAmountMinor")).intValue());
        assertEquals("USD", JsonPath.read(first.body(), "$.currency"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE id = ?", Integer.class, orderId));
        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM order_lines WHERE order_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'orders.order.placed.v1'",
                Integer.class, orderId));
        String outboxPayload = jdbcTemplate.queryForObject(
                "SELECT payload::text FROM outbox WHERE aggregate_id = ?", String.class, orderId);
        assertTrue(outboxPayload.contains("orders.order.placed.v1"));
        assertTrue(outboxPayload.contains(orderId));
        assertNotNull(jdbcTemplate.queryForObject(
                "SELECT JSONB_TYPEOF(payload) FROM outbox WHERE aggregate_id = ?", String.class, orderId));

        HttpResponse<String> replay = post("/v1/orders", "idem-create-1", "corr-replay-1", payload);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(orderId, JsonPath.read(replay.body(), "$.orderId"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE customer_ref = 'cust_admin_001'", Integer.class));

        HttpResponse<String> conflict = post("/v1/orders", "idem-create-1", "corr-conflict-1", """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [{"sku": "SKU-999", "quantity": 1, "unitPriceMinor": 1}]
                }
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void getOrderAndCancelOrderWriteOutboxEventAndRespectState() throws Exception {
        HttpResponse<String> created = postWithToken("/v1/orders", "idem-cancel-1", customerAToken,
                "corr-cancel-1", """
                {
                  "customerRef": "cust_security_a",
                  "currency": "EUR",
                  "lines": [{"sku": "SKU-003", "quantity": 1, "unitPriceMinor": 1500}]
                }
                """);
        assertEquals(201, created.statusCode(), created.body());
        String orderId = JsonPath.read(created.body(), "$.orderId");

        HttpResponse<String> fetched = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals(orderId, JsonPath.read(fetched.body(), "$.orderId"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(fetched.body(), "$.status"));

        HttpResponse<String> cancelled = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, cancelled.statusCode(), cancelled.body());
        assertEquals("CANCELLED", JsonPath.read(cancelled.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(cancelled.body(), "$.version")).longValue());

        HttpResponse<String> replay = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals("CANCELLED", JsonPath.read(replay.body(), "$.status"));

        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, Integer.class, orderId));
        String cancelPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, String.class, orderId);
        assertTrue(cancelPayload.contains("CUSTOMER_REQUEST"));

        HttpResponse<String> conflict = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-2", customerAToken, "corr-cancel-action",
                "{\"reason\":\"OTHER\"}");
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("ORDER_STATE_CONFLICT", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"customerRef":"cust_admin_001","currency":"USD",
                         "lines":[{"sku":"S","quantity":1,"unitPriceMinor":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));
        assertNotNull(JsonPath.read(missingHeader.body(), "$.correlationId"));

        HttpResponse<String> invalid = post("/v1/orders", "idem-validation-1", "corr-validation-1", """
                {"customerRef":"cust_admin_001","currency":"usd","lines":[]}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/orders/ord_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("ORDER_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));

        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));

        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("order-service"));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndOrderOwnership() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders/ord_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/orders/ord_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/orders/ord_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> customerACreated = postWithToken("/v1/orders", "secure-cust-a-1",
                customerAToken, "corr-secure-a-1", """
                        {"customerRef":"cust_security_a","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-A","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, customerACreated.statusCode(), customerACreated.body());
        String orderId = JsonPath.read(customerACreated.body(), "$.orderId");

        HttpResponse<String> customerAGet = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, customerAGet.statusCode(), customerAGet.body());
        assertEquals("cust_security_a", JsonPath.read(customerAGet.body(), "$.customerRef"));

        HttpResponse<String> customerBGet = getWithToken("/v1/orders/" + orderId, customerBToken);
        assertEquals(403, customerBGet.statusCode(), customerBGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBGet.body(), "$.code"));

        HttpResponse<String> customerBCancel = postWithToken("/v1/orders/" + orderId + "/cancel",
                "secure-cust-b-cancel", customerBToken, "corr-secure-b-cancel", """
                        {"reason":"IDOR_ATTEMPT"}
                        """);
        assertEquals(403, customerBCancel.statusCode(), customerBCancel.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBCancel.body(), "$.code"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(
                getWithToken("/v1/orders/" + orderId, adminToken).body(), "$.status"));

        HttpResponse<String> customerACreateOther = postWithToken("/v1/orders", "secure-cust-a-other",
                customerAToken, "corr-secure-a-other", """
                        {"customerRef":"cust_security_b","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-OTHER","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(403, customerACreateOther.statusCode(), customerACreateOther.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerACreateOther.body(), "$.code"));

        HttpResponse<String> auditorGet = getWithToken("/v1/orders/" + orderId, auditorToken);
        assertEquals(200, auditorGet.statusCode(), auditorGet.body());
        HttpResponse<String> auditorCreate = postWithToken("/v1/orders", "secure-auditor-create",
                auditorToken, "corr-secure-auditor", """
                        {"customerRef":"cust_auditor","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-AUD","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(403, auditorCreate.statusCode(), auditorCreate.body());
        assertEquals("FORBIDDEN", JsonPath.read(auditorCreate.body(), "$.code"));

        HttpResponse<String> writerCreate = postWithToken("/v1/orders", "secure-writer-create",
                writerOnlyToken, "corr-secure-writer", """
                        {"customerRef":"cust_writer","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-WRITER","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, writerCreate.statusCode(), writerCreate.body());
        String writerOrderId = JsonPath.read(writerCreate.body(), "$.orderId");
        HttpResponse<String> writerGet = getWithToken("/v1/orders/" + writerOrderId, writerOnlyToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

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
                {"name":"%s","description":"Order API scope %s","protocol":"openid-connect",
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
                   {"name":"order-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}},
                   {"name":"customer-id","protocol":"openid-connect",
                    "protocolMapper":"oidc-usermodel-property-mapper",
                    "config":{"user.attribute":"username","claim.name":"customer_id",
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

cd "$APP_ROOT/services/order-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

Expected order-service test output after applying this slice:

```text
BUILD SUCCESSFUL
OrderStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED
OrderServiceIntegrationTests > createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() PASSED
OrderServiceIntegrationTests > getOrderAndCancelOrderWriteOutboxEventAndRespectState() PASSED
OrderServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
OrderServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndOrderOwnership() PASSED
```

Root validation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all 8 services build and test successfully with secured catalog and order services. Note
that the root scripts start real Docker dependencies (PostgreSQL, MinIO, DynamoDB Local, Keycloak)
and may take several minutes; all mandatory gates must pass before deployment is allowed.

Static diagnostics validation performed in temporary copy:

- Eclipse ECJ `-warn:+resource,+unused` on order-service main + test sources: 0 warnings.
- No `@SuppressWarnings("resource")` used anywhere.
- Build/test validated in temporary copy with all 8 services; root `build-all.sh` passed.

## Manual local run and authenticated HTTP flow

Start PostgreSQL:

```bash
docker run --rm -d --name ecom-orders-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=orders \
  -e POSTGRES_USER=orders \
  -e POSTGRES_PASSWORD=orders \
  postgres:18.7
```

Start Keycloak on loopback HTTP:

```bash
docker run --rm -d --name ecom-orders-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

Configure realm `orders-proof`, public client `order-service` with audience mapper `order-service`,
username-sourced `customer_id` mapper, optional scopes `orders.write`/`orders.read.own`/
`orders.read.all`, and synthetic users `cust_security_a`/`cust_security_b`/`cust_auditor`/
`cust_writer`/`cust_admin_001` as in the integration test. Obtain a token:

```bash
TOKEN=$(curl -s -X POST \
  http://127.0.0.1:18080/realms/orders-proof/protocol/openid-connect/token \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=password' \
  --data-urlencode 'client_id=order-service' \
  --data-urlencode 'username=cust_security_a' \
  --data-urlencode 'password=customer-a-pass' \
  --data-urlencode 'scope=openid orders.write orders.read.own' | jq -r .access_token)
```

Run service:

```bash
cd "$APP_ROOT/services/order-service"
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/orders-proof \
OAUTH_AUDIENCE=order-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/orders \
./gradlew --no-daemon bootRun
```

Authenticated and negative smoke calls:

```bash
curl -i -X POST http://localhost:8080/v1/orders \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-order-001' \
  -H 'X-Correlation-Id: local-orders-1' \
  -d '{"customerRef":"cust_security_a","currency":"USD","lines":[{"sku":"SKU-001","quantity":1,"unitPriceMinor":1299}]}'

curl -i http://localhost:8080/v1/orders/<ORDER_ID> \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/orders/<ORDER_ID>
# 401 UNAUTHENTICATED Problem Details

curl -i -X POST http://localhost:8080/v1/orders \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-order-other' \
  -d '{"customerRef":"cust_security_b","currency":"USD","lines":[{"sku":"SKU-001","quantity":1,"unitPriceMinor":1299}]}'
# 403 FORBIDDEN (cross-customer create denied)

curl -i http://localhost:8080/health/live
# 200 without token
```

Cleanup:

```bash
docker rm -f ecom-orders-postgres ecom-orders-keycloak
```

## Deployment report gate

For real deployment, the deployment report must be generated only from executed checks and must
record PASS/FAIL for every required category: unit, integration, contract, smoke, complete HTTP
flow, edge case, chaos/failure injection , regression, white box, ad-hoc and black-box tests. Any failure or skipped mandatory check
must mark the deployment report FAILED and block deployment. Local PostgreSQL/Keycloak validation is
a pre-deployment prerequisite, not a cloud deployment result.

## Follow-up queue

This slice is `11`. Next reference in follow-up queue is
`12-INVENTORY-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`, then security slices for
payment/invoice/audit/notification/analytics (`13`–`17`), then outbox Kafka relay/schema
compatibility slices (`18+`), then remaining deferred slices. No applied slice may be overwritten;
create a new numbered reference `.md` each time.
