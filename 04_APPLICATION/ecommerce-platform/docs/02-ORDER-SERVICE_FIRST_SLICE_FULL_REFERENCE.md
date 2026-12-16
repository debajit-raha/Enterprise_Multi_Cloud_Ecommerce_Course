# order-service — First Bounded Slice Full Reference

> **Reference order:** 02 of 08 (first-slice service references)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Service:** `order-service`
> **Slice:** First slice — ordering aggregate, PostgreSQL + Flyway, transactional outbox, REST API
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
> **Predecessor:** `01-CATALOG-SERVICE_REPO-01_BOOTSTRAP_FULL_REFERENCE.md`
> **Successor:** `03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** Complete first bounded slice for Ordering: PostgreSQL/Flyway orders + order_lines + outbox, create/get/cancel REST API, Idempotency-Key + request hash idempotency, Problem Details, correlation ID, health endpoints, real PostgreSQL 18.7 Testcontainers tests, Dockerfile and validation commands.
> **File status marking used by this reference:** All `services/order-service/` files are NEW for this slice. `gradle/libs.versions.toml` is UPDATED (adds PostgreSQL/Flyway/Validation/Testcontainers entries). Wrapper scripts/jar are COPIED; wrapper properties NEW; lock files GENERATED.
> **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 02)

**Analogy in plain words:** At the toy-shop counter, every order gets a printed receipt number (idempotency key) and is written in the order book with its line items. A carbon-copy note goes into an out-tray; it is not mailed yet, but the note is guaranteed to exist if the order exists.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Order book with numbered receipts | **orders table + Idempotency-Key** | Store order/lines atomically; same key returns same order instead of double-charging. | Duplicate orders on retry or partial writes. |
| Order status traffic light | **OrderStatus state machine** | Only allowed transitions (PENDING_PAYMENT to CONFIRMED/FAILED/CANCELLED) are permitted. | Orders jump to impossible states. |
| Carbon-copy out-tray | **outbox table written in same transaction** | Outbox row is committed atomically with order data so events can be relayed later. | Lost events whenever a crash happens between DB and Kafka. |
| Polite error slip | **RFC 9457 Problem Details + correlation ID** | Consistent error format hides internals and helps support trace a request. | Leaky error formats and impossible debugging. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply full order-service files, Flyway V1 migration and shared catalog update. | Creates order domain, persistence and transaction boundary. | Build succeeds; migration creates orders/order_lines/outbox. |
| 2 | Run order integration tests with real PostgreSQL 18.7 container. | Proves idempotent create, persistence rollback and outbox atomicity. | Order tests PASSED; duplicate key returns same order. |
| 3 | Run manual local PostgreSQL + bootRun smoke requests. | Shows real HTTP behavior for success, validation and cancel transitions. | 201 PENDING_PAYMENT; cancel allowed state 200; invalid state 409. |
| 4 | Run root scripts/test-all.sh. | Confirms new service does not break other services/build conventions. | All services build/test successfully. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/order-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. POST /v1/orders with Idempotency-Key"]:::step
    S2["2. Validate request and compute server-side total"]:::data
    S3["3. Insert order + lines + outbox in one DB transaction"]:::data
    S4["4. Query/cancel through allowed state transitions"]:::security
    S5["5. Verify tests, Problem Details and outbox rows"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## File status and purpose index (complete mapping)

Status legend: `NEW` created by this reference; `UPDATED` existing file modified by this reference; `COPIED` binary/script copied; `GENERATED` produced by Gradle; `REFERENCE CHECK` unchanged.

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/order-service/settings.gradle` | NEW | Independent service Gradle settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/order-service/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 wrapper distribution URL and SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/order-service/Dockerfile` | NEW | Multi-stage root-context container build; runs the Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/order-service/README.md` | NEW | Repository/service README documenting rules, topology, commands and usage. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application.yml` | NEW | Base datasource/Flyway/Actuator/health configuration with environment-variable overrides. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V1__create_orders_schema.sql` | NEW | Flyway migration creating/updating schema, constraints, indexes and (where needed) synthetic seed data. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/OrderServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CancelOrderRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CreateOrderRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java` | NEW | REST controller exposing POST /v1/orders, GET /v1/orders/{id} and cancel endpoints. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderLineResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper with stable error codes, validation errors and correlation ID. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/IdempotencyConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/Order.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderLine.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderNotFoundException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStateConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatus.java` | NEW | Domain lifecycle status enum with transition/validation helpers. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java` | NEW | Builds orders.order.placed/cancelled outbox envelope and JSON payloads. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OutboxEvent.java` | NEW | Transactional outbox event record persisted atomically with the aggregate change. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java` | NEW | JDBC repository for orders, order_lines and outbox with FOR UPDATE locking and optimistic version update. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java` | NEW | Persistence port for the bounded context aggregate/queries. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java` | NEW | Ordering use cases: create/get/cancel, idempotency request hash, state transitions and transactional outbox rows. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/CorrelationIdFilter.java` | NEW | Filter propagating/validating X-Correlation-Id via MDC and response header. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/PlatformHealthController.java` | NEW | Health controller for live and ready probes. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 Testcontainers for create/get/cancel, idempotency, validation, outbox rows and health. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderStatusTest.java` | NEW | Unit test for order lifecycle transitions. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradlew` | COPIED | Gradle wrapper Unix script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar (binary, not pasted in markdown). |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile` | GENERATED | Gradle dependency lock file produced by `--write-locks` and committed. |
| `04_APPLICATION/ecommerce-platform/services/order-service/settings-gradle.lockfile` | GENERATED | Gradle settings/buildscript lock file produced by `--write-locks` and committed. |

All service files in this first-slice reference are `NEW`; this reference is immutable once applied/validated. Any future change must be a new numbered reference `.md`.



This document is the complete implementation reference for the next approved service after the
`catalog-service` bootstrap: **`order-service`**.

It follows the accepted architecture decisions:

- ADR-0001: Ordering is the second service in the first vertical slice (`catalog-service` → `order-service` → inventory → payment → audit).
- ADR-0002: `order-service` owns PostgreSQL database `orders`; Flyway owns schema migrations.
- ADR-0004: transactional outbox is written in the same database transaction as the order change.
- API inventory: REST `/v1/orders`, `Idempotency-Key` on unsafe commands, RFC 9457 Problem Details,
  `X-Correlation-Id` propagation, UTC timestamps, money in integer minor units + ISO-4217 currency.
- ADR-0014: independent service Gradle build with the shared `build-logic/` and `gradle/libs.versions.toml`.

The complete code was validated in a temporary copy of the repository with:

- Eclipse Temurin `21.0.13.1+2`
- Gradle `9.9.4` wrapper with verified SHA-256
- Spring Boot `4.2.0`
- PostgreSQL `18.7` via Testcontainers `2.0.5` (`testcontainers-postgresql`)
- PostgreSQL JDBC `42.7.15`
- Flyway `13.14.0` (`flyway-core` + `flyway-database-postgresql`)
- Docker Phase A stack (Engine `28.3.3` / Compose `2.39.2`)

Validation result:

```text
BUILD SUCCESSFUL in 13s
14 actionable tasks: 10 executed, 4 up-to-date

OrderServiceIntegrationTests > getOrderAndCancelOrderWriteOutboxEventAndRespectState() PASSED
OrderServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
OrderServiceIntegrationTests > createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() PASSED
OrderStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED
```

Also validated at repository root:

```text
./scripts/verify-wrappers.sh   -> OK for catalog-service and order-service
./scripts/build-all.sh         -> BUILD SUCCESSFUL for both services
```

## Important lessons from validation (already fixed in this reference)

1. **Spring Boot 4 modular Flyway starter is required.** Adding only `flyway-core`,
   `flyway-database-postgresql` and `postgresql` does NOT auto-configure Flyway migrations in
   Spring Boot 4.2.0. The service must also use `spring-boot-starter-flyway`. Without it the
   integration tests failed with `relation "orders" does not exist`. This reference includes
   `spring-boot-starter-flyway`.
2. **Flyway version override works through Gradle conflict resolution.** Spring Boot 4.2.0 BOM
   manages Flyway `12.11.0`, while this project selects verified Flyway `13.14.0`. The resolved
   runtime version is `13.14.0`; the generated lockfile records it.
3. **`-Xlint:all -Werror` is enabled by shared conventions.** Custom exception classes extending
   `RuntimeException` need `private static final long serialVersionUID = 1L;`.
4. **Use `./gradlew bootRun`, not `./gradlew run`.**
5. **Testcontainers tests require Docker running.** Tests start `postgres:18.7`, run Flyway `V1`,
   and remove the container after the test class finishes.
6. **Do not create order-service tests under `src/main/test`.** Correct path:
   `services/order-service/src/test/java/...`.

## Scope of this first order slice

Implemented:

- `POST /v1/orders` — create order in `PENDING_PAYMENT`, server-computed total, `Idempotency-Key`,
  request-hash idempotency conflict detection, correlation ID, Flyway-persisted order/lines,
  transactional outbox row `orders.order.placed.v1`.
- `GET /v1/orders/{orderId}` — fetch order with lines; 404 Problem Details if absent.
- `POST /v1/orders/{orderId}/cancel` — allowed state transitions only (`PENDING_PAYMENT` or
  `CONFIRMED` → `CANCELLED`), row lock + optimistic version, idempotent replay by cancel
  idempotency key, transactional outbox row `orders.order.cancelled.v1`.
- PostgreSQL schema: `orders`, `order_lines`, `outbox`, indexes and constraints.
- RFC 9457 Problem Details error responses with `code`, `correlationId` and validation `errors[]`.
- `/health/live`, DB-backed `/health/ready`, `/actuator/info`.
- Integration tests with real PostgreSQL 18.7 Testcontainer, real Flyway migration, real outbox
  JSONB rows, real HTTP requests.
- Dockerfile, service README, wrapper verification and root build scripts compatibility.

Deliberately deferred to later bounded slices (do not pretend these exist yet):

- OAuth2 resource-server/JWT security and scope/ownership checks (every service must validate JWT
  and deny by default in the security slice; this slice uses `customerRef` in the request body as
  a synthetic local placeholder).
- Synchronous calls to inventory-service and payment-service / checkout saga orchestration.
- Outbox Kafka relay and publishing to `ecom.orders.v1`; current slice persists the durable outbox
  row atomically, which is the prerequisite for the relay.
- `orders.order.confirmed.v1`, `orders.order.failed.v1`, order history, list/cursor pagination.
- Docker image build verification and digest pinning.
- Cloud resources/deployment; no cloud account is used.

## Absolute base path

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"
```

All relative paths below are under that exact `APP_ROOT`.

## File tree (new files for this slice)

```text
04_APPLICATION/ecommerce-platform/
├── gradle/
│   └── libs.versions.toml                         # UPDATE existing shared catalog
└── services/
    └── order-service/
        ├── Dockerfile
        ├── README.md
        ├── build.gradle
        ├── gradle/
        │   └── wrapper/
        │       ├── gradle-wrapper.jar             # copy from catalog-service / proof
        │       └── gradle-wrapper.properties
        ├── gradlew                                # copy from catalog-service / proof
        ├── gradlew.bat                            # copy from catalog-service / proof
        ├── settings.gradle
        ├── src/
        │   ├── main/
        │   │   ├── java/com/example/ecommerce/order/
        │   │   │   ├── OrderServiceApplication.java
        │   │   │   ├── api/
        │   │   │   │   ├── CancelOrderRequest.java
        │   │   │   │   ├── CreateOrderRequest.java
        │   │   │   │   ├── OrderController.java
        │   │   │   │   ├── OrderLineResponse.java
        │   │   │   │   ├── OrderResponse.java
        │   │   │   │   └── ProblemDetailsExceptionHandler.java
        │   │   │   ├── config/
        │   │   │   │   └── ClockConfig.java
        │   │   │   ├── domain/
        │   │   │   │   ├── IdempotencyConflictException.java
        │   │   │   │   ├── Order.java
        │   │   │   │   ├── OrderLine.java
        │   │   │   │   ├── OrderNotFoundException.java
        │   │   │   │   ├── OrderStateConflictException.java
        │   │   │   │   └── OrderStatus.java
        │   │   │   ├── outbox/
        │   │   │   │   ├── OrderEventFactory.java
        │   │   │   │   └── OutboxEvent.java
        │   │   │   ├── repository/
        │   │   │   │   ├── JdbcOrderRepository.java
        │   │   │   │   └── OrderRepository.java
        │   │   │   ├── service/
        │   │   │   │   └── OrderService.java
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java
        │   │   │       └── PlatformHealthController.java
        │   │   ├── resources/
        │   │   │   ├── application-local.yml
        │   │   │   ├── application.yml
        │   │   │   └── db/migration/V1__create_orders_schema.sql
        │   │   └── ... (no test files under src/main/test)
        │   └── test/
        │       └── java/com/example/ecommerce/order/
        │           ├── OrderServiceIntegrationTests.java
        │           └── OrderStatusTest.java
        ├── gradle.lockfile                       # generated by --write-locks
        └── settings-gradle.lockfile              # generated by --write-locks
```

---

# 1. Update the shared version catalog

Full path:
`$APP_ROOT/gradle/libs.versions.toml`

Replace with this complete content (it keeps the catalog-service entries and adds PostgreSQL, Flyway,
Validation, JDBC/Flyway starter and Testcontainers):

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
`build-logic/` and `config/checkstyle/checkstyle.xml` do **not** need changes for order-service.

---

# 2. order-service build and runtime files

## File: `services/order-service/settings.gradle`

Full path:
`$APP_ROOT/services/order-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'order-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

## File: `services/order-service/build.gradle`

Full path:
`$APP_ROOT/services/order-service/build.gradle`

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
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

## File: `services/order-service/gradle/wrapper/gradle-wrapper.properties`

Full path:
`$APP_ROOT/services/order-service/gradle/wrapper/gradle-wrapper.properties`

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

## File: `services/order-service/Dockerfile`

Full path:
`$APP_ROOT/services/order-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/order-service/Dockerfile -t ecom-order-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/order-service services/order-service
RUN chmod +x services/order-service/gradlew \
    && cd services/order-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/order-service/build/libs/order-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

## File: `services/order-service/README.md`

Full path:
`$APP_ROOT/services/order-service/README.md`

```markdown
# order-service — Ordering bounded context

First bounded implementation slice for the Ordering service:

- `POST /v1/orders` — creates a `PENDING_PAYMENT` order with `Idempotency-Key`
- `GET /v1/orders/{orderId}` — returns the order and lines
- `POST /v1/orders/{orderId}/cancel` — cancels an allowed state with `Idempotency-Key`
- PostgreSQL persistence via Flyway migration
- transactional outbox row written atomically with the order mutation
- RFC 9457 Problem Details error responses with correlation ID
- `/health/live`, `/health/ready` and `/actuator/info`

Out of scope for this slice: OAuth2 resource-server/JWT security, synchronous calls to inventory
and payment, outbox Kafka relay, order history endpoint, list/pagination endpoint, DynamoDB,
deployment manifests and cloud resources.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-order-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=orders \
  -e POSTGRES_USER=orders \
  -e POSTGRES_PASSWORD=orders \
  postgres:18.7
```

## Run

```bash
cd services/order-service
./gradlew --no-daemon bootRun
```

## Smoke requests

```bash
curl -i -X POST http://localhost:8080/v1/orders \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-order-001' \
  -H 'X-Correlation-Id: local-demo-1' \
  -d '{"customerRef":"cust_synthetic_001","currency":"USD","lines":[{"sku":"SKU-001","quantity":2,"unitPriceMinor":1299}]}'
```
```

## File: `services/order-service/src/main/resources/application.yml`

Full path:
`$APP_ROOT/services/order-service/src/main/resources/application.yml`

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

## File: `services/order-service/src/main/resources/application-local.yml`

Full path:
`$APP_ROOT/services/order-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

## File: `services/order-service/src/main/resources/db/migration/V1__create_orders_schema.sql`

Full path:
`$APP_ROOT/services/order-service/src/main/resources/db/migration/V1__create_orders_schema.sql`

```sql
CREATE TABLE orders (
    id VARCHAR(64) PRIMARY KEY,
    customer_ref VARCHAR(128) NOT NULL,
    status VARCHAR(32) NOT NULL,
    total_amount_minor BIGINT NOT NULL CHECK (total_amount_minor >= 0),
    currency CHAR(3) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    cancel_idempotency_key VARCHAR(128),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT uq_orders_customer_idempotency UNIQUE (customer_ref, idempotency_key),
    CONSTRAINT ck_orders_status CHECK (
        status IN ('PENDING_PAYMENT', 'CONFIRMED', 'FULFILLING', 'COMPLETED', 'FAILED', 'CANCELLED')
    ),
    CONSTRAINT ck_orders_currency CHECK (currency ~ '^[A-Z]{3}$')
);

CREATE TABLE order_lines (
    id BIGSERIAL PRIMARY KEY,
    order_id VARCHAR(64) NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    sku VARCHAR(128) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_minor BIGINT NOT NULL CHECK (unit_price_minor >= 0),
    currency CHAR(3) NOT NULL,
    line_total_minor BIGINT NOT NULL CHECK (line_total_minor = quantity * unit_price_minor),
    created_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT uq_order_lines_order_sku UNIQUE (order_id, sku)
);

CREATE INDEX idx_order_lines_order_id ON order_lines (order_id);
CREATE INDEX idx_orders_customer_created ON orders (customer_ref, created_at DESC);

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

## File: `services/order-service/src/main/java/com/example/ecommerce/order/OrderServiceApplication.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/OrderServiceApplication.java`

```java
package com.example.ecommerce.order;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class OrderServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(OrderServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/api/CancelOrderRequest.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/CancelOrderRequest.java`

```java
package com.example.ecommerce.order.api;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record CancelOrderRequest(@NotBlank @Size(max = 64) String reason) {
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/api/CreateOrderRequest.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/CreateOrderRequest.java`

```java
package com.example.ecommerce.order.api;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

import java.util.List;

public record CreateOrderRequest(
        @NotBlank @Size(max = 128) String customerRef,
        @NotBlank @Pattern(regexp = "^[A-Z]{3}$") String currency,
        @NotEmpty @Size(max = 100) List<@Valid OrderLineRequest> lines) {

    public record OrderLineRequest(
            @NotBlank @Size(max = 128) String sku,
            @NotNull @Min(1) @Max(100_000) Integer quantity,
            @NotNull @Min(0) Long unitPriceMinor) {
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.service.OrderService;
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
            @Valid @RequestBody CreateOrderRequest request) {
        Order order = orderService.createOrder(request, idempotencyKey);
        return OrderResponse.from(order);
    }

    @GetMapping("/{orderId}")
    public OrderResponse getOrder(@PathVariable("orderId") String orderId) {
        return OrderResponse.from(orderService.getOrder(orderId));
    }

    @PostMapping("/{orderId}/cancel")
    public OrderResponse cancelOrder(
            @PathVariable("orderId") String orderId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CancelOrderRequest request) {
        Order order = orderService.cancelOrder(orderId, idempotencyKey, request);
        return OrderResponse.from(order);
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderLineResponse.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderLineResponse.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.OrderLine;

public record OrderLineResponse(String sku, int quantity, long unitPriceMinor, long lineTotalMinor) {
    public static OrderLineResponse from(OrderLine line) {
        return new OrderLineResponse(line.sku(), line.quantity(), line.unitPriceMinor(), line.lineTotalMinor());
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderResponse.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderResponse.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;

import java.time.Instant;
import java.util.List;

public record OrderResponse(
        String orderId,
        String customerRef,
        String status,
        long totalAmountMinor,
        String currency,
        List<OrderLineResponse> lines,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static OrderResponse from(Order order) {
        return new OrderResponse(
                order.id(),
                order.customerRef(),
                order.status().name(),
                order.totalAmountMinor(),
                order.currency(),
                order.lines().stream().map(OrderLineResponse::from).toList(),
                order.correlationId(),
                order.createdAt(),
                order.updatedAt(),
                order.version());
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.IdempotencyConflictException;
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

## File: `services/order-service/src/main/java/com/example/ecommerce/order/config/ClockConfig.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/config/ClockConfig.java`

```java
package com.example.ecommerce.order.config;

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

## File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/IdempotencyConflictException.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/IdempotencyConflictException.java`

```java
package com.example.ecommerce.order.domain;

public class IdempotencyConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public IdempotencyConflictException(String message) {
        super(message);
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/Order.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/Order.java`

```java
package com.example.ecommerce.order.domain;

import java.time.Instant;
import java.util.List;

public record Order(
        String id,
        String customerRef,
        OrderStatus status,
        long totalAmountMinor,
        String currency,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        String cancelIdempotencyKey,
        Instant createdAt,
        Instant updatedAt,
        long version,
        List<OrderLine> lines) {

    public Order {
        lines = List.copyOf(lines);
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderLine.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderLine.java`

```java
package com.example.ecommerce.order.domain;

public record OrderLine(String sku, int quantity, long unitPriceMinor, long lineTotalMinor) {
    public OrderLine {
        if (sku == null || sku.isBlank()) {
            throw new IllegalArgumentException("SKU must not be blank");
        }
        if (quantity < 1) {
            throw new IllegalArgumentException("Quantity must be at least 1");
        }
        if (unitPriceMinor < 0) {
            throw new IllegalArgumentException("Unit price must not be negative");
        }
        if (lineTotalMinor != Math.multiplyExact((long) quantity, unitPriceMinor)) {
            throw new IllegalArgumentException("Line total does not equal quantity * unit price");
        }
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderNotFoundException.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderNotFoundException.java`

```java
package com.example.ecommerce.order.domain;

public class OrderNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderNotFoundException(String orderId) {
        super("Order not found: " + orderId);
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStateConflictException.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStateConflictException.java`

```java
package com.example.ecommerce.order.domain;

public class OrderStateConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderStateConflictException(String message) {
        super(message);
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatus.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatus.java`

```java
package com.example.ecommerce.order.domain;

public enum OrderStatus {
    PENDING_PAYMENT,
    CONFIRMED,
    FULFILLING,
    COMPLETED,
    FAILED,
    CANCELLED;

    public boolean canTransitionTo(OrderStatus target) {
        return switch (this) {
            case PENDING_PAYMENT -> target == CONFIRMED || target == FAILED || target == CANCELLED;
            case CONFIRMED -> target == FULFILLING || target == CANCELLED;
            case FULFILLING -> target == COMPLETED;
            case COMPLETED, FAILED, CANCELLED -> false;
        };
    }

    public boolean isTerminal() {
        return this == COMPLETED || this == FAILED || this == CANCELLED;
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java`

```java
package com.example.ecommerce.order.outbox;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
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
public class OrderEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public OrderEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent orderPlaced(Order order) {
        Map<String, Object> payload = basePayload(order);
        payload.put("placedAt", order.createdAt().toString());
        return build(order, "orders.order.placed.v1", "ecom.orders.v1-orders.order.placed.v1-value", payload);
    }

    public OutboxEvent orderCancelled(Order order, String reason) {
        Map<String, Object> payload = basePayload(order);
        payload.put("reason", reason);
        payload.put("cancelledAt", order.updatedAt().toString());
        return build(order, "orders.order.cancelled.v1", "ecom.orders.v1-orders.order.cancelled.v1-value", payload);
    }

    private Map<String, Object> basePayload(Order order) {
        List<Map<String, Object>> lines = new ArrayList<>();
        for (OrderLine line : order.lines()) {
            Map<String, Object> lineMap = new LinkedHashMap<>();
            lineMap.put("sku", line.sku());
            lineMap.put("quantity", line.quantity());
            lineMap.put("unitPriceMinor", line.unitPriceMinor());
            lineMap.put("lineTotalMinor", line.lineTotalMinor());
            lines.add(lineMap);
        }
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("lines", lines);
        payload.put("total", Map.of("amountMinor", order.totalAmountMinor(), "currency", order.currency()));
        payload.put("currency", order.currency());
        return payload;
    }

    private OutboxEvent build(Order order, String eventType, String schemaSubject, Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "order-service");
        envelope.put("aggregateType", "Order");
        envelope.put("aggregateId", order.id());
        envelope.put("correlationId", order.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", order.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, order.id(), payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/outbox/OutboxEvent.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OutboxEvent.java`

```java
package com.example.ecommerce.order.outbox;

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

## File: `services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

```java
package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OutboxEvent;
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
public class JdbcOrderRepository implements OrderRepository {
    private static final String ORDER_COLUMNS = """
            id, customer_ref, status, total_amount_minor, currency, idempotency_key, request_hash,
            correlation_id, cancel_idempotency_key, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcOrderRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<Order> findById(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ?", orderId);
    }

    @Override
    public Optional<Order> findByIdForUpdate(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ? FOR UPDATE", orderId);
    }

    @Override
    public Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey) {
        return findOne("SELECT " + ORDER_COLUMNS
                + " FROM orders WHERE customer_ref = ? AND idempotency_key = ?", customerRef, idempotencyKey);
    }

    @Override
    public void insert(Order order, OutboxEvent event) {
        OffsetDateTime now = toOffsetDateTime(order.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO orders (
                            id, customer_ref, status, total_amount_minor, currency, idempotency_key,
                            request_hash, correlation_id, cancel_idempotency_key, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                order.id(), order.customerRef(), order.status().name(), order.totalAmountMinor(),
                order.currency(), order.idempotencyKey(), order.requestHash(), order.correlationId(),
                order.cancelIdempotencyKey(), now, toOffsetDateTime(order.updatedAt()), order.version());
        for (OrderLine line : order.lines()) {
            jdbcTemplate.update("""
                            INSERT INTO order_lines (
                                order_id, sku, quantity, unit_price_minor, currency, line_total_minor, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?)
                            """,
                    order.id(), line.sku(), line.quantity(), line.unitPriceMinor(), order.currency(),
                    line.lineTotalMinor(), now);
        }
        insertOutbox(event);
    }

    @Override
    public void updateCancellation(Order order, OutboxEvent event) {
        int updated = jdbcTemplate.update("""
                        UPDATE orders
                        SET status = ?, cancel_idempotency_key = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                order.status().name(), order.cancelIdempotencyKey(), toOffsetDateTime(order.updatedAt()),
                order.version(), order.id(), order.version() - 1);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for order " + order.id());
        }
        insertOutbox(event);
    }

    private Optional<Order> findOne(String sql, Object... args) {
        List<OrderHeader> headers = jdbcTemplate.query(sql, (rs, rowNum) -> mapHeader(rs), args);
        if (headers.isEmpty()) {
            return Optional.empty();
        }
        OrderHeader header = headers.getFirst();
        List<OrderLine> lines = jdbcTemplate.query("""
                        SELECT sku, quantity, unit_price_minor, line_total_minor
                        FROM order_lines
                        WHERE order_id = ?
                        ORDER BY id
                        """,
                (rs, rowNum) -> new OrderLine(
                        rs.getString("sku"),
                        rs.getInt("quantity"),
                        rs.getLong("unit_price_minor"),
                        rs.getLong("line_total_minor")),
                header.id());
        return Optional.of(header.toOrder(lines));
    }

    private static OrderHeader mapHeader(ResultSet rs) throws SQLException {
        return new OrderHeader(
                rs.getString("id"),
                rs.getString("customer_ref"),
                OrderStatus.valueOf(rs.getString("status")),
                rs.getLong("total_amount_minor"),
                rs.getString("currency"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                rs.getString("cancel_idempotency_key"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private void insertOutbox(OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO outbox (
                            id, event_id, event_type, aggregate_id, payload, headers, created_at
                        ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }

    private record OrderHeader(
            String id,
            String customerRef,
            OrderStatus status,
            long totalAmountMinor,
            String currency,
            String idempotencyKey,
            String requestHash,
            String correlationId,
            String cancelIdempotencyKey,
            Instant createdAt,
            Instant updatedAt,
            long version) {

        Order toOrder(List<OrderLine> lines) {
            return new Order(id, customerRef, status, totalAmountMinor, currency, idempotencyKey,
                    requestHash, correlationId, cancelIdempotencyKey, createdAt, updatedAt, version, lines);
        }
    }
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

```java
package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.outbox.OutboxEvent;

import java.util.Optional;

public interface OrderRepository {
    Optional<Order> findById(String orderId);

    Optional<Order> findByIdForUpdate(String orderId);

    Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey);

    void insert(Order order, OutboxEvent event);

    void updateCancellation(Order order, OutboxEvent event);
}
```

## File: `services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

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
    public Order createOrder(CreateOrderRequest request, String idempotencyKey) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String customerRef = request.customerRef().trim();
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
    public Order getOrder(String orderId) {
        return repository.findById(orderId).orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    @Transactional
    public Order cancelOrder(String orderId, String idempotencyKey, CancelOrderRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        Order current = repository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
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

## File: `services/order-service/src/main/java/com/example/ecommerce/order/web/CorrelationIdFilter.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.order.web;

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

## File: `services/order-service/src/main/java/com/example/ecommerce/order/web/PlatformHealthController.java`

Full path:
`$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/web/PlatformHealthController.java`

```java
package com.example.ecommerce.order.web;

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

## File: `services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full path:
`$APP_ROOT/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

```java
package com.example.ecommerce.order;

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

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class OrderServiceIntegrationTests {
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
    void createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() throws Exception {
        String payload = """
                {
                  "customerRef": "cust_idem_001",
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
                "SELECT count(*) FROM orders WHERE customer_ref = 'cust_idem_001'", Integer.class));

        HttpResponse<String> conflict = post("/v1/orders", "idem-create-1", "corr-conflict-1", """
                {
                  "customerRef": "cust_idem_001",
                  "currency": "USD",
                  "lines": [{"sku": "SKU-999", "quantity": 1, "unitPriceMinor": 1}]
                }
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void getOrderAndCancelOrderWriteOutboxEventAndRespectState() throws Exception {
        HttpResponse<String> created = post("/v1/orders", "idem-cancel-1", "corr-cancel-1", """
                {
                  "customerRef": "cust_cancel_001",
                  "currency": "EUR",
                  "lines": [{"sku": "SKU-003", "quantity": 1, "unitPriceMinor": 1500}]
                }
                """);
        assertEquals(201, created.statusCode(), created.body());
        String orderId = JsonPath.read(created.body(), "$.orderId");

        HttpResponse<String> fetched = get("/v1/orders/" + orderId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals(orderId, JsonPath.read(fetched.body(), "$.orderId"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(fetched.body(), "$.status"));

        HttpResponse<String> cancelled = cancel(orderId, "idem-cancel-action-1", "CUSTOMER_REQUEST");
        assertEquals(200, cancelled.statusCode(), cancelled.body());
        assertEquals("CANCELLED", JsonPath.read(cancelled.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(cancelled.body(), "$.version")).longValue());

        HttpResponse<String> replay = cancel(orderId, "idem-cancel-action-1", "CUSTOMER_REQUEST");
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

        HttpResponse<String> conflict = cancel(orderId, "idem-cancel-action-2", "OTHER");
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("ORDER_STATE_CONFLICT", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"customerRef":"c","currency":"USD","lines":[{"sku":"S","quantity":1,"unitPriceMinor":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));
        assertNotNull(JsonPath.read(missingHeader.body(), "$.correlationId"));

        HttpResponse<String> invalid = post("/v1/orders", "idem-validation-1", "corr-validation-1", """
                {"customerRef":"c","currency":"usd","lines":[]}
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

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        return send(builder.build());
    }

    private HttpResponse<String> cancel(String orderId, String idempotencyKey, String reason) throws Exception {
        return post("/v1/orders/" + orderId + "/cancel", idempotencyKey, "corr-cancel-action",
                "{\"reason\":\"" + reason + "\"}");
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

## File: `services/order-service/src/test/java/com/example/ecommerce/order/OrderStatusTest.java`

Full path:
`$APP_ROOT/services/order-service/src/test/java/com/example/ecommerce/order/OrderStatusTest.java`

```java
package com.example.ecommerce.order;

import com.example.ecommerce.order.domain.OrderStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class OrderStatusTest {
    @Test
    void lifecycleAllowsOnlyDefinedTransitions() {
        assertTrue(OrderStatus.PENDING_PAYMENT.canTransitionTo(OrderStatus.CONFIRMED));
        assertTrue(OrderStatus.PENDING_PAYMENT.canTransitionTo(OrderStatus.CANCELLED));
        assertTrue(OrderStatus.CONFIRMED.canTransitionTo(OrderStatus.CANCELLED));
        assertFalse(OrderStatus.CANCELLED.canTransitionTo(OrderStatus.CONFIRMED));
        assertFalse(OrderStatus.COMPLETED.canTransitionTo(OrderStatus.CANCELLED));
        assertTrue(OrderStatus.COMPLETED.isTerminal());
    }
}
```

---

# 5. Wrapper files and generated lock files

Copy wrapper files from the already verified `catalog-service` (or from the COMP-01 proof):

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

mkdir -p "$APP_ROOT/services/order-service/gradle/wrapper"
cp "$APP_ROOT/services/catalog-service/gradlew" "$APP_ROOT/services/order-service/gradlew"
cp "$APP_ROOT/services/catalog-service/gradlew.bat" "$APP_ROOT/services/order-service/gradlew.bat"
cp "$APP_ROOT/services/catalog-service/gradle/wrapper/gradle-wrapper.jar"    "$APP_ROOT/services/order-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/order-service/gradlew"
```

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

Generate and commit the lock files by running the first build with `--write-locks`:

```text
services/order-service/gradle.lockfile
services/order-service/settings-gradle.lockfile
```

---

# 6. Pre-build sanity checks

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/order-service/settings.gradle"
test -s "$APP_ROOT/services/order-service/build.gradle"
test -s "$APP_ROOT/services/order-service/src/main/resources/db/migration/V1__create_orders_schema.sql"
test -s "$APP_ROOT/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/order-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/order-service/settings.gradle"
grep -q "spring-boot-starter-flyway" "$APP_ROOT/gradle/libs.versions.toml"
```

If any `settings.gradle` is empty, Gradle will not load the version catalog or build-logic. All
`settings.gradle` files must be non-empty and use the exact content above.

---

# 7. Complete validation commands

Set Temurin 21 and run from the order-service directory:

```bash
WORKSPACE="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/order-service"

java -version
./gradlew --no-daemon --console=plain --version
./gradlew --no-daemon --console=plain --write-locks clean build
```

Ensure Docker is running before the test task because Testcontainers starts `postgres:18.7`.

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

OrderServiceIntegrationTests > getOrderAndCancelOrderWriteOutboxEventAndRespectState() PASSED
OrderServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
OrderServiceIntegrationTests > createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() PASSED
OrderStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED

> Task :check
> Task :build
> Task :jacocoTestReport

BUILD SUCCESSFUL
```

Run the repository root automation as well:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: both `catalog-service` and `order-service` build and test successfully.

## Manual local run and smoke test

Start PostgreSQL 18.7 locally:

```bash
docker run --rm -d --name ecom-order-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=orders \
  -e POSTGRES_USER=orders \
  -e POSTGRES_PASSWORD=orders \
  postgres:18.7
```

Run the service (terminal 1):

```bash
cd "$APP_ROOT/services/order-service"
./gradlew --no-daemon bootRun
```

Smoke test (terminal 2):

```bash
curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready

curl -i -X POST http://localhost:8080/v1/orders \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-order-001' \
  -H 'X-Correlation-Id: local-demo-1' \
  -d '{"customerRef":"cust_synthetic_001","currency":"USD","lines":[{"sku":"SKU-001","quantity":2,"unitPriceMinor":1299}]}'
```

Expected: HTTP `201`, `orderId` starting `ord_`, `status` `PENDING_PAYMENT`,
`totalAmountMinor` `2598`, response header `X-Correlation-Id: local-demo-1`.

Use the returned order ID for read and cancel:

```bash
curl -i http://localhost:8080/v1/orders/<ORDER_ID>

curl -i -X POST http://localhost:8080/v1/orders/<ORDER_ID>/cancel \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-cancel-001' \
  -H 'X-Correlation-Id: local-demo-2' \
  -d '{"reason":"CUSTOMER_REQUEST"}'
```

Verify outbox row in PostgreSQL:

```bash
docker exec -i ecom-order-postgres psql -U orders -d orders -c \
  "select event_type, aggregate_id, published_at from outbox order by created_at;"
```

Cleanup:

```bash
docker rm -f ecom-order-postgres
```

## Optional Docker build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/order-service/Dockerfile -t ecom-order-service:dev .
```

The `eclipse-temurin:21-jdk` / `eclipse-temurin:21-jre` tags are not yet digest-pinned; verify and
record image digests before treating Docker build as course evidence.

---

# 8. Reusable pattern for the remaining services

These are the remaining approved services and their ownership from the architecture documents.
Do not copy business logic between services; copy only build/config/health/error/test plumbing.

| Service | Store / migration | Package root | Key events / scope |
|---|---|---|---|
| `catalog-service` | DynamoDB table `ecom-catalog-<env>`; IaC + versioned data scripts, **no Flyway** | `com.example.ecommerce.catalog` | Next slice: Product API, DynamoDB conditional SKU uniqueness, outbox, product events `catalog.product.created/updated/archived.v1` |
| `inventory-service` | PostgreSQL `inventory`, Flyway | `com.example.ecommerce.inventory` | StockItem/Reservation; `inventory.stock.reserved/released/adjusted.v1`; row locks and idempotent commit/release |
| `payment-service` | PostgreSQL `payments`, Flyway | `com.example.ecommerce.payment` | Payment transaction ACL; `payments.payment.authorized/captured/failed/refunded.v1`; no card data |
| `invoice-service` | PostgreSQL `invoices` + S3-compatible object storage, Flyway | `com.example.ecommerce.invoice` | `invoices.invoice.upload_requested/processed/failed.v1`; presigned upload/download; no document bytes in DB |
| `audit-service` | PostgreSQL `audit` monthly partitions, Flyway | `com.example.ecommerce.audit` | Append-only `audit_records`; consumes all business topics; no write API |
| `notification-service` | PostgreSQL `notifications`, Flyway | `com.example.ecommerce.notification` | Delivery attempts/retries; `notifications.notification.sent/failed.v1`; synthetic contact table |
| `analytics-service` | PostgreSQL read models, Flyway | `com.example.ecommerce.analytics` | Read-only query API; Flink owns projections; no direct consumer in Flink profile |

## Step-by-step recipe for each new service

1. **Check dependencies first.** If a new library is needed, add its exact version/library alias
   to root `gradle/libs.versions.toml`. Do not hardcode versions in service `build.gradle`.
   Use tested versions from COMP-01 evidence; keep `candidate` rows honest until proven.
2. **Create service directory:**
   `services/<service-name>/src/main/java/com/example/ecommerce/<package>/`
   and `services/<service-name>/src/test/java/com/example/ecommerce/<package>/`.
3. **Copy wrapper files** (`gradlew`, `gradlew.bat`, `gradle/wrapper/gradle-wrapper.jar`,
   `gradle/wrapper/gradle-wrapper.properties`) from `catalog-service` or `order-service`.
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
5. **Copy `build.gradle` pattern** and keep the shared plugins:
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
   `ecom.spring-boot-conventions` already adds Spring WebMVC, Actuator, test starter, dependency
   locking, bootJar naming and disables the plain jar. `ecom.java-conventions` already adds Java 21
   toolchain, Checkstyle, JaCoCo, `-parameters`, `-Xlint:all -Werror`, and JUnit Platform.
6. **Reuse the service plumbing verbatim, changing package names only:**
   - `@SpringBootApplication` main class named `<Domain>ServiceApplication`
   - `CorrelationIdFilter` (accept valid `X-Correlation-Id`, generate UUID otherwise, put in MDC,
     echo response header)
   - `PlatformHealthController` (`/health/live`; `/health/ready` checks the service's real
     dependency — `SELECT 1` for PostgreSQL, DynamoDB/object-store check when added)
   - `ProblemDetailsExceptionHandler` with stable `code`, `correlationId`, validation `errors[]`
   - `ClockConfig` for injectable UTC timestamps
   - `application.yml` + `application-local.yml` with environment-variable overrides for
     connections/secrets; never commit real secrets
7. **PostgreSQL services:** include `spring-boot-starter-flyway`, `postgresql-jdbc`,
   `flyway-core`, `flyway-database-postgresql`; create `V1__...sql` under
   `src/main/resources/db/migration`; never share schemas/databases between services; always
   write outbox rows in the same transaction as the aggregate change.
8. **Tests:** use a real `postgres:18.7` Testcontainer (`testcontainers-postgresql` 2.0.5) with
   `@DynamicPropertySource`; test happy path, idempotency, validation/error Problem Details,
   state conflicts, outbox rows (`payload::jsonb`), health endpoints, then stop the container in
   `@AfterAll`. Do not place tests under `src/main/test`.
9. **Dockerfile:** copy the root `gradle`, `build-logic`, `config`, and only the new service
   directory; build `bootJar`; run as non-root UID `10001`; expose `8080`.
10. **Documentation:** add `services/<service-name>/README.md` with scope, manual local run,
    smoke commands and deferred items. Update root `README.md` / `docs/REPOSITORY_STRUCTURE.md`
    when new services are added (scripts auto-discover `services/*/gradlew`).
11. **Validation gate:** run `--write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`,
    `test-all.sh`; verify residual containers/volumes/networks are removed after Testcontainers;
    save evidence in workspace `07_TEST_EVIDENCE/` and update governance/lecture notes.
12. **Keep deferred items explicit.** Security (OAuth2 resource server, scopes, object-level
    authorization), event relay to Kafka/Confluent, cross-service saga calls, UI, cloud deployment
    and Docker digest pinning must be labelled as not implemented until their own bounded slices.

## Generic PostgreSQL service build dependencies template

Replace only the service-specific dependency list; keep shared plugins and versions:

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

## Generic PostgreSQL migration template

```sql
-- <service> owns this schema; never join or write another service's tables.
CREATE TABLE <aggregate_table> (
    id VARCHAR(64) PRIMARY KEY,
    -- aggregate fields and CHECK constraints here
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0
);

-- Add indexes/constraints matching the service access patterns.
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

## Next recommended order after this slice

1. `order-service` security slice: OAuth2 resource server/JWT validation, scopes, ownership checks.
2. `order-service` outbox Kafka relay + schema compatibility test with Kafka `4.4.0` / Spring Kafka `4.2.0`.
3. `inventory-service` reservation aggregate with PostgreSQL row locks and idempotent commit/release.
4. `payment-service` provider anti-corruption layer (synthetic sandbox only, no card data).
5. `audit-service` append-only consumer; then `invoice-service`, `notification-service`, `analytics-service`.
6. `catalog-service` product API with DynamoDB local/real access-pattern tests and outbox.
