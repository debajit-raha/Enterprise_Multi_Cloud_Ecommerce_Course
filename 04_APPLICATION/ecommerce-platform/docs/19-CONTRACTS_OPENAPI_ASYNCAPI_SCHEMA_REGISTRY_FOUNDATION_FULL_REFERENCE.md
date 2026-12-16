# 19 — Contracts Foundation — OpenAPI 3.1, AsyncAPI, JSON Schema, Schema Registry Compatibility and CI Gate Full Reference

> **Reference order:** 19 of creation log (follow-up reference 11; first-slice references are 01–08)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/19-CONTRACTS_OPENAPI_ASYNCAPI_SCHEMA_REGISTRY_FOUNDATION_FULL_REFERENCE.md`
> **Service/scope:** Cross-service contracts foundation (`contracts/`, root `scripts/verify-contracts.sh`, `.github/workflows/ci.yml`)
> **Slice:** CONTRACTS FOUNDATION slice — complete OpenAPI 3.1 API contracts for all eight services, AsyncAPI 2.6 event contract document, 20 JSON Schema event contracts, subject naming/`BACKWARD_TRANSITIVE` catalogue, pinned real local Kafka + Schema Registry compose integration, offline validation script and real compatibility proof; no service business code changed.
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-16 (`./scripts/verify-contracts.sh` passed offline validation; `./scripts/verify-contracts.sh --with-schema-registry` passed real Kafka 4.4.0/Schema Registry 8.4.1 registration, additive accepted, breaking rejected HTTP 409 and `_schemas` check; compose cleaned)
> **Predecessor references:** `18-DECISION_GUIDE_PERSISTENCE_IDENTITY_AWS_PQC_FULL_REFERENCE.md` (decision guide) and `17-ANALYTICS-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (latest applied security slice)
> **Successor in follow-up queue:** `20-CATALOG-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md`
> **Purpose:** create a single source of truth in Git for all HTTP/event contracts before any outbox publisher or consumer is implemented. Validate exact contracts offline and against a real local Kafka + Schema Registry stack, including real `BACKWARD_TRANSITIVE` compatibility enforcement. This is a new numbered reference; `01`–`18` remain immutable.
> **File status marking:** `.github/workflows/ci.yml` is `UPDATED`; every file under `contracts/` and `scripts/verify-contracts.sh` is `NEW`; existing service source/config/build/test/wrapper/lock files are `REFERENCE CHECK` unchanged.
> **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later contract change (do not silently rewrite this document). If a contract evolves, add a new numbered contract revision/update reference and update `SERVICE_REFERENCE_MAP.md`.
> **Production deployment gate:** no deployment allowed unless all mandatory feature gates pass and a deployment report shows PASS for every required category. Local Kafka/Schema Registry validation is a pre-deployment prerequisite, not a cloud deployment result.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 19)

**Analogy in plain words:** Restaurants agree on a menu (OpenAPI) and a standard order-ticket format (AsyncAPI/JSON Schema) before opening. The town translation office (Schema Registry) checks new menu versions are backward-compatible so old kitchens can still read tickets.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Restaurant menu | **OpenAPI 3.1 contract per service** | Defines endpoints/requests/responses/errors/security for humans/tools. | APIs drift from docs/clients. |
| Standard order ticket | **AsyncAPI channels + versioned JSON Schema envelopes** | All events share envelope/required fields and versioned payloads. | Consumers break on inconsistent events. |
| Translation office compatibility check | **Schema Registry BACKWARD_TRANSITIVE subjects** | New schema must remain compatible with older consumers. | Breaking schema change silently breaks services. |
| Contract CI gate | **offline validator + real registry test** | Rejects malformed/missing schemas and breaking changes before deploy. | Contract drift reaches production. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Run offline validation after any contract change. | Catches syntax/ref/scope/subject mistakes without Docker. | 8 OpenAPI / 21 JSON schemas / 8 AsyncAPI validated (current count). |
| 2 | Run Schema Registry compatibility test with pinned real Kafka/Schema Registry. | Proves registry accepts compatible evolution and rejects breaking change. | Compatible accepted; breaking HTTP 409; compose cleaned. |
| 3 | Update service producers/consumers to include required envelope fields. | Ensures runtime events match committed schemas. | Event tests/audit envelope validation pass. |
| 4 | Never edit applied schema incompatibly within v1. | Preserves consumer compatibility. | Breaking change requires new major topic/version plan. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
04_APPLICATION/ecommerce-platform/scripts/verify-contracts.sh
04_APPLICATION/ecommerce-platform/scripts/verify-contracts.sh --with-schema-registry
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
    S1["1. Edit OpenAPI/AsyncAPI/JSON Schema + subjects in contracts/"]:::step
    S2["2. Offline validator checks structure, refs, topics, forbidden PII"]:::security
    S3["3. Real Kafka + Schema Registry registers schemas"]:::data
    S4["4. Additive change accepted; breaking change rejected 409"]:::warn
    S5["5. Services/outbox tests assert contract envelope"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Why this slice comes before outbox relays (`20`–`25`)

Outbox publishers and Kafka consumers must not invent event shapes independently. This slice freezes HTTP API contracts for all eight services, event envelope/payload JSON Schemas for every blueprint event, subject naming `<topic>-<eventType>-value`, compatibility mode `BACKWARD_TRANSITIVE`, a real local Kafka + Schema Registry test proving registration and rejection of breaking changes, and a CI gate so future breaking changes fail before deployment.

## Scope implemented

- `contracts/openapi/*.openapi.yaml` — eight OpenAPI 3.1 contracts: catalog products; order create/get/cancel with ownership; inventory stock/reservations/commit/release/adjustments; payment authorize/capture/refund/get + public HMAC webhook boundary; invoice upload-request/complete/get/download-url; audit read-only records; notification read-only list/get; analytics read-only sales-summary/order-rate/failures.
- `contracts/asyncapi/ecom-events.asyncapi.yaml` — 7 topics, 20 event messages.
- `contracts/schemas/events/*.schema.json` — 20 JSON Schema draft 2020-12 event contracts with envelope and payload fields.
- `contracts/subjects.json` — exact subject catalogue and compatibility policy.
- `contracts/compose.yaml` — pinned real `apache/kafka:4.4.0` KRaft + `confluentinc/cp-schema-registry:8.4.1` with digest pin and healthchecks.
- `contracts/scripts/validate_contracts.py` — offline structural validation.
- `contracts/scripts/verify_schema_registry.py` — real Schema Registry registration/compatibility/cleanup test.
- `contracts/scripts/verify-schema-registry.sh` — compose lifecycle wrapper with cleanup trap and real broker `_schemas` topic check.
- `scripts/verify-contracts.sh` — root gate (offline default; `--with-schema-registry` real integration).
- `.github/workflows/ci.yml` — adds pinned Python venv/PyYAML installation and real Schema Registry contract verification after service build.

## Deliberately deferred

Outbox relay/publisher implementations (`20`–`25`), Kafka consumers (`26`–`27`), Flink jobs (`37`), Confluent Cloud deployment (`62`), AWS account/Terraform/IaC/console (`44`–`52`), full running-service API contract tests (`38`), code generation/SDKs, UI. No cloud deployment or real AWS call in this slice.

## Production impact, situation-based choices, pros/cons and warnings

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| Git contracts + Schema Registry runtime gate | Many producers/consumers and future cloud labs | Reviewable change control; compatibility fails in CI; audit trail in Git; no hidden registry-only mutation | Registry drift possible if someone registers outside CI/Terraform; reconcile subjects in CI/cloud lab |
| JSON Schema v1 | Readable course contract, JSON/Spring services | Human-readable; broad validation tooling; additive optional fields | Verbose; not as compact as Avro; Schema Registry JSON compatibility has open/closed content-model edge cases |
| `BACKWARD_TRANSITIVE` | Consumers replay old events/lagging consumers | New schema can read all previous versions; protects replay | Breaking change requires new major subject/topic and dual-publish/consume window; cannot simply remove fields |
| Subject naming `<topic>-<eventType>-value` | Multiple event types share one domain topic | Explicit schema per type; matches existing service event factories | More subjects than one-per-topic |
| Open vs closed content model | Real registry compatibility probe | Closed model (`additionalProperties: false`) accepted additive optional property under this registry version; open model probe returned `OPTIONAL_PROPERTY_ADDED_TO_OPEN_CONTENT_MODEL` under this registry version | **Warning:** do not blindly switch production schemas to `additionalProperties: false`; services may emit additive fields and consumers need tolerant models. Event schemas keep open content model (`additionalProperties: true`); probe validates registry enforcement with closed model. Verify registry version behavior before changing production schemas. |
| Local real Kafka/Schema Registry compose | Local test/dev/CI without cloud | Real broker/registry semantics; catches compatibility bugs; pinned images/digests; ephemeral cleanup | Needs Docker; ports `19092`/`18085` must be free; single-broker KRaft is not production durability proof; no Confluent Cloud claim |

### Warnings — what not to implement wrongly

1. **Never put card data, CVV, track data, raw email/phone or secrets into event schemas/events.** Validation rejects required payload fields `email`, `phone`, `cardNumber`, `pan`, `cvv`, `trackData`; do not bypass for tests.
2. **Never remove or rename fields in v1 schemas.** Add optional fields only; breaking change needs new major topic/subject with dual-publish/consume window.
3. **Do not bypass outbox.** Publishing directly from service code is a dual-write bug; contracts/registry do not fix that.
4. **Do not replace provider webhook HMAC with JWT.** OpenAPI marks `/v1/payments/webhooks/{provider}` `security: []` intentionally because HMAC signature is the boundary (reference `13`).
5. **Do not weaken scopes/ownership.** OpenAPI documents scopes; service code still enforces OAuth2 scopes/ownership. Gateway checks are not the only control.
6. **Do not claim Confluent Cloud proof from local compose.** Managed tier/ACL/private-network work is `45`/`56` with approval/budget.
7. **Do not add cloud/Terraform code here.** This slice is contracts/local test only.

## Absolute base path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All files below are under `$APP_ROOT`. Every heading gives workspace-root-relative and application-repository-relative paths.

## File tree for this update slice (status-marked)

Status legend: `NEW` created by this slice; `UPDATED` existing applied file changed by this slice; existing service files are `REFERENCE CHECK` unchanged.

```text
04_APPLICATION/ecommerce-platform/
├── .github/workflows/ci.yml                         # UPDATED: contract validation + real Schema Registry step
├── scripts/
│   └── verify-contracts.sh                          # NEW: offline + optional real Kafka/Schema Registry contract gate
└── contracts/
    ├── README.md                                    # NEW
    ├── requirements.txt                             # NEW: PyYAML==6.0.3
    ├── subjects.json                                # NEW: 20 subjects, BACKWARD_TRANSITIVE
    ├── compose.yaml                                 # NEW: Kafka 4.4.0 + Schema Registry 8.4.1 pinned
    ├── openapi/                                     # NEW: 8 OpenAPI 3.1 files
    │   ├── analytics-service.openapi.yaml
    │   ├── audit-service.openapi.yaml
    │   ├── catalog-service.openapi.yaml
    │   ├── inventory-service.openapi.yaml
    │   ├── invoice-service.openapi.yaml
    │   ├── notification-service.openapi.yaml
    │   ├── order-service.openapi.yaml
    │   └── payment-service.openapi.yaml
    ├── asyncapi/
    │   └── ecom-events.asyncapi.yaml                # NEW: 7 topics, 20 messages
    ├── schemas/events/                              # NEW: 20 JSON Schema files (one per event)
    └── scripts/
        ├── validate_contracts.py                    # NEW: offline structural gate
        ├── verify_schema_registry.py                # NEW: real registry registration/compat test
        └── verify-schema-registry.sh                # NEW: compose lifecycle wrapper
```

Existing unchanged service files: all files under `services/*` remain unchanged (`REFERENCE CHECK`); `gradle/libs.versions.toml`, `build-logic/`, `config/checkstyle/`, service wrappers/lockfiles unchanged.

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml` | UPDATED | Adds pinned Python venv/PyYAML install and `./scripts/verify-contracts.sh --with-schema-registry` step after build; preserves wrapper verification and all-service build/test gates. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-contracts.sh` | NEW | Root contract verification entrypoint: offline validation always; with `--with-schema-registry` starts real local Kafka + Schema Registry compose, runs registration/compatibility/cleanup test. |
| `04_APPLICATION/ecommerce-platform/contracts/README.md` | NEW | Documents contracts layout, subject naming/compatibility rules, offline/real validation commands, PII/PCI and outbox rules. |
| `04_APPLICATION/ecommerce-platform/contracts/requirements.txt` | NEW | Pins PyYAML 6.0.3 for deterministic offline contract validation. |
| `04_APPLICATION/ecommerce-platform/contracts/subjects.json` | NEW | Catalogue of all 20 event subjects with topic/eventType/producer/aggregateType/schema file and BACKWARD_TRANSITIVE compatibility. |
| `04_APPLICATION/ecommerce-platform/contracts/compose.yaml` | NEW | Pinned real local Apache Kafka 4.4.0 KRaft + Confluent Schema Registry 8.4.1 compose stack for schema compatibility validation; cleanup is remove-orphans + volumes. |
| `04_APPLICATION/ecommerce-platform/contracts/openapi/catalog-service.openapi.yaml` | NEW | OpenAPI 3.1 contract for catalog service: products list/get/by-sku/create/replace/patch/archive, health/info, Problem Details, catalog.read/write scopes. |
| `04_APPLICATION/ecommerce-platform/contracts/openapi/order-service.openapi.yaml` | NEW | OpenAPI 3.1 contract for order service: create/get/cancel, health/info, Problem Details, orders.write/read.own/read.all scopes and ownership security. |
| `04_APPLICATION/ecommerce-platform/contracts/openapi/inventory-service.openapi.yaml` | NEW | OpenAPI 3.1 contract for inventory service: stock get, reservations create/commit/release, adjustments, health/info, inventory.read/write scopes. |
| `04_APPLICATION/ecommerce-platform/contracts/openapi/payment-service.openapi.yaml` | NEW | OpenAPI 3.1 contract for payment service: authorize/capture/refund/get and public HMAC webhook boundary, payments.write/read scopes, Problem Details. |
| `04_APPLICATION/ecommerce-platform/contracts/openapi/invoice-service.openapi.yaml` | NEW | OpenAPI 3.1 contract for invoice service: upload-request/complete/get/download-url, invoices.write/read.own/read.all scopes, presigned URL service boundary. |
| `04_APPLICATION/ecommerce-platform/contracts/openapi/audit-service.openapi.yaml` | NEW | OpenAPI 3.1 contract for audit service read-only list/get records, audit.read scope, Problem Details, public health/info. |
| `04_APPLICATION/ecommerce-platform/contracts/openapi/notification-service.openapi.yaml` | NEW | OpenAPI 3.1 contract for notification service read-only list/get, notifications.read scope, Problem Details, public health/info. |
| `04_APPLICATION/ecommerce-platform/contracts/openapi/analytics-service.openapi.yaml` | NEW | OpenAPI 3.1 contract for analytics service read-only sales-summary/order-rate/failures, analytics.read scope, Problem Details, public health/info. |
| `04_APPLICATION/ecommerce-platform/contracts/asyncapi/ecom-events.asyncapi.yaml` | NEW | AsyncAPI 2.6 event contract document for 7 Kafka topics and 20 event messages referencing the JSON Schema files. |
| `04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py` | NEW | Offline structural validation: OpenAPI 3.1 shape/scopes/refs/RFC9457, 20 JSON schemas/envelope/PII/PCI, subject naming, AsyncAPI channels/messages/payload refs. |
| `04_APPLICATION/ecommerce-platform/contracts/scripts/verify_schema_registry.py` | NEW | Real Schema Registry REST integration: waits readiness, sets BACKWARD_TRANSITIVE, registers 20 schemas, proves compatible additive change accepted, breaking required field rejected 409, cleans probe. |
| `04_APPLICATION/ecommerce-platform/contracts/scripts/verify-schema-registry.sh` | NEW | Starts compose Kafka+Schema Registry, runs verify_schema_registry.py, verifies `_schemas` topic on real Kafka broker, cleans up compose resources on exit. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/analytics.sales.aggregated.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `analytics.sales.aggregated.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/catalog.product.archived.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `catalog.product.archived.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/catalog.product.created.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `catalog.product.created.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/catalog.product.updated.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `catalog.product.updated.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/inventory.stock.adjusted.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `inventory.stock.adjusted.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/inventory.stock.released.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `inventory.stock.released.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/inventory.stock.reserved.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `inventory.stock.reserved.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/invoices.invoice.failed.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `invoices.invoice.failed.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/invoices.invoice.processed.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `invoices.invoice.processed.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/invoices.invoice.upload_requested.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `invoices.invoice.upload_requested.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/notifications.notification.failed.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `notifications.notification.failed.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/notifications.notification.sent.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `notifications.notification.sent.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.cancelled.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `orders.order.cancelled.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.confirmed.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `orders.order.confirmed.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.failed.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `orders.order.failed.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.placed.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `orders.order.placed.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.authorized.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `payments.payment.authorized.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.captured.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `payments.payment.captured.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.failed.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `payments.payment.failed.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |
| `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.refunded.v1.schema.json` | NEW | JSON Schema draft 2020-12 envelope/payload contract for `payments.payment.refunded.v1`; required envelope fields, const event/schema subject, payload fields, no required PII/PCI fields. |

---

# 2. Complete file contents (copy-paste full files)

## 2.1 File: `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml`

Full application-repository-relative path: `.github/workflows/ci.yml`

Status: `UPDATED`

```yaml
name: ci
on:
  push:
  pull_request:
jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7.0.1
      - uses: actions/setup-java@v6.3.0
        with:
          distribution: temurin
          java-version: '21'
      - name: Verify wrapper checksums
        run: ./scripts/verify-wrappers.sh
      - name: Build and test all services
        run: ./scripts/build-all.sh
      - name: Validate API/event contracts
        run: |
          python3 -m venv .venv-contracts
          . .venv-contracts/bin/activate
          python -m pip install --disable-pip-version-check -r contracts/requirements.txt
          ./scripts/verify-contracts.sh --with-schema-registry
```

## 2.2 File: `04_APPLICATION/ecommerce-platform/scripts/verify-contracts.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-contracts.sh`

Full application-repository-relative path: `scripts/verify-contracts.sh`

Status: `NEW`

```bash
#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 "$ROOT_DIR/contracts/scripts/validate_contracts.py"
if [[ "${1:-}" == "--with-schema-registry" ]]; then
  "$ROOT_DIR/contracts/scripts/verify-schema-registry.sh"
fi
```

## 2.3 File: `04_APPLICATION/ecommerce-platform/contracts/README.md`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/README.md`

Full application-repository-relative path: `contracts/README.md`

Status: `NEW`

```markdown
# Contracts — OpenAPI, AsyncAPI, JSON Schema and Schema Registry

This directory is the source of truth for API and event contracts. Contracts are committed to Git
before deployment; Schema Registry is a runtime compatibility gate, not the source of truth.

## Layout

```text
contracts/
├── openapi/           # OpenAPI 3.1 contracts for all eight services
├── asyncapi/          # AsyncAPI 2.6 event contract document
├── schemas/events/    # JSON Schema (draft 2020-12) per event envelope/payload
├── subjects.json      # Subject naming and BACKWARD_TRANSITIVE compatibility catalogue
├── compose.yaml       # Local real Apache Kafka 4.4.0 + Confluent Schema Registry 8.4.1
├── requirements.txt   # PyYAML pin for validation scripts
└── scripts/
    ├── validate_contracts.py       # Offline structural validation
    ├── verify_schema_registry.py   # Real Schema Registry registration/compatibility test
    └── verify-schema-registry.sh   # Starts compose, verifies broker + registry, cleans up
```

## Commands

Offline validation (no cloud, no containers):

```bash
python3 -m pip install -r contracts/requirements.txt
./scripts/verify-contracts.sh
```

Real local Kafka + Schema Registry verification (Docker required; cleans up automatically):

```bash
./scripts/verify-contracts.sh --with-schema-registry
```

The real test registers every subject in `subjects.json`, verifies the Schema Registry accepts a
compatible additive optional field, rejects a breaking additive required field under
`BACKWARD_TRANSITIVE`, and verifies the broker contains the `_schemas` topic.

## Compatibility rules

- Format v1: JSON Schema; subject naming `<topic>-<eventType>-value`.
- Default compatibility: `BACKWARD_TRANSITIVE`.
- Additive optional field allowed; consumers must ignore unknown fields.
- Breaking change requires a new major event/topic version and dual-publish/dual-consume window.
- Events carry envelope fields plus payload; never place card data or raw email/phone in events.
- Outbox remains mandatory. Contracts and Schema Registry do not replace transactional outbox.
```

## 2.4 File: `04_APPLICATION/ecommerce-platform/contracts/requirements.txt`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/requirements.txt`

Full application-repository-relative path: `contracts/requirements.txt`

Status: `NEW`

```text
PyYAML==6.0.3
```

## 2.5 File: `04_APPLICATION/ecommerce-platform/contracts/subjects.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/subjects.json`

Full application-repository-relative path: `contracts/subjects.json`

Status: `NEW`

```json
{
  "compatibility": "BACKWARD_TRANSITIVE",
  "subjectNaming": "<topic>-<eventType>-value",
  "subjects": [
    {
      "subject": "ecom.catalog.v1-catalog.product.created.v1-value",
      "topic": "ecom.catalog.v1",
      "eventType": "catalog.product.created.v1",
      "producer": "catalog-service",
      "aggregateType": "Product",
      "schemaFile": "schemas/events/catalog.product.created.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.catalog.v1-catalog.product.updated.v1-value",
      "topic": "ecom.catalog.v1",
      "eventType": "catalog.product.updated.v1",
      "producer": "catalog-service",
      "aggregateType": "Product",
      "schemaFile": "schemas/events/catalog.product.updated.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.catalog.v1-catalog.product.archived.v1-value",
      "topic": "ecom.catalog.v1",
      "eventType": "catalog.product.archived.v1",
      "producer": "catalog-service",
      "aggregateType": "Product",
      "schemaFile": "schemas/events/catalog.product.archived.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.inventory.v1-inventory.stock.reserved.v1-value",
      "topic": "ecom.inventory.v1",
      "eventType": "inventory.stock.reserved.v1",
      "producer": "inventory-service",
      "aggregateType": "Inventory",
      "schemaFile": "schemas/events/inventory.stock.reserved.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.inventory.v1-inventory.stock.released.v1-value",
      "topic": "ecom.inventory.v1",
      "eventType": "inventory.stock.released.v1",
      "producer": "inventory-service",
      "aggregateType": "Inventory",
      "schemaFile": "schemas/events/inventory.stock.released.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.inventory.v1-inventory.stock.adjusted.v1-value",
      "topic": "ecom.inventory.v1",
      "eventType": "inventory.stock.adjusted.v1",
      "producer": "inventory-service",
      "aggregateType": "Inventory",
      "schemaFile": "schemas/events/inventory.stock.adjusted.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.orders.v1-orders.order.placed.v1-value",
      "topic": "ecom.orders.v1",
      "eventType": "orders.order.placed.v1",
      "producer": "order-service",
      "aggregateType": "Order",
      "schemaFile": "schemas/events/orders.order.placed.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.orders.v1-orders.order.confirmed.v1-value",
      "topic": "ecom.orders.v1",
      "eventType": "orders.order.confirmed.v1",
      "producer": "order-service",
      "aggregateType": "Order",
      "schemaFile": "schemas/events/orders.order.confirmed.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.orders.v1-orders.order.cancelled.v1-value",
      "topic": "ecom.orders.v1",
      "eventType": "orders.order.cancelled.v1",
      "producer": "order-service",
      "aggregateType": "Order",
      "schemaFile": "schemas/events/orders.order.cancelled.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.orders.v1-orders.order.failed.v1-value",
      "topic": "ecom.orders.v1",
      "eventType": "orders.order.failed.v1",
      "producer": "order-service",
      "aggregateType": "Order",
      "schemaFile": "schemas/events/orders.order.failed.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.payments.v1-payments.payment.authorized.v1-value",
      "topic": "ecom.payments.v1",
      "eventType": "payments.payment.authorized.v1",
      "producer": "payment-service",
      "aggregateType": "Payment",
      "schemaFile": "schemas/events/payments.payment.authorized.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.payments.v1-payments.payment.captured.v1-value",
      "topic": "ecom.payments.v1",
      "eventType": "payments.payment.captured.v1",
      "producer": "payment-service",
      "aggregateType": "Payment",
      "schemaFile": "schemas/events/payments.payment.captured.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.payments.v1-payments.payment.failed.v1-value",
      "topic": "ecom.payments.v1",
      "eventType": "payments.payment.failed.v1",
      "producer": "payment-service",
      "aggregateType": "Payment",
      "schemaFile": "schemas/events/payments.payment.failed.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.payments.v1-payments.payment.refunded.v1-value",
      "topic": "ecom.payments.v1",
      "eventType": "payments.payment.refunded.v1",
      "producer": "payment-service",
      "aggregateType": "Payment",
      "schemaFile": "schemas/events/payments.payment.refunded.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
      "topic": "ecom.invoices.v1",
      "eventType": "invoices.invoice.upload_requested.v1",
      "producer": "invoice-service",
      "aggregateType": "Invoice",
      "schemaFile": "schemas/events/invoices.invoice.upload_requested.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.invoices.v1-invoices.invoice.processed.v1-value",
      "topic": "ecom.invoices.v1",
      "eventType": "invoices.invoice.processed.v1",
      "producer": "invoice-service",
      "aggregateType": "Invoice",
      "schemaFile": "schemas/events/invoices.invoice.processed.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.invoices.v1-invoices.invoice.failed.v1-value",
      "topic": "ecom.invoices.v1",
      "eventType": "invoices.invoice.failed.v1",
      "producer": "invoice-service",
      "aggregateType": "Invoice",
      "schemaFile": "schemas/events/invoices.invoice.failed.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.notifications.v1-notifications.notification.sent.v1-value",
      "topic": "ecom.notifications.v1",
      "eventType": "notifications.notification.sent.v1",
      "producer": "notification-service",
      "aggregateType": "Notification",
      "schemaFile": "schemas/events/notifications.notification.sent.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.notifications.v1-notifications.notification.failed.v1-value",
      "topic": "ecom.notifications.v1",
      "eventType": "notifications.notification.failed.v1",
      "producer": "notification-service",
      "aggregateType": "Notification",
      "schemaFile": "schemas/events/notifications.notification.failed.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    },
    {
      "subject": "ecom.analytics.v1-analytics.sales.aggregated.v1-value",
      "topic": "ecom.analytics.v1",
      "eventType": "analytics.sales.aggregated.v1",
      "producer": "analytics-service",
      "aggregateType": "SalesProjection",
      "schemaFile": "schemas/events/analytics.sales.aggregated.v1.schema.json",
      "compatibility": "BACKWARD_TRANSITIVE"
    }
  ]
}
```

## 2.6 File: `04_APPLICATION/ecommerce-platform/contracts/compose.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/compose.yaml`

Full application-repository-relative path: `contracts/compose.yaml`

Status: `NEW`

```yaml
name: ecom-contracts
services:
  kafka:
    image: apache/kafka:4.4.0@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f
    environment:
      KAFKA_NODE_ID: "1"
      KAFKA_PROCESS_ROLES: broker,controller
      KAFKA_CONTROLLER_QUORUM_VOTERS: 1@localhost:9093
      KAFKA_LISTENERS: PLAINTEXT_HOST://:9092,PLAINTEXT_INTERNAL://:29092,CONTROLLER://:9093
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT_HOST://localhost:19092,PLAINTEXT_INTERNAL://kafka:29092
      KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: CONTROLLER:PLAINTEXT,PLAINTEXT_HOST:PLAINTEXT,PLAINTEXT_INTERNAL:PLAINTEXT
      KAFKA_INTER_BROKER_LISTENER_NAME: PLAINTEXT_INTERNAL
      KAFKA_CONTROLLER_LISTENER_NAMES: CONTROLLER
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: "1"
      KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: "1"
      KAFKA_TRANSACTION_STATE_LOG_MIN_ISR: "1"
      KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS: "0"
      KAFKA_AUTO_CREATE_TOPICS_ENABLE: "true"
    ports:
      - "127.0.0.1:19092:9092"
    healthcheck:
      test: ["CMD-SHELL", "/opt/kafka/bin/kafka-broker-api-versions.sh --bootstrap-server localhost:9092 >/dev/null 2>&1"]
      interval: 5s
      timeout: 5s
      retries: 24
      start_period: 10s
  schema-registry:
    image: confluentinc/cp-schema-registry:8.4.1@sha256:fbc6b579ae0df2a978871653f868f6a6c398ebb305e53745a7b36dd13b8adc87
    depends_on:
      kafka:
        condition: service_healthy
    environment:
      SCHEMA_REGISTRY_HOST_NAME: schema-registry
      SCHEMA_REGISTRY_LISTENERS: http://0.0.0.0:8081
      SCHEMA_REGISTRY_KAFKASTORE_BOOTSTRAP_SERVERS: PLAINTEXT://kafka:29092
      SCHEMA_REGISTRY_KAFKASTORE_TOPIC_REPLICATION_FACTOR: "1"
    ports:
      - "127.0.0.1:18085:8081"
    healthcheck:
      test: ["CMD-SHELL", "curl -fsS http://localhost:8081/subjects >/dev/null || exit 1"]
      interval: 5s
      timeout: 5s
      retries: 24
      start_period: 10s
```

## 2.7 File: `04_APPLICATION/ecommerce-platform/contracts/openapi/catalog-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/catalog-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/catalog-service.openapi.yaml`

Status: `NEW`

```yaml
openapi: 3.1.0
info:
  title: Catalog Service API
  version: 1.0.0
  description: API contract for Catalog Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
servers:
- url: http://localhost:8080
  description: Local service URL
security:
- oauth2: []
paths:
  /health/live:
    get:
      operationId: healthLive
      security: []
      responses:
        '200':
          description: Liveness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /health/ready:
    get:
      operationId: healthReady
      security: []
      responses:
        '200':
          description: Readiness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /actuator/info:
    get:
      operationId: actuatorInfo
      security: []
      responses:
        '200':
          description: Info
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
  /v1/products:
    get:
      operationId: listProducts
      summary: listProducts
      responses:
        '200':
          description: Product page
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProductPageResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - catalog.read
      parameters:
      - name: category
        in: query
        required: false
        schema:
          type: string
      - name: status
        in: query
        required: false
        schema:
          type: string
          enum:
          - ACTIVE
          - ARCHIVED
      - name: limit
        in: query
        required: false
        schema:
          type: integer
          minimum: 1
          maximum: 100
      - name: cursor
        in: query
        required: false
        schema:
          type: string
    post:
      operationId: createProduct
      summary: createProduct
      responses:
        '201':
          description: Created
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProductResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - catalog.write
      parameters:
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateProductRequest'
  /v1/products/{productId}:
    get:
      operationId: getProduct
      summary: getProduct
      responses:
        '200':
          description: Product
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProductResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - catalog.read
      parameters:
      - name: productId
        in: path
        required: true
        schema:
          type: string
    put:
      operationId: replaceProduct
      summary: replaceProduct
      responses:
        '200':
          description: Product
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProductResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - catalog.write
      parameters:
      - name: productId
        in: path
        required: true
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UpdateProductRequest'
    patch:
      operationId: patchProduct
      summary: patchProduct
      responses:
        '200':
          description: Product
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProductResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - catalog.write
      parameters:
      - name: productId
        in: path
        required: true
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/PatchProductRequest'
    delete:
      operationId: archiveProduct
      summary: archiveProduct
      responses:
        '200':
          description: Archived product
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProductResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - catalog.write
      parameters:
      - name: productId
        in: path
        required: true
        schema:
          type: string
      - name: reason
        in: query
        required: false
        schema:
          type: string
      - name: If-Match
        in: header
        required: true
        description: Required product version
        schema:
          type: string
  /v1/products/by-sku/{sku}:
    get:
      operationId: getProductBySku
      summary: getProductBySku
      responses:
        '200':
          description: Product
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProductResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - catalog.read
      parameters:
      - name: sku
        in: path
        required: true
        schema:
          type: string
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            catalog.read: catalog.read
            catalog.write: catalog.write
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            catalog.read: catalog.read
            catalog.write: catalog.write
  schemas:
    ProblemDetail:
      type: object
      required:
      - type
      - title
      - status
      - detail
      - instance
      - code
      - correlationId
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        correlationId:
          type: string
        errors:
          type: array
          items:
            type: object
            additionalProperties:
              type: string
      additionalProperties: true
    CreateProductRequest:
      type: object
      required:
      - sku
      - title
      - priceAmountMinor
      - currency
      - category
      properties:
        sku:
          type: string
          maxLength: 128
        title:
          type: string
          maxLength: 255
        priceAmountMinor:
          type: integer
          minimum: 0
        currency:
          type: string
          pattern: ^[A-Z]{3}$
        category:
          type: string
          maxLength: 128
      additionalProperties: false
    UpdateProductRequest:
      type: object
      required:
      - sku
      - title
      - priceAmountMinor
      - currency
      - category
      - version
      properties:
        sku:
          type: string
        title:
          type: string
        priceAmountMinor:
          type: integer
          minimum: 0
        currency:
          type: string
          pattern: ^[A-Z]{3}$
        category:
          type: string
        version:
          type: integer
          minimum: 0
      additionalProperties: false
    PatchProductRequest:
      type: object
      required:
      - version
      properties:
        sku:
          type: string
        title:
          type: string
        priceAmountMinor:
          type: integer
          minimum: 0
        currency:
          type: string
        category:
          type: string
        status:
          type: string
          enum:
          - ACTIVE
          - ARCHIVED
        version:
          type: integer
          minimum: 0
      additionalProperties: false
    ProductResponse:
      type: object
      required:
      - productId
      - sku
      - title
      - priceAmountMinor
      - currency
      - category
      - status
      - version
      - createdAt
      - updatedAt
      properties:
        productId:
          type: string
        sku:
          type: string
        title:
          type: string
        currency:
          type: string
        category:
          type: string
        status:
          type: string
        priceAmountMinor:
          type: integer
          minimum: 0
        version:
          type: integer
          minimum: 0
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
      additionalProperties: true
    ProductPageResponse:
      type: object
      required:
      - products
      - nextCursor
      properties:
        products:
          type: array
          items:
            $ref: '#/components/schemas/ProductResponse'
        nextCursor:
          type:
          - string
          - 'null'
```

## 2.8 File: `04_APPLICATION/ecommerce-platform/contracts/openapi/order-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/order-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/order-service.openapi.yaml`

Status: `NEW`

```yaml
openapi: 3.1.0
info:
  title: Order Service API
  version: 1.0.0
  description: API contract for Order Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
servers:
- url: http://localhost:8080
  description: Local service URL
security:
- oauth2: []
paths:
  /health/live:
    get:
      operationId: healthLive
      security: []
      responses:
        '200':
          description: Liveness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /health/ready:
    get:
      operationId: healthReady
      security: []
      responses:
        '200':
          description: Readiness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /actuator/info:
    get:
      operationId: actuatorInfo
      security: []
      responses:
        '200':
          description: Info
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
  /v1/orders:
    post:
      operationId: createOrder
      summary: createOrder
      responses:
        '201':
          description: Created order
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OrderResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - orders.write
      parameters:
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateOrderRequest'
  /v1/orders/{orderId}:
    get:
      operationId: getOrder
      summary: Get order by id (own or read.all)
      security:
      - oauth2:
        - orders.read.own
      - oauth2:
        - orders.read.all
      parameters:
      - name: orderId
        in: path
        required: true
        schema:
          type: string
      responses:
        '200':
          description: Order
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OrderResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
  /v1/orders/{orderId}/cancel:
    post:
      operationId: cancelOrder
      summary: cancelOrder
      responses:
        '200':
          description: Cancelled order
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OrderResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - orders.write
      parameters:
      - name: orderId
        in: path
        required: true
        schema:
          type: string
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CancelOrderRequest'
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            orders.write: orders.write
            orders.read.own: orders.read.own
            orders.read.all: orders.read.all
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            orders.write: orders.write
            orders.read.own: orders.read.own
            orders.read.all: orders.read.all
  schemas:
    ProblemDetail:
      type: object
      required:
      - type
      - title
      - status
      - detail
      - instance
      - code
      - correlationId
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        correlationId:
          type: string
        errors:
          type: array
          items:
            type: object
            additionalProperties:
              type: string
      additionalProperties: true
    OrderLineRequest:
      type: object
      required:
      - sku
      - quantity
      - unitPriceMinor
      properties:
        sku:
          type: string
        quantity:
          type: integer
          minimum: 1
        unitPriceMinor:
          type: integer
          minimum: 0
    CreateOrderRequest:
      type: object
      required:
      - customerRef
      - currency
      - lines
      properties:
        customerRef:
          type: string
        currency:
          type: string
          pattern: ^[A-Z]{3}$
        lines:
          type: array
          minItems: 1
          items:
            $ref: '#/components/schemas/OrderLineRequest'
    CancelOrderRequest:
      type: object
      required:
      - reason
      properties:
        reason:
          type: string
          maxLength: 64
    OrderResponse:
      type: object
      required:
      - orderId
      - customerRef
      - status
      - totalAmountMinor
      - currency
      - lines
      - createdAt
      - updatedAt
      - version
      properties:
        orderId:
          type: string
        customerRef:
          type: string
        status:
          type: string
        totalAmountMinor:
          type: integer
        currency:
          type: string
        lines:
          type: array
          items:
            type: object
            required:
            - sku
            - quantity
            - unitPriceMinor
            - lineTotalMinor
            properties:
              sku:
                type: string
              quantity:
                type: integer
              unitPriceMinor:
                type: integer
              lineTotalMinor:
                type: integer
        correlationId:
          type: string
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
        version:
          type: integer
```

## 2.9 File: `04_APPLICATION/ecommerce-platform/contracts/openapi/inventory-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/inventory-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/inventory-service.openapi.yaml`

Status: `NEW`

```yaml
openapi: 3.1.0
info:
  title: Inventory Service API
  version: 1.0.0
  description: API contract for Inventory Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
servers:
- url: http://localhost:8080
  description: Local service URL
security:
- oauth2: []
paths:
  /health/live:
    get:
      operationId: healthLive
      security: []
      responses:
        '200':
          description: Liveness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /health/ready:
    get:
      operationId: healthReady
      security: []
      responses:
        '200':
          description: Readiness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /actuator/info:
    get:
      operationId: actuatorInfo
      security: []
      responses:
        '200':
          description: Info
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
  /v1/inventory/{sku}:
    get:
      operationId: getStock
      summary: getStock
      responses:
        '200':
          description: Stock
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/StockLevelResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - inventory.read
      parameters:
      - name: sku
        in: path
        required: true
        schema:
          type: string
  /v1/inventory/reservations:
    post:
      operationId: reserveStock
      summary: reserveStock
      responses:
        '201':
          description: Reservation
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ReservationResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - inventory.write
      parameters:
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateReservationRequest'
  /v1/inventory/reservations/{reservationId}/commit:
    post:
      operationId: commitReservation
      summary: commitReservation
      responses:
        '200':
          description: Reservation
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ReservationResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - inventory.write
      parameters:
      - name: reservationId
        in: path
        required: true
        schema:
          type: string
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
  /v1/inventory/reservations/{reservationId}:
    delete:
      operationId: releaseReservation
      summary: releaseReservation
      responses:
        '200':
          description: Reservation
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ReservationResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - inventory.write
      parameters:
      - name: reservationId
        in: path
        required: true
        schema:
          type: string
      - name: reason
        in: query
        required: false
        schema:
          type: string
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
  /v1/inventory/adjustments:
    post:
      operationId: adjustStock
      summary: adjustStock
      responses:
        '200':
          description: Stock
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/StockLevelResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - inventory.write
      parameters:
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/AdjustStockRequest'
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            inventory.read: inventory.read
            inventory.write: inventory.write
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            inventory.read: inventory.read
            inventory.write: inventory.write
  schemas:
    ProblemDetail:
      type: object
      required:
      - type
      - title
      - status
      - detail
      - instance
      - code
      - correlationId
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        correlationId:
          type: string
        errors:
          type: array
          items:
            type: object
            additionalProperties:
              type: string
      additionalProperties: true
    ReservationLineRequest:
      type: object
      required:
      - sku
      - quantity
      properties:
        sku:
          type: string
        quantity:
          type: integer
          minimum: 1
    CreateReservationRequest:
      type: object
      required:
      - orderId
      - lines
      properties:
        orderId:
          type: string
        lines:
          type: array
          minItems: 1
          items:
            $ref: '#/components/schemas/ReservationLineRequest'
    AdjustStockRequest:
      type: object
      required:
      - sku
      - delta
      - reason
      - actorRef
      properties:
        sku:
          type: string
        delta:
          type: integer
        reason:
          type: string
          pattern: ^[A-Z0-9_]{1,64}$
        actorRef:
          type: string
    ReservationResponse:
      type: object
      required:
      - reservationId
      - orderId
      - status
      - expiresAt
      - createdAt
      - updatedAt
      - version
      - lines
      properties:
        reservationId:
          type: string
        orderId:
          type: string
        status:
          type: string
        expiresAt:
          type: string
          format: date-time
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
        version:
          type: integer
        lines:
          type: array
          items:
            type: object
            required:
            - sku
            - quantity
            properties:
              sku:
                type: string
              quantity:
                type: integer
    StockLevelResponse:
      type: object
      required:
      - sku
      - onHandQuantity
      - reservedQuantity
      - availableQuantity
      - updatedAt
      - version
      properties:
        sku:
          type: string
        onHandQuantity:
          type: integer
        reservedQuantity:
          type: integer
        availableQuantity:
          type: integer
        updatedAt:
          type: string
          format: date-time
        version:
          type: integer
```

## 2.10 File: `04_APPLICATION/ecommerce-platform/contracts/openapi/payment-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/payment-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/payment-service.openapi.yaml`

Status: `NEW`

```yaml
openapi: 3.1.0
info:
  title: Payment Service API
  version: 1.0.0
  description: API contract for Payment Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
servers:
- url: http://localhost:8080
  description: Local service URL
security:
- oauth2: []
paths:
  /health/live:
    get:
      operationId: healthLive
      security: []
      responses:
        '200':
          description: Liveness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /health/ready:
    get:
      operationId: healthReady
      security: []
      responses:
        '200':
          description: Readiness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /actuator/info:
    get:
      operationId: actuatorInfo
      security: []
      responses:
        '200':
          description: Info
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
  /v1/payments/authorize:
    post:
      operationId: authorizePayment
      summary: authorizePayment
      responses:
        '201':
          description: Payment
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/PaymentResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - payments.write
      parameters:
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/AuthorizePaymentRequest'
  /v1/payments/{paymentId}/capture:
    post:
      operationId: capturePayment
      summary: capturePayment
      responses:
        '200':
          description: Payment
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/PaymentResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - payments.write
      parameters:
      - name: paymentId
        in: path
        required: true
        schema:
          type: string
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
  /v1/payments/{paymentId}/refund:
    post:
      operationId: refundPayment
      summary: refundPayment
      responses:
        '200':
          description: Payment
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/PaymentResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - payments.write
      parameters:
      - name: paymentId
        in: path
        required: true
        schema:
          type: string
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/RefundPaymentRequest'
  /v1/payments/{paymentId}:
    get:
      operationId: getPayment
      summary: getPayment
      responses:
        '200':
          description: Payment
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/PaymentResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - payments.read
      parameters:
      - name: paymentId
        in: path
        required: true
        schema:
          type: string
  /v1/payments/webhooks/{provider}:
    post:
      operationId: paymentWebhook
      summary: paymentWebhook
      responses:
        '200':
          description: Webhook result
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/WebhookResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security: []
      parameters:
      - name: provider
        in: path
        required: true
        schema:
          type: string
      - name: X-Provider-Event-Id
        in: header
        required: true
        description: Provider event id
        schema:
          type: string
      - name: X-Provider-Signature
        in: header
        required: true
        description: HMAC-SHA256 hex signature
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: string
              description: Raw signed provider payload
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            payments.write: payments.write
            payments.read: payments.read
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            payments.write: payments.write
            payments.read: payments.read
  schemas:
    ProblemDetail:
      type: object
      required:
      - type
      - title
      - status
      - detail
      - instance
      - code
      - correlationId
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        correlationId:
          type: string
        errors:
          type: array
          items:
            type: object
            additionalProperties:
              type: string
      additionalProperties: true
    AuthorizePaymentRequest:
      type: object
      required:
      - orderId
      - amountMinor
      - currency
      - provider
      - paymentMethodToken
      properties:
        orderId:
          type: string
        amountMinor:
          type: integer
          minimum: 1
        currency:
          type: string
          pattern: ^[A-Z]{3}$
        provider:
          type: string
        paymentMethodToken:
          type: string
        capture:
          type: boolean
    RefundPaymentRequest:
      type: object
      required:
      - amountMinor
      - reason
      properties:
        amountMinor:
          type: integer
          minimum: 1
        reason:
          type: string
    PaymentResponse:
      type: object
      required:
      - paymentId
      - orderId
      - status
      - provider
      - amountMinor
      - refundedAmountMinor
      - currency
      - createdAt
      - updatedAt
      - version
      properties:
        paymentId:
          type: string
        orderId:
          type: string
        status:
          type: string
        provider:
          type: string
        providerReference:
          type:
          - string
          - 'null'
        amountMinor:
          type: integer
        refundedAmountMinor:
          type: integer
        currency:
          type: string
        failureReason:
          type:
          - string
          - 'null'
        correlationId:
          type: string
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
        version:
          type: integer
    WebhookResponse:
      type: object
      required:
      - status
      - provider
      - eventId
      properties:
        status:
          type: string
          enum:
          - ACCEPTED
          - DUPLICATE_IGNORED
        provider:
          type: string
        eventId:
          type: string
```

## 2.11 File: `04_APPLICATION/ecommerce-platform/contracts/openapi/invoice-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/invoice-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/invoice-service.openapi.yaml`

Status: `NEW`

```yaml
openapi: 3.1.0
info:
  title: Invoice Service API
  version: 1.0.0
  description: API contract for Invoice Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
servers:
- url: http://localhost:8080
  description: Local service URL
security:
- oauth2: []
paths:
  /health/live:
    get:
      operationId: healthLive
      security: []
      responses:
        '200':
          description: Liveness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /health/ready:
    get:
      operationId: healthReady
      security: []
      responses:
        '200':
          description: Readiness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /actuator/info:
    get:
      operationId: actuatorInfo
      security: []
      responses:
        '200':
          description: Info
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
  /v1/invoices/upload-requests:
    post:
      operationId: createUploadRequest
      summary: createUploadRequest
      responses:
        '201':
          description: Upload request
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UploadRequestResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - invoices.write
      parameters:
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UploadRequest'
  /v1/invoices/{invoiceId}/complete:
    post:
      operationId: completeInvoice
      summary: completeInvoice
      responses:
        '200':
          description: Invoice
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/InvoiceResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - invoices.write
      parameters:
      - name: invoiceId
        in: path
        required: true
        schema:
          type: string
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
  /v1/invoices/{invoiceId}:
    get:
      operationId: getInvoice
      summary: Get invoice metadata (own or read.all)
      security:
      - oauth2:
        - invoices.read.own
      - oauth2:
        - invoices.read.all
      parameters:
      - name: invoiceId
        in: path
        required: true
        schema:
          type: string
      responses:
        '200':
          description: Invoice
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/InvoiceResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
  /v1/invoices/{invoiceId}/download-url:
    get:
      operationId: getInvoiceDownloadUrl
      summary: Create short-lived download URL (own or read.all)
      security:
      - oauth2:
        - invoices.read.own
      - oauth2:
        - invoices.read.all
      parameters:
      - name: invoiceId
        in: path
        required: true
        schema:
          type: string
      responses:
        '200':
          description: Download URL
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/DownloadUrlResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            invoices.write: invoices.write
            invoices.read.own: invoices.read.own
            invoices.read.all: invoices.read.all
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            invoices.write: invoices.write
            invoices.read.own: invoices.read.own
            invoices.read.all: invoices.read.all
  schemas:
    ProblemDetail:
      type: object
      required:
      - type
      - title
      - status
      - detail
      - instance
      - code
      - correlationId
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        correlationId:
          type: string
        errors:
          type: array
          items:
            type: object
            additionalProperties:
              type: string
      additionalProperties: true
    UploadRequest:
      type: object
      required:
      - orderId
      - fileName
      - contentType
      - sizeBytes
      - sha256
      properties:
        orderId:
          type: string
        fileName:
          type: string
        contentType:
          type: string
        sizeBytes:
          type: integer
          minimum: 1
        sha256:
          type: string
          pattern: ^[a-f0-9]{64}$
    UploadRequestResponse:
      type: object
      required:
      - invoiceId
      - orderId
      - status
      - objectKey
      - uploadUrl
      - contentType
      - sizeBytes
      - sha256
      - expiresAt
      - createdAt
      properties:
        invoiceId:
          type: string
        orderId:
          type: string
        status:
          type: string
        objectKey:
          type: string
        uploadUrl:
          type: string
        contentType:
          type: string
        sizeBytes:
          type: integer
        sha256:
          type: string
        expiresAt:
          type: string
          format: date-time
        createdAt:
          type: string
          format: date-time
    InvoiceResponse:
      type: object
      required:
      - invoiceId
      - orderId
      - status
      - fileName
      - contentType
      - sizeBytes
      - sha256
      - objectKey
      - createdAt
      - updatedAt
      - version
      properties:
        invoiceId:
          type: string
        orderId:
          type: string
        status:
          type: string
        fileName:
          type: string
        contentType:
          type: string
        sizeBytes:
          type: integer
        sha256:
          type: string
        objectKey:
          type: string
        failureReason:
          type:
          - string
          - 'null'
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
        version:
          type: integer
    DownloadUrlResponse:
      type: object
      required:
      - invoiceId
      - downloadUrl
      - expiresAt
      properties:
        invoiceId:
          type: string
        downloadUrl:
          type: string
        expiresAt:
          type: string
          format: date-time
```

## 2.12 File: `04_APPLICATION/ecommerce-platform/contracts/openapi/audit-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/audit-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/audit-service.openapi.yaml`

Status: `NEW`

```yaml
openapi: 3.1.0
info:
  title: Audit Service API
  version: 1.0.0
  description: API contract for Audit Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
servers:
- url: http://localhost:8080
  description: Local service URL
security:
- oauth2: []
paths:
  /health/live:
    get:
      operationId: healthLive
      security: []
      responses:
        '200':
          description: Liveness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /health/ready:
    get:
      operationId: healthReady
      security: []
      responses:
        '200':
          description: Readiness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /actuator/info:
    get:
      operationId: actuatorInfo
      security: []
      responses:
        '200':
          description: Info
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
  /v1/audit/records:
    get:
      operationId: listAuditRecords
      summary: listAuditRecords
      responses:
        '200':
          description: Audit page
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AuditPageResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - audit.read
      parameters:
      - name: aggregateId
        in: query
        schema:
          type: string
      - name: eventType
        in: query
        schema:
          type: string
      - name: from
        in: query
        schema:
          type: string
          format: date-time
      - name: to
        in: query
        schema:
          type: string
          format: date-time
      - name: limit
        in: query
        schema:
          type: integer
          minimum: 1
          maximum: 200
      - name: cursor
        in: query
        schema:
          type: string
  /v1/audit/records/{recordId}:
    get:
      operationId: getAuditRecord
      summary: getAuditRecord
      responses:
        '200':
          description: Audit record
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AuditRecordResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - audit.read
      parameters:
      - name: recordId
        in: path
        required: true
        schema:
          type: string
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            audit.read: audit.read
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            audit.read: audit.read
  schemas:
    ProblemDetail:
      type: object
      required:
      - type
      - title
      - status
      - detail
      - instance
      - code
      - correlationId
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        correlationId:
          type: string
        errors:
          type: array
          items:
            type: object
            additionalProperties:
              type: string
      additionalProperties: true
    AuditRecordResponse:
      type: object
      required:
      - recordId
      - eventId
      - eventType
      - eventVersion
      - occurredAt
      - producer
      - aggregateType
      - aggregateId
      - schemaSubject
      - payload
      - recordedAt
      properties:
        recordId:
          type: string
        eventId:
          type: string
        eventType:
          type: string
        producer:
          type: string
        aggregateType:
          type: string
        aggregateId:
          type: string
        correlationId:
          type: string
        schemaSubject:
          type: string
        eventVersion:
          type: integer
        occurredAt:
          type: string
          format: date-time
        recordedAt:
          type: string
          format: date-time
        payload:
          type: object
          additionalProperties: true
      additionalProperties: true
    AuditPageResponse:
      type: object
      required:
      - records
      - nextCursor
      properties:
        records:
          type: array
          items:
            $ref: '#/components/schemas/AuditRecordResponse'
        nextCursor:
          type:
          - string
          - 'null'
```

## 2.13 File: `04_APPLICATION/ecommerce-platform/contracts/openapi/notification-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/notification-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/notification-service.openapi.yaml`

Status: `NEW`

```yaml
openapi: 3.1.0
info:
  title: Notification Service API
  version: 1.0.0
  description: API contract for Notification Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
servers:
- url: http://localhost:8080
  description: Local service URL
security:
- oauth2: []
paths:
  /health/live:
    get:
      operationId: healthLive
      security: []
      responses:
        '200':
          description: Liveness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /health/ready:
    get:
      operationId: healthReady
      security: []
      responses:
        '200':
          description: Readiness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /actuator/info:
    get:
      operationId: actuatorInfo
      security: []
      responses:
        '200':
          description: Info
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
  /v1/notifications:
    get:
      operationId: listNotifications
      summary: listNotifications
      responses:
        '200':
          description: Notification page
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/NotificationPageResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - notifications.read
      parameters:
      - name: status
        in: query
        schema:
          type: string
          enum:
          - SENT
          - FAILED
      - name: from
        in: query
        schema:
          type: string
          format: date-time
      - name: to
        in: query
        schema:
          type: string
          format: date-time
      - name: limit
        in: query
        schema:
          type: integer
          minimum: 1
          maximum: 200
      - name: cursor
        in: query
        schema:
          type: string
  /v1/notifications/{notificationId}:
    get:
      operationId: getNotification
      summary: getNotification
      responses:
        '200':
          description: Notification
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/NotificationResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - notifications.read
      parameters:
      - name: notificationId
        in: path
        required: true
        schema:
          type: string
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            notifications.read: notifications.read
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            notifications.read: notifications.read
  schemas:
    ProblemDetail:
      type: object
      required:
      - type
      - title
      - status
      - detail
      - instance
      - code
      - correlationId
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        correlationId:
          type: string
        errors:
          type: array
          items:
            type: object
            additionalProperties:
              type: string
      additionalProperties: true
    NotificationResponse:
      type: object
      required:
      - notificationId
      - eventId
      - eventType
      - aggregateType
      - aggregateId
      - customerRef
      - channel
      - templateRef
      - targetRef
      - status
      - attempts
      - occurredAt
      - createdAt
      - updatedAt
      - version
      properties:
        notificationId:
          type: string
        eventId:
          type: string
        eventType:
          type: string
        aggregateType:
          type: string
        aggregateId:
          type: string
        customerRef:
          type: string
        channel:
          type: string
        templateRef:
          type: string
        targetRef:
          type: string
        status:
          type: string
        failureReason:
          type: string
        attempts:
          type: integer
        occurredAt:
          type: string
          format: date-time
        sentAt:
          type:
          - string
          - 'null'
          format: date-time
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
        version:
          type: integer
      additionalProperties: true
    NotificationPageResponse:
      type: object
      required:
      - notifications
      - nextCursor
      properties:
        notifications:
          type: array
          items:
            $ref: '#/components/schemas/NotificationResponse'
        nextCursor:
          type:
          - string
          - 'null'
```

## 2.14 File: `04_APPLICATION/ecommerce-platform/contracts/openapi/analytics-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/analytics-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/analytics-service.openapi.yaml`

Status: `NEW`

```yaml
openapi: 3.1.0
info:
  title: Analytics Service API
  version: 1.0.0
  description: API contract for Analytics Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
servers:
- url: http://localhost:8080
  description: Local service URL
security:
- oauth2: []
paths:
  /health/live:
    get:
      operationId: healthLive
      security: []
      responses:
        '200':
          description: Liveness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /health/ready:
    get:
      operationId: healthReady
      security: []
      responses:
        '200':
          description: Readiness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /actuator/info:
    get:
      operationId: actuatorInfo
      security: []
      responses:
        '200':
          description: Info
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
  /v1/analytics/sales-summary:
    get:
      operationId: getSalesSummary
      summary: getSalesSummary
      responses:
        '200':
          description: Sales summary
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/SalesSummaryResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - analytics.read
      parameters:
      - name: from
        in: query
        required: true
        schema:
          type: string
          format: date
      - name: to
        in: query
        required: true
        schema:
          type: string
          format: date
      - name: currency
        in: query
        required: true
        schema:
          type: string
          pattern: ^[A-Z]{3}$
  /v1/analytics/order-rate:
    get:
      operationId: getOrderRate
      summary: getOrderRate
      responses:
        '200':
          description: Order rate
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OrderRateResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - analytics.read
      parameters:
      - name: from
        in: query
        required: true
        schema:
          type: string
          format: date-time
      - name: to
        in: query
        required: true
        schema:
          type: string
          format: date-time
  /v1/analytics/failures:
    get:
      operationId: getFailures
      summary: getFailures
      responses:
        '200':
          description: Failures
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/FailuresResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - analytics.read
      parameters:
      - name: from
        in: query
        required: true
        schema:
          type: string
          format: date
      - name: to
        in: query
        required: true
        schema:
          type: string
          format: date
      - name: source
        in: query
        required: false
        schema:
          type: string
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            analytics.read: analytics.read
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            analytics.read: analytics.read
  schemas:
    ProblemDetail:
      type: object
      required:
      - type
      - title
      - status
      - detail
      - instance
      - code
      - correlationId
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        correlationId:
          type: string
        errors:
          type: array
          items:
            type: object
            additionalProperties:
              type: string
      additionalProperties: true
    SalesSummaryResponse:
      type: object
      required:
      - from
      - to
      - currency
      - totalOrderCount
      - totalGrossMinor
      - days
      properties:
        from:
          type: string
          format: date
        to:
          type: string
          format: date
        currency:
          type: string
        totalOrderCount:
          type: integer
        totalGrossMinor:
          type: integer
        days:
          type: array
          items:
            type: object
            required:
            - day
            - currency
            - orderCount
            - grossMinor
            - updatedAt
            properties:
              day:
                type: string
                format: date
              currency:
                type: string
              orderCount:
                type: integer
              grossMinor:
                type: integer
              updatedAt:
                type: string
                format: date-time
    OrderRateResponse:
      type: object
      required:
      - from
      - to
      - totalOrderCount
      - buckets
      properties:
        from:
          type: string
          format: date-time
        to:
          type: string
          format: date-time
        totalOrderCount:
          type: integer
        buckets:
          type: array
          items:
            type: object
            required:
            - minute
            - orderCount
            properties:
              minute:
                type: string
                format: date-time
              orderCount:
                type: integer
    FailuresResponse:
      type: object
      required:
      - from
      - to
      - totalFailures
      - signals
      properties:
        from:
          type: string
          format: date
        to:
          type: string
          format: date
        source:
          type:
          - string
          - 'null'
        totalFailures:
          type: integer
        signals:
          type: array
          items:
            type: object
            required:
            - day
            - source
            - reasonCode
            - failureCount
            properties:
              day:
                type: string
                format: date
              source:
                type: string
              reasonCode:
                type: string
              failureCount:
                type: integer
```

## 2.15 File: `04_APPLICATION/ecommerce-platform/contracts/asyncapi/ecom-events.asyncapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/asyncapi/ecom-events.asyncapi.yaml`

Full application-repository-relative path: `contracts/asyncapi/ecom-events.asyncapi.yaml`

Status: `NEW`

```yaml
asyncapi: 2.6.0
info:
  title: E-commerce Event Contracts
  version: 1.0.0
  description: Event contracts for Kafka topics. JSON Schema v1 with BACKWARD_TRANSITIVE compatibility; consumers must be idempotent by eventId and tolerate duplicate/late/out-of-order events across aggregates. No card data or raw email/phone in events.
defaultContentType: application/json
servers:
  local-kafka:
    url: localhost:19092
    protocol: kafka
    description: Local KRaft Apache Kafka 4.4.0 from contracts/compose.yaml
channels:
  ecom.catalog.v1:
    description: Topic ecom.catalog.v1; key by aggregate id; ordering only per partition key.
    subscribe:
      operationId: consume_ecom_catalog_v1
      message:
        oneOf:
        - $ref: '#/components/messages/catalog.product.created.v1'
        - $ref: '#/components/messages/catalog.product.updated.v1'
        - $ref: '#/components/messages/catalog.product.archived.v1'
  ecom.inventory.v1:
    description: Topic ecom.inventory.v1; key by aggregate id; ordering only per partition key.
    subscribe:
      operationId: consume_ecom_inventory_v1
      message:
        oneOf:
        - $ref: '#/components/messages/inventory.stock.reserved.v1'
        - $ref: '#/components/messages/inventory.stock.released.v1'
        - $ref: '#/components/messages/inventory.stock.adjusted.v1'
  ecom.orders.v1:
    description: Topic ecom.orders.v1; key by aggregate id; ordering only per partition key.
    subscribe:
      operationId: consume_ecom_orders_v1
      message:
        oneOf:
        - $ref: '#/components/messages/orders.order.placed.v1'
        - $ref: '#/components/messages/orders.order.confirmed.v1'
        - $ref: '#/components/messages/orders.order.cancelled.v1'
        - $ref: '#/components/messages/orders.order.failed.v1'
  ecom.payments.v1:
    description: Topic ecom.payments.v1; key by aggregate id; ordering only per partition key.
    subscribe:
      operationId: consume_ecom_payments_v1
      message:
        oneOf:
        - $ref: '#/components/messages/payments.payment.authorized.v1'
        - $ref: '#/components/messages/payments.payment.captured.v1'
        - $ref: '#/components/messages/payments.payment.failed.v1'
        - $ref: '#/components/messages/payments.payment.refunded.v1'
  ecom.invoices.v1:
    description: Topic ecom.invoices.v1; key by aggregate id; ordering only per partition key.
    subscribe:
      operationId: consume_ecom_invoices_v1
      message:
        oneOf:
        - $ref: '#/components/messages/invoices.invoice.upload_requested.v1'
        - $ref: '#/components/messages/invoices.invoice.processed.v1'
        - $ref: '#/components/messages/invoices.invoice.failed.v1'
  ecom.notifications.v1:
    description: Topic ecom.notifications.v1; key by aggregate id; ordering only per partition key.
    subscribe:
      operationId: consume_ecom_notifications_v1
      message:
        oneOf:
        - $ref: '#/components/messages/notifications.notification.sent.v1'
        - $ref: '#/components/messages/notifications.notification.failed.v1'
  ecom.analytics.v1:
    description: Topic ecom.analytics.v1; key by aggregate id; ordering only per partition key.
    subscribe:
      operationId: consume_ecom_analytics_v1
      message:
        oneOf:
        - $ref: '#/components/messages/analytics.sales.aggregated.v1'
components:
  messages:
    catalog.product.created.v1:
      name: catalog.product.created.v1
      title: catalog.product.created.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/catalog.product.created.v1.schema.json
    catalog.product.updated.v1:
      name: catalog.product.updated.v1
      title: catalog.product.updated.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/catalog.product.updated.v1.schema.json
    catalog.product.archived.v1:
      name: catalog.product.archived.v1
      title: catalog.product.archived.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/catalog.product.archived.v1.schema.json
    inventory.stock.reserved.v1:
      name: inventory.stock.reserved.v1
      title: inventory.stock.reserved.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/inventory.stock.reserved.v1.schema.json
    inventory.stock.released.v1:
      name: inventory.stock.released.v1
      title: inventory.stock.released.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/inventory.stock.released.v1.schema.json
    inventory.stock.adjusted.v1:
      name: inventory.stock.adjusted.v1
      title: inventory.stock.adjusted.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/inventory.stock.adjusted.v1.schema.json
    orders.order.placed.v1:
      name: orders.order.placed.v1
      title: orders.order.placed.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/orders.order.placed.v1.schema.json
    orders.order.confirmed.v1:
      name: orders.order.confirmed.v1
      title: orders.order.confirmed.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/orders.order.confirmed.v1.schema.json
    orders.order.cancelled.v1:
      name: orders.order.cancelled.v1
      title: orders.order.cancelled.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/orders.order.cancelled.v1.schema.json
    orders.order.failed.v1:
      name: orders.order.failed.v1
      title: orders.order.failed.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/orders.order.failed.v1.schema.json
    payments.payment.authorized.v1:
      name: payments.payment.authorized.v1
      title: payments.payment.authorized.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/payments.payment.authorized.v1.schema.json
    payments.payment.captured.v1:
      name: payments.payment.captured.v1
      title: payments.payment.captured.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/payments.payment.captured.v1.schema.json
    payments.payment.failed.v1:
      name: payments.payment.failed.v1
      title: payments.payment.failed.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/payments.payment.failed.v1.schema.json
    payments.payment.refunded.v1:
      name: payments.payment.refunded.v1
      title: payments.payment.refunded.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/payments.payment.refunded.v1.schema.json
    invoices.invoice.upload_requested.v1:
      name: invoices.invoice.upload_requested.v1
      title: invoices.invoice.upload_requested.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/invoices.invoice.upload_requested.v1.schema.json
    invoices.invoice.processed.v1:
      name: invoices.invoice.processed.v1
      title: invoices.invoice.processed.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/invoices.invoice.processed.v1.schema.json
    invoices.invoice.failed.v1:
      name: invoices.invoice.failed.v1
      title: invoices.invoice.failed.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/invoices.invoice.failed.v1.schema.json
    notifications.notification.sent.v1:
      name: notifications.notification.sent.v1
      title: notifications.notification.sent.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/notifications.notification.sent.v1.schema.json
    notifications.notification.failed.v1:
      name: notifications.notification.failed.v1
      title: notifications.notification.failed.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/notifications.notification.failed.v1.schema.json
    analytics.sales.aggregated.v1:
      name: analytics.sales.aggregated.v1
      title: analytics.sales.aggregated.v1
      contentType: application/json
      payload:
        $ref: ../schemas/events/analytics.sales.aggregated.v1.schema.json
```

## 2.16 File: `04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py`

Full application-repository-relative path: `contracts/scripts/validate_contracts.py`

Status: `NEW`

```python
#!/usr/bin/env python3
"""Offline structural validation of OpenAPI, AsyncAPI and JSON Schema contracts."""
from pathlib import Path
import json
import re
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
SERVICES = {
    "catalog-service": {"catalog.read", "catalog.write"},
    "order-service": {"orders.write", "orders.read.own", "orders.read.all"},
    "inventory-service": {"inventory.read", "inventory.write"},
    "payment-service": {"payments.write", "payments.read"},
    "invoice-service": {"invoices.write", "invoices.read.own", "invoices.read.all"},
    "audit-service": {"audit.read"},
    "notification-service": {"notifications.read"},
    "analytics-service": {"analytics.read"},
}
TOPICS = {
    "ecom.catalog.v1", "ecom.inventory.v1", "ecom.orders.v1", "ecom.payments.v1",
    "ecom.invoices.v1", "ecom.notifications.v1", "ecom.analytics.v1",
}
PROBLEM_FIELDS = {"type", "title", "status", "detail", "instance", "code", "correlationId"}
FORBIDDEN_REQUIRED_PAYLOAD = {"email", "phone", "cardNumber", "pan", "cvv", "trackData"}

errors = []


def fail(msg):
    errors.append(msg)


def resolve_local_ref(doc, ref, source):
    if not ref.startswith("#/"):
        fail(f"{source}: non-local ref not expected here: {ref}")
        return False
    node = doc
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            fail(f"{source}: unresolved ref {ref}")
            return False
        node = node[part]
    return True


def validate_openapi(path, expected_scopes):
    doc = yaml.safe_load(path.read_text())
    if not isinstance(doc, dict) or not str(doc.get("openapi", "")).startswith("3.1"):
        fail(f"{path.name}: openapi must be 3.1.x")
        return
    if not doc.get("info", {}).get("title") or not doc.get("info", {}).get("version"):
        fail(f"{path.name}: info.title/version required")
    scheme = doc.get("components", {}).get("securitySchemes", {}).get("oauth2", {})
    if scheme.get("type") != "oauth2":
        fail(f"{path.name}: oauth2 security scheme required")
    scheme_scopes = set()
    for flow in scheme.get("flows", {}).values():
        if not flow.get("tokenUrl"):
            fail(f"{path.name}: oauth2 flow missing tokenUrl")
        scheme_scopes.update(flow.get("scopes", {}).keys())
    if not expected_scopes.issubset(scheme_scopes):
        fail(f"{path.name}: missing oauth2 scopes {expected_scopes - scheme_scopes}")
    schemas = doc.get("components", {}).get("schemas", {})
    pd = schemas.get("ProblemDetail", {})
    if not PROBLEM_FIELDS.issubset(set(pd.get("properties", {}).keys())):
        fail(f"{path.name}: ProblemDetail missing required RFC9457 fields")
    paths = doc.get("paths", {})
    if not paths:
        fail(f"{path.name}: no paths")
    for p, methods in paths.items():
        for method, operation in methods.items():
            if method not in {"get", "post", "put", "patch", "delete"}:
                fail(f"{path.name}: invalid method {method} on {p}")
                continue
            if not operation.get("operationId"):
                fail(f"{path.name}: missing operationId {method} {p}")
            if not operation.get("responses"):
                fail(f"{path.name}: missing responses {method} {p}")
            sec = operation.get("security")
            if sec is None:
                sec = doc.get("security", [])
            scopes_used = set()
            for req in sec:
                for _, scopes in req.items():
                    scopes_used.update(scopes)
            if p.startswith("/health") or p == "/actuator/info" or "/webhooks/" in p:
                if sec != []:
                    fail(f"{path.name}: public route must set security: [] for {method} {p}")
            else:
                if not scopes_used or not scopes_used.issubset(expected_scopes):
                    fail(f"{path.name}: invalid/empty scopes {scopes_used} for {method} {p}")
            for code, response in operation.get("responses", {}).items():
                if not str(code).isdigit() and not re.match(r"^[1-5]XX$", str(code)):
                    fail(f"{path.name}: invalid response code {code} {method} {p}")
                if "content" in response:
                    content = response["content"]
                    for media in content.values():
                        sch = media.get("schema", {})
                        if "$ref" in sch:
                            resolve_local_ref(doc, sch["$ref"], path.name)
            rb = operation.get("requestBody", {})
            for media in rb.get("content", {}).values():
                sch = media.get("schema", {})
                if "$ref" in sch:
                    resolve_local_ref(doc, sch["$ref"], path.name)
    # resolve all schema refs recursively
    for name, schema in schemas.items():
        def walk(node):
            if isinstance(node, dict):
                if "$ref" in node:
                    resolve_local_ref(doc, node["$ref"], f"{path.name}#{name}")
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)
        walk(schema)


subjects = json.loads((ROOT / "subjects.json").read_text())
entries = subjects.get("subjects", [])
if subjects.get("compatibility") != "BACKWARD_TRANSITIVE":
    fail("subjects.json compatibility must be BACKWARD_TRANSITIVE")
if not entries:
    fail("subjects.json has no subjects")
subjects_by_event = {}
topics_seen = set()
for entry in entries:
    et = entry["eventType"]
    topic = entry["topic"]
    subject = entry["subject"]
    sf = ROOT / entry["schemaFile"]
    if subject != f"{topic}-{et}-value":
        fail(f"subject naming mismatch {subject} for {et}")
    if not sf.is_file():
        fail(f"missing schema file {entry['schemaFile']}")
        continue
    try:
        schema = json.loads(sf.read_text())
    except Exception as exc:
        fail(f"invalid JSON {sf.name}: {exc}")
        continue
    if schema.get("type") != "object":
        fail(f"{sf.name}: root type must be object")
    required = set(schema.get("required", []))
    want_req = {"eventId", "eventType", "eventVersion", "occurredAt", "producer",
                "aggregateType", "aggregateId", "correlationId", "schemaSubject", "payload"}
    if not want_req.issubset(required):
        fail(f"{sf.name}: envelope required fields missing {want_req - required}")
    props = schema.get("properties", {})
    if props.get("eventType", {}).get("const") != et:
        fail(f"{sf.name}: eventType const mismatch")
    if props.get("schemaSubject", {}).get("const") != subject:
        fail(f"{sf.name}: schemaSubject const mismatch")
    payload = props.get("payload", {})
    payload_props = set(payload.get("properties", {}).keys())
    payload_req = set(payload.get("required", []))
    if not payload_req.issubset(payload_props):
        fail(f"{sf.name}: payload required field not declared")
    if payload_req & FORBIDDEN_REQUIRED_PAYLOAD:
        fail(f"{sf.name}: forbidden PII/PCI required payload fields {payload_req & FORBIDDEN_REQUIRED_PAYLOAD}")
    subjects_by_event[et] = entry
    topics_seen.add(topic)
if topics_seen != TOPICS:
    fail(f"topic set mismatch: {topics_seen ^ TOPICS}")

asyncapi = yaml.safe_load((ROOT / "asyncapi/ecom-events.asyncapi.yaml").read_text())
if not str(asyncapi.get("asyncapi", "")).startswith("2."):
    fail("asyncapi must be 2.x")
channels = asyncapi.get("channels", {})
if set(channels.keys()) != TOPICS:
    fail(f"asyncapi channels mismatch: {set(channels.keys()) ^ TOPICS}")
messages = asyncapi.get("components", {}).get("messages", {})
for et, entry in subjects_by_event.items():
    if et not in messages:
        fail(f"asyncapi missing message {et}")
        continue
    payload_ref = messages[et].get("payload", {}).get("$ref")
    if not payload_ref:
        fail(f"asyncapi message {et} missing payload ref")
        continue
    target = (ROOT / "asyncapi" / payload_ref).resolve()
    if target != (ROOT / entry["schemaFile"]).resolve():
        fail(f"asyncapi message {et} payload ref mismatch {payload_ref}")
    if not target.is_file():
        fail(f"asyncapi message {et} target missing {payload_ref}")
for channel in channels.values():
    for msg_ref in channel.get("subscribe", {}).get("message", {}).get("oneOf", []):
        ref = msg_ref.get("$ref", "")
        name = ref.split("/")[-1]
        if name not in messages:
            fail(f"asyncapi unresolved message ref {ref}")

for service, scopes in SERVICES.items():
    validate_openapi(ROOT / "openapi" / f"{service}.openapi.yaml", scopes)

if errors:
    for e in errors:
        print("FAIL:", e, file=sys.stderr)
    sys.exit(1)
print(f"OK: {len(SERVICES)} OpenAPI 3.1 contracts, {len(entries)} JSON schemas, {len(TOPICS)} AsyncAPI channels/subjects validated")
```

## 2.17 File: `04_APPLICATION/ecommerce-platform/contracts/scripts/verify_schema_registry.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/scripts/verify_schema_registry.py`

Full application-repository-relative path: `contracts/scripts/verify_schema_registry.py`

Status: `NEW`

```python
#!/usr/bin/env python3
"""Register every event schema in a real Schema Registry and prove BACKWARD_TRANSITIVE enforcement."""
from pathlib import Path
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get("SCHEMA_REGISTRY_URL", "http://127.0.0.1:18085").rstrip("/")


def call(method, path, body=None, expected=(200, 201)):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/vnd.schemaregistry.v1+json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = resp.status
            text = resp.read().decode()
    except urllib.error.HTTPError as exc:
        status = exc.code
        text = exc.read().decode()
    if status not in expected:
        raise RuntimeError(f"{method} {path} -> {status}: {text}")
    return status, (json.loads(text) if text else None)


def wait_ready():
    last = None
    for _ in range(60):
        try:
            call("GET", "/subjects", expected=(200,))
            return
        except Exception as exc:  # retry startup only
            last = exc
            time.sleep(2)
    raise RuntimeError(f"Schema Registry not ready: {last}")


wait_ready()
call("PUT", "/config", {"compatibility": "BACKWARD_TRANSITIVE"})
catalogue = json.loads((ROOT / "subjects.json").read_text())
registered = []
for entry in catalogue["subjects"]:
    subject = entry["subject"]
    schema_path = ROOT / entry["schemaFile"]
    schema_text = schema_path.read_text()
    call("PUT", "/config/" + urllib.parse.quote(subject, safe=""), {"compatibility": "BACKWARD_TRANSITIVE"})
    _, result = call("POST", "/subjects/" + urllib.parse.quote(subject, safe="") + "/versions",
                     {"schemaType": "JSON", "schema": schema_text})
    _, latest = call("GET", "/subjects/" + urllib.parse.quote(subject, safe="") + "/versions/latest")
    if latest.get("subject") != subject or latest.get("schemaType") != "JSON":
        raise RuntimeError(f"Unexpected latest schema for {subject}: {latest}")
    registered.append((subject, result.get("id") if isinstance(result, dict) else result))

probe_subject = "contracts.compatibility.probe-value"
probe_url = "/subjects/" + urllib.parse.quote(probe_subject, safe="")
try:
    call("DELETE", probe_url, expected=(200, 404))
except Exception:
    pass
call("PUT", "/config" + "/" + urllib.parse.quote(probe_subject, safe=""), {"compatibility": "BACKWARD_TRANSITIVE"})
baseline = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": ["eventId"],
    "properties": {"eventId": {"type": "string"}}
}
call("POST", probe_url + "/versions", {"schemaType": "JSON", "schema": json.dumps(baseline)})
additive = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": ["eventId"],
    "properties": {"eventId": {"type": "string"}, "optionalNote": {"type": "string"}}
}
call("POST", probe_url + "/versions", {"schemaType": "JSON", "schema": json.dumps(additive)})
breaking = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": ["eventId", "newRequiredField"],
    "properties": {"eventId": {"type": "string"}, "newRequiredField": {"type": "string"}}
}
status, _ = call("POST", probe_url + "/versions",
                 {"schemaType": "JSON", "schema": json.dumps(breaking)}, expected=(409, 422))
call("DELETE", probe_url, expected=(200, 404))

_, subjects = call("GET", "/subjects")
subject_set = set(subjects)
missing = [s for s, _ in registered if s not in subject_set]
if missing:
    raise RuntimeError(f"Registered subjects missing: {missing}")
print(f"OK: registered {len(registered)} JSON Schemas; compatible additive change accepted; breaking change rejected HTTP {status}; cleanup complete")
```

## 2.18 File: `04_APPLICATION/ecommerce-platform/contracts/scripts/verify-schema-registry.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/scripts/verify-schema-registry.sh`

Full application-repository-relative path: `contracts/scripts/verify-schema-registry.sh`

Status: `NEW`

```bash
#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONTRACTS_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
COMPOSE_FILE="$CONTRACTS_DIR/compose.yaml"

cleanup() {
  docker compose -f "$COMPOSE_FILE" down -v --remove-orphans >/dev/null 2>&1 || true
}
trap cleanup EXIT

docker compose -f "$COMPOSE_FILE" up -d
python3 "$CONTRACTS_DIR/scripts/verify_schema_registry.py"
docker compose -f "$COMPOSE_FILE" exec -T kafka \
  /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --list | grep -qx '_schemas'
echo "OK: real Kafka broker contains _schemas topic and Schema Registry compatibility checks passed"
```

## 2.19 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/analytics.sales.aggregated.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/analytics.sales.aggregated.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/analytics.sales.aggregated.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.analytics.v1-analytics.sales.aggregated.v1-value",
  "title": "analytics.sales.aggregated.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "analytics.sales.aggregated.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "analytics-service"
    },
    "aggregateType": {
      "const": "SalesProjection"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.analytics.v1-analytics.sales.aggregated.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "windowStart",
        "windowEnd",
        "currency",
        "orderCount",
        "grossMinor"
      ],
      "properties": {
        "windowStart": {
          "type": "string",
          "format": "date-time"
        },
        "windowEnd": {
          "type": "string",
          "format": "date-time"
        },
        "currency": {
          "type": "string"
        },
        "orderCount": {
          "type": "integer"
        },
        "grossMinor": {
          "type": "integer"
        }
      }
    }
  }
}
```

## 2.20 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/catalog.product.archived.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/catalog.product.archived.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/catalog.product.archived.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.catalog.v1-catalog.product.archived.v1-value",
  "title": "catalog.product.archived.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "catalog.product.archived.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "catalog-service"
    },
    "aggregateType": {
      "const": "Product"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.catalog.v1-catalog.product.archived.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "productId",
        "reason",
        "version"
      ],
      "properties": {
        "productId": {
          "type": "string"
        },
        "reason": {
          "type": "string"
        },
        "version": {
          "type": "integer"
        }
      }
    }
  }
}
```

## 2.21 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/catalog.product.created.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/catalog.product.created.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/catalog.product.created.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.catalog.v1-catalog.product.created.v1-value",
  "title": "catalog.product.created.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "catalog.product.created.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "catalog-service"
    },
    "aggregateType": {
      "const": "Product"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.catalog.v1-catalog.product.created.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "productId",
        "sku",
        "title",
        "price",
        "currency",
        "category",
        "status",
        "version"
      ],
      "properties": {
        "productId": {
          "type": "string"
        },
        "sku": {
          "type": "string"
        },
        "title": {
          "type": "string"
        },
        "price": {
          "type": "object",
          "required": [
            "amountMinor",
            "currency"
          ],
          "properties": {
            "amountMinor": {
              "type": "integer"
            },
            "currency": {
              "type": "string"
            }
          }
        },
        "currency": {
          "type": "string"
        },
        "category": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "version": {
          "type": "integer"
        }
      }
    }
  }
}
```

## 2.22 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/catalog.product.updated.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/catalog.product.updated.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/catalog.product.updated.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.catalog.v1-catalog.product.updated.v1-value",
  "title": "catalog.product.updated.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "catalog.product.updated.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "catalog-service"
    },
    "aggregateType": {
      "const": "Product"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.catalog.v1-catalog.product.updated.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "productId",
        "changedFields",
        "version",
        "status"
      ],
      "properties": {
        "productId": {
          "type": "string"
        },
        "changedFields": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "version": {
          "type": "integer"
        },
        "status": {
          "type": "string"
        }
      }
    }
  }
}
```

## 2.23 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/inventory.stock.adjusted.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/inventory.stock.adjusted.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/inventory.stock.adjusted.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.inventory.v1-inventory.stock.adjusted.v1-value",
  "title": "inventory.stock.adjusted.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "inventory.stock.adjusted.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "inventory-service"
    },
    "aggregateType": {
      "const": "Inventory"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.inventory.v1-inventory.stock.adjusted.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "sku",
        "delta",
        "reason",
        "actorRef",
        "onHandQuantity",
        "reservedQuantity",
        "availableQuantity"
      ],
      "properties": {
        "sku": {
          "type": "string"
        },
        "delta": {
          "type": "integer"
        },
        "reason": {
          "type": "string"
        },
        "actorRef": {
          "type": "string"
        },
        "onHandQuantity": {
          "type": "integer"
        },
        "reservedQuantity": {
          "type": "integer"
        },
        "availableQuantity": {
          "type": "integer"
        }
      }
    }
  }
}
```

## 2.24 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/inventory.stock.released.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/inventory.stock.released.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/inventory.stock.released.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.inventory.v1-inventory.stock.released.v1-value",
  "title": "inventory.stock.released.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "inventory.stock.released.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "inventory-service"
    },
    "aggregateType": {
      "const": "Inventory"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.inventory.v1-inventory.stock.released.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "reservationId",
        "orderId",
        "sku",
        "quantity",
        "reason"
      ],
      "properties": {
        "reservationId": {
          "type": "string"
        },
        "orderId": {
          "type": "string"
        },
        "sku": {
          "type": "string"
        },
        "quantity": {
          "type": "integer"
        },
        "reason": {
          "type": "string"
        }
      }
    }
  }
}
```

## 2.25 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/inventory.stock.reserved.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/inventory.stock.reserved.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/inventory.stock.reserved.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.inventory.v1-inventory.stock.reserved.v1-value",
  "title": "inventory.stock.reserved.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "inventory.stock.reserved.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "inventory-service"
    },
    "aggregateType": {
      "const": "Inventory"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.inventory.v1-inventory.stock.reserved.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "reservationId",
        "orderId",
        "sku",
        "quantity",
        "status"
      ],
      "properties": {
        "reservationId": {
          "type": "string"
        },
        "orderId": {
          "type": "string"
        },
        "sku": {
          "type": "string"
        },
        "quantity": {
          "type": "integer"
        },
        "status": {
          "type": "string"
        }
      }
    }
  }
}
```

## 2.26 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/invoices.invoice.failed.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/invoices.invoice.failed.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/invoices.invoice.failed.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.invoices.v1-invoices.invoice.failed.v1-value",
  "title": "invoices.invoice.failed.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "invoices.invoice.failed.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "invoice-service"
    },
    "aggregateType": {
      "const": "Invoice"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.invoices.v1-invoices.invoice.failed.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "invoiceId",
        "orderId",
        "reasonCode",
        "quarantineReference",
        "failedAt"
      ],
      "properties": {
        "invoiceId": {
          "type": "string"
        },
        "orderId": {
          "type": "string"
        },
        "reasonCode": {
          "type": "string"
        },
        "quarantineReference": {
          "type": "string"
        },
        "failedAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

## 2.27 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/invoices.invoice.processed.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/invoices.invoice.processed.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/invoices.invoice.processed.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.invoices.v1-invoices.invoice.processed.v1-value",
  "title": "invoices.invoice.processed.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "invoices.invoice.processed.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "invoice-service"
    },
    "aggregateType": {
      "const": "Invoice"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.invoices.v1-invoices.invoice.processed.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "invoiceId",
        "orderId",
        "documentId",
        "objectKey",
        "status",
        "contentType",
        "sizeBytes",
        "processedAt"
      ],
      "properties": {
        "invoiceId": {
          "type": "string"
        },
        "orderId": {
          "type": "string"
        },
        "documentId": {
          "type": "string"
        },
        "objectKey": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "contentType": {
          "type": "string"
        },
        "sizeBytes": {
          "type": "integer"
        },
        "processedAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

## 2.28 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/invoices.invoice.upload_requested.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/invoices.invoice.upload_requested.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/invoices.invoice.upload_requested.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
  "title": "invoices.invoice.upload_requested.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "invoices.invoice.upload_requested.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "invoice-service"
    },
    "aggregateType": {
      "const": "Invoice"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "invoiceId",
        "orderId",
        "objectKey",
        "expiresAt",
        "contentType",
        "sizeBytes"
      ],
      "properties": {
        "invoiceId": {
          "type": "string"
        },
        "orderId": {
          "type": "string"
        },
        "objectKey": {
          "type": "string"
        },
        "expiresAt": {
          "type": "string",
          "format": "date-time"
        },
        "contentType": {
          "type": "string"
        },
        "sizeBytes": {
          "type": "integer"
        }
      }
    }
  }
}
```

## 2.29 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/notifications.notification.failed.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/notifications.notification.failed.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/notifications.notification.failed.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.notifications.v1-notifications.notification.failed.v1-value",
  "title": "notifications.notification.failed.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "notifications.notification.failed.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "notification-service"
    },
    "aggregateType": {
      "const": "Notification"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.notifications.v1-notifications.notification.failed.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "notificationId",
        "channel",
        "templateRef",
        "targetRef",
        "attempts",
        "status",
        "reasonCode"
      ],
      "properties": {
        "notificationId": {
          "type": "string"
        },
        "channel": {
          "type": "string"
        },
        "templateRef": {
          "type": "string"
        },
        "targetRef": {
          "type": "string"
        },
        "attempts": {
          "type": "integer"
        },
        "status": {
          "type": "string"
        },
        "reasonCode": {
          "type": "string"
        }
      }
    }
  }
}
```

## 2.30 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/notifications.notification.sent.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/notifications.notification.sent.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/notifications.notification.sent.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.notifications.v1-notifications.notification.sent.v1-value",
  "title": "notifications.notification.sent.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "notifications.notification.sent.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "notification-service"
    },
    "aggregateType": {
      "const": "Notification"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.notifications.v1-notifications.notification.sent.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "notificationId",
        "channel",
        "templateRef",
        "targetRef",
        "attempts",
        "status"
      ],
      "properties": {
        "notificationId": {
          "type": "string"
        },
        "channel": {
          "type": "string"
        },
        "templateRef": {
          "type": "string"
        },
        "targetRef": {
          "type": "string"
        },
        "attempts": {
          "type": "integer"
        },
        "status": {
          "type": "string"
        }
      }
    }
  }
}
```

## 2.31 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.cancelled.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.cancelled.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/orders.order.cancelled.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.orders.v1-orders.order.cancelled.v1-value",
  "title": "orders.order.cancelled.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "orders.order.cancelled.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "order-service"
    },
    "aggregateType": {
      "const": "Order"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.orders.v1-orders.order.cancelled.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "orderId",
        "customerRef",
        "status",
        "reason",
        "cancelledAt"
      ],
      "properties": {
        "orderId": {
          "type": "string"
        },
        "customerRef": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "reason": {
          "type": "string"
        },
        "cancelledAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

## 2.32 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.confirmed.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.confirmed.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/orders.order.confirmed.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.orders.v1-orders.order.confirmed.v1-value",
  "title": "orders.order.confirmed.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "orders.order.confirmed.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "order-service"
    },
    "aggregateType": {
      "const": "Order"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.orders.v1-orders.order.confirmed.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "orderId",
        "paymentId",
        "customerRef",
        "status",
        "confirmedAt"
      ],
      "properties": {
        "orderId": {
          "type": "string"
        },
        "paymentId": {
          "type": "string"
        },
        "customerRef": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "confirmedAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

## 2.33 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.failed.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.failed.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/orders.order.failed.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.orders.v1-orders.order.failed.v1-value",
  "title": "orders.order.failed.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "orders.order.failed.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "order-service"
    },
    "aggregateType": {
      "const": "Order"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.orders.v1-orders.order.failed.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "orderId",
        "customerRef",
        "status",
        "reasonCode",
        "failedStep",
        "failedAt"
      ],
      "properties": {
        "orderId": {
          "type": "string"
        },
        "customerRef": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "reasonCode": {
          "type": "string"
        },
        "failedStep": {
          "type": "string"
        },
        "failedAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

## 2.34 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.placed.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/orders.order.placed.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/orders.order.placed.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.orders.v1-orders.order.placed.v1-value",
  "title": "orders.order.placed.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "orders.order.placed.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "order-service"
    },
    "aggregateType": {
      "const": "Order"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.orders.v1-orders.order.placed.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "orderId",
        "customerRef",
        "status",
        "lines",
        "total",
        "currency",
        "placedAt"
      ],
      "properties": {
        "orderId": {
          "type": "string"
        },
        "customerRef": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "lines": {
          "type": "array",
          "items": {
            "type": "object",
            "required": [
              "sku",
              "quantity",
              "unitPriceMinor",
              "lineTotalMinor"
            ],
            "properties": {
              "sku": {
                "type": "string"
              },
              "quantity": {
                "type": "integer"
              },
              "unitPriceMinor": {
                "type": "integer"
              },
              "lineTotalMinor": {
                "type": "integer"
              }
            }
          }
        },
        "total": {
          "type": "object",
          "required": [
            "amountMinor",
            "currency"
          ],
          "properties": {
            "amountMinor": {
              "type": "integer"
            },
            "currency": {
              "type": "string"
            }
          }
        },
        "currency": {
          "type": "string"
        },
        "placedAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

## 2.35 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.authorized.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.authorized.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/payments.payment.authorized.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.payments.v1-payments.payment.authorized.v1-value",
  "title": "payments.payment.authorized.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "payments.payment.authorized.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "payment-service"
    },
    "aggregateType": {
      "const": "Payment"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.payments.v1-payments.payment.authorized.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "paymentId",
        "orderId",
        "status",
        "amount",
        "currency",
        "provider",
        "providerReference",
        "authorizedAt"
      ],
      "properties": {
        "paymentId": {
          "type": "string"
        },
        "orderId": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "amount": {
          "type": "object",
          "required": [
            "amountMinor",
            "currency"
          ],
          "properties": {
            "amountMinor": {
              "type": "integer"
            },
            "currency": {
              "type": "string"
            }
          }
        },
        "currency": {
          "type": "string"
        },
        "provider": {
          "type": "string"
        },
        "providerReference": {
          "type": "string"
        },
        "authorizedAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

## 2.36 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.captured.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.captured.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/payments.payment.captured.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.payments.v1-payments.payment.captured.v1-value",
  "title": "payments.payment.captured.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "payments.payment.captured.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "payment-service"
    },
    "aggregateType": {
      "const": "Payment"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.payments.v1-payments.payment.captured.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "paymentId",
        "orderId",
        "status",
        "amount",
        "currency",
        "provider",
        "providerReference",
        "capturedAt"
      ],
      "properties": {
        "paymentId": {
          "type": "string"
        },
        "orderId": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "amount": {
          "type": "object",
          "required": [
            "amountMinor",
            "currency"
          ],
          "properties": {
            "amountMinor": {
              "type": "integer"
            },
            "currency": {
              "type": "string"
            }
          }
        },
        "currency": {
          "type": "string"
        },
        "provider": {
          "type": "string"
        },
        "providerReference": {
          "type": "string"
        },
        "capturedAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

## 2.37 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.failed.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.failed.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/payments.payment.failed.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.payments.v1-payments.payment.failed.v1-value",
  "title": "payments.payment.failed.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "payments.payment.failed.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "payment-service"
    },
    "aggregateType": {
      "const": "Payment"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.payments.v1-payments.payment.failed.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "paymentId",
        "orderId",
        "status",
        "amount",
        "currency",
        "provider",
        "reasonCode",
        "failedAt"
      ],
      "properties": {
        "paymentId": {
          "type": "string"
        },
        "orderId": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "amount": {
          "type": "object",
          "required": [
            "amountMinor",
            "currency"
          ],
          "properties": {
            "amountMinor": {
              "type": "integer"
            },
            "currency": {
              "type": "string"
            }
          }
        },
        "currency": {
          "type": "string"
        },
        "provider": {
          "type": "string"
        },
        "reasonCode": {
          "type": "string"
        },
        "failedAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

## 2.38 File: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.refunded.v1.schema.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/schemas/events/payments.payment.refunded.v1.schema.json`

Full application-repository-relative path: `contracts/schemas/events/payments.payment.refunded.v1.schema.json`

Status: `NEW`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://contracts.ecommerce.example/ecom.payments.v1-payments.payment.refunded.v1-value",
  "title": "payments.payment.refunded.v1 envelope",
  "description": "Versioned event envelope and payload contract. additive optional fields only within v1; breaking change requires new major topic/version with dual-publish/consume window.",
  "type": "object",
  "additionalProperties": true,
  "required": [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "format": "uuid"
    },
    "eventType": {
      "const": "payments.payment.refunded.v1"
    },
    "eventVersion": {
      "const": 1
    },
    "occurredAt": {
      "type": "string",
      "format": "date-time"
    },
    "producer": {
      "const": "payment-service"
    },
    "aggregateType": {
      "const": "Payment"
    },
    "aggregateId": {
      "type": "string",
      "minLength": 1
    },
    "correlationId": {
      "type": "string",
      "minLength": 1
    },
    "causationId": {
      "type": [
        "string",
        "null"
      ]
    },
    "traceparent": {
      "type": [
        "string",
        "null"
      ]
    },
    "schemaSubject": {
      "const": "ecom.payments.v1-payments.payment.refunded.v1-value"
    },
    "payload": {
      "type": "object",
      "additionalProperties": true,
      "required": [
        "paymentId",
        "orderId",
        "status",
        "amount",
        "currency",
        "provider",
        "refundId",
        "refundAmountMinor",
        "reason",
        "refundedAt"
      ],
      "properties": {
        "paymentId": {
          "type": "string"
        },
        "orderId": {
          "type": "string"
        },
        "status": {
          "type": "string"
        },
        "amount": {
          "type": "object",
          "required": [
            "amountMinor",
            "currency"
          ],
          "properties": {
            "amountMinor": {
              "type": "integer"
            },
            "currency": {
              "type": "string"
            }
          }
        },
        "currency": {
          "type": "string"
        },
        "provider": {
          "type": "string"
        },
        "refundId": {
          "type": "string"
        },
        "refundAmountMinor": {
          "type": "integer"
        },
        "reason": {
          "type": "string"
        },
        "refundedAt": {
          "type": "string",
          "format": "date-time"
        }
      }
    }
  }
}
```

---

# 3. Validation commands, results and evidence

## Prerequisites

- Python 3.12 with PyYAML 6.0.3 (`python3 -m pip install -r contracts/requirements.txt`).
- Docker Engine + Docker Compose v2 for real Kafka/Schema Registry verification.
- No AWS account, no cloud credentials, no cloud spend.

## Offline contract validation

```bash
cd "$APP_ROOT"
python3 -m pip install -r contracts/requirements.txt
./scripts/verify-contracts.sh
```

Actual result in temporary copy:

```text
OK: 8 OpenAPI 3.1 contracts, 20 JSON schemas, 7 AsyncAPI channels/subjects validated
```

## Real local Kafka + Schema Registry validation

```bash
cd "$APP_ROOT"
./scripts/verify-contracts.sh --with-schema-registry
```

What it runs: starts pinned real Kafka 4.4.0 + Schema Registry 8.4.1 compose; waits readiness; sets global/per-subject `BACKWARD_TRANSITIVE`; registers all 20 subjects; reads latest versions; probe subject baseline → additive optional accepted → breaking required field rejected 409; deletes probe; verifies all 20 subjects; runs `kafka-topics.sh --list` inside real Kafka container and verifies `_schemas`; tears down compose containers/network/volumes with `down -v --remove-orphans` via trap.

Actual result in temporary copy:

```text
OK: 8 OpenAPI 3.1 contracts, 20 JSON schemas, 7 AsyncAPI channels/subjects validated
... docker compose up ...
OK: registered 20 JSON Schemas; compatible additive change accepted; breaking change rejected HTTP 409; cleanup complete
OK: real Kafka broker contains _schemas topic and Schema Registry compatibility checks passed
```

Cleanup/residual check:

```bash
docker compose -f contracts/compose.yaml down -v --remove-orphans
docker ps -a --format '{{.Names}} {{.Image}}' | grep -E 'ecom-contracts' || true
```

Expected: no `ecom-contracts` containers/network/volumes remain; no cloud resources; no residual cost.

## Existing service regression check

No service source/config/build files changed, but root build is a regression guard:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
```

Actual result in temporary copy after applying 17+19 changes:

```text
BUILD SUCCESSFUL in 43s
14 actionable tasks: 10 executed, 4 up-to-date
```

## CI gate

`.github/workflows/ci.yml` runs wrapper verify → all-service build → Python venv + PyYAML → `./scripts/verify-contracts.sh --with-schema-registry`. Failed validation/compatibility fails CI and must block release/deployment.

---

# 4. Manual local operation

```bash
cd "$APP_ROOT"
docker compose -f contracts/compose.yaml up -d
curl -s http://127.0.0.1:18085/subjects | python3 -m json.tool
docker compose -f contracts/compose.yaml down -v --remove-orphans
```

Local stack is ephemeral/local-only. Do not reuse local schema-registry URL/credentials in AWS/Confluent Cloud. Managed Confluent Cloud topics/schemas/ACLs/private network are planned in `61`/`62` with explicit account/budget approval.

---

# 5. Follow-up queue

This slice is `19`. Next apply turn applies/validates `19` in actual repo. Next reference-creation turn after applying `19` is `20-CATALOG-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md` (catalog-service DynamoDB outbox relay -> Kafka using these contracts and Schema Registry). Follow `20`–`65` in exact order; do not skip dependencies. Do not rewrite this document after apply; create a new numbered contract update reference if the contract changes.
