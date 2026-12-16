# inventory-service — First Bounded Slice Full Reference

> **Reference order:** 03 of 08 (first-slice service references)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Service:** `inventory-service`
> **Slice:** First slice — stock items, HELD reservations, commit/release, adjustments, outbox
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
> **Predecessor:** `02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Successor:** `04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** Complete first bounded slice for Inventory: PostgreSQL/Flyway stock_items + reservations + reservation_lines + stock_adjustments + outbox, row-locked concurrency/oversell prevention, reservation lifecycle commit/release idempotency, admin adjustments, Problem Details, health endpoints, real PostgreSQL 18.7 Testcontainers tests and validation commands.
> **File status marking used by this reference:** All `services/inventory-service/` files are NEW for this slice. `gradle/libs.versions.toml` is REFERENCE CHECK (uses entries added by order-service reference). Wrapper scripts/jar are COPIED; wrapper properties NEW; lock files GENERATED.
> **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 03)

**Analogy in plain words:** The warehouse keeps one stock card per SKU. Reserving stock puts a temporary HELD sticker on items; commit makes it permanent; release puts items back. A receipt number stops retries from reserving twice.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Stock card per SKU | **stock_items table + atomic SQL updates** | Track on-hand/reserved/available with version and DB constraints. | Overselling or negative stock. |
| Temporary HELD sticker | **reservation HELD with expires_at** | Reserve now, commit/release later; expiry stored for future worker. | Unclear stock ownership; stuck holds. |
| Concurrent counter lock | **transaction + row locks/optimistic checks** | Two customers cannot both take the last unit. | Race conditions oversell stock. |
| Receipt number for reserve/release/commit | **Idempotency-Key + operation records** | Retries return same reservation and do not double-adjust. | Duplicate reservations or double releases. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply inventory files/migration and verify catalog has testcontainers-postgresql. | Creates stock/reservation tables and service API. | Build passes; Flyway creates tables. |
| 2 | Run InventoryServiceIntegrationTests using real postgres:18.7. | Proves adjust/reserve/commit/release lifecycle, idempotency and no-oversell concurrency. | 5 inventory tests PASSED including concurrentReservationsDoNotOversell. |
| 3 | Exercise manual smoke flow: adjust, reserve, commit/release. | Confirms HTTP responses and stock math outside JUnit. | availableQuantity changes correctly; duplicate key same response. |
| 4 | Run root build/test. | Ensures shared conventions remain green. | All services succeed. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/inventory-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. POST adjustment creates/updates stock item"]:::step
    S2["2. POST reservation with Idempotency-Key holds stock"]:::data
    S3["3. Commit/release with state transition checks"]:::security
    S4["4. Concurrent tests prove no oversell"]:::verify
    S5["5. Inspect stock levels and outbox rows"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## File status and purpose index (complete mapping)

Status legend: `NEW` created by this reference; `UPDATED` existing file modified by this reference; `COPIED` binary/script copied; `GENERATED` produced by Gradle; `REFERENCE CHECK` unchanged.

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/inventory-service/settings.gradle` | NEW | Independent service Gradle settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 wrapper distribution URL and SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/Dockerfile` | NEW | Multi-stage root-context container build; runs the Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/README.md` | NEW | Repository/service README documenting rules, topology, commands and usage. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml` | NEW | Base datasource/Flyway/Actuator/health configuration with environment-variable overrides. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/db/migration/V1__create_inventory_schema.sql` | NEW | Flyway migration creating/updating schema, constraints, indexes and (where needed) synthetic seed data. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/InventoryServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/AdjustStockRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/CreateReservationRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java` | NEW | REST controller exposing stock GET, reservation create/commit/release and adjustments endpoints. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper with stable error codes, validation errors and correlation ID. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationLineResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/StockLevelResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/IdempotencyConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InsufficientStockException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/Reservation.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationLine.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationNotFoundException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStateConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStatus.java` | NEW | Domain lifecycle status enum with transition/validation helpers. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockAdjustment.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItem.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItemNotFoundException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryEventFactory.java` | NEW | Builds inventory.stock.reserved/released/adjusted outbox envelopes and payloads. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEvent.java` | NEW | Transactional outbox event record persisted atomically with the aggregate change. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java` | NEW | Persistence port for the bounded context aggregate/queries. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java` | NEW | JDBC repository for stock_items, reservations, reservation_lines, stock_adjustments and outbox. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java` | NEW | Inventory use cases: adjust/reserve/commit/release, sorted row locks, idempotency, state rules and outbox events. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/CorrelationIdFilter.java` | NEW | Filter propagating/validating X-Correlation-Id via MDC and response header. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/PlatformHealthController.java` | NEW | Health controller for live and ready probes. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 Testcontainers for stock lifecycle, failures, idempotency, outbox and concurrent oversell prevention. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationStatusTest.java` | NEW | Unit test for reservation lifecycle transitions. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradlew` | COPIED | Gradle wrapper Unix script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar (binary, not pasted in markdown). |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle.lockfile` | GENERATED | Gradle dependency lock file produced by `--write-locks` and committed. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/settings-gradle.lockfile` | GENERATED | Gradle settings/buildscript lock file produced by `--write-locks` and committed. |

All service files in this first-slice reference are `NEW`; this reference is immutable once applied/validated. Any future change must be a new numbered reference `.md`.



This document is the complete implementation reference for the next approved service after
`order-service`: **`inventory-service`**.

It follows the accepted architecture decisions:

- ADR-0001: Inventory is the next service in the first vertical slice after catalogue and ordering.
- ADR-0002: `inventory-service` owns PostgreSQL database `inventory`; Flyway owns schema migrations.
- ADR-0004: transactional outbox rows are written in the same database transaction as stock changes.
- API inventory: stock levels, reservation creation, commit/release, admin adjustments,
  `Idempotency-Key` on unsafe commands, RFC 9457 Problem Details, correlation ID propagation,
  UTC timestamps, synthetic data only.
- ADR-0014: independent service Gradle build using shared `build-logic/` and
  `gradle/libs.versions.toml`.

The complete code was validated in a temporary copy of the repository containing
`catalog-service`, `order-service` and the new `inventory-service`:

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
BUILD SUCCESSFUL in 12s
14 actionable tasks: 14 executed

InventoryServiceIntegrationTests > validationUnknownStockInsufficientStockAndHealthContractsWork() PASSED
InventoryServiceIntegrationTests > concurrentReservationsDoNotOversell() PASSED
InventoryServiceIntegrationTests > releaseRestoresAvailabilityAndIsIdempotent() PASSED
InventoryServiceIntegrationTests > adjustmentReservationCommitLifecycleAndIdempotencyWork() PASSED
ReservationStatusTest > lifecycleAllowsOnlyHeldToTerminalTransition() PASSED
```

Also validated at repository root for all three services:

```text
./scripts/verify-wrappers.sh   -> OK for catalog-service, order-service, inventory-service
./scripts/build-all.sh         -> BUILD SUCCESSFUL for all three services
```

## Important implementation notes (validated)

1. **No new shared version catalog entries are needed** if the `order-service` reference was applied.
   Inventory uses the same PostgreSQL JDBC, Flyway starter, Validation, JDBC and Testcontainers
   aliases. The complete catalog is shown below as a reference check.
2. **Flyway requires `spring-boot-starter-flyway` in Spring Boot 4.2.0.** Just adding
   `flyway-core` and `flyway-database-postgresql` does not run migrations automatically.
3. **Concurrency safety:** reservation locks `stock_items` rows with `SELECT ... FOR UPDATE` in
   sorted SKU order, rejects insufficient available stock with `409 INSUFFICIENT_STOCK`, and the
   database CHECK constraint enforces `reserved_quantity <= on_hand_quantity`. The concurrent test
   proves two simultaneous reservations for the last unit produce exactly one `201` and one `409`.
4. **Commit/release state rules:** `HELD → COMMITTED` and `HELD → RELEASED` only. Repeat commit or
   release is idempotent; release after commit returns `409 RESERVATION_STATE_CONFLICT`.
   Commit reduces both `on_hand_quantity` and `reserved_quantity`; release reduces only
   `reserved_quantity`. No commit event exists in the v1 event catalogue; release writes
   `inventory.stock.released.v1`.
5. **Idempotency:** reservations are unique by `(order_id, idempotency_key)` plus request hash;
   adjustments are unique by `idempotency_key` plus request hash. Reusing a key with a different
   payload returns `409 IDEMPOTENCY_KEY_REUSED`.
6. **Reservation TTL** is stored as `expires_at` (default `PT15M` via
   `ecommerce.inventory.reservation-ttl`). The background expiry job is deliberately deferred to a
   later slice; do not claim automatic expiry yet.
7. **Use `./gradlew bootRun`, not `./gradlew run`.** Testcontainers tests require Docker running.
8. **`-Xlint:all -Werror` is active:** custom exceptions include `serialVersionUID = 1L`.

## Scope of this first inventory slice

Implemented:

- `GET /v1/inventory/{sku}` — returns `sku`, `onHandQuantity`, `reservedQuantity`,
  `availableQuantity`, `updatedAt`, `version`; 404 if missing.
- `POST /v1/inventory/reservations` — creates a `HELD` reservation with `Idempotency-Key`,
  `orderId`, lines of `{sku, quantity}`; server calculates no total (inventory has no prices);
  writes one `inventory.stock.reserved.v1` outbox row per reservation line.
- `POST /v1/inventory/reservations/{reservationId}/commit` — `HELD → COMMITTED`, requires
  `Idempotency-Key`; idempotent on COMMITTED; conflict on RELEASED.
- `DELETE /v1/inventory/reservations/{reservationId}?reason=...` — `HELD → RELEASED`, requires
  `Idempotency-Key`; idempotent on RELEASED; writes one `inventory.stock.released.v1` outbox row
  per reservation line with reason.
- `POST /v1/inventory/adjustments` — admin adjustment `{sku, delta, reason, actorRef}` with
  `Idempotency-Key`; creates stock item on positive delta if absent; rejects negative adjustment
  that would make `on_hand < reserved`; writes `inventory.stock.adjusted.v1` outbox row.
- PostgreSQL schema: `stock_items`, `reservations`, `reservation_lines`, `stock_adjustments`,
  `outbox`, constraints and indexes.
- RFC 9457 Problem Details with stable codes and correlation ID; `/health/live`, DB-backed
  `/health/ready`, `/actuator/info`.
- Integration tests using real `postgres:18.7` Testcontainer, Flyway V1 migration, real HTTP and
  real outbox rows, including a concurrency/oversell test.
- Dockerfile, service README, wrapper checksum and root build scripts compatibility.

Deliberately deferred to later bounded slices (do not pretend these exist yet):

- OAuth2 resource-server/JWT security, scopes and object-level authorization.
- Automatic reservation expiry scheduler/worker (TTL is stored as `expires_at`).
- Outbox Kafka relay to `ecom.inventory.v1`.
- Order-service checkout orchestration and saga compensation calls.
- Pagination/list endpoints, inventory history, cloud deployment and Docker image digest pinning.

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
    └── inventory-service/
        ├── Dockerfile
        ├── README.md
        ├── build.gradle
        ├── gradle/
        │   └── wrapper/
        │       ├── gradle-wrapper.jar             # copy from order/catalog-service
        │       └── gradle-wrapper.properties
        ├── gradlew                                # copy from order/catalog-service
        ├── gradlew.bat                            # copy from order/catalog-service
        ├── settings.gradle
        ├── src/
        │   ├── main/
        │   │   ├── java/com/example/ecommerce/inventory/
        │   │   │   ├── InventoryServiceApplication.java
        │   │   │   ├── api/
        │   │   │   │   ├── AdjustStockRequest.java
        │   │   │   │   ├── CreateReservationRequest.java
        │   │   │   │   ├── InventoryController.java
        │   │   │   │   ├── ProblemDetailsExceptionHandler.java
        │   │   │   │   ├── ReservationLineResponse.java
        │   │   │   │   ├── ReservationResponse.java
        │   │   │   │   └── StockLevelResponse.java
        │   │   │   ├── config/
        │   │   │   │   └── ClockConfig.java
        │   │   │   ├── domain/
        │   │   │   │   ├── IdempotencyConflictException.java
        │   │   │   │   ├── InsufficientStockException.java
        │   │   │   │   ├── Reservation.java
        │   │   │   │   ├── ReservationLine.java
        │   │   │   │   ├── ReservationNotFoundException.java
        │   │   │   │   ├── ReservationStateConflictException.java
        │   │   │   │   ├── ReservationStatus.java
        │   │   │   │   ├── StockAdjustment.java
        │   │   │   │   ├── StockItem.java
        │   │   │   │   └── StockItemNotFoundException.java
        │   │   │   ├── outbox/
        │   │   │   │   ├── InventoryEventFactory.java
        │   │   │   │   └── OutboxEvent.java
        │   │   │   ├── repository/
        │   │   │   │   ├── InventoryRepository.java
        │   │   │   │   └── JdbcInventoryRepository.java
        │   │   │   ├── service/
        │   │   │   │   └── InventoryService.java
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java
        │   │   │       └── PlatformHealthController.java
        │   │   └── resources/
        │   │       ├── application-local.yml
        │   │       ├── application.yml
        │   │       └── db/migration/V1__create_inventory_schema.sql
        │   └── test/
        │       └── java/com/example/ecommerce/inventory/
        │           ├── InventoryServiceIntegrationTests.java
        │           └── ReservationStatusTest.java
        ├── gradle.lockfile                       # generated by --write-locks
        └── settings-gradle.lockfile              # generated by --write-locks
```

---

# 1. Verify the shared version catalog

Full path:
`$APP_ROOT/gradle/libs.versions.toml`

If `order-service` was applied, this should already match. If not, replace with this complete
content (no inventory-specific dependencies beyond these are required):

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
`build-logic/`, `config/checkstyle/checkstyle.xml` and the service `gradlew` wrapper scripts do
**not** need code changes; copy the wrapper files from `order-service` or `catalog-service`.

---

# 2. inventory-service build and runtime files

## File: `services/inventory-service/settings.gradle`

Full path:
`$APP_ROOT/services/inventory-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'inventory-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

## File: `services/inventory-service/build.gradle`

Full path:
`$APP_ROOT/services/inventory-service/build.gradle`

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
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

## File: `services/inventory-service/gradle/wrapper/gradle-wrapper.properties`

Full path:
`$APP_ROOT/services/inventory-service/gradle/wrapper/gradle-wrapper.properties`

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

## File: `services/inventory-service/Dockerfile`

Full path:
`$APP_ROOT/services/inventory-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/inventory-service/Dockerfile -t ecom-inventory-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/inventory-service services/inventory-service
RUN chmod +x services/inventory-service/gradlew \
    && cd services/inventory-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/inventory-service/build/libs/inventory-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

## File: `services/inventory-service/README.md`

Full path:
`$APP_ROOT/services/inventory-service/README.md`

```markdown
# inventory-service — Inventory bounded context

First bounded implementation slice for Inventory:

- `GET /v1/inventory/{sku}` — stock levels (`onHand`, `reserved`, `available`)
- `POST /v1/inventory/reservations` — create HELD reservation with `Idempotency-Key`
- `POST /v1/inventory/reservations/{reservationId}/commit` — HELD → COMMITTED
- `DELETE /v1/inventory/reservations/{reservationId}?reason=...` — HELD → RELEASED, idempotent
- `POST /v1/inventory/adjustments` — admin stock adjustment with `Idempotency-Key`
- PostgreSQL persistence via Flyway, transactional outbox rows for reserved/released/adjusted events
- RFC 9457 Problem Details with correlation ID, `/health/live`, DB-backed `/health/ready`

Out of scope for this slice: OAuth2/JWT security, automatic reservation expiry scheduler, outbox
Kafka relay, synchronous order-service callers, list/pagination, Docker image digest pinning and
cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-inventory-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=inventory \
  -e POSTGRES_USER=inventory \
  -e POSTGRES_PASSWORD=inventory \
  postgres:18.7
```

Start PostgreSQL 18.7, then:

```bash
cd services/inventory-service
DB_URL=jdbc:postgresql://localhost:5432/inventory \
DB_USERNAME=inventory \
DB_PASSWORD=inventory \
./gradlew --no-daemon bootRun
```

Add stock first:

```bash
curl -i -X POST http://localhost:8080/v1/inventory/adjustments \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-adjust-001' \
  -H 'X-Correlation-Id: local-inventory-1' \
  -d '{"sku":"SKU-001","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}'

curl -i -X POST http://localhost:8080/v1/inventory/reservations \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-res-001' \
  -H 'X-Correlation-Id: local-inventory-2' \
  -d '{"orderId":"ord_demo_001","lines":[{"sku":"SKU-001","quantity":2}]}'
```
```

## File: `services/inventory-service/src/main/resources/application.yml`

Full path:
`$APP_ROOT/services/inventory-service/src/main/resources/application.yml`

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
  inventory:
    reservation-ttl: PT15M
```

## File: `services/inventory-service/src/main/resources/application-local.yml`

Full path:
`$APP_ROOT/services/inventory-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

## File: `services/inventory-service/src/main/resources/db/migration/V1__create_inventory_schema.sql`

Full path:
`$APP_ROOT/services/inventory-service/src/main/resources/db/migration/V1__create_inventory_schema.sql`

```sql
CREATE TABLE stock_items (
    sku VARCHAR(128) PRIMARY KEY,
    on_hand_quantity INTEGER NOT NULL CHECK (on_hand_quantity >= 0),
    reserved_quantity INTEGER NOT NULL DEFAULT 0 CHECK (reserved_quantity >= 0),
    version BIGINT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_stock_reserved_le_on_hand CHECK (reserved_quantity <= on_hand_quantity)
);

CREATE TABLE reservations (
    id VARCHAR(64) PRIMARY KEY,
    order_id VARCHAR(128) NOT NULL,
    status VARCHAR(32) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT uq_reservations_order_idem UNIQUE (order_id, idempotency_key),
    CONSTRAINT ck_reservations_status CHECK (status IN ('HELD', 'COMMITTED', 'RELEASED'))
);

CREATE TABLE reservation_lines (
    id BIGSERIAL PRIMARY KEY,
    reservation_id VARCHAR(64) NOT NULL REFERENCES reservations (id) ON DELETE CASCADE,
    sku VARCHAR(128) NOT NULL REFERENCES stock_items (sku),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    created_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT uq_reservation_lines_res_sku UNIQUE (reservation_id, sku)
);

CREATE INDEX idx_reservation_lines_reservation_id ON reservation_lines (reservation_id);
CREATE INDEX idx_reservations_status_expires ON reservations (status, expires_at);
CREATE INDEX idx_reservations_order_id ON reservations (order_id);

CREATE TABLE stock_adjustments (
    id UUID PRIMARY KEY,
    sku VARCHAR(128) NOT NULL REFERENCES stock_items (sku),
    delta INTEGER NOT NULL CHECK (delta <> 0),
    reason VARCHAR(64) NOT NULL,
    actor_ref VARCHAR(128) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL UNIQUE,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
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

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/InventoryServiceApplication.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/InventoryServiceApplication.java`

```java
package com.example.ecommerce.inventory;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class InventoryServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(InventoryServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/AdjustStockRequest.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/AdjustStockRequest.java`

```java
package com.example.ecommerce.inventory.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record AdjustStockRequest(
        @NotBlank @Size(max = 128) String sku,
        @NotNull @Min(-1_000_000) @Max(1_000_000) Integer delta,
        @NotBlank @Size(max = 64) String reason,
        @NotBlank @Size(max = 128) String actorRef) {
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/CreateReservationRequest.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/CreateReservationRequest.java`

```java
package com.example.ecommerce.inventory.api;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.util.List;

public record CreateReservationRequest(
        @NotBlank @Size(max = 128) String orderId,
        @NotEmpty @Size(max = 100) List<@Valid ReservationLineRequest> lines) {

    public record ReservationLineRequest(
            @NotBlank @Size(max = 128) String sku,
            @NotNull @Min(1) @Max(100_000) Integer quantity) {
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.service.InventoryService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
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
            @Valid @RequestBody AdjustStockRequest request) {
        StockItem item = inventoryService.adjust(idempotencyKey, request);
        return StockLevelResponse.from(item);
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.IdempotencyConflictException;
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

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationLineResponse.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationLineResponse.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.ReservationLine;

public record ReservationLineResponse(String sku, int quantity) {
    public static ReservationLineResponse from(ReservationLine line) {
        return new ReservationLineResponse(line.sku(), line.quantity());
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationResponse.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationResponse.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.Reservation;

import java.time.Instant;
import java.util.List;

public record ReservationResponse(
        String reservationId,
        String orderId,
        String status,
        Instant expiresAt,
        Instant createdAt,
        Instant updatedAt,
        long version,
        List<ReservationLineResponse> lines) {

    public static ReservationResponse from(Reservation reservation) {
        return new ReservationResponse(
                reservation.id(),
                reservation.orderId(),
                reservation.status().name(),
                reservation.expiresAt(),
                reservation.createdAt(),
                reservation.updatedAt(),
                reservation.version(),
                reservation.lines().stream().map(ReservationLineResponse::from).toList());
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/StockLevelResponse.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/StockLevelResponse.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.StockItem;

import java.time.Instant;

public record StockLevelResponse(
        String sku,
        int onHandQuantity,
        int reservedQuantity,
        int availableQuantity,
        Instant updatedAt,
        long version) {

    public static StockLevelResponse from(StockItem item) {
        return new StockLevelResponse(
                item.sku(),
                item.onHandQuantity(),
                item.reservedQuantity(),
                item.availableQuantity(),
                item.updatedAt(),
                item.version());
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ClockConfig.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ClockConfig.java`

```java
package com.example.ecommerce.inventory.config;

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

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/IdempotencyConflictException.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/IdempotencyConflictException.java`

```java
package com.example.ecommerce.inventory.domain;

public class IdempotencyConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public IdempotencyConflictException(String message) {
        super(message);
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InsufficientStockException.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InsufficientStockException.java`

```java
package com.example.ecommerce.inventory.domain;

public class InsufficientStockException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InsufficientStockException(String sku, int requested, int available) {
        super("Insufficient stock for SKU " + sku + ": requested " + requested + ", available " + available);
    }

    public InsufficientStockException(String sku, int requested, int available, Throwable cause) {
        super("Insufficient stock for SKU " + sku + ": requested " + requested + ", available " + available, cause);
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/Reservation.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/Reservation.java`

```java
package com.example.ecommerce.inventory.domain;

import java.time.Instant;
import java.util.List;

public record Reservation(
        String id,
        String orderId,
        ReservationStatus status,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        Instant expiresAt,
        Instant createdAt,
        Instant updatedAt,
        long version,
        List<ReservationLine> lines) {

    public Reservation {
        lines = List.copyOf(lines);
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationLine.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationLine.java`

```java
package com.example.ecommerce.inventory.domain;

public record ReservationLine(String sku, int quantity) {
    public ReservationLine {
        if (sku == null || sku.isBlank()) {
            throw new IllegalArgumentException("SKU must not be blank");
        }
        if (quantity < 1) {
            throw new IllegalArgumentException("Quantity must be at least 1");
        }
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationNotFoundException.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationNotFoundException.java`

```java
package com.example.ecommerce.inventory.domain;

public class ReservationNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ReservationNotFoundException(String reservationId) {
        super("Reservation not found: " + reservationId);
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStateConflictException.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStateConflictException.java`

```java
package com.example.ecommerce.inventory.domain;

public class ReservationStateConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ReservationStateConflictException(String message) {
        super(message);
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStatus.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStatus.java`

```java
package com.example.ecommerce.inventory.domain;

public enum ReservationStatus {
    HELD,
    COMMITTED,
    RELEASED;

    public boolean canCommit() {
        return this == HELD;
    }

    public boolean canRelease() {
        return this == HELD;
    }

    public boolean isTerminal() {
        return this == COMMITTED || this == RELEASED;
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockAdjustment.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockAdjustment.java`

```java
package com.example.ecommerce.inventory.domain;

import java.time.Instant;
import java.util.UUID;

public record StockAdjustment(
        UUID id,
        String sku,
        int delta,
        String reason,
        String actorRef,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        Instant createdAt) {
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItem.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItem.java`

```java
package com.example.ecommerce.inventory.domain;

import java.time.Instant;

public record StockItem(
        String sku,
        int onHandQuantity,
        int reservedQuantity,
        long version,
        Instant updatedAt) {

    public int availableQuantity() {
        return onHandQuantity - reservedQuantity;
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItemNotFoundException.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItemNotFoundException.java`

```java
package com.example.ecommerce.inventory.domain;

public class StockItemNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public StockItemNotFoundException(String sku) {
        super("Stock item not found: " + sku);
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryEventFactory.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryEventFactory.java`

```java
package com.example.ecommerce.inventory.outbox;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.StockItem;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Component
public class InventoryEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public InventoryEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public List<OutboxEvent> stockReserved(Reservation reservation) {
        List<OutboxEvent> events = new ArrayList<>();
        for (ReservationLine line : reservation.lines()) {
            Map<String, Object> payload = new LinkedHashMap<>();
            payload.put("reservationId", reservation.id());
            payload.put("orderId", reservation.orderId());
            payload.put("sku", line.sku());
            payload.put("quantity", line.quantity());
            payload.put("status", reservation.status().name());
            events.add(build(reservation.id(), reservation.correlationId(),
                    "inventory.stock.reserved.v1",
                    "ecom.inventory.v1-inventory.stock.reserved.v1-value", payload));
        }
        return events;
    }

    public List<OutboxEvent> stockReleased(Reservation reservation, String reason) {
        List<OutboxEvent> events = new ArrayList<>();
        for (ReservationLine line : reservation.lines()) {
            Map<String, Object> payload = new LinkedHashMap<>();
            payload.put("reservationId", reservation.id());
            payload.put("orderId", reservation.orderId());
            payload.put("sku", line.sku());
            payload.put("quantity", line.quantity());
            payload.put("reason", reason);
            events.add(build(reservation.id(), reservation.correlationId(),
                    "inventory.stock.released.v1",
                    "ecom.inventory.v1-inventory.stock.released.v1-value", payload));
        }
        return events;
    }

    public OutboxEvent stockAdjusted(
            StockItem stockItem, int delta, String reason, String actorRef, String correlationId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("sku", stockItem.sku());
        payload.put("delta", delta);
        payload.put("reason", reason);
        payload.put("actorRef", actorRef);
        payload.put("onHandQuantity", stockItem.onHandQuantity());
        payload.put("reservedQuantity", stockItem.reservedQuantity());
        payload.put("availableQuantity", stockItem.availableQuantity());
        return build(stockItem.sku(), correlationId,
                "inventory.stock.adjusted.v1",
                "ecom.inventory.v1-inventory.stock.adjusted.v1-value", payload);
    }

    private OutboxEvent build(
            String aggregateId, String correlationId, String eventType, String schemaSubject,
            Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "inventory-service");
        envelope.put("aggregateType", "Inventory");
        envelope.put("aggregateId", aggregateId);
        envelope.put("correlationId", correlationId);
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", correlationId);
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, aggregateId,
                    payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEvent.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEvent.java`

```java
package com.example.ecommerce.inventory.outbox;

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

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java`

```java
package com.example.ecommerce.inventory.repository;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.outbox.OutboxEvent;

import java.util.List;
import java.util.Optional;

public interface InventoryRepository {
    Optional<StockItem> findStockItem(String sku);

    Optional<StockItem> findStockItemForUpdate(String sku);

    void insertStockItem(StockItem item);

    void updateStockItem(StockItem updated, long expectedVersion);

    Optional<Reservation> findReservationByIdempotencyKey(String orderId, String idempotencyKey);

    Optional<Reservation> findReservationForUpdate(String reservationId);

    void insertReservation(Reservation reservation, List<OutboxEvent> events);

    void updateReservation(Reservation reservation, List<OutboxEvent> events);

    Optional<StockAdjustment> findAdjustmentByIdempotencyKey(String idempotencyKey);

    void insertAdjustment(StockAdjustment adjustment, OutboxEvent event);
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java`

```java
package com.example.ecommerce.inventory.repository;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.ReservationStatus;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Repository
public class JdbcInventoryRepository implements InventoryRepository {
    private final JdbcTemplate jdbcTemplate;

    public JdbcInventoryRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<StockItem> findStockItem(String sku) {
        return queryStockItem("SELECT sku, on_hand_quantity, reserved_quantity, version, updated_at"
                + " FROM stock_items WHERE sku = ?", sku);
    }

    @Override
    public Optional<StockItem> findStockItemForUpdate(String sku) {
        return queryStockItem("SELECT sku, on_hand_quantity, reserved_quantity, version, updated_at"
                + " FROM stock_items WHERE sku = ? FOR UPDATE", sku);
    }

    @Override
    public void insertStockItem(StockItem item) {
        jdbcTemplate.update("""
                        INSERT INTO stock_items (
                            sku, on_hand_quantity, reserved_quantity, version, updated_at
                        ) VALUES (?, ?, ?, ?, ?)
                        """,
                item.sku(), item.onHandQuantity(), item.reservedQuantity(), item.version(),
                toOffsetDateTime(item.updatedAt()));
    }

    @Override
    public void updateStockItem(StockItem updated, long expectedVersion) {
        int rows = jdbcTemplate.update("""
                        UPDATE stock_items
                        SET on_hand_quantity = ?, reserved_quantity = ?, version = ?, updated_at = ?
                        WHERE sku = ? AND version = ?
                        """,
                updated.onHandQuantity(), updated.reservedQuantity(), updated.version(),
                toOffsetDateTime(updated.updatedAt()), updated.sku(), expectedVersion);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for stock item " + updated.sku());
        }
    }

    @Override
    public Optional<Reservation> findReservationByIdempotencyKey(String orderId, String idempotencyKey) {
        return queryReservation("""
                SELECT id, order_id, status, idempotency_key, request_hash, correlation_id,
                       expires_at, created_at, updated_at, version
                FROM reservations
                WHERE order_id = ? AND idempotency_key = ?
                """, orderId, idempotencyKey);
    }

    @Override
    public Optional<Reservation> findReservationForUpdate(String reservationId) {
        return queryReservation("""
                SELECT id, order_id, status, idempotency_key, request_hash, correlation_id,
                       expires_at, created_at, updated_at, version
                FROM reservations
                WHERE id = ?
                FOR UPDATE
                """, reservationId);
    }

    @Override
    public void insertReservation(Reservation reservation, List<OutboxEvent> events) {
        OffsetDateTime now = toOffsetDateTime(reservation.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO reservations (
                            id, order_id, status, idempotency_key, request_hash, correlation_id,
                            expires_at, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                reservation.id(), reservation.orderId(), reservation.status().name(),
                reservation.idempotencyKey(), reservation.requestHash(), reservation.correlationId(),
                toOffsetDateTime(reservation.expiresAt()), now, toOffsetDateTime(reservation.updatedAt()),
                reservation.version());
        for (ReservationLine line : reservation.lines()) {
            jdbcTemplate.update("""
                            INSERT INTO reservation_lines (reservation_id, sku, quantity, created_at)
                            VALUES (?, ?, ?, ?)
                            """,
                    reservation.id(), line.sku(), line.quantity(), now);
        }
        insertOutboxEvents(events);
    }

    @Override
    public void updateReservation(Reservation reservation, List<OutboxEvent> events) {
        int rows = jdbcTemplate.update("""
                        UPDATE reservations
                        SET status = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                reservation.status().name(), toOffsetDateTime(reservation.updatedAt()),
                reservation.version(), reservation.id(), reservation.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for reservation " + reservation.id());
        }
        insertOutboxEvents(events);
    }

    @Override
    public Optional<StockAdjustment> findAdjustmentByIdempotencyKey(String idempotencyKey) {
        List<StockAdjustment> adjustments = jdbcTemplate.query("""
                        SELECT id, sku, delta, reason, actor_ref, idempotency_key, request_hash,
                               correlation_id, created_at
                        FROM stock_adjustments
                        WHERE idempotency_key = ?
                        """,
                (rs, rowNum) -> mapAdjustment(rs), idempotencyKey);
        return adjustments.stream().findFirst();
    }

    @Override
    public void insertAdjustment(StockAdjustment adjustment, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO stock_adjustments (
                            id, sku, delta, reason, actor_ref, idempotency_key, request_hash,
                            correlation_id, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                adjustment.id(), adjustment.sku(), adjustment.delta(), adjustment.reason(),
                adjustment.actorRef(), adjustment.idempotencyKey(), adjustment.requestHash(),
                adjustment.correlationId(), toOffsetDateTime(adjustment.createdAt()));
        insertOutboxEvents(List.of(event));
    }

    private Optional<StockItem> queryStockItem(String sql, String sku) {
        List<StockItem> items = jdbcTemplate.query(sql,
                (rs, rowNum) -> new StockItem(
                        rs.getString("sku"),
                        rs.getInt("on_hand_quantity"),
                        rs.getInt("reserved_quantity"),
                        rs.getLong("version"),
                        toInstant(rs.getObject("updated_at", OffsetDateTime.class))),
                sku);
        return items.stream().findFirst();
    }

    private Optional<Reservation> queryReservation(String sql, Object... args) {
        List<ReservationHeader> headers = jdbcTemplate.query(sql,
                (rs, rowNum) -> mapReservationHeader(rs), args);
        if (headers.isEmpty()) {
            return Optional.empty();
        }
        ReservationHeader header = headers.getFirst();
        List<ReservationLine> lines = jdbcTemplate.query("""
                        SELECT sku, quantity FROM reservation_lines
                        WHERE reservation_id = ? ORDER BY sku
                        """,
                (rs, rowNum) -> new ReservationLine(rs.getString("sku"), rs.getInt("quantity")),
                header.id());
        return Optional.of(header.toReservation(lines));
    }

    private static ReservationHeader mapReservationHeader(ResultSet rs) throws SQLException {
        return new ReservationHeader(
                rs.getString("id"),
                rs.getString("order_id"),
                ReservationStatus.valueOf(rs.getString("status")),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("expires_at", OffsetDateTime.class)),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static StockAdjustment mapAdjustment(ResultSet rs) throws SQLException {
        return new StockAdjustment(
                rs.getObject("id", UUID.class),
                rs.getString("sku"),
                rs.getInt("delta"),
                rs.getString("reason"),
                rs.getString("actor_ref"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)));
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

    private record ReservationHeader(
            String id,
            String orderId,
            ReservationStatus status,
            String idempotencyKey,
            String requestHash,
            String correlationId,
            Instant expiresAt,
            Instant createdAt,
            Instant updatedAt,
            long version) {

        Reservation toReservation(List<ReservationLine> lines) {
            return new Reservation(id, orderId, status, idempotencyKey, requestHash, correlationId,
                    expiresAt, createdAt, updatedAt, version, lines);
        }
    }
}
```

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java`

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
    public StockItem adjust(String idempotencyKey, AdjustStockRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String sku = requireNonBlank(request.sku(), "sku");
        int delta = request.delta();
        if (delta == 0) {
            throw new IllegalArgumentException("delta must not be zero");
        }
        String reason = normalizeReason(request.reason());
        String actorRef = requireNonBlank(request.actorRef(), "actorRef");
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

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/CorrelationIdFilter.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.inventory.web;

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

## File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/PlatformHealthController.java`

Full path:
`$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/PlatformHealthController.java`

```java
package com.example.ecommerce.inventory.web;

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

# 4. Test source files

## File: `services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Full path:
`$APP_ROOT/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

```java
package com.example.ecommerce.inventory;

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

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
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

    private HttpResponse<String> delete(String path, String idempotencyKey, String correlationId) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .DELETE()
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
}
```

## File: `services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationStatusTest.java`

Full path:
`$APP_ROOT/services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationStatusTest.java`

```java
package com.example.ecommerce.inventory;

import com.example.ecommerce.inventory.domain.ReservationStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ReservationStatusTest {
    @Test
    void lifecycleAllowsOnlyHeldToTerminalTransition() {
        assertTrue(ReservationStatus.HELD.canCommit());
        assertTrue(ReservationStatus.HELD.canRelease());
        assertFalse(ReservationStatus.COMMITTED.canCommit());
        assertFalse(ReservationStatus.RELEASED.canRelease());
        assertTrue(ReservationStatus.COMMITTED.isTerminal());
        assertTrue(ReservationStatus.RELEASED.isTerminal());
    }
}
```

---

# 5. Wrapper files and generated lock files

Copy wrapper files from the verified `order-service` (or `catalog-service`):

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

mkdir -p "$APP_ROOT/services/inventory-service/gradle/wrapper"
cp "$APP_ROOT/services/order-service/gradlew" "$APP_ROOT/services/inventory-service/gradlew"
cp "$APP_ROOT/services/order-service/gradlew.bat" "$APP_ROOT/services/inventory-service/gradlew.bat"
cp "$APP_ROOT/services/order-service/gradle/wrapper/gradle-wrapper.jar" \
   "$APP_ROOT/services/inventory-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/inventory-service/gradlew"
```

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

Generate and commit the lock files by running the first build with `--write-locks`:

```text
services/inventory-service/gradle.lockfile
services/inventory-service/settings-gradle.lockfile
```

---

# 6. Pre-build sanity checks

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/inventory-service/settings.gradle"
test -s "$APP_ROOT/services/inventory-service/build.gradle"
test -s "$APP_ROOT/services/inventory-service/src/main/resources/db/migration/V1__create_inventory_schema.sql"
test -s "$APP_ROOT/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/inventory-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/inventory-service/settings.gradle"
grep -q "spring-boot-starter-flyway" "$APP_ROOT/gradle/libs.versions.toml"
```

All `settings.gradle` files must be non-empty. Do not create tests under `src/main/test`.

---

# 7. Complete validation commands

Set Temurin 21 and run from the inventory-service directory:

```bash
WORKSPACE="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/inventory-service"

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

InventoryServiceIntegrationTests > validationUnknownStockInsufficientStockAndHealthContractsWork() PASSED
InventoryServiceIntegrationTests > concurrentReservationsDoNotOversell() PASSED
InventoryServiceIntegrationTests > releaseRestoresAvailabilityAndIsIdempotent() PASSED
InventoryServiceIntegrationTests > adjustmentReservationCommitLifecycleAndIdempotencyWork() PASSED
ReservationStatusTest > lifecycleAllowsOnlyHeldToTerminalTransition() PASSED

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

Expected: all three services (`catalog-service`, `order-service`, `inventory-service`) build and
test successfully.

## Manual local run and smoke test

Start PostgreSQL 18.7 for inventory:

```bash
docker run --rm -d --name ecom-inventory-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=inventory \
  -e POSTGRES_USER=inventory \
  -e POSTGRES_PASSWORD=inventory \
  postgres:18.7
```

Run the service (terminal 1):

```bash
cd "$APP_ROOT/services/inventory-service"
DB_URL=jdbc:postgresql://localhost:5432/inventory \
DB_USERNAME=inventory \
DB_PASSWORD=inventory \
./gradlew --no-daemon bootRun
```

Smoke test (terminal 2) — create stock, check stock, reserve, commit, release another reservation:

```bash
curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready

curl -i -X POST http://localhost:8080/v1/inventory/adjustments \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-adjust-001' \
  -H 'X-Correlation-Id: local-inventory-1' \
  -d '{"sku":"SKU-001","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}'

curl -i http://localhost:8080/v1/inventory/SKU-001

curl -i -X POST http://localhost:8080/v1/inventory/reservations \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-res-001' \
  -H 'X-Correlation-Id: local-inventory-2' \
  -d '{"orderId":"ord_demo_001","lines":[{"sku":"SKU-001","quantity":2}]}'
```

Expected:

- adjustment returns `200`, `onHandQuantity: 10`, `reservedQuantity: 0`, `availableQuantity: 10`
- reservation returns `201`, `reservationId` starting `res_`, `status: HELD`
- stock GET returns `onHandQuantity: 10`, `reservedQuantity: 2`, `availableQuantity: 8`

Commit and release examples:

```bash
curl -i -X POST http://localhost:8080/v1/inventory/reservations/<RESERVATION_ID>/commit \
  -H 'Idempotency-Key: demo-commit-001' \
  -H 'X-Correlation-Id: local-inventory-3'

curl -i -X DELETE 'http://localhost:8080/v1/inventory/reservations/<OTHER_RESERVATION_ID>?reason=CUSTOMER_CANCELLED' \
  -H 'Idempotency-Key: demo-release-001' \
  -H 'X-Correlation-Id: local-inventory-4'
```

Verify outbox rows:

```bash
docker exec -i ecom-inventory-postgres psql -U inventory -d inventory -c \
  "select event_type, aggregate_id, published_at from outbox order by created_at;"
```

Cleanup:

```bash
docker rm -f ecom-inventory-postgres
```

## Optional Docker build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/inventory-service/Dockerfile -t ecom-inventory-service:dev .
```

Temurin image tags are not yet digest-pinned; verify and record digests before treating Docker build
as course evidence.

---

# 8. Reusable pattern for the remaining services

Status after this reference:

| Service | Store / migration | Package root | Key events / scope |
|---|---|---|---|
| `catalog-service` | DynamoDB table `ecom-catalog-<env>`; IaC + data scripts, **no Flyway** | `com.example.ecommerce.catalog` | Existing bootstrap skeleton. Next slice: Product API, DynamoDB conditional SKU uniqueness, outbox, `catalog.product.created/updated/archived.v1` |
| `order-service` | PostgreSQL `orders`, Flyway | `com.example.ecommerce.order` | Existing first slice in reference MD: create/get/cancel order + outbox rows |
| `inventory-service` | PostgreSQL `inventory`, Flyway | `com.example.ecommerce.inventory` | **This reference:** stock levels, HELD reservation, commit/release, adjustments, outbox rows, concurrency proof |
| `payment-service` | PostgreSQL `payments`, Flyway | `com.example.ecommerce.payment` | Payment transaction anti-corruption layer; `payments.payment.authorized/captured/failed/refunded.v1`; no card data, provider hosted/sandbox only |
| `invoice-service` | PostgreSQL `invoices` + S3-compatible object storage, Flyway | `com.example.ecommerce.invoice` | `invoices.invoice.upload_requested/processed/failed.v1`; presigned upload/download, quarantine, no document bytes in DB |
| `audit-service` | PostgreSQL `audit` monthly partitions, Flyway | `com.example.ecommerce.audit` | Append-only `audit_records`; consumes all business topics; no write API; archive deferred |
| `notification-service` | PostgreSQL `notifications`, Flyway | `com.example.ecommerce.notification` | Delivery attempts/retries; `notifications.notification.sent/failed.v1`; synthetic contact table |
| `analytics-service` | PostgreSQL read models, Flyway | `com.example.ecommerce.analytics` | Read-only query API; Flink owns projections; no direct consumer in Flink profile |

## Step-by-step recipe for each new service

1. **Check dependencies first.** If a new library is needed, add exact version/library alias to root
   `gradle/libs.versions.toml`; never hardcode versions in service `build.gradle`. Keep candidate
   rows honest until proven.
2. **Create service directory:**
   `services/<service-name>/src/main/java/com/example/ecommerce/<package>/`
   and `services/<service-name>/src/test/java/com/example/ecommerce/<package>/`.
3. **Copy wrapper files** (`gradlew`, `gradlew.bat`, `gradle-wrapper.jar`,
   `gradle-wrapper.properties`) from an existing verified service. Never leave `settings.gradle`
   empty.
4. **Copy `settings.gradle` pattern** and change only `rootProject.name`:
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
       // add only service-specific dependencies from root gradle/libs.versions.toml
   }
   ```
6. **Reuse service plumbing verbatim, changing packages/names only:** main class, correlation ID
   filter, `/health/live` + dependency-backed `/health/ready`, RFC 9457 Problem Details handler,
   injectable UTC `Clock`, configuration profiles with env-var overrides, tests under `src/test`.
7. **PostgreSQL services:** depend on `spring-boot-starter-flyway`, `postgresql-jdbc`,
   `flyway-core`, `flyway-database-postgresql`; put `V1__...sql` in
   `src/main/resources/db/migration`; one schema per service; write outbox in the same transaction.
8. **Concurrency invariants:** lock rows with `SELECT ... FOR UPDATE` in deterministic order;
   add DB CHECK/UNIQUE constraints as a second line of defence; prove concurrent requests in tests
   (see inventory oversell test).
9. **Idempotency:** required `Idempotency-Key` header on unsafe commands; store key + request hash;
   replay returns same result; different payload with same key returns `409 IDEMPOTENCY_KEY_REUSED`.
10. **Tests:** real `postgres:18.7` Testcontainer via `@DynamicPropertySource`; test happy path,
    idempotency, validation, conflicts, outbox rows (`payload::jsonb`), health endpoints,
    concurrency where relevant; stop container in `@AfterAll`.
11. **Docs + Dockerfile:** service README with scope/smoke commands/deferred items; non-root
    Dockerfile built from repository root; update root README/structure docs when adding services
    (`scripts/*` auto-discover `services/*/gradlew`).
12. **Validation gate:** `--write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`,
    `test-all.sh`; verify no residual containers/volumes/networks; save evidence and update
    governance/course files.
13. **Keep deferred items explicit:** security/JWT/scopes/object-level authorization, outbox Kafka
    relay, cross-service saga calls, expiry workers, pagination/history endpoints, UI, cloud
    deployment and Docker digest pinning must not be claimed until implemented and tested.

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

1. `order-service` security slice (OAuth2 resource server/JWT/scopes/ownership) and outbox Kafka
   relay + schema compatibility.
2. `inventory-service` security slice and automatic expiry worker for HELD reservations.
3. `payment-service` anti-corruption layer with synthetic sandbox only, no card data (if provider
   integration is unavailable, implement normalized state machine and stub boundary honestly).
4. `audit-service` append-only consumer, then `invoice-service` (object-storage presigned workflow),
   `notification-service`, `analytics-service`.
5. `catalog-service` product API with DynamoDB access-pattern tests and outbox.
6. Kafka/Confluent integration slice and local compose integration.
