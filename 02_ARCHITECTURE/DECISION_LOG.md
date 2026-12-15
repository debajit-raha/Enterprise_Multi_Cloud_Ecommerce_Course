# Decision Log

- Work package: ARCH-01
- Date: 2026-12-15
- Status: **PROPOSED — NOT APPROVED**
- Rule: no decision is `ACCEPTED` until a human records a verdict here and the ADR status is updated.

## 1. How to use this log

For each row, write one of:

- `ACCEPT` — approve as written.
- `AMEND` — approve with the stated change; record the change.
- `REJECT` — do not use; record the alternative.
- `DEFER` — not needed for the next work package; record why.

Do not approve a decision whose evidence is missing if the decision depends on a cloud capability.
Use `VERIFY-IN-COMP-01` for those.

## 2. Status summary

| Status | Count | Meaning |
|---|---:|---|
| PROPOSED | 45 | A recommendation exists and needs a human verdict |
| OPEN | 19 | No recommendation can be finalized without user input or research |
| DEFERRED | 2 | Intentionally postponed |
| ACCEPTED | 0 | None; this is a proposal package |
| **Total** | **66** | D-001 … D-066 |

Counts are for the rows in section 3. They must be updated if rows are added or removed.

## 3. Decision register

| ID | Decision | Where documented | Status | Human verdict |
|---|---|---|---|---|
| D-001 | Scope and non-goals: eight business capabilities, no shipping/tax/promotions/search in v1 | A-01 §1 | PROPOSED | |
| D-002 | Actor model, including external payment, IdP, email, Kafka and cloud providers | A-01 §2 | PROPOSED | |
| D-003 | End-to-end journeys J1-J8 are the product acceptance scope; J9-J10 are operational acceptance scenarios | A-01 §4 | PROPOSED | |
| D-004 | Eight services: catalogue, order, inventory, payment, invoice, audit, notification, analytics | ADR-0001 | PROPOSED | |
| D-005 | No cart, pricing, search, shipping, identity or reporting service in v1 | ADR-0001 | PROPOSED | |
| D-006 | One writer per aggregate; no shared database or cross-service SQL | ADR-0002 | PROPOSED | |
| D-007 | DynamoDB for catalogue; PostgreSQL for order, inventory, payment, invoice, audit, notification, analytics | ADR-0002 | PROPOSED | |
| D-008 | Flyway per PostgreSQL service; DynamoDB table via IaC plus versioned data scripts | ADR-0002 | PROPOSED | |
| D-009 | Money as integer minor units plus ISO-4217 currency; no floating point | A-03 §1 | PROPOSED | |
| D-010 | Proposed retention periods for orders, invoices, audit, logs, traces, events | A-03 §6 | PROPOSED | |
| D-011 | Synchronous calls only for checkout steps and invoice order-reference validation; everything else is event-driven | ADR-0003 | PROPOSED | |
| D-012 | Checkout saga is orchestrated by `order-service` with explicit compensation | ADR-0003 | PROPOSED | |
| D-013 | REST/JSON, OpenAPI 3.1, RFC 9457 Problem Details, URI major versioning | A-04 §1 | PROPOSED | |
| D-014 | Cursor pagination and required `Idempotency-Key` on unsafe commands | A-04 §1 | PROPOSED | |
| D-015 | Common event envelope with eventId, eventType, aggregateId, correlationId, traceparent | ADR-0004 | PROPOSED | |
| D-016 | Event and topic naming conventions; one topic per domain major version | ADR-0004 | PROPOSED | |
| D-017 | Transactional outbox for PostgreSQL services; DynamoDB transactional outbox for catalogue | ADR-0004 | PROPOSED | |
| D-018 | JSON Schema as the v1 event schema format; Avro/Protobuf as later comparison labs | ADR-0004 | PROPOSED | |
| D-019 | Default schema compatibility `BACKWARD_TRANSITIVE`; breaking change requires a new major topic | ADR-0004 | PROPOSED | |
| D-020 | Consumers are idempotent by eventId, commit after the business effect, and use retry topics plus DLQ | ADR-0004 | PROPOSED | |
| D-021 | Full ingress profile: CDN + WAF + API Gateway HTTP API + VPC Link v2 + internal ALB | ADR-0005 | PROPOSED | |
| D-022 | Minimal ingress profile: ALB only, for a cost-constrained disposable demo, with stated fidelity loss | ADR-0005 | PROPOSED | |
| D-023 | Identity is delegated to an external OIDC provider; services are OAuth2 resource servers | ADR-0006 | PROPOSED | |
| D-024 | Keycloak is the local OIDC provider with a synthetic realm | ADR-0006 | PROPOSED | |
| D-025 | AWS managed OIDC provider (Cognito candidate) for the cloud demo | ADR-0006 | OPEN | |
| D-026 | Scope and role model with deny-by-default and service-level re-validation | ADR-0006 | PROPOSED | |
| D-027 | Object-level authorization is mandatory and tested with IDOR cases | ADR-0006 | PROPOSED | |
| D-028 | No card data in our systems; payment provider hosted UI/sandbox; no PCI compliance claim | ADR-0006 | PROPOSED | |
| D-029 | Secrets in a secret manager; no secrets in Git, logs, images or Terraform state | ADR-0006 | PROPOSED | |
| D-030 | Local Kafka in KRaft mode for development; Confluent Cloud for managed streaming labs | ADR-0007 | PROPOSED | |
| D-031 | Confluent Cloud tier, cluster type and feature set | ADR-0007 | OPEN | |
| D-032 | Proposed partition counts and retention periods per topic | ADR-0007 | PROPOSED | |
| D-033 | Invoice flow: presigned PUT → object storage → notification → queue → invoice service → validation → event | ADR-0008 | PROPOSED | |
| D-034 | Upload validation includes size, content type, magic bytes, checksum and quarantine | ADR-0008 | PROPOSED | |
| D-035 | OpenTelemetry instrumentation with OTLP export; vendor-neutral telemetry | ADR-0009 | PROPOSED | |
| D-036 | Local observability stack choice (Tempo vs Jaeger, Loki, Prometheus, Grafana) | ADR-0009 | OPEN | |
| D-037 | AWS telemetry backend path (X-Ray via OTel vs third-party OTLP) | ADR-0009 | OPEN | |
| D-038 | SLO targets in A-06 §4 | ADR-0009 | OPEN | |
| D-039 | Resilience baseline: timeouts, bounded retries with jitter, circuit breaker, bulkhead, DLQ, replay, graceful shutdown | ADR-0009 | PROPOSED | |
| D-040 | Terraform is the primary multi-cloud IaC and owns all shared environments | ADR-0010 | PROPOSED | |
| D-041 | CDK owns one fully isolated teaching lab stack with disjoint resources and event publication disabled (no Kafka in the lab) | ADR-0010 | PROPOSED | |
| D-042 | Remote state with encryption/versioning and native lockfile; one state per root/environment | ADR-0010 | PROPOSED | |
| D-043 | Environment set: local, aws-dev, aws-cdk-lab, azure-dev, gcp-dev; no production | ADR-0013 | PROPOSED | |
| D-044 | AWS is the primary implementation; Azure/GCP are later portability slices | ADR-0011 | PROPOSED | |
| D-045 | Azure and GCP service choices in A-07 §5 | ADR-0011 | OPEN | |
| D-046 | Portability rules: portable contracts, native infrastructure, adapters, separate state | ADR-0011 | PROPOSED | |
| D-047 | PQC scope: inventory, hybrid TLS lab, signature lab, agility, per-leg evidence | ADR-0012 | PROPOSED | |
| D-048 | PQC cloud capability claims are NOT_VERIFIED until official checks and tests | ADR-0012 | OPEN | |
| D-049 | Local-first profiles and lifecycle commands; core development requires no cloud | ADR-0013 | PROPOSED | |
| D-050 | Cloud demo is disposable, budgeted, time-boxed and residual-checked | ADR-0013 | OPEN | |
| D-051 | One repository, independent Gradle build per service, shared convention plugins | ADR-0014 | PROPOSED | |
| D-052 | CI platform and deployment approval model (GitHub Actions assumed) | ADR-0014 | OPEN | |
| D-053 | Payment provider sandbox selection | A-01 §7 | OPEN | |
| D-054 | Single synthetic tenant vs tenant isolation as a teaching objective | A-01 §7 | OPEN | |
| D-055 | Web SPA vs API-only client for the first slice | A-01 §7 | OPEN | |
| D-056 | Domain name, DNS ownership and certificate approach | A-07 §10 | OPEN | |
| D-057 | Analytics v1 uses PostgreSQL read models; Flink is introduced later | A-03 §2 | PROPOSED | |
| D-058 | Audit archives to object storage in v1 or later | A-03 §8 | DEFERRED | |
| D-059 | Catalogue outbox publication via DynamoDB Streams vs poller | ADR-0004 | OPEN | |
| D-060 | Malware scanner implemented in v1 vs documented extension point | A-05 §8 | OPEN | |
| D-061 | Service-to-service mTLS in v1 vs later zero-trust lab | A-05 §11 | DEFERRED | |
| D-062 | Local object-storage product that supports presigned URLs and event notifications | A-09 §11 | OPEN | |
| D-063 | Local PostgreSQL topology: one instance with separate databases vs one per service | A-09 §11 | OPEN | |
| D-064 | AWS account, region and budget ceiling | A-07 §10 | OPEN | |
| D-065 | Whether Confluent Cloud is used in the first cloud demo or deferred | A-07 §10 | OPEN | |
| D-066 | Customer contact resolution uses a seeded synthetic contact table in `notification-service`; no customer-profile service in v1 | A-03 §5 | PROPOSED | |

## 4. Decisions that must be supplied by the human owner

These are not technical preferences the agent can invent:

1. AWS account(s), region(s) and budget ceiling.
2. Payment provider sandbox and acceptable test limits.
3. Whether Azure and GCP are implemented in this run or comparison-only.
4. Domain name and DNS ownership.
5. CI platform and repository hosting.
6. Whether the first cloud demo uses the full or minimal ingress profile.
7. SLO target approval.
8. Data retention approval.
9. Tenant model approval.
10. Whether a web SPA is required.

## 5. Decisions that must be verified before they can be accepted

| Decision | Verification | Owner |
|---|---|---|
| D-018 JSON Schema tooling and Schema Registry support | Official docs + tool test | COMP-01 |
| D-021 API Gateway HTTP API + VPC Link v2 + ALB | Official docs + disposable test | COMP-01 |
| D-025 Cognito/OIDC fit for client credentials and scopes | Official docs + test | COMP-01 |
| D-030 Confluent Cloud connectivity from the selected network | Official docs + test | COMP-01 |
| D-031 Confluent tier features | Official docs | COMP-01 |
| D-037 AWS OTel/X-Ray path | Official docs + test | COMP-01 |
| D-041 CDK resource isolation | Synth/diff review | COMP-01/REPO-01 |
| D-042 S3 native state locking | Official docs + test | COMP-01 |
| D-048 PQC capabilities PQC-C1..C12 | Official docs + handshake test | COMP-01/PQC |
| D-051 Gradle build topology | Build proof | COMP-01/REPO-01 |
| D-062 Local object storage features | Feature test | COMP-01/REPO-01 |

## 6. Approval record

```text
Reviewed by:
Date:
Overall ARCH-01 verdict: ACCEPT / AMEND / REJECT
Amendments:
Rejected decisions and replacements:
Approved budget/region/account:
Next work package authorized: COMP-01 / other
```

Until this record is filled, `ARCH-01` is `IN_PROGRESS` and no downstream package may start.
