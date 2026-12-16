# notification-service — First Bounded Slice Full Reference

> **Reference order:** 07 of 08 (first-slice service references)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/07-NOTIFICATION-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Service:** `notification-service`
> **Slice:** First slice — synthetic contacts, idempotent event ingestion, deterministic delivery, sent/failed outbox, read API filters/cursor
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
> **Predecessor:** `06-AUDIT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Successor:** `08-ANALYTICS-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** Complete first bounded slice for Notification: PostgreSQL/Flyway synthetic notification_contacts + notification_attempts + outbox, internal idempotent event ingestion for order/payment/invoice events (no HTTP write endpoint), deterministic local delivery adapter with missing/disabled/bounce failures, sent/failed outbox events with pseudonymous targetRef (no raw email), cursor-paginated read API and real PostgreSQL 18.7 Testcontainers tests.
> **File status marking used by this reference:** All `services/notification-service/` files are NEW for this slice. `gradle/libs.versions.toml` is REFERENCE CHECK. Wrapper scripts/jar are COPIED; wrapper properties NEW; lock files GENERATED. Per-file purpose table is in section 1 of this document.
> **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.


This document is the complete implementation reference for the next approved service after
`audit-service`: **`notification-service`**.

It follows the accepted architecture decisions:

- ADR-0001: Notification is the next service in the first vertical slice after catalogue, ordering,
  inventory, payments, invoicing and audit.
- ADR-0002: `notification-service` owns PostgreSQL database `notifications`; Flyway owns schema
  migrations; `notification_attempts(id, event_id)` is unique for consumer idempotency.
- ADR-0004: notification consumes orders/payments/invoices topics using the shared event envelope;
  consumers are idempotent by `eventId`; payloads contain pseudonymous target refs, no raw email.
- Data ownership: v1 owns a seeded synthetic contact table; no customer-profile service and no real
  personal data.
- API inventory: no public "send notification" endpoint in v1; `GET /v1/notifications/{id}` and
  `GET /v1/notifications` filter by status/date; notifications are event-driven only.
- ADR-0014: independent service Gradle build using shared `build-logic/` and
  `gradle/libs.versions.toml`.

The complete code was validated in a temporary copy containing all previous six services plus the
new `notification-service`:

- Eclipse Temurin `21.0.13.1+2`
- Gradle `9.9.4` wrapper with verified SHA-256
- Spring Boot `4.2.0`
- PostgreSQL `18.7` via Testcontainers `2.0.5`
- PostgreSQL JDBC `42.7.15`
- Flyway `13.14.0` (`spring-boot-starter-flyway`, `flyway-core`,
  `flyway-database-postgresql`)
- Docker Phase A stack (Engine `28.3.3`)

Validation result:

```text
BUILD SUCCESSFUL in 12s
14 actionable tasks: 10 executed, 4 up-to-date

NotificationServiceIntegrationTests > failuresAndUnsupportedEventsAreHandledWithoutLeakingEmail() PASSED
NotificationServiceIntegrationTests > confirmedOrderSendsNotificationIsIdempotentAndQueryWorks() PASSED
NotificationServiceIntegrationTests > validationCursorErrorsNoWriteEndpointAndHealthContractsWork() PASSED
NotificationStatusTest > statusSuccessFlagIsExplicit() PASSED
```

Also validated at repository root for all seven services:

```text
./scripts/verify-wrappers.sh   -> OK for all 7 services
./scripts/build-all.sh         -> BUILD SUCCESSFUL for all 7 services
```

## Start here — real-life analogy, why it matters, and numbered visual map (reference 07)

**Analogy in plain words:** The post office uses a synthetic address book (no real PII). Incoming events become notices in the out-tray; missing/disabled/bouncing addresses produce FAILED notices instead of leaking email, and sent notices drop an event in the mailroom outbox.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Synthetic address book | **notification_contacts table seeded with fake emails** | Never use real customer PII in local demo. | Privacy leaks/real emails sent accidentally. |
| Notice templates | **deterministic event-type templates** | Same event type always uses deterministic template. | Inconsistent/missing messages. |
| Deterministic toy postman | **SyntheticEmailDelivery adapter** | bounce-* addresses fail; others succeed deterministically. | External email dependency breaks tests. |
| No address printed on public list | **pseudonymous targetRef + PII-safe response assertion** | Read API/events avoid raw email leakage. | PII exposure in API/logs/events. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply notification files, V1/V2 migrations and tests. | Creates contacts, attempts, outbox and deterministic delivery adapter. | Build passes; migrations seed synthetic contacts. |
| 2 | Run NotificationServiceIntegrationTests with real PostgreSQL 18.7. | Proves sent/failed outcomes, idempotency and PII-safe responses. | Notification tests PASSED. |
| 3 | Ingest unsupported/duplicate event in test. | Confirms ignored unsupported and duplicate idempotency. | IGNORED_UNSUPPORTED_EVENT / DUPLICATE_IGNORED returned. |
| 4 | Query GET /v1/notifications and inspect response. | Verifies no raw email appears. | List returns pseudonymous fields; no @example.invalid. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/notification-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Internal ingest receives supported event envelope"]:::step
    S2["2. Check contact exists/enabled and render template"]:::data
    S3["3. Deliver via synthetic adapter or record failure"]:::warn
    S4["4. Write attempt + outbox sent/failed event"]:::data
    S5["5. Verify read API, dedup and no raw email leak"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Important implementation notes (validated)

1. **No new shared version catalog entries are required** for notification-service. It uses the
   same PostgreSQL JDBC, Flyway starter, Validation and Testcontainers aliases already present.
2. **No HTTP write endpoint.** Notifications are event-driven only. POST/PUT/DELETE to
   `/v1/notifications` returns `405 Method Not Allowed`; the test proves no row is written via HTTP.
3. **Internal ingestion boundary:** `NotificationService.ingest(String envelopeJson)` parses the
   shared event envelope, maps supported event types to templates, resolves synthetic contact,
   performs deterministic local delivery, persists attempt + outbox event atomically, and returns:
   - `SENT` / `FAILED` with `notificationId` when newly ingested
   - `DUPLICATE_IGNORED` with existing `notificationId` for replayed `eventId`
   - `IGNORED_UNSUPPORTED_EVENT` with `null` notificationId for unsupported event types
4. **Supported events and templates:**
   - `orders.order.confirmed.v1` → `ORDER_CONFIRMED`
   - `orders.order.cancelled.v1` → `ORDER_CANCELLED`
   - `payments.payment.failed.v1` → `PAYMENT_FAILED`
   - `invoices.invoice.processed.v1` → `INVOICE_READY`
   - `invoices.invoice.failed.v1` → `INVOICE_FAILED`
   Supported events require `payload.customerRef` as a non-blank pseudonymous string; missing
   `customerRef` is rejected by the ingestion boundary.
5. **Synthetic contacts only:** `V2__seed_synthetic_contacts.sql` seeds 4 synthetic contacts with
   `@example.invalid` addresses: enabled customers, one disabled contact, one bounce contact. No
   real PII is used. Raw email addresses are never returned in API responses or written to outbox
   payloads; API/events use `targetRef = customerRef`.
6. **Deterministic local delivery adapter:** `SyntheticEmailDelivery` is a course adapter with no
   network calls. Missing contact → `FAILED/CONTACT_NOT_FOUND`; disabled contact →
   `FAILED/CONTACT_DISABLED`; email starting `bounce-` → `FAILED/PROVIDER_REJECTED`; otherwise
   `SENT`. A real email provider adapter is deferred.
7. **Idempotency:** `notification_attempts.event_id` is UNIQUE; replay returns
   `DUPLICATE_IGNORED` with existing notificationId and writes no duplicate outbox event.
8. **Outbox events:** `notifications.notification.sent.v1` and
   `notifications.notification.failed.v1` are written in the same transaction as the attempt; failed
   payload includes `reasonCode`; payload includes `notificationId`, `channel`, `templateRef`,
   `targetRef`, `attempts`, `status` (and no raw email/phone).
9. **Read API:** `GET /v1/notifications/{notificationId}` and `GET /v1/notifications` with optional
   `status` (`SENT`/`FAILED`), `from`, `to`, `limit` (1-200, default 50), `cursor`; ordered
   `created_at DESC, id DESC`; cursor is URL-safe Base64 of `createdAt|notificationId`; invalid
   values return `400 INVALID_REQUEST`.
10. **Use `./gradlew bootRun`, not `./gradlew run`.** Testcontainers tests require Docker running.
11. **`-Xlint:all -Werror` and Checkstyle are active:** exceptions include `serialVersionUID = 1L`;
    tests have no unused imports.
12. **Do not create tests under `src/main/test`.** Correct source set is `src/test/java`.

## Scope of this first notification slice

Implemented:

- Internal idempotent event ingestion boundary `NotificationService.ingest(envelopeJson)` for the
  future Kafka consumers (no HTTP write endpoint).
- Supported events: order confirmed/cancelled, payment failed, invoice processed/failed.
- Synthetic seeded contact table; deterministic synthetic email delivery adapter with
  missing/disabled/bounce failure behavior.
- PostgreSQL schema: `notification_contacts`, `notification_attempts` (unique `event_id`), `outbox`.
- Failed and sent outbox events with pseudonymous target refs and no raw email leakage.
- Read API:
  - `GET /v1/notifications/{notificationId}`
  - `GET /v1/notifications?status=&from=&to=&limit=&cursor=`
- RFC 9457 Problem Details with stable codes and correlation ID; `/health/live`, DB-backed
  `/health/ready`, `/actuator/info`.
- Integration tests with real PostgreSQL 18.7 Testcontainer: send/duplicate, unsupported event,
  missing/disabled/bounce failures, outbox verification, no email leakage, read/cursor/filter,
  validation, no-write-endpoint 405 proof and health contracts.
- Dockerfile, service README, wrapper checksum and root build scripts compatibility.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- OAuth2 resource-server/JWT security and `notifications.read` scope enforcement.
- Kafka listener/consumer wiring to orders/payments/invoices topics, retry topics, DLQ and poison
  handling (ingestion method is ready for adapter).
- Real email provider adapter/SMTP/MailHog integration; background retry scheduler and provider
  receipt/webhook handling.
- Contact management API/admin operations (contacts seeded only; no real PII).
- Outbox Kafka relay to `ecom.notifications.v1`; cloud deployment and Docker image digest pinning.
- Order/invoice/payment internal calls and notification template versioning/content management.

## Absolute base path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All files below are under `$APP_ROOT`. Every file heading shows both the full relative path from
the workspace root and the path relative to the application repository root.

## File tree (new/updated files for this slice)

```text
04_APPLICATION/ecommerce-platform/
├── gradle/
│   └── libs.versions.toml                         # verify unchanged catalog entries
└── services/
    └── notification-service/
        ├── Dockerfile
        ├── README.md
        ├── build.gradle
        ├── gradle/
        │   └── wrapper/
        │       ├── gradle-wrapper.jar             # copy from existing verified service
        │       └── gradle-wrapper.properties
        ├── gradlew                                # copy from existing verified service
        ├── gradlew.bat                            # copy from existing verified service
        ├── settings.gradle
        ├── src/
        │   ├── main/
        │   │   ├── java/com/example/ecommerce/notification/
        │   │   │   ├── NotificationServiceApplication.java
        │   │   │   ├── api/
        │   │   │   │   ├── NotificationController.java
        │   │   │   │   ├── NotificationPageResponse.java
        │   │   │   │   ├── NotificationResponse.java
        │   │   │   │   └── ProblemDetailsExceptionHandler.java
        │   │   │   ├── config/
        │   │   │   │   └── ClockConfig.java
        │   │   │   ├── delivery/
        │   │   │   │   ├── DeliveryResult.java
        │   │   │   │   ├── NotificationDelivery.java
        │   │   │   │   └── SyntheticEmailDelivery.java
        │   │   │   ├── domain/
        │   │   │   │   ├── NotificationAttempt.java
        │   │   │   │   ├── NotificationContact.java
        │   │   │   │   ├── NotificationEventMessage.java
        │   │   │   │   ├── NotificationIngestionResult.java
        │   │   │   │   ├── NotificationNotFoundException.java
        │   │   │   │   ├── NotificationPage.java
        │   │   │   │   └── NotificationStatus.java
        │   │   │   ├── outbox/
        │   │   │   │   ├── NotificationEventFactory.java
        │   │   │   │   └── OutboxEvent.java
        │   │   │   ├── repository/
        │   │   │   │   ├── JdbcNotificationRepository.java
        │   │   │   │   └── NotificationRepository.java
        │   │   │   ├── service/
        │   │   │   │   └── NotificationService.java
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java
        │   │   │       └── PlatformHealthController.java
        │   │   └── resources/
        │   │       ├── application-local.yml
        │   │       ├── application.yml
        │   │       └── db/migration/
        │   │           ├── V1__create_notifications_schema.sql
        │   │           └── V2__seed_synthetic_contacts.sql
        │   └── test/
        │       └── java/com/example/ecommerce/notification/
        │           ├── NotificationServiceIntegrationTests.java
        │           └── NotificationStatusTest.java
        ├── gradle.lockfile                       # generated by --write-locks
        └── settings-gradle.lockfile              # generated by --write-locks
```

---

# 1. File purposes (complete mapping)

| Full relative path from workspace root | Status | Purpose |
|---|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | REFERENCE CHECK | Shared version catalog; no notification-specific additions required beyond existing PostgreSQL/Flyway/Testcontainers entries. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/settings.gradle` | NEW | Independent service build settings; includes shared build-logic and loads root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/build.gradle` | NEW | Service dependencies and shared convention plugins (Java 21, Spring Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/notification-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 distribution URL and verified SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/Dockerfile` | NEW | Multi-stage root-context container build; runs Spring Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/README.md` | NEW | Service scope, supported events, synthetic contacts/delivery behavior, read API, deferred items and local run notes. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application.yml` | NEW | Base config: datasource env overrides, Flyway, Actuator health/info exposure. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/db/migration/V1__create_notifications_schema.sql` | NEW | Flyway schema for notification_contacts, notification_attempts, outbox, constraints and indexes. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/db/migration/V2__seed_synthetic_contacts.sql` | NEW | Seed deterministic synthetic contacts only (@example.invalid, disabled and bounce synthetic rows); no real PII. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/NotificationServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/web/CorrelationIdFilter.java` | NEW | Accepts/validates X-Correlation-Id or generates UUID; propagates MDC and echoes response header. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/web/PlatformHealthController.java` | NEW | Exposes /health/live and DB-backed /health/ready endpoints. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationStatus.java` | NEW | Notification status enum SENT/FAILED with success check. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationContact.java` | NEW | Synthetic contact record (customerRef, email, display name, enabled, updatedAt) internal only. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationAttempt.java` | NEW | Notification delivery attempt aggregate/read model with event idempotency, template, pseudonymous targetRef, status, attempts and timestamps. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationEventMessage.java` | NEW | Shared event-envelope deserialization DTO consumed by internal ingestion boundary. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationIngestionResult.java` | NEW | Ingestion result status (SENT/FAILED/DUPLICATE_IGNORED/IGNORED_UNSUPPORTED_EVENT) plus notificationId. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationPage.java` | NEW | Read model pairing a page of notification attempts with optional next cursor. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationNotFoundException.java` | NEW | Domain exception mapped to 404 NOTIFICATION_NOT_FOUND. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/DeliveryResult.java` | NEW | Delivery adapter result record (delivered flag + failure code). |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/NotificationDelivery.java` | NEW | Delivery port for notification adapters; receives resolved contact internally. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/SyntheticEmailDelivery.java` | NEW | Deterministic local email adapter; bounce-* emails fail PROVIDER_REJECTED, no external calls/raw email exposure. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/OutboxEvent.java` | NEW | Transactional outbox event record written atomically with notification attempt. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/NotificationEventFactory.java` | NEW | Builds event envelopes for notifications.notification.sent.v1 and notifications.notification.failed.v1 with pseudonymous targetRef. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationResponse.java` | NEW | Read response DTO; exposes pseudonymous targetRef/customerRef, never raw email/contact details. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationPageResponse.java` | NEW | Response DTO for cursor-paginated notification list. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationController.java` | NEW | Read-only REST controller for GET notification and list/filter/cursor endpoints; no write endpoints. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper with stable codes, correlation ID and validation errors. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/NotificationRepository.java` | NEW | Persistence port for contacts, attempts, eventId lookup, insert+outbox and filtered keyset search. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/JdbcNotificationRepository.java` | NEW | JDBC implementation with row mapping, JSONB outbox insert, contact lookup and keyset cursor queries. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationService.java` | NEW | Internal event ingestion mapping, idempotency, contact resolution, synthetic delivery, outbox emission, cursor search and read; no HTTP write. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 Testcontainer: send/duplicate, unsupported event, failures, no email leakage, read/cursor/filter, validation, 405 write proof, health contracts. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationStatusTest.java` | NEW | Unit test for NotificationStatus success flag. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/gradlew` | COPIED | Gradle wrapper Unix script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/notification-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/notification-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar copied from an existing verified service (binary, not pasted). |
| `04_APPLICATION/ecommerce-platform/services/notification-service/gradle.lockfile` | GENERATED | Generated and committed dependency lock file produced by --write-locks. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/settings-gradle.lockfile` | GENERATED | Generated and committed settings/buildscript lock file produced by --write-locks. |

`build-logic/` plugins, `config/checkstyle/checkstyle.xml` and root scripts do **not** need code
changes for this slice; scripts auto-discover `services/*/gradlew`.

---

# 2. Shared version catalog check

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full path from application repository root:
`gradle/libs.versions.toml`

No notification-specific additions are required; verify the catalog matches this content:

```toml
[versions]
java = "21"
springBoot = "4.2.0"
checkstyle = "14.5.0"
jacoco = "0.8.16"
postgresql = "42.7.15"
flyway = "13.14.0"
testcontainers = "2.0.5"
awsSdk = "2.61.0"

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
testcontainers-core = { module = "org.testcontainers:testcontainers" }
testcontainers-postgresql = { module = "org.testcontainers:testcontainers-postgresql" }
aws-sdk-bom = { module = "software.amazon.awssdk:bom", version.ref = "awsSdk" }
aws-sdk-s3 = { module = "software.amazon.awssdk:s3" }

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
```
---

# 3. notification-service build and runtime files

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/settings.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/settings.gradle`

Full path from application repository root:
`services/notification-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'notification-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/build.gradle`

Full path from application repository root:
`services/notification-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Notification bounded context service'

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

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/gradle/wrapper/gradle-wrapper.properties`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/gradle/wrapper/gradle-wrapper.properties`

Full path from application repository root:
`services/notification-service/gradle/wrapper/gradle-wrapper.properties`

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

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/Dockerfile`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/Dockerfile`

Full path from application repository root:
`services/notification-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/notification-service/Dockerfile -t ecom-notification-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/notification-service services/notification-service
RUN chmod +x services/notification-service/gradlew \
    && cd services/notification-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/notification-service/build/libs/notification-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/README.md`

Full path from application repository root:
`services/notification-service/README.md`

```markdown
# notification-service — Notification bounded context

First bounded implementation slice for Notification:

- PostgreSQL `notifications` database: `notification_contacts` seeded with synthetic contacts only,
  `notification_attempts` with unique `event_id` idempotency, `outbox` for sent/failed events.
- Internal idempotent ingestion boundary `NotificationService.ingest(String envelopeJson)` for future
  Kafka consumers. Supported event types:
  - `orders.order.confirmed.v1` → template `ORDER_CONFIRMED`
  - `orders.order.cancelled.v1` → template `ORDER_CANCELLED`
  - `payments.payment.failed.v1` → template `PAYMENT_FAILED`
  - `invoices.invoice.processed.v1` → template `INVOICE_READY`
  - `invoices.invoice.failed.v1` → template `INVOICE_FAILED`
- Local deterministic `SyntheticEmailDelivery` adapter: contacts starting `bounce-` fail with
  `PROVIDER_REJECTED`; unknown contacts fail `CONTACT_NOT_FOUND`; disabled contacts fail
  `CONTACT_DISABLED`; otherwise status `SENT`.
- Read API:
  - `GET /v1/notifications/{notificationId}`
  - `GET /v1/notifications?status=&from=&to=&limit=&cursor=`
- **No HTTP write endpoint**; notifications are event-driven only.
- Outbox events: `notifications.notification.sent.v1` and `notifications.notification.failed.v1`
  with pseudonymous `targetRef` (customer reference), never raw email/phone.
- RFC 9457 Problem Details, correlation ID filter, `/health/live`, DB-backed `/health/ready`,
  `/actuator/info`.

Out of scope for this slice: OAuth2/JWT security (`notifications.read`), Kafka listener/retry/DLQ
wiring, real email provider adapter, background retry scheduler, delivery receipt/webhook handling,
list pagination beyond cursor implemented here, cloud deployment and Docker image digest pinning.

## Local PostgreSQL

```bash
docker run --rm -d --name ecom-notification-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=notifications -e POSTGRES_USER=notifications -e POSTGRES_PASSWORD=notifications \
  postgres:18.7
```

Run:

```bash
cd services/notification-service
DB_URL=jdbc:postgresql://localhost:5432/notifications \
DB_USERNAME=notifications \
DB_PASSWORD=notifications \
./gradlew --no-daemon bootRun
```

There is intentionally no curl command to create a notification because notifications have no write
API. Ingestion happens through the internal consumer boundary; tests exercise it directly.

```bash
curl -i http://localhost:8080/v1/notifications?limit=20
```
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application.yml`

Full path from application repository root:
`services/notification-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: notification-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/notifications}
    username: ${DB_USERNAME:notifications}
    password: ${DB_PASSWORD:notifications}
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
    name: notification-service
    description: Notification bounded context service
    version: 0.1.0-SNAPSHOT
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application-local.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application-local.yml`

Full path from application repository root:
`services/notification-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/db/migration/V1__create_notifications_schema.sql`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/db/migration/V1__create_notifications_schema.sql`

Full path from application repository root:
`services/notification-service/src/main/resources/db/migration/V1__create_notifications_schema.sql`

```sql
CREATE TABLE notification_contacts (
    customer_ref VARCHAR(128) PRIMARY KEY,
    email VARCHAR(256) NOT NULL,
    display_name VARCHAR(128) NOT NULL,
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE notification_attempts (
    id VARCHAR(64) PRIMARY KEY,
    event_id VARCHAR(128) NOT NULL UNIQUE,
    event_type VARCHAR(128) NOT NULL,
    aggregate_type VARCHAR(64) NOT NULL,
    aggregate_id VARCHAR(128) NOT NULL,
    customer_ref VARCHAR(128),
    channel VARCHAR(32) NOT NULL,
    template_ref VARCHAR(128) NOT NULL,
    target_ref VARCHAR(256) NOT NULL,
    status VARCHAR(32) NOT NULL,
    failure_reason VARCHAR(64),
    attempts INTEGER NOT NULL CHECK (attempts >= 0),
    correlation_id VARCHAR(128) NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL,
    sent_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT ck_notification_channel CHECK (channel IN ('EMAIL')),
    CONSTRAINT ck_notification_status CHECK (status IN ('SENT', 'FAILED'))
);

CREATE INDEX idx_notification_attempts_status ON notification_attempts (status, created_at DESC);
CREATE INDEX idx_notification_attempts_customer ON notification_attempts (customer_ref);
CREATE INDEX idx_notification_attempts_cursor ON notification_attempts (created_at DESC, id DESC);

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

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/db/migration/V2__seed_synthetic_contacts.sql`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/db/migration/V2__seed_synthetic_contacts.sql`

Full path from application repository root:
`services/notification-service/src/main/resources/db/migration/V2__seed_synthetic_contacts.sql`

```sql
INSERT INTO notification_contacts (customer_ref, email, display_name, enabled, updated_at)
VALUES
    ('cust_synthetic_001', 'customer-001@example.invalid', 'Synthetic Customer One', TRUE,
     TIMESTAMPTZ '2026-12-01T00:00:00Z'),
    ('cust_synthetic_002', 'customer-002@example.invalid', 'Synthetic Customer Two', TRUE,
     TIMESTAMPTZ '2026-12-01T00:00:00Z'),
    ('cust_synthetic_disabled', 'disabled-001@example.invalid', 'Synthetic Disabled', FALSE,
     TIMESTAMPTZ '2026-12-01T00:00:00Z'),
    ('cust_synthetic_bounce', 'bounce-001@example.invalid', 'Synthetic Bounce', TRUE,
     TIMESTAMPTZ '2026-12-01T00:00:00Z')
ON CONFLICT (customer_ref) DO NOTHING;
```

---

# 4. Main Java source files

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/NotificationServiceApplication.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/NotificationServiceApplication.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/NotificationServiceApplication.java`

```java
package com.example.ecommerce.notification;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class NotificationServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(NotificationServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationController.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationController.java`

```java
package com.example.ecommerce.notification.api;

import com.example.ecommerce.notification.domain.NotificationPage;
import com.example.ecommerce.notification.service.NotificationService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/notifications")
public class NotificationController {
    private final NotificationService notificationService;

    public NotificationController(NotificationService notificationService) {
        this.notificationService = notificationService;
    }

    @GetMapping
    public NotificationPageResponse list(
            @RequestParam(value = "status", required = false) String status,
            @RequestParam(value = "from", required = false) String from,
            @RequestParam(value = "to", required = false) String to,
            @RequestParam(value = "limit", defaultValue = "50") int limit,
            @RequestParam(value = "cursor", required = false) String cursor) {
        NotificationPage page = notificationService.search(status, from, to, limit, cursor);
        return new NotificationPageResponse(
                page.attempts().stream().map(NotificationResponse::from).toList(),
                page.nextCursor());
    }

    @GetMapping("/{notificationId}")
    public NotificationResponse get(@PathVariable("notificationId") String notificationId) {
        return NotificationResponse.from(notificationService.getNotification(notificationId));
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationPageResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationPageResponse.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationPageResponse.java`

```java
package com.example.ecommerce.notification.api;

import java.util.List;

public record NotificationPageResponse(List<NotificationResponse> notifications, String nextCursor) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationResponse.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationResponse.java`

```java
package com.example.ecommerce.notification.api;

import com.example.ecommerce.notification.domain.NotificationAttempt;

import java.time.Instant;

public record NotificationResponse(
        String notificationId,
        String eventId,
        String eventType,
        String aggregateType,
        String aggregateId,
        String customerRef,
        String channel,
        String templateRef,
        String targetRef,
        String status,
        String failureReason,
        int attempts,
        String correlationId,
        Instant occurredAt,
        Instant sentAt,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static NotificationResponse from(NotificationAttempt attempt) {
        return new NotificationResponse(
                attempt.id(),
                attempt.eventId(),
                attempt.eventType(),
                attempt.aggregateType(),
                attempt.aggregateId(),
                attempt.customerRef(),
                attempt.channel(),
                attempt.templateRef(),
                attempt.targetRef(),
                attempt.status().name(),
                attempt.failureReason(),
                attempt.attempts(),
                attempt.correlationId(),
                attempt.occurredAt(),
                attempt.sentAt(),
                attempt.createdAt(),
                attempt.updatedAt(),
                attempt.version());
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/ProblemDetailsExceptionHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/ProblemDetailsExceptionHandler.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.notification.api;

import com.example.ecommerce.notification.domain.NotificationNotFoundException;
import com.example.ecommerce.notification.web.CorrelationIdFilter;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingRequestHeaderException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

import java.net.URI;
import java.util.List;
import java.util.Map;

@RestControllerAdvice
public class ProblemDetailsExceptionHandler {
    @ExceptionHandler(NotificationNotFoundException.class)
    ProblemDetail handleNotFound(NotificationNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Notification not found", "NOTIFICATION_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    ProblemDetail handleTypeMismatch(MethodArgumentTypeMismatchException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid query parameter", "INVALID_REQUEST",
                "Invalid value for parameter " + ex.getName(), request);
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

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/ClockConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/ClockConfig.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/config/ClockConfig.java`

```java
package com.example.ecommerce.notification.config;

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

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/DeliveryResult.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/DeliveryResult.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/DeliveryResult.java`

```java
package com.example.ecommerce.notification.delivery;

public record DeliveryResult(boolean delivered, String failureCode) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/NotificationDelivery.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/NotificationDelivery.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/NotificationDelivery.java`

```java
package com.example.ecommerce.notification.delivery;

import com.example.ecommerce.notification.domain.NotificationContact;

public interface NotificationDelivery {
    DeliveryResult deliver(NotificationContact contact, String templateRef, String notificationId);
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/SyntheticEmailDelivery.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/SyntheticEmailDelivery.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/SyntheticEmailDelivery.java`

```java
package com.example.ecommerce.notification.delivery;

import com.example.ecommerce.notification.domain.NotificationContact;
import org.springframework.stereotype.Component;

/**
 * Deterministic local course adapter. It makes no external calls and never exposes raw email in
 * events or API responses. A real email provider adapter replaces this in a later bounded slice.
 */
@Component
public class SyntheticEmailDelivery implements NotificationDelivery {
    @Override
    public DeliveryResult deliver(NotificationContact contact, String templateRef, String notificationId) {
        if (contact.email().startsWith("bounce-")) {
            return new DeliveryResult(false, "PROVIDER_REJECTED");
        }
        return new DeliveryResult(true, null);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationAttempt.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationAttempt.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationAttempt.java`

```java
package com.example.ecommerce.notification.domain;

import java.time.Instant;

public record NotificationAttempt(
        String id,
        String eventId,
        String eventType,
        String aggregateType,
        String aggregateId,
        String customerRef,
        String channel,
        String templateRef,
        String targetRef,
        NotificationStatus status,
        String failureReason,
        int attempts,
        String correlationId,
        Instant occurredAt,
        Instant sentAt,
        Instant createdAt,
        Instant updatedAt,
        long version) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationContact.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationContact.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationContact.java`

```java
package com.example.ecommerce.notification.domain;

import java.time.Instant;

public record NotificationContact(
        String customerRef,
        String email,
        String displayName,
        boolean enabled,
        Instant updatedAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationEventMessage.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationEventMessage.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationEventMessage.java`

```java
package com.example.ecommerce.notification.domain;

import java.util.Map;

public record NotificationEventMessage(
        String eventId,
        String eventType,
        Integer eventVersion,
        String occurredAt,
        String producer,
        String aggregateType,
        String aggregateId,
        String correlationId,
        String causationId,
        String traceparent,
        String schemaSubject,
        Map<String, Object> payload) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationIngestionResult.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationIngestionResult.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationIngestionResult.java`

```java
package com.example.ecommerce.notification.domain;

public record NotificationIngestionResult(String status, String notificationId) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationNotFoundException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationNotFoundException.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationNotFoundException.java`

```java
package com.example.ecommerce.notification.domain;

public class NotificationNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public NotificationNotFoundException(String notificationId) {
        super("Notification not found: " + notificationId);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationPage.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationPage.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationPage.java`

```java
package com.example.ecommerce.notification.domain;

import java.util.List;

public record NotificationPage(List<NotificationAttempt> attempts, String nextCursor) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationStatus.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationStatus.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationStatus.java`

```java
package com.example.ecommerce.notification.domain;

public enum NotificationStatus {
    SENT,
    FAILED;

    public boolean isSuccessful() {
        return this == SENT;
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/NotificationEventFactory.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/NotificationEventFactory.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/NotificationEventFactory.java`

```java
package com.example.ecommerce.notification.outbox;

import com.example.ecommerce.notification.domain.NotificationAttempt;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

@Component
public class NotificationEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public NotificationEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent sent(NotificationAttempt attempt) {
        Map<String, Object> payload = basePayload(attempt);
        return build(attempt, "notifications.notification.sent.v1",
                "ecom.notifications.v1-notifications.notification.sent.v1-value", payload);
    }

    public OutboxEvent failed(NotificationAttempt attempt) {
        Map<String, Object> payload = basePayload(attempt);
        payload.put("reasonCode", attempt.failureReason());
        return build(attempt, "notifications.notification.failed.v1",
                "ecom.notifications.v1-notifications.notification.failed.v1-value", payload);
    }

    private Map<String, Object> basePayload(NotificationAttempt attempt) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("notificationId", attempt.id());
        payload.put("channel", attempt.channel());
        payload.put("templateRef", attempt.templateRef());
        payload.put("targetRef", attempt.targetRef());
        payload.put("attempts", attempt.attempts());
        payload.put("status", attempt.status().name());
        return payload;
    }

    private OutboxEvent build(NotificationAttempt attempt, String eventType, String schemaSubject,
                              Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "notification-service");
        envelope.put("aggregateType", "Notification");
        envelope.put("aggregateId", attempt.id());
        envelope.put("correlationId", attempt.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", attempt.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, attempt.id(),
                    payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/OutboxEvent.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/OutboxEvent.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/outbox/OutboxEvent.java`

```java
package com.example.ecommerce.notification.outbox;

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

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/JdbcNotificationRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/JdbcNotificationRepository.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/repository/JdbcNotificationRepository.java`

```java
package com.example.ecommerce.notification.repository;

import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.domain.NotificationStatus;
import com.example.ecommerce.notification.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Repository
public class JdbcNotificationRepository implements NotificationRepository {
    private static final String ATTEMPT_COLUMNS = """
            id, event_id, event_type, aggregate_type, aggregate_id, customer_ref, channel,
            template_ref, target_ref, status, failure_reason, attempts, correlation_id,
            occurred_at, sent_at, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcNotificationRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<NotificationAttempt> findById(String notificationId) {
        List<NotificationAttempt> rows = jdbcTemplate.query(
                "SELECT " + ATTEMPT_COLUMNS + " FROM notification_attempts WHERE id = ?",
                (rs, rowNum) -> mapAttempt(rs), notificationId);
        return rows.stream().findFirst();
    }

    @Override
    public Optional<NotificationAttempt> findByEventId(String eventId) {
        List<NotificationAttempt> rows = jdbcTemplate.query(
                "SELECT " + ATTEMPT_COLUMNS + " FROM notification_attempts WHERE event_id = ?",
                (rs, rowNum) -> mapAttempt(rs), eventId);
        return rows.stream().findFirst();
    }

    @Override
    public Optional<NotificationContact> findContact(String customerRef) {
        List<NotificationContact> rows = jdbcTemplate.query("""
                        SELECT customer_ref, email, display_name, enabled, updated_at
                        FROM notification_contacts WHERE customer_ref = ?
                        """,
                (rs, rowNum) -> new NotificationContact(
                        rs.getString("customer_ref"),
                        rs.getString("email"),
                        rs.getString("display_name"),
                        rs.getBoolean("enabled"),
                        toInstant(rs.getObject("updated_at", OffsetDateTime.class))),
                customerRef);
        return rows.stream().findFirst();
    }

    @Override
    public void insert(NotificationAttempt attempt, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO notification_attempts (
                            id, event_id, event_type, aggregate_type, aggregate_id, customer_ref,
                            channel, template_ref, target_ref, status, failure_reason, attempts,
                            correlation_id, occurred_at, sent_at, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                attempt.id(), attempt.eventId(), attempt.eventType(), attempt.aggregateType(),
                attempt.aggregateId(), attempt.customerRef(), attempt.channel(), attempt.templateRef(),
                attempt.targetRef(), attempt.status().name(), attempt.failureReason(), attempt.attempts(),
                attempt.correlationId(), toOffsetDateTime(attempt.occurredAt()),
                toOffsetDateTime(attempt.sentAt()), toOffsetDateTime(attempt.createdAt()),
                toOffsetDateTime(attempt.updatedAt()), attempt.version());
        jdbcTemplate.update("""
                        INSERT INTO outbox (
                            id, event_id, event_type, aggregate_id, payload, headers, created_at
                        ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
    }

    @Override
    public List<NotificationAttempt> search(
            String status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorId,
            int limit) {
        StringBuilder sql = new StringBuilder("SELECT ").append(ATTEMPT_COLUMNS)
                .append(" FROM notification_attempts WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (status != null) {
            sql.append(" AND status = ?");
            args.add(status);
        }
        if (from != null) {
            sql.append(" AND created_at >= ?");
            args.add(toOffsetDateTime(from));
        }
        if (to != null) {
            sql.append(" AND created_at <= ?");
            args.add(toOffsetDateTime(to));
        }
        if (cursorCreatedAt != null && cursorId != null) {
            sql.append(" AND (created_at, id) < (?, ?)");
            args.add(toOffsetDateTime(cursorCreatedAt));
            args.add(cursorId);
        }
        sql.append(" ORDER BY created_at DESC, id DESC LIMIT ?");
        args.add(limit);
        return jdbcTemplate.query(sql.toString(), (rs, rowNum) -> mapAttempt(rs), args.toArray());
    }

    private static NotificationAttempt mapAttempt(ResultSet rs) throws SQLException {
        return new NotificationAttempt(
                rs.getString("id"),
                rs.getString("event_id"),
                rs.getString("event_type"),
                rs.getString("aggregate_type"),
                rs.getString("aggregate_id"),
                rs.getString("customer_ref"),
                rs.getString("channel"),
                rs.getString("template_ref"),
                rs.getString("target_ref"),
                NotificationStatus.valueOf(rs.getString("status")),
                rs.getString("failure_reason"),
                rs.getInt("attempts"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("occurred_at", OffsetDateTime.class)),
                toInstant(rs.getObject("sent_at", OffsetDateTime.class)),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return instant == null ? null : OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/NotificationRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/NotificationRepository.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/repository/NotificationRepository.java`

```java
package com.example.ecommerce.notification.repository;

import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface NotificationRepository {
    Optional<NotificationAttempt> findById(String notificationId);

    Optional<NotificationAttempt> findByEventId(String eventId);

    Optional<NotificationContact> findContact(String customerRef);

    void insert(NotificationAttempt attempt, OutboxEvent event);

    List<NotificationAttempt> search(
            String status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorId,
            int limit);
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationService.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationService.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationService.java`

```java
package com.example.ecommerce.notification.service;

import com.example.ecommerce.notification.delivery.DeliveryResult;
import com.example.ecommerce.notification.delivery.NotificationDelivery;
import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.domain.NotificationEventMessage;
import com.example.ecommerce.notification.domain.NotificationIngestionResult;
import com.example.ecommerce.notification.domain.NotificationNotFoundException;
import com.example.ecommerce.notification.domain.NotificationPage;
import com.example.ecommerce.notification.domain.NotificationStatus;
import com.example.ecommerce.notification.outbox.NotificationEventFactory;
import com.example.ecommerce.notification.outbox.OutboxEvent;
import com.example.ecommerce.notification.repository.NotificationRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.Base64;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

@Service
public class NotificationService {
    private static final int MAX_LIMIT = 200;
    private static final Map<String, String> EVENT_TEMPLATES = Map.of(
            "orders.order.confirmed.v1", "ORDER_CONFIRMED",
            "orders.order.cancelled.v1", "ORDER_CANCELLED",
            "payments.payment.failed.v1", "PAYMENT_FAILED",
            "invoices.invoice.processed.v1", "INVOICE_READY",
            "invoices.invoice.failed.v1", "INVOICE_FAILED");

    private final NotificationRepository repository;
    private final NotificationDelivery delivery;
    private final NotificationEventFactory eventFactory;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public NotificationService(
            NotificationRepository repository,
            NotificationDelivery delivery,
            NotificationEventFactory eventFactory,
            ObjectMapper objectMapper,
            Clock clock) {
        this.repository = repository;
        this.delivery = delivery;
        this.eventFactory = eventFactory;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    /**
     * Internal idempotent ingestion boundary for the future Kafka consumers. There is intentionally
     * no HTTP write endpoint for notifications.
     */
    @Transactional
    public NotificationIngestionResult ingest(String envelopeJson) {
        if (!StringUtils.hasText(envelopeJson)) {
            throw new IllegalArgumentException("Event envelope must not be blank");
        }
        NotificationEventMessage message;
        try {
            message = objectMapper.readValue(envelopeJson, NotificationEventMessage.class);
        } catch (RuntimeException ex) {
            throw new IllegalArgumentException("Event envelope is not valid JSON: " + ex.getMessage(), ex);
        }
        if (message == null) {
            throw new IllegalArgumentException("Event envelope must not be null");
        }
        requireNonBlank(message.eventId(), "eventId");
        requireNonBlank(message.eventType(), "eventType");
        String eventType = message.eventType().trim();
        String templateRef = EVENT_TEMPLATES.get(eventType);
        if (templateRef == null) {
            return new NotificationIngestionResult("IGNORED_UNSUPPORTED_EVENT", null);
        }
        requireNonBlank(message.occurredAt(), "occurredAt");
        requireNonBlank(message.aggregateType(), "aggregateType");
        requireNonBlank(message.aggregateId(), "aggregateId");
        requireNonBlank(message.correlationId(), "correlationId");
        Instant occurredAt;
        try {
            occurredAt = Instant.parse(message.occurredAt().trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException("occurredAt must be an ISO-8601 instant", ex);
        }
        Map<String, Object> payload = message.payload() == null ? Map.of() : message.payload();
        String customerRef = extractCustomerRef(payload);

        Optional<NotificationAttempt> existing = repository.findByEventId(message.eventId().trim());
        if (existing.isPresent()) {
            return new NotificationIngestionResult("DUPLICATE_IGNORED", existing.get().id());
        }

        Instant now = clock.instant();
        String notificationId = "ntf_" + UUID.randomUUID().toString().replace("-", "");
        NotificationStatus status;
        String failureReason = null;
        Instant sentAt = null;
        Optional<NotificationContact> contact = repository.findContact(customerRef);
        if (contact.isEmpty()) {
            status = NotificationStatus.FAILED;
            failureReason = "CONTACT_NOT_FOUND";
        } else if (!contact.get().enabled()) {
            status = NotificationStatus.FAILED;
            failureReason = "CONTACT_DISABLED";
        } else {
            DeliveryResult deliveryResult = delivery.deliver(contact.get(), templateRef, notificationId);
            if (deliveryResult.delivered()) {
                status = NotificationStatus.SENT;
                sentAt = now;
            } else {
                status = NotificationStatus.FAILED;
                failureReason = deliveryResult.failureCode() == null
                        ? "DELIVERY_FAILED" : deliveryResult.failureCode();
            }
        }
        NotificationAttempt attempt = new NotificationAttempt(
                notificationId,
                message.eventId().trim(),
                eventType,
                message.aggregateType().trim(),
                message.aggregateId().trim(),
                customerRef,
                "EMAIL",
                templateRef,
                customerRef,
                status,
                failureReason,
                1,
                message.correlationId().trim(),
                occurredAt,
                sentAt,
                now,
                now,
                0);
        OutboxEvent event = status.isSuccessful()
                ? eventFactory.sent(attempt)
                : eventFactory.failed(attempt);
        repository.insert(attempt, event);
        return new NotificationIngestionResult(status.name(), notificationId);
    }

    @Transactional(readOnly = true)
    public NotificationPage search(String status, String from, String to, int limit, String cursor) {
        if (limit < 1 || limit > MAX_LIMIT) {
            throw new IllegalArgumentException("limit must be between 1 and " + MAX_LIMIT);
        }
        String normalizedStatus = null;
        if (StringUtils.hasText(status)) {
            try {
                normalizedStatus = NotificationStatus.valueOf(status.trim().toUpperCase()).name();
            } catch (IllegalArgumentException ex) {
                throw new IllegalArgumentException("status must be SENT or FAILED", ex);
            }
        }
        Instant fromInstant = parseOptionalInstant(from, "from");
        Instant toInstant = parseOptionalInstant(to, "to");
        if (fromInstant != null && toInstant != null && fromInstant.isAfter(toInstant)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        Cursor decoded = decodeCursor(cursor);
        int fetchLimit = limit + 1;
        List<NotificationAttempt> rows = repository.search(
                normalizedStatus, fromInstant, toInstant,
                decoded.createdAt(), decoded.recordId(), fetchLimit);
        boolean hasMore = rows.size() > limit;
        List<NotificationAttempt> page = hasMore ? rows.subList(0, limit) : rows;
        String nextCursor = hasMore ? encodeCursor(page.getLast()) : null;
        return new NotificationPage(List.copyOf(page), nextCursor);
    }

    @Transactional(readOnly = true)
    public NotificationAttempt getNotification(String notificationId) {
        return repository.findById(notificationId)
                .orElseThrow(() -> new NotificationNotFoundException(notificationId));
    }

    private static String extractCustomerRef(Map<String, Object> payload) {
        Object value = payload.get("customerRef");
        if (!(value instanceof String customerRef) || !StringUtils.hasText(customerRef)) {
            throw new IllegalArgumentException("payload.customerRef must be a non-blank string");
        }
        return customerRef.trim();
    }

    private static void requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
    }

    private static Instant parseOptionalInstant(String value, String name) {
        if (!StringUtils.hasText(value)) {
            return null;
        }
        try {
            return Instant.parse(value.trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO-8601 instant", ex);
        }
    }

    private static String encodeCursor(NotificationAttempt attempt) {
        String raw = attempt.createdAt().toString() + "|" + attempt.id();
        return Base64.getUrlEncoder().withoutPadding().encodeToString(raw.getBytes(StandardCharsets.UTF_8));
    }

    private static Cursor decodeCursor(String cursor) {
        if (!StringUtils.hasText(cursor)) {
            return new Cursor(null, null);
        }
        try {
            String raw = new String(Base64.getUrlDecoder().decode(cursor.trim()), StandardCharsets.UTF_8);
            int separator = raw.indexOf('|');
            if (separator <= 0 || separator == raw.length() - 1) {
                throw new IllegalArgumentException("cursor is malformed");
            }
            Instant createdAt = Instant.parse(raw.substring(0, separator));
            String recordId = raw.substring(separator + 1);
            return new Cursor(createdAt, recordId);
        } catch (IllegalArgumentException | DateTimeParseException ex) {
            throw new IllegalArgumentException("cursor is invalid", ex);
        }
    }

    private record Cursor(Instant createdAt, String recordId) {
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/web/CorrelationIdFilter.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/web/CorrelationIdFilter.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.notification.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/web/PlatformHealthController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/web/PlatformHealthController.java`

Full path from application repository root:
`services/notification-service/src/main/java/com/example/ecommerce/notification/web/PlatformHealthController.java`

```java
package com.example.ecommerce.notification.web;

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

---

# 5. Test source files

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java`

Full path from application repository root:
`services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java`

```java
package com.example.ecommerce.notification;

import com.example.ecommerce.notification.domain.NotificationIngestionResult;
import com.example.ecommerce.notification.domain.NotificationPage;
import com.example.ecommerce.notification.service.NotificationService;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class NotificationServiceIntegrationTests {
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
    private NotificationService notificationService;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void confirmedOrderSendsNotificationIsIdempotentAndQueryWorks() throws Exception {
        assertEquals(4, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_contacts", Integer.class));

        String eventJson = eventJson("evt_ntf_1", "orders.order.confirmed.v1",
                "2026-12-15T10:00:00Z", "Order", "ord_ntf_1", "corr_ntf_1", "cust_synthetic_001");
        NotificationIngestionResult first = notificationService.ingest(eventJson);
        assertEquals("SENT", first.status());
        assertNotNull(first.notificationId());
        assertTrue(first.notificationId().startsWith("ntf_"));

        NotificationIngestionResult duplicate = notificationService.ingest(eventJson);
        assertEquals("DUPLICATE_IGNORED", duplicate.status());
        assertEquals(first.notificationId(), duplicate.notificationId());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_ntf_1'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.sent.v1'
                """, Integer.class, first.notificationId()));

        NotificationIngestionResult second = notificationService.ingest(eventJson("evt_ntf_2",
                "payments.payment.failed.v1", "2026-12-15T11:00:00Z", "Payment", "pay_ntf_1",
                "corr_ntf_2", "cust_synthetic_002"));
        assertEquals("SENT", second.status());

        HttpResponse<String> one = get("/v1/notifications/" + first.notificationId());
        assertEquals(200, one.statusCode(), one.body());
        assertEquals("SENT", JsonPath.read(one.body(), "$.status"));
        assertEquals("EMAIL", JsonPath.read(one.body(), "$.channel"));
        assertEquals("ORDER_CONFIRMED", JsonPath.read(one.body(), "$.templateRef"));
        assertEquals("cust_synthetic_001", JsonPath.read(one.body(), "$.targetRef"));
        assertFalse(one.body().contains("example.invalid"));
        assertFalse(one.body().contains("customer-001"));

        HttpResponse<String> sentPage = get("/v1/notifications?status=SENT&limit=1");
        assertEquals(200, sentPage.statusCode(), sentPage.body());
        assertEquals(1, ((List<?>) JsonPath.read(sentPage.body(), "$.notifications")).size());
        String cursor = JsonPath.read(sentPage.body(), "$.nextCursor");
        assertNotNull(cursor);

        HttpResponse<String> sentPageTwo = get("/v1/notifications?status=SENT&limit=1&cursor=" + cursor);
        assertEquals(200, sentPageTwo.statusCode(), sentPageTwo.body());
        assertEquals(1, ((List<?>) JsonPath.read(sentPageTwo.body(), "$.notifications")).size());
        assertNull(JsonPath.read(sentPageTwo.body(), "$.nextCursor"));

        HttpResponse<String> filtered = get(
                "/v1/notifications?from=2026-12-15T00:00:00Z&to=2027-01-01T00:00:00Z&limit=20");
        assertEquals(200, filtered.statusCode(), filtered.body());
        List<String> filteredEventIds = JsonPath.read(filtered.body(), "$.notifications[*].eventId");
        assertTrue(filteredEventIds.contains("evt_ntf_1"));
        assertTrue(filteredEventIds.contains("evt_ntf_2"));

        NotificationPage page = notificationService.search("SENT", null, null, 1, null);
        assertEquals(1, page.attempts().size());
        assertNotNull(page.nextCursor());
    }

    @Test
    void failuresAndUnsupportedEventsAreHandledWithoutLeakingEmail() throws Exception {
        assertEquals("IGNORED_UNSUPPORTED_EVENT", notificationService.ingest(eventJson("evt_ntf_unsupported",
                "catalog.product.created.v1", "2026-12-15T12:00:00Z", "Product", "prd_1",
                "corr_unsupported", "cust_synthetic_001")).status());
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_ntf_unsupported'",
                Integer.class));

        NotificationIngestionResult missing = notificationService.ingest(eventJson("evt_ntf_missing",
                "orders.order.cancelled.v1", "2026-12-15T12:10:00Z", "Order", "ord_missing",
                "corr_missing", "cust_unknown"));
        assertEquals("FAILED", missing.status());
        assertEquals("CONTACT_NOT_FOUND", JsonPath.read(
                get("/v1/notifications/" + missing.notificationId()).body(), "$.failureReason"));

        NotificationIngestionResult disabled = notificationService.ingest(eventJson("evt_ntf_disabled",
                "invoices.invoice.processed.v1", "2026-12-15T12:20:00Z", "Invoice", "inv_disabled",
                "corr_disabled", "cust_synthetic_disabled"));
        assertEquals("FAILED", disabled.status());
        assertEquals("CONTACT_DISABLED", JsonPath.read(
                get("/v1/notifications/" + disabled.notificationId()).body(), "$.failureReason"));

        NotificationIngestionResult bounced = notificationService.ingest(eventJson("evt_ntf_bounce",
                "payments.payment.failed.v1", "2026-12-15T12:30:00Z", "Payment", "pay_bounce",
                "corr_bounce", "cust_synthetic_bounce"));
        assertEquals("FAILED", bounced.status());
        assertEquals("PROVIDER_REJECTED", JsonPath.read(
                get("/v1/notifications/" + bounced.notificationId()).body(), "$.failureReason"));

        for (String notificationId : List.of(missing.notificationId(),
                disabled.notificationId(), bounced.notificationId())) {
            assertEquals(1, jdbcTemplate.queryForObject("""
                    SELECT count(*) FROM outbox
                    WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                    """, Integer.class, notificationId));
            String payload = jdbcTemplate.queryForObject("""
                    SELECT payload::text FROM outbox
                    WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                    """, String.class, notificationId);
            assertFalse(payload.contains("example.invalid"));
            assertFalse(payload.contains("customer-001"));
        }
        String bouncedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                """, String.class, bounced.notificationId());
        assertTrue(bouncedPayload.contains("PROVIDER_REJECTED"));

        NotificationIngestionResult replay = notificationService.ingest(eventJson("evt_ntf_bounce",
                "payments.payment.failed.v1", "2026-12-15T12:30:00Z", "Payment", "pay_bounce",
                "corr_bounce", "cust_synthetic_bounce"));
        assertEquals("DUPLICATE_IGNORED", replay.status());
        assertEquals(bounced.notificationId(), replay.notificationId());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                """, Integer.class, bounced.notificationId()));

        HttpResponse<String> failedOnly = get("/v1/notifications?status=FAILED&limit=20");
        assertEquals(200, failedOnly.statusCode(), failedOnly.body());
        assertEquals(3, ((List<?>) JsonPath.read(failedOnly.body(), "$.notifications")).size());
    }

    @Test
    void validationCursorErrorsNoWriteEndpointAndHealthContractsWork() throws Exception {
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("not-json"));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"","eventType":"orders.order.confirmed.v1","occurredAt":"2026-12-15T10:00:00Z",
                 "aggregateType":"Order","aggregateId":"ord_1","correlationId":"c","payload":{}}
                """));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"evt_no_ref","eventType":"orders.order.confirmed.v1",
                 "occurredAt":"2026-12-15T10:00:00Z","aggregateType":"Order","aggregateId":"ord_1",
                 "correlationId":"c","payload":{}}
                """));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"evt_bad_time","eventType":"orders.order.confirmed.v1",
                 "occurredAt":"not-a-time","aggregateType":"Order","aggregateId":"ord_1",
                 "correlationId":"c","payload":{"customerRef":"cust_synthetic_001"}}
                """));

        HttpResponse<String> badStatus = get("/v1/notifications?status=UNKNOWN");
        assertEquals(400, badStatus.statusCode(), badStatus.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badStatus.body(), "$.code"));
        HttpResponse<String> badCursor = get("/v1/notifications?cursor=bm90LWEtY3Vyc29y");
        assertEquals(400, badCursor.statusCode(), badCursor.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badCursor.body(), "$.code"));
        HttpResponse<String> badLimit = get("/v1/notifications?limit=0");
        assertEquals(400, badLimit.statusCode(), badLimit.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badLimit.body(), "$.code"));

        HttpResponse<String> missing = get("/v1/notifications/ntf_missing");
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("NOTIFICATION_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postAttempt = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write\"}"))
                .build());
        assertEquals(405, postAttempt.statusCode(), postAttempt.body());
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_http_write'",
                Integer.class));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("notification-service"));
    }

    private static String eventJson(
            String eventId, String eventType, String occurredAt, String aggregateType,
            String aggregateId, String correlationId, String customerRef) {
        return """
                {
                  "eventId": "%s",
                  "eventType": "%s",
                  "eventVersion": 1,
                  "occurredAt": "%s",
                  "producer": "order-service",
                  "aggregateType": "%s",
                  "aggregateId": "%s",
                  "correlationId": "%s",
                  "causationId": null,
                  "traceparent": null,
                  "schemaSubject": "ecom.orders.v1-%s-value",
                  "payload": {"customerRef": "%s", "proof": "value-1"}
                }
                """.formatted(eventId, eventType, occurredAt, aggregateType, aggregateId,
                correlationId, eventType, customerRef);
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
}
```

## File: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationStatusTest.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationStatusTest.java`

Full path from application repository root:
`services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationStatusTest.java`

```java
package com.example.ecommerce.notification;

import com.example.ecommerce.notification.domain.NotificationStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class NotificationStatusTest {
    @Test
    void statusSuccessFlagIsExplicit() {
        assertTrue(NotificationStatus.SENT.isSuccessful());
        assertFalse(NotificationStatus.FAILED.isSuccessful());
    }
}
```

---

# 6. Wrapper files and generated lock files

Copy wrapper files from an existing verified service:

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"

mkdir -p "$APP_ROOT/services/notification-service/gradle/wrapper"
cp "$APP_ROOT/services/audit-service/gradlew" "$APP_ROOT/services/notification-service/gradlew"
cp "$APP_ROOT/services/audit-service/gradlew.bat" "$APP_ROOT/services/notification-service/gradlew.bat"
cp "$APP_ROOT/services/audit-service/gradle/wrapper/gradle-wrapper.jar" \
   "$APP_ROOT/services/notification-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/notification-service/gradlew"
```

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

Generate and commit lock files by running the first build with `--write-locks`:

```text
services/notification-service/gradle.lockfile
services/notification-service/settings-gradle.lockfile
```

---

# 7. Pre-build sanity checks

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/notification-service/settings.gradle"
test -s "$APP_ROOT/services/notification-service/build.gradle"
test -s "$APP_ROOT/services/notification-service/src/main/resources/db/migration/V1__create_notifications_schema.sql"
test -s "$APP_ROOT/services/notification-service/src/main/resources/db/migration/V2__seed_synthetic_contacts.sql"
test -s "$APP_ROOT/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/notification-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/notification-service/settings.gradle"
grep -q "spring-boot-starter-flyway" "$APP_ROOT/gradle/libs.versions.toml"
```

All `settings.gradle` files must be non-empty. Do not create tests under `src/main/test`.

---

# 8. Complete validation commands

Set Temurin 21 and run from the notification-service directory:

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/notification-service"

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

NotificationServiceIntegrationTests > failuresAndUnsupportedEventsAreHandledWithoutLeakingEmail() PASSED
NotificationServiceIntegrationTests > confirmedOrderSendsNotificationIsIdempotentAndQueryWorks() PASSED
NotificationServiceIntegrationTests > validationCursorErrorsNoWriteEndpointAndHealthContractsWork() PASSED
NotificationStatusTest > statusSuccessFlagIsExplicit() PASSED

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

Expected: all seven services build and test successfully.

## Manual local run and smoke test

Start PostgreSQL 18.7 for notifications:

```bash
docker run --rm -d --name ecom-notification-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=notifications -e POSTGRES_USER=notifications -e POSTGRES_PASSWORD=notifications \
  postgres:18.7
```

Run service (terminal 1):

```bash
cd "$APP_ROOT/services/notification-service"
DB_URL=jdbc:postgresql://localhost:5432/notifications \
DB_USERNAME=notifications \
DB_PASSWORD=notifications \
./gradlew --no-daemon bootRun
```

Read API smoke (no write API by design; ingestion happens through internal consumer boundary, tested
in integration tests):

```bash
curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready
curl -i 'http://localhost:8080/v1/notifications?limit=20'
curl -i 'http://localhost:8080/v1/notifications?status=SENT&limit=20'
```

Verify synthetic contacts and attempts/outbox:

```bash
docker exec -i ecom-notification-postgres psql -U notifications -d notifications -c \
  "select customer_ref, email, enabled from notification_contacts order by customer_ref;"
docker exec -i ecom-notification-postgres psql -U notifications -d notifications -c \
  "select event_type, aggregate_id, status, failure_reason from notification_attempts order by created_at desc;"
docker exec -i ecom-notification-postgres psql -U notifications -d notifications -c \
  "select event_type, aggregate_id, payload::text from outbox order by created_at desc;"
```

Cleanup:

```bash
docker rm -f ecom-notification-postgres
```

## Optional Docker build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/notification-service/Dockerfile -t ecom-notification-service:dev .
```

Temurin image tags are not yet digest-pinned; verify and record digests before treating Docker build
as course evidence.

---

# 9. Reusable pattern for the remaining services

Status after this reference:

| Service | Store / migration | Package root | Key events / scope |
|---|---|---|---|
| `catalog-service` | DynamoDB table `ecom-catalog-<env>`; IaC + data scripts, **no Flyway** | `com.example.ecommerce.catalog` | Bootstrap skeleton done; next slice Product API, conditional SKU uniqueness, outbox, `catalog.product.created/updated/archived.v1` |
| `order-service` | PostgreSQL `orders`, Flyway | `com.example.ecommerce.order` | First slice reference done: create/get/cancel order + outbox |
| `inventory-service` | PostgreSQL `inventory`, Flyway | `com.example.ecommerce.inventory` | First slice reference done: stock, HELD reservations, commit/release, adjustments, outbox, concurrency proof |
| `payment-service` | PostgreSQL `payments`, Flyway | `com.example.ecommerce.payment` | First slice reference done: synthetic provider ACL, authorize/capture/refund, webhook verify/dedup, outbox |
| `invoice-service` | PostgreSQL `invoices` + S3-compatible object storage, Flyway | `com.example.ecommerce.invoice` | First slice reference done: presigned upload, complete validation/quarantine, documents metadata, download URL, outbox |
| `audit-service` | PostgreSQL `audit` monthly partitions, Flyway | `com.example.ecommerce.audit` | First slice reference done: append-only partitioned audit records, idempotent ingestion boundary, read API filters/cursor, no write endpoint |
| `notification-service` | PostgreSQL `notifications`, Flyway | `com.example.ecommerce.notification` | **This reference:** synthetic contacts, attempt/outbox, deterministic delivery, sent/failed events, read API filters/cursor, no write endpoint |
| `analytics-service` | PostgreSQL read models, Flyway | `com.example.ecommerce.analytics` | **NEXT PENDING:** read-only query API; Flink owns projections; no direct consumer in Flink profile |

## Suggested next order

1. **`analytics-service`** (next service, reference not created yet): PostgreSQL read-model schema
   written by Flink (seed or explicit test ingest helper for read API), read-only query endpoints
   `/v1/analytics/sales-summary`, `/v1/analytics/order-rate`, `/v1/analytics/failures`; Flink job
   implementation and Kafka consumption explicitly deferred or bounded; no write API.
2. `catalog-service` product API slice with DynamoDB access-pattern tests and outbox.
3. Security slice (OAuth2 resource server/JWT/scopes/object-level authorization) across services and
   outbox Kafka relay/schema compatibility with Kafka 4.4.0 / Spring Kafka 4.2.0 / Confluent 8.4.1.
