# payment-service — First Bounded Slice Full Reference

> **Reference order:** 04 of 08 (first-slice service references)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Service:** `payment-service`
> **Slice:** First slice — synthetic provider ACL, authorize/capture/refund, webhook verify/dedup, outbox
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
> **Predecessor:** `03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Successor:** `05-INVOICE-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** Complete first bounded slice for Payments: PostgreSQL/Flyway payment_transactions + payment_refunds + webhook_events + outbox, synthetic provider anti-corruption layer with no card data, authorize/capture/refund flows, HMAC webhook verification and deduplication, Problem Details, health endpoints and real PostgreSQL 18.7 Testcontainers tests.
> **File status marking used by this reference:** All `services/payment-service/` files are NEW for this slice. `gradle/libs.versions.toml` is REFERENCE CHECK (no payment-specific additions beyond existing entries). Wrapper scripts/jar are COPIED; wrapper properties NEW; lock files GENERATED.
> **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 04)

**Analogy in plain words:** A cashier uses a toy card machine (synthetic provider) locally: approved token becomes authorized; decline token fails. The provider receipt seal (HMAC webhook signature) must match exactly or the cashier rejects it, and each receipt number is processed once.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Toy card machine | **SyntheticPaymentProvider behind PaymentProvider port** | Deterministic local authorization/decline without real network/provider secrets. | Flaky tests or need real money/credentials. |
| Tamper-proof wax seal | **HMAC-SHA256 webhook signature + timestamp** | Only real provider can produce a valid signature; replay/tampering rejected. | Forged webhooks or replay attacks mutate payments. |
| Receipt number registry | **webhook event dedup table by provider event ID** | Duplicate provider callbacks are ignored safely. | Double capture/refund from repeated webhooks. |
| Cash drawer ledger + out-tray | **payments/refunds tables + outbox row** | Persist state and event atomically; capture/refund transitions enforced. | Money state and events disagree. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply payment-service files, migration and tests. | Creates payment lifecycle, synthetic provider and webhook verification. | Compile/build passes; migration creates payment tables. |
| 2 | Run PaymentServiceIntegrationTests with real PostgreSQL 18.7. | Proves authorize/capture/refund, decline, signature/dedup and outbox. | Payment tests PASSED. |
| 3 | Reproduce webhook signature with openssl on sample payload. | Confirms signature algorithm/timestamp tolerance. | Correct signature accepted; bad/missing signature rejected. |
| 4 | Run root build/test. | Ensures other services still pass with shared catalog changes. | All services succeed. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/payment-service && ./gradlew --no-daemon --console=plain --write-locks clean build
cd ../.. && ./scripts/test-all.sh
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
    S1["1. Authorize with Idempotency-Key + sandbox token"]:::step
    S2["2. Capture/refund with state transition checks"]:::data
    S3["3. Provider webhook verified via HMAC + timestamp"]:::security
    S4["4. Deduplicate webhook event ID and reconcile"]:::data
    S5["5. Verify tests, DB state and outbox rows"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## File status and purpose index (complete mapping)

Status legend: `NEW` created by this reference; `UPDATED` existing file modified by this reference; `COPIED` binary/script copied; `GENERATED` produced by Gradle; `REFERENCE CHECK` unchanged.

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/payment-service/settings.gradle` | NEW | Independent service Gradle settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 wrapper distribution URL and SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/Dockerfile` | NEW | Multi-stage root-context container build; runs the Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/README.md` | NEW | Repository/service README documenting rules, topology, commands and usage. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml` | NEW | Base datasource/Flyway/Actuator/health configuration with environment-variable overrides. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/db/migration/V1__create_payments_schema.sql` | NEW | Flyway migration creating/updating schema, constraints, indexes and (where needed) synthetic seed data. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/PaymentServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/AuthorizePaymentRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentController.java` | NEW | REST controller exposing authorize, capture, refund, get payment and webhook endpoints. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper with stable error codes, validation errors and correlation ID. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/RefundPaymentRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/WebhookResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/IdempotencyConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/InvalidWebhookSignatureException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentNotFoundException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentRefund.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentStateConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentStatus.java` | NEW | Domain lifecycle status enum with transition/validation helpers. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentTransaction.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/outbox/OutboxEvent.java` | NEW | Transactional outbox event record persisted atomically with the aggregate change. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/outbox/PaymentEventFactory.java` | NEW | Builds payments.payment.authorized/captured/failed/refunded outbox envelopes. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/PaymentProvider.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/ProviderDecision.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/SyntheticPaymentProvider.java` | NEW | Deterministic local provider adapter (no card data/network); simulates decline/unavailable synthetic tokens. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/JdbcPaymentRepository.java` | NEW | JDBC repository for payment_transactions, payment_refunds and outbox with optimistic version update. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/PaymentRepository.java` | NEW | Persistence port for the bounded context aggregate/queries. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/WebhookRepository.java` | NEW | Persistence port for the bounded context aggregate/queries. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/service/PaymentService.java` | NEW | Payment use cases: authorize sale or delayed capture, refunds, idempotency, state checks and outbox events. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookService.java` | NEW | Webhook verification and event-ID deduplication service writing webhook_events. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/CorrelationIdFilter.java` | NEW | Filter propagating/validating X-Correlation-Id via MDC and response header. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/PlatformHealthController.java` | NEW | Health controller for live and ready probes. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/WebhookVerifier.java` | NEW | HMAC-SHA256 verification of raw webhook bodies using local synthetic secret with constant-time compare. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 Testcontainers for sale/delayed capture/refund, declines, webhook verification/dedup, validation and health. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentStatusTest.java` | NEW | Unit test for payment status transitions. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradlew` | COPIED | Gradle wrapper Unix script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar (binary, not pasted in markdown). |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle.lockfile` | GENERATED | Gradle dependency lock file produced by `--write-locks` and committed. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/settings-gradle.lockfile` | GENERATED | Gradle settings/buildscript lock file produced by `--write-locks` and committed. |

All service files in this first-slice reference are `NEW`; this reference is immutable once applied/validated. Any future change must be a new numbered reference `.md`.



This document is the complete implementation reference for the next approved service after
`inventory-service`: **`payment-service`**.

It follows the accepted architecture decisions:

- ADR-0001: Payments is the next service in the first vertical slice after catalogue, ordering and inventory.
- ADR-0002: `payment-service` owns PostgreSQL database `payments`; Flyway owns schema migrations.
- ADR-0004: transactional outbox rows are written in the same database transaction as payment state changes.
- ADR-0006: no card data; provider hosted/sandbox only; services store provider reference, amount,
  currency, status and timestamps; webhooks are signature-verified and deduplicated.
- API inventory: `/v1/payments/authorize` (v1 sale = authorize + capture), delayed capture,
  full/partial refund, payment read, webhook endpoint; `Idempotency-Key` on unsafe commands;
  RFC 9457 Problem Details; correlation ID propagation; UTC timestamps; integer minor units.
- ADR-0014: independent service Gradle build using shared `build-logic/` and
  `gradle/libs.versions.toml`.

The complete code was validated in a temporary copy containing `catalog-service`, `order-service`,
`inventory-service` and the new `payment-service`:

- Eclipse Temurin `21.0.13.1+2`
- Gradle `9.9.4` wrapper with verified SHA-256
- Spring Boot `4.2.0`
- PostgreSQL `18.7` via Testcontainers `2.0.5` (`testcontainers-postgresql`)
- PostgreSQL JDBC `42.7.15`
- Flyway `13.14.0` (`spring-boot-starter-flyway`, `flyway-core`,
  `flyway-database-postgresql`)
- Docker Phase A stack (Engine `28.3.3`)

Validation result:

```text
BUILD SUCCESSFUL in 11s
14 actionable tasks: 10 executed, 4 up-to-date

PaymentServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
PaymentServiceIntegrationTests > delayedCaptureTransitionsAuthorizedToCaptured() PASSED
PaymentServiceIntegrationTests > authorizeSaleCaptureRefundLifecycleAndIdempotencyWork() PASSED
PaymentServiceIntegrationTests > webhookSignatureVerificationAndDeduplicationWork() PASSED
PaymentServiceIntegrationTests > declinedAuthorizationWritesFailedEventAndBlocksCapture() PASSED
PaymentStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED
```

Also validated at repository root for all four services:

```text
./scripts/verify-wrappers.sh   -> OK for catalog-service, order-service, inventory-service, payment-service
./scripts/build-all.sh         -> BUILD SUCCESSFUL for all four services
```

## Important implementation notes (validated)

1. **No new shared version catalog entries are needed** if `order-service` / `inventory-service`
   references were applied. Payment uses the same PostgreSQL JDBC, Flyway starter, Validation,
   JDBC and Testcontainers aliases.
2. **Spring Boot 4.2.0 requires `spring-boot-starter-flyway`** for migrations to run automatically.
3. **No card data.** The API accepts `paymentMethodToken` (a synthetic provider token) and stores
   only `provider_reference` / `provider_refund_reference`. Never add PAN/CVV/track data fields.
4. **Local provider is synthetic and explicit.** `SyntheticPaymentProvider` is a deterministic local
   adapter for the course, not a real Stripe/cloud integration:
   - token prefix `tok_declined` → `FAILED` with `PROVIDER_DECLINED`
   - token prefix `tok_unavailable` → `FAILED` with `PROVIDER_UNAVAILABLE`
   - other non-blank token → approved with synthetic `prov_...` reference
   - provider `"synthetic"` is the only accepted provider in this slice
5. **v1 sale vs delayed capture:** default authorize creates `CAPTURED` and writes both
   `payments.payment.authorized.v1` and `payments.payment.captured.v1` outbox rows atomically.
   `"capture": false` creates `AUTHORIZED`; `POST /{paymentId}/capture` transitions to `CAPTURED`
   and writes the captured event. Declined authorization creates a persisted `FAILED` record and
   writes `payments.payment.failed.v1`; capture on it returns `409 PAYMENT_STATE_CONFLICT`.
6. **Refunds:** partial/full refunds require `Idempotency-Key`; refund amount cannot exceed remaining
   refundable amount; status becomes `PARTIALLY_REFUNDED` or `REFUNDED`; refunds are stored in
   `payment_refunds` with provider refund reference and deduped by idempotency key + request hash.
7. **Webhook verification:** `X-Provider-Signature` = lowercase hex HMAC-SHA256 of the raw request
   body using `ecommerce.payments.webhook-secret` (`PAYMENT_WEBHOOK_SECRET` env override).
   `X-Provider-Event-Id` deduplicates in `webhook_events(provider, event_id)`. Invalid signatures
   return `401 INVALID_WEBHOOK_SIGNATURE`; replays return `200 DUPLICATE_IGNORED`.
8. **`-Xlint:all -Werror` is active:** custom exceptions include `serialVersionUID = 1L`; tests must
   have no unused imports (Checkstyle).
9. **Use `./gradlew bootRun`, not `./gradlew run`.** Testcontainers tests require Docker running.
10. **Local webhook secret default is synthetic and dev-only.** Set `PAYMENT_WEBHOOK_SECRET` in any
    shared/cloud environment; never commit real secrets.

## Scope of this first payment slice

Implemented:

- `POST /v1/payments/authorize` — v1 sale (authorize + capture) by default; optional delayed
  capture via `"capture": false`; requires `Idempotency-Key`; server persists `AUTHORIZED`,
  `CAPTURED` or `FAILED`; writes authorized/captured/failed outbox rows atomically.
- `POST /v1/payments/{paymentId}/capture` — `AUTHORIZED → CAPTURED`; requires `Idempotency-Key`;
  idempotent on `CAPTURED`; conflict on other states.
- `POST /v1/payments/{paymentId}/refund` — full/partial refund of `CAPTURED` or
  `PARTIALLY_REFUNDED`; requires `Idempotency-Key`; writes `payments.payment.refunded.v1` outbox
  row + `payment_refunds` row atomically.
- `GET /v1/payments/{paymentId}` — payment state, provider reference, refunded amount, timestamps.
- `POST /v1/payments/webhooks/{provider}` — HMAC-SHA256 verification and event-ID deduplication.
- PostgreSQL schema: `payment_transactions`, `payment_refunds`, `webhook_events`, `outbox`,
  constraints and indexes.
- RFC 9457 Problem Details with stable codes and correlation ID; `/health/live`, DB-backed
  `/health/ready`, `/actuator/info`.
- Integration tests using real `postgres:18.7` Testcontainer, Flyway V1 migration, real HTTP,
  real outbox rows and webhook signature/dedup proof.
- Dockerfile, service README, wrapper checksum and root build scripts compatibility.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- OAuth2 resource-server/JWT security, scopes (`payments.write`, `payments.read`) and service identity.
- Real Stripe/payment-provider sandbox adapter and network calls (synthetic provider only here).
- Outbox Kafka relay to `ecom.payments.v1` and schema compatibility proof.
- Webhook business reconciliation beyond signature verification/deduplication (provider event payload
  parsing/state reconciliation belongs later; no raw provider errors exposed).
- Order-service checkout saga calls and compensation orchestration.
- List/pagination, reconciliation reports, provider raw error mapping, cloud deployment and Docker
  image digest pinning.

## Absolute base path

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"
```

All relative paths below are under that exact `APP_ROOT`.

## File tree (new files for this slice)

```text
04_APPLICATION/ecommerce-platform/
├── gradle/
│   └── libs.versions.toml                         # verify unchanged catalog entries
└── services/
    └── payment-service/
        ├── Dockerfile
        ├── README.md
        ├── build.gradle
        ├── gradle/
        │   └── wrapper/
        │       ├── gradle-wrapper.jar             # copy from existing service
        │       └── gradle-wrapper.properties
        ├── gradlew                                # copy from existing service
        ├── gradlew.bat                            # copy from existing service
        ├── settings.gradle
        ├── src/
        │   ├── main/
        │   │   ├── java/com/example/ecommerce/payment/
        │   │   │   ├── PaymentServiceApplication.java
        │   │   │   ├── api/
        │   │   │   │   ├── AuthorizePaymentRequest.java
        │   │   │   │   ├── PaymentController.java
        │   │   │   │   ├── PaymentResponse.java
        │   │   │   │   ├── ProblemDetailsExceptionHandler.java
        │   │   │   │   ├── RefundPaymentRequest.java
        │   │   │   │   └── WebhookResponse.java
        │   │   │   ├── config/
        │   │   │   │   └── ClockConfig.java
        │   │   │   ├── domain/
        │   │   │   │   ├── IdempotencyConflictException.java
        │   │   │   │   ├── InvalidWebhookSignatureException.java
        │   │   │   │   ├── PaymentNotFoundException.java
        │   │   │   │   ├── PaymentRefund.java
        │   │   │   │   ├── PaymentStateConflictException.java
        │   │   │   │   ├── PaymentStatus.java
        │   │   │   │   └── PaymentTransaction.java
        │   │   │   ├── outbox/
        │   │   │   │   ├── OutboxEvent.java
        │   │   │   │   └── PaymentEventFactory.java
        │   │   │   ├── provider/
        │   │   │   │   ├── PaymentProvider.java
        │   │   │   │   ├── ProviderDecision.java
        │   │   │   │   └── SyntheticPaymentProvider.java
        │   │   │   ├── repository/
        │   │   │   │   ├── JdbcPaymentRepository.java
        │   │   │   │   ├── PaymentRepository.java
        │   │   │   │   └── WebhookRepository.java
        │   │   │   ├── service/
        │   │   │   │   ├── PaymentService.java
        │   │   │   │   └── WebhookService.java
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java
        │   │   │       ├── PlatformHealthController.java
        │   │   │       └── WebhookVerifier.java
        │   │   └── resources/
        │   │       ├── application-local.yml
        │   │       ├── application.yml
        │   │       └── db/migration/V1__create_payments_schema.sql
        │   └── test/
        │       └── java/com/example/ecommerce/payment/
        │           ├── PaymentServiceIntegrationTests.java
        │           └── PaymentStatusTest.java
        ├── gradle.lockfile                       # generated by --write-locks
        └── settings-gradle.lockfile              # generated by --write-locks
```

---

# 1. Verify the shared version catalog

Full path:
`$APP_ROOT/gradle/libs.versions.toml`

No payment-specific dependency additions are required beyond the validated catalog:

```toml
[versions]
java = "21"
springBoot = "4.2.0"
checkstyle = "14.5.0"
jacoco = "0.8.16"
postgresql = "42.7.15"
flyway = "13.14.0"
testcontainers = "2.0.5"

[libraries]
spring-boot-dependencies = { module = "org.springframework.boot:spring-boot-dependencies", version.ref = "springBoot" }
spring-boot-starter-webmvc = { module = "org.springframework.boot:spring-boot-starter-webmvc" }
spring-boot-starter-actuator = { module = "org.springframework.boot:spring-boot-starter-actuator" }
spring-boot-starter-test = { module = "org.springframework.boot:spring-boot-starter-test" }
spring-boot-starter-validation = { module = "org.springframework.boot:spring-boot-starter-validation" }
spring-boot-starter-jdbc = { module = "org.springframework.boot:spring-boot-starter-jdbc" }
spring-boot-starter-flyway = { module = "org.springframework.boot:spring-boot-starter-flyway" }
postgresql-jdbc = { module = "org.postgresql:postgresql", version.ref = "postgresql" }
flyway-core = { module = "org.flywaydb:flyway-core", version.ref = "flyway" }
flyway-database-postgresql = { module = "org.flywaydb:flyway-database-postgresql", version.ref = "flyway" }
testcontainers-bom = { module = "org.testcontainers:testcontainers-bom", version.ref = "testcontainers" }
testcontainers-postgresql = { module = "org.testcontainers:testcontainers-postgresql" }

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
```
`build-logic/`, `config/checkstyle/checkstyle.xml` and wrapper scripts require no code changes;
copy wrapper files from an existing verified service.

---

# 2. payment-service build and runtime files

## File: `services/payment-service/settings.gradle`

Full path:
`$APP_ROOT/services/payment-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'payment-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

## File: `services/payment-service/build.gradle`

Full path:
`$APP_ROOT/services/payment-service/build.gradle`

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
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

## File: `services/payment-service/gradle/wrapper/gradle-wrapper.properties`

Full path:
`$APP_ROOT/services/payment-service/gradle/wrapper/gradle-wrapper.properties`

```properties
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
```

## File: `services/payment-service/Dockerfile`

Full path:
`$APP_ROOT/services/payment-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/payment-service/Dockerfile -t ecom-payment-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/payment-service services/payment-service
RUN chmod +x services/payment-service/gradlew \
    && cd services/payment-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/payment-service/build/libs/payment-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

## File: `services/payment-service/README.md`

Full path:
`$APP_ROOT/services/payment-service/README.md`

```markdown
# payment-service — Payments bounded context

First bounded implementation slice for Payments as an anti-corruption layer around a synthetic local
payment provider adapter:

- `POST /v1/payments/authorize` — authorize + capture by default (v1 sale), or authorize only with
  `"capture": false` for the delayed-capture lab; requires `Idempotency-Key`
- `POST /v1/payments/{paymentId}/capture` — delayed capture `AUTHORIZED → CAPTURED`
- `POST /v1/payments/{paymentId}/refund` — full or partial refund with `Idempotency-Key`
- `GET /v1/payments/{paymentId}` — payment state and provider reference
- `POST /v1/payments/webhooks/{provider}` — HMAC-SHA256 signed webhook verification and event-ID
  deduplication
- PostgreSQL persistence via Flyway, transactional outbox for authorized/captured/failed/refunded
  events, RFC 9457 Problem Details, `/health/live` and DB-backed `/health/ready`

Security boundary rules enforced by design:

- No card numbers, CVV, track data or raw payment credentials are accepted or stored.
- `paymentMethodToken` is a synthetic provider token only; provider reference is stored for
  reconciliation.
- The local `SyntheticPaymentProvider` is a deterministic course adapter, **not** a real provider
  integration. A real Stripe/sandbox adapter is a later bounded slice.

Out of scope for this slice: OAuth2/JWT security, real payment provider SDK/network calls, delayed
capture provider failure simulation beyond synthetic tokens, outbox Kafka relay, webhook business
reconciliation beyond verification/dedup, Docker digest pinning and cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-payment-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=payments \
  -e POSTGRES_USER=payments \
  -e POSTGRES_PASSWORD=payments \
  postgres:18.7
```

Run:

```bash
cd services/payment-service
DB_URL=jdbc:postgresql://localhost:5432/payments \
DB_USERNAME=payments \
DB_PASSWORD=payments \
./gradlew --no-daemon bootRun
```

Authorize a synthetic sale:

```bash
curl -i -X POST http://localhost:8080/v1/payments/authorize \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-pay-001' \
  -H 'X-Correlation-Id: local-payment-1' \
  -d '{"orderId":"ord_demo_001","amountMinor":2598,"currency":"USD","provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}'
```

## Local synthetic provider behavior

- `paymentMethodToken` starting with `tok_declined` → provider declined (`PROVIDER_DECLINED`)
- `paymentMethodToken` starting with `tok_unavailable` → provider unavailable (`PROVIDER_UNAVAILABLE`)
- any other non-blank synthetic token → approved
- provider `"synthetic"` is the only provider accepted by this slice

Webhook signing for local proof uses header `X-Provider-Signature` = lowercase hex HMAC-SHA256 of
the raw request body using `PAYMENT_WEBHOOK_SECRET` (default local synthetic value in
`application.yml`). Webhooks require `X-Provider-Event-Id` for deduplication.
```

## File: `services/payment-service/src/main/resources/application.yml`

Full path:
`$APP_ROOT/services/payment-service/src/main/resources/application.yml`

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
  payments:
    webhook-secret: ${PAYMENT_WEBHOOK_SECRET:local-synthetic-webhook-secret}
```

## File: `services/payment-service/src/main/resources/application-local.yml`

Full path:
`$APP_ROOT/services/payment-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

## File: `services/payment-service/src/main/resources/db/migration/V1__create_payments_schema.sql`

Full path:
`$APP_ROOT/services/payment-service/src/main/resources/db/migration/V1__create_payments_schema.sql`

```sql
CREATE TABLE payment_transactions (
    id VARCHAR(64) PRIMARY KEY,
    order_id VARCHAR(128) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    provider VARCHAR(64) NOT NULL,
    provider_reference VARCHAR(128),
    amount_minor BIGINT NOT NULL CHECK (amount_minor > 0),
    refunded_amount_minor BIGINT NOT NULL DEFAULT 0
        CHECK (refunded_amount_minor >= 0 AND refunded_amount_minor <= amount_minor),
    currency CHAR(3) NOT NULL,
    status VARCHAR(32) NOT NULL,
    failure_reason VARCHAR(64),
    correlation_id VARCHAR(128) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT uq_payments_order_idem UNIQUE (order_id, idempotency_key),
    CONSTRAINT ck_payments_currency CHECK (currency ~ '^[A-Z]{3}$'),
    CONSTRAINT ck_payments_status CHECK (
        status IN ('AUTHORIZED', 'CAPTURED', 'FAILED', 'PARTIALLY_REFUNDED', 'REFUNDED')
    )
);

CREATE INDEX idx_payments_order_id ON payment_transactions (order_id);
CREATE INDEX idx_payments_status ON payment_transactions (status);

CREATE TABLE payment_refunds (
    id VARCHAR(64) PRIMARY KEY,
    payment_id VARCHAR(64) NOT NULL REFERENCES payment_transactions (id),
    amount_minor BIGINT NOT NULL CHECK (amount_minor > 0),
    reason VARCHAR(64) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL UNIQUE,
    request_hash VARCHAR(64) NOT NULL,
    provider_refund_reference VARCHAR(128),
    correlation_id VARCHAR(128) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX idx_payment_refunds_payment_id ON payment_refunds (payment_id);

CREATE TABLE webhook_events (
    provider VARCHAR(64) NOT NULL,
    event_id VARCHAR(128) NOT NULL,
    payload_hash VARCHAR(64) NOT NULL,
    received_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (provider, event_id)
);

CREATE TABLE outbox (
    id UUID PRIMARY KEY,
    event_id UUID NOT NULL UNIQUE,
    event_type TEXT NOT NULL,
    aggregate_id TEXT NOT NULL,
    payload JSONB NOT NULL,
    headers JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    published_at TIMESTAMPTZ NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT NULL
);

CREATE INDEX idx_outbox_unpublished ON outbox (created_at) WHERE published_at IS NULL;
```

---

# 3. Main Java source files

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/PaymentServiceApplication.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/PaymentServiceApplication.java`

```java
package com.example.ecommerce.payment;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class PaymentServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(PaymentServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/api/AuthorizePaymentRequest.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/api/AuthorizePaymentRequest.java`

```java
package com.example.ecommerce.payment.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record AuthorizePaymentRequest(
        @NotBlank @Size(max = 128) String orderId,
        @NotNull @Min(1) @Max(1_000_000_000L) Long amountMinor,
        @NotBlank @Pattern(regexp = "^[A-Z]{3}$") String currency,
        @NotBlank @Size(max = 64) String provider,
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9_-]{3,128}$") String paymentMethodToken,
        Boolean capture) {
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentController.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentController.java`

```java
package com.example.ecommerce.payment.api;

import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.service.PaymentService;
import com.example.ecommerce.payment.service.WebhookService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/payments")
public class PaymentController {
    private final PaymentService paymentService;
    private final WebhookService webhookService;

    public PaymentController(PaymentService paymentService, WebhookService webhookService) {
        this.paymentService = paymentService;
        this.webhookService = webhookService;
    }

    @PostMapping("/authorize")
    @ResponseStatus(HttpStatus.CREATED)
    public PaymentResponse authorize(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody AuthorizePaymentRequest request) {
        PaymentTransaction payment = paymentService.authorize(idempotencyKey, request);
        return PaymentResponse.from(payment);
    }

    @PostMapping("/{paymentId}/capture")
    public PaymentResponse capture(
            @PathVariable("paymentId") String paymentId,
            @RequestHeader("Idempotency-Key") String idempotencyKey) {
        return PaymentResponse.from(paymentService.capture(paymentId, idempotencyKey));
    }

    @PostMapping("/{paymentId}/refund")
    public PaymentResponse refund(
            @PathVariable("paymentId") String paymentId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody RefundPaymentRequest request) {
        return PaymentResponse.from(paymentService.refund(paymentId, idempotencyKey, request));
    }

    @GetMapping("/{paymentId}")
    public PaymentResponse getPayment(@PathVariable("paymentId") String paymentId) {
        return PaymentResponse.from(paymentService.getPayment(paymentId));
    }

    @PostMapping("/webhooks/{provider}")
    public WebhookResponse webhook(
            @PathVariable("provider") String provider,
            @RequestHeader("X-Provider-Event-Id") String eventId,
            @RequestHeader("X-Provider-Signature") String signature,
            @RequestBody String payload) {
        return webhookService.handle(provider, eventId, signature, payload);
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentResponse.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentResponse.java`

```java
package com.example.ecommerce.payment.api;

import com.example.ecommerce.payment.domain.PaymentTransaction;

import java.time.Instant;

public record PaymentResponse(
        String paymentId,
        String orderId,
        String status,
        String provider,
        String providerReference,
        long amountMinor,
        long refundedAmountMinor,
        String currency,
        String failureReason,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static PaymentResponse from(PaymentTransaction payment) {
        return new PaymentResponse(
                payment.id(),
                payment.orderId(),
                payment.status().name(),
                payment.provider(),
                payment.providerReference(),
                payment.amountMinor(),
                payment.refundedAmountMinor(),
                payment.currency(),
                payment.failureReason(),
                payment.correlationId(),
                payment.createdAt(),
                payment.updatedAt(),
                payment.version());
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/api/ProblemDetailsExceptionHandler.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.payment.api;

import com.example.ecommerce.payment.domain.IdempotencyConflictException;
import com.example.ecommerce.payment.domain.InvalidWebhookSignatureException;
import com.example.ecommerce.payment.domain.PaymentNotFoundException;
import com.example.ecommerce.payment.domain.PaymentStateConflictException;
import com.example.ecommerce.payment.web.CorrelationIdFilter;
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
    @ExceptionHandler(PaymentNotFoundException.class)
    ProblemDetail handleNotFound(PaymentNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Payment not found", "PAYMENT_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(PaymentStateConflictException.class)
    ProblemDetail handleStateConflict(PaymentStateConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Payment state conflict", "PAYMENT_STATE_CONFLICT",
                ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvalidWebhookSignatureException.class)
    ProblemDetail handleInvalidSignature(InvalidWebhookSignatureException ex, HttpServletRequest request) {
        return problem(HttpStatus.UNAUTHORIZED, "Invalid webhook signature", "INVALID_WEBHOOK_SIGNATURE",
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

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/api/RefundPaymentRequest.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/api/RefundPaymentRequest.java`

```java
package com.example.ecommerce.payment.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record RefundPaymentRequest(
        @NotNull @Min(1) @Max(1_000_000_000L) Long amountMinor,
        @NotBlank @Size(max = 64) String reason) {
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/api/WebhookResponse.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/api/WebhookResponse.java`

```java
package com.example.ecommerce.payment.api;

public record WebhookResponse(String status, String provider, String eventId) {
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/config/ClockConfig.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/config/ClockConfig.java`

```java
package com.example.ecommerce.payment.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.Clock;

@Configuration
public class ClockConfig {
    @Bean
    Clock clock() {
        return Clock.systemUTC();
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/domain/IdempotencyConflictException.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/IdempotencyConflictException.java`

```java
package com.example.ecommerce.payment.domain;

public class IdempotencyConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public IdempotencyConflictException(String message) {
        super(message);
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/domain/InvalidWebhookSignatureException.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/InvalidWebhookSignatureException.java`

```java
package com.example.ecommerce.payment.domain;

public class InvalidWebhookSignatureException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvalidWebhookSignatureException() {
        super("Webhook signature verification failed");
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentNotFoundException.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentNotFoundException.java`

```java
package com.example.ecommerce.payment.domain;

public class PaymentNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public PaymentNotFoundException(String paymentId) {
        super("Payment not found: " + paymentId);
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentRefund.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentRefund.java`

```java
package com.example.ecommerce.payment.domain;

import java.time.Instant;

public record PaymentRefund(
        String id,
        String paymentId,
        long amountMinor,
        String reason,
        String idempotencyKey,
        String requestHash,
        String providerRefundReference,
        String correlationId,
        Instant createdAt) {
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentStateConflictException.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentStateConflictException.java`

```java
package com.example.ecommerce.payment.domain;

public class PaymentStateConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public PaymentStateConflictException(String message) {
        super(message);
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentStatus.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentStatus.java`

```java
package com.example.ecommerce.payment.domain;

public enum PaymentStatus {
    AUTHORIZED,
    CAPTURED,
    FAILED,
    PARTIALLY_REFUNDED,
    REFUNDED;

    public boolean canCapture() {
        return this == AUTHORIZED;
    }

    public boolean canRefund() {
        return this == CAPTURED || this == PARTIALLY_REFUNDED;
    }

    public boolean isTerminal() {
        return this == FAILED || this == REFUNDED;
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentTransaction.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentTransaction.java`

```java
package com.example.ecommerce.payment.domain;

import java.time.Instant;

public record PaymentTransaction(
        String id,
        String orderId,
        String idempotencyKey,
        String requestHash,
        String provider,
        String providerReference,
        long amountMinor,
        long refundedAmountMinor,
        String currency,
        PaymentStatus status,
        String failureReason,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public long remainingRefundableAmountMinor() {
        return amountMinor - refundedAmountMinor;
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/outbox/OutboxEvent.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/outbox/OutboxEvent.java`

```java
package com.example.ecommerce.payment.outbox;

import java.time.Instant;
import java.util.UUID;

public record OutboxEvent(
        UUID id,
        UUID eventId,
        String eventType,
        String aggregateId,
        String payloadJson,
        String headersJson,
        Instant createdAt) {
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/outbox/PaymentEventFactory.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/outbox/PaymentEventFactory.java`

```java
package com.example.ecommerce.payment.outbox;

import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

@Component
public class PaymentEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public PaymentEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent authorized(PaymentTransaction payment) {
        Map<String, Object> payload = basePayload(payment);
        payload.put("providerReference", payment.providerReference());
        payload.put("authorizedAt", payment.createdAt().toString());
        return build(payment, "payments.payment.authorized.v1",
                "ecom.payments.v1-payments.payment.authorized.v1-value", payload);
    }

    public OutboxEvent captured(PaymentTransaction payment) {
        Map<String, Object> payload = basePayload(payment);
        payload.put("providerReference", payment.providerReference());
        payload.put("capturedAt", payment.updatedAt().toString());
        return build(payment, "payments.payment.captured.v1",
                "ecom.payments.v1-payments.payment.captured.v1-value", payload);
    }

    public OutboxEvent failed(PaymentTransaction payment) {
        Map<String, Object> payload = basePayload(payment);
        payload.put("reasonCode", payment.failureReason());
        payload.put("failedAt", payment.updatedAt().toString());
        return build(payment, "payments.payment.failed.v1",
                "ecom.payments.v1-payments.payment.failed.v1-value", payload);
    }

    public OutboxEvent refunded(PaymentTransaction payment, PaymentRefund refund) {
        Map<String, Object> payload = basePayload(payment);
        payload.put("refundId", refund.id());
        payload.put("refundAmountMinor", refund.amountMinor());
        payload.put("reason", refund.reason());
        payload.put("refundedAt", refund.createdAt().toString());
        return build(payment, "payments.payment.refunded.v1",
                "ecom.payments.v1-payments.payment.refunded.v1-value", payload);
    }

    private Map<String, Object> basePayload(PaymentTransaction payment) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("paymentId", payment.id());
        payload.put("orderId", payment.orderId());
        payload.put("status", payment.status().name());
        payload.put("amount", Map.of("amountMinor", payment.amountMinor(), "currency", payment.currency()));
        payload.put("currency", payment.currency());
        payload.put("provider", payment.provider());
        return payload;
    }

    private OutboxEvent build(PaymentTransaction payment, String eventType, String schemaSubject,
                              Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "payment-service");
        envelope.put("aggregateType", "Payment");
        envelope.put("aggregateId", payment.id());
        envelope.put("correlationId", payment.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", payment.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, payment.id(),
                    payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/provider/PaymentProvider.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/PaymentProvider.java`

```java
package com.example.ecommerce.payment.provider;

public interface PaymentProvider {
    ProviderDecision authorize(String provider, String paymentMethodToken, long amountMinor, String currency);

    ProviderDecision capture(String provider, String providerReference);

    ProviderDecision refund(String provider, String providerReference, long amountMinor);
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/provider/ProviderDecision.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/ProviderDecision.java`

```java
package com.example.ecommerce.payment.provider;

public record ProviderDecision(boolean approved, String providerReference, String failureCode) {
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/provider/SyntheticPaymentProvider.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/SyntheticPaymentProvider.java`

```java
package com.example.ecommerce.payment.provider;

import org.springframework.stereotype.Component;

import java.util.UUID;

/**
 * Local deterministic course adapter. It never receives or stores card data and makes no external
 * calls. A real provider sandbox adapter replaces this in a later bounded slice.
 */
@Component
public class SyntheticPaymentProvider implements PaymentProvider {
    private static final String SUPPORTED_PROVIDER = "synthetic";

    @Override
    public ProviderDecision authorize(String provider, String paymentMethodToken, long amountMinor, String currency) {
        requireSupported(provider);
        if (paymentMethodToken.startsWith("tok_declined")) {
            return new ProviderDecision(false, null, "PROVIDER_DECLINED");
        }
        if (paymentMethodToken.startsWith("tok_unavailable")) {
            return new ProviderDecision(false, null, "PROVIDER_UNAVAILABLE");
        }
        return new ProviderDecision(true, "prov_" + UUID.randomUUID().toString().replace("-", ""), null);
    }

    @Override
    public ProviderDecision capture(String provider, String providerReference) {
        requireSupported(provider);
        return new ProviderDecision(true, providerReference, null);
    }

    @Override
    public ProviderDecision refund(String provider, String providerReference, long amountMinor) {
        requireSupported(provider);
        return new ProviderDecision(true, "provref_" + UUID.randomUUID().toString().replace("-", ""), null);
    }

    private static void requireSupported(String provider) {
        if (!SUPPORTED_PROVIDER.equals(provider)) {
            throw new IllegalArgumentException("Unsupported payment provider: " + provider);
        }
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/repository/JdbcPaymentRepository.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/JdbcPaymentRepository.java`

```java
package com.example.ecommerce.payment.repository;

import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentStatus;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;

@Repository
public class JdbcPaymentRepository implements PaymentRepository {
    private static final String PAYMENT_COLUMNS = """
            id, order_id, idempotency_key, request_hash, provider, provider_reference,
            amount_minor, refunded_amount_minor, currency, status, failure_reason,
            correlation_id, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcPaymentRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<PaymentTransaction> findById(String paymentId) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS + " FROM payment_transactions WHERE id = ?", paymentId);
    }

    @Override
    public Optional<PaymentTransaction> findByIdForUpdate(String paymentId) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS
                + " FROM payment_transactions WHERE id = ? FOR UPDATE", paymentId);
    }

    @Override
    public Optional<PaymentTransaction> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS
                + " FROM payment_transactions WHERE order_id = ? AND idempotency_key = ?",
                orderId, idempotencyKey);
    }

    @Override
    public Optional<PaymentRefund> findRefundByIdempotencyKey(String idempotencyKey) {
        List<PaymentRefund> refunds = jdbcTemplate.query("""
                        SELECT id, payment_id, amount_minor, reason, idempotency_key, request_hash,
                               provider_refund_reference, correlation_id, created_at
                        FROM payment_refunds WHERE idempotency_key = ?
                        """,
                (rs, rowNum) -> new PaymentRefund(
                        rs.getString("id"),
                        rs.getString("payment_id"),
                        rs.getLong("amount_minor"),
                        rs.getString("reason"),
                        rs.getString("idempotency_key"),
                        rs.getString("request_hash"),
                        rs.getString("provider_refund_reference"),
                        rs.getString("correlation_id"),
                        toInstant(rs.getObject("created_at", OffsetDateTime.class))),
                idempotencyKey);
        return refunds.stream().findFirst();
    }

    @Override
    public void insert(PaymentTransaction payment, List<OutboxEvent> events) {
        OffsetDateTime now = toOffsetDateTime(payment.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO payment_transactions (
                            id, order_id, idempotency_key, request_hash, provider, provider_reference,
                            amount_minor, refunded_amount_minor, currency, status, failure_reason,
                            correlation_id, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                payment.id(), payment.orderId(), payment.idempotencyKey(), payment.requestHash(),
                payment.provider(), payment.providerReference(), payment.amountMinor(),
                payment.refundedAmountMinor(), payment.currency(), payment.status().name(),
                payment.failureReason(), payment.correlationId(), now,
                toOffsetDateTime(payment.updatedAt()), payment.version());
        insertOutboxEvents(events);
    }

    @Override
    public void update(PaymentTransaction payment, List<OutboxEvent> events) {
        int rows = jdbcTemplate.update("""
                        UPDATE payment_transactions
                        SET provider_reference = ?, refunded_amount_minor = ?, status = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                payment.providerReference(), payment.refundedAmountMinor(), payment.status().name(),
                payment.failureReason(), toOffsetDateTime(payment.updatedAt()), payment.version(),
                payment.id(), payment.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for payment " + payment.id());
        }
        insertOutboxEvents(events);
    }

    @Override
    public void insertRefund(PaymentRefund refund, PaymentTransaction payment, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO payment_refunds (
                            id, payment_id, amount_minor, reason, idempotency_key, request_hash,
                            provider_refund_reference, correlation_id, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                refund.id(), refund.paymentId(), refund.amountMinor(), refund.reason(),
                refund.idempotencyKey(), refund.requestHash(), refund.providerRefundReference(),
                refund.correlationId(), toOffsetDateTime(refund.createdAt()));
        update(payment, List.of(event));
    }

    private Optional<PaymentTransaction> queryPayment(String sql, Object... args) {
        List<PaymentTransaction> payments = jdbcTemplate.query(sql,
                (rs, rowNum) -> mapPayment(rs), args);
        return payments.stream().findFirst();
    }

    private static PaymentTransaction mapPayment(ResultSet rs) throws SQLException {
        return new PaymentTransaction(
                rs.getString("id"),
                rs.getString("order_id"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("provider"),
                rs.getString("provider_reference"),
                rs.getLong("amount_minor"),
                rs.getLong("refunded_amount_minor"),
                rs.getString("currency"),
                PaymentStatus.valueOf(rs.getString("status")),
                rs.getString("failure_reason"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private void insertOutboxEvents(List<OutboxEvent> events) {
        for (OutboxEvent event : events) {
            jdbcTemplate.update("""
                            INSERT INTO outbox (
                                id, event_id, event_type, aggregate_id, payload, headers, created_at
                            ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                            """,
                    event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                    event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
        }
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/repository/PaymentRepository.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/PaymentRepository.java`

```java
package com.example.ecommerce.payment.repository;

import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.OutboxEvent;

import java.util.List;
import java.util.Optional;

public interface PaymentRepository {
    Optional<PaymentTransaction> findById(String paymentId);

    Optional<PaymentTransaction> findByIdForUpdate(String paymentId);

    Optional<PaymentTransaction> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey);

    Optional<PaymentRefund> findRefundByIdempotencyKey(String idempotencyKey);

    void insert(PaymentTransaction payment, List<OutboxEvent> events);

    void update(PaymentTransaction payment, List<OutboxEvent> events);

    void insertRefund(PaymentRefund refund, PaymentTransaction payment, OutboxEvent event);
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/repository/WebhookRepository.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/WebhookRepository.java`

```java
package com.example.ecommerce.payment.repository;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;

@Repository
public class WebhookRepository {
    private final JdbcTemplate jdbcTemplate;

    public WebhookRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public boolean insertIfAbsent(String provider, String eventId, String payloadHash, Instant receivedAt) {
        int rows = jdbcTemplate.update("""
                        INSERT INTO webhook_events (provider, event_id, payload_hash, received_at)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT (provider, event_id) DO NOTHING
                        """,
                provider, eventId, payloadHash,
                OffsetDateTime.ofInstant(receivedAt, ZoneOffset.UTC));
        return rows == 1;
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/service/PaymentService.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/service/PaymentService.java`

```java
package com.example.ecommerce.payment.service;

import com.example.ecommerce.payment.api.AuthorizePaymentRequest;
import com.example.ecommerce.payment.api.RefundPaymentRequest;
import com.example.ecommerce.payment.domain.IdempotencyConflictException;
import com.example.ecommerce.payment.domain.PaymentNotFoundException;
import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentStateConflictException;
import com.example.ecommerce.payment.domain.PaymentStatus;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.OutboxEvent;
import com.example.ecommerce.payment.outbox.PaymentEventFactory;
import com.example.ecommerce.payment.provider.PaymentProvider;
import com.example.ecommerce.payment.provider.ProviderDecision;
import com.example.ecommerce.payment.repository.PaymentRepository;
import com.example.ecommerce.payment.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Service
public class PaymentService {
    private final PaymentRepository repository;
    private final PaymentEventFactory eventFactory;
    private final PaymentProvider provider;
    private final Clock clock;

    public PaymentService(
            PaymentRepository repository,
            PaymentEventFactory eventFactory,
            PaymentProvider provider,
            Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.provider = provider;
        this.clock = clock;
    }

    @Transactional
    public PaymentTransaction authorize(String idempotencyKey, AuthorizePaymentRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String orderId = requireNonBlank(request.orderId(), "orderId");
        String providerName = requireNonBlank(request.provider(), "provider");
        String currency = request.currency().trim();
        long amountMinor = request.amountMinor();
        String token = request.paymentMethodToken().trim();
        boolean captureNow = request.capture() == null || request.capture();
        String requestHash = authorizeHash(orderId, amountMinor, currency, providerName, token, captureNow);

        Optional<PaymentTransaction> existing = repository.findByOrderIdAndIdempotencyKey(orderId, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different payment request");
            }
            return existing.get();
        }

        Instant now = clock.instant();
        String paymentId = "pay_" + UUID.randomUUID().toString().replace("-", "");
        String correlationId = CorrelationIdFilter.currentCorrelationId();
        ProviderDecision decision = provider.authorize(providerName, token, amountMinor, currency);
        PaymentTransaction payment;
        List<OutboxEvent> events = new ArrayList<>();
        if (!decision.approved()) {
            payment = new PaymentTransaction(
                    paymentId, orderId, key, requestHash, providerName, null, amountMinor, 0L,
                    currency, PaymentStatus.FAILED, decision.failureCode(), correlationId,
                    now, now, 0);
            events.add(eventFactory.failed(payment));
        } else if (captureNow) {
            ProviderDecision captureDecision = provider.capture(providerName, decision.providerReference());
            if (!captureDecision.approved()) {
                payment = new PaymentTransaction(
                        paymentId, orderId, key, requestHash, providerName, decision.providerReference(),
                        amountMinor, 0L, currency, PaymentStatus.FAILED, captureDecision.failureCode(),
                        correlationId, now, now, 0);
                events.add(eventFactory.authorized(payment));
                events.add(eventFactory.failed(payment));
            } else {
                payment = new PaymentTransaction(
                        paymentId, orderId, key, requestHash, providerName, decision.providerReference(),
                        amountMinor, 0L, currency, PaymentStatus.CAPTURED, null, correlationId,
                        now, now, 0);
                events.add(eventFactory.authorized(payment));
                events.add(eventFactory.captured(payment));
            }
        } else {
            payment = new PaymentTransaction(
                    paymentId, orderId, key, requestHash, providerName, decision.providerReference(),
                    amountMinor, 0L, currency, PaymentStatus.AUTHORIZED, null, correlationId,
                    now, now, 0);
            events.add(eventFactory.authorized(payment));
        }
        repository.insert(payment, events);
        return payment;
    }

    @Transactional
    public PaymentTransaction capture(String paymentId, String idempotencyKey) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        PaymentTransaction current = repository.findByIdForUpdate(paymentId)
                .orElseThrow(() -> new PaymentNotFoundException(paymentId));
        if (current.status() == PaymentStatus.CAPTURED) {
            return current;
        }
        if (!current.status().canCapture()) {
            throw new PaymentStateConflictException(
                    "Payment " + paymentId + " cannot be captured from state " + current.status());
        }
        ProviderDecision decision = provider.capture(current.provider(), current.providerReference());
        if (!decision.approved()) {
            throw new PaymentStateConflictException(
                    "Provider capture failed for payment " + paymentId + ": " + decision.failureCode());
        }
        Instant now = clock.instant();
        PaymentTransaction captured = new PaymentTransaction(
                current.id(), current.orderId(), current.idempotencyKey(), current.requestHash(),
                current.provider(), current.providerReference(), current.amountMinor(),
                current.refundedAmountMinor(), current.currency(), PaymentStatus.CAPTURED, null,
                current.correlationId(), current.createdAt(), now, current.version() + 1);
        repository.update(captured, List.of(eventFactory.captured(captured)));
        return captured;
    }

    @Transactional
    public PaymentTransaction refund(String paymentId, String idempotencyKey, RefundPaymentRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String reason = requireNonBlank(request.reason(), "reason");
        long amountMinor = request.amountMinor();
        String requestHash = refundHash(paymentId, amountMinor, reason);

        Optional<PaymentRefund> existingRefund = repository.findRefundByIdempotencyKey(key);
        if (existingRefund.isPresent()) {
            if (!existingRefund.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different refund request");
            }
            return repository.findById(paymentId)
                    .orElseThrow(() -> new PaymentNotFoundException(paymentId));
        }

        PaymentTransaction current = repository.findByIdForUpdate(paymentId)
                .orElseThrow(() -> new PaymentNotFoundException(paymentId));
        if (!current.status().canRefund()) {
            throw new PaymentStateConflictException(
                    "Payment " + paymentId + " cannot be refunded from state " + current.status());
        }
        if (amountMinor > current.remainingRefundableAmountMinor()) {
            throw new PaymentStateConflictException(
                    "Refund amount exceeds remaining refundable amount " + current.remainingRefundableAmountMinor());
        }
        ProviderDecision decision = provider.refund(
                current.provider(), current.providerReference(), amountMinor);
        if (!decision.approved()) {
            throw new PaymentStateConflictException(
                    "Provider refund failed for payment " + paymentId + ": " + decision.failureCode());
        }
        Instant now = clock.instant();
        long newRefundedAmount = current.refundedAmountMinor() + amountMinor;
        PaymentStatus newStatus = newRefundedAmount == current.amountMinor()
                ? PaymentStatus.REFUNDED : PaymentStatus.PARTIALLY_REFUNDED;
        PaymentTransaction updated = new PaymentTransaction(
                current.id(), current.orderId(), current.idempotencyKey(), current.requestHash(),
                current.provider(), current.providerReference(), current.amountMinor(),
                newRefundedAmount, current.currency(), newStatus, null, current.correlationId(),
                current.createdAt(), now, current.version() + 1);
        PaymentRefund refund = new PaymentRefund(
                "ref_" + UUID.randomUUID().toString().replace("-", ""),
                paymentId, amountMinor, reason, key, requestHash, decision.providerReference(),
                CorrelationIdFilter.currentCorrelationId(), now);
        repository.insertRefund(refund, updated, eventFactory.refunded(updated, refund));
        return updated;
    }

    @Transactional(readOnly = true)
    public PaymentTransaction getPayment(String paymentId) {
        return repository.findById(paymentId)
                .orElseThrow(() -> new PaymentNotFoundException(paymentId));
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String authorizeHash(
            String orderId, long amountMinor, String currency, String provider,
            String token, boolean captureNow) {
        return sha256(orderId + "|" + amountMinor + "|" + currency + "|" + provider
                + "|" + token + "|" + captureNow);
    }

    private static String refundHash(String paymentId, long amountMinor, String reason) {
        return sha256(paymentId + "|" + amountMinor + "|" + reason);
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

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookService.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookService.java`

```java
package com.example.ecommerce.payment.service;

import com.example.ecommerce.payment.api.WebhookResponse;
import com.example.ecommerce.payment.domain.InvalidWebhookSignatureException;
import com.example.ecommerce.payment.repository.WebhookRepository;
import com.example.ecommerce.payment.web.WebhookVerifier;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;

@Service
public class WebhookService {
    private static final String SUPPORTED_PROVIDER = "synthetic";

    private final WebhookVerifier verifier;
    private final WebhookRepository repository;
    private final Clock clock;

    public WebhookService(WebhookVerifier verifier, WebhookRepository repository, Clock clock) {
        this.verifier = verifier;
        this.repository = repository;
        this.clock = clock;
    }

    @Transactional
    public WebhookResponse handle(String provider, String eventId, String signature, String payload) {
        if (!SUPPORTED_PROVIDER.equals(provider)) {
            throw new IllegalArgumentException("Unsupported webhook provider: " + provider);
        }
        if (!StringUtils.hasText(eventId)) {
            throw new IllegalArgumentException("X-Provider-Event-Id must not be blank");
        }
        if (!verifier.verify(payload, signature)) {
            throw new InvalidWebhookSignatureException();
        }
        Instant now = clock.instant();
        boolean inserted = repository.insertIfAbsent(provider, eventId.trim(), sha256(payload), now);
        return new WebhookResponse(inserted ? "ACCEPTED" : "DUPLICATE_IGNORED",
                provider, eventId.trim());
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

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/web/CorrelationIdFilter.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.payment.web;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.MDC;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.UUID;
import java.util.regex.Pattern;

@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
public class CorrelationIdFilter extends OncePerRequestFilter {
    public static final String CORRELATION_ID_HEADER = "X-Correlation-Id";
    public static final String MDC_KEY = "correlationId";
    private static final Pattern SAFE_CORRELATION_ID = Pattern.compile("^[A-Za-z0-9._-]{1,128}$");

    public static String currentCorrelationId() {
        String current = MDC.get(MDC_KEY);
        return current != null ? current : UUID.randomUUID().toString();
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain filterChain)
            throws ServletException, IOException {
        String incoming = request.getHeader(CORRELATION_ID_HEADER);
        String correlationId = StringUtils.hasText(incoming) && SAFE_CORRELATION_ID.matcher(incoming).matches()
                ? incoming
                : UUID.randomUUID().toString();
        MDC.put(MDC_KEY, correlationId);
        response.setHeader(CORRELATION_ID_HEADER, correlationId);
        try {
            filterChain.doFilter(request, response);
        } finally {
            MDC.remove(MDC_KEY);
        }
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/web/PlatformHealthController.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/web/PlatformHealthController.java`

```java
package com.example.ecommerce.payment.web;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/health")
public class PlatformHealthController {
    private static final Logger LOGGER = LoggerFactory.getLogger(PlatformHealthController.class);

    private final JdbcTemplate jdbcTemplate;

    public PlatformHealthController(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @GetMapping("/live")
    public Map<String, String> live() {
        return Map.of("status", "UP");
    }

    @GetMapping("/ready")
    public ResponseEntity<Map<String, String>> ready() {
        try {
            jdbcTemplate.queryForObject("SELECT 1", Integer.class);
            return ResponseEntity.ok(Map.of("status", "UP"));
        } catch (RuntimeException ex) {
            LOGGER.warn("Readiness check failed: {}", ex.getClass().getSimpleName());
            return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).body(Map.of("status", "DOWN"));
        }
    }
}
```

## File: `services/payment-service/src/main/java/com/example/ecommerce/payment/web/WebhookVerifier.java`

Full path:
`$APP_ROOT/services/payment-service/src/main/java/com/example/ecommerce/payment/web/WebhookVerifier.java`

```java
package com.example.ecommerce.payment.web;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;

@Component
public class WebhookVerifier {
    private final String secret;

    public WebhookVerifier(@Value("${ecommerce.payments.webhook-secret}") String secret) {
        if (!StringUtils.hasText(secret)) {
            throw new IllegalStateException("ecommerce.payments.webhook-secret must not be blank");
        }
        this.secret = secret;
    }

    public boolean verify(String payload, String providedSignature) {
        if (!StringUtils.hasText(providedSignature)) {
            return false;
        }
        String expected = hmacSha256Hex(payload);
        return MessageDigest.isEqual(
                expected.getBytes(StandardCharsets.UTF_8),
                providedSignature.trim().toLowerCase().getBytes(StandardCharsets.UTF_8));
    }

    private String hmacSha256Hex(String payload) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            byte[] raw = mac.doFinal(payload.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(raw.length * 2);
            for (byte value : raw) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException("HMAC-SHA256 is not available", ex);
        }
    }
}
```

---

# 4. Test source files

## File: `services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

Full path:
`$APP_ROOT/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

```java
package com.example.ecommerce.payment;

import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.context.TestPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@TestPropertySource(properties = "ecommerce.payments.webhook-secret=test-webhook-secret")
class PaymentServiceIntegrationTests {
    private static final String WEBHOOK_SECRET = "test-webhook-secret";

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    static {
        POSTGRES.start();
    }

    @DynamicPropertySource
    static void datasourceProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @AfterAll
    static void stopPostgres() {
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

    private HttpResponse<String> authorize(String idempotencyKey, String correlationId, String body)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/authorize"))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> refund(String paymentId, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/" + paymentId + "/refund"))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody())
                .build());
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
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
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
}
```

## File: `services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentStatusTest.java`

Full path:
`$APP_ROOT/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentStatusTest.java`

```java
package com.example.ecommerce.payment;

import com.example.ecommerce.payment.domain.PaymentStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class PaymentStatusTest {
    @Test
    void lifecycleAllowsOnlyDefinedTransitions() {
        assertTrue(PaymentStatus.AUTHORIZED.canCapture());
        assertFalse(PaymentStatus.FAILED.canCapture());
        assertTrue(PaymentStatus.CAPTURED.canRefund());
        assertTrue(PaymentStatus.PARTIALLY_REFUNDED.canRefund());
        assertFalse(PaymentStatus.AUTHORIZED.canRefund());
        assertTrue(PaymentStatus.FAILED.isTerminal());
        assertTrue(PaymentStatus.REFUNDED.isTerminal());
    }
}
```

---

# 5. Wrapper files and generated lock files

Copy wrapper files from an existing verified service:

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

mkdir -p "$APP_ROOT/services/payment-service/gradle/wrapper"
cp "$APP_ROOT/services/inventory-service/gradlew" "$APP_ROOT/services/payment-service/gradlew"
cp "$APP_ROOT/services/inventory-service/gradlew.bat" "$APP_ROOT/services/payment-service/gradlew.bat"
cp "$APP_ROOT/services/inventory-service/gradle/wrapper/gradle-wrapper.jar" \
   "$APP_ROOT/services/payment-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/payment-service/gradlew"
```

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

Generate and commit lock files by running the first build with `--write-locks`:

```text
services/payment-service/gradle.lockfile
services/payment-service/settings-gradle.lockfile
```

---

# 6. Pre-build sanity checks

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/payment-service/settings.gradle"
test -s "$APP_ROOT/services/payment-service/build.gradle"
test -s "$APP_ROOT/services/payment-service/src/main/resources/db/migration/V1__create_payments_schema.sql"
test -s "$APP_ROOT/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/payment-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/payment-service/settings.gradle"
grep -q "spring-boot-starter-flyway" "$APP_ROOT/gradle/libs.versions.toml"
```

All `settings.gradle` files must be non-empty. Do not create tests under `src/main/test`.

---

# 7. Complete validation commands

Set Temurin 21 and run from payment-service directory:

```bash
WORKSPACE="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/payment-service"

java -version
./gradlew --no-daemon --console=plain --version
./gradlew --no-daemon --console=plain --write-locks clean build
```

Docker must be running because Testcontainers starts `postgres:18.7`.

Expected successful build output includes:

```text
> Task :compileJava
> Task :processResources
> Task :bootJar
> Task :jar SKIPPED
> Task :compileTestJava
> Task :checkstyleMain
> Task :checkstyleTest
> Task :test

PaymentServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
PaymentServiceIntegrationTests > delayedCaptureTransitionsAuthorizedToCaptured() PASSED
PaymentServiceIntegrationTests > authorizeSaleCaptureRefundLifecycleAndIdempotencyWork() PASSED
PaymentServiceIntegrationTests > webhookSignatureVerificationAndDeduplicationWork() PASSED
PaymentServiceIntegrationTests > declinedAuthorizationWritesFailedEventAndBlocksCapture() PASSED
PaymentStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED

> Task :check
> Task :build
> Task :jacocoTestReport

BUILD SUCCESSFUL
```

Run repository root automation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all four services build and test successfully.

## Manual local run and smoke test

Start PostgreSQL 18.7 for payments:

```bash
docker run --rm -d --name ecom-payment-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=payments \
  -e POSTGRES_USER=payments \
  -e POSTGRES_PASSWORD=payments \
  postgres:18.7
```

Run service (terminal 1):

```bash
cd "$APP_ROOT/services/payment-service"
DB_URL=jdbc:postgresql://localhost:5432/payments \
DB_USERNAME=payments \
DB_PASSWORD=payments \
./gradlew --no-daemon bootRun
```

Smoke test (terminal 2):

```bash
curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready

curl -i -X POST http://localhost:8080/v1/payments/authorize \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-pay-001' \
  -H 'X-Correlation-Id: local-payment-1' \
  -d '{"orderId":"ord_demo_001","amountMinor":2598,"currency":"USD","provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}'

curl -i -X POST http://localhost:8080/v1/payments/<PAYMENT_ID>/refund \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-refund-001' \
  -H 'X-Correlation-Id: local-payment-2' \
  -d '{"amountMinor":1000,"reason":"CUSTOMER_GOODWILL"}'
```

Delayed capture smoke test:

```bash
curl -i -X POST http://localhost:8080/v1/payments/authorize \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-auth-002' \
  -d '{"orderId":"ord_demo_002","amountMinor":1200,"currency":"GBP","provider":"synthetic","paymentMethodToken":"tok_synthetic_ok","capture":false}'

curl -i -X POST http://localhost:8080/v1/payments/<PAYMENT_ID>/capture \
  -H 'Idempotency-Key: demo-capture-001'
```

Webhook smoke test (synthetic local secret default):

```bash
BODY='{"eventId":"evt_demo_1","type":"payment.synthetic"}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac 'local-synthetic-webhook-secret' -hex | awk '{print $NF}')

curl -i -X POST http://localhost:8080/v1/payments/webhooks/synthetic \
  -H 'Content-Type: application/json' \
  -H "X-Provider-Event-Id: evt_demo_1" \
  -H "X-Provider-Signature: $SIG" \
  -d "$BODY"
```

Run the same request again → `DUPLICATE_IGNORED`.

Verify outbox rows:

```bash
docker exec -i ecom-payment-postgres psql -U payments -d payments -c \
  "select event_type, aggregate_id, published_at from outbox order by created_at;"
```

Cleanup:

```bash
docker rm -f ecom-payment-postgres
```

## Optional Docker build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/payment-service/Dockerfile -t ecom-payment-service:dev .
```

Temurin image tags are not yet digest-pinned; verify and record digests before treating Docker build
as course evidence.

---

# 8. Reusable pattern for the remaining services

Status after this reference:

| Service | Store / migration | Package root | Key events / scope |
|---|---|---|---|
| `catalog-service` | DynamoDB table `ecom-catalog-<env>`; IaC + data scripts, **no Flyway** | `com.example.ecommerce.catalog` | Bootstrap skeleton done; next slice Product API, conditional SKU uniqueness, outbox, `catalog.product.created/updated/archived.v1` |
| `order-service` | PostgreSQL `orders`, Flyway | `com.example.ecommerce.order` | First slice reference done: create/get/cancel order + outbox |
| `inventory-service` | PostgreSQL `inventory`, Flyway | `com.example.ecommerce.inventory` | First slice reference done: stock, HELD reservations, commit/release, adjustments, outbox, concurrency proof |
| `payment-service` | PostgreSQL `payments`, Flyway | `com.example.ecommerce.payment` | **This reference:** synthetic provider ACL, authorize/capture/refund, webhook verify/dedup, outbox |
| `invoice-service` | PostgreSQL `invoices` + S3-compatible object storage, Flyway | `com.example.ecommerce.invoice` | `invoices.invoice.upload_requested/processed/failed.v1`; presigned upload/download, quarantine, no document bytes in DB |
| `audit-service` | PostgreSQL `audit` monthly partitions, Flyway | `com.example.ecommerce.audit` | Append-only `audit_records`; consumes all business topics; no write API; archive deferred |
| `notification-service` | PostgreSQL `notifications`, Flyway | `com.example.ecommerce.notification` | Delivery attempts/retries; `notifications.notification.sent/failed.v1`; synthetic contact table |
| `analytics-service` | PostgreSQL read models, Flyway | `com.example.ecommerce.analytics` | Read-only query API; Flink owns projections; no direct consumer in Flink profile |

## Step-by-step recipe for each new service

1. **Check dependencies first.** Add only exact versions/aliases to root
   `gradle/libs.versions.toml`; never hardcode versions in service `build.gradle`.
2. **Create service directory** `services/<service-name>/src/main/java/com/example/ecommerce/<package>/`
   and `src/test/java/...`.
3. **Copy wrapper files** (`gradlew`, `gradlew.bat`, `gradle-wrapper.jar`,
   `gradle-wrapper.properties`) from an existing verified service. Never leave `settings.gradle`
   empty.
4. **Copy `settings.gradle` pattern** changing only `rootProject.name`:
   ```groovy
   pluginManagement {
       repositories {
           gradlePluginPortal()
           mavenCentral()
       }
   }

   rootProject.name = '<service-name>'

   includeBuild('../../build-logic')

   dependencyResolutionManagement {
       versionCatalogs {
           create('libs') {
               from(files('../../gradle/libs.versions.toml'))
           }
       }
   }
   ```
5. **Copy `build.gradle` pattern** with shared plugins:
   ```groovy
   plugins {
       id 'ecom.java-conventions'
       alias(libs.plugins.springBoot)
       id 'ecom.spring-boot-conventions'
   }

   group = 'com.example.ecommerce'
   version = '0.1.0-SNAPSHOT'
   description = '<Bounded context> bounded context service'

   dependencies {
       // service-specific dependencies from root gradle/libs.versions.toml
   }
   ```
6. **Reuse plumbing verbatim, changing packages/names:** main class, correlation filter, `/health/live`
   + dependency-backed `/health/ready`, RFC 9457 Problem Details handler, injectable UTC `Clock`,
   configuration profiles with env overrides, tests under `src/test`.
7. **PostgreSQL services:** `spring-boot-starter-flyway`, `postgresql-jdbc`, `flyway-core`,
   `flyway-database-postgresql`; `V1__...sql` in `src/main/resources/db/migration`; one schema per
   service; transactional outbox in same DB transaction.
8. **Provider/external boundaries:** wrap external providers behind an interface (see
   `PaymentProvider`); use a clearly labelled synthetic/local adapter until a real sandbox is
   approved; never store card data or raw provider errors.
9. **Webhook/callback endpoints:** verify signatures over raw body with constant-time compare,
   deduplicate by provider event ID in DB, fail closed; test valid, invalid, missing header and
   duplicate replay.
10. **Tests:** real `postgres:18.7` Testcontainer via `@DynamicPropertySource`; test happy path,
    idempotency, provider decline, state conflicts, outbox rows (`payload::jsonb`), webhooks,
    validation/Problem Details, health endpoints; stop container in `@AfterAll`.
11. **Docs + Dockerfile:** service README scope/smoke/deferred items; non-root Dockerfile built from
    repo root; update root README/structure docs when adding services (`scripts/*` auto-discover
    `services/*/gradlew`).
12. **Validation gate:** `--write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`,
    `test-all.sh`; confirm residual containers/volumes/networks cleaned; save evidence and update
    governance/course files.
13. **Keep deferred items explicit:** security/JWT/scopes, outbox Kafka relay, cross-service saga
    calls, expiry workers, reconciliation, pagination, UI, cloud deployment and Docker digest
    pinning are not implemented until their own slices.

## Generic PostgreSQL service build dependencies template

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = '<Bounded context> bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

## Generic Testcontainers PostgreSQL setup pattern

```java
static final PostgreSQLContainer POSTGRES =
        new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

static {
    POSTGRES.start();
}

@DynamicPropertySource
static void datasourceProperties(DynamicPropertyRegistry registry) {
    registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
    registry.add("spring.datasource.username", POSTGRES::getUsername);
    registry.add("spring.datasource.password", POSTGRES::getPassword);
}

@AfterAll
static void stopPostgres() {
    POSTGRES.stop();
}
```

## Suggested next order

1. `invoice-service` first slice (PostgreSQL metadata + S3-compatible presigned upload workflow,
   quarantine status; MinIO alternative decision from COMP-01 proof evidence applies).
2. `audit-service` append-only consumer/model and query API.
3. `notification-service` delivery attempts/retries with synthetic contact table.
4. `analytics-service` read-only projections API.
5. `catalog-service` product API with DynamoDB access-pattern tests and outbox.
6. Security slice (OAuth2 resource server/JWT/scopes/object-level authorization) across services and
   outbox Kafka relay/schema compatibility with Kafka 4.4.0 / Spring Kafka 4.2.0 / Confluent 8.4.1.
