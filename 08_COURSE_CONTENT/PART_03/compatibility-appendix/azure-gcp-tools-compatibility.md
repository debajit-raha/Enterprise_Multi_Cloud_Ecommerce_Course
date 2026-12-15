# Azure and Google Cloud Tools Compatibility Appendix (Comparison Labs)

- Status: DRAFT — NOT RECORDING-READY
- Note: Azure/GCP are comparison-only in this run; implementation slices happen later after the local and AWS vertical slice with explicit approval.
- Source of truth: `03_COMPATIBILITY/RESEARCH_azure_gcp_tools.md`, `COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`

## Purpose

Explain Azure CLI 2.94.1, gcloud CLI 595.0.0, Terraform AzureRM 5.16.0/Google 8.12.0 context and Azure/GCP service mapping constraints without deploying anything.

## Prerequisite check

L03-01 to L03-08 passed; L03-09 installs Azure CLI/gcloud CLI; no Azure subscription or GCP project required.

## Story

The same shop can be rebuilt in two other towns with different building rules. Before travelling, we check the local transport passes and read the town maps; we do not rent shops yet.

## Where the analogy is not exact

Azure and GCP services are not drop-in copies of AWS. Prices, identity models, networking, event semantics and provider Terraform behavior differ; candidate service names are not feature-parity claims.

## Technical mapping

Azure CLI 2.94.1 (MIT), gcloud CLI 595.0.0, Terraform AzureRM 5.16.0 and Google 8.12.0 (MPL-2.0), Azure/GCP service mapping candidate table in RESEARCH doc. Comparison-only.

## Terminology

Azure CLI, gcloud CLI, Terraform AzureRM, Terraform Google, Entra ID, managed identity, Workload Identity Federation, comparison-only.

## Architecture explanation

AWS is primary. Azure and GCP remain comparison-only in this run. Azure CLI/gcloud are installed only for later comparison labs after approval. Terraform roots and state must be separate per provider; no shared state, no long-lived service-principal or service-account keys. Service mapping is a candidate table; every service capability must be verified from official docs before an implementation slice. No cloud login/account/project/budget is approved now.

## Exact implementation steps

1. Run `az version` and `gcloud version`; record candidates (Azure CLI 2.94.1, gcloud 595.0.0) or actual installed versions.
2. Read `03_COMPATIBILITY/RESEARCH_azure_gcp_tools.md` service mapping and licensing.
3. Confirm no Azure/GCP login: do not run `az login`, `gcloud auth login`, `az group create`, or `gcloud projects create`.
4. Note local observed versions honestly: Azure CLI 2.76.0 older than candidate; gcloud missing.
5. Stop before any provider init/plan; no credentials or state.

## Full code references

`03_COMPATIBILITY/RESEARCH_azure_gcp_tools.md`, `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`.

## Updated new file tree and file structure

`03_COMPATIBILITY/RESEARCH_azure_gcp_tools.md`, `03_COMPATIBILITY/evidence/env-azure-gcp-2026-12-15.txt`, `08_COURSE_CONTENT/PART_03/compatibility-appendix/azure-gcp-tools-compatibility.md`.

## Complete commands

```bash
az version
gcloud version
grep -nE "azure-cli|gcloud-cli|azure-service|gcp-service" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
```

## Spoken narration

In this appendix we check the Azure and Google Cloud comparison tools. Azure CLI candidate 2.94.1 and gcloud CLI candidate 595.0.0 are installed and verified only at version-command level; we do not log in or create subscriptions/projects. Terraform AzureRM 5.16.0 and Google 8.12.0 are already recorded in the Terraform family. The service mapping is comparison-only: services differ in identity, networking and events, so we do not pretend they are identical. Azure/GCP implementation waits until after the local and AWS vertical slice with separate approval and Terraform roots.

## On-screen action

Show candidate versions, comparison-only banner, service mapping table and licensing notes.

## Terminal action

Run `az version` and `gcloud version` if installed; record missing/older versions.

## Code action

No code, provider root, credential, subscription, project or resource is created.

## Expected output

Azure CLI prints installed version (2.94.1 candidate or observed older); gcloud prints 595.0.0 candidate or missing; no cloud login/resource.

## Pause / checkpoint

Explain why Azure/GCP are comparison-only and why separate Terraform state is required for implementation later.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Azure CLI older | Record version 2.76.0 vs candidate 2.94.1; update via official install later. |
| gcloud missing | Install from official page; verify `gcloud version`; no login. |
| Tempted to create Azure/GCP project now | Stop; comparison-only and no account/budget approval. |
| Think resources are identical | Read mapping semantic differences; verify official docs before implementation. |

## Security and cost implications

No cloud credentials, subscriptions, projects or cost. Later use managed identity/workload identity federation, never static key files in Git.

## Test evidence

NOT_RUN — environment/release metadata only; proof blocked.

## Exercise

List two Azure/GCP mapping differences and explain why separate Terraform state is mandatory.

## Answer key

Examples: SQS visibility vs Service Bus lock/PubSub ack; DynamoDB conditional writes vs Cosmos ETag/Firestore transactions; API edge/IAM semantics differ. Separate state prevents provider blast radius and destroy ambiguity.

## Transition

Frontend/CI compatibility is the last research family before proof turns; Azure/GCP implementation follows after AWS vertical slice approval.
