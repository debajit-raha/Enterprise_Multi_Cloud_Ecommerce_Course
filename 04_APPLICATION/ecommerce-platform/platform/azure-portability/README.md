# Azure Portability Slice — Adapters and Contract Tests (Reference 53)

Provider-neutral ports plus candidate Azure provider-native adapters for object
storage, brokered messaging, workload identity and observability. The companion
Terraform root lives at `05_INFRASTRUCTURE/terraform/environments/azure-dev/`.

**Status:** implemented and validated **locally/offline only** on 2026-12-18.
Every provider transport in this package is an injected local fake or a
fail-closed guard; the default HTTP and Service Bus transports raise
`CloudExecutionBlocked`. **No Azure credentials, subscription, tenant, CLI or
cloud API call was used; all cloud actions are NOT EXECUTED.** No feature
parity, cross-cloud equivalence, SLA or zero-cost claim is made.

## Candidate service mapping

Service names are **candidates** until verified in an explicitly approved Azure
subscription. The fixture `fixtures/azure_portability_contract.json` is the
machine-readable mapping and records non-equivalences and cloud-only procedures.

| Capability | AWS reference | Azure candidate | Adapter / contract |
|---|---|---|---|
| Object storage | S3 buckets (primary) | Azure Blob Storage, StorageV2/LRS, private endpoint with NSG-enforced policy, Entra OAuth only | `AzureBlobStorageAdapter` using Blob REST wire contract through an injected transport, SHA-256 metadata on read-back, keys bounded to relative paths |
| Messaging | SQS + SNS (optional comparison); Confluent/Kafka primary streaming | Azure Service Bus Premium queues + topic/subscriptions, private endpoint, local/SAS auth disabled | `AzureServiceBusAdapter` with peek-lock, explicit complete/abandon/dead-letter settlement, lock expiry and delivery-count guards |
| Identity | IAM roles + GitHub OIDC federation | Microsoft Entra ID user-assigned managed identities + GitHub OIDC federated credential + scoped RBAC | `AzureManagedIdentityTokenProvider` using the IMDS contract (`169.254.169.254/metadata/identity/oauth2/token`, api-version `2018-02-01`), cached bearer tokens with refresh skew, token excluded from `repr` |
| Observability | CloudWatch + X-Ray + OTel Collector | Azure Monitor + Log Analytics workspace + Application Insights, OTel/App Insights export candidate | `AzureMonitorObservabilityAdapter` producing sanitized, bounded telemetry envelopes to an injected sink; redacts sensitive keys and token/email patterns |
| Relational | RDS/Aurora PostgreSQL | Azure Database for PostgreSQL Flexible Server, VNet-injected, Entra-only auth | SQL/JDBC contract unchanged; no Azure SQL driver adapter is added; Terraform maps `catalog` and `orders` databases |

## Documented non-equivalences

- **Storage:** S3 bucket policies, Object Lock, presigned URL semantics, event
  notifications and storage classes are not Blob containers, immutable storage,
  SAS/user delegation or access tiers. Blob REST wire details remain candidate
  until verified against an approved Azure subscription. Lifecycle deletion is
  not instant billing cleanup.
- **Messaging:** SQS visibility timeout/long polling is not Service Bus lock
  duration/receiver timeout. Topic subscriptions and filters are not SNS filter
  policies or EventBridge rules. Premium is required for private endpoints and
  changes cost/SKU behavior. Settlement is not Kafka offset commit/compaction
  or exactly-once semantics.
- **Identity:** IAM trust/role sessions are not Entra federated credentials,
  conditional access or IMDS. RBAC role names and scopes must be verified in the
  approved tenant. The PostgreSQL Entra administrator is separate from service
  managed identities. Application OAuth/OIDC/BFF contracts remain unchanged.
- **Observability:** CloudWatch Logs Insights is not Azure Monitor KQL; metric
  namespaces/dimensions/alerts differ; X-Ray segments are not Application
  Insights dependency tracing. The lab enables Azure Monitor public
  ingestion/query as a documented lab exception, not private-network parity.
- **Relational:** RDS parameter groups, Aurora storage/failover, IAM database
  auth and Performance Insights are not Flexible Server parameters, delegated
  networking, Entra auth and Query Store/log categories. No cross-cloud
  replication or data migration exists; synthetic data only.
- **State isolation (ADR-0011):** Azure uses the independent state key
  `env/azure-dev/terraform.tfstate` over an Azurerm backend with Entra/OIDC
  auth; it never shares state or VNet address space with `aws-dev`
  (`env/aws-dev/terraform.tfstate`, `10.20.0.0/16`) or `gcp-dev`.

## Local contract tests (no Azure SDK or credentials)

Requires Python 3.12.12 with standard library only. All transports are
deterministic in-memory fakes; no live client is bundled.

```bash
cd 04_APPLICATION/ecommerce-platform/platform/azure-portability
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
./scripts/run-local-validation.sh
```

`tests/test_azure_portability.py` covers:

- IMDS token request shape (`Metadata: true`, api-version, resource, optional
  `client_id`), cache and refresh skew, `repr` token redaction, error payloads
  and fail-closed default transport.
- Blob put/get/delete round-trip with bearer authorization, SHA-256 integrity
  mismatch detection, unsafe key rejection, content-type/metadata validation,
  non-bearer token rejection and fail-closed default transport.
- Service Bus allowlist, queue bounds, send/peek-lock/complete/abandon/
  dead-letter settlement, lock expiry (HTTP 410), duplicate settlement
  rejection, delivery-count overflow and fail-closed default transport.
- Observability envelope mapping, attribute/cardinality limits, sensitive key
  and email/bearer/JWT redaction and invalid event rejection.
- Fixture honesty (cloud `NOT EXECUTED`, no parity/equivalence/zero-cost claim,
  non-equivalence coverage) and Terraform root static guardrails/state hygiene.

The runner performs Python syntax checks, project secret/marker/suppression
scanning, Python tests, offline `terraform fmt`/`init -backend=false`/
`validate`/`test` with `mock_provider "azurerm" {}`, existing Terraform
structure and secret-scan gates, and exact documentation/map validation.
`init` never configures a backend and no plan/apply/destroy is run. A
pre-populated provider data directory can be supplied with
`AZPT_PROVIDER_DATA_DIR` for a fully air-gapped run; otherwise Terraform may
download the pinned provider `hashicorp/azurerm 5.16.0` into a temporary data
directory, which is still not an Azure call.

## Cloud-only procedure (documented only, NOT EXECUTED)

> **STOP:** no Azure command may run without explicit recorded human approval
> for the Azure subscription GUID, Entra tenant GUID, region from the
> allowlist, monthly budget and notifications, workload identity, state backend
> location, data classification `synthetic`, and future expiry/teardown owner.
> Do not put secrets, `.tfstate`, `.tfplan`, `terraform.tfvars` or `backend.hcl`
> in Git.

| Step | Cloud-only action | Status |
|---|---|---|
| 1 | Record approval for subscription, tenant, region, budget, identity, expiry and teardown owner. | **NOT EXECUTED** |
| 2 | Separately bootstrap/verify an approved Azure state resource group, storage account/container and RBAC for the state key `env/azure-dev/terraform.tfstate`. | **NOT EXECUTED** |
| 3 | Copy `backend.hcl.example` to ignored `backend.hcl` and `terraform.tfvars.example` to ignored `terraform.tfvars`; replace placeholders with approved values. | **NOT EXECUTED** |
| 4 | Run `terraform init -backend-config=backend.hcl`, review `terraform plan -out=azure-dev.tfplan`, estimate cost and obtain typed approval before `terraform apply`. | **NOT EXECUTED** |
| 5 | From an approved private workload, smoke-test IMDS token acquisition, Blob round-trip, Service Bus peek-lock/settlement and telemetry export using synthetic data only. | **NOT EXECUTED** |
| 6 | Produce a destroy plan, require typed teardown approval, apply only that reviewed plan, preserve state/evidence and run an independent residual check; soft-delete/recovery windows and billing lag mean zero cost must never be claimed. | **NOT EXECUTED** |

Signed-in/approved cloud commands are documented in
`05_INFRASTRUCTURE/terraform/environments/azure-dev/README.md` and in the
fixture's `cloud_only_procedures` list, and are intentionally **not executed**
by local validation.
