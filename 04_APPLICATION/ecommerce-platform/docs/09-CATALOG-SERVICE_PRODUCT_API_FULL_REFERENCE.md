# 09 — catalog-service — Product API, DynamoDB Access Patterns and Outbox Full Reference

> **Reference order:** 09 of creation log (follow-up reference 01; first-slice references are 01–08)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/09-CATALOG-SERVICE_PRODUCT_API_FULL_REFERENCE.md`
> **Service:** `catalog-service`
> **Slice:** FOLLOW-UP UPDATE slice — product API + DynamoDB single-table access patterns + transactional outbox
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build` passed; bootstrap + product API tests all passed)
> **Predecessor references:** `01-CATALOG-SERVICE_REPO-01_BOOTSTRAP_FULL_REFERENCE.md` (catalog bootstrap) and `08-ANALYTICS-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` (last first-slice reference)
> **Successor in follow-up queue:** `10-CATALOG-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** provide the complete self-contained implementation and validation reference for the first follow-up slice of the already-bootstrapped `catalog-service`: Product REST API, DynamoDB single-table Product/SKU/idempotency/outbox access patterns, optimistic concurrency, soft archive and real local integration tests against the official DynamoDB Local emulator. This is a new numbered reference; the previously applied `01` bootstrap document remains immutable.
> **File status marking used by this reference:** Existing catalog-service files changed by this slice are marked `UPDATED`; new files are marked `NEW`; unchanged wrapper files are `COPIED`/`REFERENCE CHECK`; lockfiles are `GENERATED`. All unchanged bootstrap files remain governed by reference `01`.
> **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later slice (for example `10-CATALOG-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`); never overwrite this document or edit applied files for an unrelated feature slice.
> **Production deployment gate:** no deployment is allowed unless all applicable feature gates pass — unit/integration/contract/smoke/edge-case/chaos/black-box/complete HTTP flow tests with real local dependencies — and a deployment report is generated showing PASS for every required check. A failed or skipped gate must produce a FAILED deployment report and block deployment. No production cloud claim is made from local DynamoDB Local results; real AWS DynamoDB behavior requires an approved cloud lab with account/region/budget.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 09)

**Analogy in plain words:** The library keeps one card-catalog drawer (DynamoDB single table) with product cards and cross-reference cards (GSIs). A clerk stamps version numbers to prevent overwrites and puts a new-product note in the outbox tray.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Card catalog drawer | **DynamoDB single-table design + GSIs** | Fast lookups by productId/SKU/category/status with DynamoDB Local. | Slow/awkward SQL emulation or multiple tables. |
| Version stamp on card | **optimistic version + If-Match archive** | Prevents lost updates; archive requires matching version header. | Concurrent edits overwrite silently. |
| Unique SKU + receipt ID | **conditional writes + Idempotency-Key items** | One SKU only; retries return same product. | Duplicate SKUs and products. |
| Outbox note in tray | **transactional outbox item with product mutation** | Future relay can publish catalog events without losing them. | Events lost or inconsistent with writes. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply updated libs/build/yml/README and new catalog Java/test files. | Adds AWS SDK v2 DynamoDB repository, API and outbox. | Build passes; dependencies resolved. |
| 2 | Run ProductServiceIntegrationTests with real DynamoDB Local pinned digest. | Proves CRUD, idempotency, concurrency, versioning, archive and outbox. | Catalog tests PASSED. |
| 3 | Start local DynamoDB Local and bootRun; run documented curl flow. | Confirms HTTP API outside test harness. | POST 201; GET/list/PATCH/DELETE behave as documented. |
| 4 | Remember security/Kafka relay are NOT in this slice. | Keeps scope honest. | Auth in reference 10; Kafka relay in reference 20. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/catalog-service && ./gradlew --no-daemon --console=plain --write-locks clean build
docker run --rm -d --name ecom-catalog-dynamodb -p 127.0.0.1:18000:8000 amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86 -jar DynamoDBLocal.jar -inMemory -sharedDb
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
    S1["1. Create product with Idempotency-Key + conditional SKU unique item"]:::step
    S2["2. Read product/by-SKU/list using GSIs and cursor"]:::data
    S3["3. Update/PATCH enforce version; archive with If-Match"]:::security
    S4["4. Outbox item persisted in same DynamoDB transaction"]:::data
    S5["5. Verify tests with real DynamoDB Local digest"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Why this is a follow-up slice on an applied service

`catalog-service` already exists in the actual repository from reference `01` (bootstrap only). Per the
immutability rule, the previously applied bootstrap files are **not** overwritten in place by
silently changing slice `01`; this new numbered reference documents the complete update slice,
exactly which files are `UPDATED`, which are `NEW`, and complete copy-paste content for all of them.

## Important implementation notes (validated)

1. **Real local persistence, not a mock:** integration tests run the official AWS DynamoDB Local
   container pinned by digest
   `amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86`
   with `-jar DynamoDBLocal.jar -inMemory -sharedDb`; tests exercise real DynamoDB transactions,
   condition expressions, GSI1 queries, pagination and conditional failures. Production AWS
   DynamoDB is not verified until the approved cloud lab.
2. **Single-table design:** `PK=PRODUCT#<id>, SK=METADATA` for products; `PK=SKU#<sku>,
   SK=UNIQUENESS` for conditional SKU uniqueness; `PK=IDEMPOTENCY#<key>, SK=REQUEST` for create
   idempotency; `PK=OUTBOX#<eventId>, SK=EVENT` for the transactional outbox. `GSI1` uses
   `GSI1PK=STATUS#<status>` and `GSI1SK=CATEGORY#<category>#<createdAt>#<productId>` so list queries
   filter by status partition and optional category prefix, ordered by category/created time.
3. **Atomic writes:** create uses `TransactWriteItems` with four conditional `Put` items (product,
   SKU uniqueness, idempotency, outbox). Update/replace/patch/archive use transactions for product
   update + optional old-SKU delete/new-SKU put + outbox item.
4. **Reserved words handled correctly:** DynamoDB UpdateExpression uses
   `ExpressionAttributeNames` (`#status`, `#version`, `#sku`, `#title`, etc.) so reserved words like
   `STATUS` work reliably.
5. **Optimistic concurrency:** PUT/PATCH require `version`; conditional update checks
   `attribute_exists(#pk) AND #version = :expectedVersion`; stale version returns
   `409 PRODUCT_VERSION_CONFLICT`. SKU change deletes old uniqueness item and conditionally creates
   new one; duplicate returns `409 SKU_ALREADY_EXISTS`.
6. **Soft archive:** `DELETE /v1/products/{productId}` requires `If-Match: <version>` and optional
   `reason`; sets status `ARCHIVED`, increments version, writes
   `catalog.product.archived.v1`; repeat delete returns existing archived record (idempotent), and
   history rows are never hard-deleted.
7. **Concurrency proof:** concurrent creates for the same SKU with different idempotency keys
   produce exactly one `201` and one `409 SKU_ALREADY_EXISTS`.
8. **Local table creation:** `CatalogTableInitializer` only creates the table when
   `ecommerce.catalog.auto-create-table=true` (tests/local demo); production table/GSI definition
   belongs to infrastructure IaC. Table absence handling uses DynamoDB error code
   `ResourceNotFoundException`, not HTTP status guessing.
9. **No suppressions/workarounds:** no `@SuppressWarnings("resource")`; container test uses concrete
   subclass configured with void setters + try-with-resources; ECJ `-warn:+resource,+unused` reports
   0 warnings on catalog-service source/tests.
10. **Use `./gradlew bootRun`, not `./gradlew run`.** Existing bootstrap health tests still pass
    unchanged; new ProductServiceIntegrationTests start DynamoDB Local.

## Scope of this product API slice

Implemented:

- Product aggregate fields: `productId` (`prd_...`), `sku`, `title`, `priceAmountMinor`, `currency`,
  `category`, `status` (`ACTIVE`/`ARCHIVED`), `version`, `createdAt`, `updatedAt` (UTC).
- `POST /v1/products` — `Idempotency-Key` required; request hash idempotency; atomic SKU uniqueness;
  duplicate returns `409 SKU_ALREADY_EXISTS`; replay same key/body returns same product; same key
  different payload returns `409 IDEMPOTENCY_KEY_REUSED`; outbox event
  `catalog.product.created.v1`.
- `GET /v1/products/{productId}` and `GET /v1/products/by-sku/{sku}`.
- `GET /v1/products?category=&status=ACTIVE&limit=20&cursor=` — status default ACTIVE, optional
  category prefix, limit 1–100, cursor pagination using DynamoDB `LastEvaluatedKey`; invalid
  status/limit/cursor returns `400 INVALID_REQUEST`.
- `PUT /v1/products/{productId}` — full replacement with required `version`, optional SKU change,
  writes `catalog.product.updated.v1` with `changedFields` + version.
- `PATCH /v1/products/{productId}` — partial update with required `version`; at least one field
  required; writes `catalog.product.updated.v1`.
- `DELETE /v1/products/{productId}?reason=` with `If-Match: <version>` — soft archive, idempotent if
  already archived, writes `catalog.product.archived.v1`.
- RFC 9457 Problem Details with stable codes and correlation ID; existing `/health/live`,
  `/health/ready`, `/actuator/info` remain unchanged.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- OAuth2 resource-server/JWT security, `catalog.read`/`catalog.write` scopes and deny-by-default.
- DynamoDB Streams/poller outbox publisher to `ecom.catalog.v1` and Confluent/Schema Registry
  integration; this slice persists durable outbox items atomically.
- Terraform/CDK table and GSI definition, PITR/backup, TTL, alarms.
- Real AWS DynamoDB cloud tests with approved account/region/budget; production smoke/chaos/black-box
  deployment suite and generated deployment report (local validation only here).
- Full OpenAPI 3.1 contract file/contract tests; optional description/image fields; bulk import;
  product search labs; UI.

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
├── gradle/
│   └── libs.versions.toml                         # UPDATED: + aws-sdk-dynamodb alias
└── services/
    └── catalog-service/
        ├── build.gradle                           # UPDATED: validation, AWS SDK DynamoDB, Testcontainers core
        ├── README.md                              # UPDATED: product API + DynamoDB Local instructions
        ├── src/main/resources/
        │   └── application.yml                    # UPDATED: ecommerce.catalog DynamoDB configuration
        ├── src/main/java/com/example/ecommerce/catalog/
        │   ├── api/
        │   │   ├── CreateProductRequest.java              # NEW
        │   │   ├── UpdateProductRequest.java              # NEW
        │   │   ├── PatchProductRequest.java               # NEW
        │   │   ├── ProductResponse.java                   # NEW
        │   │   ├── ProductPageResponse.java               # NEW
        │   │   ├── ProductController.java                 # NEW
        │   │   └── ProblemDetailsExceptionHandler.java    # NEW
        │   ├── config/
        │   │   ├── ClockConfig.java                       # NEW
        │   │   ├── CatalogDynamoDbProperties.java         # NEW
        │   │   ├── CatalogDynamoDbConfig.java             # NEW
        │   │   └── CatalogTableInitializer.java           # NEW
        │   ├── domain/
        │   │   ├── ProductStatus.java                     # NEW
        │   │   ├── Product.java                           # NEW
        │   │   ├── ProductNotFoundException.java          # NEW
        │   │   ├── SkuAlreadyExistsException.java         # NEW
        │   │   ├── ProductVersionConflictException.java   # NEW
        │   │   ├── IdempotencyConflictException.java      # NEW
        │   │   ├── IdempotencyItem.java                   # NEW
        │   │   └── ProductPage.java                       # NEW
        │   ├── outbox/
        │   │   ├── OutboxRecord.java                      # NEW
        │   │   └── CatalogEventFactory.java               # NEW
        │   ├── repository/
        │   │   ├── ProductRepository.java                 # NEW
        │   │   └── DynamoProductRepository.java           # NEW
        │   ├── service/
        │   │   └── ProductService.java                    # NEW
        │   └── web/
        │       └── CorrelationIdFilter.java               # UPDATED: currentCorrelationId() helper
        ├── src/test/java/com/example/ecommerce/catalog/
        │   └── ProductServiceIntegrationTests.java        # NEW
        ├── gradlew / gradlew.bat / gradle-wrapper.jar     # COPIED unchanged from reference 01
        ├── gradle/wrapper/gradle-wrapper.properties       # REFERENCE CHECK unchanged
        ├── gradle.lockfile                                # GENERATED by --write-locks
        └── settings-gradle.lockfile                       # GENERATED by --write-locks
```

Unchanged bootstrap files from reference `01` (not modified by this slice):
`CatalogServiceApplication.java`, `PlatformHealthController.java`, `CatalogServiceApplicationTests.java`,
`application-local.yml`, `settings.gradle`, `Dockerfile`, wrapper files.

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | UPDATED | Shared version catalog: adds `aws-sdk-dynamodb` alias; retains all previously verified versions. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle` | UPDATED | Adds Validation starter, AWS SDK BOM 2.61.0 + DynamoDB module, and Testcontainers core for integration tests. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.catalog` DynamoDB endpoint/region/credentials/table-name/auto-create-table configuration with env overrides. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/CorrelationIdFilter.java` | UPDATED | Adds `currentCorrelationId()` helper (MDC value or generated UUID) used by product service/outbox and Problem Details. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/README.md` | UPDATED | Documents product API, single-table DynamoDB access patterns, local DynamoDB Local container/run/smoke commands and deferred items. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductStatus.java` | NEW | Product lifecycle enum ACTIVE/ARCHIVED. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/Product.java` | NEW | Product aggregate domain record with version/timestamps and money as integer minor units. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductNotFoundException.java` | NEW | Domain exception (with cause overload) mapped to 404 PRODUCT_NOT_FOUND. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/SkuAlreadyExistsException.java` | NEW | Domain exception (with cause overload) mapped to 409 SKU_ALREADY_EXISTS. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductVersionConflictException.java` | NEW | Domain exception (with cause overload) mapped to 409 PRODUCT_VERSION_CONFLICT. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/IdempotencyConflictException.java` | NEW | Domain exception (with cause overload) mapped to 409 IDEMPOTENCY_KEY_REUSED. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/IdempotencyItem.java` | NEW | Idempotency record stored in DynamoDB (key, request hash, productId, createdAt). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductPage.java` | NEW | Read page model pairing products with optional next cursor. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxRecord.java` | NEW | Transactional outbox record written atomically with product writes. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogEventFactory.java` | NEW | Builds created/updated/archived catalog product event envelopes and outbox JSON payloads/headers. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbProperties.java` | NEW | Typed binding for `ecommerce.catalog` DynamoDB configuration. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbConfig.java` | NEW | Creates DynamoDbClient bean with endpoint override/static local credentials for DynamoDB Local/SDK. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogTableInitializer.java` | NEW | Local/test-only conditional table creation (single table + GSI1) when `auto-create-table=true`; production table is IaC-owned. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/CreateProductRequest.java` | NEW | Validated POST product request DTO. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/UpdateProductRequest.java` | NEW | Validated PUT full-replacement request DTO with version. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/PatchProductRequest.java` | NEW | Validated PATCH partial-update request DTO with version and optional fields. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductResponse.java` | NEW | Product API response DTO. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductPageResponse.java` | NEW | Cursor-paginated product list response DTO. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductController.java` | NEW | REST controller exposing list/get/by-sku/create/replace/patch/archive product endpoints (no HTTP DELETE hard delete). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper for catalog domain/validation/header errors with correlation ID. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/repository/ProductRepository.java` | NEW | Persistence port for product, SKU uniqueness, idempotency, outbox transaction and GSI1 search. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/repository/DynamoProductRepository.java` | NEW | DynamoDB single-table repository using TransactWriteItems, conditional writes, expression attribute names for reserved keywords, GSI1 query and cursor encoding. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/service/ProductService.java` | NEW | Product use cases: idempotent create, get/getBySku, list validation, PUT/PATCH optimistic concurrency, soft archive with If-Match, event/outbox creation. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java` | NEW | Integration tests with real official DynamoDB Local testcontainer: create/idempotency/SKU conflict/outbox, update/patch/version/SKU change/archive, list/cursor/filter/validation/health, concurrent SKU create. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradlew` | COPIED | Gradle wrapper Unix script (unchanged from verified service). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradlew.bat` | COPIED | Gradle wrapper Windows script (unchanged from verified service). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar (unchanged binary). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle/wrapper/gradle-wrapper.properties` | REFERENCE CHECK | Gradle 9.9.4 wrapper pin unchanged. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle.lockfile` | GENERATED | Updated dependency lock file produced by `--write-locks` after build.gradle change. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/settings-gradle.lockfile` | GENERATED | Settings/buildscript lock file produced by `--write-locks`. |

---

# 2. Updated shared version catalog and catalog-service build/runtime files

## File: `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full path from application repository root:
`gradle/libs.versions.toml`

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
aws-sdk-dynamodb = { module = "software.amazon.awssdk:dynamodb" }

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle`

Full path from application repository root:
`services/catalog-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Catalogue bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation platform(libs.aws.sdk.bom)
    implementation libs.aws.sdk.dynamodb

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.core
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml`

Full path from application repository root:
`services/catalog-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: catalog-service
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
    name: catalog-service
    description: Catalogue bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  catalog:
    endpoint: ${CATALOG_DYNAMODB_ENDPOINT:http://127.0.0.1:18000}
    region: ${CATALOG_DYNAMODB_REGION:us-east-1}
    access-key: ${CATALOG_DYNAMODB_ACCESS_KEY:local}
    secret-key: ${CATALOG_DYNAMODB_SECRET_KEY:local}
    table-name: ${CATALOG_TABLE_NAME:ecom-catalog-local}
    auto-create-table: ${CATALOG_AUTO_CREATE_TABLE:false}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/README.md`

Full path from application repository root:
`services/catalog-service/README.md`

```markdown
# catalog-service — Catalogue bounded context

Catalogue service on DynamoDB single-table access patterns with product API and transactional
outbox rows in the same table.

## API

- `GET /v1/products?category=&status=ACTIVE&limit=20&cursor=` — GSI1 query (status partition,
  category prefix), cursor pagination
- `GET /v1/products/{productId}`
- `GET /v1/products/by-sku/{sku}`
- `POST /v1/products` — `Idempotency-Key` required; atomic conditional write of product item, SKU
  uniqueness item, idempotency item and `catalog.product.created.v1` outbox item
- `PUT /v1/products/{productId}` — full replacement with version check; supports SKU change with
  atomic old-SKU deletion/new-SKU conditional put; writes `catalog.product.updated.v1`
- `PATCH /v1/products/{productId}` — partial update with version check; writes
  `catalog.product.updated.v1`
- `DELETE /v1/products/{productId}` — soft archive with `If-Match: <version>` and optional
  `reason`; idempotent if already archived; writes `catalog.product.archived.v1`

Single-table layout (`ecom-catalog-<env>`):
- `PK=PRODUCT#<id>, SK=METADATA` product item with `GSI1PK=STATUS#<status>`,
  `GSI1SK=CATEGORY#<category>#<createdAt>#<productId>`
- `PK=SKU#<sku>, SK=UNIQUENESS` conditional SKU uniqueness item
- `PK=IDEMPOTENCY#<key>, SK=REQUEST` request hash + product ID
- `PK=OUTBOX#<eventId>, SK=EVENT` transactional outbox item (Kafka relay is a later slice)

## Local DynamoDB Local (official AWS emulator)

```bash
docker run --rm -d --name ecom-catalog-dynamodb \
  -p 127.0.0.1:18000:8000 \
  amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86 \
  -jar DynamoDBLocal.jar -inMemory -sharedDb
```

Run with local auto-create enabled (production uses IaC table definition; default auto-create is
false):

```bash
cd services/catalog-service
CATALOG_DYNAMODB_ENDPOINT=http://127.0.0.1:18000 \
CATALOG_AUTO_CREATE_TABLE=true \
CATALOG_TABLE_NAME=ecom-catalog-local \
./gradlew --no-daemon bootRun
```

Smoke create:

```bash
curl -i -X POST http://localhost:8080/v1/products \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-product-001' \
  -H 'X-Correlation-Id: local-catalog-1' \
  -d '{"sku":"SKU-001","title":"Demo Product","priceAmountMinor":1299,"currency":"USD","category":"books"}'
```

Out of scope for this slice: OAuth2 resource-server/JWT and scopes (`catalog.read`,
`catalog.write`), DynamoDB Streams/outbox Kafka relay, Terraform table/GSI IaC, real AWS DynamoDB
cloud verification (requires approved account/region/budget), observability stack integration,
Docker digest pinning and cloud deployment. DynamoDB Local is the official local emulator for
integration tests, not a mock; cloud behavior remains unverified until the approved AWS lab runs.
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/CorrelationIdFilter.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/CorrelationIdFilter.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.catalog.web;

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

---

# 3. New Java source and test files

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/CreateProductRequest.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/CreateProductRequest.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/CreateProductRequest.java`

```java
package com.example.ecommerce.catalog.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record CreateProductRequest(
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,64}$") String sku,
        @NotBlank @Size(max = 200) String title,
        @NotNull @Min(0) @Max(1_000_000_000L) Long priceAmountMinor,
        @NotBlank @Pattern(regexp = "^[A-Z]{3}$") String currency,
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,64}$") String category) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/PatchProductRequest.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/PatchProductRequest.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/PatchProductRequest.java`

```java
package com.example.ecommerce.catalog.api;

import com.example.ecommerce.catalog.domain.ProductStatus;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record PatchProductRequest(
        @Size(max = 200) String title,
        @Min(0) @Max(1_000_000_000L) Long priceAmountMinor,
        @Pattern(regexp = "^[A-Z]{3}$") String currency,
        @Pattern(regexp = "^[A-Za-z0-9._-]{1,64}$") String category,
        ProductStatus status,
        @NotNull @Min(0) Long version) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProblemDetailsExceptionHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProblemDetailsExceptionHandler.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.catalog.api;

import com.example.ecommerce.catalog.domain.IdempotencyConflictException;
import com.example.ecommerce.catalog.domain.ProductNotFoundException;
import com.example.ecommerce.catalog.domain.ProductVersionConflictException;
import com.example.ecommerce.catalog.domain.SkuAlreadyExistsException;
import com.example.ecommerce.catalog.web.CorrelationIdFilter;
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
    @ExceptionHandler(ProductNotFoundException.class)
    ProblemDetail handleNotFound(ProductNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Product not found", "PRODUCT_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(SkuAlreadyExistsException.class)
    ProblemDetail handleSkuConflict(SkuAlreadyExistsException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "SKU already exists", "SKU_ALREADY_EXISTS",
                ex.getMessage(), request);
    }

    @ExceptionHandler(ProductVersionConflictException.class)
    ProblemDetail handleVersionConflict(ProductVersionConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Product version conflict", "PRODUCT_VERSION_CONFLICT",
                ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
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

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductController.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductController.java`

```java
package com.example.ecommerce.catalog.api;

import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductPage;
import com.example.ecommerce.catalog.service.ProductService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/products")
public class ProductController {
    private final ProductService productService;

    public ProductController(ProductService productService) {
        this.productService = productService;
    }

    @GetMapping
    public ProductPageResponse list(
            @RequestParam(value = "category", required = false) String category,
            @RequestParam(value = "status", defaultValue = "ACTIVE") String status,
            @RequestParam(value = "limit", defaultValue = "20") int limit,
            @RequestParam(value = "cursor", required = false) String cursor) {
        ProductPage page = productService.list(category, status, limit, cursor);
        return new ProductPageResponse(
                page.products().stream().map(ProductResponse::from).toList(),
                page.nextCursor());
    }

    @GetMapping("/by-sku/{sku}")
    public ProductResponse getBySku(@PathVariable("sku") String sku) {
        return ProductResponse.from(productService.getBySku(sku));
    }

    @GetMapping("/{productId}")
    public ProductResponse getById(@PathVariable("productId") String productId) {
        return ProductResponse.from(productService.getById(productId));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public ProductResponse create(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateProductRequest request) {
        Product product = productService.create(idempotencyKey, request);
        return ProductResponse.from(product);
    }

    @PutMapping("/{productId}")
    public ProductResponse replace(
            @PathVariable("productId") String productId,
            @Valid @RequestBody UpdateProductRequest request) {
        return ProductResponse.from(productService.replace(productId, request));
    }

    @PatchMapping("/{productId}")
    public ProductResponse patch(
            @PathVariable("productId") String productId,
            @Valid @RequestBody PatchProductRequest request) {
        return ProductResponse.from(productService.patch(productId, request));
    }

    @DeleteMapping("/{productId}")
    public ProductResponse archive(
            @PathVariable("productId") String productId,
            @RequestHeader("If-Match") String ifMatch,
            @RequestParam(value = "reason", defaultValue = "ARCHIVED") String reason) {
        return ProductResponse.from(productService.archive(productId, ifMatch, reason));
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductPageResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductPageResponse.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductPageResponse.java`

```java
package com.example.ecommerce.catalog.api;

import java.util.List;

public record ProductPageResponse(List<ProductResponse> products, String nextCursor) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductResponse.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/ProductResponse.java`

```java
package com.example.ecommerce.catalog.api;

import com.example.ecommerce.catalog.domain.Product;

import java.time.Instant;

public record ProductResponse(
        String productId,
        String sku,
        String title,
        long priceAmountMinor,
        String currency,
        String category,
        String status,
        long version,
        Instant createdAt,
        Instant updatedAt) {

    public static ProductResponse from(Product product) {
        return new ProductResponse(
                product.productId(),
                product.sku(),
                product.title(),
                product.priceAmountMinor(),
                product.currency(),
                product.category(),
                product.status().name(),
                product.version(),
                product.createdAt(),
                product.updatedAt());
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/UpdateProductRequest.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/UpdateProductRequest.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/api/UpdateProductRequest.java`

```java
package com.example.ecommerce.catalog.api;

import com.example.ecommerce.catalog.domain.ProductStatus;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record UpdateProductRequest(
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,64}$") String sku,
        @NotBlank @Size(max = 200) String title,
        @NotNull @Min(0) @Max(1_000_000_000L) Long priceAmountMinor,
        @NotBlank @Pattern(regexp = "^[A-Z]{3}$") String currency,
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,64}$") String category,
        @NotNull ProductStatus status,
        @NotNull @Min(0) Long version) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbConfig.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbConfig.java`

```java
package com.example.ecommerce.catalog.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;

import java.net.URI;

@Configuration
@EnableConfigurationProperties(CatalogDynamoDbProperties.class)
public class CatalogDynamoDbConfig {
    @Bean
    DynamoDbClient dynamoDbClient(CatalogDynamoDbProperties properties) {
        return DynamoDbClient.builder()
                .endpointOverride(URI.create(properties.getEndpoint()))
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(StaticCredentialsProvider.create(
                        AwsBasicCredentials.create(properties.getAccessKey(), properties.getSecretKey())))
                .build();
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbProperties.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbProperties.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbProperties.java`

```java
package com.example.ecommerce.catalog.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.catalog")
public class CatalogDynamoDbProperties {
    private String endpoint;
    private String region;
    private String accessKey;
    private String secretKey;
    private String tableName;
    private boolean autoCreateTable;

    public String getEndpoint() {
        return endpoint;
    }

    public void setEndpoint(String endpoint) {
        this.endpoint = endpoint;
    }

    public String getRegion() {
        return region;
    }

    public void setRegion(String region) {
        this.region = region;
    }

    public String getAccessKey() {
        return accessKey;
    }

    public void setAccessKey(String accessKey) {
        this.accessKey = accessKey;
    }

    public String getSecretKey() {
        return secretKey;
    }

    public void setSecretKey(String secretKey) {
        this.secretKey = secretKey;
    }

    public String getTableName() {
        return tableName;
    }

    public void setTableName(String tableName) {
        this.tableName = tableName;
    }

    public boolean isAutoCreateTable() {
        return autoCreateTable;
    }

    public void setAutoCreateTable(boolean autoCreateTable) {
        this.autoCreateTable = autoCreateTable;
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogTableInitializer.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogTableInitializer.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogTableInitializer.java`

```java
package com.example.ecommerce.catalog.config;

import jakarta.annotation.PostConstruct;
import org.springframework.stereotype.Component;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeDefinition;
import software.amazon.awssdk.services.dynamodb.model.BillingMode;
import software.amazon.awssdk.services.dynamodb.model.CreateTableRequest;
import software.amazon.awssdk.services.dynamodb.model.DescribeTableRequest;
import software.amazon.awssdk.services.dynamodb.model.GlobalSecondaryIndex;
import software.amazon.awssdk.services.dynamodb.model.KeySchemaElement;
import software.amazon.awssdk.services.dynamodb.model.KeyType;
import software.amazon.awssdk.services.dynamodb.model.Projection;
import software.amazon.awssdk.services.dynamodb.model.ProjectionType;
import software.amazon.awssdk.services.dynamodb.model.ResourceNotFoundException;
import software.amazon.awssdk.services.dynamodb.model.ScalarAttributeType;


@Component
public class CatalogTableInitializer {
    private static final int MAX_ATTEMPTS = 50;

    private final DynamoDbClient dynamoDbClient;
    private final CatalogDynamoDbProperties properties;

    public CatalogTableInitializer(DynamoDbClient dynamoDbClient, CatalogDynamoDbProperties properties) {
        this.dynamoDbClient = dynamoDbClient;
        this.properties = properties;
    }

    @PostConstruct
    void initialize() {
        if (properties.isAutoCreateTable()) {
            createTableIfNotExists();
        }
    }

    public void createTableIfNotExists() {
        if (tableExists()) {
            return;
        }
        dynamoDbClient.createTable(CreateTableRequest.builder()
                .tableName(properties.getTableName())
                .billingMode(BillingMode.PAY_PER_REQUEST)
                .attributeDefinitions(
                        AttributeDefinition.builder()
                                .attributeName("PK").attributeType(ScalarAttributeType.S).build(),
                        AttributeDefinition.builder()
                                .attributeName("SK").attributeType(ScalarAttributeType.S).build(),
                        AttributeDefinition.builder()
                                .attributeName("GSI1PK").attributeType(ScalarAttributeType.S).build(),
                        AttributeDefinition.builder()
                                .attributeName("GSI1SK").attributeType(ScalarAttributeType.S).build())
                .keySchema(
                        KeySchemaElement.builder().attributeName("PK").keyType(KeyType.HASH).build(),
                        KeySchemaElement.builder().attributeName("SK").keyType(KeyType.RANGE).build())
                .globalSecondaryIndexes(GlobalSecondaryIndex.builder()
                        .indexName("GSI1")
                        .keySchema(
                                KeySchemaElement.builder().attributeName("GSI1PK").keyType(KeyType.HASH).build(),
                                KeySchemaElement.builder().attributeName("GSI1SK").keyType(KeyType.RANGE).build())
                        .projection(Projection.builder().projectionType(ProjectionType.ALL).build())
                        .build())
                .build());
        waitUntilTableExists();
    }

    private boolean tableExists() {
        try {
            dynamoDbClient.describeTable(DescribeTableRequest.builder()
                    .tableName(properties.getTableName()).build());
            return true;
        } catch (ResourceNotFoundException ex) {
            if (ex.awsErrorDetails() != null
                    && "ResourceNotFoundException".equals(ex.awsErrorDetails().errorCode())) {
                return false;
            }
            throw ex;
        }
    }

    private void waitUntilTableExists() {
        for (int attempt = 0; attempt < MAX_ATTEMPTS; attempt++) {
            if (tableExists()) {
                return;
            }
            try {
                Thread.sleep(100L);
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException("Interrupted while waiting for catalog table creation", ex);
            }
        }
        throw new IllegalStateException("Catalog table was not created in time: " + properties.getTableName());
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/ClockConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/ClockConfig.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/ClockConfig.java`

```java
package com.example.ecommerce.catalog.config;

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

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/IdempotencyConflictException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/IdempotencyConflictException.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/IdempotencyConflictException.java`

```java
package com.example.ecommerce.catalog.domain;

public class IdempotencyConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public IdempotencyConflictException(String message) {
        super(message);
    }

    public IdempotencyConflictException(String message, Throwable cause) {
        super(message, cause);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/IdempotencyItem.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/IdempotencyItem.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/IdempotencyItem.java`

```java
package com.example.ecommerce.catalog.domain;

import java.time.Instant;

public record IdempotencyItem(
        String idempotencyKey,
        String requestHash,
        String productId,
        Instant createdAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/Product.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/Product.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/Product.java`

```java
package com.example.ecommerce.catalog.domain;

import java.time.Instant;

public record Product(
        String productId,
        String sku,
        String title,
        long priceAmountMinor,
        String currency,
        String category,
        ProductStatus status,
        long version,
        Instant createdAt,
        Instant updatedAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductNotFoundException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductNotFoundException.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductNotFoundException.java`

```java
package com.example.ecommerce.catalog.domain;

public class ProductNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ProductNotFoundException(String identifier) {
        super("Product not found: " + identifier);
    }

    public ProductNotFoundException(String identifier, Throwable cause) {
        super("Product not found: " + identifier, cause);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductPage.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductPage.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductPage.java`

```java
package com.example.ecommerce.catalog.domain;

import java.util.List;

public record ProductPage(List<Product> products, String nextCursor) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductStatus.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductStatus.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductStatus.java`

```java
package com.example.ecommerce.catalog.domain;

public enum ProductStatus {
    ACTIVE,
    ARCHIVED
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductVersionConflictException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductVersionConflictException.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/ProductVersionConflictException.java`

```java
package com.example.ecommerce.catalog.domain;

public class ProductVersionConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ProductVersionConflictException(String productId, long expectedVersion) {
        super("Product " + productId + " version conflict; expected version " + expectedVersion);
    }

    public ProductVersionConflictException(String productId, long expectedVersion, Throwable cause) {
        super("Product " + productId + " version conflict; expected version " + expectedVersion, cause);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/SkuAlreadyExistsException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/SkuAlreadyExistsException.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/domain/SkuAlreadyExistsException.java`

```java
package com.example.ecommerce.catalog.domain;

public class SkuAlreadyExistsException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public SkuAlreadyExistsException(String sku) {
        super("SKU already exists: " + sku);
    }

    public SkuAlreadyExistsException(String sku, Throwable cause) {
        super("SKU already exists: " + sku, cause);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogEventFactory.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogEventFactory.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogEventFactory.java`

```java
package com.example.ecommerce.catalog.outbox;

import com.example.ecommerce.catalog.domain.Product;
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
public class CatalogEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public CatalogEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxRecord created(Product product, String correlationId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("productId", product.productId());
        payload.put("sku", product.sku());
        payload.put("title", product.title());
        payload.put("price", Map.of("amountMinor", product.priceAmountMinor(), "currency", product.currency()));
        payload.put("currency", product.currency());
        payload.put("category", product.category());
        payload.put("status", product.status().name());
        payload.put("version", product.version());
        return build(product, correlationId, "catalog.product.created.v1",
                "ecom.catalog.v1-catalog.product.created.v1-value", payload);
    }

    public OutboxRecord updated(Product product, List<String> changedFields, String correlationId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("productId", product.productId());
        payload.put("changedFields", new ArrayList<>(changedFields));
        payload.put("version", product.version());
        payload.put("status", product.status().name());
        return build(product, correlationId, "catalog.product.updated.v1",
                "ecom.catalog.v1-catalog.product.updated.v1-value", payload);
    }

    public OutboxRecord archived(Product product, String reason, String correlationId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("productId", product.productId());
        payload.put("reason", reason);
        payload.put("version", product.version());
        return build(product, correlationId, "catalog.product.archived.v1",
                "ecom.catalog.v1-catalog.product.archived.v1-value", payload);
    }

    private OutboxRecord build(Product product, String correlationId, String eventType,
                               String schemaSubject, Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "catalog-service");
        envelope.put("aggregateType", "Product");
        envelope.put("aggregateId", product.productId());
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
            return new OutboxRecord(eventId, eventType, product.productId(), payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize catalog outbox event", ex);
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxRecord.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxRecord.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxRecord.java`

```java
package com.example.ecommerce.catalog.outbox;

import java.time.Instant;
import java.util.UUID;

public record OutboxRecord(
        UUID eventId,
        String eventType,
        String aggregateId,
        String payloadJson,
        String headersJson,
        Instant createdAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/repository/DynamoProductRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/repository/DynamoProductRepository.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/repository/DynamoProductRepository.java`

```java
package com.example.ecommerce.catalog.repository;

import com.example.ecommerce.catalog.config.CatalogDynamoDbProperties;
import com.example.ecommerce.catalog.domain.IdempotencyConflictException;
import com.example.ecommerce.catalog.domain.IdempotencyItem;
import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductNotFoundException;
import com.example.ecommerce.catalog.domain.ProductPage;
import com.example.ecommerce.catalog.domain.ProductStatus;
import com.example.ecommerce.catalog.domain.ProductVersionConflictException;
import com.example.ecommerce.catalog.domain.SkuAlreadyExistsException;
import com.example.ecommerce.catalog.outbox.OutboxRecord;
import org.springframework.stereotype.Repository;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.Delete;
import software.amazon.awssdk.services.dynamodb.model.GetItemRequest;
import software.amazon.awssdk.services.dynamodb.model.GetItemResponse;
import software.amazon.awssdk.services.dynamodb.model.Put;
import software.amazon.awssdk.services.dynamodb.model.QueryRequest;
import software.amazon.awssdk.services.dynamodb.model.QueryResponse;
import software.amazon.awssdk.services.dynamodb.model.TransactionCanceledException;
import software.amazon.awssdk.services.dynamodb.model.TransactWriteItem;
import software.amazon.awssdk.services.dynamodb.model.TransactWriteItemsRequest;
import software.amazon.awssdk.services.dynamodb.model.Update;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

@Repository
public class DynamoProductRepository implements ProductRepository {
    private static final String GSI1 = "GSI1";

    private final DynamoDbClient dynamoDbClient;
    private final String tableName;

    public DynamoProductRepository(DynamoDbClient dynamoDbClient, CatalogDynamoDbProperties properties) {
        this.dynamoDbClient = dynamoDbClient;
        this.tableName = properties.getTableName();
    }

    @Override
    public Optional<Product> findById(String productId) {
        GetItemResponse response = dynamoDbClient.getItem(GetItemRequest.builder()
                .tableName(tableName)
                .key(productKey(productId))
                .build());
        return response.hasItem() && !response.item().isEmpty()
                ? Optional.of(mapProduct(response.item()))
                : Optional.empty();
    }

    @Override
    public Optional<Product> findBySku(String sku) {
        GetItemResponse response = dynamoDbClient.getItem(GetItemRequest.builder()
                .tableName(tableName)
                .key(skuKey(sku))
                .build());
        if (!response.hasItem() || response.item().isEmpty() || !response.item().containsKey("PRODUCT_ID")) {
            return Optional.empty();
        }
        return findById(response.item().get("PRODUCT_ID").s());
    }

    @Override
    public Optional<IdempotencyItem> findIdempotency(String idempotencyKey) {
        GetItemResponse response = dynamoDbClient.getItem(GetItemRequest.builder()
                .tableName(tableName)
                .key(idempotencyKey(idempotencyKey))
                .build());
        if (!response.hasItem() || response.item().isEmpty()) {
            return Optional.empty();
        }
        Map<String, AttributeValue> item = response.item();
        return Optional.of(new IdempotencyItem(
                idempotencyKey,
                item.get("REQUEST_HASH").s(),
                item.get("PRODUCT_ID").s(),
                Instant.parse(item.get("CREATED_AT").s())));
    }

    @Override
    public Product create(Product product, IdempotencyItem idempotency, OutboxRecord outbox) {
        List<TransactWriteItem> items = List.of(
                putItem(productItem(product), "attribute_not_exists(PK)"),
                putItem(skuItem(product.sku(), product.productId(), product.createdAt()),
                        "attribute_not_exists(PK)"),
                putItem(idempotencyItem(idempotency), "attribute_not_exists(PK)"),
                putItem(outboxItem(outbox), "attribute_not_exists(PK)"));
        try {
            dynamoDbClient.transactWriteItems(TransactWriteItemsRequest.builder()
                    .transactItems(items)
                    .build());
            return product;
        } catch (TransactionCanceledException ex) {
            Optional<IdempotencyItem> existing = findIdempotency(idempotency.idempotencyKey());
            if (existing.isPresent()) {
                if (existing.get().requestHash().equals(idempotency.requestHash())) {
                    return findById(existing.get().productId())
                            .orElseThrow(() -> new ProductNotFoundException(existing.get().productId(), ex));
                }
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different product request", ex);
            }
            if (findBySku(product.sku()).isPresent()) {
                throw new SkuAlreadyExistsException(product.sku(), ex);
            }
            throw new IllegalStateException("Product creation transaction was cancelled", ex);
        }
    }

    @Override
    public Product update(Product current, Product updated, OutboxRecord outbox) {
        List<TransactWriteItem> items = new ArrayList<>();
        Map<String, AttributeValue> values = new HashMap<>();
        values.put(":sku", string(updated.sku()));
        values.put(":title", string(updated.title()));
        values.put(":price", number(updated.priceAmountMinor()));
        values.put(":currency", string(updated.currency()));
        values.put(":category", string(updated.category()));
        values.put(":status", string(updated.status().name()));
        values.put(":newVersion", number(updated.version()));
        values.put(":expectedVersion", number(current.version()));
        values.put(":updatedAt", string(updated.updatedAt().toString()));
        values.put(":gsi1pk", string(gsi1Pk(updated.status())));
        values.put(":gsi1sk", string(gsi1Sk(updated)));
        Map<String, String> names = new HashMap<>();
        names.put("#pk", "PK");
        names.put("#sku", "SKU");
        names.put("#title", "TITLE");
        names.put("#price", "PRICE_AMOUNT_MINOR");
        names.put("#currency", "CURRENCY");
        names.put("#category", "CATEGORY");
        names.put("#status", "STATUS");
        names.put("#version", "VERSION");
        names.put("#updatedAt", "UPDATED_AT");
        names.put("#gsi1pk", "GSI1PK");
        names.put("#gsi1sk", "GSI1SK");
        items.add(TransactWriteItem.builder()
                .update(Update.builder()
                        .tableName(tableName)
                        .key(productKey(updated.productId()))
                        .updateExpression("SET #sku = :sku, #title = :title, #price = :price, "
                                + "#currency = :currency, #category = :category, #status = :status, "
                                + "#version = :newVersion, #updatedAt = :updatedAt, "
                                + "#gsi1pk = :gsi1pk, #gsi1sk = :gsi1sk")
                        .conditionExpression("attribute_exists(#pk) AND #version = :expectedVersion")
                        .expressionAttributeNames(names)
                        .expressionAttributeValues(values)
                        .build())
                .build());
        if (!current.sku().equals(updated.sku())) {
            items.add(TransactWriteItem.builder()
                    .delete(Delete.builder()
                            .tableName(tableName)
                            .key(skuKey(current.sku()))
                            .conditionExpression("attribute_exists(#pk) AND #productId = :productId")
                            .expressionAttributeNames(Map.of("#pk", "PK", "#productId", "PRODUCT_ID"))
                            .expressionAttributeValues(Map.of(":productId", string(updated.productId())))
                            .build())
                    .build());
            items.add(putItem(skuItem(updated.sku(), updated.productId(), updated.createdAt()),
                    "attribute_not_exists(PK)"));
        }
        items.add(putItem(outboxItem(outbox), "attribute_not_exists(PK)"));
        try {
            dynamoDbClient.transactWriteItems(TransactWriteItemsRequest.builder()
                    .transactItems(items)
                    .build());
            return updated;
        } catch (TransactionCanceledException ex) {
            Optional<Product> currentNow = findById(updated.productId());
            if (currentNow.isEmpty()) {
                throw new ProductNotFoundException(updated.productId(), ex);
            }
            if (!current.sku().equals(updated.sku()) && findBySku(updated.sku()).isPresent()) {
                throw new SkuAlreadyExistsException(updated.sku(), ex);
            }
            throw new ProductVersionConflictException(updated.productId(), current.version(), ex);
        }
    }

    @Override
    public Product archive(Product current, Product archived, OutboxRecord outbox) {
        Map<String, AttributeValue> values = new HashMap<>();
        values.put(":status", string(archived.status().name()));
        values.put(":newVersion", number(archived.version()));
        values.put(":expectedVersion", number(current.version()));
        values.put(":updatedAt", string(archived.updatedAt().toString()));
        values.put(":gsi1pk", string(gsi1Pk(archived.status())));
        values.put(":gsi1sk", string(gsi1Sk(archived)));
        Map<String, String> names = new HashMap<>();
        names.put("#pk", "PK");
        names.put("#status", "STATUS");
        names.put("#version", "VERSION");
        names.put("#updatedAt", "UPDATED_AT");
        names.put("#gsi1pk", "GSI1PK");
        names.put("#gsi1sk", "GSI1SK");
        List<TransactWriteItem> items = List.of(
                TransactWriteItem.builder()
                        .update(Update.builder()
                                .tableName(tableName)
                                .key(productKey(archived.productId()))
                                .updateExpression("SET #status = :status, #version = :newVersion, "
                                        + "#updatedAt = :updatedAt, #gsi1pk = :gsi1pk, #gsi1sk = :gsi1sk")
                                .conditionExpression("attribute_exists(#pk) AND #version = :expectedVersion")
                                .expressionAttributeNames(names)
                                .expressionAttributeValues(values)
                                .build())
                        .build(),
                putItem(outboxItem(outbox), "attribute_not_exists(PK)"));
        try {
            dynamoDbClient.transactWriteItems(TransactWriteItemsRequest.builder()
                    .transactItems(items)
                    .build());
            return archived;
        } catch (TransactionCanceledException ex) {
            Optional<Product> currentNow = findById(archived.productId());
            if (currentNow.isPresent() && currentNow.get().status() == ProductStatus.ARCHIVED) {
                return currentNow.get();
            }
            throw new ProductVersionConflictException(archived.productId(), current.version(), ex);
        }
    }

    @Override
    public ProductPage search(String status, String category, int limit, String cursor) {
        Map<String, AttributeValue> values = new HashMap<>();
        values.put(":statusPartition", string(gsi1Pk(ProductStatus.valueOf(status))));
        String keyCondition = "GSI1PK = :statusPartition";
        if (category != null) {
            keyCondition += " AND begins_with(GSI1SK, :categoryPrefix)";
            values.put(":categoryPrefix", string("CATEGORY#" + category + "#"));
        }
        QueryRequest.Builder builder = QueryRequest.builder()
                .tableName(tableName)
                .indexName(GSI1)
                .keyConditionExpression(keyCondition)
                .expressionAttributeValues(values)
                .limit(limit)
                .scanIndexForward(true);
        if (cursor != null) {
            builder.exclusiveStartKey(decodeCursor(cursor));
        }
        QueryResponse response = dynamoDbClient.query(builder.build());
        List<Product> products = response.items().stream().map(this::mapProduct).toList();
        String nextCursor = response.hasLastEvaluatedKey() && !response.lastEvaluatedKey().isEmpty()
                ? encodeCursor(response.lastEvaluatedKey())
                : null;
        return new ProductPage(products, nextCursor);
    }

    private TransactWriteItem putItem(Map<String, AttributeValue> item, String conditionExpression) {
        return TransactWriteItem.builder()
                .put(Put.builder()
                        .tableName(tableName)
                        .item(item)
                        .conditionExpression(conditionExpression)
                        .build())
                .build();
    }

    private Map<String, AttributeValue> productItem(Product product) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string(productKeyValue(product.productId())));
        item.put("SK", string("METADATA"));
        item.put("PRODUCT_ID", string(product.productId()));
        item.put("SKU", string(product.sku()));
        item.put("TITLE", string(product.title()));
        item.put("PRICE_AMOUNT_MINOR", number(product.priceAmountMinor()));
        item.put("CURRENCY", string(product.currency()));
        item.put("CATEGORY", string(product.category()));
        item.put("STATUS", string(product.status().name()));
        item.put("VERSION", number(product.version()));
        item.put("CREATED_AT", string(product.createdAt().toString()));
        item.put("UPDATED_AT", string(product.updatedAt().toString()));
        item.put("GSI1PK", string(gsi1Pk(product.status())));
        item.put("GSI1SK", string(gsi1Sk(product)));
        return item;
    }

    private Map<String, AttributeValue> skuItem(String sku, String productId, Instant createdAt) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string("SKU#" + sku));
        item.put("SK", string("UNIQUENESS"));
        item.put("PRODUCT_ID", string(productId));
        item.put("SKU", string(sku));
        item.put("CREATED_AT", string(createdAt.toString()));
        return item;
    }

    private Map<String, AttributeValue> idempotencyItem(IdempotencyItem idempotency) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string("IDEMPOTENCY#" + idempotency.idempotencyKey()));
        item.put("SK", string("REQUEST"));
        item.put("REQUEST_HASH", string(idempotency.requestHash()));
        item.put("PRODUCT_ID", string(idempotency.productId()));
        item.put("CREATED_AT", string(idempotency.createdAt().toString()));
        return item;
    }

    private Map<String, AttributeValue> outboxItem(OutboxRecord outbox) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string("OUTBOX#" + outbox.eventId()));
        item.put("SK", string("EVENT"));
        item.put("EVENT_ID", string(outbox.eventId().toString()));
        item.put("EVENT_TYPE", string(outbox.eventType()));
        item.put("AGGREGATE_ID", string(outbox.aggregateId()));
        item.put("PAYLOAD", string(outbox.payloadJson()));
        item.put("HEADERS", string(outbox.headersJson()));
        item.put("CREATED_AT", string(outbox.createdAt().toString()));
        return item;
    }

    private Product mapProduct(Map<String, AttributeValue> item) {
        return new Product(
                item.get("PRODUCT_ID").s(),
                item.get("SKU").s(),
                item.get("TITLE").s(),
                Long.parseLong(item.get("PRICE_AMOUNT_MINOR").n()),
                item.get("CURRENCY").s(),
                item.get("CATEGORY").s(),
                ProductStatus.valueOf(item.get("STATUS").s()),
                Long.parseLong(item.get("VERSION").n()),
                Instant.parse(item.get("CREATED_AT").s()),
                Instant.parse(item.get("UPDATED_AT").s()));
    }

    private static Map<String, AttributeValue> productKey(String productId) {
        return Map.of("PK", string(productKeyValue(productId)), "SK", string("METADATA"));
    }

    private static Map<String, AttributeValue> skuKey(String sku) {
        return Map.of("PK", string("SKU#" + sku), "SK", string("UNIQUENESS"));
    }

    private static Map<String, AttributeValue> idempotencyKey(String idempotencyKey) {
        return Map.of("PK", string("IDEMPOTENCY#" + idempotencyKey), "SK", string("REQUEST"));
    }

    private static String productKeyValue(String productId) {
        return "PRODUCT#" + productId;
    }

    private static String gsi1Pk(ProductStatus status) {
        return "STATUS#" + status.name();
    }

    private static String gsi1Sk(Product product) {
        return "CATEGORY#" + product.category() + "#" + product.createdAt() + "#" + product.productId();
    }

    private static AttributeValue string(String value) {
        return AttributeValue.builder().s(value).build();
    }

    private static AttributeValue number(long value) {
        return AttributeValue.builder().n(Long.toString(value)).build();
    }

    private static String encodeCursor(Map<String, AttributeValue> key) {
        String raw = valueOf(key, "PK") + "|" + valueOf(key, "SK") + "|"
                + valueOf(key, "GSI1PK") + "|" + valueOf(key, "GSI1SK");
        return Base64.getUrlEncoder().withoutPadding().encodeToString(raw.getBytes(StandardCharsets.UTF_8));
    }

    private static Map<String, AttributeValue> decodeCursor(String cursor) {
        try {
            String raw = new String(Base64.getUrlDecoder().decode(cursor), StandardCharsets.UTF_8);
            String[] parts = raw.split("\\|", -1);
            if (parts.length != 4 || parts[0].isBlank() || parts[1].isBlank()) {
                throw new IllegalArgumentException("cursor is malformed");
            }
            return Map.of(
                    "PK", string(parts[0]),
                    "SK", string(parts[1]),
                    "GSI1PK", string(parts[2]),
                    "GSI1SK", string(parts[3]));
        } catch (IllegalArgumentException ex) {
            throw new IllegalArgumentException("cursor is invalid", ex);
        }
    }

    private static String valueOf(Map<String, AttributeValue> item, String attribute) {
        AttributeValue value = item.get(attribute);
        return value != null && value.s() != null ? value.s() : "";
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/repository/ProductRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/repository/ProductRepository.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/repository/ProductRepository.java`

```java
package com.example.ecommerce.catalog.repository;

import com.example.ecommerce.catalog.domain.IdempotencyItem;
import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductPage;
import com.example.ecommerce.catalog.outbox.OutboxRecord;

import java.util.Optional;

public interface ProductRepository {
    Optional<Product> findById(String productId);

    Optional<Product> findBySku(String sku);

    Optional<IdempotencyItem> findIdempotency(String idempotencyKey);

    Product create(Product product, IdempotencyItem idempotency, OutboxRecord outbox);

    Product update(Product current, Product updated, OutboxRecord outbox);

    Product archive(Product current, Product archived, OutboxRecord outbox);

    ProductPage search(String status, String category, int limit, String cursor);
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/service/ProductService.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/service/ProductService.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/service/ProductService.java`

```java
package com.example.ecommerce.catalog.service;

import com.example.ecommerce.catalog.api.CreateProductRequest;
import com.example.ecommerce.catalog.api.PatchProductRequest;
import com.example.ecommerce.catalog.api.UpdateProductRequest;
import com.example.ecommerce.catalog.domain.IdempotencyConflictException;
import com.example.ecommerce.catalog.domain.IdempotencyItem;
import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductNotFoundException;
import com.example.ecommerce.catalog.domain.ProductPage;
import com.example.ecommerce.catalog.domain.ProductStatus;
import com.example.ecommerce.catalog.domain.ProductVersionConflictException;
import com.example.ecommerce.catalog.outbox.CatalogEventFactory;
import com.example.ecommerce.catalog.outbox.OutboxRecord;
import com.example.ecommerce.catalog.repository.ProductRepository;
import com.example.ecommerce.catalog.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import java.util.regex.Pattern;

@Service
public class ProductService {
    private static final int MAX_LIMIT = 100;
    private static final Pattern CATEGORY_PATTERN = Pattern.compile("^[A-Za-z0-9._-]{1,64}$");
    private static final Pattern REASON_PATTERN = Pattern.compile("^[A-Za-z0-9._-]{1,64}$");

    private final ProductRepository repository;
    private final CatalogEventFactory eventFactory;
    private final Clock clock;

    public ProductService(ProductRepository repository, CatalogEventFactory eventFactory, Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.clock = clock;
    }

    public Product create(String idempotencyKey, CreateProductRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String sku = requireNonBlank(request.sku(), "sku");
        String title = requireNonBlank(request.title(), "title");
        String currency = requireNonBlank(request.currency(), "currency");
        String category = requireNonBlank(request.category(), "category");
        long price = request.priceAmountMinor();
        String requestHash = createHash(sku, title, price, currency, category);

        var existingIdempotency = repository.findIdempotency(key);
        if (existingIdempotency.isPresent()) {
            if (!existingIdempotency.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different product request");
            }
            return repository.findById(existingIdempotency.get().productId())
                    .orElseThrow(() -> new ProductNotFoundException(existingIdempotency.get().productId()));
        }

        Instant now = clock.instant();
        String productId = "prd_" + UUID.randomUUID().toString().replace("-", "");
        Product product = new Product(
                productId, sku, title, price, currency, category, ProductStatus.ACTIVE,
                0L, now, now);
        IdempotencyItem idempotency = new IdempotencyItem(key, requestHash, productId, now);
        OutboxRecord outbox = eventFactory.created(product, CorrelationIdFilter.currentCorrelationId());
        return repository.create(product, idempotency, outbox);
    }

    public Product getById(String productId) {
        return repository.findById(productId)
                .orElseThrow(() -> new ProductNotFoundException(productId));
    }

    public Product getBySku(String sku) {
        String normalizedSku = requireNonBlank(sku, "sku");
        return repository.findBySku(normalizedSku)
                .orElseThrow(() -> new ProductNotFoundException("sku:" + normalizedSku));
    }

    public ProductPage list(String category, String status, int limit, String cursor) {
        int effectiveLimit = limit;
        if (effectiveLimit < 1 || effectiveLimit > MAX_LIMIT) {
            throw new IllegalArgumentException("limit must be between 1 and " + MAX_LIMIT);
        }
        String normalizedStatus;
        try {
            normalizedStatus = (StringUtils.hasText(status) ? status.trim() : "ACTIVE")
                    .toUpperCase(Locale.ROOT);
            ProductStatus.valueOf(normalizedStatus);
        } catch (IllegalArgumentException ex) {
            throw new IllegalArgumentException("status must be ACTIVE or ARCHIVED", ex);
        }
        String normalizedCategory = null;
        if (StringUtils.hasText(category)) {
            normalizedCategory = category.trim();
            if (!CATEGORY_PATTERN.matcher(normalizedCategory).matches()) {
                throw new IllegalArgumentException("category has an invalid format");
            }
        }
        if (cursor != null && cursor.isBlank()) {
            cursor = null;
        }
        return repository.search(normalizedStatus, normalizedCategory, effectiveLimit, cursor);
    }

    public Product replace(String productId, UpdateProductRequest request) {
        Product current = getById(productId);
        if (current.version() != request.version()) {
            throw new ProductVersionConflictException(productId, request.version());
        }
        String sku = requireNonBlank(request.sku(), "sku");
        String title = requireNonBlank(request.title(), "title");
        String currency = requireNonBlank(request.currency(), "currency");
        String category = requireNonBlank(request.category(), "category");
        long price = request.priceAmountMinor();
        List<String> changedFields = new ArrayList<>();
        if (!current.sku().equals(sku)) {
            changedFields.add("sku");
        }
        if (!current.title().equals(title)) {
            changedFields.add("title");
        }
        if (current.priceAmountMinor() != price) {
            changedFields.add("priceAmountMinor");
        }
        if (!current.currency().equals(currency)) {
            changedFields.add("currency");
        }
        if (!current.category().equals(category)) {
            changedFields.add("category");
        }
        if (current.status() != request.status()) {
            changedFields.add("status");
        }
        if (changedFields.isEmpty()) {
            return current;
        }
        Instant now = clock.instant();
        Product updated = new Product(
                current.productId(), sku, title, price, currency, category, request.status(),
                current.version() + 1, current.createdAt(), now);
        OutboxRecord outbox = eventFactory.updated(
                updated, changedFields, CorrelationIdFilter.currentCorrelationId());
        return repository.update(current, updated, outbox);
    }

    public Product patch(String productId, PatchProductRequest request) {
        Product current = getById(productId);
        if (current.version() != request.version()) {
            throw new ProductVersionConflictException(productId, request.version());
        }
        List<String> changedFields = new ArrayList<>();
        String title = current.title();
        if (request.title() != null) {
            title = requireNonBlank(request.title(), "title");
            if (!title.equals(current.title())) {
                changedFields.add("title");
            }
        }
        long price = current.priceAmountMinor();
        if (request.priceAmountMinor() != null) {
            price = request.priceAmountMinor();
            if (price != current.priceAmountMinor()) {
                changedFields.add("priceAmountMinor");
            }
        }
        String currency = current.currency();
        if (request.currency() != null) {
            currency = requireNonBlank(request.currency(), "currency");
            if (!currency.equals(current.currency())) {
                changedFields.add("currency");
            }
        }
        String category = current.category();
        if (request.category() != null) {
            category = requireNonBlank(request.category(), "category");
            if (!category.equals(current.category())) {
                changedFields.add("category");
            }
        }
        ProductStatus status = current.status();
        if (request.status() != null) {
            status = request.status();
            if (status != current.status()) {
                changedFields.add("status");
            }
        }
        if (changedFields.isEmpty()) {
            throw new IllegalArgumentException("At least one field must be provided for PATCH");
        }
        Instant now = clock.instant();
        Product updated = new Product(
                current.productId(), current.sku(), title, price, currency, category, status,
                current.version() + 1, current.createdAt(), now);
        OutboxRecord outbox = eventFactory.updated(
                updated, changedFields, CorrelationIdFilter.currentCorrelationId());
        return repository.update(current, updated, outbox);
    }

    public Product archive(String productId, String ifMatch, String reason) {
        long expectedVersion = parseVersion(ifMatch, "If-Match");
        String normalizedReason = requireNonBlank(reason, "reason");
        if (!REASON_PATTERN.matcher(normalizedReason).matches()) {
            throw new IllegalArgumentException("reason has an invalid format");
        }
        Product current = getById(productId);
        if (current.status() == ProductStatus.ARCHIVED) {
            return current;
        }
        if (current.version() != expectedVersion) {
            throw new ProductVersionConflictException(productId, expectedVersion);
        }
        Instant now = clock.instant();
        Product archived = new Product(
                current.productId(), current.sku(), current.title(), current.priceAmountMinor(),
                current.currency(), current.category(), ProductStatus.ARCHIVED,
                current.version() + 1, current.createdAt(), now);
        OutboxRecord outbox = eventFactory.archived(
                archived, normalizedReason, CorrelationIdFilter.currentCorrelationId());
        return repository.archive(current, archived, outbox);
    }

    private static long parseVersion(String value, String name) {
        String trimmed = requireNonBlank(value, name).replace("\"", "");
        try {
            return Long.parseLong(trimmed);
        } catch (NumberFormatException ex) {
            throw new IllegalArgumentException(name + " must be a non-negative integer version", ex);
        }
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String createHash(
            String sku, String title, long price, String currency, String category) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest((sku + "|" + title + "|" + price + "|" + currency + "|" + category)
                            .getBytes(StandardCharsets.UTF_8));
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

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Full path from application repository root:
`services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

```java
package com.example.ecommerce.catalog;

import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanResponse;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class ProductServiceIntegrationTests {
    private static final String DYNAMODB_IMAGE =
            "amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86";
    private static final String TABLE_NAME = "ecom-catalog-test";

    private static final class DynamoDbLocalContainer extends GenericContainer<DynamoDbLocalContainer> {
        DynamoDbLocalContainer() {
            super(DockerImageName.parse(DYNAMODB_IMAGE));
            addExposedPort(8000);
            setCommand("-jar", "DynamoDBLocal.jar", "-inMemory", "-sharedDb");
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

    static final DynamoDbLocalContainer DYNAMODB = new DynamoDbLocalContainer();

    static {
        DYNAMODB.start();
    }

    @DynamicPropertySource
    static void dynamoProperties(DynamicPropertyRegistry registry) {
        registry.add("ecommerce.catalog.endpoint",
                () -> "http://127.0.0.1:" + DYNAMODB.getMappedPort(8000));
        registry.add("ecommerce.catalog.region", () -> "us-east-1");
        registry.add("ecommerce.catalog.access-key", () -> "local");
        registry.add("ecommerce.catalog.secret-key", () -> "local");
        registry.add("ecommerce.catalog.table-name", () -> TABLE_NAME);
        registry.add("ecommerce.catalog.auto-create-table", () -> "true");
    }

    @AfterAll
    static void stopDynamoDb() {
        DYNAMODB.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private DynamoDbClient dynamoDbClient;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void createProductIsIdempotentEnforcesSkuUniquenessAndWritesOutbox() throws Exception {
        String body = productBody("SKU-CREATE-1", "Test Product One", 1299, "USD", "books");
        HttpResponse<String> created = post("/v1/products", "create-idem-1", "corr-create-1", body);
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");
        assertTrue(productId.startsWith("prd_"));
        assertEquals("SKU-CREATE-1", JsonPath.read(created.body(), "$.sku"));
        assertEquals("ACTIVE", JsonPath.read(created.body(), "$.status"));
        assertEquals(0L, ((Number) JsonPath.read(created.body(), "$.version")).longValue());
        assertEquals("corr-create-1", created.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> fetched = get("/v1/products/" + productId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("Test Product One", JsonPath.read(fetched.body(), "$.title"));
        HttpResponse<String> bySku = get("/v1/products/by-sku/SKU-CREATE-1");
        assertEquals(200, bySku.statusCode(), bySku.body());
        assertEquals(productId, JsonPath.read(bySku.body(), "$.productId"));

        HttpResponse<String> replay = post("/v1/products", "create-idem-1", "corr-create-2", body);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(productId, JsonPath.read(replay.body(), "$.productId"));
        assertEquals(1, countProductItems("SKU#SKU-CREATE-1"));

        HttpResponse<String> idemConflict = post("/v1/products", "create-idem-1", "corr-create-3",
                productBody("SKU-CREATE-1", "Different Title", 1299, "USD", "books"));
        assertEquals(409, idemConflict.statusCode(), idemConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(idemConflict.body(), "$.code"));

        HttpResponse<String> duplicateSku = post("/v1/products", "create-idem-2", "corr-create-4",
                productBody("SKU-CREATE-1", "Another Product", 500, "USD", "books"));
        assertEquals(409, duplicateSku.statusCode(), duplicateSku.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(duplicateSku.body(), "$.code"));

        List<Map<String, AttributeValue>> outbox = outboxItems(productId);
        assertEquals(1, outbox.size());
        assertEquals("catalog.product.created.v1", outbox.get(0).get("EVENT_TYPE").s());
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains(productId));
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains("SKU-CREATE-1"));
    }

    @Test
    void updatePatchVersionConflictsAndArchiveFlowWork() throws Exception {
        HttpResponse<String> created = post("/v1/products", "update-idem-1", "corr-update-1",
                productBody("SKU-UPD-1", "Initial Product", 1000, "USD", "books"));
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");

        HttpResponse<String> put = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Updated Product", 1500, "USD", "books", "ACTIVE", 0));
        assertEquals(200, put.statusCode(), put.body());
        assertEquals("Updated Product", JsonPath.read(put.body(), "$.title"));
        assertEquals(1L, ((Number) JsonPath.read(put.body(), "$.version")).longValue());

        HttpResponse<String> stalePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Stale Update", 1600, "USD", "books", "ACTIVE", 0));
        assertEquals(409, stalePut.statusCode(), stalePut.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePut.body(), "$.code"));

        HttpResponse<String> patch = patch("/v1/products/" + productId, """
                {"title":"Patched Product","category":"electronics","version":1}
                """);
        assertEquals(200, patch.statusCode(), patch.body());
        assertEquals("Patched Product", JsonPath.read(patch.body(), "$.title"));
        assertEquals("electronics", JsonPath.read(patch.body(), "$.category"));
        assertEquals(2L, ((Number) JsonPath.read(patch.body(), "$.version")).longValue());

        HttpResponse<String> stalePatch = patch("/v1/products/" + productId, """
                {"title":"Stale Patch","version":1}
                """);
        assertEquals(409, stalePatch.statusCode(), stalePatch.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePatch.body(), "$.code"));

        HttpResponse<String> other = post("/v1/products", "update-idem-2", "corr-update-2",
                productBody("SKU-UPD-EXISTING", "Existing SKU", 700, "USD", "toys"));
        assertEquals(201, other.statusCode(), other.body());
        HttpResponse<String> skuConflictPut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-EXISTING", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(409, skuConflictPut.statusCode(), skuConflictPut.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(skuConflictPut.body(), "$.code"));

        HttpResponse<String> skuChangePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-NEW", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(200, skuChangePut.statusCode(), skuChangePut.body());
        assertEquals("SKU-UPD-NEW", JsonPath.read(skuChangePut.body(), "$.sku"));
        assertEquals(404, get("/v1/products/by-sku/SKU-UPD-1").statusCode());
        assertEquals(200, get("/v1/products/by-sku/SKU-UPD-NEW").statusCode());

        HttpResponse<String> archive = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archive.statusCode(), archive.body());
        assertEquals("ARCHIVED", JsonPath.read(archive.body(), "$.status"));
        assertEquals(4L, ((Number) JsonPath.read(archive.body(), "$.version")).longValue());

        HttpResponse<String> archiveReplay = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archiveReplay.statusCode(), archiveReplay.body());
        assertEquals("ARCHIVED", JsonPath.read(archiveReplay.body(), "$.status"));

        List<String> eventTypes = outboxItems(productId).stream()
                .map(item -> item.get("EVENT_TYPE").s())
                .toList();
        assertEquals(1, eventTypes.stream().filter("catalog.product.created.v1"::equals).count());
        assertEquals(3, eventTypes.stream().filter("catalog.product.updated.v1"::equals).count());
        assertEquals(1, eventTypes.stream().filter("catalog.product.archived.v1"::equals).count());
    }

    @Test
    void listFilteringCursorPaginationValidationAndHealthContractsWork() throws Exception {
        for (int i = 1; i <= 3; i++) {
            HttpResponse<String> created = post("/v1/products", "list-idem-" + i, "corr-list-" + i,
                    productBody("SKU-LIST-" + i, "List Product " + i, 100L * i, "USD", "garden"));
            assertEquals(201, created.statusCode(), created.body());
        }
        HttpResponse<String> firstPage = get("/v1/products?status=ACTIVE&category=garden&limit=2");
        assertEquals(200, firstPage.statusCode(), firstPage.body());
        assertEquals(2, ((List<?>) JsonPath.read(firstPage.body(), "$.products")).size());
        String cursor = JsonPath.read(firstPage.body(), "$.nextCursor");
        assertNotNull(cursor);
        HttpResponse<String> secondPage = get(
                "/v1/products?status=ACTIVE&category=garden&limit=2&cursor=" + cursor);
        assertEquals(200, secondPage.statusCode(), secondPage.body());
        assertEquals(1, ((List<?>) JsonPath.read(secondPage.body(), "$.products")).size());
        assertNull(JsonPath.read(secondPage.body(), "$.nextCursor"));

        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?status=UNKNOWN").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?limit=0").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?cursor=bm90LWEtY3Vyc29y").body(), "$.code"));
        assertEquals(404, get("/v1/products/prd_missing").statusCode());
        assertEquals(404, get("/v1/products/by-sku/NO-SUCH-SKU").statusCode());
        assertEquals(400, post("/v1/products", "bad-validation", "corr-validation",
                "{\"sku\":\"\",\"title\":\"\",\"priceAmountMinor\":-1,\"currency\":\"usd\",\"category\":\"\"}")
                .statusCode());
        assertEquals(400, postNoHeader("/v1/products", """
                {"sku":"SKU-NO-HEADER","title":"No Header","priceAmountMinor":1,"currency":"USD","category":"books"}
                """).statusCode());
        HttpResponse<String> archiveNoHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/products/prd_missing"))
                .timeout(Duration.ofSeconds(5))
                .DELETE()
                .build());
        assertEquals(400, archiveNoHeader.statusCode(), archiveNoHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(archiveNoHeader.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("catalog-service"));
    }

    @Test
    void concurrentCreatesWithSameSkuProduceExactlyOneSuccess() throws Exception {
        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int i = 0; i < 2; i++) {
                int index = i;
                futures.add(executor.submit(() -> {
                    ready.countDown();
                    start.await();
                    return post("/v1/products", "concurrent-idem-" + index, "corr-concurrent-" + index,
                            productBody("SKU-CONCURRENT-1", "Concurrent Product " + index, 250, "USD", "toys"))
                            .statusCode();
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
        assertEquals(1, countProductItems("SKU#SKU-CONCURRENT-1"));
    }

    private List<Map<String, AttributeValue>> outboxItems(String aggregateId) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("begins_with(PK, :prefix) AND AGGREGATE_ID = :aggregateId")
                .expressionAttributeValues(Map.of(
                        ":prefix", AttributeValue.builder().s("OUTBOX#").build(),
                        ":aggregateId", AttributeValue.builder().s(aggregateId).build()))
                .build());
        return response.items();
    }

    private int countProductItems(String pk) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("PK = :pk")
                .expressionAttributeValues(Map.of(
                        ":pk", AttributeValue.builder().s(pk).build()))
                .build());
        return response.count() == null ? response.items().size() : response.count();
    }

    private static String productBody(
            String sku, String title, long priceAmountMinor, String currency, String category) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s"}
                """.formatted(sku, title, priceAmountMinor, currency, category);
    }

    private static String updateBody(
            String sku, String title, long priceAmountMinor, String currency,
            String category, String status, long version) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s","status":"%s","version":%d}
                """.formatted(sku, title, priceAmountMinor, currency, category, status, version);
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

    private HttpResponse<String> postNoHeader(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> put(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .PUT(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> patch(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .method("PATCH", HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> delete(String path, String ifMatch) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("If-Match", ifMatch)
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

---

# 4. Environment, commands and validation

## Local DynamoDB Local image (official AWS emulator, pinned by digest)

```text
amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86
```

The integration test starts this image with `-jar DynamoDBLocal.jar -inMemory -sharedDb`; it is a
real local AWS emulator exercising DynamoDB transactions, conditions, GSI queries and pagination —
not a mock. Real AWS DynamoDB cloud verification remains for an approved cloud lab.

## Run tests/build in temporary copy or after applying

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/catalog-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

Expected catalog-service test output:

```text
BUILD SUCCESSFUL
CatalogServiceApplicationTests > healthReadyGeneratesCorrelationIdWhenMissing() PASSED
CatalogServiceApplicationTests > actuatorInfoIsExposedWithoutSecrets() PASSED
CatalogServiceApplicationTests > healthLiveReturnsUpAndEchoesSafeCorrelationId() PASSED
ProductServiceIntegrationTests > listFilteringCursorPaginationValidationAndHealthContractsWork() PASSED
ProductServiceIntegrationTests > createProductIsIdempotentEnforcesSkuUniquenessAndWritesOutbox() PASSED
ProductServiceIntegrationTests > concurrentCreatesWithSameSkuProduceExactlyOneSuccess() PASSED
ProductServiceIntegrationTests > updatePatchVersionConflictsAndArchiveFlowWork() PASSED
```

Root validation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all 8 services build and test successfully with the updated catalog-service.

Static diagnostics validation performed in temporary copy:

- Eclipse ECJ `-warn:+resource,+unused` on catalog-service main + test sources: 0 warnings.
- No `@SuppressWarnings("resource")` used anywhere.

## Manual local run and HTTP flow

Start DynamoDB Local:

```bash
docker run --rm -d --name ecom-catalog-dynamodb \
  -p 127.0.0.1:18000:8000 \
  amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86 \
  -jar DynamoDBLocal.jar -inMemory -sharedDb
```

Run service:

```bash
cd "$APP_ROOT/services/catalog-service"
CATALOG_DYNAMODB_ENDPOINT=http://127.0.0.1:18000 \
CATALOG_AUTO_CREATE_TABLE=true \
CATALOG_TABLE_NAME=ecom-catalog-local \
./gradlew --no-daemon bootRun
```

HTTP smoke flow:

```bash
curl -i -X POST http://localhost:8080/v1/products \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-product-001' \
  -H 'X-Correlation-Id: local-catalog-1' \
  -d '{"sku":"SKU-001","title":"Demo Product","priceAmountMinor":1299,"currency":"USD","category":"books"}'

curl -i http://localhost:8080/v1/products/<PRODUCT_ID>
curl -i http://localhost:8080/v1/products/by-sku/SKU-001
curl -i 'http://localhost:8080/v1/products?status=ACTIVE&category=books&limit=20'
curl -i -X PATCH http://localhost:8080/v1/products/<PRODUCT_ID> \
  -H 'Content-Type: application/json' \
  -d '{"title":"Updated Demo Product","version":0}'
curl -i -X DELETE 'http://localhost:8080/v1/products/<PRODUCT_ID>?reason=OBSOLETE' \
  -H 'If-Match: 1'
```

Cleanup:

```bash
docker rm -f ecom-catalog-dynamodb
```

## Deployment report gate

For real deployment, the deployment report must be generated only from executed checks and must
record PASS/FAIL for every required category: unit, integration, contract, smoke, complete HTTP
flow, edge case, chaos/failure injection , regression, white box, ad-hoc and black-box tests. Any failure or skipped mandatory check
must mark the deployment report FAILED and block deployment. Local DynamoDB Local validation is a
pre-deployment prerequisite, not a cloud deployment result.

## Follow-up queue

This slice is `09`. Next reference in follow-up queue is
`10-CATALOG-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (security/JWT/scopes), then security slices
for order/inventory/payment/invoice/audit/notification/analytics, then outbox Kafka relay/schema
compatibility slices, then remaining deferred slices. No applied slice may be overwritten; create a
new numbered reference `.md` each time.
