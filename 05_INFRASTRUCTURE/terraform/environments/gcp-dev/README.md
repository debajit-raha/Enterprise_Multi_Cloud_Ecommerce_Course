# gcp-dev Terraform environment root (reference 54)

Provider-native Google Cloud portability slice for the small catalogue + order read path. This root
is **local/offline validated only** and has **not** been planned, applied or destroyed against GCP.
It owns separate state (`env/gcp-dev/terraform.tfstate` logical key over a GCS backend), a separate
VPC (`10.54.0.0/16`) and a separate resource prefix. It never shares state, networks or resources
with `aws-dev`, `azure-dev`, `gcp-dev` peers, or the isolated CDK labs.

## Candidate GCP mapping

| Capability | Candidate Google Cloud service | Terraform resources |
|---|---|---|
| Relational data | Cloud SQL for PostgreSQL | Private-IP Cloud SQL instance, IAM database auth flag, IAM admin user, `catalog`/`orders` databases |
| Object storage | Cloud Storage | Two private uniform-access buckets (`invoice-documents`, `audit-archive`), versioning, soft delete, lifecycle expiry, scoped object-admin IAM |
| Messaging | Pub/Sub | Topics `orders-outbox`, `notifications-dispatch`, `ecommerce-events`, three DLQ topics, worker/projection/audit subscriptions with dead-letter policy |
| Identity | Cloud IAM + Workload Identity Federation | Four service accounts, one deployment service account, GitHub OIDC workload identity pool/provider and scoped IAM bindings |
| Observability | Cloud Monitoring + Cloud Logging + OTel | Email notification channel, three candidate metric alerts, logging/monitoring writer bindings, monthly billing budget |

All service names are **candidates** until verified in an approved GCP project. No feature
parity, SLA, price or cross-cloud equivalence is claimed.

## Isolation and safety guardrails

- Environment allowlist: only `gcp-dev`; `production`/other names are rejected by variable validation.
- `data_class` must be `synthetic`; `monthly_budget_usd` is bounded 1-100 (default 25).
- Region allowlist: `us-central1`, `us-east1`, `us-west1`, `europe-west1`, `europe-west4`.
- VPC CIDR must be a private `10.x.0.0/16`, distinct from AWS `10.20.0.0/16`, CDK `10.52.0.0/16`
  and Azure `10.53.0.0/16`; derived ranges are `10.54.0.0/24` (private service access) and
  `10.54.1.0/24` (services subnet).
- VPC uses `auto_create_subnetworks = false` and `delete_default_routes_on_create = true`; no NAT,
  public IP or public ingress edge is provisioned. An explicit firewall denies internet ingress;
  only the services subnet may reach tagged internal workloads on PostgreSQL/TLS ports.
- Cloud Storage: public access prevention `enforced`, uniform bucket-level access, versioning,
  seven-day soft delete, lifecycle deletion after `blob_retention_days`, `force_destroy = false`.
- Cloud SQL: Enterprise edition, shared-core `db-f1-micro`/`db-g1-small`, 10-128 GB, single-zone
  lab, private IP only (`ipv4_enabled = false`), private VPC network, TLS-only SSL mode,
  `cloudsql_iam_authentication = on`, IAM admin user, 7-backup retention, PITR off,
  `deletion_protection = false` for disposable labs (explicit destroy plan + approval required).
- Pub/Sub: bounded acknowledgement deadline 10-600s, max delivery attempts 5-10, dead-letter topics
  for every subscription, retention 7 days, storage policy pins the approved region and enforces
  in-transit encryption.
- Identity: user-managed service accounts with **no static service-account keys**. GitHub OIDC
  workload identity pool/provider is restricted by `attribute_condition` on repository and
  environment; workload roles are scoped to metric/log writer, Cloud SQL client (catalog/orders),
  Pub/Sub publisher/subscriber, per-bucket object admin and deployment Viewer. No Owner/Editor.
- Labels: label-supporting resources carry `env`, `owner`, `purpose`, `expiry`, `iac-owner`,
  `data-class`, `cost-center`, `track`.
- State backend: GCS backend with isolated prefix `env/gcp-dev/terraform.tfstate`, configured from
  an untracked `backend.hcl` copied from `backend.hcl.example`. The GCS backend uses `prefix`; the
  provider may append `/default.tfstate` to the object path. Verify actual object location during
  approved state bootstrap. Never commit `.tfstate`, `.tfplan`, `terraform.tfvars` or `backend.hcl`.

## Local validation (no GCP calls)

From the workspace root, with Terraform 1.17.2:

```bash
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev fmt -check -recursive
TMP_DATA="$(mktemp -d)"
cp -R "${GCP_PROVIDER_DATA_DIR:-/tmp/gcp-provider-data}/." "$TMP_DATA/"
TF_DATA_DIR="$TMP_DATA" terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev \
  init -backend=false -input=false -lockfile=readonly
TF_DATA_DIR="$TMP_DATA" terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev validate
TF_DATA_DIR="$TMP_DATA" terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev test
rm -rf "$TMP_DATA"
```

`-backend=false` and `mock_provider "google" {}` mean no backend access, no GCP credentials and no
GCP API calls. Provider download/cache is the only possible network step on a fresh machine; set
`GCP_PROVIDER_DATA_DIR` or `TF_PLUGIN_CACHE_DIR` or prepopulate the temp provider data directory
for a fully air-gapped run. The complete local gate is
`04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/run-local-validation.sh`.

## Documented cloud-only procedure (NOT EXECUTED)

Do not run any of these commands without explicit human approval recording the GCP project ID and
number, billing account ID, region, budget, workload identity, state bucket, data classification
`synthetic`, future expiry and teardown owner, and only after reference 44/45/46/52 approval gates
are satisfied for the AWS primary track:

```bash
export GOOGLE_CLOUD_PROJECT="<approved-project-id>"
# Use approved Application Default Credentials or Workload Identity Federation; no static
# service-account key JSON is stored in Git or tfvars.

terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev init \
  -backend-config=backend.hcl -input=false
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev plan \
  -var-file=terraform.tfvars -out=gcp-dev.tfplan
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev apply gcp-dev.tfplan
# later, after typed teardown approval and extracting the exact destroy plan:
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev plan \
  -destroy -var-file=terraform.tfvars -out=gcp-destroy.tfplan
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev apply gcp-destroy.tfplan
# independent residual check for GCS objects/versions, Cloud SQL backups, Pub/Sub topics,
# service accounts/WIF, IAM bindings, monitoring policies, budget and state backend
```

Teardown order must preserve the state backend and evidence. Soft-delete/versioning windows,
Cloud SQL backups, Pub/Sub retained messages and billing lag mean zero cost must never be claimed.
This procedure is documentation only and has **NOT EXECUTED**.
