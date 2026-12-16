# invoice-service — First Bounded Slice Full Reference

> **Reference order:** 05 of 08 (first-slice service references)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/05-INVOICE-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Service:** `invoice-service`
> **Slice:** First slice — presigned upload, validation/quarantine, documents metadata, download URL, outbox
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
> **Predecessor:** `04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Successor:** `06-AUDIT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** Complete first bounded slice for Invoicing: PostgreSQL/Flyway invoices + documents metadata + outbox, real S3-compatible MinIO storage via AWS SDK v2, presigned PUT upload/GET download URLs, size/content-type/SHA-256/magic-byte validation, real quarantine copy/delete, Problem Details, health endpoints, tests and validation commands.
> **File status marking used by this reference:** All `services/invoice-service/` files are NEW for this slice. `gradle/libs.versions.toml` is UPDATED (adds AWS SDK BOM 2.61.0, S3 module, Testcontainers core alias). Wrapper scripts/jar are COPIED; wrapper properties NEW; lock files GENERATED. Per-file purpose table is in section 1 of this document.
> **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.


This document is the complete implementation reference for the next approved service after
`payment-service`: **`invoice-service`**.

It follows the accepted architecture decisions:

- ADR-0001: Invoicing is the next service in the first vertical slice after catalogue, ordering,
  inventory and payments.
- ADR-0002: `invoice-service` owns PostgreSQL database `invoices` for invoice/document metadata and
  object storage for file bytes; Flyway owns schema migrations.
- ADR-0004: transactional outbox rows are written in the same database transaction as invoice
  state changes.
- ADR-0008 / D-033 / D-034: presigned PUT upload → object storage → validation → event; validation
  includes size, content type, magic bytes, checksum and quarantine; no document bytes in the DB.
- API inventory: `/v1/invoices/upload-requests`, `/v1/invoices/{invoiceId}/complete`,
  `/v1/invoices/{invoiceId}`, `/v1/invoices/{invoiceId}/download-url`; `Idempotency-Key` on unsafe
  commands; RFC 9457 Problem Details; correlation ID propagation; UTC timestamps.
- ADR-0014: independent service Gradle build using shared `build-logic/` and
  `gradle/libs.versions.toml`.

The complete code was validated in a temporary copy containing `catalog-service`, `order-service`,
`inventory-service`, `payment-service` and the new `invoice-service`:

- Eclipse Temurin `21.0.13.1+2`
- Gradle `9.9.4` wrapper with verified SHA-256
- Spring Boot `4.2.0`
- PostgreSQL `18.7` via Testcontainers `2.0.5`
- PostgreSQL JDBC `42.7.15`
- Flyway `13.14.0` (`spring-boot-starter-flyway`, `flyway-core`,
  `flyway-database-postgresql`)
- AWS SDK for Java v2 BOM `2.61.0`, S3 module
- MinIO `cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a`
  (AGPLv3 local proof image, release `RELEASE.2026-11-23T00-10-37Z`) via Testcontainers generic container
- Docker Phase A stack (Engine `28.3.3`)

Validation result:

```text
BUILD SUCCESSFUL in 17s
14 actionable tasks: 14 executed

FileValidationTest > validatesMagicBytesAndSha256() PASSED
InvoiceServiceIntegrationTests > missingUploadValidationNotFoundAndHealthContractsWork() PASSED
InvoiceServiceIntegrationTests > invalidMagicBytesAndChecksumMoveObjectToQuarantine() PASSED
InvoiceServiceIntegrationTests > uploadRequestCompleteDownloadLifecycleAndIdempotencyWork() PASSED
```

Also validated at repository root for all five services:

```text
./scripts/verify-wrappers.sh   -> OK for catalog-service, order-service, inventory-service, payment-service, invoice-service
./scripts/build-all.sh         -> BUILD SUCCESSFUL for all five services
```

## Start here — real-life analogy, why it matters, and numbered visual map (reference 05)

**Analogy in plain words:** For an invoice upload, the clerk hands you a one-time drop-box ticket (presigned URL). You put a sealed parcel (file) in the box; the clerk checks size, SHA-256 fingerprint, magic bytes and scans it; suspicious parcels go to the quarantine room instead of the records shelf.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| One-time drop-box ticket | **S3 presigned PUT/GET URL with TTL** | Client uploads/downloads directly to object storage without sharing storage credentials. | Large files through service memory or leaked object-store keys. |
| Sealed parcel checks | **size + SHA-256 + magic bytes + content type validation** | Files must match declared metadata and real file format before processing. | Corrupt/malicious disguised uploads accepted. |
| Quarantine room | **QUARANTINED status + quarantine object key** | Suspicious/failed files are moved away from processed documents. | Bad files mixed with valid invoices. |
| Upload request, metadata and ticket state | **invoice tables + idempotency key + ownership metadata** | Track invoice lifecycle and prevent duplicate upload tickets. | Duplicate/lost invoice records. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply invoice files, migration, MinIO config and tests. | Creates upload-ticket workflow and object storage adapter. | Build passes; MinIO bucket ensure works in tests. |
| 2 | Run InvoiceServiceIntegrationTests with real MinIO digest + PostgreSQL 18.7. | Proves upload/complete/download/quarantine/idempotency. | Invoice tests PASSED (FileValidationTest + 3 integration tests). |
| 3 | Start local MinIO + PostgreSQL and run upload smoke flow. | Confirms presigned URL works outside JUnit. | Upload request 201; PUT 200; complete PROCESSED. |
| 4 | Try invalid magic/checksum upload and observe quarantine. | Demonstrates validation/quarantine branch. | Invoice status QUARANTINED with failure reason. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/invoice-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. POST /v1/invoices/upload-requests returns invoice + presigned URL"]:::step
    S2["2. Client PUTs file directly to MinIO/S3"]:::data
    S3["3. POST /{id}/complete validates size/hash/magic"]:::security
    S4["4. Process document or move to quarantine"]:::warn
    S5["5. Download URL/list metadata verified"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Important implementation notes (validated)

1. **Shared catalog additions for invoice-service:** `awsSdk = "2.61.0"`, `aws-sdk-bom`,
   `aws-sdk-s3`, and `testcontainers-core` (needed for `GenericContainer` with MinIO). All other
   libraries were already in the catalog after the order/inventory/payment references.
2. **Real object storage in tests:** integration tests start PostgreSQL `18.7` and the pinned MinIO
   image, create the bucket automatically, upload through a presigned PUT URL, download through a
   presigned GET URL, and verify the SHA-256 of downloaded bytes.
3. **No document bytes in PostgreSQL:** `invoices` stores metadata/status/object key; `documents`
   stores validated metadata and checksum; file bytes live only in object storage.
4. **Validation rules on `complete`:** object must exist (`INVOICE_UPLOAD_NOT_READY` otherwise),
   size must equal expected size (`SIZE_MISMATCH`), content type must match (`CONTENT_TYPE_MISMATCH`),
   SHA-256 must equal expected SHA-256 (`CHECKSUM_MISMATCH`), and magic bytes must match the declared
   content type (`MAGIC_BYTES_MISMATCH`; PDF `%PDF-`, PNG signature, JPEG SOI).
5. **Quarantine is real:** validation failure copies the object to `quarantine/<original-key>`,
   deletes the original upload key, updates invoice status to `QUARANTINED`, records failure reason
   and writes `invoices.invoice.failed.v1` outbox row with `quarantineReference`. No `documents`
   row is created; `download-url` returns `409 INVOICE_NOT_READY`.
6. **Idempotency:** upload requests are unique by `(order_id, idempotency_key)` plus request hash;
   replay returns same invoice/object key and a fresh presigned URL; same key with different payload
   returns `409 IDEMPOTENCY_KEY_REUSED`. `complete` is idempotent by invoice terminal state
   (`PROCESSED`/`QUARANTINED` returns existing state without duplicate documents/events).
7. **Presigned URLs:** upload request returns short-lived presigned PUT URL; `download-url` only
   returns a presigned GET URL when invoice status is `PROCESSED`, otherwise `409 INVOICE_NOT_READY`.
8. **Supported content types and max size** are configuration-driven under
   `ecommerce.invoices.storage.allowed-content-types` and `max-size-bytes` (default 10 MiB).
9. **MinIO image licensing:** Chainguard MinIO image is AGPLv3; used only as a local proof service,
   pinned by digest; do not redistribute the image. A future platform decision may replace the
   local adapter; the `InvoiceStorage` port isolates that change.
10. **Use `./gradlew bootRun`, not `./gradlew run`.** Testcontainers tests require Docker running.
11. **`-Xlint:all -Werror` and Checkstyle are active:** custom exceptions include
    `serialVersionUID = 1L`; tests have no unused imports.
12. **Do not create tests under `src/main/test`.** Correct source set is `src/test/java`.

## Scope of this first invoice slice

Implemented:

- `POST /v1/invoices/upload-requests` — validates contentType/size/fileName/sha256, creates invoice
  metadata in `UPLOAD_REQUESTED`, writes `invoices.invoice.upload_requested.v1` outbox row, returns
  presigned PUT URL/objectKey/expiry; requires `Idempotency-Key`.
- `POST /v1/invoices/{invoiceId}/complete` — verifies uploaded object metadata/bytes, transitions
  to `PROCESSED` with `documents` row + `invoices.invoice.processed.v1` outbox row, or quarantines
  to `QUARANTINED` + `invoices.invoice.failed.v1`; requires `Idempotency-Key`.
- `GET /v1/invoices/{invoiceId}` — returns metadata/status/failure reason.
- `GET /v1/invoices/{invoiceId}/download-url` — returns presigned GET URL for `PROCESSED` invoices
  only.
- PostgreSQL schema: `invoices`, `documents`, `outbox`, constraints and indexes.
- S3-compatible storage adapter (`S3InvoiceStorage`) using AWS SDK v2 S3Client/S3Presigner with
  path-style access for local MinIO.
- RFC 9457 Problem Details with stable codes and correlation ID; `/health/live`, DB-backed
  `/health/ready`, `/actuator/info`.
- Integration tests with real PostgreSQL 18.7 + MinIO Testcontainers, real presigned PUT/GET,
  real quarantine copy/delete, real outbox rows and checksum/magic-byte validation.
- Dockerfile, service README, wrapper checksum and root build scripts compatibility.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- OAuth2 resource-server/JWT security, `invoices.write` / `invoices.read.own` /
  `invoices.read.all` scopes and ownership checks.
- Automatic object-storage event notifications/queue consumer; this slice uses explicit
  `complete` confirmation. Architecture target remains storage-event authoritative.
- Malware scanning engine (extension point only in v1).
- List endpoint with cursor pagination (`GET /v1/invoices` filtering by orderId/status).
- Outbox Kafka relay to `ecom.invoices.v1` and schema compatibility proof.
- Object lifecycle/retention IaC, archive, cloud deployment and Docker image digest pinning.
- Order-service synchronous order-reference validation call (`GET /internal/v1/orders/{id}/reference`).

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
│   └── libs.versions.toml                         # UPDATE: add AWS SDK BOM/S3 + Testcontainers core
└── services/
    └── invoice-service/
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
        │   │   ├── java/com/example/ecommerce/invoice/
        │   │   │   ├── InvoiceServiceApplication.java
        │   │   │   ├── api/
        │   │   │   │   ├── DownloadUrlResponse.java
        │   │   │   │   ├── InvoiceController.java
        │   │   │   │   ├── InvoiceResponse.java
        │   │   │   │   ├── ProblemDetailsExceptionHandler.java
        │   │   │   │   ├── UploadRequest.java
        │   │   │   │   └── UploadRequestResponse.java
        │   │   │   ├── config/
        │   │   │   │   ├── ClockConfig.java
        │   │   │   │   ├── InvoiceStorageProperties.java
        │   │   │   │   └── ObjectStorageConfig.java
        │   │   │   ├── domain/
        │   │   │   │   ├── Document.java
        │   │   │   │   ├── IdempotencyConflictException.java
        │   │   │   │   ├── Invoice.java
        │   │   │   │   ├── InvoiceNotFoundException.java
        │   │   │   │   ├── InvoiceNotReadyException.java
        │   │   │   │   ├── InvoiceStatus.java
        │   │   │   │   └── InvoiceUploadNotReadyException.java
        │   │   │   ├── outbox/
        │   │   │   │   ├── InvoiceEventFactory.java
        │   │   │   │   └── OutboxEvent.java
        │   │   │   ├── repository/
        │   │   │   │   ├── InvoiceRepository.java
        │   │   │   │   └── JdbcInvoiceRepository.java
        │   │   │   ├── service/
        │   │   │   │   ├── FileValidation.java
        │   │   │   │   ├── InvoiceService.java
        │   │   │   │   └── UploadRequestResult.java
        │   │   │   ├── storage/
        │   │   │   │   ├── InvoiceStorage.java
        │   │   │   │   ├── S3InvoiceStorage.java
        │   │   │   │   └── StoredObject.java
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java
        │   │   │       └── PlatformHealthController.java
        │   │   └── resources/
        │   │       ├── application-local.yml
        │   │       ├── application.yml
        │   │       └── db/migration/V1__create_invoices_schema.sql
        │   └── test/
        │       └── java/com/example/ecommerce/invoice/
        │           ├── FileValidationTest.java
        │           └── InvoiceServiceIntegrationTests.java
        ├── gradle.lockfile                       # generated by --write-locks
        └── settings-gradle.lockfile              # generated by --write-locks
```

---

# 1. File purposes (complete mapping)

| Full relative path from workspace root | Status | Purpose |
|---|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | UPDATED | Shared version catalog; adds AWS SDK BOM 2.61.0, S3 module and Testcontainers core alias used by invoice-service. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/settings.gradle` | NEW | Independent service build settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Spring Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 distribution URL and verified SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/Dockerfile` | NEW | Multi-stage root-context container build; runs the Spring Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/README.md` | NEW | Service scope, deferred items, local MinIO/PostgreSQL commands and usage notes. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml` | NEW | Base configuration: datasource env overrides, Flyway, Actuator, storage endpoint/bucket/limits/content types. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql` | NEW | Flyway schema for invoices, documents metadata, outbox and constraints/indexes. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/InvoiceServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/InvoiceStorageProperties.java` | NEW | Typed binding for ecommerce.invoices.storage configuration (endpoint, credentials, bucket, TTL, size/type limits). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java` | NEW | Creates path-style S3Client and S3Presigner beans for MinIO/S3-compatible local storage. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/CorrelationIdFilter.java` | NEW | Accepts/validates X-Correlation-Id or generates UUID; propagates MDC and echoes response header. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/PlatformHealthController.java` | NEW | Exposes /health/live and DB-backed /health/ready endpoints. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceStatus.java` | NEW | Invoice lifecycle enum UPLOAD_REQUESTED, PROCESSED, QUARANTINED with terminal check. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Invoice.java` | NEW | Invoice aggregate record including metadata, object key, expiry, timestamps, failure reason and version. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Document.java` | NEW | Validated document metadata record stored in PostgreSQL documents table. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotFoundException.java` | NEW | Domain exception mapped to 404 INVOICE_NOT_FOUND. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceUploadNotReadyException.java` | NEW | Domain exception mapped to 409 INVOICE_UPLOAD_NOT_READY when complete is called before object upload. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotReadyException.java` | NEW | Domain exception mapped to 409 INVOICE_NOT_READY for download-url before PROCESSED. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/IdempotencyConflictException.java` | NEW | Domain exception mapped to 409 IDEMPOTENCY_KEY_REUSED for reused upload key with different payload. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/OutboxEvent.java` | NEW | Transactional outbox event record written in the same DB transaction as invoice mutations. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/InvoiceEventFactory.java` | NEW | Builds envelope + headers/payload JSON for upload_requested, processed and failed invoice events. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/StoredObject.java` | NEW | Value record for object HEAD metadata (size, content type). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/InvoiceStorage.java` | NEW | Storage port: presigned PUT/GET URLs, HEAD, byte download and quarantine move. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/S3InvoiceStorage.java` | NEW | S3-compatible adapter using AWS SDK v2 S3Client/S3Presigner; ensures bucket, presigns, reads, copies to quarantine and deletes upload key. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequest.java` | NEW | Validated upload-request JSON DTO (orderId, safe fileName, contentType, sizeBytes, sha256). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequestResponse.java` | NEW | Response DTO returning invoiceId, objectKey, presigned uploadUrl, expiry and metadata. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceResponse.java` | NEW | Invoice metadata/status response DTO. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/DownloadUrlResponse.java` | NEW | Response DTO for short-lived presigned download URL. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java` | NEW | REST controller exposing upload-requests, complete, get invoice and download-url endpoints. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper with stable codes, correlation ID and validation errors. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/FileValidation.java` | NEW | Pure helper for SHA-256 hex and PDF/PNG/JPEG magic-byte validation. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/UploadRequestResult.java` | NEW | Application result pairing created/replayed invoice with a freshly presigned upload URL. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java` | NEW | Use cases: idempotent upload request, complete validation/quarantine/processed flow, read, download URL; transactions and outbox emission. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java` | NEW | Persistence port for invoices, documents and outbox writes. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java` | NEW | JDBC implementation with row mapping, optimistic version updates, document/outbox inserts and FOR UPDATE lookup. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/FileValidationTest.java` | NEW | Unit test for magic bytes and SHA-256 helper. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 + MinIO Testcontainers, presigned upload/download, quarantine, idempotency, validation and health contracts. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradlew` | COPIED | Gradle wrapper Unix script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar copied from an existing verified service (binary, not pasted). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle.lockfile` | GENERATED | Generated and committed dependency lock file produced by --write-locks. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/settings-gradle.lockfile` | GENERATED | Generated and committed settings/buildscript lock file produced by --write-locks. |

`build-logic/` plugins, `config/checkstyle/checkstyle.xml` and root scripts do **not** need code
changes for this slice; scripts auto-discover `services/*/gradlew`.

---

# 2. Shared version catalog update

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full path from application repository root:
`gradle/libs.versions.toml`

Replace with this complete content (adds AWS SDK BOM 2.61.0, S3 module and Testcontainers core):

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

# 3. invoice-service build and runtime files

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/settings.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/settings.gradle`

Full path from application repository root:
`services/invoice-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'invoice-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/build.gradle`

Full path from application repository root:
`services/invoice-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Invoicing bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql
    implementation platform(libs.aws.sdk.bom)
    implementation libs.aws.sdk.s3

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.core
    testImplementation libs.testcontainers.postgresql
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.properties`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.properties`

Full path from application repository root:
`services/invoice-service/gradle/wrapper/gradle-wrapper.properties`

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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/Dockerfile`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/Dockerfile`

Full path from application repository root:
`services/invoice-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/invoice-service/Dockerfile -t ecom-invoice-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/invoice-service services/invoice-service
RUN chmod +x services/invoice-service/gradlew \
    && cd services/invoice-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/invoice-service/build/libs/invoice-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/README.md`

Full path from application repository root:
`services/invoice-service/README.md`

```markdown
# invoice-service — Invoicing bounded context

First bounded implementation slice for Invoicing with PostgreSQL metadata and real S3-compatible
object storage (MinIO in local tests):

- `POST /v1/invoices/upload-requests` — create invoice metadata + presigned PUT URL with
  `Idempotency-Key`; writes `invoices.invoice.upload_requested.v1` outbox row
- `POST /v1/invoices/{invoiceId}/complete` — validate uploaded object (size, content type, SHA-256,
  magic bytes) → `PROCESSED` or quarantine to `QUARANTINED`; writes processed/failed outbox rows
- `GET /v1/invoices/{invoiceId}` — invoice metadata/status
- `GET /v1/invoices/{invoiceId}/download-url` — short-lived presigned GET URL only when `PROCESSED`
- No document bytes are stored in PostgreSQL; documents metadata lives in `documents`; object bytes
  live in the bucket.

## Boundary and deferred items

- The first slice accepts only `application/pdf`, `image/png` and `image/jpeg`; max size is
  configured in `application.yml`. Magic bytes, expected SHA-256 and expected size are verified.
- Failed validation copies the object to the `quarantine/` prefix, deletes the upload key, marks the
  invoice `QUARANTINED` and writes `invoices.invoice.failed.v1` with a reason code.
- Out of scope: OAuth2/JWT security and scope checks, list/cursor pagination, storage event
  notifications/queue consumer (client `complete` is the explicit confirmation in this slice),
  malware scanning engine, object-lifecycle IaC, outbox Kafka relay, cloud deployment and Docker
  digest pinning.

## Local MinIO + PostgreSQL

```bash
docker run --rm -d --name ecom-invoice-minio \
  -p 127.0.0.1:19000:9000 -p 127.0.0.1:19001:9001 \
  -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin \
  cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a \
  server /tmp/data --address ":9000" --console-address ":9001"

docker run --rm -d --name ecom-invoice-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=invoices -e POSTGRES_USER=invoices -e POSTGRES_PASSWORD=invoices \
  postgres:18.7
```

Run:

```bash
cd services/invoice-service
DB_URL=jdbc:postgresql://localhost:5432/invoices \
DB_USERNAME=invoices \
DB_PASSWORD=invoices \
INVOICE_STORAGE_ENDPOINT=http://127.0.0.1:19000 \
INVOICE_STORAGE_BUCKET=invoice-documents \
INVOICE_STORAGE_ACCESS_KEY=minioadmin \
INVOICE_STORAGE_SECRET_KEY=minioadmin \
./gradlew --no-daemon bootRun
```

The Chainguard MinIO image is AGPLv3; local proof only, not redistributed by this repository.
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml`

Full path from application repository root:
`services/invoice-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: invoice-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/invoices}
    username: ${DB_USERNAME:invoices}
    password: ${DB_PASSWORD:invoices}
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
    name: invoice-service
    description: Invoicing bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  invoices:
    storage:
      endpoint: ${INVOICE_STORAGE_ENDPOINT:http://127.0.0.1:19000}
      region: ${INVOICE_STORAGE_REGION:us-east-1}
      access-key: ${INVOICE_STORAGE_ACCESS_KEY:minioadmin}
      secret-key: ${INVOICE_STORAGE_SECRET_KEY:minioadmin}
      bucket: ${INVOICE_STORAGE_BUCKET:invoice-documents}
      presign-ttl: ${INVOICE_PRESIGN_TTL:PT10M}
      max-size-bytes: ${INVOICE_MAX_SIZE_BYTES:10485760}
      allowed-content-types:
        - application/pdf
        - image/png
        - image/jpeg
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application-local.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application-local.yml`

Full path from application repository root:
`services/invoice-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql`

Full path from application repository root:
`services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql`

```sql
CREATE TABLE invoices (
    id VARCHAR(64) PRIMARY KEY,
    order_id VARCHAR(128) NOT NULL,
    status VARCHAR(32) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    content_type VARCHAR(128) NOT NULL,
    expected_size_bytes BIGINT NOT NULL CHECK (expected_size_bytes > 0),
    expected_sha256 CHAR(64) NOT NULL,
    object_key VARCHAR(512) NOT NULL,
    upload_expires_at TIMESTAMPTZ NOT NULL,
    uploaded_at TIMESTAMPTZ NULL,
    processed_at TIMESTAMPTZ NULL,
    failure_reason VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT uq_invoices_order_idem UNIQUE (order_id, idempotency_key),
    CONSTRAINT ck_invoices_status CHECK (status IN ('UPLOAD_REQUESTED', 'PROCESSED', 'QUARANTINED')),
    CONSTRAINT ck_invoices_sha256 CHECK (expected_sha256 ~ '^[a-f0-9]{64}$')
);

CREATE INDEX idx_invoices_order_id ON invoices (order_id);
CREATE INDEX idx_invoices_status ON invoices (status);
CREATE INDEX idx_invoices_created_at ON invoices (created_at DESC);

CREATE TABLE documents (
    id VARCHAR(64) PRIMARY KEY,
    invoice_id VARCHAR(64) NOT NULL UNIQUE REFERENCES invoices (id) ON DELETE CASCADE,
    object_key VARCHAR(512) NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    content_type VARCHAR(128) NOT NULL,
    actual_size_bytes BIGINT NOT NULL CHECK (actual_size_bytes > 0),
    actual_sha256 CHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_documents_sha256 CHECK (actual_sha256 ~ '^[a-f0-9]{64}$')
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

# 4. Main Java source files

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/InvoiceServiceApplication.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/InvoiceServiceApplication.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/InvoiceServiceApplication.java`

```java
package com.example.ecommerce.invoice;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class InvoiceServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(InvoiceServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/DownloadUrlResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/DownloadUrlResponse.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/DownloadUrlResponse.java`

```java
package com.example.ecommerce.invoice.api;

import java.time.Instant;

public record DownloadUrlResponse(String invoiceId, String downloadUrl, Instant expiresAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.service.InvoiceService;
import com.example.ecommerce.invoice.service.UploadRequestResult;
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
@RequestMapping("/v1/invoices")
public class InvoiceController {
    private final InvoiceService invoiceService;

    public InvoiceController(InvoiceService invoiceService) {
        this.invoiceService = invoiceService;
    }

    @PostMapping("/upload-requests")
    @ResponseStatus(HttpStatus.CREATED)
    public UploadRequestResponse createUploadRequest(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody UploadRequest request) {
        UploadRequestResult result = invoiceService.createUploadRequest(idempotencyKey, request);
        return UploadRequestResponse.from(result.invoice(), result.uploadUrl());
    }

    @PostMapping("/{invoiceId}/complete")
    public InvoiceResponse complete(
            @PathVariable("invoiceId") String invoiceId,
            @RequestHeader("Idempotency-Key") String idempotencyKey) {
        Invoice invoice = invoiceService.complete(invoiceId, idempotencyKey);
        return InvoiceResponse.from(invoice);
    }

    @GetMapping("/{invoiceId}")
    public InvoiceResponse getInvoice(@PathVariable("invoiceId") String invoiceId) {
        return InvoiceResponse.from(invoiceService.getInvoice(invoiceId));
    }

    @GetMapping("/{invoiceId}/download-url")
    public DownloadUrlResponse getDownloadUrl(@PathVariable("invoiceId") String invoiceId) {
        return invoiceService.createDownloadUrl(invoiceId);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceResponse.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceResponse.java`

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;

import java.time.Instant;

public record InvoiceResponse(
        String invoiceId,
        String orderId,
        String status,
        String fileName,
        String contentType,
        long sizeBytes,
        String sha256,
        String objectKey,
        Instant uploadExpiresAt,
        Instant uploadedAt,
        Instant processedAt,
        String failureReason,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static InvoiceResponse from(Invoice invoice) {
        return new InvoiceResponse(
                invoice.id(),
                invoice.orderId(),
                invoice.status().name(),
                invoice.fileName(),
                invoice.contentType(),
                invoice.expectedSizeBytes(),
                invoice.expectedSha256(),
                invoice.objectKey(),
                invoice.uploadExpiresAt(),
                invoice.uploadedAt(),
                invoice.processedAt(),
                invoice.failureReason(),
                invoice.correlationId(),
                invoice.createdAt(),
                invoice.updatedAt(),
                invoice.version());
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.IdempotencyConflictException;
import com.example.ecommerce.invoice.domain.InvoiceNotFoundException;
import com.example.ecommerce.invoice.domain.InvoiceNotReadyException;
import com.example.ecommerce.invoice.domain.InvoiceUploadNotReadyException;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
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
    @ExceptionHandler(InvoiceNotFoundException.class)
    ProblemDetail handleNotFound(InvoiceNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Invoice not found", "INVOICE_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceUploadNotReadyException.class)
    ProblemDetail handleUploadNotReady(InvoiceUploadNotReadyException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Upload not found", "INVOICE_UPLOAD_NOT_READY",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceNotReadyException.class)
    ProblemDetail handleNotReady(InvoiceNotReadyException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Invoice not ready", "INVOICE_NOT_READY",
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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequest.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequest.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequest.java`

```java
package com.example.ecommerce.invoice.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record UploadRequest(
        @NotBlank @Size(max = 128) String orderId,
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,128}$") String fileName,
        @NotBlank @Size(max = 128) String contentType,
        @NotNull @Min(1) @Max(1_000_000_000L) Long sizeBytes,
        @NotBlank @Pattern(regexp = "^[a-f0-9]{64}$") String sha256) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequestResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequestResponse.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequestResponse.java`

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;

import java.time.Instant;

public record UploadRequestResponse(
        String invoiceId,
        String orderId,
        String status,
        String objectKey,
        String uploadUrl,
        String contentType,
        long sizeBytes,
        String sha256,
        Instant expiresAt,
        Instant createdAt) {

    public static UploadRequestResponse from(Invoice invoice, String uploadUrl) {
        return new UploadRequestResponse(
                invoice.id(),
                invoice.orderId(),
                invoice.status().name(),
                invoice.objectKey(),
                uploadUrl,
                invoice.contentType(),
                invoice.expectedSizeBytes(),
                invoice.expectedSha256(),
                invoice.uploadExpiresAt(),
                invoice.createdAt());
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ClockConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ClockConfig.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ClockConfig.java`

```java
package com.example.ecommerce.invoice.config;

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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/InvoiceStorageProperties.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/InvoiceStorageProperties.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/InvoiceStorageProperties.java`

```java
package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;

@ConfigurationProperties(prefix = "ecommerce.invoices.storage")
public class InvoiceStorageProperties {
    private String endpoint;
    private String region;
    private String accessKey;
    private String secretKey;
    private String bucket;
    private Duration presignTtl = Duration.ofMinutes(10);
    private long maxSizeBytes = 10L * 1024L * 1024L;
    private List<String> allowedContentTypes = new ArrayList<>(List.of("application/pdf", "image/png", "image/jpeg"));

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

    public String getBucket() {
        return bucket;
    }

    public void setBucket(String bucket) {
        this.bucket = bucket;
    }

    public Duration getPresignTtl() {
        return presignTtl;
    }

    public void setPresignTtl(Duration presignTtl) {
        this.presignTtl = presignTtl;
    }

    public long getMaxSizeBytes() {
        return maxSizeBytes;
    }

    public void setMaxSizeBytes(long maxSizeBytes) {
        this.maxSizeBytes = maxSizeBytes;
    }

    public List<String> getAllowedContentTypes() {
        return allowedContentTypes;
    }

    public void setAllowedContentTypes(List<String> allowedContentTypes) {
        this.allowedContentTypes = allowedContentTypes;
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java`

```java
package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3Configuration;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;

import java.net.URI;

@Configuration
@EnableConfigurationProperties(InvoiceStorageProperties.class)
public class ObjectStorageConfig {
    @Bean
    S3Client s3Client(InvoiceStorageProperties properties) {
        return S3Client.builder()
                .endpointOverride(URI.create(properties.getEndpoint()))
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties))
                .serviceConfiguration(S3Configuration.builder().pathStyleAccessEnabled(true).build())
                .build();
    }

    @Bean
    S3Presigner s3Presigner(InvoiceStorageProperties properties) {
        return S3Presigner.builder()
                .endpointOverride(URI.create(properties.getEndpoint()))
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties))
                .serviceConfiguration(S3Configuration.builder().pathStyleAccessEnabled(true).build())
                .build();
    }

    private static StaticCredentialsProvider credentials(InvoiceStorageProperties properties) {
        return StaticCredentialsProvider.create(
                AwsBasicCredentials.create(properties.getAccessKey(), properties.getSecretKey()));
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Document.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Document.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Document.java`

```java
package com.example.ecommerce.invoice.domain;

import java.time.Instant;

public record Document(
        String id,
        String invoiceId,
        String objectKey,
        String fileName,
        String contentType,
        long actualSizeBytes,
        String actualSha256,
        Instant createdAt) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/IdempotencyConflictException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/IdempotencyConflictException.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/IdempotencyConflictException.java`

```java
package com.example.ecommerce.invoice.domain;

public class IdempotencyConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public IdempotencyConflictException(String message) {
        super(message);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Invoice.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Invoice.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Invoice.java`

```java
package com.example.ecommerce.invoice.domain;

import java.time.Instant;

public record Invoice(
        String id,
        String orderId,
        InvoiceStatus status,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        String fileName,
        String contentType,
        long expectedSizeBytes,
        String expectedSha256,
        String objectKey,
        Instant uploadExpiresAt,
        Instant uploadedAt,
        Instant processedAt,
        String failureReason,
        Instant createdAt,
        Instant updatedAt,
        long version) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotFoundException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotFoundException.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotFoundException.java`

```java
package com.example.ecommerce.invoice.domain;

public class InvoiceNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceNotFoundException(String invoiceId) {
        super("Invoice not found: " + invoiceId);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotReadyException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotReadyException.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotReadyException.java`

```java
package com.example.ecommerce.invoice.domain;

public class InvoiceNotReadyException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceNotReadyException(String invoiceId, String status) {
        super("Invoice " + invoiceId + " is not ready for download; status=" + status);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceStatus.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceStatus.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceStatus.java`

```java
package com.example.ecommerce.invoice.domain;

public enum InvoiceStatus {
    UPLOAD_REQUESTED,
    PROCESSED,
    QUARANTINED;

    public boolean isTerminal() {
        return this == PROCESSED || this == QUARANTINED;
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceUploadNotReadyException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceUploadNotReadyException.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceUploadNotReadyException.java`

```java
package com.example.ecommerce.invoice.domain;

public class InvoiceUploadNotReadyException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceUploadNotReadyException(String invoiceId) {
        super("Uploaded object not found for invoice: " + invoiceId);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/InvoiceEventFactory.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/InvoiceEventFactory.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/InvoiceEventFactory.java`

```java
package com.example.ecommerce.invoice.outbox;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

@Component
public class InvoiceEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public InvoiceEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent uploadRequested(Invoice invoice) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("orderId", invoice.orderId());
        payload.put("objectKey", invoice.objectKey());
        payload.put("expiresAt", invoice.uploadExpiresAt().toString());
        payload.put("contentType", invoice.contentType());
        payload.put("sizeBytes", invoice.expectedSizeBytes());
        return build(invoice, "invoices.invoice.upload_requested.v1",
                "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value", payload);
    }

    public OutboxEvent processed(Invoice invoice, Document document) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("orderId", invoice.orderId());
        payload.put("documentId", document.id());
        payload.put("objectKey", document.objectKey());
        payload.put("status", invoice.status().name());
        payload.put("contentType", document.contentType());
        payload.put("sizeBytes", document.actualSizeBytes());
        payload.put("processedAt", invoice.processedAt().toString());
        return build(invoice, "invoices.invoice.processed.v1",
                "ecom.invoices.v1-invoices.invoice.processed.v1-value", payload);
    }

    public OutboxEvent failed(Invoice invoice) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("orderId", invoice.orderId());
        payload.put("reasonCode", invoice.failureReason());
        payload.put("quarantineReference", invoice.objectKey());
        payload.put("failedAt", invoice.uploadedAt().toString());
        return build(invoice, "invoices.invoice.failed.v1",
                "ecom.invoices.v1-invoices.invoice.failed.v1-value", payload);
    }

    private OutboxEvent build(Invoice invoice, String eventType, String schemaSubject,
                              Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "invoice-service");
        envelope.put("aggregateType", "Invoice");
        envelope.put("aggregateId", invoice.id());
        envelope.put("correlationId", invoice.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", invoice.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, invoice.id(),
                    payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/OutboxEvent.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/OutboxEvent.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/OutboxEvent.java`

```java
package com.example.ecommerce.invoice.outbox;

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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java`

```java
package com.example.ecommerce.invoice.repository;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.outbox.OutboxEvent;

import java.util.Optional;

public interface InvoiceRepository {
    Optional<Invoice> findById(String invoiceId);

    Optional<Invoice> findByIdForUpdate(String invoiceId);

    Optional<Invoice> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey);

    void insert(Invoice invoice, OutboxEvent event);

    void markProcessed(Invoice invoice, Document document, OutboxEvent event);

    void markQuarantined(Invoice invoice, OutboxEvent event);
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java`

```java
package com.example.ecommerce.invoice.repository;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.outbox.OutboxEvent;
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
public class JdbcInvoiceRepository implements InvoiceRepository {
    private static final String INVOICE_COLUMNS = """
            id, order_id, status, idempotency_key, request_hash, correlation_id, file_name,
            content_type, expected_size_bytes, expected_sha256, object_key, upload_expires_at,
            uploaded_at, processed_at, failure_reason, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcInvoiceRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<Invoice> findById(String invoiceId) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS + " FROM invoices WHERE id = ?", invoiceId);
    }

    @Override
    public Optional<Invoice> findByIdForUpdate(String invoiceId) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS
                + " FROM invoices WHERE id = ? FOR UPDATE", invoiceId);
    }

    @Override
    public Optional<Invoice> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS
                + " FROM invoices WHERE order_id = ? AND idempotency_key = ?", orderId, idempotencyKey);
    }

    @Override
    public void insert(Invoice invoice, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO invoices (
                            id, order_id, status, idempotency_key, request_hash, correlation_id,
                            file_name, content_type, expected_size_bytes, expected_sha256,
                            object_key, upload_expires_at, uploaded_at, processed_at,
                            failure_reason, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                invoice.id(), invoice.orderId(), invoice.status().name(), invoice.idempotencyKey(),
                invoice.requestHash(), invoice.correlationId(), invoice.fileName(), invoice.contentType(),
                invoice.expectedSizeBytes(), invoice.expectedSha256(), invoice.objectKey(),
                toOffsetDateTime(invoice.uploadExpiresAt()), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.createdAt()), toOffsetDateTime(invoice.updatedAt()),
                invoice.version());
        insertOutbox(event);
    }

    @Override
    public void markProcessed(Invoice invoice, Document document, OutboxEvent event) {
        int rows = jdbcTemplate.update("""
                        UPDATE invoices
                        SET status = ?, object_key = ?, uploaded_at = ?, processed_at = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                invoice.status().name(), invoice.objectKey(), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.updatedAt()), invoice.version(),
                invoice.id(), invoice.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for invoice " + invoice.id());
        }
        jdbcTemplate.update("""
                        INSERT INTO documents (
                            id, invoice_id, object_key, file_name, content_type,
                            actual_size_bytes, actual_sha256, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                document.id(), document.invoiceId(), document.objectKey(), document.fileName(),
                document.contentType(), document.actualSizeBytes(), document.actualSha256(),
                toOffsetDateTime(document.createdAt()));
        insertOutbox(event);
    }

    @Override
    public void markQuarantined(Invoice invoice, OutboxEvent event) {
        int rows = jdbcTemplate.update("""
                        UPDATE invoices
                        SET status = ?, object_key = ?, uploaded_at = ?, processed_at = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                invoice.status().name(), invoice.objectKey(), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.updatedAt()), invoice.version(),
                invoice.id(), invoice.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for invoice " + invoice.id());
        }
        insertOutbox(event);
    }

    private Optional<Invoice> queryInvoice(String sql, Object... args) {
        List<Invoice> invoices = jdbcTemplate.query(sql, (rs, rowNum) -> mapInvoice(rs), args);
        return invoices.stream().findFirst();
    }

    private static Invoice mapInvoice(ResultSet rs) throws SQLException {
        return new Invoice(
                rs.getString("id"),
                rs.getString("order_id"),
                InvoiceStatus.valueOf(rs.getString("status")),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                rs.getString("file_name"),
                rs.getString("content_type"),
                rs.getLong("expected_size_bytes"),
                rs.getString("expected_sha256"),
                rs.getString("object_key"),
                toInstant(rs.getObject("upload_expires_at", OffsetDateTime.class)),
                toInstant(rs.getObject("uploaded_at", OffsetDateTime.class)),
                toInstant(rs.getObject("processed_at", OffsetDateTime.class)),
                rs.getString("failure_reason"),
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
        return instant == null ? null : OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/FileValidation.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/FileValidation.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/FileValidation.java`

```java
package com.example.ecommerce.invoice.service;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public final class FileValidation {
    private static final byte[] PDF_MAGIC = "%PDF-".getBytes(StandardCharsets.US_ASCII);
    private static final byte[] PNG_MAGIC = new byte[] {(byte) 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A};
    private static final byte[] JPEG_MAGIC = new byte[] {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF};

    private FileValidation() {
    }

    public static String sha256Hex(byte[] bytes) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(bytes);
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }

    public static boolean magicBytesMatch(String contentType, byte[] bytes) {
        return switch (contentType) {
            case "application/pdf" -> startsWith(bytes, PDF_MAGIC);
            case "image/png" -> startsWith(bytes, PNG_MAGIC);
            case "image/jpeg" -> startsWith(bytes, JPEG_MAGIC);
            default -> false;
        };
    }

    private static boolean startsWith(byte[] bytes, byte[] prefix) {
        if (bytes.length < prefix.length) {
            return false;
        }
        for (int i = 0; i < prefix.length; i++) {
            if (bytes[i] != prefix[i]) {
                return false;
            }
        }
        return true;
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java`

```java
package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.api.DownloadUrlResponse;
import com.example.ecommerce.invoice.api.UploadRequest;
import com.example.ecommerce.invoice.config.InvoiceStorageProperties;
import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.IdempotencyConflictException;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceNotFoundException;
import com.example.ecommerce.invoice.domain.InvoiceNotReadyException;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.domain.InvoiceUploadNotReadyException;
import com.example.ecommerce.invoice.outbox.InvoiceEventFactory;
import com.example.ecommerce.invoice.outbox.OutboxEvent;
import com.example.ecommerce.invoice.repository.InvoiceRepository;
import com.example.ecommerce.invoice.storage.InvoiceStorage;
import com.example.ecommerce.invoice.storage.StoredObject;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

@Service
public class InvoiceService {
    private final InvoiceRepository repository;
    private final InvoiceEventFactory eventFactory;
    private final InvoiceStorage storage;
    private final InvoiceStorageProperties properties;
    private final Clock clock;

    public InvoiceService(
            InvoiceRepository repository,
            InvoiceEventFactory eventFactory,
            InvoiceStorage storage,
            InvoiceStorageProperties properties,
            Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.storage = storage;
        this.properties = properties;
        this.clock = clock;
    }

    @Transactional
    public UploadRequestResult createUploadRequest(String idempotencyKey, UploadRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String orderId = requireNonBlank(request.orderId(), "orderId");
        String fileName = request.fileName().trim();
        String contentType = request.contentType().trim().toLowerCase();
        long sizeBytes = request.sizeBytes();
        String sha256 = request.sha256().trim().toLowerCase();
        if (!properties.getAllowedContentTypes().contains(contentType)) {
            throw new IllegalArgumentException("Unsupported content type: " + contentType);
        }
        if (sizeBytes > properties.getMaxSizeBytes()) {
            throw new IllegalArgumentException("File size exceeds maximum allowed bytes: "
                    + properties.getMaxSizeBytes());
        }
        String requestHash = requestHash(orderId, fileName, contentType, sizeBytes, sha256);

        Optional<Invoice> existing = repository.findByOrderIdAndIdempotencyKey(orderId, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different upload request");
            }
            Invoice invoice = existing.get();
            String uploadUrl = storage.createUploadUrl(
                    invoice.objectKey(), invoice.contentType(), properties.getPresignTtl());
            return new UploadRequestResult(invoice, uploadUrl);
        }

        Instant now = clock.instant();
        String invoiceId = "inv_" + UUID.randomUUID().toString().replace("-", "");
        String objectKey = "uploads/" + invoiceId + "/" + fileName;
        Invoice invoice = new Invoice(
                invoiceId,
                orderId,
                InvoiceStatus.UPLOAD_REQUESTED,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                fileName,
                contentType,
                sizeBytes,
                sha256,
                objectKey,
                now.plus(properties.getPresignTtl()),
                null,
                null,
                null,
                now,
                now,
                0);
        OutboxEvent event = eventFactory.uploadRequested(invoice);
        repository.insert(invoice, event);
        String uploadUrl = storage.createUploadUrl(objectKey, contentType, properties.getPresignTtl());
        return new UploadRequestResult(invoice, uploadUrl);
    }

    @Transactional
    public Invoice complete(String invoiceId, String idempotencyKey) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        Invoice current = repository.findByIdForUpdate(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        if (current.status().isTerminal()) {
            return current;
        }
        Optional<StoredObject> head = storage.headObject(current.objectKey());
        if (head.isEmpty()) {
            throw new InvoiceUploadNotReadyException(invoiceId);
        }
        Instant now = clock.instant();
        String failureReason = validateUploadedObject(current, head.get());
        if (failureReason != null) {
            String quarantineKey = "quarantine/" + current.objectKey();
            String quarantinedKey = storage.quarantine(current.objectKey(), quarantineKey);
            Invoice quarantined = new Invoice(
                    current.id(), current.orderId(), InvoiceStatus.QUARANTINED,
                    current.idempotencyKey(), current.requestHash(), current.correlationId(),
                    current.fileName(), current.contentType(), current.expectedSizeBytes(),
                    current.expectedSha256(), quarantinedKey, current.uploadExpiresAt(),
                    now, null, failureReason, current.createdAt(), now, current.version() + 1);
            repository.markQuarantined(quarantined, eventFactory.failed(quarantined));
            return quarantined;
        }
        byte[] bytes = storage.getObjectBytes(current.objectKey());
        String actualSha256 = FileValidation.sha256Hex(bytes);
        Document document = new Document(
                "doc_" + UUID.randomUUID().toString().replace("-", ""),
                current.id(),
                current.objectKey(),
                current.fileName(),
                current.contentType(),
                bytes.length,
                actualSha256,
                now);
        Invoice processed = new Invoice(
                current.id(), current.orderId(), InvoiceStatus.PROCESSED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.fileName(), current.contentType(), current.expectedSizeBytes(),
                current.expectedSha256(), current.objectKey(), current.uploadExpiresAt(),
                now, now, null, current.createdAt(), now, current.version() + 1);
        repository.markProcessed(processed, document, eventFactory.processed(processed, document));
        return processed;
    }

    @Transactional(readOnly = true)
    public Invoice getInvoice(String invoiceId) {
        return repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
    }

    @Transactional(readOnly = true)
    public DownloadUrlResponse createDownloadUrl(String invoiceId) {
        Invoice invoice = repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        if (invoice.status() != InvoiceStatus.PROCESSED) {
            throw new InvoiceNotReadyException(invoiceId, invoice.status().name());
        }
        Instant expiresAt = clock.instant().plus(properties.getPresignTtl());
        String downloadUrl = storage.createDownloadUrl(invoice.objectKey(), properties.getPresignTtl());
        return new DownloadUrlResponse(invoiceId, downloadUrl, expiresAt);
    }

    private String validateUploadedObject(Invoice invoice, StoredObject stored) {
        if (stored.sizeBytes() != invoice.expectedSizeBytes()) {
            return "SIZE_MISMATCH";
        }
        if (stored.contentType() == null
                || !stored.contentType().toLowerCase().startsWith(invoice.contentType())) {
            return "CONTENT_TYPE_MISMATCH";
        }
        byte[] bytes = storage.getObjectBytes(invoice.objectKey());
        if (bytes.length != invoice.expectedSizeBytes()) {
            return "SIZE_MISMATCH";
        }
        String actualSha256 = FileValidation.sha256Hex(bytes);
        if (!actualSha256.equals(invoice.expectedSha256())) {
            return "CHECKSUM_MISMATCH";
        }
        if (!FileValidation.magicBytesMatch(invoice.contentType(), bytes)) {
            return "MAGIC_BYTES_MISMATCH";
        }
        return null;
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String requestHash(
            String orderId, String fileName, String contentType, long sizeBytes, String sha256) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest((orderId + "|" + fileName + "|" + contentType + "|" + sizeBytes + "|" + sha256)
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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/UploadRequestResult.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/UploadRequestResult.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/UploadRequestResult.java`

```java
package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.domain.Invoice;

public record UploadRequestResult(Invoice invoice, String uploadUrl) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/InvoiceStorage.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/InvoiceStorage.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/InvoiceStorage.java`

```java
package com.example.ecommerce.invoice.storage;

import java.time.Duration;
import java.util.Optional;

public interface InvoiceStorage {
    String createUploadUrl(String objectKey, String contentType, Duration expiry);

    String createDownloadUrl(String objectKey, Duration expiry);

    Optional<StoredObject> headObject(String objectKey);

    byte[] getObjectBytes(String objectKey);

    String quarantine(String sourceKey, String targetKey);
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/S3InvoiceStorage.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/S3InvoiceStorage.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/S3InvoiceStorage.java`

```java
package com.example.ecommerce.invoice.storage;

import com.example.ecommerce.invoice.config.InvoiceStorageProperties;
import jakarta.annotation.PostConstruct;
import org.springframework.stereotype.Component;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.CopyObjectRequest;
import software.amazon.awssdk.services.s3.model.CreateBucketRequest;
import software.amazon.awssdk.services.s3.model.DeleteObjectRequest;
import software.amazon.awssdk.services.s3.model.GetObjectRequest;
import software.amazon.awssdk.services.s3.model.HeadBucketRequest;
import software.amazon.awssdk.services.s3.model.HeadObjectRequest;
import software.amazon.awssdk.services.s3.model.HeadObjectResponse;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
import software.amazon.awssdk.services.s3.model.S3Exception;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.model.GetObjectPresignRequest;
import software.amazon.awssdk.services.s3.presigner.model.PutObjectPresignRequest;

import java.time.Duration;
import java.util.Optional;

@Component
public class S3InvoiceStorage implements InvoiceStorage {
    private final S3Client s3Client;
    private final S3Presigner s3Presigner;
    private final InvoiceStorageProperties properties;

    public S3InvoiceStorage(
            S3Client s3Client, S3Presigner s3Presigner, InvoiceStorageProperties properties) {
        this.s3Client = s3Client;
        this.s3Presigner = s3Presigner;
        this.properties = properties;
    }

    @PostConstruct
    void ensureBucket() {
        try {
            s3Client.headBucket(HeadBucketRequest.builder().bucket(properties.getBucket()).build());
        } catch (S3Exception ex) {
            if (ex.statusCode() == 404) {
                s3Client.createBucket(CreateBucketRequest.builder().bucket(properties.getBucket()).build());
            } else {
                throw ex;
            }
        }
    }

    @Override
    public String createUploadUrl(String objectKey, String contentType, Duration expiry) {
        PutObjectRequest put = PutObjectRequest.builder()
                .bucket(properties.getBucket())
                .key(objectKey)
                .contentType(contentType)
                .build();
        PutObjectPresignRequest presignRequest = PutObjectPresignRequest.builder()
                .signatureDuration(expiry)
                .putObjectRequest(put)
                .build();
        return s3Presigner.presignPutObject(presignRequest).url().toString();
    }

    @Override
    public String createDownloadUrl(String objectKey, Duration expiry) {
        GetObjectRequest get = GetObjectRequest.builder()
                .bucket(properties.getBucket())
                .key(objectKey)
                .build();
        GetObjectPresignRequest presignRequest = GetObjectPresignRequest.builder()
                .signatureDuration(expiry)
                .getObjectRequest(get)
                .build();
        return s3Presigner.presignGetObject(presignRequest).url().toString();
    }

    @Override
    public Optional<StoredObject> headObject(String objectKey) {
        try {
            HeadObjectResponse response = s3Client.headObject(HeadObjectRequest.builder()
                    .bucket(properties.getBucket())
                    .key(objectKey)
                    .build());
            return Optional.of(new StoredObject(response.contentLength(), response.contentType()));
        } catch (S3Exception ex) {
            if (ex.statusCode() == 404) {
                return Optional.empty();
            }
            throw ex;
        }
    }

    @Override
    public byte[] getObjectBytes(String objectKey) {
        return s3Client.getObjectAsBytes(GetObjectRequest.builder()
                .bucket(properties.getBucket())
                .key(objectKey)
                .build()).asByteArray();
    }

    @Override
    public String quarantine(String sourceKey, String targetKey) {
        s3Client.copyObject(CopyObjectRequest.builder()
                .sourceBucket(properties.getBucket())
                .sourceKey(sourceKey)
                .destinationBucket(properties.getBucket())
                .destinationKey(targetKey)
                .build());
        s3Client.deleteObject(DeleteObjectRequest.builder()
                .bucket(properties.getBucket())
                .key(sourceKey)
                .build());
        return targetKey;
    }

}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/StoredObject.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/StoredObject.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/StoredObject.java`

```java
package com.example.ecommerce.invoice.storage;

public record StoredObject(long sizeBytes, String contentType) {
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/CorrelationIdFilter.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/CorrelationIdFilter.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.invoice.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/PlatformHealthController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/PlatformHealthController.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/PlatformHealthController.java`

```java
package com.example.ecommerce.invoice.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/FileValidationTest.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/FileValidationTest.java`

Full path from application repository root:
`services/invoice-service/src/test/java/com/example/ecommerce/invoice/FileValidationTest.java`

```java
package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.service.FileValidation;
import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class FileValidationTest {
    @Test
    void validatesMagicBytesAndSha256() {
        byte[] pdf = "%PDF-1.4 proof".getBytes(StandardCharsets.US_ASCII);
        byte[] png = new byte[] {(byte) 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 1};
        byte[] jpeg = new byte[] {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF, 1};
        byte[] text = "not-a-pdf".getBytes(StandardCharsets.US_ASCII);

        assertTrue(FileValidation.magicBytesMatch("application/pdf", pdf));
        assertTrue(FileValidation.magicBytesMatch("image/png", png));
        assertTrue(FileValidation.magicBytesMatch("image/jpeg", jpeg));
        assertFalse(FileValidation.magicBytesMatch("application/pdf", text));
        assertFalse(FileValidation.magicBytesMatch("text/plain", pdf));
        assertEquals(64, FileValidation.sha256Hex(pdf).length());
        assertEquals(FileValidation.sha256Hex(pdf), FileValidation.sha256Hex(pdf));
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

Full path from application repository root:
`services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

```java
package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.service.FileValidation;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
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
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class InvoiceServiceIntegrationTests {
    static final String MINIO_IMAGE =
            "cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a";
    static final String BUCKET = "invoice-documents";

    private static final class MinioContainer extends GenericContainer<MinioContainer> {
        MinioContainer(DockerImageName image) {
            super(image);
            addEnv("MINIO_ROOT_USER", "minioadmin");
            addEnv("MINIO_ROOT_PASSWORD", "minioadmin");
            setCommand("server", "/tmp/data", "--address", ":9000", "--console-address", ":9001");
            addExposedPort(9000);
            setWaitStrategy(Wait.forHttp("/minio/health/live").forPort(9000)
                    .withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final MinioContainer MINIO = new MinioContainer(DockerImageName.parse(MINIO_IMAGE));

    static {
        POSTGRES.start();
        MINIO.start();
    }

    @DynamicPropertySource
    static void externalProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.invoices.storage.endpoint",
                () -> "http://127.0.0.1:" + MINIO.getMappedPort(9000));
        registry.add("ecommerce.invoices.storage.region", () -> "us-east-1");
        registry.add("ecommerce.invoices.storage.access-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.secret-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.bucket", () -> BUCKET);
        registry.add("ecommerce.invoices.storage.presign-ttl", () -> "PT10M");
        registry.add("ecommerce.invoices.storage.max-size-bytes", () -> "10485760");
    }

    @AfterAll
    static void stopContainers() {
        MINIO.close();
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
    void uploadRequestCompleteDownloadLifecycleAndIdempotencyWork() throws Exception {
        byte[] bytes = "%PDF-1.4 synthetic invoice proof".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        String requestBody = uploadBody("ord_inv_1", "invoice.pdf", "application/pdf", bytes.length, sha256);

        HttpResponse<String> uploadRequest = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-1", requestBody);
        assertEquals(201, uploadRequest.statusCode(), uploadRequest.body());
        String invoiceId = JsonPath.read(uploadRequest.body(), "$.invoiceId");
        String objectKey = JsonPath.read(uploadRequest.body(), "$.objectKey");
        String uploadUrl = JsonPath.read(uploadRequest.body(), "$.uploadUrl");
        assertTrue(invoiceId.startsWith("inv_"));
        assertEquals("UPLOAD_REQUESTED", JsonPath.read(uploadRequest.body(), "$.status"));
        assertTrue(objectKey.startsWith("uploads/" + invoiceId + "/"));
        assertNotNull(uploadUrl);
        assertEquals("corr-inv-1", uploadRequest.headers().firstValue("X-Correlation-Id").orElse(null));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.upload_requested.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> replay = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-2", requestBody);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(invoiceId, JsonPath.read(replay.body(), "$.invoiceId"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM invoices WHERE order_id = 'ord_inv_1'", Integer.class));

        HttpResponse<String> conflict = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-3",
                uploadBody("ord_inv_1", "invoice.pdf", "application/pdf", bytes.length, "0".repeat(64)));
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));

        HttpResponse<String> putResponse = putPresigned(uploadUrl, bytes, "application/pdf");
        assertEquals(200, putResponse.statusCode(), putResponse.body());

        HttpResponse<String> complete = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-inv-1", "corr-inv-4");
        assertEquals(200, complete.statusCode(), complete.body());
        assertEquals("PROCESSED", JsonPath.read(complete.body(), "$.status"));
        assertNotNull(JsonPath.read(complete.body(), "$.processedAt"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, invoiceId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> completeReplay = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-inv-2", "corr-inv-5");
        assertEquals(200, completeReplay.statusCode(), completeReplay.body());
        assertEquals("PROCESSED", JsonPath.read(completeReplay.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, invoiceId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> fetched = get("/v1/invoices/" + invoiceId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("PROCESSED", JsonPath.read(fetched.body(), "$.status"));
        assertEquals("invoice.pdf", JsonPath.read(fetched.body(), "$.fileName"));

        HttpResponse<String> download = get("/v1/invoices/" + invoiceId + "/download-url");
        assertEquals(200, download.statusCode(), download.body());
        String downloadUrl = JsonPath.read(download.body(), "$.downloadUrl");
        HttpResponse<byte[]> downloaded = client.send(
                HttpRequest.newBuilder(URI.create(downloadUrl)).timeout(Duration.ofSeconds(10)).GET().build(),
                HttpResponse.BodyHandlers.ofByteArray());
        assertEquals(200, downloaded.statusCode());
        assertEquals(sha256, FileValidation.sha256Hex(downloaded.body()));
    }

    @Test
    void invalidMagicBytesAndChecksumMoveObjectToQuarantine() throws Exception {
        byte[] notPdf = "this is not a pdf".getBytes(StandardCharsets.US_ASCII);
        String badMagicSha = FileValidation.sha256Hex(notPdf);
        HttpResponse<String> badMagicRequest = post("/v1/invoices/upload-requests", "up-quar-1", "corr-quar-1",
                uploadBody("ord_inv_quar_1", "bad.pdf", "application/pdf", notPdf.length, badMagicSha));
        assertEquals(201, badMagicRequest.statusCode(), badMagicRequest.body());
        String badMagicId = JsonPath.read(badMagicRequest.body(), "$.invoiceId");
        String badMagicUrl = JsonPath.read(badMagicRequest.body(), "$.uploadUrl");
        assertEquals(200, putPresigned(badMagicUrl, notPdf, "application/pdf").statusCode());
        HttpResponse<String> badMagicComplete = postNoBody("/v1/invoices/" + badMagicId + "/complete",
                "complete-quar-1", "corr-quar-2");
        assertEquals(200, badMagicComplete.statusCode(), badMagicComplete.body());
        assertEquals("QUARANTINED", JsonPath.read(badMagicComplete.body(), "$.status"));
        assertEquals("MAGIC_BYTES_MISMATCH", JsonPath.read(badMagicComplete.body(), "$.failureReason"));
        String quarantinedKey = JsonPath.read(badMagicComplete.body(), "$.objectKey");
        assertTrue(quarantinedKey.startsWith("quarantine/"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, badMagicId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.failed.v1'
                """, Integer.class, badMagicId));
        String failedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'invoices.invoice.failed.v1'
                """, String.class, badMagicId);
        assertTrue(failedPayload.contains("MAGIC_BYTES_MISMATCH"));
        assertTrue(failedPayload.contains("quarantine/"));

        HttpResponse<String> downloadNotReady = get("/v1/invoices/" + badMagicId + "/download-url");
        assertEquals(409, downloadNotReady.statusCode(), downloadNotReady.body());
        assertEquals("INVOICE_NOT_READY", JsonPath.read(downloadNotReady.body(), "$.code"));

        byte[] goodPdf = "%PDF-1.7 valid bytes".getBytes(StandardCharsets.US_ASCII);
        HttpResponse<String> checksumRequest = post("/v1/invoices/upload-requests", "up-quar-2", "corr-quar-3",
                uploadBody("ord_inv_quar_2", "wrong-sha.pdf", "application/pdf", goodPdf.length, "a".repeat(64)));
        assertEquals(201, checksumRequest.statusCode(), checksumRequest.body());
        String checksumId = JsonPath.read(checksumRequest.body(), "$.invoiceId");
        String checksumUrl = JsonPath.read(checksumRequest.body(), "$.uploadUrl");
        assertEquals(200, putPresigned(checksumUrl, goodPdf, "application/pdf").statusCode());
        HttpResponse<String> checksumComplete = postNoBody("/v1/invoices/" + checksumId + "/complete",
                "complete-quar-2", "corr-quar-4");
        assertEquals(200, checksumComplete.statusCode(), checksumComplete.body());
        assertEquals("QUARANTINED", JsonPath.read(checksumComplete.body(), "$.status"));
        assertEquals("CHECKSUM_MISMATCH", JsonPath.read(checksumComplete.body(), "$.failureReason"));
    }

    @Test
    void missingUploadValidationNotFoundAndHealthContractsWork() throws Exception {
        byte[] bytes = "%PDF-1.4 missing upload".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        HttpResponse<String> uploadRequest = post("/v1/invoices/upload-requests", "up-missing-1", "corr-missing-1",
                uploadBody("ord_inv_missing_1", "missing.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(201, uploadRequest.statusCode(), uploadRequest.body());
        String invoiceId = JsonPath.read(uploadRequest.body(), "$.invoiceId");
        HttpResponse<String> complete = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-missing-1", "corr-missing-2");
        assertEquals(409, complete.statusCode(), complete.body());
        assertEquals("INVOICE_UPLOAD_NOT_READY", JsonPath.read(complete.body(), "$.code"));

        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/invoices/upload-requests"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(uploadBody(
                        "ord_x", "x.pdf", "application/pdf", bytes.length, sha256)))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = post("/v1/invoices/upload-requests", "up-invalid-1", "corr-invalid-1", """
                {"orderId":"","fileName":"bad name","contentType":"text/plain","sizeBytes":0,"sha256":"short"}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unsupportedType = post("/v1/invoices/upload-requests", "up-invalid-2", "corr-invalid-2",
                uploadBody("ord_inv_x", "file.txt", "text/plain", 5, "b".repeat(64)));
        assertEquals(400, unsupportedType.statusCode(), unsupportedType.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(unsupportedType.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/invoices/inv_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("INVOICE_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("invoice-service"));
    }

    private static String uploadBody(String orderId, String fileName, String contentType, long size, String sha256) {
        return """
                {"orderId":"%s","fileName":"%s","contentType":"%s","sizeBytes":%d,"sha256":"%s"}
                """.formatted(orderId, fileName, contentType, size, sha256);
    }

    private HttpResponse<String> putPresigned(String url, byte[] bytes, String contentType) throws Exception {
        HttpRequest request = HttpRequest.newBuilder(URI.create(url))
                .header("Content-Type", contentType)
                .timeout(Duration.ofSeconds(10))
                .PUT(HttpRequest.BodyPublishers.ofByteArray(bytes))
                .build();
        return client.send(request, HttpResponse.BodyHandlers.ofString());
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

mkdir -p "$APP_ROOT/services/invoice-service/gradle/wrapper"
cp "$APP_ROOT/services/payment-service/gradlew" "$APP_ROOT/services/invoice-service/gradlew"
cp "$APP_ROOT/services/payment-service/gradlew.bat" "$APP_ROOT/services/invoice-service/gradlew.bat"
cp "$APP_ROOT/services/payment-service/gradle/wrapper/gradle-wrapper.jar" \
   "$APP_ROOT/services/invoice-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/invoice-service/gradlew"
```

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

Generate and commit lock files by running the first build with `--write-locks`:

```text
services/invoice-service/gradle.lockfile
services/invoice-service/settings-gradle.lockfile
```

---

# 7. Pre-build sanity checks

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/invoice-service/settings.gradle"
test -s "$APP_ROOT/services/invoice-service/build.gradle"
test -s "$APP_ROOT/services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql"
test -s "$APP_ROOT/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/invoice-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/invoice-service/settings.gradle"
grep -q "aws-sdk-s3" "$APP_ROOT/gradle/libs.versions.toml"
grep -q "testcontainers-core" "$APP_ROOT/gradle/libs.versions.toml"
```

All `settings.gradle` files must be non-empty. Do not create tests under `src/main/test`.

---

# 8. Complete validation commands

Set Temurin 21 and run from the invoice-service directory:

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/invoice-service"

java -version
./gradlew --no-daemon --console=plain --version
./gradlew --no-daemon --console=plain --write-locks clean build
```

Docker must be running because Testcontainers starts PostgreSQL `18.7` and the pinned MinIO image
(`cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a`).
If the image is not present locally, Docker must be able to pull it from `cgr.dev`.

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

FileValidationTest > validatesMagicBytesAndSha256() PASSED
InvoiceServiceIntegrationTests > missingUploadValidationNotFoundAndHealthContractsWork() PASSED
InvoiceServiceIntegrationTests > invalidMagicBytesAndChecksumMoveObjectToQuarantine() PASSED
InvoiceServiceIntegrationTests > uploadRequestCompleteDownloadLifecycleAndIdempotencyWork() PASSED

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

Expected: all five services build and test successfully.

## Manual local run and smoke test

Start MinIO and PostgreSQL 18.7:

```bash
docker run --rm -d --name ecom-invoice-minio \
  -p 127.0.0.1:19000:9000 -p 127.0.0.1:19001:9001 \
  -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin \
  cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a \
  server /tmp/data --address ":9000" --console-address ":9001"

docker run --rm -d --name ecom-invoice-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=invoices -e POSTGRES_USER=invoices -e POSTGRES_PASSWORD=invoices \
  postgres:18.7
```

Run service (terminal 1):

```bash
cd "$APP_ROOT/services/invoice-service"
DB_URL=jdbc:postgresql://localhost:5432/invoices \
DB_USERNAME=invoices \
DB_PASSWORD=invoices \
INVOICE_STORAGE_ENDPOINT=http://127.0.0.1:19000 \
INVOICE_STORAGE_BUCKET=invoice-documents \
INVOICE_STORAGE_ACCESS_KEY=minioadmin \
INVOICE_STORAGE_SECRET_KEY=minioadmin \
./gradlew --no-daemon bootRun
```

Create a small synthetic PDF and compute checksum/size on macOS:

```bash
printf '%%PDF-1.4 synthetic invoice proof' > synthetic-invoice.pdf
SHA=$(shasum -a 256 synthetic-invoice.pdf | awk '{print $1}')
SIZE=$(wc -c < synthetic-invoice.pdf | tr -d ' ')

curl -i -X POST http://localhost:8080/v1/invoices/upload-requests \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-invoice-001' \
  -H 'X-Correlation-Id: local-invoice-1' \
  -d "{\"orderId\":\"ord_demo_001\",\"fileName\":\"synthetic-invoice.pdf\",\"contentType\":\"application/pdf\",\"sizeBytes\":$SIZE,\"sha256\":\"$SHA\"}"
```

Expected: HTTP `201`, `invoiceId` starting `inv_`, `objectKey` starting `uploads/`, `uploadUrl`.
Then PUT the file to the returned `uploadUrl` and call complete:

```bash
curl -i -X PUT '<UPLOAD_URL>' \
  -H 'Content-Type: application/pdf' \
  --data-binary @synthetic-invoice.pdf

curl -i -X POST http://localhost:8080/v1/invoices/<INVOICE_ID>/complete \
  -H 'Idempotency-Key: demo-complete-001' \
  -H 'X-Correlation-Id: local-invoice-2'

curl -i http://localhost:8080/v1/invoices/<INVOICE_ID>
curl -i http://localhost:8080/v1/invoices/<INVOICE_ID>/download-url
```

Verify outbox rows:

```bash
docker exec -i ecom-invoice-postgres psql -U invoices -d invoices -c \
  "select event_type, aggregate_id, published_at from outbox order by created_at;"
```

Cleanup:

```bash
docker rm -f ecom-invoice-postgres ecom-invoice-minio
```

## Optional Docker build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/invoice-service/Dockerfile -t ecom-invoice-service:dev .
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
| `invoice-service` | PostgreSQL `invoices` + S3-compatible object storage, Flyway | `com.example.ecommerce.invoice` | **This reference:** presigned upload, complete validation/quarantine, documents metadata, download URL, outbox |
| `audit-service` | PostgreSQL `audit` monthly partitions, Flyway | `com.example.ecommerce.audit` | **NEXT PENDING:** append-only `audit_records`, consumer of all business topics, no write API; archive deferred |
| `notification-service` | PostgreSQL `notifications`, Flyway | `com.example.ecommerce.notification` | **PENDING after audit:** delivery attempts/retries; `notifications.notification.sent/failed.v1`; synthetic contact table |
| `analytics-service` | PostgreSQL read models, Flyway | `com.example.ecommerce.analytics` | **PENDING after notification:** read-only query API; Flink owns projections; no direct consumer in Flink profile |

## Suggested next order

1. **`audit-service`** (next service, reference not created yet): append-only audit record model,
   consumer/idempotent ingestion boundary (synthetic local ingestion or explicit event acceptance),
   query API for audit records with filtering; no write API; monthly partition plan and archive
   deferred.
2. `notification-service` (after audit): delivery attempts/retries with synthetic contact table.
3. `analytics-service` (after notification): read-only projections API.
4. `catalog-service` product API slice with DynamoDB access-pattern tests and outbox.
5. Security slice (OAuth2 resource server/JWT/scopes/object-level authorization) across services and
   outbox Kafka relay/schema compatibility with Kafka 4.4.0 / Spring Kafka 4.2.0 / Confluent 8.4.1.
