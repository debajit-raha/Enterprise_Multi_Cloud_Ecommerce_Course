# Service Reference Map — Creation Order, Application Status and Next-Turn Tracker

This is the single source of truth for the order, naming, purpose and application status of all
service reference documents in this repository. Do not skip, reorder, overwrite or merge numbered
documents.

## Rules that must always be followed

1. **Numbered order is mandatory.** Reference documents live in
   `04_APPLICATION/ecommerce-platform/docs/` and use the pattern:
   `NN-SERVICE-SLICE_FULL_REFERENCE.md` (for example
   `08-ANALYTICS-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`). The next new reference starts at `09`.
2. **No gaps, no skipped services, no renumbering.** Append new references in strict creation order
   and keep the log below in the same order.
3. **Applied slices are immutable.** When a reference has been applied and validated in the actual
   repository, do not modify its existing service files or overwrite that reference `.md` for a
   later slice. Create a new numbered `.md` for the next slice and record it here. This prevents
   losing the previously applied, validated part of the course.
4. **Every new reference `.md` must be complete and self-contained.** Never write “do the same as
   previous service” or “copy from service X”. Every document must include:
   - detailed purpose of the document, reference order, predecessor/successor, status and whether
     it is applied in the actual repository
   - complete file tree with every file marked `NEW`, `UPDATED`, `COPIED`, `GENERATED` or
     `REFERENCE CHECK`, and the slice/part that last updated it
   - complete file-purpose table with the full relative path from the workspace root and the
     purpose of every file
   - complete copy-paste content of every new/updated source/config/build/test/migration file
   - exact wrapper copy commands and lockfile generation commands
   - pre-build checks, complete build/test/validation commands, expected results, manual smoke
     checks, cleanup and Docker digest-pinning caveats
   - explicit implemented scope, deferred items and latest lessons/troubleshooting
5. **Verification honesty:** a reference is only “validated in temporary copy” after the exact
   build/tests were executed. “Applied in actual repository” is `YES` only after the user applied
   and validated it in `04_APPLICATION/ecommerce-platform/`. Currently only reference `01` is
   applied in the actual repository; references `02`–`08` are `.md` reference documents only.

## Directory roots

- Workspace root: `/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0`
- Application repository: `04_APPLICATION/ecommerce-platform/`
- Documents directory: `04_APPLICATION/ecommerce-platform/docs/`

## Ordered reference registry — all 8 first-slice service references

| Order | Reference document (full relative path from workspace root) | Service | Slice | Purpose of this `.md` document | Validated in temp copy? | Applied in actual repo? |
|---:|---|---|---|---|---|---|
| 01 | `04_APPLICATION/ecommerce-platform/docs/01-CATALOG-SERVICE_REPO-01_BOOTSTRAP_FULL_REFERENCE.md` | `catalog-service` | REPO-01 bootstrap | Complete application bootstrap reference: repository topology, ADR-0014 independent builds, shared `build-logic/` convention plugins, version catalog, catalog-service Spring Boot skeleton, health/correlation/actuator, root scripts, CI skeleton, Dockerfile, tests and troubleshooting. | YES | **YES — applied and validated** |
| 02 | `04_APPLICATION/ecommerce-platform/docs/02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `order-service` | First slice | Complete Ordering slice: PostgreSQL/Flyway `orders`/`order_lines`/`outbox`, create/get/cancel REST API, idempotency + request hash, RFC 9457 errors, health endpoints, real Postgres 18.7 Testcontainers tests, Dockerfile and validation. | YES | **YES — applied and validated in actual repo (2026-12-15)** |
| 03 | `04_APPLICATION/ecommerce-platform/docs/03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `inventory-service` | First slice | Complete Inventory slice: PostgreSQL/Flyway stock items + reservations + adjustments + outbox, row-locked oversell prevention, HELD reservation commit/release idempotency, admin adjustments, Problem Details, health, concurrency tests and validation. | YES | **YES — applied and validated in actual repo (2026-12-15)** |
| 04 | `04_APPLICATION/ecommerce-platform/docs/04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `payment-service` | First slice | Complete Payments slice: PostgreSQL/Flyway payment transactions + refunds + webhook events + outbox, synthetic provider ACL with no card data, authorize/capture/refund, HMAC webhook verification/dedup, Problem Details, health, tests and validation. | YES | **YES — applied and validated in actual repo (2026-12-15)** |
| 05 | `04_APPLICATION/ecommerce-platform/docs/05-INVOICE-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `invoice-service` | First slice | Complete Invoicing slice: PostgreSQL/Flyway invoice/document metadata + outbox, real S3-compatible MinIO via AWS SDK v2, presigned upload/download URLs, size/content/SHA-256/magic-byte validation, quarantine copy/delete, Problem Details, health, tests and validation. | YES | **YES — applied and validated in actual repo (2026-12-15)** |
| 06 | `04_APPLICATION/ecommerce-platform/docs/06-AUDIT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `audit-service` | First slice | Complete Audit slice: PostgreSQL/Flyway monthly-partitioned append-only `audit_records` + global eventId dedup + DB mutation-blocking triggers, internal idempotent ingestion boundary, filtered/cursor read API, no HTTP write endpoint, Problem Details, health, tests and validation. | YES | **YES — applied and validated in actual repo (2026-12-15)** |
| 07 | `04_APPLICATION/ecommerce-platform/docs/07-NOTIFICATION-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `notification-service` | First slice | Complete Notification slice: PostgreSQL/Flyway synthetic contacts + attempts + outbox, idempotent event ingestion boundary (no write API), deterministic delivery with missing/disabled/bounce failures, sent/failed events with pseudonymous targetRef/no raw email, cursor read API, Problem Details, health, tests and validation. | YES | **YES — applied and validated in actual repo (2026-12-15)** |
| 08 | `04_APPLICATION/ecommerce-platform/docs/08-ANALYTICS-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `analytics-service` | First slice | Complete Analytics slice: PostgreSQL/Flyway read-model schema (`sales_daily`, `order_rate`, `failure_signals`), read-only sales-summary/order-rate/failures query APIs, validation ranges, explicit Flink projection-owner boundary, no HTTP write API/outbox/Kafka, Problem Details, health, real Postgres tests and validation. | YES | **YES — applied and validated in actual repo (2026-12-15)** |

### Creation progress

- First-slice service references created: **8 of 8** (complete, no gaps)
- First-slice references validated in temporary copies: **8 of 8**
- First-slice references applied and validated in actual repository: **8 of 8** (`01` catalog-service REPO-01 bootstrap, `02` order-service first slice, `03` inventory-service first slice, `04` payment-service first slice, `05` invoice-service first slice, `06` audit-service first slice, `07` notification-service first slice and `08` analytics-service first slice)
- Follow-up references created so far: **3** (`09` catalog product API/DynamoDB/outbox, `10` catalog security slice, `11` order security slice)
- Follow-up references validated in temporary copies: **3** (`09`, `10`, `11`)
- Follow-up references applied and validated in actual repository: **2** (`09`, `10`)
- References pending application in actual repository: **1** (`11` order security slice)

Actual ordered application queue:

| Apply order | Reference document | Applied in actual repo? |
|---:|---|---|
| 01 | `01-CATALOG-SERVICE_REPO-01_BOOTSTRAP_FULL_REFERENCE.md` | **YES — complete** |
| 02 | `02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | **YES — applied and validated (2026-12-15)** |
| 03 | `03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | **YES — applied and validated (2026-12-15)** |
| 04 | `04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | **YES — applied and validated (2026-12-15)** |
| 05 | `05-INVOICE-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | **YES — applied and validated (2026-12-15)** |
| 06 | `06-AUDIT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | **YES — applied and validated (2026-12-15)** |
| 07 | `07-NOTIFICATION-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | **YES — applied and validated (2026-12-15)** |
| 08 | `08-ANALYTICS-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | **YES — applied and validated (2026-12-15)** |
| 09 | `09-CATALOG-SERVICE_PRODUCT_API_FULL_REFERENCE.md` | **YES — applied and validated in actual repo (2026-12-15)** |
| 10 | `10-CATALOG-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | **YES — applied and validated in actual repo (2026-12-15)** |
| 11 | `11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | **NO — reference created and temp-validated; pending apply** |

## Pending services summary

- New first-slice service references pending: **NONE** (all 8 approved services have references).
- First-slice service files pending application in the actual repository: **NONE** — all 8 services
  are applied and validated.
- Follow-up reference pending application: `11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
  (order-service OAuth2 security/ownership slice). Applying a follow-up slice must never overwrite
  applied slice documents/files; create a new numbered reference `.md` and record it in this map
  after real build/test validation.

## Follow-up reference queue (new numbered `.md` documents)

All follow-up work on existing services must be created as **new** numbered documents; do not
modify files from an already applied/validated slice. New numbering starts at **09**.

| Planned order | Planned reference document (full relative path from workspace root) | Service / scope | Status |
|---:|---|---|---|
| 09 | `04_APPLICATION/ecommerce-platform/docs/09-CATALOG-SERVICE_PRODUCT_API_FULL_REFERENCE.md` | `catalog-service` product API + DynamoDB access patterns + outbox + catalog events | **APPLIED AND VALIDATED in actual repo (2026-12-15)** |
| 10 | `04_APPLICATION/ecommerce-platform/docs/10-CATALOG-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | `catalog-service` security slice (OAuth2 resource server/JWT audience/scopes/deny-by-default/RFC 9457 security errors) | **APPLIED AND VALIDATED in actual repo (2026-12-15)** |
| 11 | `04_APPLICATION/ecommerce-platform/docs/11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | `order-service` security slice (OAuth2 resource server/JWT audience/scopes/order ownership/IDOR/RFC 9457 security errors) | **REFERENCE CREATED — validated in temp copy; applied in actual repo: NO** |
| 12 | `04_APPLICATION/ecommerce-platform/docs/12-INVENTORY-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | Security slice | PENDING |
| 13 | `04_APPLICATION/ecommerce-platform/docs/13-PAYMENT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | Security slice | PENDING |
| 14 | `04_APPLICATION/ecommerce-platform/docs/14-INVOICE-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | Security slice | PENDING |
| 15 | `04_APPLICATION/ecommerce-platform/docs/15-AUDIT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | Security slice | PENDING |
| 16 | `04_APPLICATION/ecommerce-platform/docs/16-NOTIFICATION-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | Security slice | PENDING |
| 17 | `04_APPLICATION/ecommerce-platform/docs/17-ANALYTICS-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | Security slice | PENDING |
| 18+ | Outbox Kafka relay/schema-compatibility slice documents — one new `.md` per applicable service in service order when reached (`catalog-service`, `order-service`, `inventory-service`, `payment-service`, `invoice-service`, `notification-service`; audit/analytics have no outbox unless design changes) | Kafka/Confluent relay, schema compatibility, local compose integration | PENDING — assign sequential numbers as created |
| after 18+ | Remaining deferred slices per service (catalog product/outbox, list/history/pagination endpoints, invoice storage-event consumer/malware scan, inventory expiry worker, real payment provider sandbox, notification retry/DLQ/real email provider, audit partition maintenance/archive, Flink job implementation, observability/cloud deployment) | Each as a new complete numbered `.md` in order | PENDING — assign sequential numbers as created |

The follow-up queue must be updated with real document names whenever a document is created; no
unnumbered or out-of-order new reference files are allowed.

## Update Reference Log

Add rows only in creation order. Never delete old rows.

| Log order | Date | Service | Slice / type | New reference document (full relative path from workspace root) | Validation result | Applied in actual repo? |
|---:|---|---|---|---|---|---|
| 01 | 2026-12-15 | `catalog-service` | REPO-01 bootstrap | `04_APPLICATION/ecommerce-platform/docs/01-CATALOG-SERVICE_REPO-01_BOOTSTRAP_FULL_REFERENCE.md` | `clean build` passed; 3 tests passed; Checkstyle/JaCoCo passed; root scripts verified | **YES — applied and validated** |
| 02 | 2026-12-15 | `order-service` | First slice | `04_APPLICATION/ecommerce-platform/docs/02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `clean build` passed; 4 tests passed; **applied in actual repo and validated** (`verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed) | **YES — applied and validated in actual repo** |
| 03 | 2026-12-15 | `inventory-service` | First slice | `04_APPLICATION/ecommerce-platform/docs/03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `clean build` passed; 5 tests passed incl. concurrency; **applied in actual repo and validated** (`verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed) | **YES — applied and validated in actual repo** |
| 04 | 2026-12-15 | `payment-service` | First slice | `04_APPLICATION/ecommerce-platform/docs/04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `clean build` passed; 6 tests passed; **applied in actual repo and validated** (`verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed) | **YES — applied and validated in actual repo** |
| 05 | 2026-12-15 | `invoice-service` | First slice | `04_APPLICATION/ecommerce-platform/docs/05-INVOICE-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `clean build` passed; 4 tests passed with PostgreSQL + MinIO Testcontainers; **applied in actual repo and validated** (`verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed) | **YES — applied and validated in actual repo** |
| 06 | 2026-12-15 | `audit-service` | First slice | `04_APPLICATION/ecommerce-platform/docs/06-AUDIT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `clean build` passed; 3 tests passed with PostgreSQL 18.7 Testcontainer incl. append-only triggers/cursor; **applied in actual repo and validated** (`verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed) | **YES — applied and validated in actual repo** |
| 07 | 2026-12-15 | `notification-service` | First slice | `04_APPLICATION/ecommerce-platform/docs/07-NOTIFICATION-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `clean build` passed; 4 tests passed with PostgreSQL 18.7 Testcontainer incl. idempotent ingestion/synthetic failures/cursor/no-write proof; **applied in actual repo and validated** (`verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed) | **YES — applied and validated in actual repo** |
| 08 | 2026-12-15 | `analytics-service` | First slice | `04_APPLICATION/ecommerce-platform/docs/08-ANALYTICS-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` | `clean build` passed; 3 tests passed with PostgreSQL 18.7 Testcontainer incl. read-model aggregations/validation/no-write proof; **applied in actual repo and validated** (`verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed) | **YES — applied and validated in actual repo** |
| 09 | 2026-12-15 | `catalog-service` | Follow-up: product API + DynamoDB + outbox | `04_APPLICATION/ecommerce-platform/docs/09-CATALOG-SERVICE_PRODUCT_API_FULL_REFERENCE.md` | temp: `clean build` passed, 7 tests passed with official DynamoDB Local Testcontainer, ECJ `resource+unused` 0 warnings, root `build-all.sh` passed; **applied in actual repo and validated** (`--write-locks clean build` passed 7 tests incl. product API/concurrency/outbox; actual root `build-all.sh` passed for all 8 services) | **YES — applied and validated in actual repo** |
| 10 | 2026-12-15 | `catalog-service` | Follow-up: security slice (OAuth2 resource server/JWT/scopes) | `04_APPLICATION/ecommerce-platform/docs/10-CATALOG-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | temp: `clean build` passed; 8 tests passed (bootstrap 3 + product API 4 + security 1) with real Keycloak 26.8.2 + official DynamoDB Local Testcontainers; ECJ `resource+unused` 0 warnings; root `build-all.sh` passed for all 8 services; **applied in actual repo and validated** (`--write-locks clean build` passed 8 tests incl. Keycloak security/audience/scope/401/403/public health) | **YES — applied and validated in actual repo** |
| 11 | 2026-12-15 | `order-service` | Follow-up: security slice (OAuth2 resource server/JWT/scopes/ownership/IDOR) | `04_APPLICATION/ecommerce-platform/docs/11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` | temp: `clean build` passed; 5 tests passed (OrderStatusTest 1 + OrderServiceIntegrationTests 4 incl. security/audience/scopes/cross-customer IDOR ownership + existing order/outbox tests) with real Keycloak 26.8.2 + PostgreSQL 18.7 Testcontainers; ECJ `resource+unused` 0 warnings; root `build-all.sh` passed for all 8 services | **NO — reference created only; pending apply in actual repo** |

## Maintenance / diagnostics log

| Date | Scope | Change | Validation |
|---|---|---|---|
| 2026-12-15 | Diagnostics follow-up (`01`–`08`, proofs) | Removed all `@SuppressWarnings("resource")` workarounds. Root-cause fixes: concrete container subclasses (`MinioContainer`, `ProofPostgresContainer`) configured via void setters (`addEnv`, `setCommand`, `addExposedPort`, `setWaitStrategy`) and try-with-resources/`close()`; stripped fluent AutoCloseable chains; `HttpClient` try-with-resources; Service main methods retain `ConfigurableApplicationContext` in a static field with null guard instead of ignoring `SpringApplication.run`; readiness catch logs exception class; Problem Details handles unreadable bodies without unused exception parameter; overflow catch clauses preserve causes; inventory concurrency executor uses try-with-resources; removed unused `AuditService.DEFAULT_LIMIT`; synced all reference `.md` code blocks. | Eclipse ECJ (`-warn:+resource,+unused`) reports 0 warnings for all 8 services + proof project; `./scripts/build-all.sh` passed for all 8 services; proof tests passed. No `@SuppressWarnings("resource")` remains in source. |
| 2026-12-15 | All 8 applied service references (`01`–`08`) and actual service files | Fixed VS Code Spring Boot diagnostics across all services: migrated deprecated `server.error.include-*` properties to `spring.web.error.include-*`; escaped logging map key as `"[com.example.ecommerce]"`; added class-level `@RequestMapping("/health")` with `/live` and `/ready` methods in `PlatformHealthController`; fixed Testcontainers proof test resource cleanup in `03_COMPATIBILITY/proofs/java-spring-gradle` (`MinioS3ProofTests`, `TestcontainersProofTests`). Reference `.md` code blocks were synced with actual repo files. | Actual repo `./scripts/build-all.sh` passed for all 8 services; proof tests passed. This was diagnostics maintenance, not a follow-up feature slice; immutable-slice rule still applies to all future feature changes. |

## Current pointer and next turn

- Current reference pointer: **11 creation-log entries complete** — first-slice references `01`–`08`
  are created and applied; follow-up reference `09` (`catalog-service` product API + DynamoDB +
  outbox) and `10` (`catalog-service` security slice) are applied and validated; follow-up
  reference `11` (`order-service` security slice) is created and validated in a temporary copy, but
  not yet applied in the actual repository.
- Actual repository application pointer: **08 of 08 first slices applied + follow-up `09` and `10`
  applied**; follow-up `11` is **NOT APPLIED** (reference `.md` only). `order-service` in the actual
  repo has first-slice behavior only until `11` is applied.
- **Next apply turn (actual repository):** apply and validate
  `04_APPLICATION/ecommerce-platform/docs/11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`:
  update order-service `build.gradle`, `application.yml`, `README.md`, `OrderController.java`,
  `ProblemDetailsExceptionHandler.java`, `OrderService.java`, `OrderServiceIntegrationTests.java`;
  add `SecurityConfig.java`, `OrderActor.java`, `OrderAccessDeniedException.java`,
  `RestAuthenticationEntryPoint.java`, `RestAccessDeniedHandler.java`; run real order-service
  build/tests with PostgreSQL + Keycloak Testcontainers and root scripts, then mark log row `11`
  applied YES. Never overwrite/renumber `01`–`11` afterward.
- **Next reference-creation turn after applying `11`:** create and validate
  `04_APPLICATION/ecommerce-platform/docs/12-INVENTORY-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`,
  then security slices `13`–`17` in order, then outbox Kafka relay/schema-compatibility `18+`, then
  remaining deferred slices. No suppressions/mocks: local PostgreSQL, MinIO, DynamoDB Local and
  Keycloak are real local dependencies; real AWS/IdP behavior remains a later approved cloud lab.
  Deployment report gate: FAILED/skipped mandatory feature checks block deployment.
