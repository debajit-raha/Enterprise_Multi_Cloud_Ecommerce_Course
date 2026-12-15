# Real Data and Test Strategy

- Artifact: A-20
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADR: ADR-0019
- Rule: no test result in this document has been produced. Every command below is a design contract
  to be implemented and executed in later work packages.

## 1. The promise and the limit

The course must use **real services, real commands and a real, licensed dataset**. It must not use a
fake service, a recorded cloud response or hand-written "conceptual" business data and then call it
deployment evidence.

There are two unavoidable safety exceptions:

1. **Identity data.** Customer names, emails and phone numbers are synthetic. Using real people's
   data in a course is a privacy and legal risk.
2. **Payment data.** The payment provider's sandbox and provider-issued test cards are used. Real
   card numbers must never appear in the course, logs, fixtures or screenshots.

These exceptions are labelled `SYNTHETIC_IDENTITY` and `SANDBOX_PAYMENT`. They are not an excuse to
fake the integration: the payment API call, webhook, decline path and refund are real sandbox
operations.

## 2. What "real" means at each test level

| Level | Runs against | Allowed test doubles | Can it be cited as deployment evidence? |
|---|---|---|---|
| `UNIT` | Pure functions and classes in memory | Yes, clearly labelled | **No** |
| `COMPONENT` | Real PostgreSQL/Kafka/Consul/Elasticsearch via containers | No fake service | Only for the component, not the cloud |
| `INTEGRATION` | Real local services and real adapters | No fake service | Only for local integration |
| `CONTRACT` | Real OpenAPI/schema artefacts, provider and consumer | No hand-written response | Contract evidence only |
| `E2E` | Full local stack with real dataset and sandbox payment | No fake service | Local E2E evidence |
| `CLOUD_SMOKE` | Real AWS services in a disposable account | No fake service or recorded response | Yes, for that run |
| `PERFORMANCE` | Real stack at the measured size | No fake service | Yes, with load profile |
| `FAILURE` | Real stack with real fault injection | No fake service | Yes, with fault description |
| `SECURITY` | Real configuration and real scanners | No | Yes, for the scope scanned |

A unit test with a mocked payment provider proves that a function handles a string. It does not
prove that checkout works. The evidence index must say so.

## 3. Dataset policy

**Addendum v1.1 alignment:** no production customer data is used. The public licensed Open Food Facts product catalogue is real product data; customer identities, orders and payment credentials remain deterministic synthetic/sandbox data. The snapshot and checksum are pinned.

### 3.1 Required properties

- Real-world origin, not invented rows.
- A licence that permits course use, including redistribution of a small snapshot where needed.
- A stable source URL and retrieval date.
- No direct personal data, or a documented minimisation step.
- Enough volume and messiness to expose duplicates, missing categories, long names and price
  rounding.
- At least one image per product for the catalogue and invoice labs, with licence metadata.
- A small deterministic subset for CI and a larger snapshot for performance.

### 3.2 Selected dataset and alternatives considered

**Selected: Open Food Facts.** Official terms checked 2026-12-15:
`https://world.openfoodfacts.org/terms-of-use` and `https://world.openfoodfacts.org/data`.
The database is under the Open Database License (ODbL); individual contents are under the Database
Contents License; images are under Creative Commons Attribution-ShareAlike (CC BY-SA). Attribution
to Open Food Facts and the image licence must be displayed, and adapted images must follow
share-alike. This is grocery product data, not fashion/electronics; the course must state that.

**Why selected:** real products, barcodes, categories, ingredients and images under an open
licence; large enough to expose messy data; reproducible dated snapshot.

**Other candidates not selected for the first run (kept for comparison):**

| Candidate | Useful for | Main risk to verify |
|---|---|---|
| Amazon Berkeley Objects (ABO) | Real product metadata and images | Research licence terms; image usage; size |
| UCI Online Retail II | Real transactions, returns, quantities, countries | Customer identifiers and dates; licence; age of data |
| Instacart Market Basket dataset | Real grocery baskets and reorder behaviour | Licence; user pseudonymity; no product images |
| A licensed merchant product feed | Current products, prices and images | Commercial terms; credentials; refresh cadence |
| Public government open-data catalogues | Stable, well-documented licences | Category mismatch; limited images |

**Why not just use Faker?** Faker is useful for synthetic identities and edge-case strings. It is
not a real product catalogue and cannot expose real category skew, long descriptions, missing
images or price distributions.

### 3.3 Dataset manifest

Every snapshot has a manifest committed with the seed scripts:

```yaml
dataset:
  name: <official name>
  source_url: <official URL>
  retrieved_at: <ISO-8601 date>
  version: <release or snapshot id>
  licence: <official licence name and URL>
  attribution: <required text>
  checksum_sha256: <hash of the exact archive>
  rows: <count>
  transformations:
    - removed_direct_identifiers
    - normalised_currency
    - deduplicated_products
  pii_review:
    reviewer: <role>
    result: <PASS / MINIMISED / REJECTED>
```

Rules:

1. The seed command refuses to run if the checksum does not match.
2. The dataset is stored in a restricted bucket or local cache, not committed if large.
3. A small fixture may be committed only if the licence allows it and it contains no PII.
4. Refresh is deliberate, versioned and recorded. "Updated" means a new manifest, not an
   unrecorded download.
5. If a licence or PII issue is found, the dataset is removed and the affected evidence is marked
   invalid.

## 4. How the data is used

```text
Licensed product snapshot
  → validate manifest and checksum
  → remove/hash direct identifiers
  → load catalogue products and images
  → create synthetic shopper identities
  → run real checkout through the API with sandbox payment
  → generate real orders, reservations, payments, invoices and events
  → project analytics with Flink
  → capture traces, logs, metrics and evidence
```

Business rows are created by the real application flow, not by direct `INSERT` statements, except
for explicitly labelled data/migration tests. This keeps the event flow and outbox honest.

## 5. Test suites

### 5.1 Unit

- Pure domain rules, money arithmetic, state transitions, validation.
- Test doubles allowed only here.
- Coverage target is a review aid, not a quality claim.

### 5.2 Component and integration

- Testcontainers for PostgreSQL, Kafka, Consul, Elasticsearch and object storage where supported.
- Flyway migrations run against a real database.
- Outbox publisher and consumer dedupe tested with real transactions.
- Consul health and discovery tested with a real agent.
- Flink job tested with a real local cluster for windowing and restore.
- ELK pipeline tested with a real Elasticsearch container and a redaction test.

### 5.3 Contract

- OpenAPI validation for every endpoint.
- Event schema compatibility against Schema Registry.
- Consumer-driven contract tests for order → inventory and order → payment.
- A deliberately breaking schema change must fail CI.

### 5.4 End-to-end

Journeys J1-J8 from `SYSTEM_CONTEXT_AND_JOURNEYS.md`:

- browse real catalogue and search/filter;
- add to cart and checkout;
- payment decline and compensation;
- invoice upload, validation and download;
- duplicate request and duplicate event;
- audit record appears;
- notification is captured by a local sink or sandbox provider;
- analytics projection updates.

### 5.5 Performance

- Load profile with real dataset and real services.
- Measure p50/p95/p99, throughput, error rate, consumer lag and database connections.
- Record the machine/instance size; a laptop result is not a cloud result.
- Do not claim an SLO until measured.

### 5.6 Failure and chaos

- Kill a service task.
- Stop a Kafka broker or block the network.
- Make payment time out after the provider may have charged.
- Duplicate a storage event.
- Fill a queue and force backpressure.
- Expire a credential.
- Restore a database and replay a consumer.
- Each test records the fault, expected behaviour, actual behaviour and recovery time.

### 5.7 Security

- Dependency and image scan.
- Secret scan.
- AuthZ negative tests: wrong scope, wrong tenant, expired token.
- Presigned URL expiry and object-key isolation.
- Log/span redaction test.
- Terraform policy scan and public-resource check.

## 6. AWS deployment test matrix

The full target is intentionally staged. A single all-components deployment is expensive and hard
to debug; the course uses time-boxed labs.

| Lab | Real AWS services | What it proves | Cost control |
|---|---|---|---|
| L1 Edge + catalogue | Route 53, CloudFront, WAF, API Gateway, ALB, ECS, DynamoDB, ECR | Ingress, IAM, private routing, catalogue read/write | Small tasks, one AZ where acceptable, destroy after |
| L2 Checkout | L1 + RDS PostgreSQL, inventory, payment sandbox | Transaction, saga, compensation, outbox | Short run, small DB |
| L3 Streaming | Confluent Cloud, Flink, S3 | Managed Kafka, schema, connectors, projections | Small cluster, short retention, expiry tag |
| L4 Observability | OTel Collector, CloudWatch/X-Ray or Tempo, ELK | Trace/log/metric correlation, alerts | Sampling, capped retention |
| L5 Consul | Consul servers on ECS/EC2 | Discovery, intentions, optional mTLS | Small tasks, snapshot then destroy |
| L6 Full | All of the above | End-to-end platform | Explicit budget approval, time-box, owner |

For every lab:

1. Confirm account, region, budget, expiry and owner.
2. `terraform plan` reviewed and saved.
3. Apply.
4. Load the pinned dataset.
5. Run the named tests.
6. Capture evidence with commit, dataset checksum, environment and command.
7. Destroy.
8. Run residual check and record exceptions.

No lab may claim "production-like" without a written sizing and cost statement.

## 7. Evidence format

Every evidence row in `07_TEST_EVIDENCE/EVIDENCE_INDEX.md` must include:

```text
Evidence ID:
Work package:
Commit:
Dataset name/version/checksum:
Environment (local / aws-dev / lab name):
Command:
Start/end time:
Result: PASS / FAIL / PARTIAL / NOT_TESTED
Artefact path:
Known limitation:
```

Screenshots alone are weak evidence. Prefer command output, machine-readable test reports, trace IDs
and dataset manifests. Redact account IDs, ARNs, tokens and personal data.

## 8. What must never be claimed

- "Tested on AWS" when only Terraform planned.
- "Real data" when the rows came from Faker.
- "End-to-end" when a service was mocked.
- "Exactly once" without a failure test.
- "SLO met" without a measured window.
- "Zero cost after destroy" without a residual check.
- "Secure" because a scanner returned no findings.

## 9. Open decisions — resolved proposals

1. Dataset is Open Food Facts (ODbL database; images CC BY-SA with attribution and share-alike).
2. Images may be redistributed with the required attribution and share-alike notice.
3. Real product data plus real orders created through the API is sufficient; no real customer
   transactions are needed.
4. AWS account setup is deferred until local exit; proposed region `us-east-1` and USD 150/month
   budget cap with alerts.
5. Confluent, Flink and ELK run in separate time-boxed labs; local full profile includes them.
6. Dataset review and PII scan are owned by the test/data owner; the human approves the manifest.
7. Evidence/screenshot retention follows the course privacy review; keep evidence until release
   sign-off, redact account IDs, ARNs and personal data.

These remain PROPOSED until human approval.
