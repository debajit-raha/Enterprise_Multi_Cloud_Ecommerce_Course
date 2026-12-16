# audit-service — First Bounded Slice Full Reference

> **Reference order:** 06 of 08 (first-slice service references)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/06-AUDIT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Service:** `audit-service`
> **Slice:** First slice — append-only partitioned audit records, idempotent ingestion boundary, read API filters/cursor
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
> **Predecessor:** `05-INVOICE-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Successor:** `07-NOTIFICATION-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** Complete first bounded slice for Audit: PostgreSQL/Flyway monthly-partitioned append-only audit_records + global audit_event_dedup + DB mutation-blocking triggers, internal idempotent ingestion boundary (no HTTP write endpoint), filtered cursor-paginated read API, Problem Details, health endpoints and real PostgreSQL 18.7 Testcontainers tests.
> **File status marking used by this reference:** All `services/audit-service/` files are NEW for this slice. `gradle/libs.versions.toml` is REFERENCE CHECK. Wrapper scripts/jar are COPIED; wrapper properties NEW; lock files GENERATED. Per-file purpose table is in section 1 of this document.
> **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.


This document is the complete implementation reference for the next approved service after
`invoice-service`: **`audit-service`**.

It follows the accepted architecture decisions:

- ADR-0001: Audit is the next service in the first vertical slice after catalogue, ordering,
  inventory, payments and invoicing.
- ADR-0002: `audit-service` owns PostgreSQL database `audit`; Flyway owns schema migrations;
  `audit_records` is append-only and partitioned by month on `occurred_at`.
- ADR-0004: audit consumes all business event topics with the shared event envelope; consumers are
  idempotent by `eventId`.
- API inventory: `GET /v1/audit/records` (filter by aggregateId, eventType, from, to; cursor
  pagination) and `GET /v1/audit/records/{recordId}`; **no write endpoint exists** — audit records
  are written only by the consumer boundary.
- ADR-0014: independent service Gradle build using shared `build-logic/` and
  `gradle/libs.versions.toml`.

The complete code was validated in a temporary copy containing `catalog-service`, `order-service`,
`inventory-service`, `payment-service`, `invoice-service` and the new `audit-service`:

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

AuditServiceIntegrationTests > ingestionIsIdempotentAndQueryApiSupportsFiltersAndCursorPagination() PASSED
AuditServiceIntegrationTests > validationCursorErrorsNoWriteEndpointAndHealthContractsWork() PASSED
AuditServiceIntegrationTests > auditRecordsAreAppendOnlyAtDatabaseLevel() PASSED
```

Also validated at repository root for all six services:

```text
./scripts/verify-wrappers.sh   -> OK for catalog-service, order-service, inventory-service, payment-service, invoice-service, audit-service
./scripts/build-all.sh         -> BUILD SUCCESSFUL for all six services
```

## Start here — real-life analogy, why it matters, and numbered visual map (reference 06)

**Analogy in plain words:** An audit ledger is a bound hospital record book: you may write a new line, but you cannot erase or rewrite old lines. Each incoming event has a unique letter ID so the same letter is not entered twice. Readers use a bookmark cursor.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Bound append-only ledger | **audit_records table + DB trigger blocking update/delete** | Historical records stay immutable for accountability. | History can be silently altered. |
| Unique letter ID | **event_id unique + idempotent ingest** | Duplicate Kafka redelivery returns existing record id. | Double-counted events in audit. |
| Reading bookmark | **keyset cursor pagination + date/event filters** | Large ledgers are read efficiently without offset drift. | Slow/inconsistent paging. |
| No write window at front desk | **read-only HTTP API; ingestion internal only** | Clients cannot forge audit entries over HTTP. | Anyone could inject fake audit records. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply audit-service files, V1 migration and tests. | Creates append-only audit store and read API. | Build passes; DB-level update/delete protection installed. |
| 2 | Run AuditServiceIntegrationTests with real PostgreSQL 18.7. | Proves idempotent ingestion, filters/cursor, append-only proof and no write API. | Audit tests PASSED. |
| 3 | Smoke GET /v1/audit/records with local service/DB. | Shows read path and validation behavior. | 200 page JSON; bad cursor 400 Problem Details. |
| 4 | Attempt POST/PUT/DELETE on HTTP API. | Confirms no write endpoint exists. | 405/rejection; ingestion only internal. |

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
    S1["1. Internal consumer calls AuditService.ingest(envelope)"]:::step
    S2["2. Validate envelope and store immutable record"]:::data
    S3["3. Duplicate eventId returns existing record"]:::security
    S4["4. Query API filters/paginates records"]:::verify
    S5["5. DB trigger proves update/delete denied"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Important implementation notes (validated)

1. **No new shared version catalog entries are needed** for audit-service. It uses the same
   PostgreSQL JDBC, Flyway starter, Validation and Testcontainers aliases already in the catalog
   after the invoice-service reference. The catalog is included below as a reference check.
2. **No HTTP write endpoint.** `audit-service` exposes only GET read endpoints. POST/PUT/DELETE to
   `/v1/audit/records` returns `405 Method Not Allowed`; the test proves no row is created by an HTTP
   write attempt.
3. **Internal ingestion boundary:** `AuditService.ingest(String envelopeJson)` accepts the shared
   event envelope JSON, validates required fields/occurredAt, persists dedup and record rows in one
   transaction, and returns `INGESTED` or `DUPLICATE_IGNORED` (with existing recordId). A future
   Kafka listener and retry/DLQ wiring must call this method; they are deferred to the streaming
   slice and are not claimed as present.
4. **Idempotency:** `audit_event_dedup(event_id PRIMARY KEY)` enforces global eventId uniqueness
   across monthly partitions. Replaying the same event returns `DUPLICATE_IGNORED` without creating
   another record.
5. **Append-only at database level:** migration creates `audit_records` partitioned by range on
   `occurred_at` plus a trigger function that raises an exception on UPDATE, DELETE and TRUNCATE.
   The integration test proves UPDATE/DELETE/TRUNCATE are rejected and data is unchanged.
6. **Partitions:** migration creates monthly partitions for 2026-11, 2026-12, 2027-01 plus a default
   partition so non-listed dates are accepted during this slice. Automatic monthly partition
   maintenance is deferred; document and add it before long-lived production use.
7. **Cursor pagination:** ordered by `occurred_at DESC, id DESC`; cursor is URL-safe Base64 of
   `occurredAt|recordId`; query uses keyset `(occurred_at, id) < (?, ?)`; limit default 50, maximum
   200; malformed cursor/from/to/limit returns `400 INVALID_REQUEST`.
8. **Filters:** optional `aggregateId`, `eventType`, `from` (inclusive), `to` (inclusive), all
   ISO-8601 instants for time bounds; `from > to` rejected with 400.
9. **Database is PostgreSQL 18.7 and Flyway 13.14.0.** Spring Boot 4.2.0 requires
   `spring-boot-starter-flyway` for migration auto-configuration.
10. **Use `./gradlew bootRun`, not `./gradlew run`.** Testcontainers tests require Docker running.
11. **`-Xlint:all -Werror` and Checkstyle are active:** custom exceptions include
    `serialVersionUID = 1L`; tests have no unused imports.
12. **Do not create tests under `src/main/test`.** Correct source set is `src/test/java`.

## Scope of this first audit slice

Implemented:

- Internal idempotent ingestion boundary `AuditService.ingest(envelopeJson)` with eventId dedup;
  stores full envelope JSONB + extracted payload JSONB and indexed metadata columns.
- `GET /v1/audit/records` — filters `aggregateId`, `eventType`, `from`, `to`; limit/cursor
  pagination ordered newest first; returns records + `nextCursor`.
- `GET /v1/audit/records/{recordId}` — returns single record with payload; 404 Problem Details if
  missing.
- PostgreSQL schema: partitioned `audit_records` monthly partitions + default partition, global
  `audit_event_dedup`, indexes and append-only trigger blocking UPDATE/DELETE/TRUNCATE.
- RFC 9457 Problem Details with stable codes and correlation ID; `/health/live`, DB-backed
  `/health/ready`, `/actuator/info`.
- Integration tests using real PostgreSQL 18.7 Testcontainer, Flyway V1 migration, direct ingestion
  boundary calls, HTTP read queries/cursor/filter, append-only mutation failures, no-write-endpoint
  405 proof and health contracts.
- Dockerfile, service README, wrapper checksum and root build scripts compatibility.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- OAuth2 resource-server/JWT security and `audit.read` scope enforcement.
- Kafka listener/consumer wiring to all business topics, retry topics, DLQ and poison handling
  (the internal ingestion method is ready for that adapter).
- Automatic monthly partition creation/retention job and partition drop workflow.
- Object-storage archive for audit records (D-058 is DEFERRED).
- Outbox Kafka relay is not needed for audit read side; cloud deployment, archive, Docker image
  digest pinning and observability stack integration remain later slices.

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
    └── audit-service/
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
        │   │   ├── java/com/example/ecommerce/audit/
        │   │   │   ├── AuditServiceApplication.java
        │   │   │   ├── api/
        │   │   │   │   ├── AuditController.java
        │   │   │   │   ├── AuditPageResponse.java
        │   │   │   │   ├── AuditRecordResponse.java
        │   │   │   │   └── ProblemDetailsExceptionHandler.java
        │   │   │   ├── config/
        │   │   │   │   └── ClockConfig.java
        │   │   │   ├── domain/
        │   │   │   │   ├── AuditEventMessage.java
        │   │   │   │   ├── AuditPage.java
        │   │   │   │   ├── AuditRecord.java
        │   │   │   │   ├── AuditRecordNotFoundException.java
        │   │   │   │   └── IngestionResult.java
        │   │   │   ├── repository/
        │   │   │   │   ├── AuditRepository.java
        │   │   │   │   └── JdbcAuditRepository.java
        │   │   │   ├── service/
        │   │   │   │   └── AuditService.java
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java
        │   │   │       └── PlatformHealthController.java
        │   │   └── resources/
        │   │       ├── application-local.yml
        │   │       ├── application.yml
        │   │       └── db/migration/V1__create_audit_schema.sql
        │   └── test/
        │       └── java/com/example/ecommerce/audit/
        │           └── AuditServiceIntegrationTests.java
        ├── gradle.lockfile                       # generated by --write-locks
        └── settings-gradle.lockfile              # generated by --write-locks
```

---

# 1. File purposes (complete mapping)

| Full relative path from workspace root | Status | Purpose |
|---|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | REFERENCE CHECK | Shared version catalog; no audit-specific additions required beyond the existing PostgreSQL/Flyway/Testcontainers entries. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/settings.gradle` | NEW | Independent service build settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Spring Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 distribution URL and verified SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/Dockerfile` | NEW | Multi-stage root-context container build; runs the Spring Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/README.md` | NEW | Service scope, deferred items, local PostgreSQL command, no-write-API note and read API usage. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application.yml` | NEW | Base configuration: datasource env overrides, Flyway, Actuator, health/info exposure. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/db/migration/V1__create_audit_schema.sql` | NEW | Flyway schema: monthly-partitioned append-only audit_records, audit_event_dedup, partitions/indexes and UPDATE/DELETE/TRUNCATE blocking triggers. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/AuditServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/CorrelationIdFilter.java` | NEW | Accepts/validates X-Correlation-Id or generates UUID; propagates MDC and echoes response header. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/PlatformHealthController.java` | NEW | Exposes /health/live and DB-backed /health/ready endpoints. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditRecord.java` | NEW | Immutable audit record model stored in partitioned audit_records table. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditRecordNotFoundException.java` | NEW | Domain exception mapped to 404 AUDIT_RECORD_NOT_FOUND. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/IngestionResult.java` | NEW | Result record for internal ingestion: status INGESTED/DUPLICATE_IGNORED and recordId. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditPage.java` | NEW | Read model pairing a page of audit records with optional next cursor. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditEventMessage.java` | NEW | Deserialization DTO for the shared event envelope consumed by the internal ingestion boundary. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditRecordResponse.java` | NEW | Read response DTO including parsed JSON payload map and all correlation/envelope metadata. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditPageResponse.java` | NEW | Response DTO for cursor-paginated audit query results. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditController.java` | NEW | Read-only REST controller for list/filter/cursor and single-record audit queries; no write endpoints. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper with stable codes, correlation ID and validation errors. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/repository/AuditRepository.java` | NEW | Persistence port for dedup insert, record insert, single lookup and filtered keyset search. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/repository/JdbcAuditRepository.java` | NEW | JDBC implementation with JSONB casts, partition-compatible queries, keyset cursor filtering and ON CONFLICT dedup insert. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditService.java` | NEW | Internal idempotent ingestion boundary (no HTTP write), envelope validation, payload storage, cursor encode/decode, filtered search and single read. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 Testcontainers: idempotent ingestion, filters/cursor pagination, append-only trigger, validation, no-write-endpoint 405, health contracts. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradlew` | COPIED | Gradle wrapper Unix script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar copied from an existing verified service (binary, not pasted). |
| `04_APPLICATION/ecommerce-platform/services/audit-service/gradle.lockfile` | GENERATED | Generated and committed dependency lock file produced by --write-locks. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/settings-gradle.lockfile` | GENERATED | Generated and committed settings/buildscript lock file produced by --write-locks. |

`build-logic/` plugins, `config/checkstyle/checkstyle.xml` and root scripts do **not** need code
changes for this slice; scripts auto-discover `services/*/gradlew`.

---

# 2. Shared version catalog check

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full path from application repository root:
`gradle/libs.versions.toml`

No audit-specific additions are required; verify the catalog matches this content:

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

# 3. audit-service build and runtime files

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/settings.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/settings.gradle`

Full path from application repository root:
`services/audit-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'audit-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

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
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/gradle/wrapper/gradle-wrapper.properties`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/gradle/wrapper/gradle-wrapper.properties`

Full path from application repository root:
`services/audit-service/gradle/wrapper/gradle-wrapper.properties`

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

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/Dockerfile`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/Dockerfile`

Full path from application repository root:
`services/audit-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/audit-service/Dockerfile -t ecom-audit-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/audit-service services/audit-service
RUN chmod +x services/audit-service/gradlew \
    && cd services/audit-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/audit-service/build/libs/audit-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/README.md`

Full path from application repository root:
`services/audit-service/README.md`

```markdown
# audit-service — Audit bounded context

First bounded implementation slice for Audit:

- Append-only PostgreSQL `audit_records` partitioned by month (`occurred_at`) plus
  `audit_event_dedup` for global eventId idempotency.
- Database trigger blocks UPDATE and DELETE on `audit_records` (append-only enforcement).
- Internal idempotent ingestion boundary `AuditIngestionService.ingest(String envelopeJson)` for
  future Kafka consumers (shared event envelope); **no HTTP write endpoint** exists.
- Read API:
  - `GET /v1/audit/records?aggregateId=&eventType=&from=&to=&limit=&cursor=` — cursor pagination,
    ordered by `occurredAt DESC, id DESC`
  - `GET /v1/audit/records/{recordId}` — single audit record
- RFC 9457 Problem Details, correlation ID filter, `/health/live`, DB-backed `/health/ready`,
  `/actuator/info`.

Out of scope for this slice: OAuth2/JWT security (`audit.read` scope), Kafka listener wiring and
retry/DLQ handling (ingestion boundary is provided for the streaming slice), automatic monthly
partition maintenance job, object-storage archive (D-058 deferred), cloud deployment and Docker
image digest pinning.

## Local PostgreSQL

```bash
docker run --rm -d --name ecom-audit-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=audit -e POSTGRES_USER=audit -e POSTGRES_PASSWORD=audit \
  postgres:18.7
```

Run:

```bash
cd services/audit-service
DB_URL=jdbc:postgresql://localhost:5432/audit \
DB_USERNAME=audit \
DB_PASSWORD=audit \
./gradlew --no-daemon bootRun
```

There is intentionally no curl command to create audit records because audit has no write API.
Ingestion happens through the internal consumer boundary; in tests the boundary is exercised
directly. Query existing records:

```bash
curl -i 'http://localhost:8080/v1/audit/records?limit=20'
```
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
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application-local.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/application-local.yml`

Full path from application repository root:
`services/audit-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/db/migration/V1__create_audit_schema.sql`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/resources/db/migration/V1__create_audit_schema.sql`

Full path from application repository root:
`services/audit-service/src/main/resources/db/migration/V1__create_audit_schema.sql`

```sql
CREATE TABLE audit_event_dedup (
    event_id VARCHAR(128) PRIMARY KEY,
    record_id VARCHAR(64) NOT NULL UNIQUE,
    occurred_at TIMESTAMPTZ NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE audit_records (
    id VARCHAR(64) NOT NULL,
    event_id VARCHAR(128) NOT NULL,
    event_type VARCHAR(128) NOT NULL,
    event_version INTEGER NOT NULL CHECK (event_version >= 1),
    occurred_at TIMESTAMPTZ NOT NULL,
    producer VARCHAR(64) NOT NULL,
    aggregate_type VARCHAR(64) NOT NULL,
    aggregate_id VARCHAR(128) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    causation_id VARCHAR(128),
    traceparent VARCHAR(256),
    schema_subject VARCHAR(256) NOT NULL,
    payload JSONB NOT NULL,
    envelope JSONB NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (id, occurred_at)
) PARTITION BY RANGE (occurred_at);

CREATE TABLE audit_records_2026_11 PARTITION OF audit_records
    FOR VALUES FROM ('2026-11-01 00:00:00+00') TO ('2026-12-01 00:00:00+00');

CREATE TABLE audit_records_2026_12 PARTITION OF audit_records
    FOR VALUES FROM ('2026-12-01 00:00:00+00') TO ('2027-01-01 00:00:00+00');

CREATE TABLE audit_records_2027_01 PARTITION OF audit_records
    FOR VALUES FROM ('2027-01-01 00:00:00+00') TO ('2027-02-01 00:00:00+00');

CREATE TABLE audit_records_default PARTITION OF audit_records DEFAULT;

CREATE INDEX idx_audit_records_aggregate ON audit_records (aggregate_id, occurred_at DESC);
CREATE INDEX idx_audit_records_event_type ON audit_records (event_type, occurred_at DESC);
CREATE INDEX idx_audit_records_cursor ON audit_records (occurred_at DESC, id DESC);
CREATE INDEX idx_audit_records_event_id ON audit_records (event_id);

CREATE OR REPLACE FUNCTION prevent_audit_record_mutation() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'audit_records is append-only: % is not allowed', TG_OP;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_records_no_mutation
    BEFORE UPDATE OR DELETE ON audit_records
    FOR EACH ROW EXECUTE FUNCTION prevent_audit_record_mutation();

CREATE TRIGGER trg_audit_records_no_truncate
    BEFORE TRUNCATE ON audit_records
    FOR EACH STATEMENT EXECUTE FUNCTION prevent_audit_record_mutation();
```

---

# 4. Main Java source files

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/AuditServiceApplication.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/AuditServiceApplication.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/AuditServiceApplication.java`

```java
package com.example.ecommerce.audit;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class AuditServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(AuditServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditController.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditController.java`

```java
package com.example.ecommerce.audit.api;

import com.example.ecommerce.audit.domain.AuditPage;
import com.example.ecommerce.audit.domain.AuditRecord;
import com.example.ecommerce.audit.service.AuditService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.ObjectMapper;

@RestController
@RequestMapping("/v1/audit/records")
public class AuditController {
    private final AuditService auditService;
    private final ObjectMapper objectMapper;

    public AuditController(AuditService auditService, ObjectMapper objectMapper) {
        this.auditService = auditService;
        this.objectMapper = objectMapper;
    }

    @GetMapping
    public AuditPageResponse list(
            @RequestParam(value = "aggregateId", required = false) String aggregateId,
            @RequestParam(value = "eventType", required = false) String eventType,
            @RequestParam(value = "from", required = false) String from,
            @RequestParam(value = "to", required = false) String to,
            @RequestParam(value = "limit", defaultValue = "50") int limit,
            @RequestParam(value = "cursor", required = false) String cursor) {
        AuditPage page = auditService.search(aggregateId, eventType, from, to, limit, cursor);
        return new AuditPageResponse(
                page.records().stream()
                        .map(record -> AuditRecordResponse.from(record, objectMapper))
                        .toList(),
                page.nextCursor());
    }

    @GetMapping("/{recordId}")
    public AuditRecordResponse get(@PathVariable("recordId") String recordId) {
        AuditRecord record = auditService.getRecord(recordId);
        return AuditRecordResponse.from(record, objectMapper);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditPageResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditPageResponse.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditPageResponse.java`

```java
package com.example.ecommerce.audit.api;

import java.util.List;

public record AuditPageResponse(List<AuditRecordResponse> records, String nextCursor) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditRecordResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditRecordResponse.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/api/AuditRecordResponse.java`

```java
package com.example.ecommerce.audit.api;

import com.example.ecommerce.audit.domain.AuditRecord;
import tools.jackson.databind.ObjectMapper;

import java.time.Instant;
import java.util.Map;

public record AuditRecordResponse(
        String recordId,
        String eventId,
        String eventType,
        int eventVersion,
        Instant occurredAt,
        String producer,
        String aggregateType,
        String aggregateId,
        String correlationId,
        String causationId,
        String traceparent,
        String schemaSubject,
        Map<String, Object> payload,
        Instant recordedAt) {

    public static AuditRecordResponse from(AuditRecord record, ObjectMapper objectMapper) {
        return new AuditRecordResponse(
                record.id(),
                record.eventId(),
                record.eventType(),
                record.eventVersion(),
                record.occurredAt(),
                record.producer(),
                record.aggregateType(),
                record.aggregateId(),
                record.correlationId(),
                record.causationId(),
                record.traceparent(),
                record.schemaSubject(),
                parsePayload(record.payloadJson(), objectMapper),
                record.recordedAt());
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> parsePayload(String payloadJson, ObjectMapper objectMapper) {
        try {
            return objectMapper.readValue(payloadJson, Map.class);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Stored audit payload is not valid JSON", ex);
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/ProblemDetailsExceptionHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/api/ProblemDetailsExceptionHandler.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.audit.api;

import com.example.ecommerce.audit.domain.AuditRecordNotFoundException;
import com.example.ecommerce.audit.web.CorrelationIdFilter;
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
    @ExceptionHandler(AuditRecordNotFoundException.class)
    ProblemDetail handleNotFound(AuditRecordNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Audit record not found", "AUDIT_RECORD_NOT_FOUND",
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

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/ClockConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/ClockConfig.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/config/ClockConfig.java`

```java
package com.example.ecommerce.audit.config;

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

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditEventMessage.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditEventMessage.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditEventMessage.java`

```java
package com.example.ecommerce.audit.domain;

import java.util.Map;

public record AuditEventMessage(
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

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditPage.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditPage.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditPage.java`

```java
package com.example.ecommerce.audit.domain;

import java.util.List;

public record AuditPage(List<AuditRecord> records, String nextCursor) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditRecord.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditRecord.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditRecord.java`

```java
package com.example.ecommerce.audit.domain;

import java.time.Instant;

public record AuditRecord(
        String id,
        String eventId,
        String eventType,
        int eventVersion,
        Instant occurredAt,
        String producer,
        String aggregateType,
        String aggregateId,
        String correlationId,
        String causationId,
        String traceparent,
        String schemaSubject,
        String payloadJson,
        String envelopeJson,
        Instant recordedAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditRecordNotFoundException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditRecordNotFoundException.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/domain/AuditRecordNotFoundException.java`

```java
package com.example.ecommerce.audit.domain;

public class AuditRecordNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public AuditRecordNotFoundException(String recordId) {
        super("Audit record not found: " + recordId);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/IngestionResult.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/domain/IngestionResult.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/domain/IngestionResult.java`

```java
package com.example.ecommerce.audit.domain;

public record IngestionResult(String status, String recordId) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/repository/AuditRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/repository/AuditRepository.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/repository/AuditRepository.java`

```java
package com.example.ecommerce.audit.repository;

import com.example.ecommerce.audit.domain.AuditRecord;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface AuditRepository {
    boolean insertDedupIfAbsent(String eventId, String recordId, Instant occurredAt, Instant ingestedAt);

    Optional<String> findRecordIdByEventId(String eventId);

    void insertRecord(AuditRecord record);

    Optional<AuditRecord> findById(String recordId);

    List<AuditRecord> search(
            String aggregateId,
            String eventType,
            Instant from,
            Instant to,
            Instant cursorOccurredAt,
            String cursorId,
            int limit);
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/repository/JdbcAuditRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/repository/JdbcAuditRepository.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/repository/JdbcAuditRepository.java`

```java
package com.example.ecommerce.audit.repository;

import com.example.ecommerce.audit.domain.AuditRecord;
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
public class JdbcAuditRepository implements AuditRepository {
    private static final String RECORD_COLUMNS = """
            id, event_id, event_type, event_version, occurred_at, producer, aggregate_type,
            aggregate_id, correlation_id, causation_id, traceparent, schema_subject,
            payload::text AS payload_json, envelope::text AS envelope_json, recorded_at
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcAuditRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public boolean insertDedupIfAbsent(String eventId, String recordId, Instant occurredAt, Instant ingestedAt) {
        int rows = jdbcTemplate.update("""
                        INSERT INTO audit_event_dedup (event_id, record_id, occurred_at, ingested_at)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT (event_id) DO NOTHING
                        """,
                eventId, recordId, toOffsetDateTime(occurredAt), toOffsetDateTime(ingestedAt));
        return rows == 1;
    }

    @Override
    public Optional<String> findRecordIdByEventId(String eventId) {
        List<String> ids = jdbcTemplate.query(
                "SELECT record_id FROM audit_event_dedup WHERE event_id = ?",
                (rs, rowNum) -> rs.getString("record_id"),
                eventId);
        return ids.stream().findFirst();
    }

    @Override
    public void insertRecord(AuditRecord record) {
        jdbcTemplate.update("""
                        INSERT INTO audit_records (
                            id, event_id, event_type, event_version, occurred_at, producer,
                            aggregate_type, aggregate_id, correlation_id, causation_id, traceparent,
                            schema_subject, payload, envelope, recorded_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                record.id(), record.eventId(), record.eventType(), record.eventVersion(),
                toOffsetDateTime(record.occurredAt()), record.producer(), record.aggregateType(),
                record.aggregateId(), record.correlationId(), record.causationId(),
                record.traceparent(), record.schemaSubject(), record.payloadJson(),
                record.envelopeJson(), toOffsetDateTime(record.recordedAt()));
    }

    @Override
    public Optional<AuditRecord> findById(String recordId) {
        List<AuditRecord> records = jdbcTemplate.query(
                "SELECT " + RECORD_COLUMNS + " FROM audit_records WHERE id = ? LIMIT 1",
                (rs, rowNum) -> mapRecord(rs), recordId);
        return records.stream().findFirst();
    }

    @Override
    public List<AuditRecord> search(
            String aggregateId,
            String eventType,
            Instant from,
            Instant to,
            Instant cursorOccurredAt,
            String cursorId,
            int limit) {
        StringBuilder sql = new StringBuilder("SELECT ").append(RECORD_COLUMNS)
                .append(" FROM audit_records WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (aggregateId != null) {
            sql.append(" AND aggregate_id = ?");
            args.add(aggregateId);
        }
        if (eventType != null) {
            sql.append(" AND event_type = ?");
            args.add(eventType);
        }
        if (from != null) {
            sql.append(" AND occurred_at >= ?");
            args.add(toOffsetDateTime(from));
        }
        if (to != null) {
            sql.append(" AND occurred_at <= ?");
            args.add(toOffsetDateTime(to));
        }
        if (cursorOccurredAt != null && cursorId != null) {
            sql.append(" AND (occurred_at, id) < (?, ?)");
            args.add(toOffsetDateTime(cursorOccurredAt));
            args.add(cursorId);
        }
        sql.append(" ORDER BY occurred_at DESC, id DESC LIMIT ?");
        args.add(limit);
        return jdbcTemplate.query(sql.toString(), (rs, rowNum) -> mapRecord(rs), args.toArray());
    }

    private static AuditRecord mapRecord(ResultSet rs) throws SQLException {
        return new AuditRecord(
                rs.getString("id"),
                rs.getString("event_id"),
                rs.getString("event_type"),
                rs.getInt("event_version"),
                toInstant(rs.getObject("occurred_at", OffsetDateTime.class)),
                rs.getString("producer"),
                rs.getString("aggregate_type"),
                rs.getString("aggregate_id"),
                rs.getString("correlation_id"),
                rs.getString("causation_id"),
                rs.getString("traceparent"),
                rs.getString("schema_subject"),
                rs.getString("payload_json"),
                rs.getString("envelope_json"),
                toInstant(rs.getObject("recorded_at", OffsetDateTime.class)));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return instant == null ? null : OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditService.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditService.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/service/AuditService.java`

```java
package com.example.ecommerce.audit.service;

import com.example.ecommerce.audit.domain.AuditEventMessage;
import com.example.ecommerce.audit.domain.AuditPage;
import com.example.ecommerce.audit.domain.AuditRecord;
import com.example.ecommerce.audit.domain.AuditRecordNotFoundException;
import com.example.ecommerce.audit.domain.IngestionResult;
import com.example.ecommerce.audit.repository.AuditRepository;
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
import java.util.UUID;

@Service
public class AuditService {
    private static final int MAX_LIMIT = 200;

    private final AuditRepository repository;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public AuditService(AuditRepository repository, ObjectMapper objectMapper, Clock clock) {
        this.repository = repository;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    /**
     * Internal idempotent ingestion boundary for the future Kafka consumer. There is intentionally
     * no HTTP write endpoint for audit records.
     */
    @Transactional
    public IngestionResult ingest(String envelopeJson) {
        if (!StringUtils.hasText(envelopeJson)) {
            throw new IllegalArgumentException("Audit event envelope must not be blank");
        }
        AuditEventMessage message;
        try {
            message = objectMapper.readValue(envelopeJson, AuditEventMessage.class);
        } catch (RuntimeException ex) {
            throw new IllegalArgumentException("Audit event envelope is not valid JSON: " + ex.getMessage(), ex);
        }
        if (message == null) {
            throw new IllegalArgumentException("Audit event envelope must not be null");
        }
        requireNonBlank(message.eventId(), "eventId");
        requireNonBlank(message.eventType(), "eventType");
        requireNonBlank(message.occurredAt(), "occurredAt");
        requireNonBlank(message.producer(), "producer");
        requireNonBlank(message.aggregateType(), "aggregateType");
        requireNonBlank(message.aggregateId(), "aggregateId");
        requireNonBlank(message.correlationId(), "correlationId");
        requireNonBlank(message.schemaSubject(), "schemaSubject");
        int eventVersion = message.eventVersion() == null ? 1 : message.eventVersion();
        if (eventVersion < 1) {
            throw new IllegalArgumentException("eventVersion must be at least 1");
        }
        Instant occurredAt;
        try {
            occurredAt = Instant.parse(message.occurredAt().trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException("occurredAt must be an ISO-8601 instant", ex);
        }
        Instant now = clock.instant();
        String recordId = "aud_" + UUID.randomUUID().toString().replace("-", "");
        boolean inserted = repository.insertDedupIfAbsent(
                message.eventId().trim(), recordId, occurredAt, now);
        if (!inserted) {
            String existingRecordId = repository.findRecordIdByEventId(message.eventId().trim()).orElse(null);
            return new IngestionResult("DUPLICATE_IGNORED", existingRecordId);
        }
        Map<String, Object> payload = message.payload() == null ? Map.of() : message.payload();
        String payloadJson = writeJson(payload);
        AuditRecord record = new AuditRecord(
                recordId,
                message.eventId().trim(),
                message.eventType().trim(),
                eventVersion,
                occurredAt,
                message.producer().trim(),
                message.aggregateType().trim(),
                message.aggregateId().trim(),
                message.correlationId().trim(),
                trimToNull(message.causationId()),
                trimToNull(message.traceparent()),
                message.schemaSubject().trim(),
                payloadJson,
                envelopeJson,
                now);
        repository.insertRecord(record);
        return new IngestionResult("INGESTED", recordId);
    }

    @Transactional(readOnly = true)
    public AuditPage search(
            String aggregateId, String eventType, String from, String to, int limit, String cursor) {
        if (limit < 1 || limit > MAX_LIMIT) {
            throw new IllegalArgumentException("limit must be between 1 and " + MAX_LIMIT);
        }
        Instant fromInstant = parseOptionalInstant(from, "from");
        Instant toInstant = parseOptionalInstant(to, "to");
        if (fromInstant != null && toInstant != null && fromInstant.isAfter(toInstant)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        Cursor decoded = decodeCursor(cursor);
        int fetchLimit = limit + 1;
        List<AuditRecord> rows = repository.search(
                trimToNull(aggregateId),
                trimToNull(eventType),
                fromInstant,
                toInstant,
                decoded.occurredAt(),
                decoded.recordId(),
                fetchLimit);
        boolean hasMore = rows.size() > limit;
        List<AuditRecord> page = hasMore ? rows.subList(0, limit) : rows;
        String nextCursor = hasMore ? encodeCursor(page.getLast()) : null;
        return new AuditPage(List.copyOf(page), nextCursor);
    }

    @Transactional(readOnly = true)
    public AuditRecord getRecord(String recordId) {
        return repository.findById(recordId)
                .orElseThrow(() -> new AuditRecordNotFoundException(recordId));
    }

    private String writeJson(Object value) {
        try {
            return objectMapper.writeValueAsString(value);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize audit payload", ex);
        }
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String trimToNull(String value) {
        return StringUtils.hasText(value) ? value.trim() : null;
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

    private static String encodeCursor(AuditRecord record) {
        String raw = record.occurredAt().toString() + "|" + record.id();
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
            Instant occurredAt = Instant.parse(raw.substring(0, separator));
            String recordId = raw.substring(separator + 1);
            return new Cursor(occurredAt, recordId);
        } catch (IllegalArgumentException | DateTimeParseException ex) {
            throw new IllegalArgumentException("cursor is invalid", ex);
        }
    }

    private record Cursor(Instant occurredAt, String recordId) {
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/CorrelationIdFilter.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/CorrelationIdFilter.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.audit.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/PlatformHealthController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/web/PlatformHealthController.java`

Full path from application repository root:
`services/audit-service/src/main/java/com/example/ecommerce/audit/web/PlatformHealthController.java`

```java
package com.example.ecommerce.audit.web;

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
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataAccessException;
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
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class AuditServiceIntegrationTests {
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
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write\"}"))
                .build());
        assertEquals(405, postAttempt.statusCode(), postAttempt.body());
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

---

# 6. Wrapper files and generated lock files

Copy wrapper files from an existing verified service:

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"

mkdir -p "$APP_ROOT/services/audit-service/gradle/wrapper"
cp "$APP_ROOT/services/invoice-service/gradlew" "$APP_ROOT/services/audit-service/gradlew"
cp "$APP_ROOT/services/invoice-service/gradlew.bat" "$APP_ROOT/services/audit-service/gradlew.bat"
cp "$APP_ROOT/services/invoice-service/gradle/wrapper/gradle-wrapper.jar" \
   "$APP_ROOT/services/audit-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/audit-service/gradlew"
```

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

Generate and commit lock files by running the first build with `--write-locks`:

```text
services/audit-service/gradle.lockfile
services/audit-service/settings-gradle.lockfile
```

---

# 7. Pre-build sanity checks

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/audit-service/settings.gradle"
test -s "$APP_ROOT/services/audit-service/build.gradle"
test -s "$APP_ROOT/services/audit-service/src/main/resources/db/migration/V1__create_audit_schema.sql"
test -s "$APP_ROOT/services/audit-service/src/test/java/com/example/ecommerce/audit/AuditServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/audit-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/audit-service/settings.gradle"
grep -q "spring-boot-starter-flyway" "$APP_ROOT/gradle/libs.versions.toml"
```

All `settings.gradle` files must be non-empty. Do not create tests under `src/main/test`.

---

# 8. Complete validation commands

Set Temurin 21 and run from the audit-service directory:

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/audit-service"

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

AuditServiceIntegrationTests > ingestionIsIdempotentAndQueryApiSupportsFiltersAndCursorPagination() PASSED
AuditServiceIntegrationTests > validationCursorErrorsNoWriteEndpointAndHealthContractsWork() PASSED
AuditServiceIntegrationTests > auditRecordsAreAppendOnlyAtDatabaseLevel() PASSED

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

Expected: all six services build and test successfully.

## Manual local run and smoke test

Start PostgreSQL 18.7 for audit:

```bash
docker run --rm -d --name ecom-audit-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=audit -e POSTGRES_USER=audit -e POSTGRES_PASSWORD=audit \
  postgres:18.7
```

Run service (terminal 1):

```bash
cd "$APP_ROOT/services/audit-service"
DB_URL=jdbc:postgresql://localhost:5432/audit \
DB_USERNAME=audit \
DB_PASSWORD=audit \
./gradlew --no-daemon bootRun
```

Read API smoke (there is intentionally no write API; use the integration test/consumer boundary
to ingest records first in local development):

```bash
curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready
curl -i 'http://localhost:8080/v1/audit/records?limit=20'
curl -i 'http://localhost:8080/v1/audit/records?aggregateId=ord_demo_001&eventType=orders.order.placed.v1&limit=20'
```

Verify records/dedup tables:

```bash
docker exec -i ecom-audit-postgres psql -U audit -d audit -c \
  "select event_type, aggregate_id, occurred_at from audit_records order by occurred_at desc;"
docker exec -i ecom-audit-postgres psql -U audit -d audit -c \
  "select count(*) from audit_event_dedup;"
```

Cleanup:

```bash
docker rm -f ecom-audit-postgres
```

## Optional Docker build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/audit-service/Dockerfile -t ecom-audit-service:dev .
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
| `audit-service` | PostgreSQL `audit` monthly partitions, Flyway | `com.example.ecommerce.audit` | **This reference:** append-only partitioned audit records, idempotent ingestion boundary, read API filters/cursor, no write endpoint |
| `notification-service` | PostgreSQL `notifications`, Flyway | `com.example.ecommerce.notification` | **NEXT PENDING:** delivery attempts/retries; `notifications.notification.sent/failed.v1`; synthetic contact table |
| `analytics-service` | PostgreSQL read models, Flyway | `com.example.ecommerce.analytics` | **PENDING after notification:** read-only query API; Flink owns projections; no direct consumer in Flink profile |

## Suggested next order

1. **`notification-service`** (next service, reference not created yet): delivery attempts/retries
   with synthetic contact table, no real email/phone/PII, notification sent/failed events, internal
   ingestion boundary for order/payment/invoice events and query API; retry/DLQ/Kafka wiring
   explicitly deferred or scoped.
2. `analytics-service` (after notification): read-only projections API; Flink remains projection
   writer; no direct consumer in Flink profile.
3. `catalog-service` product API slice with DynamoDB access-pattern tests and outbox.
4. Security slice (OAuth2 resource server/JWT/scopes/object-level authorization) across services and
   outbox Kafka relay/schema compatibility with Kafka 4.4.0 / Spring Kafka 4.2.0 / Confluent 8.4.1.
