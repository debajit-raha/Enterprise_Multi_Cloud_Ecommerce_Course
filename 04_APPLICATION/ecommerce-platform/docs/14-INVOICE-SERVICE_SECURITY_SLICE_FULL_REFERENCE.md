# 14 — invoice-service — Security Slice (OAuth2 Resource Server, Scopes, Invoice Ownership / IDOR Protection and RFC 9457 Security Errors) Full Reference

> **Reference order:** 14 of creation log (follow-up reference 06; first-slice references are 01–08)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/14-INVOICE-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Service:** `invoice-service`
> **Slice:** FOLLOW-UP UPDATE slice — OAuth2 resource-server security, JWT issuer/audience validation, `invoices.write` / `invoices.read.own` / `invoices.read.all` scopes, deny-by-default, persisted invoice ownership with IDOR protection on metadata/complete/download URLs and RFC 9457 401/403 responses
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build` passed; invoice + security/ownership/IDOR tests all passed)
> **Predecessor references:** `05-INVOICE-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` (invoice first slice, immutable) and `13-PAYMENT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (latest applied security reference)
> **Successor in follow-up queue:** `15-AUDIT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** provide the complete self-contained implementation and validation reference for the `invoice-service` security slice. It secures invoice upload-request/complete/metadata/download-url APIs with Spring Security OAuth2 resource-server JWT validation against a real local Keycloak 26.8.2 container, enforces `invoices.write` / `invoices.read.own` / `invoices.read.all` scopes with deny-by-default, persists invoice owner and enforces object-level ownership on reads, completion and presigned download URLs (blocking cross-customer IDOR and idempotent-replay leakage), and returns RFC 9457 Problem Details for 401/403 with correlation IDs. This is a new numbered reference; reference `05` remains immutable.
> **File status marking used by this reference:** Existing invoice-service files changed by this slice are `UPDATED`; new files are `NEW`; unchanged wrapper files are `COPIED`/`REFERENCE CHECK`; lockfiles are `GENERATED`. `gradle/libs.versions.toml` is unchanged by this slice because reference `10` already added the `spring-security-oauth2-resource-server` alias.
> **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later slice (for example `15-AUDIT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`); never overwrite this document or edit applied files for an unrelated feature slice.
> **Production deployment gate:** no deployment is allowed unless all applicable feature gates pass — unit/integration/contract/smoke/edge-case/chaos/black-box/complete HTTP flow tests with real local dependencies (PostgreSQL 18.7, MinIO and Keycloak 26.8.2 Testcontainers) — and a deployment report is generated showing PASS for every required check. A failed or skipped gate must produce a FAILED deployment report and block deployment. No production cloud claim is made from local database/MinIO/Keycloak results; real S3/cloud behavior and production identity-provider federation require an approved cloud lab with account/region/budget.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 14)

**Analogy in plain words:** The records room has two keys: one to file/complete your own invoices, one to read all invoices for auditors. The clerk checks owner label on each folder so you cannot read another folder by guessing its ID; the drop-box ticket (presigned URL) is guarded too.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Two kinds of keys | **invoices.write, invoices.read.own, invoices.read.all scopes** | Owners modify/read own; auditor reads all. | Unauthorized upload/list/download. |
| Name on folder matches you | **ownerRef checked on get/list/complete/download** | Blocks cross-customer IDOR even with valid ID. | Customer A reads B invoice. |
| Replay ticket isolation | **idempotency key request hash + owner check** | Same key cannot leak another owner invoice. | Idempotency replay cross-tenant leak. |
| Safe errors | **401/403 Problem Details without storage secrets/URLs** | No sensitive URL/token leakage. | Presigned URL/secret exposure. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply invoice SecurityConfig/actor/error handlers/test updates. | Implements ownership and scope controls. | Build passes. |
| 2 | Run invoice tests with real Keycloak + PostgreSQL + MinIO. | Proves 401/403, IDOR rejection, replay isolation. | Invoice tests PASSED. |
| 3 | User B tries GET/complete/download User A invoice. | Verifies ownership. | 403 FORBIDDEN. |
| 4 | User without invoices.write tries upload request. | Verifies scope. | 403 FORBIDDEN. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/invoice-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Validate JWT audience/issuer"]:::security
    S2["2. Require write/read.own/read.all scope by route"]:::security
    S3["3. Check invoice ownerRef against token customer"]:::security
    S4["4. Guard upload/complete/download/presigned URL"]:::data
    S5["5. Real Keycloak+Postgres+MinIO tests prove IDOR blocks"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Why this is a follow-up slice on an applied service

`invoice-service` first slice was applied and validated from reference `05`. Per the immutability
rule, reference `05` and its files are not overwritten; this new numbered reference documents the
complete security update slice and exactly which files are `UPDATED`/`NEW`.

## Invoice-specific security notes (validated)

1. **Object-level ownership is real, not scope-only:** the first slice had no owner column. This
   slice adds migration `V2__add_invoice_owner_ref.sql` and `owner_ref` to the `Invoice` aggregate/
   repository. New upload requests store the authenticated `customer_id` (fallback `sub`) as
   `owner_ref`; legacy rows get `unassigned` so only `invoices.read.all` principals can access them.
2. **IDOR closed on every path:**
   - `GET /v1/invoices/{id}` and `/download-url` require `invoices.read.own` + owner match or
     `invoices.read.all`; other customers get `403 FORBIDDEN` with no metadata or presigned URL.
   - `POST /{id}/complete` requires `invoices.write` and owner match or `invoices.read.all`; check
     runs after row lock and before terminal-state return/object validation/mutation.
   - Idempotent replay of `POST /v1/invoices/upload-requests` with another customer's
     `(orderId, Idempotency-Key)` is rejected `403 FORBIDDEN` before returning invoice ID or URL.
3. **Presigned URLs remain signed boundaries:** upload/download URLs target MinIO/S3 with short TTL
   (`PT10M` default); presigned PUT/GET itself does not carry a JWT, which is expected. Application
   endpoints that mint those URLs are JWT-protected and ownership-checked; download URL is only
   minted for `PROCESSED` invoices and after authorization.
4. **File validation behavior preserved:** PDF/PNG/JPEG content type allow-list, max size, SHA-256,
   size, content-type and magic-byte checks, quarantine copy/delete, invoice status transitions and
   outbox events remain unchanged and still tested.
5. **Real local identity provider, not a mock:** integration tests run the pinned official Keycloak
   image `quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406`
   in `start-dev` mode and configure realm `invoices-proof`, client `invoice-service` (audience
   mapper `invoice-service` plus username-sourced `customer_id` mapper), client `other-client`
   (wrong-audience test), client scopes `invoices.write`, `invoices.read.own`, `invoices.read.all`,
   and users `cust_invoice_admin` (all scopes), `cust_invoice_a`/`cust_invoice_b` (write + read.own),
   `cust_invoice_auditor` (read.all) and `cust_invoice_writer` (write only). Tokens use the real OIDC
   password grant.
6. **Loopback binding is required for HTTP Keycloak 26 dev mode:** Keycloak treats non-loopback
   requests as requiring HTTPS. The test container binds container port `8080` to `127.0.0.1` via
   `withCreateContainerCmdModifier` + `PortBinding(Ports.Binding.bindIp("127.0.0.1"), ...)`. The
   returned container is assigned in the static initializer to avoid ignoring an AutoCloseable
   result (ECJ `-warn:+resource,+unused` reports 0 warnings). Wait strategy uses the real Keycloak
   startup log line `Listening on: http://0.0.0.0:8080` with a 120s timeout.
7. **Issuer normalization:** `SecurityConfig.jwtDecoder` strips a trailing slash from the configured
   issuer, uses `JwtValidators.createDefaultWithIssuer(normalizedIssuer)` (timestamp + issuer) and a
   custom audience validator requiring configured `audience` (`invoice-service`) in `aud`. JWKS is
   loaded from `<issuer>/protocol/openid-connect/certs`.
8. **Scope rules:** `POST /v1/invoices/upload-requests` and `POST /v1/invoices/*/complete` require
   `SCOPE_invoices.write`; `GET /v1/invoices/*` and `GET /v1/invoices/*/download-url` require
   `SCOPE_invoices.read.own` or `SCOPE_invoices.read.all`; public routes `/health/live`,
   `/health/ready`, `/actuator/info`; `anyRequest().denyAll()`.
9. **Problem Details security responses:** `RestAuthenticationEntryPoint` emits
   `401 UNAUTHENTICATED`; `RestAccessDeniedHandler` emits `403 FORBIDDEN`; ownership failure emits
   `403 FORBIDDEN` through `ProblemDetailsExceptionHandler`; all use `application/problem+json`,
   include request instance and `correlationId`. Handlers wrap `response.getOutputStream()` in
   try-with-resources for clean ECJ resource analysis without suppressions.
10. **Stateless / no suppressions:** CSRF disabled only for this stateless bearer-token API, sessions
    `STATELESS`; no cookies/login form/Basic; no `@SuppressWarnings("resource")`; ECJ
    `-warn:+resource,+unused` reports 0 warnings on invoice-service main + test sources.

## Scope of this security slice

Implemented:

- OAuth2 resource server with JWT verification (JWKS), issuer and audience validation.
- Scope-based authorization: `invoices.write`, `invoices.read.own`, `invoices.read.all`;
  deny-by-default.
- Persisted invoice ownership (`owner_ref` migration + domain/repository) and object-level ownership
  checks on complete, metadata, download URL and idempotent upload-request replay.
- RFC 9457 `401 UNAUTHENTICATED` / `403 FORBIDDEN` with correlation ID.
- Real Keycloak Testcontainers + integration test: no token, malformed token, wrong audience,
  customer A create/get/complete/download, customer B get/complete/download denied, customer B
  idempotent-replay denied, auditor read.all can read/download but cannot create, writer-only can
  create but cannot read, presigned upload/download flow still works, public health without token.
- README security/local MinIO+PostgreSQL+Keycloak manual smoke instructions.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- Applying equivalent security slices to audit/notification/analytics services (`15`–`17`).
- List/cursor pagination, storage event notification/queue consumer, malware scanning, object
  lifecycle/KMS SSE/object-lock IaC, production IdP federation, BFF cookies/refresh-token flow,
  mTLS/service mesh, WAF, PQC/TLS lab, Vault/Terraform/IAM IaC, outbox Kafka relay/schema registry,
  real S3 cloud verification, full OpenAPI contract tests, chaos/black-box deployment suite and
  deployment report generation.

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
    └── invoice-service/
        ├── build.gradle                           # UPDATED: + OAuth2 resource server starter
        ├── README.md                              # UPDATED: security + ownership + local Keycloak
        ├── src/main/resources/
        │   ├── application.yml                    # UPDATED: ecommerce.security issuer-uri/audience
        │   └── db/migration/
        │       └── V2__add_invoice_owner_ref.sql  # NEW: owner_ref column
        ├── src/main/java/com/example/ecommerce/invoice/
        │   ├── api/
        │   │   ├── InvoiceController.java         # UPDATED: JwtAuthenticationToken -> InvoiceActor
        │   │   └── ProblemDetailsExceptionHandler.java # UPDATED: InvoiceAccessDeniedException -> 403
        │   ├── config/
        │   │   └── SecurityConfig.java            # NEW
        │   ├── domain/
        │   │   ├── Invoice.java                   # UPDATED: ownerRef
        │   │   └── InvoiceAccessDeniedException.java # NEW
        │   ├── repository/
        │   │   └── JdbcInvoiceRepository.java     # UPDATED: owner_ref select/insert
        │   ├── security/
        │   │   └── InvoiceActor.java              # NEW
        │   ├── service/
        │   │   └── InvoiceService.java            # UPDATED: owner capture + ownership checks
        │   └── web/
        │       ├── RestAuthenticationEntryPoint.java # NEW
        │       └── RestAccessDeniedHandler.java      # NEW
        ├── src/test/java/com/example/ecommerce/invoice/
        │   └── InvoiceServiceIntegrationTests.java # UPDATED: Keycloak + security/IDOR test + auth headers
        ├── gradlew / gradlew.bat / gradle-wrapper.jar # COPIED unchanged
        ├── gradle/wrapper/gradle-wrapper.properties   # REFERENCE CHECK unchanged
        ├── gradle.lockfile                            # GENERATED by --write-locks
        └── settings-gradle.lockfile                   # GENERATED by --write-locks
```

Unchanged files from reference `05` (not modified by this slice): `InvoiceServiceApplication.java`,
`DownloadUrlResponse.java`, `InvoiceResponse.java`, `UploadRequest.java`, `UploadRequestResponse.java`,
`ClockConfig.java`, `InvoiceStorageProperties.java`, `ObjectStorageConfig.java`, `Document.java`,
`IdempotencyConflictException.java`, `InvoiceNotFoundException.java`, `InvoiceNotReadyException.java`,
`InvoiceStatus.java`, `InvoiceUploadNotReadyException.java`, `InvoiceEventFactory.java`,
`OutboxEvent.java`, `InvoiceRepository.java`, `FileValidation.java`, `UploadRequestResult.java`,
`InvoiceStorage.java`, `S3InvoiceStorage.java`, `StoredObject.java`, `CorrelationIdFilter.java`,
`PlatformHealthController.java`, `FileValidationTest.java`, `application-local.yml`,
`V1__create_invoices_schema.sql`, `settings.gradle`, `Dockerfile`, wrapper files, and shared
`gradle/libs.versions.toml` (alias already introduced by reference `10`).

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/invoice-service/build.gradle` | UPDATED | Adds `implementation libs.spring.security.oauth2.resource.server` (alias already added by reference 10) so invoice-service is an OAuth2 resource server. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.security.issuer-uri` (`OAUTH_ISSUER_URI`, default local Keycloak `invoices-proof` realm URL) and `ecommerce.security.audience` (`OAUTH_AUDIENCE`, default `invoice-service`), preserving invoice storage configuration. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/db/migration/V2__add_invoice_owner_ref.sql` | NEW | Adds `owner_ref VARCHAR(128) NOT NULL` to `invoices`; existing legacy rows receive `unassigned` then default is dropped so all new inserts must supply an explicit owner. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/SecurityConfig.java` | NEW | Stateless Spring Security filter chain: public health/info, `invoices.write` upload-request/complete, `invoices.read.own`/`invoices.read.all` invoice metadata and download URL GETs, deny-all fallback, JWT decoder with issuer + audience validation, RFC 9457 entry point/access-denied handlers. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/security/InvoiceActor.java` | NEW | Authenticated actor abstraction: extracts `customer_id` JWT claim (fallback `sub`) and `SCOPE_invoices.read.all`; enforces owner identity for writes and own/all access for reads/downloads. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceAccessDeniedException.java` | NEW | Domain exception for invoice ownership/authorization failures; mapped to `403 FORBIDDEN` Problem Details. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/RestAuthenticationEntryPoint.java` | NEW | Returns `401 UNAUTHENTICATED` Problem Details with correlation ID for missing/invalid/expired/wrong-audience JWT; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/RestAccessDeniedHandler.java` | NEW | Returns `403 FORBIDDEN` Problem Details with correlation ID when authenticated principal lacks required scope; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Invoice.java` | UPDATED | Adds `ownerRef` field to invoice aggregate so object-level ownership is persisted and checked. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java` | UPDATED | Selects/inserts `owner_ref` column alongside existing invoice columns; status update queries preserve owner. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java` | UPDATED | Injects `JwtAuthenticationToken` and converts to `InvoiceActor` on upload-request/complete/get/download-url so service layer enforces ownership. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java` | UPDATED | Stores owner on new upload request; enforces ownership on idempotent replay, complete, get and download-url (allow-listed only for `invoices.read.all`); ownership checked before returning metadata/URL or mutating status. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java` | UPDATED | Adds `InvoiceAccessDeniedException` handler returning `403 FORBIDDEN` RFC 9457 Problem Details with correlation ID. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java` | UPDATED | Adds real Keycloak 26.8.2 Testcontainer (loopback-bound port via static block field reassignment), realm/client/scopes/customer_id mapper/users, bearer headers on existing invoice tests, and security/IDOR test for 401/403/audience/scope/ownership/idempotent-replay isolation + presigned upload/download flow. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/README.md` | UPDATED | Documents scope rules, owner_ref migration/ownership rules, issuer/audience env vars, local MinIO/PostgreSQL/Keycloak run and authenticated smoke calls. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradlew` | COPIED | Gradle wrapper Unix script unchanged from reference 05. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradlew.bat` | COPIED | Gradle wrapper Windows script unchanged. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar unchanged binary. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.properties` | REFERENCE CHECK | Gradle 9.9.4 wrapper pin unchanged. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle.lockfile` | GENERATED | Updated dependency lock file produced by `--write-locks` after adding OAuth2 resource server starter. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/settings-gradle.lockfile` | GENERATED | Settings/buildscript lock file produced by `--write-locks` (verified unchanged state). |

---

# 2. Updated build, runtime, migration and documentation files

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
    implementation libs.spring.security.oauth2.resource.server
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
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/invoices-proof}
    audience: ${OAUTH_AUDIENCE:invoice-service}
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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/db/migration/V2__add_invoice_owner_ref.sql`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/db/migration/V2__add_invoice_owner_ref.sql`

Full path from application repository root:
`services/invoice-service/src/main/resources/db/migration/V2__add_invoice_owner_ref.sql`

```sql
ALTER TABLE invoices
    ADD COLUMN owner_ref VARCHAR(128) NOT NULL DEFAULT 'unassigned';

ALTER TABLE invoices
    ALTER COLUMN owner_ref DROP DEFAULT;
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/README.md`

Full path from application repository root:
`services/invoice-service/README.md`

```markdown
# invoice-service — Invoicing bounded context

First bounded implementation slice for Invoicing with PostgreSQL metadata, real S3-compatible
object storage (MinIO in local tests) and OAuth2 resource-server security with per-customer
invoice ownership:

- `POST /v1/invoices/upload-requests` — create invoice metadata + presigned PUT URL with
  `Idempotency-Key`; requires `invoices.write`; records authenticated customer as `owner_ref`;
  writes `invoices.invoice.upload_requested.v1` outbox row
- `POST /v1/invoices/{invoiceId}/complete` — validate uploaded object (size, content type, SHA-256,
  magic bytes) → `PROCESSED` or quarantine to `QUARANTINED`; requires `invoices.write` and
  ownership (or `invoices.read.all`); writes processed/failed outbox rows
- `GET /v1/invoices/{invoiceId}` — invoice metadata/status; requires `invoices.read.own` with
  ownership or `invoices.read.all`
- `GET /v1/invoices/{invoiceId}/download-url` — short-lived presigned GET URL only when `PROCESSED`;
  requires `invoices.read.own` with ownership or `invoices.read.all`
- No document bytes are stored in PostgreSQL; documents metadata lives in `documents`; object bytes
  live in the bucket.

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `POST /v1/invoices/upload-requests` and `POST /v1/invoices/*/complete` require
  `SCOPE_invoices.write`.
- `GET /v1/invoices/*` and `GET /v1/invoices/*/download-url` require `SCOPE_invoices.read.own` or
  `SCOPE_invoices.read.all`.
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/invoices-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `invoice-service`).
- Customer identity comes from JWT claim `customer_id` (fallback `sub`). New upload requests store
  `owner_ref`; reads/downloads/complete require owner match unless the token has
  `invoices.read.all`. Cross-customer read/download/complete/idempotent replay returns
  `403 FORBIDDEN` without exposing invoice metadata or a presigned URL.
- Migration `V2__add_invoice_owner_ref.sql` adds `owner_ref`; pre-existing legacy rows receive
  `unassigned` so only `invoices.read.all` principals can access them.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope or
  ownership failures return `403 FORBIDDEN`; both include the request correlation ID.

## Boundary and deferred items

- Accepts only `application/pdf`, `image/png` and `image/jpeg`; max size is configured in
  `application.yml`. Magic bytes, expected SHA-256 and expected size are verified.
- Failed validation copies the object to the `quarantine/` prefix, deletes the upload key, marks the
  invoice `QUARANTINED` and writes `invoices.invoice.failed.v1` with a reason code.
- Presigned URLs are short-lived (`PT10M` default) and bound to the target object key/content type;
  they are only generated after authorization.
- Out of scope: list/cursor pagination, storage event notifications/queue consumer (client
  `complete` is the explicit confirmation in this slice), malware scanning engine, object-lifecycle
  IaC, outbox Kafka relay, production IdP federation, cloud deployment and Docker digest pinning.

## Local MinIO + PostgreSQL

Start MinIO and PostgreSQL:

```bash
docker run --rm -d --name ecom-invoice-minio \
  -p 127.0.0.1:19000:9000 \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a \
  server /tmp/data --address :9000 --console-address :9001

docker run --rm -d --name ecom-invoice-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=invoices \
  -e POSTGRES_USER=invoices \
  -e POSTGRES_PASSWORD=invoices \
  postgres:18.7
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode with loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-invoice-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `invoices-proof`, public client `invoice-service` with audience
mapper `invoice-service` and username-sourced `customer_id` mapper, optional scopes
`invoices.write`, `invoices.read.own`, `invoices.read.all`, and synthetic users
`cust_invoice_admin` (all scopes), `cust_invoice_a`/`cust_invoice_b` (write + read.own),
`cust_invoice_auditor` (read.all) and `cust_invoice_writer` (write only). Their usernames are the
customer refs placed in `owner_ref`.

Run the service:

```bash
cd services/invoice-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/invoices-proof \
OAUTH_AUDIENCE=invoice-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/invoices \
INVOICE_STORAGE_ENDPOINT=http://127.0.0.1:19000 \
./gradlew --no-daemon bootRun
```

Smoke upload request with a bearer token carrying `invoices.write invoices.read.own` for
`cust_invoice_a`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/invoices/upload-requests \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-invoice-001' \
  -H 'X-Correlation-Id: local-invoice-1' \
  -d '{"orderId":"ord_demo_1","fileName":"invoice.pdf","contentType":"application/pdf","sizeBytes":29,"sha256":"<sha256>"}'

curl -i http://localhost:8080/v1/invoices/<INVOICE_ID> \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/invoices/<INVOICE_ID>
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

PostgreSQL 18.7, MinIO and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior
remains unverified until the approved cloud lab runs.
```

---

# 3. New security Java files

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/SecurityConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/SecurityConfig.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/SecurityConfig.java`

```java
package com.example.ecommerce.invoice.config;

import com.example.ecommerce.invoice.web.RestAccessDeniedHandler;
import com.example.ecommerce.invoice.web.RestAuthenticationEntryPoint;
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
                        .requestMatchers(HttpMethod.POST, "/v1/invoices/upload-requests")
                        .hasAuthority("SCOPE_invoices.write")
                        .requestMatchers(HttpMethod.POST, "/v1/invoices/*/complete")
                        .hasAuthority("SCOPE_invoices.write")
                        .requestMatchers(HttpMethod.GET, "/v1/invoices/*/download-url")
                        .hasAnyAuthority("SCOPE_invoices.read.own", "SCOPE_invoices.read.all")
                        .requestMatchers(HttpMethod.GET, "/v1/invoices/*")
                        .hasAnyAuthority("SCOPE_invoices.read.own", "SCOPE_invoices.read.all")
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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/security/InvoiceActor.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/security/InvoiceActor.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/security/InvoiceActor.java`

```java
package com.example.ecommerce.invoice.security;

import com.example.ecommerce.invoice.domain.InvoiceAccessDeniedException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.util.StringUtils;

import java.util.Objects;

public record InvoiceActor(String customerRef, boolean canReadAll) {
    public static final String CUSTOMER_ID_CLAIM = "customer_id";
    private static final String SCOPE_PREFIX = "SCOPE_";

    public static InvoiceActor from(JwtAuthenticationToken authentication) {
        Objects.requireNonNull(authentication, "authentication");
        String customerId = authentication.getToken().getClaimAsString(CUSTOMER_ID_CLAIM);
        String subject = authentication.getToken().getSubject();
        String resolved = StringUtils.hasText(customerId) ? customerId.trim() : subject;
        boolean readAll = authentication.getAuthorities().stream()
                .anyMatch(authority -> (SCOPE_PREFIX + "invoices.read.all").equals(authority.getAuthority()));
        return new InvoiceActor(resolved, readAll);
    }

    public String requireOwnerRef() {
        if (!StringUtils.hasText(customerRef)) {
            throw new InvoiceAccessDeniedException(
                    "Authenticated principal has no customer identity for invoice ownership");
        }
        return customerRef;
    }

    public void requireReadAccess(String ownerRef) {
        if (!canReadAll && (customerRef == null || !customerRef.equals(ownerRef))) {
            throw new InvoiceAccessDeniedException("Authenticated customer cannot access this invoice");
        }
    }

    public void requireWriteAccess(String ownerRef) {
        if (!canReadAll && (customerRef == null || !customerRef.equals(ownerRef))) {
            throw new InvoiceAccessDeniedException("Authenticated customer cannot modify this invoice");
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceAccessDeniedException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceAccessDeniedException.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceAccessDeniedException.java`

```java
package com.example.ecommerce.invoice.domain;

public class InvoiceAccessDeniedException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceAccessDeniedException(String message) {
        super(message);
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/RestAuthenticationEntryPoint.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/RestAuthenticationEntryPoint.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/RestAuthenticationEntryPoint.java`

```java
package com.example.ecommerce.invoice.web;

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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/RestAccessDeniedHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/RestAccessDeniedHandler.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/RestAccessDeniedHandler.java`

```java
package com.example.ecommerce.invoice.web;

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

# 4. Updated invoice domain, repository, API, service and integration test (complete files)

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
        String ownerRef,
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
            id, order_id, owner_ref, status, idempotency_key, request_hash, correlation_id, file_name,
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
                            id, order_id, owner_ref, status, idempotency_key, request_hash, correlation_id,
                            file_name, content_type, expected_size_bytes, expected_sha256,
                            object_key, upload_expires_at, uploaded_at, processed_at,
                            failure_reason, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                invoice.id(), invoice.orderId(), invoice.ownerRef(), invoice.status().name(), invoice.idempotencyKey(),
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
                rs.getString("owner_ref"),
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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.security.InvoiceActor;
import com.example.ecommerce.invoice.service.InvoiceService;
import com.example.ecommerce.invoice.service.UploadRequestResult;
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
            @Valid @RequestBody UploadRequest request,
            JwtAuthenticationToken authentication) {
        UploadRequestResult result = invoiceService.createUploadRequest(
                idempotencyKey, request, InvoiceActor.from(authentication));
        return UploadRequestResponse.from(result.invoice(), result.uploadUrl());
    }

    @PostMapping("/{invoiceId}/complete")
    public InvoiceResponse complete(
            @PathVariable("invoiceId") String invoiceId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            JwtAuthenticationToken authentication) {
        Invoice invoice = invoiceService.complete(
                invoiceId, idempotencyKey, InvoiceActor.from(authentication));
        return InvoiceResponse.from(invoice);
    }

    @GetMapping("/{invoiceId}")
    public InvoiceResponse getInvoice(
            @PathVariable("invoiceId") String invoiceId,
            JwtAuthenticationToken authentication) {
        return InvoiceResponse.from(invoiceService.getInvoice(invoiceId, InvoiceActor.from(authentication)));
    }

    @GetMapping("/{invoiceId}/download-url")
    public DownloadUrlResponse getDownloadUrl(
            @PathVariable("invoiceId") String invoiceId,
            JwtAuthenticationToken authentication) {
        return invoiceService.createDownloadUrl(invoiceId, InvoiceActor.from(authentication));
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
import com.example.ecommerce.invoice.domain.InvoiceAccessDeniedException;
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

    @ExceptionHandler(InvoiceAccessDeniedException.class)
    ProblemDetail handleAccessDenied(InvoiceAccessDeniedException ex, HttpServletRequest request) {
        return problem(HttpStatus.FORBIDDEN, "Forbidden", "FORBIDDEN", ex.getMessage(), request);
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
import com.example.ecommerce.invoice.security.InvoiceActor;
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
    public UploadRequestResult createUploadRequest(
            String idempotencyKey, UploadRequest request, InvoiceActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String ownerRef = actor.requireOwnerRef();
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
            actor.requireWriteAccess(invoice.ownerRef());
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
                ownerRef,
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
    public Invoice complete(String invoiceId, String idempotencyKey, InvoiceActor actor) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        Invoice current = repository.findByIdForUpdate(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        actor.requireWriteAccess(current.ownerRef());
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
                    current.id(), current.orderId(), current.ownerRef(), InvoiceStatus.QUARANTINED,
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
                current.id(), current.orderId(), current.ownerRef(), InvoiceStatus.PROCESSED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.fileName(), current.contentType(), current.expectedSizeBytes(),
                current.expectedSha256(), current.objectKey(), current.uploadExpiresAt(),
                now, now, null, current.createdAt(), now, current.version() + 1);
        repository.markProcessed(processed, document, eventFactory.processed(processed, document));
        return processed;
    }

    @Transactional(readOnly = true)
    public Invoice getInvoice(String invoiceId, InvoiceActor actor) {
        Invoice invoice = repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        actor.requireReadAccess(invoice.ownerRef());
        return invoice;
    }

    @Transactional(readOnly = true)
    public DownloadUrlResponse createDownloadUrl(String invoiceId, InvoiceActor actor) {
        Invoice invoice = repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        actor.requireReadAccess(invoice.ownerRef());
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

## File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

Full path from application repository root:
`services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

```java
package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.service.FileValidation;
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

    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "invoices-proof";
    private static final String AUDIENCE = "invoice-service";
    private static final String ADMIN_CUSTOMER_REF = "cust_invoice_admin";

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final MinioContainer MINIO = new MinioContainer(DockerImageName.parse(MINIO_IMAGE));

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
        MINIO.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "invoices.write");
        createClientScope(adminAccessToken, "invoices.read.own");
        createClientScope(adminAccessToken, "invoices.read.all");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("invoices.write", "invoices.read.own", "invoices.read.all"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_CUSTOMER_REF, "admin-pass");
        createUser(adminAccessToken, "cust_invoice_a", "customer-a-pass");
        createUser(adminAccessToken, "cust_invoice_b", "customer-b-pass");
        createUser(adminAccessToken, "cust_invoice_auditor", "auditor-pass");
        createUser(adminAccessToken, "cust_invoice_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",
                "openid invoices.write invoices.read.own invoices.read.all");
        customerAToken = passwordToken(AUDIENCE, "cust_invoice_a", "customer-a-pass",
                "openid invoices.write invoices.read.own");
        customerBToken = passwordToken(AUDIENCE, "cust_invoice_b", "customer-b-pass",
                "openid invoices.write invoices.read.own");
        auditorToken = passwordToken(AUDIENCE, "cust_invoice_auditor", "auditor-pass",
                "openid invoices.read.all");
        writerOnlyToken = passwordToken(AUDIENCE, "cust_invoice_writer", "writer-pass",
                "openid invoices.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");
    }

    @DynamicPropertySource
    static void externalProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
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
        KEYCLOAK.close();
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
                .header("Authorization", "Bearer " + adminToken)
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


    @Test
    void securityEnforcesJwtAudienceScopesAndInvoiceOwnership() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/invoices/inv_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/invoices/inv_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/invoices/inv_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        byte[] bytes = "%PDF-1.4 customer a invoice".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        String uploadBody = uploadBody("ord_inv_sec_1", "sec.pdf", "application/pdf", bytes.length, sha256);
        HttpResponse<String> created = postWithToken("/v1/invoices/upload-requests", "up-sec-a-1",
                customerAToken, "corr-sec-a-1", uploadBody);
        assertEquals(201, created.statusCode(), created.body());
        String invoiceId = JsonPath.read(created.body(), "$.invoiceId");
        String uploadUrl = JsonPath.read(created.body(), "$.uploadUrl");
        assertEquals("cust_invoice_a", jdbcTemplate.queryForObject(
                "SELECT owner_ref FROM invoices WHERE id = ?", String.class, invoiceId));

        HttpResponse<String> replayByA = postWithToken("/v1/invoices/upload-requests", "up-sec-a-1",
                customerAToken, "corr-sec-a-2", uploadBody);
        assertEquals(201, replayByA.statusCode(), replayByA.body());
        assertEquals(invoiceId, JsonPath.read(replayByA.body(), "$.invoiceId"));

        HttpResponse<String> replayByB = postWithToken("/v1/invoices/upload-requests", "up-sec-a-1",
                customerBToken, "corr-sec-b-replay", uploadBody);
        assertEquals(403, replayByB.statusCode(), replayByB.body());
        assertEquals("FORBIDDEN", JsonPath.read(replayByB.body(), "$.code"));

        HttpResponse<String> customerAGet = getWithToken("/v1/invoices/" + invoiceId, customerAToken);
        assertEquals(200, customerAGet.statusCode(), customerAGet.body());
        assertEquals("UPLOAD_REQUESTED", JsonPath.read(customerAGet.body(), "$.status"));

        HttpResponse<String> customerBGet = getWithToken("/v1/invoices/" + invoiceId, customerBToken);
        assertEquals(403, customerBGet.statusCode(), customerBGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBGet.body(), "$.code"));

        assertEquals(200, putPresigned(uploadUrl, bytes, "application/pdf").statusCode());

        HttpResponse<String> customerBComplete = postNoBodyWithToken(
                "/v1/invoices/" + invoiceId + "/complete", "complete-sec-b", customerBToken, "corr-sec-b-comp");
        assertEquals(403, customerBComplete.statusCode(), customerBComplete.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBComplete.body(), "$.code"));
        assertEquals("UPLOAD_REQUESTED", JsonPath.read(
                getWithToken("/v1/invoices/" + invoiceId, customerAToken).body(), "$.status"));

        HttpResponse<String> customerAComplete = postNoBodyWithToken(
                "/v1/invoices/" + invoiceId + "/complete", "complete-sec-a", customerAToken, "corr-sec-a-comp");
        assertEquals(200, customerAComplete.statusCode(), customerAComplete.body());
        assertEquals("PROCESSED", JsonPath.read(customerAComplete.body(), "$.status"));

        HttpResponse<String> customerADownload = getWithToken(
                "/v1/invoices/" + invoiceId + "/download-url", customerAToken);
        assertEquals(200, customerADownload.statusCode(), customerADownload.body());
        assertNotNull(JsonPath.read(customerADownload.body(), "$.downloadUrl"));

        HttpResponse<String> customerBDownload = getWithToken(
                "/v1/invoices/" + invoiceId + "/download-url", customerBToken);
        assertEquals(403, customerBDownload.statusCode(), customerBDownload.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBDownload.body(), "$.code"));

        HttpResponse<String> auditorGet = getWithToken("/v1/invoices/" + invoiceId, auditorToken);
        assertEquals(200, auditorGet.statusCode(), auditorGet.body());
        HttpResponse<String> auditorDownload = getWithToken(
                "/v1/invoices/" + invoiceId + "/download-url", auditorToken);
        assertEquals(200, auditorDownload.statusCode(), auditorDownload.body());
        HttpResponse<String> auditorCreate = postWithToken("/v1/invoices/upload-requests", "up-sec-aud",
                auditorToken, "corr-sec-aud", uploadBody(
                        "ord_inv_sec_aud", "aud.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(403, auditorCreate.statusCode(), auditorCreate.body());
        assertEquals("FORBIDDEN", JsonPath.read(auditorCreate.body(), "$.code"));

        HttpResponse<String> writerCreate = postWithToken("/v1/invoices/upload-requests", "up-sec-writer",
                writerOnlyToken, "corr-sec-writer", uploadBody(
                        "ord_inv_sec_writer", "writer.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(201, writerCreate.statusCode(), writerCreate.body());
        String writerInvoiceId = JsonPath.read(writerCreate.body(), "$.invoiceId");
        HttpResponse<String> writerGet = getWithToken("/v1/invoices/" + writerInvoiceId, writerOnlyToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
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

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return postNoBodyWithToken(path, idempotencyKey, adminToken, correlationId);
    }

    private HttpResponse<String> postNoBodyWithToken(
            String path, String idempotencyKey, String token, String correlationId) throws Exception {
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
                {"name":"%s","description":"Invoice API scope %s","protocol":"openid-connect",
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
                   {"name":"invoice-audience","protocol":"openid-connect",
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
cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a
quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406
```

MinIO and PostgreSQL 18.7 run via Testcontainers; Keycloak runs `start-dev` with loopback port
binding. All are real local services used by integration tests (no mocks).

## Run tests/build in temporary copy or after applying

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/invoice-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

Expected invoice-service test output after applying this slice:

```text
BUILD SUCCESSFUL
FileValidationTest > validatesMagicBytesAndSha256() PASSED
InvoiceServiceIntegrationTests > uploadRequestCompleteDownloadLifecycleAndIdempotencyWork() PASSED
InvoiceServiceIntegrationTests > invalidMagicBytesAndChecksumMoveObjectToQuarantine() PASSED
InvoiceServiceIntegrationTests > missingUploadValidationNotFoundAndHealthContractsWork() PASSED
InvoiceServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndInvoiceOwnership() PASSED
```

Root validation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all 8 services build and test successfully with secured catalog, order, inventory, payment
and invoice services. Note that root scripts start real Docker dependencies and may take several
minutes; all mandatory gates must pass before deployment is allowed.

Static diagnostics validation performed in temporary copy:

- Eclipse ECJ `-warn:+resource,+unused` on invoice-service main + test sources: 0 warnings.
- No `@SuppressWarnings("resource")` used anywhere.
- Build/test validated in temporary copy with all 8 services; root `build-all.sh` passed.

## Manual local run and authenticated HTTP flow

Start MinIO:

```bash
docker run --rm -d --name ecom-invoice-minio \
  -p 127.0.0.1:19000:9000 \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a \
  server /tmp/data --address :9000 --console-address :9001
```

Start PostgreSQL:

```bash
docker run --rm -d --name ecom-invoice-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=invoices \
  -e POSTGRES_USER=invoices \
  -e POSTGRES_PASSWORD=invoices \
  postgres:18.7
```

Start Keycloak on loopback HTTP:

```bash
docker run --rm -d --name ecom-invoice-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

Configure realm `invoices-proof`, public client `invoice-service` with audience mapper
`invoice-service` and username-sourced `customer_id` mapper, optional scopes
`invoices.write`/`invoices.read.own`/`invoices.read.all`, and synthetic users `cust_invoice_admin`,
`cust_invoice_a`, `cust_invoice_b`, `cust_invoice_auditor`, `cust_invoice_writer` as in the
integration test. Obtain a customer token:

```bash
TOKEN=$(curl -s -X POST \
  http://127.0.0.1:18080/realms/invoices-proof/protocol/openid-connect/token \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=password' \
  --data-urlencode 'client_id=invoice-service' \
  --data-urlencode 'username=cust_invoice_a' \
  --data-urlencode 'password=customer-a-pass' \
  --data-urlencode 'scope=openid invoices.write invoices.read.own' | jq -r .access_token)
```

Run service:

```bash
cd "$APP_ROOT/services/invoice-service"
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/invoices-proof \
OAUTH_AUDIENCE=invoice-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/invoices \
INVOICE_STORAGE_ENDPOINT=http://127.0.0.1:19000 \
./gradlew --no-daemon bootRun
```

Authenticated and negative smoke calls (compute SHA-256 for your test PDF bytes):

```bash
curl -i -X POST http://localhost:8080/v1/invoices/upload-requests \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-invoice-001' \
  -H 'X-Correlation-Id: local-invoice-1' \
  -d '{"orderId":"ord_demo_1","fileName":"invoice.pdf","contentType":"application/pdf","sizeBytes":29,"sha256":"<sha256>"}'

curl -i http://localhost:8080/v1/invoices/<INVOICE_ID> \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/invoices/<INVOICE_ID>
# 401 UNAUTHENTICATED Problem Details

curl -i http://localhost:8080/v1/invoices/<INVOICE_ID>/download-url \
  -H "Authorization: Bearer $CUSTOMER_B_TOKEN"
# 403 FORBIDDEN for cross-customer IDOR

curl -i http://localhost:8080/health/live
# 200 without token
```

Cleanup:

```bash
docker rm -f ecom-invoice-minio ecom-invoice-postgres ecom-invoice-keycloak
```

## Deployment report gate

For real deployment, the deployment report must be generated only from executed checks and must
record PASS/FAIL for every required category: unit, integration, contract, smoke, complete HTTP
flow, edge case, chaos/failure injection , regression, white box, ad-hoc and black-box tests. Any failure or skipped mandatory check
must mark the deployment report FAILED and block deployment. Local PostgreSQL/MinIO/Keycloak
validation is a pre-deployment prerequisite, not a cloud deployment result.

## Follow-up queue

This slice is `14`. Next reference in follow-up queue is
`15-AUDIT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`, then security slices for notification/analytics
(`16`–`17`), then outbox Kafka relay/schema compatibility slices (`18+`), then remaining deferred
slices. No applied slice may be overwritten; create a new numbered reference `.md` each time.
