# azure-dev Terraform environment root (reference 53)

Provider-native Azure portability slice for the small catalogue + order read path. This root is
**local/offline validated only** and has **not** been planned, applied or destroyed against Azure.
It owns separate state (`env/azure-dev/terraform.tfstate`) and never shares state, networks or
resource prefixes with `aws-dev`, `gcp-dev`, or the isolated CDK labs.

## Candidate Azure mapping

| Capability | Candidate Azure service | Terraform resources |
|---|---|---|
| Relational data | Azure Database for PostgreSQL Flexible Server | VNet-injected server, Entra administrator, catalog/orders databases |
| Object storage | Azure Blob Storage | Private StorageV2 account, Entra OAuth only, private endpoint, two private containers, lifecycle expiry |
| Messaging | Azure Service Bus Premium | Queues `orders-outbox`/`notifications-dispatch`, topic `ecommerce-events`, subscriptions `catalog-projection`/`order-audit`, private endpoint |
| Identity | Microsoft Entra ID + user-assigned managed identities | Four service identities, one deployment identity with GitHub OIDC federated credential, scoped RBAC |
| Observability | Azure Monitor + Application Insights + Log Analytics | Workspace, App Insights, action group, three metric alerts, PostgreSQL diagnostic setting, monthly budget |

All service names are **candidates** until verified in an approved Azure subscription. No feature
parity, SLA, price or cross-cloud equivalence is claimed.

## Isolation and safety guardrails

- Environment allowlist: only `azure-dev`; `production`/other names are rejected by variable validation.
- `data_class` must be `synthetic`; `monthly_budget_usd` is bounded 1-100 (default 25).
- Region allowlist: `eastus`, `westus2`, `westus3`, `westeurope`, `northeurope`.
- VNet CIDR must be a private `10.x.0.0/16`, distinct from AWS `10.20.0.0/16` and CDK `10.52.0.0/16`.
- Storage account: `public_network_access = "Disabled"`, shared access keys disabled,
  `default_to_oauth_authentication = true`, local users disabled, TLS 1.2, HTTPS only.
- PostgreSQL Flexible Server: VNet-delegated subnet, private DNS, public access disabled, Entra
  authentication enabled, password authentication disabled, burstable SKU only.
- Private endpoint subnet enables `private_endpoint_network_policies =
  "NetworkSecurityGroupEnabled"` so the explicit NSG allow/deny rules apply.
- Service Bus: Premium (required for private endpoints), public network access disabled, local/SAS
  auth disabled, private endpoint, bounded lock/delivery settings.
- Identity: user-assigned managed identities plus scoped built-in RBAC; deployment identity uses
  GitHub OIDC federation (no client secret in Git or tfvars).
- State backend: AzureRM backend with `use_azuread_auth = true` and `use_oidc = true`, configured
  from an untracked `backend.hcl` copied from `backend.hcl.example`. Never commit `.tfstate`,
  `.tfplan`, `terraform.tfvars` or `backend.hcl`.
- All taggable resources carry `env`, `owner`, `purpose`, `expiry`, `iac-owner`,
  `data-class`, `cost-center` tags.

## Local validation (no Azure calls)

From the workspace root, with Terraform 1.17.2:

```bash
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev fmt -check -recursive
TMP_DATA="$(mktemp -d)"
TF_DATA_DIR="$TMP_DATA" terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev \
  init -backend=false -input=false -lockfile=readonly
TF_DATA_DIR="$TMP_DATA" terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev validate
TF_DATA_DIR="$TMP_DATA" terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev test
rm -rf "$TMP_DATA"
```

`-backend=false` and `mock_provider "azurerm" {}` mean no backend access, no Azure credentials and
no Azure API calls. Provider download/cache is the only possible network step on a fresh machine;
set `TF_PLUGIN_CACHE_DIR` or prepopulate the temp provider data directory for a fully air-gapped run.
The complete local gate is `04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/run-local-validation.sh`.

## Documented cloud-only procedure (NOT EXECUTED)

Do not run any of these commands without explicit human approval recording the Azure subscription,
tenant, region, budget, identity, expiry and teardown owner, and only after reference 44/45/46/52
approval gates are satisfied for the AWS primary track:

```bash
export ARM_SUBSCRIPTION_ID="<approved-subscription-guid>"
export ARM_TENANT_ID="<approved-tenant-guid>"
export ARM_CLIENT_ID="<approved-workload-identity-client-id>"
export ARM_USE_OIDC=true
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev init \
  -backend-config=backend.hcl -input=false
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev plan \
  -var-file=terraform.tfvars -out=azure-dev.tfplan
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev apply azure-dev.tfplan
# later, after typed teardown approval and extracting the exact destroy plan:
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev plan \
  -destroy -var-file=terraform.tfvars -out=azure-destroy.tfplan
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev apply azure-destroy.tfplan
# independent residual check for private DNS links, NICs, disks, snapshots, budgets, Log Analytics,
# App Insights, Service Bus, Storage accounts, PostgreSQL backups, role assignments and state backend
```

Teardown order must preserve the state backend and evidence. Soft-delete/recovery windows,
billing lag and residual resources mean zero cost must never be claimed. This procedure is
documentation only and has **NOT EXECUTED**.
