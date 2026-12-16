# 08 — analytics-service — First Bounded Slice Full Reference

> **Reference order:** 08 of 08 (first-slice service references)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/08-ANALYTICS-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Service:** `analytics-service`
> **Slice:** First bounded slice (read-only analytics query API over PostgreSQL read models)
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
> **Predecessor:** `07-NOTIFICATION-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Successor:** first follow-up reference to create is `09-CATALOG-SERVICE_PRODUCT_API_FULL_REFERENCE.md` (see `SERVICE_REFERENCE_MAP.md`)
> **Purpose of this document:** provide the complete, self-contained implementation and validation reference for the Analytics bounded context read-only query service, including Flyway read-model schema, read endpoints, validation, Flink projection ownership boundary, file tree/status/purpose mapping, full code, tests and commands.
> **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.

This document is the complete implementation reference for the final approved service in the v1
eight-service set: **`analytics-service`**.

It follows the accepted architecture decisions:

- ADR-0001: Analytics is the eighth service in the v1 service set.
- ADR-0002 / DATA_OWNERSHIP: analytics owns PostgreSQL database `analytics` read models
  (`sales_daily`, `order_rate`, plus `failure_signals` for failure queries); Flyway owns schema.
- ADR-0016: Flink jobs own projection writes; `analytics-service` is read-only and is not a Kafka
  consumer in the Flink profile. This slice does not claim Flink jobs are implemented.
- API inventory: `GET /v1/analytics/sales-summary`, `GET /v1/analytics/order-rate`,
  `GET /v1/analytics/failures`; read-only API, no write endpoint.
- ADR-0014: independent service Gradle build using shared `build-logic/` and
  `gradle/libs.versions.toml`.

The complete code was validated in a temporary copy containing all seven previous services plus
the new `analytics-service`:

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
BUILD SUCCESSFUL in 11s
14 actionable tasks: 10 executed, 4 up-to-date

AnalyticsServiceIntegrationTests > readOnlyAnalyticsQueriesReturnAggregatedReadModels() PASSED
AnalyticsServiceIntegrationTests > emptyReadModelsReturnZeroTotals() PASSED
AnalyticsServiceIntegrationTests > validationNoWriteEndpointsAndHealthContractsWork() PASSED
```

Also validated at repository root for all eight services:

```text
./scripts/verify-wrappers.sh   -> OK for all 8 services
./scripts/build-all.sh         -> BUILD SUCCESSFUL for all 8 services
```

## Start here — real-life analogy, why it matters, and numbered visual map (reference 08)

**Analogy in plain words:** Three shop clerks write summary numbers on whiteboards (sales per day, orders per minute, failure reasons). The manager reads the whiteboards through a glass window and never writes on them. A separate cook (Flink, future slice) will be the only writer.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Whiteboards | **sales_daily, order_rate, failure_signals read-model tables** | Pre-aggregated data for fast dashboard queries. | Heavy live queries over transactional DBs. |
| Glass read-only window | **GET-only analytics API** | Manager can query aggregates but cannot mutate read models. | Reports corrupted via API. |
| Separate cook | **Flink jobs deferred to later slice; tests seed tables via JDBC** | Keeps projection pipeline boundary explicit. | False claim that Flink is implemented. |
| Currency/date/range rules | **validated filters (ISO dates, 3-letter currency, bounded ranges)** | Predictable bounds protect DB and users. | Invalid/unbounded queries. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply analytics files and V1 read-model migration. | Creates tables and read-only query service. | Build passes; tables exist. |
| 2 | Run AnalyticsServiceIntegrationTests with real PostgreSQL 18.7. | Proves aggregations, validation, no-write boundary and health contracts. | 3 analytics tests PASSED. |
| 3 | Seed sample rows and query sales/order-rate/failures. | Shows real HTTP output matches table data. | Totals/days/buckets match seeded rows. |
| 4 | Verify Flink boundary is documented, not pretended. | Prevents misrepresenting seeded data as Flink output. | Readme/tests state Flink deferred. |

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
    S1["1. Validate query parameters (ISO date/currency/range)"]:::security
    S2["2. Repository queries read-model tables"]:::data
    S3["3. Aggregate response totals/buckets/signals"]:::step
    S4["4. Empty ranges return zero totals cleanly"]:::verify
    S5["5. Write endpoints rejected; health checks pass"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Important implementation notes (validated)

1. **No new shared version catalog entries are needed** for analytics-service. It uses the same
   PostgreSQL JDBC, Flyway starter, Validation and Testcontainers aliases already present.
2. **Read-only service:** no HTTP write endpoints; POST/PUT/DELETE to analytics paths return
   `405 Method Not Allowed`. No outbox, no Kafka producer/consumer, no repository write methods.
3. **Explicit Flink boundary:** in the target architecture Flink jobs (`sales-daily-v1`,
   `order-rate-v1`, `failure-signals-v1`) write the read-model tables. This slice provides the
   Flyway-managed read-model schema and read API; tests insert synthetic projection rows via
   `JdbcTemplate` to simulate Flink output. Flink job code/deployment is deferred and not claimed.
4. **Read-model schema:** `sales_daily(day, currency, order_count, gross_minor, updated_at)` with
   PK `(day, currency)` and currency CHECK; `order_rate(minute, order_count, updated_at)` with PK
   `minute`; `failure_signals(day, source, reason_code, failure_count, updated_at)` with source
   CHECK `PAYMENT|INVOICE|INVENTORY` and PK `(day, source, reason_code)`.
5. **Sales summary validation:** requires `from`/`to` ISO dates (inclusive), `currency` exactly
   3 uppercase letters; rejects invalid date order and ranges over 366 days with `400
   INVALID_REQUEST`; returns day rows plus totals for the requested currency only.
6. **Order-rate validation:** requires `from`/`to` ISO-8601 instants; rejects `from > to` and
   ranges over 7 days with `400 INVALID_REQUEST`; returns ordered minute buckets and total count.
7. **Failures validation:** requires `from`/`to` ISO dates; optional `source` accepts
   `PAYMENT`, `INVOICE`, `INVENTORY` case-insensitively and normalizes to uppercase; invalid
   source/date/range returns `400 INVALID_REQUEST`.
8. **Empty read models** return `200` with zero totals and empty lists (no 404).
9. **Use `./gradlew bootRun`, not `./gradlew run`.** Testcontainers tests require Docker running.
10. **`-Xlint:all -Werror` and Checkstyle are active:** tests have no unused imports.
11. **Do not create tests under `src/main/test`.** Correct source set is `src/test/java`.

## Scope of this first analytics slice

Implemented:

- `GET /v1/analytics/sales-summary?from=&to=&currency=` — day rows + total order count/gross minor
  for currency.
- `GET /v1/analytics/order-rate?from=&to=` — ordered minute buckets + total order count.
- `GET /v1/analytics/failures?from=&to=&source=` — failure signals + total failures with optional
  source filter.
- PostgreSQL read-model Flyway schema (`sales_daily`, `order_rate`, `failure_signals`).
- Read-only controller/service/repository; no write API/outbox/Kafka.
- RFC 9457 Problem Details with stable codes and correlation ID; `/health/live`, DB-backed
  `/health/ready`, `/actuator/info`.
- Integration tests with real PostgreSQL 18.7 Testcontainer, synthetic projection inserts, empty
  read-model behavior, validation failures, 405 write-attempt proof and health contracts.
- Dockerfile, service README, wrapper checksum and root build scripts compatibility.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- OAuth2 resource-server/JWT security and `analytics.read` scope enforcement.
- Flink job implementation/deployment (`sales-daily-v1`, `order-rate-v1`, `failure-signals-v1`) and
  checkpointing/watermark/late-data handling.
- Projection rebuild/replay operations, scheduled reconciliation, retention/cleanup.
- `analytics.sales.aggregated.v1` derived topic (optional in v1) and outbox publishing.
- Additional filters/dimensions/pagination, CSV/export endpoints, dashboards, cloud deployment and
  Docker image digest pinning.

## Absolute base path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All files below are under `$APP_ROOT`. Every file heading shows both the full relative path from
the workspace root and the path relative to the application repository root.

## File tree (new/updated files for this slice, with status)

Status legend: `NEW` = created by this reference; `UPDATED` = existing file changed by this
reference; `COPIED` = binary/script copied from a verified service; `GENERATED` = generated by
Gradle `--write-locks`; `REFERENCE CHECK` = no change expected.

```text
04_APPLICATION/ecommerce-platform/
├── gradle/
│   └── libs.versions.toml                         # REFERENCE CHECK (no analytics-specific changes)
└── services/
    └── analytics-service/
        ├── Dockerfile                             # NEW
        ├── README.md                              # NEW
        ├── build.gradle                           # NEW
        ├── gradle/
        │   └── wrapper/
        │       ├── gradle-wrapper.jar             # COPIED from existing verified service
        │       └── gradle-wrapper.properties      # NEW
        ├── gradlew                                # COPIED from existing verified service
        ├── gradlew.bat                            # COPIED from existing verified service
        ├── settings.gradle                        # NEW
        ├── src/
        │   ├── main/
        │   │   ├── java/com/example/ecommerce/analytics/
        │   │   │   ├── AnalyticsServiceApplication.java                    # NEW
        │   │   │   ├── api/
        │   │   │   │   ├── AnalyticsController.java                        # NEW
        │   │   │   │   ├── FailuresResponse.java                           # NEW
        │   │   │   │   ├── OrderRateResponse.java                          # NEW
        │   │   │   │   ├── ProblemDetailsExceptionHandler.java             # NEW
        │   │   │   │   └── SalesSummaryResponse.java                       # NEW
        │   │   │   ├── domain/
        │   │   │   │   ├── FailureSignal.java                              # NEW
        │   │   │   │   ├── OrderRateBucket.java                            # NEW
        │   │   │   │   └── SalesDaily.java                                 # NEW
        │   │   │   ├── repository/
        │   │   │   │   ├── AnalyticsRepository.java                        # NEW
        │   │   │   │   └── JdbcAnalyticsRepository.java                    # NEW
        │   │   │   ├── service/
        │   │   │   │   └── AnalyticsQueryService.java                      # NEW
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java                        # NEW
        │   │   │       └── PlatformHealthController.java                   # NEW
        │   │   └── resources/
        │   │       ├── application-local.yml                               # NEW
        │   │       ├── application.yml                                     # NEW
        │   │       └── db/migration/
        │   │           └── V1__create_analytics_read_models.sql            # NEW
        │   └── test/
        │       └── java/com/example/ecommerce/analytics/
        │           └── AnalyticsServiceIntegrationTests.java               # NEW
        ├── gradle.lockfile                        # GENERATED by --write-locks
        └── settings-gradle.lockfile               # GENERATED by --write-locks
```

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | REFERENCE CHECK (no change for analytics) | Shared version catalog; no analytics-specific dependency additions required beyond existing PostgreSQL/Flyway/Testcontainers entries. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/settings.gradle` | NEW | Independent service build settings; includes shared build-logic and loads root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/build.gradle` | NEW | Service dependencies and shared convention plugins (Java 21, Spring Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 distribution URL and verified SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/Dockerfile` | NEW | Multi-stage root-context container build; runs Spring Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/README.md` | NEW | Service scope, explicit Flink boundary, read API, local PostgreSQL/seed/query commands and deferred items. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/application.yml` | NEW | Base config: datasource env overrides, Flyway, Actuator health/info exposure. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/db/migration/V1__create_analytics_read_models.sql` | NEW | Flyway schema for Flink-owned read models: sales_daily, order_rate, failure_signals with constraints/indexes; no write API. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/AnalyticsServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/CorrelationIdFilter.java` | NEW | Accepts/validates X-Correlation-Id or generates UUID; propagates MDC and echoes response header. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/PlatformHealthController.java` | NEW | Exposes /health/live and DB-backed /health/ready endpoints. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/SalesDaily.java` | NEW | Read-model record for daily sales projection row. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/OrderRateBucket.java` | NEW | Read-model record for minute order-rate projection bucket. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/FailureSignal.java` | NEW | Read-model record for failure-signal projection row. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/repository/AnalyticsRepository.java` | NEW | Read-only persistence port for sales/order-rate/failure projections. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/repository/JdbcAnalyticsRepository.java` | NEW | JDBC read-only queries with date/time range and optional source/currency filters; no write methods. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/SalesSummaryResponse.java` | NEW | Sales-summary response DTO with day rows and totals for one currency. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/OrderRateResponse.java` | NEW | Order-rate response DTO with time buckets and total count. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/FailuresResponse.java` | NEW | Failures response DTO with signal rows and total failures. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/AnalyticsController.java` | NEW | Read-only REST controller for sales-summary, order-rate and failures endpoints; no write methods. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper for missing params, invalid params and validation errors. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/service/AnalyticsQueryService.java` | NEW | Read-only query validation (date/time ranges, currency/source), bounded ranges and projection queries. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/src/test/java/com/example/ecommerce/analytics/AnalyticsServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 Testcontainer: seeded projection queries, empty zeros, validation, 405 no-write proof and health contracts. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradlew` | COPIED | Gradle wrapper Unix script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar copied from an existing verified service (binary, not pasted). |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/gradle.lockfile` | GENERATED | Generated and committed dependency lock file produced by --write-locks. |
| `04_APPLICATION/ecommerce-platform/services/analytics-service/settings-gradle.lockfile` | GENERATED | Generated and committed settings/buildscript lock file produced by --write-locks. |

`build-logic/` plugins, `config/checkstyle/checkstyle.xml` and root scripts do **not** need code
changes for this slice; scripts auto-discover `services/*/gradlew`.

---

# 2. Shared version catalog check

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full path from application repository root:
`gradle/libs.versions.toml`

No analytics-specific additions are required; verify the catalog matches this content:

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

# 3. analytics-service build and runtime files

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/settings.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/settings.gradle`

Full path from application repository root:
`services/analytics-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'analytics-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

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
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/gradle/wrapper/gradle-wrapper.properties`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/gradle/wrapper/gradle-wrapper.properties`

Full path from application repository root:
`services/analytics-service/gradle/wrapper/gradle-wrapper.properties`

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

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/Dockerfile`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/Dockerfile`

Full path from application repository root:
`services/analytics-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/analytics-service/Dockerfile -t ecom-analytics-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/analytics-service services/analytics-service
RUN chmod +x services/analytics-service/gradlew \
    && cd services/analytics-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/analytics-service/build/libs/analytics-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/README.md`

Full path from application repository root:
`services/analytics-service/README.md`

```markdown
# analytics-service — Analytics bounded context

First bounded implementation slice for Analytics as a **read-only query service** over PostgreSQL
read models.

## Flink boundary (important)

`analytics-service` is NOT the projection writer and is NOT a Kafka consumer in the Flink profile.
Flink jobs (`sales-daily-v1`, `order-rate-v1`, `failure-signals-v1`) own projection writes to the
read-model tables in the production target architecture (ADR-0016). This slice provides:

- Flyway-managed read-model schema (`sales_daily`, `order_rate`, `failure_signals`)
- read-only query API
- integration tests that insert synthetic projection rows directly to simulate Flink output
- no HTTP write API, no outbox, no Kafka producer/consumer

The Flink job implementation and deployment are a separate streaming slice and are not claimed as
implemented here.

## Read API

- `GET /v1/analytics/sales-summary?from=YYYY-MM-DD&to=YYYY-MM-DD&currency=USD`
- `GET /v1/analytics/order-rate?from=ISO-INSTANT&to=ISO-INSTANT`
- `GET /v1/analytics/failures?from=YYYY-MM-DD&to=YYYY-MM-DD&source=PAYMENT`
  (`source` optional: `PAYMENT`, `INVOICE`, `INVENTORY`)

All endpoints are read-only; `POST`/`PUT`/`DELETE` on these paths return `405`. Out of scope:
OAuth2/JWT security (`analytics.read` scope), Flink job code, Kafka consumption, scheduled
projection rebuild, list pagination beyond bounded date/time ranges, cloud deployment and Docker
image digest pinning.

## Local PostgreSQL

```bash
docker run --rm -d --name ecom-analytics-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=analytics -e POSTGRES_USER=analytics -e POSTGRES_PASSWORD=analytics \
  postgres:18.7
```

Run:

```bash
cd services/analytics-service
DB_URL=jdbc:postgresql://localhost:5432/analytics \
DB_USERNAME=analytics \
DB_PASSWORD=analytics \
./gradlew --no-daemon bootRun
```

Seed synthetic read-model rows with SQL (simulating Flink output) and query:

```bash
docker exec -i ecom-analytics-postgres psql -U analytics -d analytics <<'SQL'
INSERT INTO sales_daily(day, currency, order_count, gross_minor, updated_at)
VALUES ('2026-12-15','USD',3,7500,TIMESTAMPTZ '2026-12-15T12:00:00Z');
INSERT INTO order_rate(minute, order_count, updated_at)
VALUES (TIMESTAMPTZ '2026-12-15T12:00:00Z',3,TIMESTAMPTZ '2026-12-15T12:01:00Z');
INSERT INTO failure_signals(day, source, reason_code, failure_count, updated_at)
VALUES ('2026-12-15','PAYMENT','PROVIDER_DECLINED',1,TIMESTAMPTZ '2026-12-15T12:02:00Z');
SQL

curl -i 'http://localhost:8080/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=USD'
curl -i 'http://localhost:8080/v1/analytics/order-rate?from=2026-12-15T11:00:00Z&to=2026-12-15T13:00:00Z'
curl -i 'http://localhost:8080/v1/analytics/failures?from=2026-12-15&to=2026-12-15&source=PAYMENT'
```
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
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/application-local.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/application-local.yml`

Full path from application repository root:
`services/analytics-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/db/migration/V1__create_analytics_read_models.sql`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/resources/db/migration/V1__create_analytics_read_models.sql`

Full path from application repository root:
`services/analytics-service/src/main/resources/db/migration/V1__create_analytics_read_models.sql`

```sql
-- Analytics read models are written by Flink jobs in the target architecture (ADR-0016).
-- analytics-service only reads these tables; there is no write API in this service.

CREATE TABLE sales_daily (
    day DATE NOT NULL,
    currency CHAR(3) NOT NULL,
    order_count BIGINT NOT NULL CHECK (order_count >= 0),
    gross_minor BIGINT NOT NULL CHECK (gross_minor >= 0),
    updated_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (day, currency),
    CONSTRAINT ck_sales_daily_currency CHECK (currency ~ '^[A-Z]{3}$')
);

CREATE INDEX idx_sales_daily_currency_day ON sales_daily (currency, day);

CREATE TABLE order_rate (
    minute TIMESTAMPTZ NOT NULL PRIMARY KEY,
    order_count BIGINT NOT NULL CHECK (order_count >= 0),
    updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE failure_signals (
    day DATE NOT NULL,
    source VARCHAR(32) NOT NULL,
    reason_code VARCHAR(64) NOT NULL,
    failure_count BIGINT NOT NULL CHECK (failure_count >= 0),
    updated_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (day, source, reason_code),
    CONSTRAINT ck_failure_source CHECK (source IN ('PAYMENT', 'INVOICE', 'INVENTORY'))
);

CREATE INDEX idx_failure_signals_day ON failure_signals (day);
```

---

# 4. Main Java source files

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/AnalyticsServiceApplication.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/AnalyticsServiceApplication.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/AnalyticsServiceApplication.java`

```java
package com.example.ecommerce.analytics;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class AnalyticsServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(AnalyticsServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/AnalyticsController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/AnalyticsController.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/AnalyticsController.java`

```java
package com.example.ecommerce.analytics.api;

import com.example.ecommerce.analytics.service.AnalyticsQueryService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/analytics")
public class AnalyticsController {
    private final AnalyticsQueryService queryService;

    public AnalyticsController(AnalyticsQueryService queryService) {
        this.queryService = queryService;
    }

    @GetMapping("/sales-summary")
    public SalesSummaryResponse salesSummary(
            @RequestParam("from") String from,
            @RequestParam("to") String to,
            @RequestParam("currency") String currency) {
        return queryService.salesSummary(from, to, currency);
    }

    @GetMapping("/order-rate")
    public OrderRateResponse orderRate(
            @RequestParam("from") String from,
            @RequestParam("to") String to) {
        return queryService.orderRate(from, to);
    }

    @GetMapping("/failures")
    public FailuresResponse failures(
            @RequestParam("from") String from,
            @RequestParam("to") String to,
            @RequestParam(value = "source", required = false) String source) {
        return queryService.failures(from, to, source);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/FailuresResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/FailuresResponse.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/FailuresResponse.java`

```java
package com.example.ecommerce.analytics.api;

import com.example.ecommerce.analytics.domain.FailureSignal;

import java.time.LocalDate;
import java.util.List;

public record FailuresResponse(
        LocalDate from,
        LocalDate to,
        String source,
        long totalFailures,
        List<Signal> signals) {

    public static FailuresResponse from(
            LocalDate from, LocalDate to, String source, List<FailureSignal> rows) {
        long total = rows.stream().mapToLong(FailureSignal::failureCount).sum();
        return new FailuresResponse(
                from, to, source, total,
                rows.stream().map(Signal::from).toList());
    }

    public record Signal(LocalDate day, String source, String reasonCode, long failureCount) {
        static Signal from(FailureSignal row) {
            return new Signal(row.day(), row.source(), row.reasonCode(), row.failureCount());
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/OrderRateResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/OrderRateResponse.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/OrderRateResponse.java`

```java
package com.example.ecommerce.analytics.api;

import com.example.ecommerce.analytics.domain.OrderRateBucket;

import java.time.Instant;
import java.util.List;

public record OrderRateResponse(
        Instant from,
        Instant to,
        long totalOrderCount,
        List<Bucket> buckets) {

    public static OrderRateResponse from(Instant from, Instant to, List<OrderRateBucket> rows) {
        long total = rows.stream().mapToLong(OrderRateBucket::orderCount).sum();
        return new OrderRateResponse(
                from, to, total,
                rows.stream().map(bucket -> new Bucket(bucket.minute(), bucket.orderCount())).toList());
    }

    public record Bucket(Instant minute, long orderCount) {
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/ProblemDetailsExceptionHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/ProblemDetailsExceptionHandler.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.analytics.api;

import com.example.ecommerce.analytics.web.CorrelationIdFilter;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

import java.net.URI;

@RestControllerAdvice
public class ProblemDetailsExceptionHandler {
    @ExceptionHandler(MissingServletRequestParameterException.class)
    ProblemDetail handleMissingParameter(
            MissingServletRequestParameterException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Missing required query parameter", "MISSING_PARAMETER",
                ex.getMessage(), request);
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    ProblemDetail handleTypeMismatch(MethodArgumentTypeMismatchException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid query parameter", "INVALID_REQUEST",
                "Invalid value for parameter " + ex.getName(), request);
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

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/SalesSummaryResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/SalesSummaryResponse.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/api/SalesSummaryResponse.java`

```java
package com.example.ecommerce.analytics.api;

import com.example.ecommerce.analytics.domain.SalesDaily;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

public record SalesSummaryResponse(
        LocalDate from,
        LocalDate to,
        String currency,
        long totalOrderCount,
        long totalGrossMinor,
        List<DaySales> days) {

    public static SalesSummaryResponse from(
            LocalDate from, LocalDate to, String currency, List<SalesDaily> rows) {
        long totalOrders = rows.stream().mapToLong(SalesDaily::orderCount).sum();
        long totalGross = rows.stream().mapToLong(SalesDaily::grossMinor).sum();
        return new SalesSummaryResponse(
                from, to, currency, totalOrders, totalGross,
                rows.stream().map(DaySales::from).toList());
    }

    public record DaySales(LocalDate day, String currency, long orderCount, long grossMinor, Instant updatedAt) {
        static DaySales from(SalesDaily row) {
            return new DaySales(row.day(), row.currency(), row.orderCount(), row.grossMinor(), row.updatedAt());
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/FailureSignal.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/FailureSignal.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/FailureSignal.java`

```java
package com.example.ecommerce.analytics.domain;

import java.time.Instant;
import java.time.LocalDate;

public record FailureSignal(
        LocalDate day,
        String source,
        String reasonCode,
        long failureCount,
        Instant updatedAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/OrderRateBucket.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/OrderRateBucket.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/OrderRateBucket.java`

```java
package com.example.ecommerce.analytics.domain;

import java.time.Instant;

public record OrderRateBucket(Instant minute, long orderCount, Instant updatedAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/SalesDaily.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/SalesDaily.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/domain/SalesDaily.java`

```java
package com.example.ecommerce.analytics.domain;

import java.time.Instant;
import java.time.LocalDate;

public record SalesDaily(
        LocalDate day,
        String currency,
        long orderCount,
        long grossMinor,
        Instant updatedAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/repository/AnalyticsRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/repository/AnalyticsRepository.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/repository/AnalyticsRepository.java`

```java
package com.example.ecommerce.analytics.repository;

import com.example.ecommerce.analytics.domain.FailureSignal;
import com.example.ecommerce.analytics.domain.OrderRateBucket;
import com.example.ecommerce.analytics.domain.SalesDaily;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

public interface AnalyticsRepository {
    List<SalesDaily> findSales(LocalDate from, LocalDate to, String currency);

    List<OrderRateBucket> findOrderRate(Instant from, Instant to);

    List<FailureSignal> findFailures(LocalDate from, LocalDate to, String source);
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/repository/JdbcAnalyticsRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/repository/JdbcAnalyticsRepository.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/repository/JdbcAnalyticsRepository.java`

```java
package com.example.ecommerce.analytics.repository;

import com.example.ecommerce.analytics.domain.FailureSignal;
import com.example.ecommerce.analytics.domain.OrderRateBucket;
import com.example.ecommerce.analytics.domain.SalesDaily;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;

@Repository
public class JdbcAnalyticsRepository implements AnalyticsRepository {
    private final JdbcTemplate jdbcTemplate;

    public JdbcAnalyticsRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public List<SalesDaily> findSales(LocalDate from, LocalDate to, String currency) {
        return jdbcTemplate.query("""
                        SELECT day, currency, order_count, gross_minor, updated_at
                        FROM sales_daily
                        WHERE day >= ? AND day <= ? AND currency = ?
                        ORDER BY day ASC
                        """,
                (rs, rowNum) -> mapSales(rs),
                from, to, currency);
    }

    @Override
    public List<OrderRateBucket> findOrderRate(Instant from, Instant to) {
        return jdbcTemplate.query("""
                        SELECT minute, order_count, updated_at
                        FROM order_rate
                        WHERE minute >= ? AND minute <= ?
                        ORDER BY minute ASC
                        """,
                (rs, rowNum) -> new OrderRateBucket(
                        toInstant(rs.getObject("minute", OffsetDateTime.class)),
                        rs.getLong("order_count"),
                        toInstant(rs.getObject("updated_at", OffsetDateTime.class))),
                toOffsetDateTime(from), toOffsetDateTime(to));
    }

    @Override
    public List<FailureSignal> findFailures(LocalDate from, LocalDate to, String source) {
        StringBuilder sql = new StringBuilder("""
                SELECT day, source, reason_code, failure_count, updated_at
                FROM failure_signals
                WHERE day >= ? AND day <= ?
                """);
        List<Object> args = new ArrayList<>();
        args.add(from);
        args.add(to);
        if (source != null) {
            sql.append(" AND source = ?");
            args.add(source);
        }
        sql.append(" ORDER BY day ASC, source ASC, reason_code ASC");
        return jdbcTemplate.query(sql.toString(), (rs, rowNum) -> mapFailure(rs), args.toArray());
    }

    private static SalesDaily mapSales(ResultSet rs) throws SQLException {
        return new SalesDaily(
                rs.getObject("day", LocalDate.class),
                rs.getString("currency"),
                rs.getLong("order_count"),
                rs.getLong("gross_minor"),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)));
    }

    private static FailureSignal mapFailure(ResultSet rs) throws SQLException {
        return new FailureSignal(
                rs.getObject("day", LocalDate.class),
                rs.getString("source"),
                rs.getString("reason_code"),
                rs.getLong("failure_count"),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/service/AnalyticsQueryService.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/service/AnalyticsQueryService.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/service/AnalyticsQueryService.java`

```java
package com.example.ecommerce.analytics.service;

import com.example.ecommerce.analytics.api.FailuresResponse;
import com.example.ecommerce.analytics.api.OrderRateResponse;
import com.example.ecommerce.analytics.api.SalesSummaryResponse;
import com.example.ecommerce.analytics.domain.FailureSignal;
import com.example.ecommerce.analytics.domain.OrderRateBucket;
import com.example.ecommerce.analytics.domain.SalesDaily;
import com.example.ecommerce.analytics.repository.AnalyticsRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;

@Service
public class AnalyticsQueryService {
    private static final Pattern CURRENCY_PATTERN = Pattern.compile("^[A-Z]{3}$");
    private static final Set<String> FAILURE_SOURCES = Set.of("PAYMENT", "INVOICE", "INVENTORY");
    private static final int MAX_DAYS = 366;
    private static final Duration MAX_ORDER_RATE_RANGE = Duration.ofDays(7);

    private final AnalyticsRepository repository;

    public AnalyticsQueryService(AnalyticsRepository repository) {
        this.repository = repository;
    }

    @Transactional(readOnly = true)
    public SalesSummaryResponse salesSummary(String fromRaw, String toRaw, String currencyRaw) {
        LocalDate from = parseDate(fromRaw, "from");
        LocalDate to = parseDate(toRaw, "to");
        validateDateRange(from, to);
        String currency = requireNonBlank(currencyRaw, "currency");
        if (!CURRENCY_PATTERN.matcher(currency).matches()) {
            throw new IllegalArgumentException("currency must be a 3-letter ISO-4217 code");
        }
        List<SalesDaily> rows = repository.findSales(from, to, currency);
        return SalesSummaryResponse.from(from, to, currency, rows);
    }

    @Transactional(readOnly = true)
    public OrderRateResponse orderRate(String fromRaw, String toRaw) {
        Instant from = parseInstant(fromRaw, "from");
        Instant to = parseInstant(toRaw, "to");
        if (from.isAfter(to)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        if (Duration.between(from, to).compareTo(MAX_ORDER_RATE_RANGE) > 0) {
            throw new IllegalArgumentException("order-rate range must not exceed 7 days");
        }
        List<OrderRateBucket> rows = repository.findOrderRate(from, to);
        return OrderRateResponse.from(from, to, rows);
    }

    @Transactional(readOnly = true)
    public FailuresResponse failures(String fromRaw, String toRaw, String sourceRaw) {
        LocalDate from = parseDate(fromRaw, "from");
        LocalDate to = parseDate(toRaw, "to");
        validateDateRange(from, to);
        String source = null;
        if (StringUtils.hasText(sourceRaw)) {
            source = sourceRaw.trim().toUpperCase(Locale.ROOT);
            if (!FAILURE_SOURCES.contains(source)) {
                throw new IllegalArgumentException("source must be one of PAYMENT, INVOICE, INVENTORY");
            }
        }
        List<FailureSignal> rows = repository.findFailures(from, to, source);
        return FailuresResponse.from(from, to, source, rows);
    }

    private static void validateDateRange(LocalDate from, LocalDate to) {
        if (from.isAfter(to)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        if (Duration.between(from.atStartOfDay(), to.plusDays(1).atStartOfDay()).toDays() > MAX_DAYS) {
            throw new IllegalArgumentException("date range must not exceed " + MAX_DAYS + " days");
        }
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static LocalDate parseDate(String value, String name) {
        String trimmed = requireNonBlank(value, name);
        try {
            return LocalDate.parse(trimmed);
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO date (YYYY-MM-DD)", ex);
        }
    }

    private static Instant parseInstant(String value, String name) {
        String trimmed = requireNonBlank(value, name);
        try {
            return Instant.parse(trimmed);
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO-8601 instant", ex);
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/CorrelationIdFilter.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/CorrelationIdFilter.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.analytics.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/PlatformHealthController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/PlatformHealthController.java`

Full path from application repository root:
`services/analytics-service/src/main/java/com/example/ecommerce/analytics/web/PlatformHealthController.java`

```java
package com.example.ecommerce.analytics.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/analytics-service/src/test/java/com/example/ecommerce/analytics/AnalyticsServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/analytics-service/src/test/java/com/example/ecommerce/analytics/AnalyticsServiceIntegrationTests.java`

Full path from application repository root:
`services/analytics-service/src/test/java/com/example/ecommerce/analytics/AnalyticsServiceIntegrationTests.java`

```java
package com.example.ecommerce.analytics;

import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeEach;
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
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class AnalyticsServiceIntegrationTests {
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
                    .timeout(Duration.ofSeconds(5));
            if ("POST".equals(method)) {
                builder.POST(HttpRequest.BodyPublishers.ofString("{}"));
            } else if ("PUT".equals(method)) {
                builder.PUT(HttpRequest.BodyPublishers.ofString("{}"));
            } else {
                builder.DELETE();
            }
            HttpResponse<String> response = client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
            assertEquals(405, response.statusCode(), method + " body=" + response.body());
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

    private HttpResponse<String> get(String path) throws Exception {
        return client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build(), HttpResponse.BodyHandlers.ofString());
    }
}
```

---

# 6. Wrapper files and generated lock files

Copy wrapper files from an existing verified service:

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"

mkdir -p "$APP_ROOT/services/analytics-service/gradle/wrapper"
cp "$APP_ROOT/services/notification-service/gradlew" "$APP_ROOT/services/analytics-service/gradlew"
cp "$APP_ROOT/services/notification-service/gradlew.bat" "$APP_ROOT/services/analytics-service/gradlew.bat"
cp "$APP_ROOT/services/notification-service/gradle/wrapper/gradle-wrapper.jar" \
   "$APP_ROOT/services/analytics-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/analytics-service/gradlew"
```

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

Generate and commit lock files by running the first build with `--write-locks`:

```text
services/analytics-service/gradle.lockfile
services/analytics-service/settings-gradle.lockfile
```

---

# 7. Pre-build sanity checks

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/analytics-service/settings.gradle"
test -s "$APP_ROOT/services/analytics-service/build.gradle"
test -s "$APP_ROOT/services/analytics-service/src/main/resources/db/migration/V1__create_analytics_read_models.sql"
test -s "$APP_ROOT/services/analytics-service/src/test/java/com/example/ecommerce/analytics/AnalyticsServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/analytics-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/analytics-service/settings.gradle"
grep -q "spring-boot-starter-flyway" "$APP_ROOT/gradle/libs.versions.toml"
```

All `settings.gradle` files must be non-empty. Do not create tests under `src/main/test`.

---

# 8. Complete validation commands

Set Temurin 21 and run from the analytics-service directory:

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/analytics-service"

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

AnalyticsServiceIntegrationTests > readOnlyAnalyticsQueriesReturnAggregatedReadModels() PASSED
AnalyticsServiceIntegrationTests > emptyReadModelsReturnZeroTotals() PASSED
AnalyticsServiceIntegrationTests > validationNoWriteEndpointsAndHealthContractsWork() PASSED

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

Expected: all eight services build and test successfully.

## Manual local run and smoke test

Start PostgreSQL 18.7 for analytics:

```bash
docker run --rm -d --name ecom-analytics-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=analytics -e POSTGRES_USER=analytics -e POSTGRES_PASSWORD=analytics \
  postgres:18.7
```

Run service (terminal 1):

```bash
cd "$APP_ROOT/services/analytics-service"
DB_URL=jdbc:postgresql://localhost:5432/analytics \
DB_USERNAME=analytics \
DB_PASSWORD=analytics \
./gradlew --no-daemon bootRun
```

Seed synthetic read-model rows (simulating Flink output) and query from another terminal:

```bash
docker exec -i ecom-analytics-postgres psql -U analytics -d analytics <<'SQL'
INSERT INTO sales_daily(day, currency, order_count, gross_minor, updated_at)
VALUES ('2026-12-15','USD',3,7500,TIMESTAMPTZ '2026-12-15T12:00:00Z');
INSERT INTO order_rate(minute, order_count, updated_at)
VALUES (TIMESTAMPTZ '2026-12-15T12:00:00Z',3,TIMESTAMPTZ '2026-12-15T12:01:00Z');
INSERT INTO failure_signals(day, source, reason_code, failure_count, updated_at)
VALUES ('2026-12-15','PAYMENT','PROVIDER_DECLINED',1,TIMESTAMPTZ '2026-12-15T12:02:00Z');
SQL

curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready
curl -i 'http://localhost:8080/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=USD'
curl -i 'http://localhost:8080/v1/analytics/order-rate?from=2026-12-15T11:00:00Z&to=2026-12-15T13:00:00Z'
curl -i 'http://localhost:8080/v1/analytics/failures?from=2026-12-15&to=2026-12-15&source=PAYMENT'
```

Expected: totals/rows match seeded values; invalid params return 400 Problem Details; write HTTP
methods return 405.

Cleanup:

```bash
docker rm -f ecom-analytics-postgres
```

## Optional Docker build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/analytics-service/Dockerfile -t ecom-analytics-service:dev .
```

Temurin image tags are not yet digest-pinned; verify and record digests before treating Docker build
as course evidence.

---

# 9. Final service status and follow-up queue

All eight approved services now have first-slice references:

| Order | Service | Reference document | Flink/other boundary notes |
|---:|---|---|---|
| 01 | `catalog-service` | `01-CATALOG-SERVICE_REPO-01_BOOTSTRAP_FULL_REFERENCE.md` | Bootstrap only; product API/DynamoDB/outbox next follow-up slice |
| 02 | `order-service` | `02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | Security/Kafka relay/list/history deferred |
| 03 | `inventory-service` | `03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | Security/expiry worker/Kafka relay deferred |
| 04 | `payment-service` | `04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | Real provider sandbox/security/Kafka relay deferred |
| 05 | `invoice-service` | `05-INVOICE-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | Security/list/storage-event/malware scan/Kafka relay deferred |
| 06 | `audit-service` | `06-AUDIT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | Security/Kafka listener/partition maintenance/archive deferred |
| 07 | `notification-service` | `07-NOTIFICATION-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | Security/Kafka listener/retry DLQ/real email provider deferred |
| 08 | `analytics-service` | `08-ANALYTICS-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | **This reference:** read-only API + Flyway read models; Flink jobs/security deferred |

Follow-up queue ordering is maintained in `SERVICE_REFERENCE_MAP.md` (numbered references start at
09; never overwrite an applied slice; create a new `.md` in order).
