# GCP Portability Slice — Adapters and Contract Tests (Reference 54)

Provider-neutral ports plus candidate Google Cloud provider-native adapters for object storage,
brokered messaging, workload identity and observability. The companion Terraform root lives at
`05_INFRASTRUCTURE/terraform/environments/gcp-dev/`.

**Status:** implemented and validated **locally/offline only** on 2026-12-18.
Every provider transport in this package is an injected local fake or a fail-closed guard; the
default HTTP and Pub/Sub transports raise `CloudExecutionBlocked`. **No GCP credentials, ADC file,
project, billing account, `gcloud` CLI or cloud API call was used; all cloud actions are
`NOT EXECUTED`.** No feature parity, cross-cloud equivalence, SLA or zero-cost claim is made.

## Candidate service mapping

Service names are **candidates** until verified in an explicitly approved GCP project. The fixture
`fixtures/gcp_portability_contract.json` is the machine-readable mapping and records
non-equivalences and cloud-only procedures.

| Capability | AWS reference | GCP candidate | Adapter / contract |
|---|---|---|---|
| Object storage | S3 buckets (primary) | Cloud Storage, uniform bucket-level access, public access prevention enforced, versioning, private service access | `GcsObjectStorageAdapter` using a candidate GCS XML-style wire contract through an injected transport, SHA-256 metadata on read-back, keys bounded to relative paths |
| Messaging | SQS + SNS (optional comparison); Confluent/Kafka primary streaming | Pub/Sub topics/subscriptions, bounded ack deadline, dead-letter topics, regional message storage policy | `GcpPubSubAdapter` with topic/subscription allowlists, pull leases, explicit ack/modack/dead-letter settlement, ack-deadline expiry and delivery-count guards |
| Identity | IAM roles + GitHub OIDC federation | Cloud IAM service accounts + Workload Identity Federation with GitHub OIDC + metadata-server tokens | `GcpMetadataTokenProvider` using the fixed `metadata.google.internal` token endpoint with `Metadata-Flavor: Google`, cached bearer tokens with refresh skew, token excluded from `repr` |
| Observability | CloudWatch + X-Ray + OTel Collector | Cloud Monitoring + Cloud Logging + OTel export candidate | `CloudMonitoringObservabilityAdapter` producing sanitized, bounded telemetry envelopes to an injected sink; redacts sensitive keys and token/email patterns |
| Relational | RDS/Aurora PostgreSQL | Cloud SQL for PostgreSQL, private IP, private service access, IAM database authentication | SQL/JDBC contract unchanged; no GCP SQL driver adapter is added; Terraform maps `catalog` and `orders` databases |

## Documented non-equivalences

- **Storage:** S3 bucket policies, Object Lock, presigned URL semantics, event notifications and
  storage classes are not GCS IAM conditions, bucket lock/retention, signed URLs, Pub/Sub
  notifications or storage classes. GCS XML-style wire details remain candidate until verified
  against an approved GCP project. Lifecycle deletion and soft delete are not instant billing cleanup.
- **Messaging:** SQS visibility timeout/long polling is not a Pub/Sub ack deadline or pull
  streaming. Pub/Sub subscriptions/filters and DLQ topics are not identical to SNS filter policies,
  EventBridge rules or Service Bus subscriptions. Settlement is not Kafka offset commit/compaction
  or exactly-once semantics. Real Pub/Sub pull-streaming transport is not bundled.
- **Identity:** IAM trust/role sessions are not Cloud IAM service accounts, Workload Identity
  Federation attribute mappings, attribute conditions or metadata-server tokens. Role names and
  principalSet semantics must be verified in an approved project. The Cloud SQL IAM admin user is
  separate from workload service accounts. Application OAuth/OIDC/BFF contracts remain unchanged.
- **Observability:** CloudWatch Logs Insights is not Cloud Logging query language or Cloud
  Monitoring MQL/PromQL; metric namespaces/labels/alerts differ; X-Ray segments are not Cloud Trace
  spans. Cloud Monitoring public API ingestion/query and OTel export configuration remain
  cloud-only. No Grafana/Tempo/ELK replacement or alert-rule compatibility is claimed.
- **Relational:** RDS parameter groups, Aurora storage/failover, IAM database auth and
  Performance Insights are not Cloud SQL flags, Enterprise single-zone topology, IAM database
  authentication and Query Insights. No cross-cloud replication or data migration exists;
  synthetic data only.
- **State isolation (ADR-0011):** GCP uses the independent GCS state key/prefix
  `env/gcp-dev/terraform.tfstate` and VPC `10.54.0.0/16`; it never shares state, VPCs or labels with
  `aws-dev` (`env/aws-dev/terraform.tfstate`, `10.20.0.0/16`), `azure-dev`
  (`env/azure-dev/terraform.tfstate`, `10.53.0.0/16`) or the isolated CDK lab (`10.52.0.0/16`).
  GCS backend uses `prefix`; the provider may append `/default.tfstate` to the object path and this
  must be verified during approved state bootstrap.

## Local contract tests (no GCP SDK or credentials)

Requires Python 3.12.12 with standard library only. All transports are deterministic in-memory
fakes; no live client is bundled.

```bash
cd 04_APPLICATION/ecommerce-platform/platform/gcp-portability
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
./scripts/run-local-validation.sh
```

`tests/test_gcp_portability.py` covers:

- Metadata-server token request (`Metadata-Flavor: Google`, fixed host/path, default vs named
  service account, allowlisted OAuth scopes), cache and refresh skew, `repr` token redaction,
  error payloads and fail-closed default transport.
- GCS put/get/delete round-trip with bearer authorization, SHA-256 integrity mismatch detection,
  unsafe key rejection, content-type/metadata validation, non-bearer token rejection and
  fail-closed default transport.
- Pub/Sub topic/subscription allowlists, body/property bounds, publish/pull/ack, modack
  redelivery, ack-deadline expiry (HTTP 410), duplicate settlement rejection, delivery-count
  overflow, dead-letter reason/description and fail-closed default transport.
- Observability envelope mapping, attribute/cardinality limits, sensitive key and
  email/bearer/JWT redaction and invalid event rejection.
- Fixture honesty (cloud `NOT EXECUTED`, no parity/equivalence/zero-cost claim,
  non-equivalence coverage) and Terraform root static guardrails/state hygiene.

The runner performs Python syntax checks, project secret/marker/suppression scanning, Python tests,
offline `terraform fmt`/`init -backend=false`/`validate`/`test` with `mock_provider "google" {}`,
existing Terraform structure and secret-scan gates, and exact documentation/map validation.
`init` never configures a backend and no plan/apply/destroy is run. A pre-populated provider data
directory can be supplied with `GCP_PROVIDER_DATA_DIR` for a fully air-gapped run; otherwise
Terraform may download the pinned provider `hashicorp/google 8.2.0` into a temporary data
directory, which is still not a GCP call.

## Cloud-only procedure (documented only, NOT EXECUTED)

> **STOP:** no GCP command may run without explicit recorded human approval for the GCP project ID
> and number, billing account ID, region from the allowlist, monthly budget and notifications,
> workload identity and GitHub OIDC repository/environment restriction, state bucket, data
> classification `synthetic`, future expiry/teardown owner, and relevant AWS primary-track gates.
> Do not put service-account key JSON, credentials, `.tfstate`, `.tfplan`, `terraform.tfvars` or
> `backend.hcl` in Git.

| Step | Cloud-only action | Status |
|---|---|---|
| 1 | Record approval for project ID/number, billing account, region, budget, identity, expiry and teardown owner. | **NOT EXECUTED** |
| 2 | Separately bootstrap/verify an approved GCS state bucket, permissions, versioning/locking controls and the `env/gcp-dev/terraform.tfstate` prefix. | **NOT EXECUTED** |
| 3 | Copy `backend.hcl.example` to ignored `backend.hcl` and `terraform.tfvars.example` to ignored `terraform.tfvars`; replace example values with approved values. | **NOT EXECUTED** |
| 4 | Run `terraform init -backend-config=backend.hcl`, review `terraform plan -out=gcp-dev.tfplan`, estimate cost and obtain typed approval before `terraform apply`. | **NOT EXECUTED** |
| 5 | From an approved private GCP workload, smoke-test metadata token acquisition, GCS round-trip, Pub/Sub pull/ack and sanitized telemetry export using synthetic data only. | **NOT EXECUTED** |
| 6 | Produce a destroy plan, require typed teardown approval, apply only that reviewed plan, preserve state/evidence and run an independent residual check; soft-delete/versioning, Cloud SQL backups and billing lag mean zero cost must never be claimed. | **NOT EXECUTED** |

Signed-in/approved cloud commands are documented in
`05_INFRASTRUCTURE/terraform/environments/gcp-dev/README.md` and in the fixture's
`cloud_only_procedures` list, and are intentionally **not executed** by local validation.
