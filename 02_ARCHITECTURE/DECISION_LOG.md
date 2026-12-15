# Decision Log

- Work package: ARCH-01
- Date: 2026-12-15
- Status: **APPROVED — human approval recorded 2026-12-15**
- Rule: human approval recorded 2026-12-15. All previously PROPOSED decisions are ACCEPTED; the two DEFERRED items remain deferred.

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
| PROPOSED | 0 | No decision awaiting human verdict |
| OPEN | 0 | All previously open items resolved |
| DEFERRED | 2 | Intentionally postponed |
| ACCEPTED | 74 | Human-approved decisions |
| **Total** | **76** | D-001 … D-076 |

Counts are for the rows in section 3. They must be updated if rows are added or removed.

## 3. Decision register

| ID | Decision | Where documented | Status | Human verdict | Review verdict and reason |
|---|---|---|---|---|---|
| D-001 | Scope and non-goals: eight business capabilities, no shipping/tax/promotions/search in v1 | A-01 §1 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-002 | Actor model, including external payment, IdP, email, Kafka and cloud providers | A-01 §2 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-003 | End-to-end journeys J1-J8 are the product acceptance scope; J9-J10 are operational acceptance scenarios | A-01 §4 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-004 | Eight services: catalogue, order, inventory, payment, invoice, audit, notification, analytics | ADR-0001 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-005 | No cart, pricing, search, shipping, identity or reporting service in v1 | ADR-0001 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-006 | One writer per aggregate; no shared database or cross-service SQL | ADR-0002 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-007 | DynamoDB for catalogue; PostgreSQL for order, inventory, payment, invoice, audit, notification, analytics | ADR-0002 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-008 | Flyway per PostgreSQL service; DynamoDB table via IaC plus versioned data scripts | ADR-0002 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-009 | Money as integer minor units plus ISO-4217 currency; no floating point | A-03 §1 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-010 | Proposed retention periods for orders, invoices, audit, logs, traces, events | A-03 §6 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-011 | Synchronous calls only for checkout steps and invoice order-reference validation; everything else is event-driven | ADR-0003 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-012 | Checkout saga is orchestrated by `order-service` with explicit compensation | ADR-0003 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-013 | REST/JSON, OpenAPI 3.1, RFC 9457 Problem Details, URI major versioning | A-04 §1 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-014 | Cursor pagination and required `Idempotency-Key` on unsafe commands | A-04 §1 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-015 | Common event envelope with eventId, eventType, aggregateId, correlationId, traceparent | ADR-0004 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-016 | Event and topic naming conventions; one topic per domain major version | ADR-0004 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-017 | Transactional outbox for PostgreSQL services; DynamoDB transactional outbox for catalogue | ADR-0004 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-018 | JSON Schema as the v1 event schema format; Avro/Protobuf as later comparison labs | ADR-0004 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-019 | Default schema compatibility `BACKWARD_TRANSITIVE`; breaking change requires a new major topic | ADR-0004 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-020 | Consumers are idempotent by eventId, commit after the business effect, and use retry topics plus DLQ | ADR-0004 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-021 | Full ingress profile: CDN + WAF + API Gateway HTTP API + VPC Link v2 + internal ALB | ADR-0005 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-022 | Minimal ingress profile: ALB only, for a cost-constrained disposable demo, with stated fidelity loss | ADR-0005 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-023 | Identity is delegated to an external OIDC provider; services are OAuth2 resource servers | ADR-0006 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-024 | Keycloak is the local OIDC provider with a synthetic realm | ADR-0006 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-025 | AWS managed OIDC provider is Amazon Cognito (user pool, scopes, client credentials) for AWS; Keycloak remains local. Verify in COMP-01 | ADR-0006 | ACCEPTED | ACCEPT | AMEND — Select Cognito for AWS; verify scopes and client credentials in COMP-01. |
| D-026 | Scope and role model with deny-by-default and service-level re-validation | ADR-0006 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-027 | Object-level authorization is mandatory and tested with IDOR cases | ADR-0006 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-028 | No card data in our systems; payment provider hosted UI/sandbox; no PCI compliance claim | ADR-0006 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-029 | Secrets in a secret manager; no secrets in Git, logs, images or Terraform state | ADR-0006 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-030 | Local Kafka in KRaft mode for development; Confluent Cloud for managed streaming labs | ADR-0007 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-031 | Confluent Cloud Basic cluster for the first managed lab; Standard for production-like labs; Enterprise/Dedicated only for later Cluster Linking/private networking. Verify features and price in COMP-01 | ADR-0007 | ACCEPTED | ACCEPT | AMEND — Select Basic for the first managed lab; Standard later; Cluster Linking labs are later. |
| D-032 | Proposed partition counts and retention periods per topic | ADR-0007 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-033 | Invoice flow: presigned PUT → object storage → notification → queue → invoice service → validation → event | ADR-0008 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-034 | Upload validation includes size, content type, magic bytes, checksum and quarantine | ADR-0008 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-035 | OpenTelemetry instrumentation with OTLP export; vendor-neutral telemetry | ADR-0009 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-036 | Local observability stack: OTel Collector, Prometheus, Grafana, Tempo and ELK via opt-in profiles; observability-lite profile omits ELK | ADR-0009, ADR-0018 | ACCEPTED | ACCEPT | AMEND — Select local profile stack including ELK; keep lite profile for low-memory machines. |
| D-037 | AWS telemetry path: OTel Collector to CloudWatch + X-Ray for the first AWS lab; Elastic Cloud for the ELK lab; OpenSearch only if labelled as not ELK | ADR-0009, ADR-0018 | ACCEPTED | ACCEPT | AMEND — Select CloudWatch/X-Ray first and Elastic Cloud for ELK; label OpenSearch alternative. |
| D-038 | Approve the proposed SLO targets in A-06 §4 as initial objectives; they must be measured before being claimed achieved | ADR-0009 | ACCEPTED | ACCEPT | ACCEPT — Adopt the proposed targets as initial objectives; no target is claimed achieved before measurement. |
| D-039 | Resilience baseline: timeouts, bounded retries with jitter, circuit breaker, bulkhead, DLQ, replay, graceful shutdown | ADR-0009 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-040 | Terraform is the primary multi-cloud IaC and owns all shared environments | ADR-0010 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-041 | Terraform owns all platform resources; CDK owns one fully isolated teaching lab as a later required blueprint track (Part 10 / Prompt 07), with no overlap | ADR-0010 | ACCEPTED | ACCEPT | AMEND — Restore isolated CDK track per blueprint Part 10 and Prompt 07; it is later than the first local demo and never shares Terraform resources. |
| D-042 | Remote state with encryption/versioning and native lockfile; one state per root/environment | ADR-0010 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-043 | Environments: local and aws-dev first; aws-cdk-lab isolated later blueprint track; azure-dev/gcp-dev comparison-only; no production | ADR-0013 | ACCEPTED | ACCEPT | AMEND — Keep aws-cdk-lab as isolated later track; Azure/GCP comparison-only; no production. |
| D-044 | AWS is the primary implementation; Azure/GCP are later portability slices | ADR-0011 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-045 | Azure and GCP are comparison-only in this run; implementation slices follow after the local and AWS vertical slice | ADR-0011 | ACCEPTED | ACCEPT | AMEND — Comparison-only for Azure/GCP in this run; implement after local and AWS slice. |
| D-046 | Portability rules: portable contracts, native infrastructure, adapters, separate state | ADR-0011 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-047 | PQC scope: inventory, hybrid TLS lab, signature lab, agility, per-leg evidence | ADR-0012 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-048 | PQC cloud capabilities remain NOT_VERIFIED until official-source checks and tests; retain the PQC-C1..C12 verification gate | ADR-0012 | ACCEPTED | ACCEPT | ACCEPT — Keep all PQC cloud claims unverified and gate on COMP-01 evidence. |
| D-049 | Local-first profiles and lifecycle commands; core development requires no cloud | ADR-0013 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-050 | Cloud demo is disposable, budgeted, time-boxed and residual-checked, and starts only after the local exit gate passes | ADR-0013 | ACCEPTED | ACCEPT | AMEND — Start cloud only after the local complete demo exit gate. |
| D-051 | One repository, independent Gradle build per service, shared convention plugins | ADR-0014 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-052 | CI platform is GitHub Actions with required quality/security/plan checks and manual environment approval | ADR-0014 | ACCEPTED | ACCEPT | AMEND — Select GitHub Actions with manual environment approval. |
| D-053 | Payment provider sandbox is Stripe test mode with hosted card entry and provider-issued test cards; adapter boundary allows another provider | A-01 §7 | ACCEPTED | ACCEPT | AMEND — Select Stripe test mode with hosted card entry. |
| D-054 | Single synthetic tenant in v1; tenantId is reserved in data models; tenant isolation is a later lab | A-01 §7 | ACCEPTED | ACCEPT | AMEND — Single synthetic tenant in v1; reserve tenantId. |
| D-055 | First client is a minimal React + Vite + TypeScript SPA served as static files; the API remains the source of truth and the SPA is not a ninth backend service | A-01 §7 | ACCEPTED | ACCEPT | AMEND — Select minimal React + Vite + TypeScript SPA as static client. |
| D-056 | No custom domain in the first local demo; first AWS lab uses the generated CloudFront/ALB DNS name; Route 53 custom domain and certificate are added after AWS account approval | A-07 §10 | ACCEPTED | ACCEPT | AMEND — No custom domain initially; use generated AWS DNS; add Route 53 later. |
| D-057 | Analytics read models are written by Flink jobs and analytics-service is read-only; a temporary plain consumer is allowed only if clearly labelled | A-03 §2 | ACCEPTED | ACCEPT | AMEND — Align with D-069: Flink writes projections, analytics-service reads. |
| D-058 | Audit archives to object storage in v1 or later | A-03 §8 | DEFERRED | DEFER | DEFER — Explicitly postponed by the original proposal; revisit after the first vertical slice. |
| D-059 | Catalogue outbox publication uses DynamoDB Streams on the transactional outbox table; consumer is idempotent because Streams is at-least-once | ADR-0004 | ACCEPTED | ACCEPT | AMEND — Select DynamoDB Streams with idempotent consumer. |
| D-060 | Malware scanner is a documented extension point in v1; size, magic-byte, checksum and quarantine validation are enforced; no antivirus claim | A-05 §8 | ACCEPTED | ACCEPT | AMEND — Scanner is an extension point; enforce content validation and quarantine. |
| D-061 | Service-to-service mTLS in v1 vs later zero-trust lab | A-05 §11 | DEFERRED | DEFER | DEFER — Explicitly postponed by the original proposal; revisit after the first vertical slice. |
| D-062 | Local object storage is MinIO with presigned URLs and bucket notifications; verify notification target support in COMP-01 | A-09 §11 | ACCEPTED | ACCEPT | AMEND — Select MinIO and verify bucket notification support. |
| D-063 | Local PostgreSQL is one container with eight databases and eight roles; no cross-database grants; separate instances remain the AWS target | A-09 §11 | ACCEPTED | ACCEPT | AMEND — One local PostgreSQL container with separate databases and roles. |
| D-064 | AWS account setup is deferred until the local complete demo passes. Proposed defaults when starting: dedicated training account, us-east-1 (or approved nearer region), USD 150/month budget with 50/80/100% alerts and expiry tags | A-07 §10 | ACCEPTED | ACCEPT | AMEND — Defer AWS account setup until local exit; proposed dedicated account, us-east-1, USD 150/month cap and alerts. |
| D-065 | Confluent Cloud is not in the first minimal demo; it is a separate time-boxed Basic-cluster streaming lab after local Kafka and the core local application pass | A-07 §10 | ACCEPTED | ACCEPT | AMEND — Confluent not in first minimal demo; separate time-boxed Basic lab. |
| D-066 | Customer contact resolution uses a seeded synthetic contact table in `notification-service`; no customer-profile service in v1 | A-03 §5 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-067 | Consul provides health-aware discovery, non-secret KV config and intentions; ALB remains north-south ingress | ADR-0015 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-068 | Consul service mesh with sidecars/mTLS is an optional advanced profile, not a first-slice dependency | ADR-0015 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-069 | Flink jobs write analytics read models; `analytics-service` is read-only and does not consume Kafka in the Flink profile | ADR-0016 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-070 | Confluent Cloud is the managed Kafka/Schema Registry/connector track; local Kafka remains the default | ADR-0017 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-071 | ELK (Elasticsearch + Logstash/Fluent Bit + Kibana) is the log stack; OpenTelemetry traces go to Tempo/Jaeger or X-Ray | ADR-0018 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-072 | Terraform owns every platform cloud resource including Consul, Flink, Confluent, ELK and HashiCorp labs; CDK lab is separate and isolated | ADR-0010, ADR-0015, A-27 | ACCEPTED | ACCEPT | AMEND — Terraform owns all platform resources; CDK isolated track has disjoint resources. |
| D-073 | Integration/E2E/performance/cloud tests use real services and the Open Food Facts dataset (ODbL; images CC BY-SA with attribution and share-alike); only synthetic identities and provider sandbox payments are labelled safety exceptions | ADR-0019 | ACCEPTED | ACCEPT | AMEND — Select Open Food Facts; record ODbL and CC BY-SA obligations; keep safety exceptions labelled. |
| D-074 | Every diagram answers one question, uses numbered flows, high contrast and a companion reading guide | ADR-0020 | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |
| D-075 | Course lessons use the design-decision story template with options, trade-offs, diagram walkthrough, real-data demo and evidence | A-20, `08_COURSE_CONTENT/PART_TEMPLATE/` | ACCEPTED | ACCEPT | ACCEPT — Recommend as written; verification obligations remain in section 5. |

| D-076 | HashiCorp ecosystem: Vault secrets, Packer AMIs, Consul discovery, Boundary advanced access, Nomad comparison-only; all staged and Terraform-owned | ADR-0021, A-27 | ACCEPTED | ACCEPT | ACCEPT — Aligns with blueprint Part 09 without putting every tool in the first local demo. |

## 4. Decisions that must be supplied by the human owner

These were the human-owned questions. They now have proposed resolutions in
`OPEN_DECISIONS_RESOLUTION.md`; they remain PROPOSED until the human owner records ACCEPT / AMEND
/ REJECT / DEFER. The delivery decision is local-complete first, with the AWS account setup
requested only after the local exit gate passes.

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
11. Exact AWS component staging: which of Consul, Flink, Confluent and ELK are in the first demo.
12. Which real dataset is licensed for the course and whether images may be redistributed.
13. Whether ELK is Elastic Cloud, ECK on EKS, or a labelled OpenSearch alternative.
14. Whether Consul mesh is in the core lab or an advanced lab.

## 5. Decisions that must be verified before they can be accepted

| Decision | Verification | Owner |
|---|---|---|
| D-018 JSON Schema tooling and Schema Registry support | Official docs + tool test | COMP-01 |
| D-021 API Gateway HTTP API + VPC Link v2 + ALB | Official docs + disposable test | COMP-01 |
| D-025 Cognito/OIDC fit for client credentials and scopes | Official docs + test | COMP-01 |
| D-030 Confluent Cloud connectivity from the selected network | Official docs + test | COMP-01 |
| D-031 Confluent tier features | Official docs | COMP-01 |
| D-037 AWS OTel/X-Ray path | Official docs + test | COMP-01 |
| D-042 S3 native state locking | Official docs + test | COMP-01 |
| D-048 PQC capabilities PQC-C1..C12 | Official docs + handshake test | COMP-01/PQC |
| D-051 Gradle build topology | Build proof | COMP-01/REPO-01 |
| D-053 Stripe test-mode sandbox | Official docs + sandbox test | COMP-01 |
| D-055 React/Vite SPA scaffold | Build proof in REPO-01 | REPO-01 |
| D-059 DynamoDB Streams transactional outbox limits | Official docs + test | COMP-01 |
| D-062 MinIO presigned URLs and bucket notifications | Feature test | COMP-01/REPO-01 |
| D-064 AWS account/region/budget once account setup starts | Human approval + budget alarm proof | COMP-01 |
| D-067 Consul integration on ECS/EC2, DNS, ACLs and KV | Official docs + disposable test | COMP-01 |
| D-068 Consul mesh mTLS support | Official docs + lab | COMP-01 |
| D-069 Managed Flink service, Terraform resource, checkpoint/connector support | Official docs + test | COMP-01 |
| D-070 Confluent tiers, connectors, telemetry, Schema Registry and network path | Official docs + test | COMP-01 |
| D-071 ELK deployment/licensing and trace backend (X-Ray/Tempo) | Official docs + test | COMP-01 |
| D-072 Terraform provider coverage for Consul/Confluent/Elastic/Flink | Plan + provider docs | COMP-01 |

## 6. Approval record

```text
Reviewed by: Human owner (explicit user instruction: "approved all architecture decisions now start")
Date: 2026-12-15
Overall ARCH-01 verdict: ACCEPT
Amendments: Revision 4 blueprint-alignment amendments stand as recorded (CDK isolated later track; HashiCorp ecosystem; local-first; Open Food Facts; staged labs; ELK Elastic Cloud; Consul mesh advanced; Confluent Basic first; Stripe sandbox; no custom domain; GitHub Actions; SLOs/retention proposals; Terraform owns platform)
Rejected decisions and replacements: None (D-058 and D-061 remain intentionally DEFERRED)
Approved budget/region/account: Local-first Phase A approved; AWS account/region/budget approval deferred until local exit gate
Next work package authorized: COMP-01 (Prompt 02 — Compatibility research and proof)
```

ARCH-01 human approval is complete. COMP-01 is authorized. No cloud deployment is authorized.

## 7. Review verdict summary (agent recommendation, 2026-12-15)

- Decisions reviewed: **76**
- Status counts: PROPOSED **0**, OPEN **0**, DEFERRED **2**, ACCEPTED **74**
- Review recommendations: ACCEPT **52**, AMEND **22**, REJECT **0**, DEFER **2**

Human approval recorded 2026-12-15: all previously PROPOSED decisions are now `ACCEPTED`; the two
DEFERRED items remain deferred. The human verdict column records the approval; the review column
preserves the earlier agent recommendation and reason.

