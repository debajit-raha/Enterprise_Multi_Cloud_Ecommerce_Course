# Open Decision Resolutions — Proposed for Human Approval

- Artifact: A-24
- Work package: ARCH-01
- Date: 2026-12-15
- Status: **PROPOSED — NOT APPROVED**
- Rule: these answers turn OPEN decisions into PROPOSED recommendations. No decision becomes
  `ACCEPTED` until the human owner records approval. Cloud capability claims remain
  `VERIFY-IN-COMP-01`.

## 1. Delivery strategy: local complete first, AWS account later

The first demo is a complete local application stack with real local components. No AWS account
is required until the local exit gate passes.

```text
Phase A — local complete (no cloud account)
  UI + 8 services + PostgreSQL + Kafka/Schema Registry + Keycloak + MinIO
  + Consul + Flink + ELK + Prometheus/Grafana/Tempo
  → real dataset loaded → all J1-J8 journeys tested → evidence recorded

Phase B — ask the human to set up AWS
  dedicated training account, region, budget, IAM, billing alarms, Terraform state

Phase C — AWS labs, time-boxed and destroyed one after another
  L1 edge + catalogue → L2 checkout → L3 streaming → L4 observability
  → L5 Consul → L6 full
```

Why: an AWS-first course creates cost and debugging noise before the business flow is proven.
A local-first exit gate makes cloud failures easier to attribute and keeps the first demo
achievable. It also matches the course rule that core development requires no cloud account.

## 2. Answers to the eight open questions

### 2.1 AWS account, region and budget ceiling (D-064)

- **Account:** not required now. When Phase A passes, create a **dedicated AWS training account**
  (never a production account) with MFA, no root access keys, IAM Identity Center or equivalent,
  and a separate Terraform bootstrap role.
- **Region (proposed default):** `us-east-1` for the first lab, unless your location or service
  availability requires a nearer region. Region is pinned in one variable and never hard-coded in
  modules.
- **Budget ceiling (proposed):** **USD 150 per month** for the training account, with AWS Budgets
  alerts at 50%, 80% and 100%, and a tag `expiry` on every resource. Individual labs must be
  destroyed at the end of the session.
- **Why:** `us-east-1` is the most widely documented AWS region for tutorials; a USD 150 cap is
  small enough to limit damage but high enough for short-lived labs. The ceiling is a proposal, not
  a price quote. Real prices must be checked before each lab.
- **Gate:** the agent must ask for account/region/budget approval and must not call AWS before
  that approval.

### 2.2 Real dataset and image redistribution (D-073)

- **Selected dataset:** **Open Food Facts** product snapshot.
  - Official terms: database under Open Database License (ODbL); individual contents under
    Database Contents License; images under Creative Commons Attribution-ShareAlike (CC BY-SA).
  - Source URLs (accessed 2026-12-15):
    - `https://world.openfoodfacts.org/terms-of-use`
    - `https://world.openfoodfacts.org/data`
  - **Images may be redistributed** only with attribution to Open Food Facts and the image licence,
    and share-alike obligations for adapted images. The course must show the attribution and
    licence notice on every dataset page and in exported snapshots.
- **Why:** it is real-world, publicly downloadable under an open licence, has products, barcodes,
  categories, ingredients and images, and is large enough to expose dirty data. It is grocery
  data, not fashion/electronics, so the course must say that categories are grocery-oriented.
- **Operational rules:** pin a dated snapshot with SHA-256; do not scrape the live site during
  tests; store a manifest; remove any direct personal data found; link back to the source.
- **Safety exceptions:** customer identities remain synthetic and payments use provider sandbox
  cards. Those are labelled exceptions, not fake integrations.

### 2.3 Consul, Flink, Confluent and ELK: one lab or separate labs (D-065, D-070)

- **Separate time-boxed labs.** Do not put all four in the first AWS deployment.
- Local full profile includes them for learning. In AWS, use staged labs: L3 streaming (Confluent +
  Flink), L4 observability (OTel + ELK/Tempo), L5 Consul. L6 full runs only after each stage has
  evidence.
- **Why:** a single all-component stack is hard to debug, expensive to leave running and obscures
  which component failed. Staged labs keep the bill and failure surface small.

### 2.4 ELK choice (D-071)

- **Local:** Elasticsearch + Logstash/Fluent Bit + Kibana containers, opt-in profile.
- **AWS lab:** **Elastic Cloud (managed)** for the ELK lab, provisioned with the Elastic Terraform
  provider where supported. This avoids running a second orchestration platform (EKS/ECK) just to
  teach logs.
- **Traces:** OpenTelemetry Collector → Tempo for the local lab; CloudWatch/X-Ray for the first AWS
  lab. Elastic APM is a documented alternative.
- **Amazon OpenSearch** is not ELK; it may be used only as a clearly labelled cost alternative.
- **Why:** managed Elastic Cloud keeps the first AWS lab focused on logging and Kibana; ECK adds
  Kubernetes operations that are out of scope for the first run. Cost and provider support must be
  verified in COMP-01.

### 2.5 Consul mesh: core or advanced (D-068)

- **Core:** discovery, health checks, Consul DNS, non-secret KV and intentions.
- **Advanced profiled lab:** service mesh with sidecar proxies and mTLS.
- **Why:** mesh sidecars add memory, latency and ACL bootstrap complexity. Core discovery is enough
  for the first checkout and teaches the important failure question: what happens when an instance
  is unhealthy?

### 2.6 Confluent tier and first demo (D-031, D-065)

- **First local/first minimal AWS demo:** local Kafka + Schema Registry; no Confluent Cloud bill.
- **First Confluent Cloud lab:** **Basic cluster** (development/testing). Official Confluent
  documentation states Basic supports ACLs, connectors, topic management, Stream Governance,
  Stream Catalog/Lineage and Schema Registry integration, while RBAC resource roles are not
  supported on Basic. Source (accessed 2026-12-15):
  `https://docs.confluent.io/cloud/current/clusters/cluster-types.html`
- **Standard cluster:** for a production-like lab where RBAC/private-networking features are
  required. **Enterprise/Dedicated:** only for a later Cluster Linking / private-networking lab.
- **Why:** Basic is the cheapest managed lab that still teaches topics, schemas, ACLs and
  connectors. Cluster Linking requires destination-capable cluster types and is not a first-demo
  requirement.
- **Gate:** COMP-01 must re-check tier feature support and current prices before creating anything.

### 2.7 Payment, domain, CI, SLOs and retention

- **Payment sandbox (D-053):** **Stripe test mode/sandbox** as the default, with Stripe-hosted card
  entry so card data never touches our services. Provider-issued test cards only. No PCI compliance
  claim. Alternative: Adyen test account if a learner already has one; the adapter boundary stays.
- **Domain/DNS (D-056):** **no custom domain in the first local demo.** Local uses `localhost` and
  the local reverse proxy. First AWS lab uses the generated CloudFront/ALB DNS name; Route 53 custom
  domain and ACM certificate are added only after the AWS account is approved.
- **CI (D-052):** **GitHub Actions** with required checks: format, compile, unit, component,
  contract, schema compatibility, Terraform fmt/validate/plan, policy/security scan. Deployment
  requires a manual environment approval. No CI platform bill is needed for local work.
- **SLOs (D-038):** approve the proposed targets in `OBSERVABILITY_AND_RESILIENCE.md` §4 as
  **initial objectives**, not achieved results: catalogue availability 99.5% monthly; catalogue p95
  ≤ 300 ms; checkout success ≥ 99% excluding provider declines; checkout p95 ≤ 2 s excluding
  provider time; event lag p95 ≤ 30 s; audit completeness 100% within retention; invoice processing
  p95 ≤ 60 s; notification p95 ≤ 60 s; 5xx < 0.5%; DLQ steady state 0. They must be measured before
  being claimed.
- **Retention (D-010):** approve the course-demo values in `DATA_OWNERSHIP.md` §6: products until
  archived + 30 days; orders/payments/analytics 90 days; invoices and audit 1 year; quarantine 30
  days; notifications 30 days; logs 14 days; traces 7 days; Kafka 7 days local / 30 days cloud.
  These are demo values, not legal advice.

### 2.8 CDK lab: optional or dropped

- **Restored as a later required blueprint track, not part of the first local demo.** Blueprint
  Part 10 and Prompt 07 require AWS CDK v2/CloudFormation teaching; the earlier drop conflicted
  with the blueprint.
- Terraform remains the only owner of platform resources. The CDK track owns one fully isolated
  lab stack with disjoint resources and is delivered after the local core and Terraform foundation.
- ADR-0010 is amended accordingly. No CDK resource is created in the first local demo.
- **Why:** one IaC owner per resource removes overlap risk, while retaining the required blueprint
  Part 10 teaching objective and Prompt 07.

## 3. Other open decisions resolved

| Decision | Resolution | Reason |
|---|---|---|
| D-025 AWS OIDC | Amazon Cognito user pool + scopes for AWS; Keycloak local | Native AWS OIDC, avoids building identity; verify scopes/client credentials in COMP-01 |
| D-036 Local observability | OTel Collector, Prometheus, Grafana, Tempo, ELK opt-in profiles | One signal per job; low-memory lite profile available |
| D-037 AWS telemetry | OTel Collector → CloudWatch + X-Ray first; Elastic Cloud for ELK lab | Fewest moving parts; Tempo/ELK path remains a documented alternative |
| D-045 Azure/GCP | Comparison-only in this run | Local and AWS vertical slice come first; cloud parity later |
| D-048 PQC | Keep all cloud PQC capabilities `NOT_VERIFIED`; verify PQC-C1..C12 in COMP-01 | Never claim a capability without official source and test |
| D-050 Cloud demo | Disposable, budgeted, time-boxed, after local exit | Cost and safety |
| D-054 Tenant | Single synthetic tenant in v1; `tenantId` reserved | Keeps first slice tractable; tenant isolation is a later course lab |
| D-055 Client | Minimal React + Vite + TypeScript SPA as a static client; not a business service | Complete user-facing demo without adding a ninth backend service |
| D-059 Catalogue outbox | DynamoDB Streams on the transactional outbox table; verify limits | AWS-native, no polling loop; Streams is at-least-once so consumer is idempotent |
| D-060 Malware scanner | Extension point only in v1; size, magic-byte, checksum and quarantine enforced | No hidden claim of antivirus protection |
| D-062 Local object storage | MinIO with presigned URLs and bucket notifications; verify notification target support | Real S3-compatible API locally; standard Docker image |
| D-063 Local PostgreSQL | One PostgreSQL container with eight databases and eight roles, no cross-database grants | Easier on a laptop; ownership still enforced by credentials |
| D-065 Confluent first demo | Not in first minimal demo; time-boxed Confluent Basic lab later | Local Kafka first; cloud cost deferred |
| D-041/043/072 CDK | Isolated later required CDK track; Terraform owns all platform resources | One IaC owner per resource and blueprint Part 10 coverage |

## 4. What this means for status

- OPEN decisions become PROPOSED recommendations; none becomes ACCEPTED.
- The 2 deferred items (audit archive, mTLS core timing) remain DEFERRED.
- All ADRs remain PROPOSED.
- The human approval record in `DECISION_LOG.md` §6 is still blank.

## 5. Verification obligations from these resolutions

| Item | Verification in COMP-01 / later |
|---|---|
| Open Food Facts snapshot and image licence notice | Official license pages + manifest + checksum |
| Cognito scopes/client credentials | Official docs + test |
| Stripe test mode and hosted card entry | Official docs + sandbox test |
| Confluent Basic features and price | Official docs + cost estimate |
| Elastic Cloud Terraform provider and price | Official docs + plan |
| MinIO bucket notifications to Kafka/webhook | Feature test |
| DynamoDB Streams transactional outbox limits | Official docs + test |
| Consul, Flink, ELK and OTel cloud limits | Official docs + lab evidence |
