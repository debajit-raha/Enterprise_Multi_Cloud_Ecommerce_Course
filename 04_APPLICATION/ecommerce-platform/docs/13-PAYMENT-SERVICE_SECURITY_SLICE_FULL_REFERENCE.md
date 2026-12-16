# 13 — payment-service — Security Slice (OAuth2 Resource Server, Service Scopes, HMAC Webhook Boundary and RFC 9457 Security Errors) Full Reference

> **Reference order:** 13 of creation log (follow-up reference 05; first-slice references are 01–08)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/13-PAYMENT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Service:** `payment-service`
> **Slice:** FOLLOW-UP UPDATE slice — OAuth2 resource-server security, JWT issuer/audience validation, `payments.write` / `payments.read` service scopes, deny-by-default, explicit public HMAC-verified webhook boundary and RFC 9457 401/403 responses
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build` passed; payment + security/webhook-boundary tests all passed)
> **Predecessor references:** `04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` (payment first slice, immutable) and `12-INVENTORY-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (latest applied security reference)
> **Successor in follow-up queue:** `14-INVOICE-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** provide the complete self-contained implementation and validation reference for the `payment-service` security slice. It secures payment state-changing and read APIs with Spring Security OAuth2 resource-server JWT validation against a real local Keycloak 26.8.2 container, enforces service-only `payments.write` / `payments.read` scopes with deny-by-default, keeps the provider webhook endpoint public only behind HMAC-SHA256 signature verification + event-ID deduplication, and returns RFC 9457 Problem Details for 401/403 with correlation IDs. This is a new numbered reference; reference `04` remains immutable.
> **File status marking used by this reference:** Existing payment-service files changed by this slice are `UPDATED`; new files are `NEW`; unchanged wrapper files are `COPIED`/`REFERENCE CHECK`; lockfiles are `GENERATED`. `gradle/libs.versions.toml` is unchanged by this slice because reference `10` already added the `spring-security-oauth2-resource-server` alias.
> **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later slice (for example `14-INVOICE-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`); never overwrite this document or edit applied files for an unrelated feature slice.
> **Production deployment gate:** no deployment is allowed unless all applicable feature gates pass — unit/integration/contract/smoke/edge-case/chaos/black-box/complete HTTP flow tests with real local dependencies (PostgreSQL 18.7 and Keycloak 26.8.2 Testcontainers) — and a deployment report is generated showing PASS for every required check. A failed or skipped gate must produce a FAILED deployment report and block deployment. No production cloud claim is made from local database/Keycloak results; real payment provider sandbox, secret-manager/KMS/HSM integration and cloud deployment require an approved cloud lab with account/region/budget.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 13)

**Analogy in plain words:** The bank vault has separate doors for teller actions (payments.write), viewing receipts (payments.read), and the provider sealed receipt chute. The chute does not ask for a customer wristband; it checks the wax seal (HMAC) because the provider is a machine.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Teller/viewer doors | **payments.write / payments.read scopes** | Separate mutation and read permissions. | Any token could refund/capture. |
| Sealed provider chute | **signed webhook boundary without JWT** | Webhook authenticity via HMAC/timestamp, not user token. | Provider callbacks fail or are forged. |
| Service identity separation | **service scopes/audience not mixed with webhook secret** | Keeps machine webhook and OAuth2 API boundaries clear. | Security confusion/replay risk. |
| Safe denial responses | **Problem Details 401/403 without secrets** | Consistent error handling. | Leaks/ambiguous failures. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply payment SecurityConfig/WebhookVerifier/test updates. | Adds OAuth2 API protection and signed webhook boundary. | Build passes. |
| 2 | Run payment tests with real Keycloak + PostgreSQL 18.7. | Proves scopes/audience/service-scope separation and signed webhook without JWT. | Payment tests PASSED. |
| 3 | Craft signed vs unsigned webhook payloads in tests. | Confirms signature check mandatory. | Valid accepted; missing/invalid rejected. |
| 4 | Try payments.write token on read route/refund wrong scope. | Verifies least privilege. | 403 FORBIDDEN. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/payment-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. JWT validation for API routes"]:::security
    S2["2. Scope matchers for authorize/capture/refund/read"]:::security
    S3["3. Webhook route verified by HMAC signature/timestamp"]:::security
    S4["4. Dedup webhook event ID before state change"]:::data
    S5["5. Real Keycloak/Postgres tests prove boundary"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Why this is a follow-up slice on an applied service

`payment-service` first slice was applied and validated from reference `04`. Per the immutability
rule, reference `04` and its files are not overwritten; this new numbered reference documents the
complete security update slice and exactly which files are `UPDATED`/`NEW`.

## Payment-specific security notes (validated)

1. **Sensitive scope design — service-only writes:** payment mutation endpoints (`authorize`,
   `capture`, `refund`) require `payments.write`; payment reads require `payments.read`. No customer
   scope can mutate payments directly in this slice; customer checkout calls are expected to be
   mediated by trusted order/checkout service identities in a later bounded integration slice.
2. **Webhook endpoint is intentionally public to JWT auth, but NOT unprotected:** Spring Security
   permits `POST /v1/payments/webhooks/*` because payment providers cannot present our OIDC JWTs.
   The existing `WebhookService`/`WebhookVerifier` enforces HMAC-SHA256 signature verification
   (`X-Provider-Signature`) over the raw payload and deduplicates by provider event ID
   (`X-Provider-Event-Id`). Invalid/missing/bad signatures return `401 INVALID_WEBHOOK_SIGNATURE`
   (missing signature header still resolves through the existing header validation path where
   applicable); valid signed payloads are processed without any JWT. This boundary is explicitly
   tested in the integration test.
3. **No card data boundary preserved:** no card numbers/CVV/track data are accepted, stored, logged
   or returned; `paymentMethodToken` remains a synthetic provider token. Security changes do not
   log request bodies, Authorization headers or provider signatures. Access logs at ingress must
   redact `Authorization`, `X-Provider-Signature`, query tokens and card-equivalent fields.
4. **Webhook secret handling:** `PAYMENT_WEBHOOK_SECRET` is read from environment/config and must
   come from HashiCorp Vault/AWS Secrets Manager/KMS-backed secret injection in non-local
   environments; the committed local default (`local-synthetic-webhook-secret`) is synthetic-only
   and must never be used in a deployed environment. Key rotation and expiry alarms remain a
   platform/IaC slice; do not log or commit rotated values.
5. **Real local identity provider, not a mock:** integration tests run the pinned official Keycloak
   image `quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406`
   in `start-dev` mode and configure realm `payments-proof`, client `payment-service` (audience
   mapper `payment-service`), client `other-client` (wrong-audience test), client scopes
   `payments.read` / `payments.write`, and users `payment_admin` (both scopes), `payment_reader`
   (`payments.read`) and `payment_writer` (`payments.write`). Tokens use the real OIDC password grant.
6. **Loopback binding is required for HTTP Keycloak 26 dev mode:** Keycloak treats non-loopback
   requests as requiring HTTPS. The test container binds container port `8080` to `127.0.0.1` via
   `withCreateContainerCmdModifier` + `PortBinding(Ports.Binding.bindIp("127.0.0.1"), ...)`. The
   returned container is assigned in the static initializer to avoid ignoring an AutoCloseable
   result (ECJ `-warn:+resource,+unused` reports 0 warnings). Wait strategy uses the real Keycloak
   startup log line `Listening on: http://0.0.0.0:8080` with a 120s timeout.
7. **Issuer normalization:** `SecurityConfig.jwtDecoder` strips a trailing slash from the configured
   issuer, uses `JwtValidators.createDefaultWithIssuer(normalizedIssuer)` (timestamp + issuer) and a
   custom audience validator requiring configured `audience` (`payment-service`) in `aud`. JWKS is
   loaded from `<issuer>/protocol/openid-connect/certs`.
8. **Problem Details security responses:** `RestAuthenticationEntryPoint` emits
   `401 UNAUTHENTICATED`; `RestAccessDeniedHandler` emits `403 FORBIDDEN`; all use
   `application/problem+json`, include request instance and `correlationId`. Handlers wrap
   `response.getOutputStream()` in try-with-resources for clean ECJ resource analysis without
   suppressions.
9. **Stateless:** CSRF disabled only for this stateless bearer-token API, sessions `STATELESS`; no
   cookies/login form; no default HTTP Basic.
10. **Existing payment behavior preserved:** existing 5 integration tests now send admin bearer
    tokens on payment endpoints and still pass; `PaymentStatusTest` unchanged; webhook tests remain
    JWT-free; health/info public.
11. **No suppressions/workarounds:** no `@SuppressWarnings("resource")`; ECJ
    `-warn:+resource,+unused` reports 0 warnings on payment-service main + test sources.

## Scope of this security slice

Implemented:

- OAuth2 resource server with JWT verification (JWKS), issuer and audience validation.
- Service-scope authorization: `payments.write` / `payments.read`; deny-by-default.
- Explicit webhook permit + existing HMAC signature verification/dedup boundary tested.
- RFC 9457 `401 UNAUTHENTICATED` / `403 FORBIDDEN` with correlation ID.
- Real Keycloak Testcontainers + integration test: no token, malformed token, wrong audience,
  writer authorize/capture/refund allowed but writer GET forbidden, reader GET allowed but reader
  authorize/capture/refund forbidden, signed webhook accepted without JWT, bad webhook signature
  rejected, public health without token.
- README security/local Keycloak/manual smoke + secret handling notes.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- Applying equivalent security slices to invoice/audit/notification/analytics services (`14`–`17`).
- Real payment provider sandbox adapter/network calls, provider-specific webhook signature schemes
  (timestamp/replay window), webhook secret rotation/key IDs, HSM/KMS signing, PAN-like data
  redaction tests at ingress, PCI scope assessment.
- Service-to-service mTLS/service mesh, production IdP federation, BFF cookies/refresh-token flow,
  WAF, PQC/TLS lab, Vault/Terraform/IAM IaC, outbox Kafka relay/schema registry, full OpenAPI
  contract tests, chaos/black-box deployment suite and deployment report generation.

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
    └── payment-service/
        ├── build.gradle                           # UPDATED: + OAuth2 resource server starter
        ├── README.md                              # UPDATED: security + webhook boundary + local Keycloak
        ├── src/main/resources/
        │   └── application.yml                    # UPDATED: ecommerce.security issuer-uri/audience
        ├── src/main/java/com/example/ecommerce/payment/
        │   ├── config/
        │   │   └── SecurityConfig.java            # NEW
        │   └── web/
        │       ├── RestAuthenticationEntryPoint.java # NEW
        │       └── RestAccessDeniedHandler.java      # NEW
        ├── src/test/java/com/example/ecommerce/payment/
        │   └── PaymentServiceIntegrationTests.java # UPDATED: Keycloak + security/webhook test + auth headers
        ├── gradlew / gradlew.bat / gradle-wrapper.jar # COPIED unchanged
        ├── gradle/wrapper/gradle-wrapper.properties   # REFERENCE CHECK unchanged
        ├── gradle.lockfile                            # GENERATED by --write-locks
        └── settings-gradle.lockfile                   # GENERATED by --write-locks
```

Unchanged files from reference `04` (not modified by this slice): `PaymentServiceApplication.java`,
`AuthorizePaymentRequest.java`, `PaymentController.java`, `PaymentResponse.java`,
`ProblemDetailsExceptionHandler.java`, `RefundPaymentRequest.java`, `WebhookResponse.java`,
`ClockConfig.java`, `IdempotencyConflictException.java`, `InvalidWebhookSignatureException.java`,
`PaymentNotFoundException.java`, `PaymentRefund.java`, `PaymentStateConflictException.java`,
`PaymentStatus.java`, `PaymentTransaction.java`, `OutboxEvent.java`, `PaymentEventFactory.java`,
`PaymentProvider.java`, `ProviderDecision.java`, `SyntheticPaymentProvider.java`,
`JdbcPaymentRepository.java`, `PaymentRepository.java`, `WebhookRepository.java`,
`PaymentService.java`, `WebhookService.java`, `WebhookVerifier.java`, `CorrelationIdFilter.java`,
`PlatformHealthController.java`, `PaymentStatusTest.java`, `application-local.yml`, V1 Flyway
migration, `settings.gradle`, `Dockerfile`, wrapper files, and shared `gradle/libs.versions.toml`
(alias already introduced by reference `10`).

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/payment-service/build.gradle` | UPDATED | Adds `implementation libs.spring.security.oauth2.resource.server` (alias already added by reference 10) so payment-service is an OAuth2 resource server. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.security.issuer-uri` (`OAUTH_ISSUER_URI`, default local Keycloak `payments-proof` realm URL) and `ecommerce.security.audience` (`OAUTH_AUDIENCE`, default `payment-service`), preserving `ecommerce.payments.webhook-secret`. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/SecurityConfig.java` | NEW | Stateless Spring Security filter chain: public health/info, public POST `/v1/payments/webhooks/*` (HMAC signature boundary inside WebhookService/WebhookVerifier), `payments.write` for authorize/capture/refund, `payments.read` for payment GET, deny-all fallback, JWT decoder with issuer + audience validation, RFC 9457 entry point/access-denied handlers. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAuthenticationEntryPoint.java` | NEW | Returns `401 UNAUTHENTICATED` Problem Details with correlation ID for missing/invalid/expired/wrong-audience JWT; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAccessDeniedHandler.java` | NEW | Returns `403 FORBIDDEN` Problem Details with correlation ID when authenticated principal lacks required scope; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java` | UPDATED | Adds real Keycloak 26.8.2 Testcontainer (loopback-bound port via static block field reassignment), realm/client/scopes/users, bearer headers on existing payment lifecycle tests, and security test for 401/403/audience/scope separation + webhook signature boundary without JWT + public health. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/README.md` | UPDATED | Documents scope rules, public HMAC-verified webhook boundary, issuer/audience env vars, local Keycloak run and authenticated smoke calls; notes production webhook-secret requirement and no-card-data boundary. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradlew` | COPIED | Gradle wrapper Unix script unchanged from reference 04. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradlew.bat` | COPIED | Gradle wrapper Windows script unchanged. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar unchanged binary. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle/wrapper/gradle-wrapper.properties` | REFERENCE CHECK | Gradle 9.9.4 wrapper pin unchanged. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle.lockfile` | GENERATED | Updated dependency lock file produced by `--write-locks` after adding OAuth2 resource server starter. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/settings-gradle.lockfile` | GENERATED | Settings/buildscript lock file produced by `--write-locks` (verified unchanged state). |

---

# 2. Updated build, runtime and documentation files

## File: `04_APPLICATION/ecommerce-platform/services/payment-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/build.gradle`

Full path from application repository root:
`services/payment-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Payments bounded context service'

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

## File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml`

Full path from application repository root:
`services/payment-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: payment-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/payments}
    username: ${DB_USERNAME:payments}
    password: ${DB_PASSWORD:payments}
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
    name: payment-service
    description: Payments bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/payments-proof}
    audience: ${OAUTH_AUDIENCE:payment-service}
  payments:
    webhook-secret: ${PAYMENT_WEBHOOK_SECRET:local-synthetic-webhook-secret}
```

## File: `04_APPLICATION/ecommerce-platform/services/payment-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/README.md`

Full path from application repository root:
`services/payment-service/README.md`

```markdown
# payment-service — Payments bounded context

First bounded implementation slice for Payments as an anti-corruption layer around a synthetic local
payment provider adapter, secured as an OAuth2 resource server:

- `POST /v1/payments/authorize` — authorize + capture by default (v1 sale), or authorize only with
  `"capture": false` for the delayed-capture lab; requires `Idempotency-Key` and `payments.write`
- `POST /v1/payments/{paymentId}/capture` — delayed capture `AUTHORIZED → CAPTURED`; requires
  `payments.write`
- `POST /v1/payments/{paymentId}/refund` — full or partial refund with `Idempotency-Key`; requires
  `payments.write`
- `GET /v1/payments/{paymentId}` — payment state and provider reference; requires `payments.read`
- `POST /v1/payments/webhooks/{provider}` — public endpoint protected by HMAC-SHA256 signature
  verification and provider event-ID deduplication (no JWT; provider signature is the boundary)
- PostgreSQL persistence via Flyway, transactional outbox for authorized/captured/failed/refunded
  events, RFC 9457 Problem Details, `/health/live` and DB-backed `/health/ready`

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `POST /v1/payments/webhooks/*` is public to the JWT filter chain **only** because the webhook
  handler enforces HMAC-SHA256 signature verification (`X-Provider-Signature`) and event-ID
  deduplication (`X-Provider-Event-Id`); invalid signatures return `401 INVALID_WEBHOOK_SIGNATURE`.
- `POST /v1/payments/authorize`, `POST /v1/payments/*/capture` and `POST /v1/payments/*/refund`
  require `SCOPE_payments.write` (service-only writes; no customer scope).
- `GET /v1/payments/*` requires `SCOPE_payments.read` (staff/service reads).
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/payments-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `payment-service`). Tokens must contain
  the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope
  returns `403 FORBIDDEN`; both include the request correlation ID.

Security boundary rules enforced by design:

- No card numbers, CVV, track data or raw payment credentials are accepted or stored.
- `paymentMethodToken` is a synthetic provider token only; provider reference is stored for
  reconciliation.
- The local `SyntheticPaymentProvider` is a deterministic course adapter, **not** a real provider
  integration. A real Stripe/sandbox adapter is a later bounded slice.
- `PAYMENT_WEBHOOK_SECRET` must be supplied from a secret store in non-local environments; the
  local default is synthetic and must never be reused in a deployed environment.

Out of scope for this slice: real payment provider SDK/network calls, production secret-manager /
KMS / HSM integration, outbox Kafka relay, webhook business reconciliation beyond verification/dedup,
refund ownership rules beyond service scope, cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-payments-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=payments \
  -e POSTGRES_USER=payments \
  -e POSTGRES_PASSWORD=payments \
  postgres:18.7
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode with loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-payments-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `payments-proof`, public client `payment-service` with audience
mapper `payment-service`, optional scopes `payments.read` and `payments.write`, and synthetic users
`payment_admin` (both scopes), `payment_reader` (`payments.read`) and `payment_writer`
(`payments.write`).

Run the service:

```bash
cd services/payment-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/payments-proof \
OAUTH_AUDIENCE=payment-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/payments \
PAYMENT_WEBHOOK_SECRET=local-synthetic-webhook-secret \
./gradlew --no-daemon bootRun
```

Smoke authorize with a bearer token carrying `payments.read payments.write` for `payment_admin`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/payments/authorize \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-payment-001' \
  -H 'X-Correlation-Id: local-payments-1' \
  -d '{"orderId":"ord_demo_1","amountMinor":1299,"currency":"USD","provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}'

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID> \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID>
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

Webhook calls are not authenticated with JWT; they must carry a valid
`X-Provider-Signature: <hex hmac-sha256(payload)>` and `X-Provider-Event-Id`. Invalid signatures are
rejected with `401 INVALID_WEBHOOK_SIGNATURE`; replay of the same event ID returns
`DUPLICATE_IGNORED`.

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.
```

---

# 3. New security Java files

## File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/SecurityConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/SecurityConfig.java`

Full path from application repository root:
`services/payment-service/src/main/java/com/example/ecommerce/payment/config/SecurityConfig.java`

```java
package com.example.ecommerce.payment.config;

import com.example.ecommerce.payment.web.RestAccessDeniedHandler;
import com.example.ecommerce.payment.web.RestAuthenticationEntryPoint;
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
                        .requestMatchers(HttpMethod.POST, "/v1/payments/webhooks/*").permitAll()
                        .requestMatchers(HttpMethod.POST, "/v1/payments/authorize")
                        .hasAuthority("SCOPE_payments.write")
                        .requestMatchers(HttpMethod.POST, "/v1/payments/*/capture")
                        .hasAuthority("SCOPE_payments.write")
                        .requestMatchers(HttpMethod.POST, "/v1/payments/*/refund")
                        .hasAuthority("SCOPE_payments.write")
                        .requestMatchers(HttpMethod.GET, "/v1/payments/*")
                        .hasAuthority("SCOPE_payments.read")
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

## File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAuthenticationEntryPoint.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAuthenticationEntryPoint.java`

Full path from application repository root:
`services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAuthenticationEntryPoint.java`

```java
package com.example.ecommerce.payment.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAccessDeniedHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAccessDeniedHandler.java`

Full path from application repository root:
`services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAccessDeniedHandler.java`

```java
package com.example.ecommerce.payment.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

Full path from application repository root:
`services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

```java
package com.example.ecommerce.payment;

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
import org.springframework.test.context.TestPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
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
@TestPropertySource(properties = "ecommerce.payments.webhook-secret=test-webhook-secret")
class PaymentServiceIntegrationTests {
    private static final String WEBHOOK_SECRET = "test-webhook-secret";
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "payments-proof";
    private static final String AUDIENCE = "payment-service";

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
        createClientScope(adminAccessToken, "payments.read");
        createClientScope(adminAccessToken, "payments.write");
        createClient(adminAccessToken, AUDIENCE, true, List.of("payments.read", "payments.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "payment_admin", "admin-pass");
        createUser(adminAccessToken, "payment_reader", "reader-pass");
        createUser(adminAccessToken, "payment_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, "payment_admin", "admin-pass",
                "openid payments.read payments.write");
        readerToken = passwordToken(AUDIENCE, "payment_reader", "reader-pass", "openid payments.read");
        writerToken = passwordToken(AUDIENCE, "payment_writer", "writer-pass", "openid payments.write");
        wrongAudienceToken = passwordToken("other-client", "payment_admin", "admin-pass", "openid");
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
    void authorizeSaleCaptureRefundLifecycleAndIdempotencyWork() throws Exception {
        HttpResponse<String> sale = authorize("pay-idem-1", "corr-pay-1", """
                {"orderId":"ord_pay_1","amountMinor":2500,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(201, sale.statusCode(), sale.body());
        String paymentId = JsonPath.read(sale.body(), "$.paymentId");
        assertTrue(paymentId.startsWith("pay_"));
        assertEquals("CAPTURED", JsonPath.read(sale.body(), "$.status"));
        assertEquals(2500, ((Number) JsonPath.read(sale.body(), "$.amountMinor")).intValue());
        assertEquals(0, ((Number) JsonPath.read(sale.body(), "$.refundedAmountMinor")).intValue());
        assertEquals("USD", JsonPath.read(sale.body(), "$.currency"));
        assertTrue(JsonPath.read(sale.body(), "$.providerReference").toString().startsWith("prov_"));
        assertEquals("corr-pay-1", sale.headers().firstValue("X-Correlation-Id").orElse(null));

        assertEquals(2, outboxCount(paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.authorized.v1'
                """, Integer.class, paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));
        String authorizedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'payments.payment.authorized.v1'
                """, String.class, paymentId);
        assertTrue(authorizedPayload.contains("ord_pay_1"));
        assertTrue(authorizedPayload.contains("prov_"));

        HttpResponse<String> replay = authorize("pay-idem-1", "corr-pay-2", """
                {"orderId":"ord_pay_1","amountMinor":2500,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(paymentId, JsonPath.read(replay.body(), "$.paymentId"));
        assertEquals(2, outboxCount(paymentId));

        HttpResponse<String> conflict = authorize("pay-idem-1", "corr-pay-3", """
                {"orderId":"ord_pay_1","amountMinor":9999,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));

        HttpResponse<String> partialRefund = refund(paymentId, "ref-idem-1", "corr-ref-1",
                "{\"amountMinor\":1000,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(200, partialRefund.statusCode(), partialRefund.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(partialRefund.body(), "$.status"));
        assertEquals(1000, ((Number) JsonPath.read(partialRefund.body(), "$.refundedAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.refunded.v1'
                """, Integer.class, paymentId));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM payment_refunds WHERE payment_id = ?", Integer.class, paymentId));

        HttpResponse<String> refundReplay = refund(paymentId, "ref-idem-1", "corr-ref-2",
                "{\"amountMinor\":1000,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(200, refundReplay.statusCode(), refundReplay.body());
        assertEquals(1000, ((Number) JsonPath.read(refundReplay.body(), "$.refundedAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM payment_refunds WHERE payment_id = ?", Integer.class, paymentId));

        HttpResponse<String> refundConflict = refund(paymentId, "ref-idem-1", "corr-ref-3",
                "{\"amountMinor\":500,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(409, refundConflict.statusCode(), refundConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(refundConflict.body(), "$.code"));

        HttpResponse<String> fullRemainder = refund(paymentId, "ref-idem-2", "corr-ref-4",
                "{\"amountMinor\":1500,\"reason\":\"RETURN\"}");
        assertEquals(200, fullRemainder.statusCode(), fullRemainder.body());
        assertEquals("REFUNDED", JsonPath.read(fullRemainder.body(), "$.status"));
        assertEquals(2500, ((Number) JsonPath.read(fullRemainder.body(), "$.refundedAmountMinor")).intValue());

        HttpResponse<String> overRefund = refund(paymentId, "ref-idem-3", "corr-ref-5",
                "{\"amountMinor\":1,\"reason\":\"RETURN\"}");
        assertEquals(409, overRefund.statusCode(), overRefund.body());
        assertEquals("PAYMENT_STATE_CONFLICT", JsonPath.read(overRefund.body(), "$.code"));

        HttpResponse<String> fetched = get("/v1/payments/" + paymentId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("REFUNDED", JsonPath.read(fetched.body(), "$.status"));
    }

    @Test
    void declinedAuthorizationWritesFailedEventAndBlocksCapture() throws Exception {
        HttpResponse<String> declined = authorize("pay-idem-2", "corr-pay-declined", """
                {"orderId":"ord_pay_2","amountMinor":500,"currency":"EUR",
                 "provider":"synthetic","paymentMethodToken":"tok_declined_card"}
                """);
        assertEquals(201, declined.statusCode(), declined.body());
        String paymentId = JsonPath.read(declined.body(), "$.paymentId");
        assertEquals("FAILED", JsonPath.read(declined.body(), "$.status"));
        assertEquals("PROVIDER_DECLINED", JsonPath.read(declined.body(), "$.failureReason"));
        assertEquals(1, outboxCount(paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.failed.v1'
                """, Integer.class, paymentId));
        assertEquals(0, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));

        HttpResponse<String> capture = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-declined-1", "corr-cap-declined");
        assertEquals(409, capture.statusCode(), capture.body());
        assertEquals("PAYMENT_STATE_CONFLICT", JsonPath.read(capture.body(), "$.code"));
    }

    @Test
    void delayedCaptureTransitionsAuthorizedToCaptured() throws Exception {
        HttpResponse<String> authorized = authorize("pay-idem-3", "corr-pay-auth", """
                {"orderId":"ord_pay_3","amountMinor":1200,"currency":"GBP",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok","capture":false}
                """);
        assertEquals(201, authorized.statusCode(), authorized.body());
        String paymentId = JsonPath.read(authorized.body(), "$.paymentId");
        assertEquals("AUTHORIZED", JsonPath.read(authorized.body(), "$.status"));
        assertEquals(1, outboxCount(paymentId));

        HttpResponse<String> capture = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-delayed-1", "corr-cap-delayed-1");
        assertEquals(200, capture.statusCode(), capture.body());
        assertEquals("CAPTURED", JsonPath.read(capture.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(capture.body(), "$.version")).longValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));

        HttpResponse<String> captureReplay = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-delayed-2", "corr-cap-delayed-2");
        assertEquals(200, captureReplay.statusCode(), captureReplay.body());
        assertEquals("CAPTURED", JsonPath.read(captureReplay.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));
    }

    @Test
    void webhookSignatureVerificationAndDeduplicationWork() throws Exception {
        String payload = "{\"eventId\":\"evt_wh_1\",\"type\":\"payment.synthetic\"}";
        String signature = hmacSha256Hex(WEBHOOK_SECRET, payload);

        HttpResponse<String> accepted = webhook("synthetic", "evt_wh_1", signature, payload);
        assertEquals(200, accepted.statusCode(), accepted.body());
        assertEquals("ACCEPTED", JsonPath.read(accepted.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM webhook_events WHERE provider = 'synthetic' AND event_id = 'evt_wh_1'",
                Integer.class));

        HttpResponse<String> duplicate = webhook("synthetic", "evt_wh_1", signature, payload);
        assertEquals(200, duplicate.statusCode(), duplicate.body());
        assertEquals("DUPLICATE_IGNORED", JsonPath.read(duplicate.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM webhook_events WHERE provider = 'synthetic' AND event_id = 'evt_wh_1'",
                Integer.class));

        HttpResponse<String> badSignature = webhook("synthetic", "evt_wh_2", "deadbeef", payload);
        assertEquals(401, badSignature.statusCode(), badSignature.body());
        assertEquals("INVALID_WEBHOOK_SIGNATURE", JsonPath.read(badSignature.body(), "$.code"));

        HttpResponse<String> missingSignature = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/webhooks/synthetic"))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", "evt_wh_3")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build());
        assertEquals(400, missingSignature.statusCode(), missingSignature.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingSignature.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/authorize"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"orderId":"ord_x","amountMinor":100,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = authorize("pay-invalid-1", "corr-invalid", """
                {"orderId":"","amountMinor":0,"currency":"usd",
                 "provider":"synthetic","paymentMethodToken":"x"}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unsupportedProvider = authorize("pay-invalid-2", "corr-invalid-2", """
                {"orderId":"ord_pay_x","amountMinor":100,"currency":"USD",
                 "provider":"real-bank","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(400, unsupportedProvider.statusCode(), unsupportedProvider.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(unsupportedProvider.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/payments/pay_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("PAYMENT_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("payment-service"));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/pay_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/payments/pay_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/payments/pay_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> writerAuthorized = authorizeWithToken("pay-sec-w-1", "corr-sec-w-1",
                writerToken, """
                        {"orderId":"ord_sec_pay_1","amountMinor":1200,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok","capture":false}
                        """);
        assertEquals(201, writerAuthorized.statusCode(), writerAuthorized.body());
        String paymentId = JsonPath.read(writerAuthorized.body(), "$.paymentId");
        assertEquals("AUTHORIZED", JsonPath.read(writerAuthorized.body(), "$.status"));

        HttpResponse<String> writerCapture = postNoBodyWithToken(
                "/v1/payments/" + paymentId + "/capture", "cap-sec-w-1", writerToken, "corr-sec-cap-1");
        assertEquals(200, writerCapture.statusCode(), writerCapture.body());
        assertEquals("CAPTURED", JsonPath.read(writerCapture.body(), "$.status"));

        HttpResponse<String> writerRefund = refundWithToken(paymentId, "ref-sec-w-1", writerToken,
                "corr-sec-ref-1", "{\"amountMinor\":200,\"reason\":\"SECURITY_TEST\"}");
        assertEquals(200, writerRefund.statusCode(), writerRefund.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(writerRefund.body(), "$.status"));

        HttpResponse<String> writerGet = getWithToken("/v1/payments/" + paymentId, writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> readerGet = getWithToken("/v1/payments/" + paymentId, readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(readerGet.body(), "$.status"));

        HttpResponse<String> readerAuthorize = authorizeWithToken("pay-sec-r-1", "corr-sec-r-1",
                readerToken, """
                        {"orderId":"ord_sec_pay_2","amountMinor":100,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                        """);
        assertEquals(403, readerAuthorize.statusCode(), readerAuthorize.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerAuthorize.body(), "$.code"));

        HttpResponse<String> readerCapture = postNoBodyWithToken(
                "/v1/payments/" + paymentId + "/capture", "cap-sec-r-1", readerToken, "corr-sec-cap-r");
        assertEquals(403, readerCapture.statusCode(), readerCapture.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerCapture.body(), "$.code"));

        HttpResponse<String> readerRefund = refundWithToken(paymentId, "ref-sec-r-1", readerToken,
                "corr-sec-ref-r", "{\"amountMinor\":100,\"reason\":\"SECURITY_TEST\"}");
        assertEquals(403, readerRefund.statusCode(), readerRefund.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerRefund.body(), "$.code"));

        String webhookPayload = "{\"eventId\":\"evt_sec_wh_1\",\"type\":\"payment.synthetic\"}";
        String webhookSignature = hmacSha256Hex(WEBHOOK_SECRET, webhookPayload);
        HttpResponse<String> webhookOk = webhook(
                "synthetic", "evt_sec_wh_1", webhookSignature, webhookPayload);
        assertEquals(200, webhookOk.statusCode(), webhookOk.body());
        assertEquals("ACCEPTED", JsonPath.read(webhookOk.body(), "$.status"));
        HttpResponse<String> webhookBadSignature = webhook(
                "synthetic", "evt_sec_wh_2", "deadbeef", webhookPayload);
        assertEquals(401, webhookBadSignature.statusCode(), webhookBadSignature.body());
        assertEquals("INVALID_WEBHOOK_SIGNATURE", JsonPath.read(webhookBadSignature.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> authorize(String idempotencyKey, String correlationId, String body)
            throws Exception {
        return authorizeWithToken(idempotencyKey, correlationId, adminToken, body);
    }

    private HttpResponse<String> authorizeWithToken(
            String idempotencyKey, String correlationId, String token, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/authorize"))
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

    private HttpResponse<String> refund(String paymentId, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return refundWithToken(paymentId, idempotencyKey, adminToken, correlationId, body);
    }

    private HttpResponse<String> refundWithToken(
            String paymentId, String idempotencyKey, String token, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/" + paymentId + "/refund"))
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
        return postNoBodyWithToken(path, idempotencyKey, adminToken, correlationId);
    }

    private HttpResponse<String> postNoBodyWithToken(
            String path, String idempotencyKey, String token, String correlationId)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody());
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> webhook(String provider, String eventId, String signature, String payload)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/webhooks/" + provider))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", eventId)
                .header("X-Provider-Signature", signature)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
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

    private int outboxCount(String paymentId) {
        Integer count = jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ?", Integer.class, paymentId);
        return count == null ? 0 : count;
    }

    private static String hmacSha256Hex(String secret, String payload) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
        byte[] raw = mac.doFinal(payload.getBytes(StandardCharsets.UTF_8));
        StringBuilder hex = new StringBuilder(raw.length * 2);
        for (byte value : raw) {
            hex.append(String.format("%02x", value));
        }
        return hex.toString();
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
                {"name":"%s","description":"Payment API scope %s","protocol":"openid-connect",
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
                   {"name":"payment-audience","protocol":"openid-connect",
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

cd "$APP_ROOT/services/payment-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

Expected payment-service test output after applying this slice:

```text
BUILD SUCCESSFUL
PaymentStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED
PaymentServiceIntegrationTests > authorizeSaleCaptureRefundLifecycleAndIdempotencyWork() PASSED
PaymentServiceIntegrationTests > declinedAuthorizationWritesFailedEventAndBlocksCapture() PASSED
PaymentServiceIntegrationTests > delayedCaptureTransitionsAuthorizedToCaptured() PASSED
PaymentServiceIntegrationTests > webhookSignatureVerificationAndDeduplicationWork() PASSED
PaymentServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
PaymentServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary() PASSED
```

Root validation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all 8 services build and test successfully with secured catalog, order, inventory and
payment services. Note that root scripts start real Docker dependencies and may take several
minutes; all mandatory gates must pass before deployment is allowed.

Static diagnostics validation performed in temporary copy:

- Eclipse ECJ `-warn:+resource,+unused` on payment-service main + test sources: 0 warnings.
- No `@SuppressWarnings("resource")` used anywhere.
- Build/test validated in temporary copy with all 8 services; root `build-all.sh` passed.

## Manual local run and authenticated HTTP flow

Start PostgreSQL:

```bash
docker run --rm -d --name ecom-payments-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=payments \
  -e POSTGRES_USER=payments \
  -e POSTGRES_PASSWORD=payments \
  postgres:18.7
```

Start Keycloak on loopback HTTP:

```bash
docker run --rm -d --name ecom-payments-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

Configure realm `payments-proof`, public client `payment-service` with audience mapper
`payment-service`, optional scopes `payments.read`/`payments.write`, and synthetic users
`payment_admin`, `payment_reader`, `payment_writer` as in the integration test. Obtain a token:

```bash
TOKEN=$(curl -s -X POST \
  http://127.0.0.1:18080/realms/payments-proof/protocol/openid-connect/token \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=password' \
  --data-urlencode 'client_id=payment-service' \
  --data-urlencode 'username=payment_admin' \
  --data-urlencode 'password=admin-pass' \
  --data-urlencode 'scope=openid payments.read payments.write' | jq -r .access_token)
```

Run service:

```bash
cd "$APP_ROOT/services/payment-service"
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/payments-proof \
OAUTH_AUDIENCE=payment-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/payments \
PAYMENT_WEBHOOK_SECRET=local-synthetic-webhook-secret \
./gradlew --no-daemon bootRun
```

Authenticated and negative smoke calls:

```bash
curl -i -X POST http://localhost:8080/v1/payments/authorize \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-payment-001' \
  -H 'X-Correlation-Id: local-payments-1' \
  -d '{"orderId":"ord_demo_1","amountMinor":1299,"currency":"USD","provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}'

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID> \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID>
# 401 UNAUTHENTICATED Problem Details
curl -i http://localhost:8080/health/live
# 200 without token
```

Webhook call without JWT (signed with local secret):

```bash
PAYLOAD='{"eventId":"evt_demo_1","type":"payment.synthetic"}'
SIG=$(printf '%s' "$PAYLOAD" | openssl dgst -sha256 -hmac 'local-synthetic-webhook-secret' -hex | awk '{print $NF}')
curl -i -X POST http://localhost:8080/v1/payments/webhooks/synthetic \
  -H 'Content-Type: application/json' \
  -H 'X-Provider-Event-Id: evt_demo_1' \
  -H "X-Provider-Signature: $SIG" \
  -d "$PAYLOAD"
# 200 ACCEPTED; bad signature -> 401 INVALID_WEBHOOK_SIGNATURE
```

Cleanup:

```bash
docker rm -f ecom-payments-postgres ecom-payments-keycloak
```

## Deployment report gate

For real deployment, the deployment report must be generated only from executed checks and must
record PASS/FAIL for every required category: unit, integration, contract, smoke, complete HTTP
flow, edge case, chaos/failure injection , regression, white box, ad-hoc and black-box tests. Any failure or skipped mandatory check
must mark the deployment report FAILED and block deployment. Local PostgreSQL/Keycloak validation is
a pre-deployment prerequisite, not a cloud deployment result.

## Follow-up queue

This slice is `13`. Next reference in follow-up queue is
`14-INVOICE-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`, then security slices for
audit/notification/analytics (`15`–`17`), then outbox Kafka relay/schema compatibility slices
(`18+`), then remaining deferred slices. No applied slice may be overwritten; create a new numbered
reference `.md` each time.
