# Compatibility Research — Azure and Google Cloud Tools/Services (Comparison Labs)

- Family: Azure CLI, Google Cloud CLI, Terraform AzureRM/Google provider context and Azure/GCP service mapping for comparison labs
- Research date: 2026-12-15
- Status: CANDIDATE — no Azure/GCP proof; comparison-only in this run
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| Azure CLI install overview | https://learn.microsoft.com/en-us/cli/azure/install-azure-cli | Current Azure CLI 2.94.1; Windows/Linux/macOS install options |
| Azure CLI macOS install | https://learn.microsoft.com/en-us/cli/azure/install-azure-cli-macos | Homebrew install; macOS 13+ requirement |
| Azure CLI release notes | https://learn.microsoft.com/en-us/cli/azure/release-notes-azure-cli | Release history and current 2.94.1 |
| Azure CLI repository license | https://github.com/Azure/azure-cli/blob/dev/LICENSE | MIT License |
| Google Cloud CLI install | https://cloud.google.com/sdk/docs/install | Current gcloud CLI 595.0.0; Linux/macOS/Windows packages; Linux requires Python 3.11-3.15 for bundled package |
| Google Cloud CLI release notes | https://cloud.google.com/sdk/docs/release-notes | 595.0.0 dated 2026-12-08 |
| Google Cloud CLI overview | https://docs.cloud.google.com/sdk/gcloud | CLI overview; code samples Apache-2.0; verify product terms |
| Terraform AzureRM provider | https://registry.terraform.io/providers/hashicorp/azurerm/latest | Provider 5.16.0 already recorded; MPL-2.0; verify Terraform 1.17.3 compatibility |
| Terraform Google provider | https://registry.terraform.io/providers/hashicorp/google/latest | Provider 8.12.0 already recorded; MPL-2.0; verify Terraform 1.17.3 compatibility |
| Azure product mapping | https://learn.microsoft.com/azure/architecture/ | Candidate services; verify each official service doc before implementation |
| Google Cloud product mapping | https://cloud.google.com/docs | Candidate services; verify each official service doc before implementation |

## Candidate selection and rationale

| Component | Candidate | Why | Status |
|---|---|---|---|
| Azure CLI | `2.94.1` | Current official Microsoft docs observed 2026-12-15; MIT license | CANDIDATE |
| Google Cloud CLI (gcloud) | `595.0.0` | Current official install/release notes dated 2026-12-08 | CANDIDATE |
| Terraform AzureRM provider | `5.16.0` | Already recorded in Terraform family; MPL-2.0; comparison Azure track | CANDIDATE |
| Terraform Google provider | `8.12.0` | Already recorded in Terraform family; MPL-2.0; comparison GCP track | CANDIDATE |
| Azure service mapping | Candidate mapping only | Architecture says comparison-only in this run; no deployment approved | CANDIDATE / COMPARISON_ONLY |
| Google Cloud service mapping | Candidate mapping only | Architecture says comparison-only in this run; no deployment approved | CANDIDATE / COMPARISON_ONLY |

## OS/architecture and install constraints

| Tool | Supported OS/arch from official docs | Local proof status |
|---|---|---|
| Azure CLI 2.94.1 | Windows (WinGet/MSI/ZIP), Linux (apt/dnf/zypper/script), macOS 13+ via Homebrew | Local az 2.76.0 installed (older than 2.94.1); no Azure cloud proof |
| gcloud CLI 595.0.0 | Linux x86_64/arm packages (Python 3.11-3.15 requirement for bundled package), macOS, Windows installers/packages | Local gcloud NOT FOUND; no GCP proof |
| Terraform AzureRM 5.16.0 | Provider plugins distributed per OS/arch; Terraform 1.17.3 candidate; verify init/lock | No provider init/validate proof |
| Terraform Google 8.12.0 | Provider plugins distributed per OS/arch; Terraform 1.17.3 candidate; verify init/lock | No provider init/validate proof |

## Azure/GCP service mapping constraints (comparison-only)

| Capability | AWS primary | Azure candidate | GCP candidate | Semantic difference |
|---|---|---|---|---|
| Container runtime | ECS Fargate | Container Apps / AKS | Cloud Run / GKE | Scaling, cold start, networking, pricing |
| Registry | ECR | ACR | Artifact Registry | Image scanning, immutable digests |
| Object storage | S3 | Blob Storage | Cloud Storage | Event notifications, consistency, signed URL semantics |
| Relational DB | RDS/Aurora PostgreSQL | Azure Database for PostgreSQL | Cloud SQL for PostgreSQL | Failover, connection limits, extensions, backup |
| NoSQL | DynamoDB | Cosmos DB | Firestore/Bigtable | Consistency, query model, transactions, indexes |
| Queue/PubSub | SQS/SNS/EventBridge | Service Bus / Event Grid / Event Hubs | Pub/Sub / Eventarc | Visibility/ack, filtering, replay, ordering |
| API edge | API Gateway/ALB/WAF | API Management/App Gateway/Front Door | API Gateway/Cloud Load Balancing | Auth, throttling, private integration, WAF |
| Identity | IAM/Cognito/OIDC | Entra ID/managed identity | Cloud IAM/Workload Identity Federation | Token model, federation, role bindings |
| Secrets | Secrets Manager/SSM | Key Vault | Secret Manager | Rotation, access policy, audit |
| Observability | CloudWatch/X-Ray + OTel | Azure Monitor/App Insights + OTel | Cloud Monitoring/Trace + OTel | Metric model, trace backend, retention |
| Streaming | Confluent on AWS | Confluent on Azure | Confluent on GCP | Network path, region, cost, Cluster Linking |
| IaC | Terraform + isolated CDK | Terraform AzureRM | Terraform Google | Provider behavior and state separation |

**Constraints:** Azure and Google Cloud are **comparison-only in this run**. No Azure/GCP implementation, credentials, subscription/project, budget or deployment is approved. Implementation slices can be proposed later after the local and AWS vertical slice in a separate bounded turn/ADR; they must not reuse or mix state with AWS. Managed identity/workload identity is required; no long-lived service-principal key files or static service-account keys in Git. Service names are candidates until official research in a later turn; do not claim feature parity.

## Licensing

- Azure CLI: MIT (GitHub repository license).
- Google Cloud CLI: official install docs describe distribution and packages; code samples Apache-2.0; verify exact product/component terms before redistribution (not fully verified here).
- Terraform AzureRM/Google providers: MPL-2.0 (already recorded).
- Azure/GCP cloud services are commercial pay-as-you-go; no free-tier promise. No cloud subscription/project is created in COMP-01.

## Verification commands (not yet run)

```bash
az version
gcloud version
# Later, only after comparison track approval and separate Terraform roots:
# terraform init -backend=false with azurerm 5.16.0 / google 8.12.0 in separate proof roots
```

No Azure login, GCP auth, provider plan/apply, cloud resource or credential file is created in COMP-01.

## Blockers

- Local Azure CLI is 2.76.0 (older than candidate 2.94.1); gcloud is NOT FOUND; no Azure/GCP login/proof.
- Terraform AzureRM/Google providers have no init/validate/plan proof and no comparison Track approval.
- Azure/GCP implementation is comparison-only in this run; user must approve date/account/project/budget after AWS vertical slice.
- All prior blockers remain: Java/Gradle/Maven, Docker/Compose, Terraform/OpenTofu, CDK/Maven, AWS SDK/services, Kafka/Confluent/Flink, data/Testcontainers/MinIO/Keycloak, observability stack, HashiCorp ecosystem, and lecture draft status.
