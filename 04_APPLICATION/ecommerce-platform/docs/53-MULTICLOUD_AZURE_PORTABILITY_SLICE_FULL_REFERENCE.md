# 53 — Multi-Cloud Azure Portability Slice: Provider-Native Terraform, Adapters, Contract Tests and Full Reference

> **Reference order:** numbered reference `53` in strict canonical order immediately after reference `52`; optional non-numbered extension `51A` remains preserved.
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md`
> **Service/scope:** provider-neutral portability contracts and candidate Azure provider-native adapters under `04_APPLICATION/ecommerce-platform/platform/azure-portability/` plus the isolated Azure Terraform environment root under `05_INFRASTRUCTURE/terraform/environments/azure-dev/`.
> **Environments:** only allowlisted disposable `azure-dev`; no production/shared environment, no cross-cloud equivalence and no Azure credentials or cloud calls.
> **Document status:** **IMPLEMENTED AND VALIDATED LOCALLY/OFFLINE ON 2026-12-18.** Terraform `fmt`, `validate` and 13 mock-provider tests passed with `hashicorp/azurerm` `5.16.0`; 17 Python stdlib contract/static tests passed; scanner and offline gates passed; 10 numbered Mermaid diagrams rendered. **Every Azure cloud action is `NOT EXECUTED` (no subscription, tenant, Azure CLI, credential, backend init, plan, apply, destroy, runtime smoke or residual check).**
> **Applied in actual repository:** **LOCAL AZURE TERRAFORM ROOT, ADAPTER PACKAGE, FIXTURE, TESTS, SCRIPTS, README AND DOC CREATED AND LOCALLY/OFFLINE VALIDATED; NO AZURE/AWS/GCP CLOUD RESOURCE CREATED, CHANGED OR DESTROYED.**
> **Predecessor reference:** `52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md` (local loopback lifecycle executed; guarded `aws-dev` cloud lifecycle NOT EXECUTED).
> **Canonical successor in numbered queue:** `54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md` (reference `54`, not yet created).
> **Governing contracts:** `02_ARCHITECTURE/adr/ADR-0011-multi-cloud-portability.md` and `02_ARCHITECTURE/INFRASTRUCTURE_AND_CLOUD_MAPPING.md`.
> **Future apply instruction:** when the learner later asks to apply this reference after AWS setup, follow the serial approval/back-end/plan/apply/smoke/teardown sequence in this document in order, validate every step, and update this specific `.md` file with real evidence only after execution. Until then every cloud line remains **NOT EXECUTED**.

## Clear classification

- **IMPLEMENTED AND EXECUTED LOCALLY/OFFLINE IN THIS SLICE:**
  - Complete pinned Azure Terraform root `05_INFRASTRUCTURE/terraform/environments/azure-dev/` with 16 files: `versions.tf`, `providers.tf`, `backend.tf`, `backend.hcl.example`, `terraform.tfvars.example`, `.terraform.lock.hcl`, `locals.tf`, `variables.tf`, `network.tf`, `data.tf`, `messaging.tf`, `identity.tf`, `observability.tf`, `outputs.tf`, `tests/azure_plan.tftest.hcl` and `README.md`.
  - Candidate Azure mapping implemented as Terraform configuration: `Azure Database for PostgreSQL Flexible Server` (VNet-injected, Entra-only), `Azure Blob Storage` (private StorageV2, private endpoint, OAuth-only), `Azure Service Bus` Premium (private endpoint, local/SAS auth disabled), `Microsoft Entra ID` user-assigned `managed identity` plus GitHub `OIDC` federation and scoped RBAC, `Azure Monitor` plus `Log Analytics` and `Application Insights` plus monthly budget and metric alerts.
  - Independent state isolation per ADR-0011: AzureRM backend state key `env/azure-dev/terraform.tfstate`, `use_azuread_auth = true`, `use_oidc = true`, distinct from `env/aws-dev/terraform.tfstate`, `env/gcp-dev/terraform.tfstate` and `bootstrap/terraform.tfstate`; VNet `10.53.0.0/16` isolated from AWS `10.20.0.0/16` and CDK lab `10.52.0.0/16`.
  - Provider-neutral ports/records and candidate Azure adapters under `platform/azure-portability/src/azure_portability/`: `AzureManagedIdentityTokenProvider` (fixed `IMDS` endpoint `http://169.254.169.254/metadata/identity/oauth2/token`, api-version `2018-02-01`, cache/refresh skew, token excluded from `repr`), `AzureBlobStorageAdapter` (bearer-only, SHA-256 metadata integrity, bounded relative keys), `AzureServiceBusAdapter` (queue allowlist, peek-lock/complete/abandon/dead-letter, lock expiry and delivery-count guards), `AzureMonitorObservabilityAdapter` (bounded/redacted telemetry envelopes to an injected sink).
  - Fail-closed default transports (`FailClosedHttpTransport`, `FailClosedServiceBusTransport`) raise `CloudExecutionBlocked`; no live HTTP/AMQP/REST/OTel client, Azure SDK, credential or cloud call is bundled.
  - Machine-readable fixture `fixtures/azure_portability_contract.json` documenting candidate mapping, non-equivalences, state isolation, honest status flags and six `NOT EXECUTED` cloud-only procedures.
  - 17 offline Python tests in `tests/test_azure_portability.py` using deterministic fake transports/clocks; `scripts/scan_project.py`; `scripts/run-local-validation.sh`; `scripts/verify_reference_53.py`; package `README.md`; this full reference with 27 exact full-file sections and 10 numbered high-contrast Mermaid diagrams.
- **EXECUTED LOCALLY/OFFLINE (proven):**
  - Python `3.12.12` standard-library contract tests: **17 tests OK**.
  - Terraform `1.17.2` offline: `fmt -check -recursive` clean; `init -backend=false -input=false -lockfile=readonly` with temporary `TF_DATA_DIR`; `validate` returned `Success! The configuration is valid.`; `test` with `mock_provider "azurerm" {}` returned `Success! 13 passed, 0 failed.` including eleven negative validation runs.
  - Project scanner scanned 26 text files with no hardcoded secrets, state/plan/secret files, task markers or lint/type suppressions; existing Terraform structure and secret-scan compatibility gates passed on the offline roots; no `.terraform`, `.tfstate`, `.tfplan`, `terraform.tfvars` or `backend.hcl` residue in the Azure root.
  - Reference validator confirmed 27/27 exact full-file sections, 10 numbered Mermaid diagrams, required disclosures, fixture honesty/non-equivalence coverage, Terraform guardrails/isolation and map row `53`/pointer `54` invariants; `mmdc` rendered 10/10 diagrams into a temporary output folder.
- **DOCUMENTED PROCEDURES — NOT EXECUTED AGAINST AZURE (cloud-only, require separate explicit approval):**
  - No Azure subscription, Entra tenant, Azure CLI login, service principal, federated credential, workload identity, provider registration, resource group, storage account, PostgreSQL server, Service Bus namespace, Log Analytics workspace, Application Insights component, role assignment or budget was created or inspected.
  - No `terraform init` with remote backend, `terraform plan` against Azure, `terraform apply`, `terraform destroy`, `terraform output` from cloud state, `terraform import`, drift check, `az` CLI command, REST/SDK call, live `IMDS` request, Blob round-trip, Service Bus send/receive, telemetry export, alert firing or budget notification was executed.
  - No AWS or GCP call, credential, account or CLI command was executed in this slice either. `aws-dev` and `gcp-dev` state/network boundaries are design guards only here.
- **BRUTAL HONESTY — WHAT THIS SLICE DOES NOT PROVE:**
  - Terraform `validate` and mocked `terraform test` prove HCL type/schema/validation behavior with a mocked `azurerm` provider; they are **not** a real Azure plan and do not prove subscription quotas, region/SKU availability, Azure API acceptance, private DNS resolution, RBAC eventual consistency, provider bugs or cost.
  - Blob REST wire version `2021-12-02`, `IMDS` response shape, Service Bus control-plane/data-plane semantics and Azure Monitor mapping are **candidate** contracts validated only against deterministic local fake transports. No real Azure wire compatibility is claimed.
  - No feature parity, cross-cloud equivalence, SLA, security certification, production readiness, migration readiness or price/zero-cost claim is made. S3 is not Blob, SQS/SNS is not Service Bus, IAM is not Entra ID, CloudWatch/X-Ray is not Azure Monitor/Application Insights and RDS/Aurora PostgreSQL is not Flexible Server.
  - Existing Java/Gradle services are unchanged. The adapters are portable contract/library code, not wired into `catalog-service`, `order-service`, `invoice-service`, `audit-service`, `bff-service`, Docker Compose, Gradle dependencies or runtime configuration. No Azure-specific SQL/JDBC driver adapter was added.
  - Application Insights public ingestion/query is intentionally enabled for the initial lab, so it is **not** private-network parity with a fully private observability path. Monitoring logs/metrics can contain sensitive data if callers bypass sanitization; the local adapter is not a guarantee for all application logs.
  - The state backend storage account/resource group/container and RBAC are not created by this root; they require a separate approved bootstrap step. The examples contain zero GUIDs and synthetic email/repo values, not deployable approved inputs.
  - `expiry` is only required to match `YYYY-MM-DD`; no Terraform validator proves the date is in the future. A human approval gate must enforce a future teardown date and budget.
  - Soft-delete, Blob versions/snapshots, PostgreSQL backups, Log Analytics retention, Application Insights data, Service Bus dead-letter messages, role assignments, budgets and billing lag can remain after destroy; **zero cost is never claimed**.
- **Removed files:** None.

## Start here

**Story in plain words (the school play and the borrowed arts centre):** The school already built a real stage for its main production (the AWS primary track and reference `52` lifecycle). Now it wants to know whether the same play script can travel to a **borrowed community arts centre in another town** (`azure-dev`) without pretending that the other town's equipment is identical.

The **script** is the provider-neutral ports under `platform/azure-portability/`: store a document, send and settle a message, obtain a short-lived identity token, and emit safe telemetry. The **travel adapters** are candidate Azure implementations that translate each scene to the arts centre's own equipment: `Azure Blob Storage` for documents, `Azure Service Bus` for brokered messages, `Microsoft Entra ID` `managed identity` plus `IMDS` for tokens, and `Azure Monitor`/`Application Insights`/`Log Analytics` for telemetry. Each adapter is a **plug converter with a safety cover**: if nobody plugs in a real approved transport, the default transport trips immediately (`CloudExecutionBlocked`) rather than secretly phoning Azure.

The **new building plan** is the provider-native Terraform root under `05_INFRASTRUCTURE/terraform/environments/azure-dev/`. It has its own address (`10.53.0.0/16`), own locked state cupboard (`env/azure-dev/terraform.tfstate`), own front-door tags and its own budget alarm. It never borrows the keys to the school stage (`env/aws-dev/terraform.tfstate`, `10.20.0.0/16`) or the separate portable classroom (`10.52.0.0/16`, optional reference `51A`). Every door is private: PostgreSQL Flexible Server is VNet-injected, Blob Storage and Service Bus have private endpoints and private DNS, and no public storage key or Service Bus SAS key is used. People enter with short-lived Entra identities and scoped roles; GitHub Actions enters with OIDC federation, not a stored client secret.

**The rehearsal is deliberately local.** The school builds a cardboard model of every Azure box and plugs in **fake local transports**: an in-memory IMDS, an in-memory Blob endpoint and an in-memory Service Bus broker. It runs 17 Python contract tests and 13 Terraform mock-provider tests. Those tests prove that the plugs fit the script, the guards reject bad input, and the private/Entra/budget settings are present. They **do not** prove that the real arts centre's wiring, fuses, fire rules, prices or stagehands behave the same way.

**Actually visiting the arts centre is a separate, serial, signed procedure.** Before any Azure command, a human records the subscription GUID, tenant GUID, allowlisted region, monthly budget and alert email, GitHub OIDC subject, separate state backend location, synthetic-only data rule, expiry date and teardown owner. Then someone with approval creates/verifies the separate state store, initializes the AzureRM backend, reviews a saved plan and cost estimate, gives typed approval, applies only that plan, runs synthetic smoke tests from an approved private workload, records real evidence, and later produces a reviewed destroy plan with typed teardown approval, preserves state/evidence, and runs an independent residual check. Billing lag and recovery windows mean the final report is a receipt, **not a certificate of zero cost**. All cloud steps are currently **NOT EXECUTED**.

**Serial apply and future update promise:** no step is skipped, merged or reordered. When the learner later asks to apply this after AWS setup, this document's serial sequence is the runbook: approval gate → state backend → untracked inputs → backend init → plan/cost review → typed apply approval → apply reviewed plan → private runtime smoke → evidence → destroy plan/typed approval → destroy → residual check. This `.md` file is updated with real command output only after each real action exists; otherwise it stays `NOT EXECUTED`. Reference `54` continues the numbered course only after reference `53` local completion, with its own separate state/network.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Same play script, different theatre | Provider-neutral `ObjectStoragePort`, `MessageBusPort`, `TokenProvider`, `TelemetryPort` | Keeps business contracts independent of one cloud SDK. | Coupling every service to provider-specific calls makes later portability a rewrite. |
| Plug converters with safety covers | Candidate Azure adapters plus fail-closed default transports | Translate contracts to Azure-shaped requests only through injected transports. | Tests or accidental calls could reach a real cloud endpoint or hide a missing transport. |
| Rehearsal with cardboard boxes | Deterministic fake IMDS, Blob HTTP and Service Bus transports | Proves request shape, guards, integrity, settlement and redaction locally. | Mock tests would be mistaken for live Azure proof. |
| Separate address and locked state cupboard | VNet `10.53.0.0/16`, state key `env/azure-dev/terraform.tfstate`, AzureRM backend with Entra/OIDC | Prevents state corruption, network overlap and wrong-environment blast radius. | Shared state or CIDRs can corrupt AWS/CDK/GCP tracks and confuse teardown. |
| Private doors with named guards | Delegated/private subnets, NSG allow-list, private endpoints, private DNS, public access disabled | Keeps data services off the public internet and limits east-west traffic. | Public database/storage/broker endpoints can expose data and violate the lab contract. |
| Short-lived wristbands, not stored keys | User-assigned `managed identity`, `IMDS`, scoped RBAC, GitHub OIDC | Removes static client secrets and limits each workload to its own data/telemetry scope. | Stored secrets or broad Owner/Contributor roles create credential leakage and over-permission. |
| Different building equipment is not identical | Fixture `non_equivalences` and honest limitations | Records exactly why S3/SQS/SNS/IAM/CloudWatch/RDS mappings are candidates, not clones. | A learner may claim feature parity or copy S3/Kafka assumptions into Azure incorrectly. |
| Fire alarm and spending meter | Log Analytics/App Insights caps, metric alerts and monthly budget at 50/80/100 percent | Adds bounded telemetry and a spend warning before accidental lab cost grows. | Unbounded logs or missing budget alarms hide cost until the invoice arrives. |
| Signed field trip and clean-up checklist | Approval gate, reviewed plan, typed apply/destroy approval, residual check | Forces human approval, exact plan review and teardown evidence. | Unreviewed apply/destroy creates surprise spend or leaves soft-deleted/backup resources. |
| Only the rehearsal happened today | Local/offline validation executed; cloud actions `NOT EXECUTED` | Keeps evidence truthful and avoids fake cloud claims. | A later learner cannot tell what was actually proven or what still needs approval. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---:|---|---|---|
| 1 | Read ADR-0011, `INFRASTRUCTURE_AND_CLOUD_MAPPING.md`, `azure-dev/README.md`, the package `README.md`, the contract fixture and this document. | Establishes state/network isolation, candidate mapping, non-equivalences and cloud approval gate before running anything. | Fixture reports `cloud_actions: NOT EXECUTED`, `cloud_verified: false`, no parity/equivalence/zero-cost claim; state keys and CIDRs match ADR-0011. |
| 2 | Confirm tools: `python3 --version` and `terraform version`; Terraform must be `1.17.2` (root also allows `>= 1.10.0`), Python `3.12.12`. | Prevents mixed-tool surprises; the provider is pinned `hashicorp/azurerm = 5.16.0`. | Python `3.12.12`; Terraform `v1.17.2`; `.terraform.lock.hcl` pins `5.16.0`. |
| 3 | From workspace root run `AZPT_PROVIDER_DATA_DIR=/tmp/azpt-tfdata bash 04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/run-local-validation.sh` (or run steps 4–11 individually). | One reproducible offline gate covers syntax, scan, Python tests, Terraform offline tests, existing gates, fixture honesty, fail-closed transports, doc and map checks. | Exit `0`; 8 stages print success; 17 Python tests OK; Terraform 13 mock tests passed; no Azure/AWS/GCP call. |
| 4 | `terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev fmt -check -recursive`. | Proves canonical Terraform formatting. | Exit `0` with no diff output. |
| 5 | Set a temporary `TF_DATA_DIR`, then run `terraform -chdir=... init -backend=false -input=false -lockfile=readonly -no-color`. | Downloads/copies the pinned provider only into temp data; never configures remote Azure backend. | Init succeeds with `-backend=false`; no `.terraform`, state, plan, tfvars or backend.hcl appears in repo root. |
| 6 | With the same `TF_DATA_DIR`, run `terraform -chdir=... validate -no-color` and `terraform -chdir=... test -no-color`. | Schema-validates configuration and runs `mock_provider "azurerm" {}` tests for default guardrails, bounded override and negative inputs. | `Success! The configuration is valid.` and `Success! 13 passed, 0 failed.` |
| 7 | Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/azure-portability/tests -p 'test_*.py' -v`. | Exercises IMDS, Blob, Service Bus, observability, fixture honesty and static Terraform guardrails using fakes only. | 17 tests OK; no network, no Azure SDK, no real token/account key/SAS. |
| 8 | Run `python3 04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/scan_project.py` and the existing secret/structure gates listed below. | Checks for hardcoded secret patterns, state/plan/secret files, task markers, suppressions and existing Terraform structure compatibility. | Scanner reports 26 text files clean; structure validator and secret scans pass. |
| 9 | Inspect guardrails in `providers.tf`, `backend.tf`, `locals.tf`, `data.tf`, `messaging.tf`, `identity.tf`, `observability.tf`, `network.tf`. | Confirms state isolation, private-only data planes, Entra-only auth, scoped roles and budget cap by reading source, not assumptions. | State key `env/azure-dev/terraform.tfstate`; VNet `10.53.0.0/16`; no static DB password; no `Owner`/`Contributor`; three alerts and budget thresholds 50/80/100. |
| 10 | Run `python3 04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/verify_reference_53.py`; render diagrams with `/opt/homebrew/bin/mmdc` into a temp folder. | Proves doc sections match actual files byte-for-byte, disclosures/diagrams/map invariants hold and Mermaid parses. | 27/27 exact sections; 10/10 Mermaid rendered; map row `53` local status and pointer `54`; table widths 0 errors. |
| 11 | Clean generated caches/temp output and confirm `find ... -name __pycache__`, `.terraform`, state/plan/tfvars/backend.hcl are absent. | Keeps repo clean and prevents secret/state residue. | No residue found. |
| 12 | **Cloud-only, NOT EXECUTED:** obtain and record explicit human approval for Azure subscription, Entra tenant, allowlisted region, monthly budget and email, OIDC subject, separate backend storage/RBAC, synthetic data only, expiry and teardown owner; also confirm relevant reference 44/45/46/52 AWS primary-track gates as required. | Makes the human accountable for account, identity, region, spend and cleanup before any Azure authentication. | Signed approval record exists outside Git secrets; otherwise stop. |
| 13 | **Cloud-only, NOT EXECUTED:** create/verify separate approved state resource group/storage account/container and RBAC; copy examples to untracked `backend.hcl`/`terraform.tfvars`; run backend init and save a plan; review cost and obtain typed approval; apply only that plan. | Ensures state isolation and reviewed spend before creating resources. | Only after real output: record plan digest/approved budget/apply evidence in this doc and map; until then **NOT EXECUTED**. |
| 14 | **Cloud-only, NOT EXECUTED:** from an approved private workload smoke-test IMDS token acquisition, Blob round-trip, Service Bus peek-lock/settlement and sanitized telemetry with synthetic data; later run destroy plan, typed approval, reviewed destroy, preserve backend/evidence and independent residual check. | Proves real runtime contracts and safe teardown with honest residual/cost accounting. | Real evidence required; recovery windows/backups and billing lag remain; **zero cost never claimed**. |

### Verification and validation checklist (executed locally/offline for reference 53)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
python3 --version
terraform version
TF_DATA_DIR=/tmp/azpt-tfdata bash 04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/run-local-validation.sh
AZPT_PROVIDER_DATA_DIR=/tmp/azpt-tfdata bash 04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/run-local-validation.sh
python3 04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/verify_reference_53.py
```

**Honest status:** executed locally/offline with Python `3.12.12`, GNU bash `5.3.3` and Terraform `1.17.2`; `az` CLI, Azure credentials, subscription, tenant and backend were not used. `/tmp/azpt-tfdata` contained a prepared copy of the pinned `hashicorp/azurerm` `5.16.0` provider data; no provider binary is committed to this repository. **NO Azure, AWS or GCP cloud call was made; NO cloud Terraform init with backend, plan, apply, destroy, runtime smoke or residual check was executed; no cloud resource or cost was created.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 53.1 — Portable contracts, candidate Azure adapters and provider-native Terraform slice

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
S1["1. Portable ports in contracts.py<br/>ObjectStoragePort, MessageBusPort, TokenProvider, TelemetryPort"]:::step
    S2["2. AzureBlobStorageAdapter<br/>Entra Bearer only, SHA-256 metadata, bounded keys"]:::data
    S3["3. AzureServiceBusAdapter<br/>queue allowlist, peek-lock settlement, bounded TTL and delivery count"]:::data
    S4["4. AzureManagedIdentityTokenProvider<br/>IMDS 169.254.169.254, api-version 2018-02-01, cache and refresh skew"]:::security
    S5["5. AzureMonitorObservabilityAdapter<br/>sanitized envelopes, redaction, no embedded connection string"]:::verify
    S6["6. Injected fake transports for deterministic local tests<br/>no Azure SDK, credential or network client bundled"]:::verify
    S7["7. FailClosedHttpTransport and FailClosedServiceBusTransport<br/>default transports raise CloudExecutionBlocked"]:::warn
    S8["8. azure-dev Terraform root with pinned hashicorp/azurerm 5.16.0<br/>Blob, PostgreSQL Flexible Server, Service Bus, Entra, Monitor"]:::security
    S9["9. Candidate Azure mapping and documented non-equivalences<br/>no feature parity or cross-cloud equivalence claimed"]:::step
    S10["10. Local/offline validation only; cloud actions NOT EXECUTED<br/>requires recorded subscription, tenant, region, budget and approval"]:::warn
    S1 --> S2
    S1 --> S3
    S1 --> S4
    S1 --> S5
    S2 --> S6
    S3 --> S6
    S4 --> S6
    S6 --> S7
    S8 --> S9
    S2 --> S8
    S3 --> S8
    S4 --> S8
    S5 --> S8
    S7 --> S10
    S9 --> S10
```

### Diagram 53.2 — Isolation boundaries: state keys, VNets, ownership tags and cloud tracks

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
I1["1. aws-dev Terraform state env/aws-dev/terraform.tfstate<br/>AWS VPC 10.20.0.0/16, primary reference track"]:::step
    I2["2. Isolated CDK labs reference 51 and optional 51A<br/>VPC 10.52.0.0/16, separate ownership tags"]:::step
    I3["3. gcp-dev reserved state env/gcp-dev/terraform.tfstate<br/>future reference 54, not created yet"]:::step
    I4["4. azure-dev Terraform state env/azure-dev/terraform.tfstate<br/>independent AzureRM backend with Entra and OIDC auth"]:::security
    I5["5. azure-dev VNet 10.53.0.0/16<br/>subnets 10.53.1.0/24, 10.53.2.0/24, 10.53.3.0/24"]:::data
    I6["6. State backend bootstrap is separate and NOT EXECUTED<br/>backend.hcl and terraform.tfvars stay untracked"]:::warn
    I7["7. No state, VNet, name prefix or resource sharing<br/>azpt-azure-dev-suffix prefix is isolated"]:::verify
    I8["8. Required tags on taggable resources<br/>env, owner, purpose, expiry, iac-owner, data-class, cost-center, track"]:::data
    I9["9. Guarded limits: azure-dev only, synthetic only, budget 1-100 USD<br/>region allowlist and private 10.x/16 only"]:::security
    I10["10. Cross-cloud migration or replication is not implemented<br/>synthetic disposable lab only"]:::warn
    I1 --> I7
    I2 --> I7
    I3 --> I7
    I4 --> I5
    I5 --> I7
    I6 --> I4
    I7 --> I8
    I8 --> I9
    I9 --> I10
```

### Diagram 53.3 — azure-dev network, private DNS and data-plane topology

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
N1["1. Resource group rg-azpt-azure-dev-suffix<br/>location from allowlisted region"]:::step
    N2["2. VNet 10.53.0.0/16 with default outbound access disabled<br/>no public IP, NAT gateway or internet ingress planned"]:::security
    N3["3. PostgreSQL delegated subnet 10.53.1.0/24<br/>delegated to Microsoft.DBforPostgreSQL/flexibleServers"]:::data
    N4["4. Private endpoint subnet 10.53.2.0/24<br/>NetworkSecurityGroupEnabled policy with explicit NSG"]:::security
    N5["5. Services subnet 10.53.3.0/24<br/>source for PostgreSQL 5432 and Service Bus 5671 rules"]:::data
    N6["6. NSG allows only services subnet to PostgreSQL 5432 and Service Bus 5671<br/>denies Internet inbound at priority 4000"]:::security
    N7["7. Private DNS zones and VNet links<br/>privatelink.postgres.database.azure.com, blob.core.windows.net, servicebus.windows.net"]:::data
    N8["8. PostgreSQL Flexible Server<br/>VNet-injected, public access false, private DNS zone linked"]:::data
    N9["9. Blob private endpoint subresource blob and Service Bus namespace endpoint<br/>two private endpoints with DNS zone groups"]:::data
    N10["10. Private networking is a candidate contract only<br/>Azure VNet/DNS resolution NOT verified against a subscription"]:::warn
    N1 --> N2
    N2 --> N3
    N2 --> N4
    N2 --> N5
    N4 --> N6
    N5 --> N6
    N2 --> N7
    N7 --> N8
    N4 --> N9
    N9 --> N10
    N8 --> N10
```

### Diagram 53.4 — Managed identities, GitHub OIDC federation and nine scoped RBAC assignments

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
A1["1. Four service identities: catalog, orders, invoices, audit<br/>azurerm_user_assigned_identity.service for_each"]:::security
    A2["2. One deployment identity id-azpt-azure-dev-suffix-deployment<br/>no client secret stored in Git, tfvars or outputs"]:::security
    A3["3. GitHub OIDC federated credential<br/>issuer token.actions.githubusercontent.com"]:::security
    A4["4. Subject restricted to repo:owner/repo:environment:name<br/>audience api://AzureADTokenExchange"]:::verify
    A5["5. catalog and orders and invoices and audit metrics<br/>Monitoring Metrics Publisher on Application Insights"]:::data
    A6["6. orders identity: Azure Service Bus Data Sender<br/>scoped to queue orders-outbox"]:::data
    A7["7. audit identity: Azure Service Bus Data Receiver<br/>scoped to subscription order-audit"]:::data
    A8["8. invoices and audit identities: Storage Blob Data Contributor<br/>scoped per container invoice-documents or audit-archive"]:::data
    A9["9. deployment identity: Reader on resource group only<br/>no Owner, Contributor or broad subscription role"]:::verify
    A10["10. Built-in role names/scopes remain candidate mappings<br/>must be verified in an approved Entra tenant before apply"]:::warn
    A1 --> A5
    A1 --> A6
    A1 --> A7
    A1 --> A8
    A2 --> A3 --> A4
    A2 --> A9
    A5 --> A10
    A6 --> A10
    A7 --> A10
    A8 --> A10
    A9 --> A10
```

### Diagram 53.5 — Managed-identity IMDS token acquisition with cache, refresh skew and fail-closed transport

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
T1["1. Caller requests token for https resource audience<br/>storage.azure.com or servicebus.azure.net"]:::step
    T2["2. Validate resource is https URI without query or fragment<br/>validate refresh skew 0-3600 and timeout 0-10 seconds"]:::security
    T3["3. Check in-memory cache per resource<br/>cached token returned only before five-minute refresh skew"]:::data
    T4["4. Build fixed IMDS endpoint URL<br/>http 169.254.169.254 metadata identity oauth2 token"]:::security
    T5["5. Query includes api-version 2018-02-01 and resource<br/>optional client_id must be a GUID for user-assigned identity"]:::verify
    T6["6. Send GET with Metadata true and Accept application/json<br/>default FailClosedHttpTransport raises CloudExecutionBlocked"]:::warn
    T7["7. Injected local fake transport returns synthetic IMDS JSON<br/>tests prove request shape without any network call"]:::data
    T8["8. Validate status 200, JSON object, bearer token, future expiry<br/>returned resource must match request when present"]:::security
    T9["9. Cache token; AccessToken repr excludes token text<br/>invalidate clears cache after simulated unauthorized response"]:::verify
    T10["10. Any malformed payload or provider error raises ProviderResponseError<br/>error text does not leak synthetic token value"]:::warn
    T1 --> T2 --> T3
    T3 --> T7 --> T8 --> T9
    T3 --> T4 --> T5 --> T6
    T6 --> T10
    T8 --> T10
```

### Diagram 53.6 — Blob adapter round-trip, integrity check and fail-closed behavior

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
B1["1. AzureBlobStorageAdapter validates account, container and SDK contract names<br/>token_provider required, no account key or SAS path"]:::step
    B2["2. Object key must be relative POSIX path up to 1024 chars<br/>reject absolute, empty, dot, parent, backslash and NUL segments"]:::security
    B3["3. Begin authorized request: token from provider for storage audience<br/>token_type must be Bearer and not expired"]:::security
    B4["4. PUT BlockBlob with x-ms-meta-sha256 and bounded metadata<br/>authorization header is Bearer token and default transport fails closed"]:::data
    B5["5. Test fake transport stores synthetic bytes and returns 201<br/>account name container endpoint remain candidate wire details"]:::verify
    B6["6. GET returns bytes plus metadata; SHA-256 mismatch raises IntegrityError<br/>404 raises NotFoundError and other status raises ProviderResponseError"]:::security
    B7["7. DELETE sends include snapshots header; 404 returns False idempotently<br/>200 or 202 returns True without claiming billing cleanup"]:::data
    B8["8. Local fake transport demonstrates redaction and error safety<br/>no token text is included in exception messages"]:::verify
    B9["9. No live Blob endpoint is contacted and no SDK client is bundled<br/>real DNS/TLS/network calls are NOT EXECUTED"]:::warn
    B10["10. Lifecycle policy in Terraform expires disposable blobs versions and snapshots<br/>deletion is not instant billing or recovery cleanup"]:::warn
    B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7
    B8 --> B9
    B7 --> B10
```

### Diagram 53.7 — Service Bus peek-lock settlement, duplicate detection and dead-letter contract

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
M1["1. AzureServiceBusAdapter validates namespace and bounded allowlist<br/>only orders-outbox and notifications-dispatch approved locally"]:::step
    M2["2. send validates bytes, 256 KiB ceiling, identifiers and properties<br/>Bearer token acquired for servicebus audience before transport call"]:::security
    M3["3. Default FailClosedServiceBusTransport raises CloudExecutionBlocked<br/>injected fake broker implements send, peek-lock and settle"]:::warn
    M4["4. receive peek-locks 1-32 messages with timeout 0-60 seconds<br/>lock token and message id required, duplicate lock tokens rejected"]:::data
    M5["5. Track lock by queue and lock token with locked_until timestamp<br/>delivery count must stay within bounded max_delivery_count"]:::security
    M6["6. complete removes message after explicit settlement<br/>settlement with stale or unrelated lock is rejected"]:::data
    M7["7. abandon releases lock so fake broker increments delivery count<br/>duplicate settlement after completion is rejected"]:::data
    M8["8. dead_letter requires single-line reason and description<br/>message moves to fake dead-letter collection for audit"]:::data
    M9["9. Lock expiry returns provider status 410 and clears tracked lock<br/>delivery count overflow returns 410 before processing"]:::warn
    M10["10. Peek-lock is not Kafka offset commit or exactly-once semantics<br/>real Service Bus AMQP/REST transport and Azure broker NOT EXECUTED"]:::warn
    M1 --> M2 --> M3
    M2 --> M4 --> M5
    M5 --> M6
    M5 --> M7
    M5 --> M8
    M6 --> M9
    M7 --> M9
    M8 --> M10
    M9 --> M10
```

### Diagram 53.8 — Observability sanitization, Azure Monitor mapping, alerts and budget guardrails

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
O1["1. TelemetryEvent accepts kind log metric or trace<br/>timezone-aware timestamp and optional W3C trace/span identifiers"]:::step
    O2["2. Validate event name and trace_id 32 hex and span_id 16 hex<br/>invalid kind, cardinality, nested values or NaN rejected"]:::security
    O3["3. Sanitize at most 32 attributes with bounded key syntax<br/>sensitive key fragments replaced by REDACTED"]:::security
    O4["4. Redact JWT, Bearer tokens, key-value secrets, emails and truncate long strings<br/>only str, int, finite float and bool scalar values survive"]:::verify
    O5["5. AzureMonitorObservabilityAdapter emits sanitized envelope to injected sink<br/>provider azure-monitor and transport contract is a candidate"]:::data
    O6["6. Terraform Log Analytics workspace with PerGB2018 and daily quota cap<br/>local authentication disabled, retention 30-90 days"]:::data
    O7["7. Application Insights web workspace-based, daily cap and IP masking<br/>public internet ingestion and query enabled as documented lab exception"]:::warn
    O8["8. Action group email plus three metric alerts<br/>PostgreSQL CPU 80 percent, Service Bus DLQ greater than 0, Storage availability below 99.9"]:::data
    O9["9. PostgreSQL diagnostic setting sends PostgreSQLLogs and AllMetrics<br/>real metric namespaces and diagnostic categories remain candidate"]:::verify
    O10["10. Monthly consumption budget with 50 80 100 percent notifications<br/>budget alerts do not prevent spend and zero cost is never claimed"]:::warn
    O1 --> O2 --> O3 --> O4 --> O5
    O6 --> O7
    O7 --> O8
    O8 --> O9
    O6 --> O10
    O8 --> O10
    O5 --> O10
```

### Diagram 53.9 — Offline validation pipeline and documentation/evidence gates

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
V1["1. Python syntax compile without bytecode and bash -n runner check<br/>terraform fmt -check -recursive on Azure root"]:::step
    V2["2. Project scanner over package and Azure root<br/>26 text files scanned, no secrets, markers, suppressions or residue"]:::security
    V3["3. Python unittest discovery: 17 contract and static tests<br/>fake transports only, deterministic clocks, no Azure SDK"]:::verify
    V4["4. Terraform init -backend=false with temporary TF_DATA_DIR<br/>pinned provider copied or fetched; no backend configured or cloud call"]:::security
    V5["5. Terraform validate and terraform test with mock_provider azurerm<br/>13 runs pass including negative environment/budget/date cases"]:::verify
    V6["6. Existing Terraform structure validator and secret-scan gates<br/>no AWS/Terraform cloud plan apply or destroy"]:::step
    V7["7. Provider-neutral imports, fixture honesty and fail-closed default transports<br/>IMDS, Blob and Service Bus default calls raise CloudExecutionBlocked"]:::security
    V8["8. Exact reference validation: 27 full-file sections and 10 Mermaid diagrams<br/>required disclosures, table widths, residue checks and map pointer 54"]:::verify
    V9["9. Mermaid render check via mmdc into temporary output only<br/>temporary artifacts removed after rendering"]:::data
    V10["10. No Azure, AWS or GCP cloud call; no cloud credential or account used<br/>all cloud-only steps remain NOT EXECUTED"]:::warn
    V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7 --> V8 --> V9 --> V10
```

### Diagram 53.10 — Documented cloud-only serial sequence and future apply/update protocol

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Human approval gate: subscription GUID, tenant GUID, region, budget, identity, timeout-bound expiry and teardown owner"]:::security
    C2["2. Confirm reference 44 and 45 and 46 and 52 AWS primary-track gates as required by human plan"]:::step
    C3["3. Separate approved Azure state resource group, storage account/container and RBAC are manually verified"]:::security
    C4["4. Copy examples to untracked backend.hcl and terraform.tfvars; replace values with approved inputs"]:::security
    C5["5. terraform init -backend-config=backend.hcl and terraform plan -out=azure-dev.tfplan; review and estimate cost"]:::step
    C6["6. Typed human approval for exact reviewed plan and budget; no apply from stale or unreviewed plan"]:::security
    C7["7. Apply the reviewed plan only; capture outputs and synthetic smoke evidence from private approved workload"]:::data
    C8["8. Document actual evidence in reference 53 and map row 53 only after real execution output exists"]:::verify
    C9["9. Produce destroy plan, require typed teardown approval, apply reviewed destroy plan and preserve state/evidence"]:::security
    C10["10. Independent residual check includes soft-delete, backups, RBAC and billing lag; zero cost never claimed"]:::warn
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8 --> C9 --> C10
    C1 --> C10
```


## Component-by-component comparison

### Candidate Azure mapping versus AWS reference and non-equivalences

| Capability | AWS reference track | Candidate Azure service | Azure Terraform resources | Portable adapter/contract | Documented non-equivalences / status |
|---|---|---|---|---|---|
| Object storage | Amazon S3 primary buckets for invoice documents/audit archive | `Azure Blob Storage` StorageV2/LRS, private endpoint, Entra OAuth only | `azurerm_storage_account.this`, `azurerm_storage_container.invoice_documents`, `azurerm_storage_container.audit_archive`, `azurerm_private_endpoint.blob`, `azurerm_storage_management_policy.disposable_lifecycle` | `AzureBlobStorageAdapter`; bearer-only Bearer token auth, SHA-256 metadata verified on read-back, relative key validation | Candidate only. S3 bucket policies, Object Lock, presigned URLs, event notifications and storage classes differ from Blob containers, immutability, SAS/user delegation and access tiers. Blob REST version `2021-12-02` is fake-transport-tested only; lifecycle expiration is not instant billing cleanup. |
| Messaging | Amazon SQS + SNS optional comparison; Confluent/Kafka remains primary streaming contract | `Azure Service Bus` Premium queues/topic/subscriptions, private endpoint, local/SAS auth disabled | `azurerm_servicebus_namespace.this`, two queues (`orders-outbox`, `notifications-dispatch`), topic `ecommerce-events`, two subscriptions (`catalog-projection`, `order-audit`), `azurerm_private_endpoint.servicebus` | `AzureServiceBusAdapter` with `ServiceBusConfig`; allowlist, bounded body/properties, peek-lock and explicit complete/abandon/dead-letter | Candidate only. SQS visibility timeout/long polling differs from Service Bus lock duration/receiver timeout; subscriptions/filters differ from SNS/EventBridge; Premium is required for private endpoints and changes SKU/cost; settlement is not Kafka offset/compaction or exactly-once semantics. No real AMQP/REST broker transport is bundled. |
| Identity | AWS IAM roles plus GitHub OIDC federation | `Microsoft Entra ID` user-assigned `managed identity`, GitHub OIDC federated credential, scoped RBAC | `azurerm_user_assigned_identity.service` (four: catalog, orders, invoices, audit), `azurerm_user_assigned_identity.deployment`, `azurerm_federated_identity_credential.deployment`, nine `azurerm_role_assignment` resources | `AzureManagedIdentityTokenProvider`; `IMDS` `169.254.169.254`, api-version `2018-02-01`, bearer token cache/refresh skew, `repr` redaction | Candidate only. IAM trust/role sessions are not Entra federated credentials, conditional access or `IMDS`; RBAC role definitions/scopes are not IAM JSON statements and built-in names must be verified in an approved tenant; PostgreSQL Entra administrator is separate from workload identities. No Keycloak/Cognito/BFF user-flow replacement. |
| Observability | CloudWatch Logs/Metrics/Alarms + X-Ray + OTel Collector | `Azure Monitor` + `Log Analytics` workspace + `Application Insights` + OTel/App Insights export candidate | `azurerm_log_analytics_workspace.this`, `azurerm_application_insights.this`, `azurerm_monitor_action_group.this`, three metric alerts, `azurerm_monitor_diagnostic_setting.postgres_logs`, `azurerm_consumption_budget_resource_group.this` | `AzureMonitorObservabilityAdapter`; bounded attributes, sensitive-key/email/Bearer/JWT redaction, injected telemetry sink | Candidate only. CloudWatch Logs Insights is not KQL; metric namespaces/dimensions/alerts and action groups differ; X-Ray segments are not Application Insights dependency tracing; public App Insights ingestion/query is a documented lab exception, not private-network parity; no Grafana/Tempo/ELK replacement or alert-rule compatibility is claimed. |
| Relational | Amazon RDS/Aurora PostgreSQL | `Azure Database for PostgreSQL Flexible Server`, VNet-injected, Entra-only auth | `azurerm_postgresql_flexible_server.this`, `azurerm_postgresql_flexible_server_active_directory_administrator.this`, `azurerm_postgresql_flexible_server_database.service` for each database, `azurerm_private_dns_zone.postgres`, `azurerm_private_dns_zone_virtual_network_link.postgres` | SQL/JDBC contract unchanged; **no Azure SQL driver adapter is added**; Terraform maps `catalog` and `orders` databases | Candidate only. RDS parameter groups, Aurora storage/failover, IAM database auth and Performance Insights are not Flexible Server parameters, delegated networking, Entra auth and log categories; extensions/connection limits/zone redundancy/restore need verification; no cross-cloud replication or data migration exists; synthetic data only. |
| State/network isolation | `env/aws-dev/terraform.tfstate`, VPC `10.20.0.0/16`; optional CDK lab VPC `10.52.0.0/16` | Independent AzureRM state `env/azure-dev/terraform.tfstate`, VNet `10.53.0.0/16`, AzureRM backend Entra/OIDC | `backend.tf`, `backend.hcl.example`, `network.tf` (`10.53.0.0/16`, subnets `10.53.1.0/24`, `10.53.2.0/24`, `10.53.3.0/24`) | No shared state/adapter resource; fixture records `isolated_from_state_keys` and `isolated_from_cidrs` | Candidate isolation contract; backend bootstrap and real Azure state are NOT EXECUTED. `gcp-dev` state key `env/gcp-dev/terraform.tfstate` is reserved for reference `54` and never shared. |

### Terraform root resource and guardrail inventory (local/offline validated only)

| Area | Terraform resources/objects | Guardrail proven locally | Cloud status |
|---|---|---|---|
| Core/backend | `azurerm_resource_group.this`; `backend "azurerm"` with `key = "env/azure-dev/terraform.tfstate"`, `use_azuread_auth = true`, `use_oidc = true`; `provider "azurerm"` with `storage_use_azuread = true` and `prevent_deletion_if_contains_resources = true` | State key and VNet are isolated; no credentials/access keys embedded; backend example expects separate state RG/storage/container/subscription/tenant | **NOT EXECUTED** |
| Network | `azurerm_virtual_network.this`; `azurerm_subnet.postgres` delegated to `Microsoft.DBforPostgreSQL/flexibleServers`; `azurerm_subnet.private_endpoints` with `private_endpoint_network_policies = "NetworkSecurityGroupEnabled"`; `azurerm_subnet.services`; NSG plus three rules (PostgreSQL `5432`, Service Bus `5671`, deny `Internet` at priority `4000`); three private DNS zones and VNet links; private endpoints for Blob (`blob`) and Service Bus (`namespace`) | All subnets `default_outbound_access_enabled = false`; no `0.0.0.0/0`; no public IP/NAT; private DNS names `privatelink.postgres.database.azure.com`, `privatelink.blob.core.windows.net`, `privatelink.servicebus.windows.net` | **NOT EXECUTED** |
| Blob | `azurerm_storage_account.this` (`StorageV2`, `Standard`/`LRS`, TLS `TLS1_2`, HTTPS only, infrastructure encryption, versioning/change feed/delete retention 7 days, network default deny), `azurerm_storage_container.invoice_documents`, `azurerm_storage_container.audit_archive`, lifecycle policy deleting blobs/snapshots/versions after `blob_retention_days` | `public_network_access = "Disabled"`, `allow_nested_items_to_be_public = false`, `shared_access_key_enabled = false`, `default_to_oauth_authentication = true`, `local_user_enabled = false`, `cross_tenant_replication_enabled = false` | **NOT EXECUTED** |
| PostgreSQL | `azurerm_postgresql_flexible_server.this` (version allowlist 15/16/17, burstable `B_Standard_B1ms`/`B_Standard_B2s`, storage 32-128 GiB, auto-grow false, backup 7 days, geo-redundant backup false, zone `"1"`, system-assigned identity), Entra administrator, `azurerm_postgresql_flexible_server_database.service` with `for_each` over 1-8 unique names | `public_network_access_enabled = false`, delegated subnet + private DNS, `active_directory_auth_enabled = true`, `password_auth_enabled = false`; no static administrator password field | **NOT EXECUTED** |
| Service Bus | `azurerm_servicebus_namespace.this` Premium capacity 1 TLS `1.2`; queues `orders-outbox`, `notifications-dispatch`; topic `ecommerce-events`; subscriptions `catalog-projection`, `order-audit`; all bounded lock `PT30S`, TTL `P7D`, max delivery count 5, duplicate detection window `PT10M`, topic ordering false, DLQ on expiration/filter error | `local_auth_enabled = false`, `public_network_access_enabled = false`, private endpoint + private DNS, no SAS/local auth in adapter | **NOT EXECUTED** |
| Identity/RBAC | Four `azurerm_user_assigned_identity.service` (`catalog`, `orders`, `invoices`, `audit`); deployment identity; GitHub OIDC federated credential with `https://token.actions.githubusercontent.com`, subject `repo:<owner>/<repo>:environment:<name>`, audience `["api://AzureADTokenExchange"]`; 9 role assignments: 4x Monitoring Metrics Publisher on App Insights, orders Service Bus Data Sender on `orders-outbox`, audit Service Bus Data Receiver on `order-audit`, invoices/audit Storage Blob Data Contributor on their own containers, deployment `Reader` on resource group | No `Owner`/`Contributor`; no client secret/account key/admin password; principal type `ServicePrincipal`; `skip_service_principal_aad_check = true` is an explicit Azure API propagation setting, not a secret bypass | **NOT EXECUTED** |
| Observability/budget | `azurerm_log_analytics_workspace.this` (`PerGB2018`, retention 30-90 days, daily quota 1-5 GB, local auth disabled), `azurerm_application_insights.this` (`web`, workspace-based, daily cap 1-5 GB, IP masking, local auth disabled, public ingestion/query true), action group email, metric alerts for PostgreSQL `cpu_percent` > 80, Service Bus `DeadletteredMessages` > 0, Storage `Availability` < 99.9, diagnostic setting `PostgreSQLLogs` + `AllMetrics`, monthly budget `$1-$100` (default `$25`) with 50/80/100 percent email notifications | Daily ingestion caps, action group, three alerts and budget thresholds are static/mock validated; budget is a notification guard, not a hard spending stop; `application_insights_connection_string` output is marked `sensitive = true` | **NOT EXECUTED** |
| Tags/variables | `locals.common_tags`: `env`, `owner`, `purpose`, `expiry`, `iac-owner = "terraform-azure"`, `data-class`, `cost-center`, `track = "azure-portability-disposable"`; variables validate environment `azure-dev`, `data_class = synthetic`, region allowlist `eastus`, `westus2`, `westus3`, `westeurope`, `northeurope`; private `10.x.0.0/16`, lowercase suffix, GUIDs, OIDC subject shape, budget date `YYYY-MM-01T00:00:00Z` (RFC3339), expiry date shape | 13 mock runs include default guardrails, bounded override and 11 negative validation cases (`production`, non-synthetic, unapproved region, budget 1000, unapproved SKU, public/non-isolated CIDR, duplicate/invalid DB names, broad branch OIDC subject, malformed expiry, non-first-day budget timestamp, malformed admin object ID) | **NOT EXECUTED** |

### Portable contract and adapter comparison

| Port/record | Adapter/implementation | Local fake-transport coverage | Boundary / fail-closed rule | Cloud status |
|---|---|---|---|---|
| `ObjectStoragePort`, `StoredObject` | `AzureBlobStorageAdapter` | PUT/GET/DELETE round-trip, bearer header, SHA-256 metadata, version/ETag, unsafe key rejection, reserved metadata rejection, integrity mismatch, provider 403, non-bearer/expired token rejection, default transport blocked | `account_name` 3-24 lowercase alphanumerics, container pattern, key relative POSIX path up to 1024 chars, metadata <=16 entries/256 chars, no SAS/account-key path, default `FailClosedHttpTransport` | **NOT EXECUTED** against Azure |
| `MessageBusPort`, `ReceivedMessage`, `ServiceBusConfig` | `AzureServiceBusAdapter` | send/receive/complete, allowlist rejection, size/property validation, abandon redelivery count increment, lock expiry HTTP 410, duplicate settlement rejection, dead-letter reason/description, delivery-count overflow, bearer-only and default transport blocked | namespace pattern, allowed queues <=32, lock 5-300s, max delivery 1-10, body 1-256 KiB, properties <=64 entries, settlement only for locks tracked by this adapter, default `FailClosedServiceBusTransport` | **NOT EXECUTED** against Azure |
| `TokenProvider`, `AccessToken`, `IdentityDescriptor` | `AzureManagedIdentityTokenProvider` | configured `client_id` query, system-assigned omission, `Metadata: true`, api-version `2018-02-01`, resource check, cache hit, refresh after refresh skew, `repr` token exclusion, invalid/expired/mismatched JSON payloads, configuration guards, default transport blocked | fixed `IMDS` endpoint only, api-version only `2018-02-01`, refresh skew 0-3600s, timeout 0-10s, https resource URI, token type `Bearer`, future expiry, no token in error message | **NOT EXECUTED** against Azure |
| `TelemetryPort`, `TelemetryEvent` | `AzureMonitorObservabilityAdapter` | log/metric/trace envelope mapping, service/environment/workspace/App Insights fields, timestamp/trace/span validation, attribute count/key/value type checks, sensitive-key/email/Bearer/JWT/key-value redaction, long value truncation, invalid config/environment rejection | service/workspace/App Insights names bounded, environment only `azure-dev`, sink required, max attributes 1-64, value length 32-4096, no embedded connection string, injected sink required | **NOT EXECUTED** against Azure |
| Fixture/status contract | `fixtures/azure_portability_contract.json` | Fixture parsed and asserted by unit test and validator: schema/version/provider/environment/state/network/status/capabilities/non-equivalence count/cloud procedure ids and statuses | `cloud_actions = NOT EXECUTED`, `cloud_verified = false`, `feature_parity_claimed = false`, `cross_cloud_equivalence_claimed = false`, `zero_cost_claimed = false`; six procedure ids all `NOT EXECUTED` | **NOT EXECUTED** |

### Network, private DNS and identity matrix

| Control | Planned value | Validation performed locally | Risk / limitation before cloud apply |
|---|---|---|---|
| VNet address space | `10.53.0.0/16`, derived subnets `10.53.1.0/24` (PostgreSQL), `10.53.2.0/24` (private endpoints), `10.53.3.0/24` (services) | Variable regex requires private `10.x.../16`; mock test asserts VNet/subnet outputs; fixture records isolation from `10.20.0.0/16` and `10.52.0.0/16` | Not a subnet-overlap discovery check against a real existing Azure network; approved subscription must be clean/peered deliberately. |
| Public data-plane exposure | PostgreSQL, Blob and Service Bus all private/public-access disabled | Static guardrails + mock outputs + fixture; network NSG denies Internet and has no `0.0.0.0/0` | Real Azure private endpoint/DNS approval and subnet delegation/quota behavior are not tested; App Insights public ingestion/query is an explicit lab exception. |
| Private DNS | Three zones linked to VNet with `registration_enabled = false`; private endpoint DNS zone groups for Blob and Service Bus | Static validator checks zone names, links and endpoints | DNS resolution from approved workload must be smoke-tested after real apply; no cloud DNS lookup was performed. |
| PostgreSQL auth | Entra-only (`active_directory_auth_enabled = true`, `password_auth_enabled = false`), Entra administrator inputs required | Static guardrails + negative `postgres_admin_object_id` test; no static password field | Administrator object/principal must exist in approved tenant; service workload DB role grants are application/DB-owner work not created by Terraform; SQL/JDBC URL and driver integration not changed. |
| Blob auth | `shared_access_key_enabled = false`, `default_to_oauth_authentication = true`, `local_user_enabled = false`, `storage_use_azuread = true` | Static guardrails + mock outputs; adapter rejects non-bearer and SAS-like token types; no `sig=` query in fake transport tests | Container-level RBAC propagation can lag; workload identity needs network path to private endpoint and DNS; live OAuth token flow NOT EXECUTED. |
| Service Bus auth | `local_auth_enabled = false`, Premium private endpoint, TLS `1.2`; adapter requires Entra bearer token | Static guardrails + mock outputs; non-bearer/expired token tests; default broker transport blocked | Real AMQP/REST data-plane client is not included; role assignments and namespace SKU/private endpoint availability are candidate until approved plan/apply/smoke. |
| GitHub OIDC/deployment | Federated credential subject must match `repo:<owner>/<repo>:environment:<name>`; audience `api://AzureADTokenExchange`; deployment identity only `Reader` on RG | Negative branch-subject test; static role count and no Owner/Contributor; backend uses `use_oidc = true` | GitHub environment protection/approval, Azure federated credential audience/issuer behavior, state backend RBAC and workflow permissions must be configured and verified in approved tenant. |
| Expiry/budget | `expiry` date shape `YYYY-MM-DD`; monthly budget `$1-$100`, notifications 50/80/100 percent; `budget_start_date` first-of-month RFC3339 UTC | 13 mock runs include budget cap/start-date negatives; validator checks thresholds | `expiry` is not proven future by Terraform; budget is notification-only and can lag; human approval and teardown owner are mandatory. |

### Serial apply and future documentation-update protocol (NOT EXECUTED)

| Serial step | Exact action to take when human later approves | Gate/verification before moving on | Documentation action after real execution | Current status |
|---:|---|---|---|---|
| 1 | Confirm human approval record: subscription GUID, tenant GUID, allowlisted region, monthly budget and alert email, GitHub OIDC subject, separate state backend RG/storage/container/subscription/tenant, synthetic data only, future expiry and teardown owner; confirm reference 44/45/46/52 AWS gates as required by human. | Written approval with named owner and budget; no secrets committed; values fit `variables.tf` allowlists. | Record approval reference and date in doc 53 cloud evidence; never record secret values. | **NOT EXECUTED** |
| 2 | Separately create/verify approved Azure state resource group, storage account/container and least-privilege RBAC for Terraform state access using approved Entra/OIDC identity. | State storage private/hardened as approved; backend path is separate from AWS/GCP/bootstrap; backup/versioning/retention understood. | Record backend resource identifiers/metadata only, not keys. | **NOT EXECUTED** |
| 3 | Copy `backend.hcl.example` to ignored `backend.hcl` and `terraform.tfvars.example` to ignored `terraform.tfvars`; replace example values with approved values; ensure Git ignores both. | `git status --short` shows neither file; no `.tfstate`/`.tfplan` tracked; `data_class = synthetic`, budget bounded, expiry future. | Do not commit ignored files; record redacted variable summary only. | **NOT EXECUTED** |
| 4 | From `05_INFRASTRUCTURE/terraform/environments/azure-dev/`, authenticate with approved OIDC/workload identity and run `terraform init -backend-config=backend.hcl -input=false`. | Backend initializes into `env/azure-dev/terraform.tfstate`; provider 5.16.0 matches lockfile; no other cloud state touched. | Record init output/state-key confirmation. | **NOT EXECUTED** |
| 5 | Run `terraform plan -var-file=terraform.tfvars -out=azure-dev.tfplan`, then review plan (resource counts, private endpoints, RBAC, alerts, budget) and estimate cost. | Plan is saved, digest recorded, no unexpected public access or broad role; cost/budget accepted by human. | Record plan summary/digest and cost review, not secrets. | **NOT EXECUTED** |
| 6 | Obtain typed human approval for the exact reviewed plan and budget; only then run `terraform apply azure-dev.tfplan` (never apply an unreviewed saved plan or auto-approve blindly). | Approval ties to plan digest; apply output captured; no manual drift creation. | Record apply output digest/evidence and actual resource inventory. | **NOT EXECUTED** |
| 7 | From an approved private Azure workload with assigned managed identity, smoke-test `IMDS` token acquisition, Blob put/get/delete with synthetic data, Service Bus send/peek-lock/complete or dead-letter with synthetic messages, and sanitized telemetry export via an approved OTel/App Insights path. | All traffic private where required; synthetic data only; tokens not printed; no real secrets/PII; notes about App Insights public-ingestion lab exception. | Record exact smoke outputs/digests and adapters used; if a real transport is not yet implemented, state that and keep runtime adapter smoke NOT EXECUTED. | **NOT EXECUTED** |
| 8 | Produce destroy plan: `terraform plan -destroy -var-file=terraform.tfvars -out=azure-destroy.tfplan`; review; require typed teardown approval; apply only that reviewed destroy plan. | Destroy output captured; state backend and evidence preserved (not destroyed with lab unless separately approved). | Record destroy output digest/date and preserved backend/evidence paths. | **NOT EXECUTED** |
| 9 | Run independent residual check outside Terraform for soft-deleted Blob/PostgreSQL/Service Bus recovery windows, backups/snapshots, private DNS links/NICs/disks, role assignments, Log Analytics/App Insights retention, budgets, resource groups and billing lag. | Residual report names owner, expected billing/manual action and confirms cleanup status; never says zero cost. | Record residual report and open manual items; update map row `53` honest status. | **NOT EXECUTED** |

**Rule for this document:** while any row above is `NOT EXECUTED`, this file and the map must say `NOT EXECUTED`. Only after real outputs exist may the specific evidence row move to executed, with command/output digest and any discovered deviations recorded truthfully. Do not rewrite earlier references `01`–`52` or optional `51A`.

## Complete file contents

### Complete file tree with status markers

```text
05_INFRASTRUCTURE/terraform/environments/azure-dev/                              # Azure Terraform environment root (reference 53)
├── .terraform.lock.hcl                 # NEW (ref 53) pinned azurerm 5.16.0 provider checksums
├── README.md                           # NEW (ref 53) candidate mapping, guardrails, offline/cloud procedure
├── backend.hcl.example                 # NEW (ref 53) example separate state backend config
├── backend.tf                          # NEW (ref 53) azurerm backend, isolated state key + Entra/OIDC
├── data.tf                             # NEW (ref 53) Blob Storage + PostgreSQL Flexible Server
├── identity.tf                         # NEW (ref 53) managed identities, GitHub OIDC, scoped RBAC
├── locals.tf                           # NEW (ref 53) tags, naming, subnet and guardrail locals
├── messaging.tf                        # NEW (ref 53) Service Bus Premium queues/topic/subscriptions
├── network.tf                          # NEW (ref 53) VNet, subnets, NSG, private DNS, endpoints
├── observability.tf                    # NEW (ref 53) Log Analytics, App Insights, alerts, diagnostics, budget
├── outputs.tf                          # NEW (ref 53) contract/guardrail outputs
├── providers.tf                        # NEW (ref 53) azurerm provider, Entra storage auth, delete protection
├── terraform.tfvars.example            # NEW (ref 53) safe example values (ignored copy is terraform.tfvars)
├── tests/
│   └── azure_plan.tftest.hcl           # NEW (ref 53) 13 mock-provider plan/validation runs
├── variables.tf                        # NEW (ref 53) validated inputs and allowlists
└── versions.tf                         # NEW (ref 53) Terraform/provider version pins

04_APPLICATION/ecommerce-platform/platform/azure-portability/                             # portable ports + candidate Azure adapters (reference 53)
├── .gitignore                          # NEW (ref 53) Python cache ignore
├── README.md                           # NEW (ref 53) package guide and honesty/non-equivalence notes
├── fixtures/
│   └── azure_portability_contract.json # NEW (ref 53) machine-readable mapping/non-equivalences/status
├── scripts/
│   ├── run-local-validation.sh         # NEW (ref 53) offline 8-stage validation runner
│   ├── scan_project.py                 # NEW (ref 53) secret/marker/suppression/state scanner
│   └── verify_reference_53.py          # NEW (ref 53) exact doc/Mermaid/Terraform/fixture/map validator
├── src/
│   └── azure_portability/
│       ├── __init__.py                 # NEW (ref 53) package exports
│       ├── azure_adapters.py           # NEW (ref 53) candidate Azure adapters with injected transports
│       ├── contracts.py                # NEW (ref 53) provider-neutral protocols/dataclasses
│       └── guardrails.py               # NEW (ref 53) fail-closed transport, redaction, validation
└── tests/
    └── test_azure_portability.py       # NEW (ref 53) 17 offline contract/static tests

04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md
                                        # UPDATED (tracker only in this turn; status/progress/log/pointer)
04_APPLICATION/ecommerce-platform/docs/53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md
                                        # NEW (this complete reference; not self-listed as a File section)
```

### Complete file-purpose table

| # | Status | Workspace-relative full path | Application-relative path (where under app repo) | Purpose |
|---:|---|---|---|---|
| 1 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/.terraform.lock.hcl` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/.terraform.lock.hcl` | Pinned Terraform provider lockfile: `hashicorp/azurerm` 5.16.0 with registry, version, `h1:` and multi-platform `zh:` checksums. |
| 2 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/README.md` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/README.md` | Azure Terraform root guide: candidate mapping, isolation/safety guardrails, offline validation commands and documented cloud-only procedure that is NOT EXECUTED. |
| 3 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/backend.hcl.example` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/backend.hcl.example` | Example AzureRM remote-state backend settings for an approved separate state resource group, storage account, container, subscription and tenant; the real `backend.hcl` stays untracked. |
| 4 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/backend.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/backend.tf` | AzureRM backend declaration with isolated state key `env/azure-dev/terraform.tfstate`, Entra data-plane auth and GitHub OIDC auth; never shares AWS/GCP state. |
| 5 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/data.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/data.tf` | Private Blob Storage account/containers/lifecycle, Entra-only VNet-injected PostgreSQL Flexible Server, administrator and bounded service databases. |
| 6 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/identity.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/identity.tf` | Four service user-assigned managed identities plus deployment identity, GitHub OIDC federated credential and nine scoped RBAC role assignments. |
| 7 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/locals.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/locals.tf` | Name prefix, service allowlist, required common tags, subnet derivation and central private/Entra/budget guardrail values. |
| 8 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/messaging.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/messaging.tf` | Premium private Service Bus namespace with allowlisted queues, topic and subscriptions, bounded locks, TTL, duplicate detection and dead-lettering. |
| 9 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/network.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/network.tf` | Isolated VNet `10.53.0.0/16`, three private subnets, NSG allow/deny rules, three private DNS zones/links and Blob/Service Bus private endpoints. |
| 10 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/observability.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/observability.tf` | Bounded Log Analytics workspace, Application Insights, action group, three metric alerts, PostgreSQL diagnostic setting and monthly budget notifications at 50/80/100 percent. |
| 11 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/outputs.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/outputs.tf` | Non-secret contract outputs proving privacy/auth/isolation/tag guardrails; sensitive Application Insights connection-string output is marked `sensitive = true`. |
| 12 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/providers.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/providers.tf` | Pinned `azurerm` provider configuration using Entra storage data-plane auth and deletion protection for non-empty resource groups; no embedded credentials. |
| 13 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/terraform.tfvars.example` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/terraform.tfvars.example` | Safe example values for `azure-dev` with synthetic data, allowlisted region, fixed GUID zeros, bounded sizing/budget and no secret fields; copied only to ignored `terraform.tfvars`. |
| 14 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/tests/azure_plan.tftest.hcl` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/tests/azure_plan.tftest.hcl` | Offline `mock_provider "azurerm" {}` plan tests: default private/Entra/budget behavior, bounded override and eleven negative validation cases (13 runs). |
| 15 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/variables.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/variables.tf` | Validated inputs for environment, GUIDs, region allowlist, naming, tags, synthetic data, expiry, VNet, PostgreSQL sizing/version/databases/admin, GitHub OIDC subject, email, budget/date, retention, ingestion caps and Blob lifecycle. |
| 16 | NEW | `05_INFRASTRUCTURE/terraform/environments/azure-dev/versions.tf` | `../05_INFRASTRUCTURE/terraform/environments/azure-dev/versions.tf` | Terraform version constraint and exact `hashicorp/azurerm = 5.16.0` provider requirement. |
| 17 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/.gitignore` | `platform/azure-portability/.gitignore` | Ignores local Python bytecode caches for the portability package. |
| 18 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/README.md` | `platform/azure-portability/README.md` | Adapter package guide: candidate mapping, non-equivalences, contracts/tests, offline runner and cloud-only NOT EXECUTED procedure. |
| 19 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/fixtures/azure_portability_contract.json` | `platform/azure-portability/fixtures/azure_portability_contract.json` | Machine-readable capability/non-equivalence/state-isolation fixture with honest status flags and six `NOT EXECUTED` cloud-only procedures. |
| 20 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/run-local-validation.sh` | `platform/azure-portability/scripts/run-local-validation.sh` | Eight-stage offline runner: syntax/fmt, scan, Python tests, Terraform init(-backend=false)/validate/mock-test, existing structure/secret gates, fixture/port checks, fail-closed transport proof and reference doc/map validation. |
| 21 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/scan_project.py` | `platform/azure-portability/scripts/scan_project.py` | Offline scanner for hardcoded secret patterns, state/plan/secret files, task markers and lint/type suppressions in the package and Azure Terraform root. |
| 22 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/verify_reference_53.py` | `platform/azure-portability/scripts/verify_reference_53.py` | Offline validator for exact doc file sections, required headings/disclosures, 10 numbered Mermaid diagrams, Terraform guardrails/isolation, fixture honesty, cache/state hygiene and service-map row/pointer invariants. |
| 23 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/src/azure_portability/__init__.py` | `platform/azure-portability/src/azure_portability/__init__.py` | Package exports for portable contracts/errors/records; no live transport is bundled. |
| 24 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/src/azure_portability/azure_adapters.py` | `platform/azure-portability/src/azure_portability/azure_adapters.py` | Candidate Azure adapters for IMDS managed-identity tokens, Blob REST wire contract, Service Bus peek-lock settlement and redacted Azure Monitor/OTel envelopes, all behind injected transports or fail-closed defaults. |
| 25 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/src/azure_portability/contracts.py` | `platform/azure-portability/src/azure_portability/contracts.py` | Provider-neutral protocols and immutable data records for object storage, messaging, token/identity and telemetry, with token text excluded from `repr`. |
| 26 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/src/azure_portability/guardrails.py` | `platform/azure-portability/src/azure_portability/guardrails.py` | Fail-closed default HTTP transport, telemetry attribute/cardinality sanitization and redaction patterns, identifier validation and resource constants. |
| 27 | NEW | `04_APPLICATION/ecommerce-platform/platform/azure-portability/tests/test_azure_portability.py` | `platform/azure-portability/tests/test_azure_portability.py` | 17 offline contract/static tests: token request/cache/refresh/error paths, Blob round-trip/integrity/validation, Service Bus settlement/locks/DLQ, telemetry redaction/validation, fixture honesty and Terraform static guardrails. |
| 28 | UPDATED | `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | `docs/SERVICE_REFERENCE_MAP.md` | Tracker-only update: row `53` local validated/cloud NOT EXECUTED, status/progress/queue/log/evidence and pointer `54`; existing rows `01`–`52` and `51A` preserved. |

### File 1 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/.terraform.lock.hcl` — NEW (file 1 of 27 for reference 53)

Pinned Terraform provider lockfile: `hashicorp/azurerm` 5.16.0 with registry, version, `h1:` and multi-platform `zh:` checksums.

````hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/azurerm" {
  version     = "5.16.0"
  constraints = "5.16.0"
  hashes = [
    "h1:wkoV9nFfR2lnslVtAf3BrKr4jw8Fc5rJwk0Yi2d2zmU=",
    "zh:00ce79448baa899f9468bbf1dbf213457f58343337a81e94d5050740ba479aa1",
    "zh:013bcf46cc8963c82624a9608bcf0184ef8f8dd696d646de6462e5614bd78bc5",
    "zh:2229ff9b141d69500bae5a90c04ba16b3a6571601c27656916f0b0781db28e2a",
    "zh:67a8fc54ae71dddb719a54a7e6be9f5207d56b04aca6c443f7da2872d63015c7",
    "zh:6a8d92eb894d3d35ee6023a6176db50512669146ba37abfe2e3d383855471a94",
    "zh:6f95ecf8a391eeafb0f45f5340e9c889bae7351938a9fc33154b05f71528e787",
    "zh:78d5eefdd9e494defcb3c68d282b8f96630502cac21d1ea161f53cfe9bb483b3",
    "zh:8071e22e793aa7555692fd446f04f124ac681da8c9300955e415305561e9687a",
    "zh:947a501623e4fb2eb690d038cd2eae6196ac43d7a580c383b901f8d42256966d",
    "zh:b7ecd73aa1ac210712cfe183ab4eded9ae5f0de6fca4478c599da981e4ad4f18",
    "zh:be29745b6f7a36aebf4c9012d591e4431e5dffe67a194d6193f0f505a5407839",
    "zh:ee6d38cb6b50ff3631cd5418ab054855821790e7f9bfbd7afb6331236a99893b",
  ]
}
````

### File 2 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/README.md` — NEW (file 2 of 27 for reference 53)

Azure Terraform root guide: candidate mapping, isolation/safety guardrails, offline validation commands and documented cloud-only procedure that is NOT EXECUTED.

````markdown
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
````

### File 3 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/backend.hcl.example` — NEW (file 3 of 27 for reference 53)

Example AzureRM remote-state backend settings for an approved separate state resource group, storage account, container, subscription and tenant; the real `backend.hcl` stays untracked.

````hcl
# Copy to backend.hcl (ignored by Git) after a separate approved Azure state
# resource group and storage container exist. Keep state independent from AWS
# (never use env/aws-dev/terraform.tfstate in this backend).
resource_group_name  = "REPLACE_WITH_APPROVED_STATE_RESOURCE_GROUP"
storage_account_name = "REPLACE_WITH_APPROVED_STATE_STORAGE_ACCOUNT"
container_name       = "REPLACE_WITH_APPROVED_STATE_CONTAINER"
subscription_id      = "00000000-0000-0000-0000-000000000000"
tenant_id            = "00000000-0000-0000-0000-000000000000"
````

### File 4 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/backend.tf` — NEW (file 4 of 27 for reference 53)

AzureRM backend declaration with isolated state key `env/azure-dev/terraform.tfstate`, Entra data-plane auth and GitHub OIDC auth; never shares AWS/GCP state.

````hcl
terraform {
  backend "azurerm" {
    key              = "env/azure-dev/terraform.tfstate"
    use_azuread_auth = true
    use_oidc         = true
  }
}
````

### File 5 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/data.tf` — NEW (file 5 of 27 for reference 53)

Private Blob Storage account/containers/lifecycle, Entra-only VNet-injected PostgreSQL Flexible Server, administrator and bounded service databases.

````hcl
resource "azurerm_storage_account" "this" {
  name                              = local.storage_name
  resource_group_name               = azurerm_resource_group.this.name
  location                          = azurerm_resource_group.this.location
  account_tier                      = "Standard"
  account_replication_type          = "LRS"
  account_kind                      = "StorageV2"
  min_tls_version                   = local.guardrails.storage_min_tls_version
  https_traffic_only_enabled        = local.guardrails.storage_https_only
  public_network_access             = local.guardrails.storage_public_network_access
  allow_nested_items_to_be_public   = false
  shared_access_key_enabled         = local.guardrails.storage_shared_access_key_enabled
  default_to_oauth_authentication   = true
  local_user_enabled                = false
  cross_tenant_replication_enabled  = false
  infrastructure_encryption_enabled = true
  tags                              = local.common_tags

  blob_properties {
    versioning_enabled            = true
    change_feed_enabled           = true
    change_feed_retention_in_days = var.blob_retention_days

    container_delete_retention_policy {
      days = 7
    }

    delete_retention_policy {
      days = 7
    }
  }

  network_rules {
    default_action = "Deny"
    bypass         = ["None"]
  }
}

resource "azurerm_storage_container" "invoice_documents" {
  name                  = "invoice-documents"
  storage_account_id    = azurerm_storage_account.this.id
  container_access_type = "private"
}

resource "azurerm_storage_container" "audit_archive" {
  name                  = "audit-archive"
  storage_account_id    = azurerm_storage_account.this.id
  container_access_type = "private"
}

resource "azurerm_storage_management_policy" "disposable_lifecycle" {
  storage_account_id = azurerm_storage_account.this.id

  rule {
    name    = "expire-disposable-object-versions"
    enabled = true

    filters {
      prefix_match = ["invoices/", "quarantine/", "audit/"]
      blob_types   = ["blockBlob"]
    }

    actions {
      base_blob {
        delete_after_days_since_modification_greater_than = var.blob_retention_days
      }

      snapshot {
        delete_after_days_since_creation_greater_than = var.blob_retention_days
      }

      version {
        delete_after_days_since_creation = var.blob_retention_days
      }
    }
  }
}

resource "azurerm_postgresql_flexible_server" "this" {
  name                          = "psql-${local.name_prefix}"
  resource_group_name           = azurerm_resource_group.this.name
  location                      = azurerm_resource_group.this.location
  version                       = var.postgres_version
  sku_name                      = var.postgres_sku_name
  storage_mb                    = var.postgres_storage_mb
  auto_grow_enabled             = false
  backup_retention_days         = 7
  geo_redundant_backup_enabled  = false
  public_network_access_enabled = local.guardrails.postgres_public_network_access_enabled
  delegated_subnet_id           = azurerm_subnet.postgres.id
  private_dns_zone_id           = azurerm_private_dns_zone.postgres.id
  zone                          = "1"
  tags                          = local.common_tags

  identity {
    type = "SystemAssigned"
  }

  authentication {
    active_directory_auth_enabled = local.guardrails.postgres_entra_auth_enabled
    password_auth_enabled         = local.guardrails.postgres_password_auth_enabled
    tenant_id                     = var.tenant_id
  }
}

resource "azurerm_postgresql_flexible_server_active_directory_administrator" "this" {
  resource_group_name = azurerm_resource_group.this.name
  server_name         = azurerm_postgresql_flexible_server.this.name
  tenant_id           = var.tenant_id
  object_id           = var.postgres_admin_object_id
  principal_name      = var.postgres_admin_principal_name
  principal_type      = var.postgres_admin_principal_type
}

resource "azurerm_postgresql_flexible_server_database" "service" {
  for_each  = toset(var.database_names)
  server_id = azurerm_postgresql_flexible_server.this.id
  name      = each.value
  charset   = "UTF8"
}
````

### File 6 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/identity.tf` — NEW (file 6 of 27 for reference 53)

Four service user-assigned managed identities plus deployment identity, GitHub OIDC federated credential and nine scoped RBAC role assignments.

````hcl
resource "azurerm_user_assigned_identity" "service" {
  for_each            = local.app_services
  name                = "id-${local.name_prefix}-${each.key}"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.common_tags
}

resource "azurerm_user_assigned_identity" "deployment" {
  name                = "id-${local.name_prefix}-deployment"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.common_tags
}

resource "azurerm_federated_identity_credential" "deployment" {
  name                      = "fic-${local.name_prefix}-github"
  user_assigned_identity_id = azurerm_user_assigned_identity.deployment.id
  issuer                    = "https://token.actions.githubusercontent.com"
  subject                   = var.github_oidc_subject
  audience                  = ["api://AzureADTokenExchange"]
}

resource "azurerm_role_assignment" "catalog_metrics_publisher" {
  scope                            = azurerm_application_insights.this.id
  role_definition_name             = "Monitoring Metrics Publisher"
  principal_id                     = azurerm_user_assigned_identity.service["catalog"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "orders_servicebus_sender" {
  scope                            = azurerm_servicebus_queue.orders_outbox.id
  role_definition_name             = "Azure Service Bus Data Sender"
  principal_id                     = azurerm_user_assigned_identity.service["orders"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "orders_metrics_publisher" {
  scope                            = azurerm_application_insights.this.id
  role_definition_name             = "Monitoring Metrics Publisher"
  principal_id                     = azurerm_user_assigned_identity.service["orders"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "invoices_blob_contributor" {
  scope                            = "${azurerm_storage_account.this.id}/blobServices/default/containers/${azurerm_storage_container.invoice_documents.name}"
  role_definition_name             = "Storage Blob Data Contributor"
  principal_id                     = azurerm_user_assigned_identity.service["invoices"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "invoices_metrics_publisher" {
  scope                            = azurerm_application_insights.this.id
  role_definition_name             = "Monitoring Metrics Publisher"
  principal_id                     = azurerm_user_assigned_identity.service["invoices"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "audit_servicebus_receiver" {
  scope                            = azurerm_servicebus_subscription.order_audit.id
  role_definition_name             = "Azure Service Bus Data Receiver"
  principal_id                     = azurerm_user_assigned_identity.service["audit"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "audit_blob_contributor" {
  scope                            = "${azurerm_storage_account.this.id}/blobServices/default/containers/${azurerm_storage_container.audit_archive.name}"
  role_definition_name             = "Storage Blob Data Contributor"
  principal_id                     = azurerm_user_assigned_identity.service["audit"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "audit_metrics_publisher" {
  scope                            = azurerm_application_insights.this.id
  role_definition_name             = "Monitoring Metrics Publisher"
  principal_id                     = azurerm_user_assigned_identity.service["audit"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "deployment_resource_group_reader" {
  scope                            = azurerm_resource_group.this.id
  role_definition_name             = "Reader"
  principal_id                     = azurerm_user_assigned_identity.deployment.principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}
````

### File 7 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/locals.tf` — NEW (file 7 of 27 for reference 53)

Name prefix, service allowlist, required common tags, subnet derivation and central private/Entra/budget guardrail values.

````hcl
locals {
  name_prefix  = "azpt-${var.environment}-${var.name_suffix}"
  storage_name = "${replace(local.name_prefix, "-", "")}st"
  app_services = toset(["catalog", "orders", "invoices", "audit"])

  common_tags = {
    env         = var.environment
    owner       = var.owner
    purpose     = "${var.project}-azure-portability-lab"
    expiry      = var.expiry
    iac-owner   = "terraform-azure"
    data-class  = var.data_class
    cost-center = var.cost_center
    track       = "azure-portability-disposable"
  }

  subnet_prefixes = {
    postgres          = cidrsubnet(var.vnet_cidr, 8, 1)
    private_endpoints = cidrsubnet(var.vnet_cidr, 8, 2)
    services          = cidrsubnet(var.vnet_cidr, 8, 3)
  }

  guardrails = {
    private_endpoint_count                 = 2
    private_dns_zone_count                 = 3
    metric_alert_count                     = 3
    managed_identity_count                 = length(local.app_services) + 1
    role_assignment_count                  = 9
    storage_public_network_access          = "Disabled"
    storage_shared_access_key_enabled      = false
    storage_https_only                     = true
    storage_min_tls_version                = "TLS1_2"
    servicebus_sku                         = "Premium"
    servicebus_public_network_access       = false
    servicebus_local_auth_enabled          = false
    servicebus_lock_duration               = "PT30S"
    servicebus_max_delivery_count          = 5
    postgres_public_network_access_enabled = false
    postgres_entra_auth_enabled            = true
    postgres_password_auth_enabled         = false
    monitoring_public_ingestion_enabled    = true
    blob_retention_days                    = var.blob_retention_days
    database_names                         = [for name in var.database_names : name]
  }
}
````

### File 8 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/messaging.tf` — NEW (file 8 of 27 for reference 53)

Premium private Service Bus namespace with allowlisted queues, topic and subscriptions, bounded locks, TTL, duplicate detection and dead-lettering.

````hcl
resource "azurerm_servicebus_namespace" "this" {
  name                          = "sb-${local.name_prefix}"
  resource_group_name           = azurerm_resource_group.this.name
  location                      = azurerm_resource_group.this.location
  sku                           = local.guardrails.servicebus_sku
  capacity                      = 1
  minimum_tls_version           = "1.2"
  local_auth_enabled            = local.guardrails.servicebus_local_auth_enabled
  public_network_access_enabled = local.guardrails.servicebus_public_network_access
  tags                          = local.common_tags
}

resource "azurerm_servicebus_queue" "orders_outbox" {
  name                                    = "orders-outbox"
  namespace_id                            = azurerm_servicebus_namespace.this.id
  lock_duration                           = local.guardrails.servicebus_lock_duration
  max_delivery_count                      = local.guardrails.servicebus_max_delivery_count
  dead_lettering_on_message_expiration    = true
  requires_duplicate_detection            = true
  duplicate_detection_history_time_window = "PT10M"
  default_message_ttl                     = "P7D"
  status                                  = "Active"
}

resource "azurerm_servicebus_queue" "notifications_dispatch" {
  name                                    = "notifications-dispatch"
  namespace_id                            = azurerm_servicebus_namespace.this.id
  lock_duration                           = local.guardrails.servicebus_lock_duration
  max_delivery_count                      = local.guardrails.servicebus_max_delivery_count
  dead_lettering_on_message_expiration    = true
  requires_duplicate_detection            = true
  duplicate_detection_history_time_window = "PT10M"
  default_message_ttl                     = "P7D"
  status                                  = "Active"
}

resource "azurerm_servicebus_topic" "ecommerce_events" {
  name                                    = "ecommerce-events"
  namespace_id                            = azurerm_servicebus_namespace.this.id
  support_ordering                        = false
  requires_duplicate_detection            = true
  duplicate_detection_history_time_window = "PT10M"
  default_message_ttl                     = "P7D"
  status                                  = "Active"
}

resource "azurerm_servicebus_subscription" "catalog_projection" {
  name                                      = "catalog-projection"
  topic_id                                  = azurerm_servicebus_topic.ecommerce_events.id
  max_delivery_count                        = local.guardrails.servicebus_max_delivery_count
  lock_duration                             = local.guardrails.servicebus_lock_duration
  dead_lettering_on_message_expiration      = true
  dead_lettering_on_filter_evaluation_error = true
  default_message_ttl                       = "P7D"
  status                                    = "Active"
}

resource "azurerm_servicebus_subscription" "order_audit" {
  name                                      = "order-audit"
  topic_id                                  = azurerm_servicebus_topic.ecommerce_events.id
  max_delivery_count                        = local.guardrails.servicebus_max_delivery_count
  lock_duration                             = local.guardrails.servicebus_lock_duration
  dead_lettering_on_message_expiration      = true
  dead_lettering_on_filter_evaluation_error = true
  default_message_ttl                       = "P7D"
  status                                    = "Active"
}
````

### File 9 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/network.tf` — NEW (file 9 of 27 for reference 53)

Isolated VNet `10.53.0.0/16`, three private subnets, NSG allow/deny rules, three private DNS zones/links and Blob/Service Bus private endpoints.

````hcl
resource "azurerm_resource_group" "this" {
  name     = "rg-${local.name_prefix}"
  location = var.location
  tags     = local.common_tags
}

resource "azurerm_virtual_network" "this" {
  name                = "vnet-${local.name_prefix}"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  address_space       = [var.vnet_cidr]
  tags                = local.common_tags
}

resource "azurerm_subnet" "postgres" {
  name                            = "snet-${local.name_prefix}-postgres"
  resource_group_name             = azurerm_resource_group.this.name
  virtual_network_name            = azurerm_virtual_network.this.name
  address_prefixes                = [local.subnet_prefixes.postgres]
  default_outbound_access_enabled = false

  delegation {
    name = "postgres-flexible-server"

    service_delegation {
      name    = "Microsoft.DBforPostgreSQL/flexibleServers"
      actions = ["Microsoft.Network/virtualNetworks/subnets/join/action"]
    }
  }
}

resource "azurerm_subnet" "private_endpoints" {
  name                              = "snet-${local.name_prefix}-private-endpoints"
  resource_group_name               = azurerm_resource_group.this.name
  virtual_network_name              = azurerm_virtual_network.this.name
  address_prefixes                  = [local.subnet_prefixes.private_endpoints]
  default_outbound_access_enabled   = false
  private_endpoint_network_policies = "NetworkSecurityGroupEnabled"
}

resource "azurerm_subnet" "services" {
  name                            = "snet-${local.name_prefix}-services"
  resource_group_name             = azurerm_resource_group.this.name
  virtual_network_name            = azurerm_virtual_network.this.name
  address_prefixes                = [local.subnet_prefixes.services]
  default_outbound_access_enabled = false
}

resource "azurerm_network_security_group" "private_endpoints" {
  name                = "nsg-${local.name_prefix}-private-endpoints"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.common_tags
}

resource "azurerm_network_security_rule" "postgres_from_services" {
  name                        = "Allow-Postgres-From-Services"
  resource_group_name         = azurerm_resource_group.this.name
  network_security_group_name = azurerm_network_security_group.private_endpoints.name
  priority                    = 100
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_address_prefix       = local.subnet_prefixes.services
  source_port_range           = "*"
  destination_address_prefix  = "*"
  destination_port_range      = "5432"
  description                 = "Only the private services subnet may reach private PostgreSQL endpoints."
}

resource "azurerm_network_security_rule" "servicebus_from_services" {
  name                        = "Allow-ServiceBus-TLS-From-Services"
  resource_group_name         = azurerm_resource_group.this.name
  network_security_group_name = azurerm_network_security_group.private_endpoints.name
  priority                    = 110
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_address_prefix       = local.subnet_prefixes.services
  source_port_range           = "*"
  destination_address_prefix  = "*"
  destination_port_range      = "5671"
  description                 = "Only the private services subnet may reach private Service Bus AMQP over TLS."
}

resource "azurerm_network_security_rule" "deny_internet_inbound" {
  name                        = "Deny-Internet-Inbound"
  resource_group_name         = azurerm_resource_group.this.name
  network_security_group_name = azurerm_network_security_group.private_endpoints.name
  priority                    = 4000
  direction                   = "Inbound"
  access                      = "Deny"
  protocol                    = "*"
  source_address_prefix       = "Internet"
  source_port_range           = "*"
  destination_address_prefix  = "*"
  destination_port_range      = "*"
  description                 = "No internet ingress is allowed into the private endpoint subnet."
}

resource "azurerm_subnet_network_security_group_association" "private_endpoints" {
  subnet_id                 = azurerm_subnet.private_endpoints.id
  network_security_group_id = azurerm_network_security_group.private_endpoints.id
}

resource "azurerm_private_dns_zone" "postgres" {
  name                = "privatelink.postgres.database.azure.com"
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.common_tags
}

resource "azurerm_private_dns_zone" "blob" {
  name                = "privatelink.blob.core.windows.net"
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.common_tags
}

resource "azurerm_private_dns_zone" "servicebus" {
  name                = "privatelink.servicebus.windows.net"
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.common_tags
}

resource "azurerm_private_dns_zone_virtual_network_link" "postgres" {
  name                 = "link-${local.name_prefix}-postgres"
  private_dns_zone_id  = azurerm_private_dns_zone.postgres.id
  virtual_network_id   = azurerm_virtual_network.this.id
  registration_enabled = false
  tags                 = local.common_tags
}

resource "azurerm_private_dns_zone_virtual_network_link" "blob" {
  name                 = "link-${local.name_prefix}-blob"
  private_dns_zone_id  = azurerm_private_dns_zone.blob.id
  virtual_network_id   = azurerm_virtual_network.this.id
  registration_enabled = false
  tags                 = local.common_tags
}

resource "azurerm_private_dns_zone_virtual_network_link" "servicebus" {
  name                 = "link-${local.name_prefix}-servicebus"
  private_dns_zone_id  = azurerm_private_dns_zone.servicebus.id
  virtual_network_id   = azurerm_virtual_network.this.id
  registration_enabled = false
  tags                 = local.common_tags
}

resource "azurerm_private_endpoint" "blob" {
  name                = "pe-${local.name_prefix}-blob"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  subnet_id           = azurerm_subnet.private_endpoints.id
  tags                = local.common_tags

  private_service_connection {
    name                           = "psc-${local.name_prefix}-blob"
    private_connection_resource_id = azurerm_storage_account.this.id
    is_manual_connection           = false
    subresource_names              = ["blob"]
  }

  private_dns_zone_group {
    name                 = "dns-${local.name_prefix}-blob"
    private_dns_zone_ids = [azurerm_private_dns_zone.blob.id]
  }
}

resource "azurerm_private_endpoint" "servicebus" {
  name                = "pe-${local.name_prefix}-servicebus"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  subnet_id           = azurerm_subnet.private_endpoints.id
  tags                = local.common_tags

  private_service_connection {
    name                           = "psc-${local.name_prefix}-servicebus"
    private_connection_resource_id = azurerm_servicebus_namespace.this.id
    is_manual_connection           = false
    subresource_names              = ["namespace"]
  }

  private_dns_zone_group {
    name                 = "dns-${local.name_prefix}-servicebus"
    private_dns_zone_ids = [azurerm_private_dns_zone.servicebus.id]
  }
}
````

### File 10 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/observability.tf` — NEW (file 10 of 27 for reference 53)

Bounded Log Analytics workspace, Application Insights, action group, three metric alerts, PostgreSQL diagnostic setting and monthly budget notifications at 50/80/100 percent.

````hcl
resource "azurerm_log_analytics_workspace" "this" {
  name                         = "law-${local.name_prefix}"
  location                     = azurerm_resource_group.this.location
  resource_group_name          = azurerm_resource_group.this.name
  sku                          = "PerGB2018"
  retention_in_days            = var.log_retention_days
  daily_quota_gb               = var.log_daily_quota_gb
  local_authentication_enabled = false
  tags                         = local.common_tags
}

resource "azurerm_application_insights" "this" {
  name                                 = "appi-${local.name_prefix}"
  location                             = azurerm_resource_group.this.location
  resource_group_name                  = azurerm_resource_group.this.name
  application_type                     = "web"
  workspace_id                         = azurerm_log_analytics_workspace.this.id
  retention_in_days                    = var.log_retention_days
  daily_data_cap_in_gb                 = var.app_insights_daily_data_cap_gb
  daily_data_cap_notifications_enabled = true
  sampling_percentage                  = 100
  local_authentication_enabled         = false
  internet_ingestion_enabled           = local.guardrails.monitoring_public_ingestion_enabled
  internet_query_enabled               = local.guardrails.monitoring_public_ingestion_enabled
  ip_masking_enabled                   = true
  tags                                 = local.common_tags
}

resource "azurerm_monitor_action_group" "this" {
  name                = "ag-${local.name_prefix}"
  resource_group_name = azurerm_resource_group.this.name
  short_name          = "azptalerts"
  tags                = local.common_tags

  email_receiver {
    name                    = "primary-email"
    email_address           = var.alarm_email
    use_common_alert_schema = true
  }
}

resource "azurerm_monitor_metric_alert" "postgres_cpu_high" {
  name                = "alert-${local.name_prefix}-postgres-cpu"
  resource_group_name = azurerm_resource_group.this.name
  scopes              = [azurerm_postgresql_flexible_server.this.id]
  description         = "PostgreSQL Flexible Server average CPU is above 80 percent."
  enabled             = true
  auto_mitigate       = true
  frequency           = "PT1M"
  window_size         = "PT5M"
  severity            = 2
  tags                = local.common_tags

  criteria {
    metric_namespace = "Microsoft.DBforPostgreSQL/flexibleServers"
    metric_name      = "cpu_percent"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 80
  }

  action {
    action_group_id = azurerm_monitor_action_group.this.id
  }
}

resource "azurerm_monitor_metric_alert" "servicebus_dead_letters" {
  name                = "alert-${local.name_prefix}-servicebus-dlq"
  resource_group_name = azurerm_resource_group.this.name
  scopes              = [azurerm_servicebus_namespace.this.id]
  description         = "Service Bus dead-lettered message count is one or more."
  enabled             = true
  auto_mitigate       = true
  frequency           = "PT1M"
  window_size         = "PT5M"
  severity            = 2
  tags                = local.common_tags

  criteria {
    metric_namespace = "Microsoft.ServiceBus/namespaces"
    metric_name      = "DeadletteredMessages"
    aggregation      = "Maximum"
    operator         = "GreaterThan"
    threshold        = 0
  }

  action {
    action_group_id = azurerm_monitor_action_group.this.id
  }
}

resource "azurerm_monitor_metric_alert" "storage_availability_low" {
  name                = "alert-${local.name_prefix}-storage-availability"
  resource_group_name = azurerm_resource_group.this.name
  scopes              = [azurerm_storage_account.this.id]
  description         = "Storage account average availability is below 99.9 percent."
  enabled             = true
  auto_mitigate       = true
  frequency           = "PT1M"
  window_size         = "PT5M"
  severity            = 1
  tags                = local.common_tags

  criteria {
    metric_namespace = "Microsoft.Storage/storageAccounts"
    metric_name      = "Availability"
    aggregation      = "Average"
    operator         = "LessThan"
    threshold        = 99.9
  }

  action {
    action_group_id = azurerm_monitor_action_group.this.id
  }
}

resource "azurerm_monitor_diagnostic_setting" "postgres_logs" {
  name                       = "diag-${local.name_prefix}-postgres"
  target_resource_id         = azurerm_postgresql_flexible_server.this.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.this.id

  enabled_log {
    category = "PostgreSQLLogs"
  }

  enabled_metric {
    category = "AllMetrics"
  }
}

resource "azurerm_consumption_budget_resource_group" "this" {
  name              = "budget-${local.name_prefix}-monthly"
  resource_group_id = azurerm_resource_group.this.id
  amount            = var.monthly_budget_usd
  time_grain        = "Monthly"

  time_period {
    start_date = var.budget_start_date
  }

  notification {
    enabled        = true
    threshold      = 50
    operator       = "GreaterThanOrEqualTo"
    contact_emails = [var.alarm_email]
  }

  notification {
    enabled        = true
    threshold      = 80
    operator       = "GreaterThanOrEqualTo"
    contact_emails = [var.alarm_email]
  }

  notification {
    enabled        = true
    threshold      = 100
    operator       = "GreaterThanOrEqualTo"
    contact_emails = [var.alarm_email]
  }
}
````

### File 11 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/outputs.tf` — NEW (file 11 of 27 for reference 53)

Non-secret contract outputs proving privacy/auth/isolation/tag guardrails; sensitive Application Insights connection-string output is marked `sensitive = true`.

````hcl
output "environment" {
  description = "Explicit allowlisted disposable environment."
  value       = var.environment
}

output "resource_group_name" {
  description = "Resource group owning the isolated Azure portability lab."
  value       = azurerm_resource_group.this.name
}

output "location" {
  description = "Approved Azure region."
  value       = azurerm_resource_group.this.location
}

output "name_prefix" {
  description = "Naming prefix proving isolation from tf-aws-dev and cdk-aws-cdk-lab."
  value       = local.name_prefix
}

output "vnet_cidr" {
  description = "Isolated private address space."
  value       = var.vnet_cidr
}

output "subnet_prefixes" {
  description = "Private subnet prefixes derived from vnet_cidr."
  value       = local.subnet_prefixes
}

output "private_networking_only" {
  description = "True when PostgreSQL, Blob and Service Bus are private-only."
  value = (
    !local.guardrails.postgres_public_network_access_enabled &&
    local.guardrails.storage_public_network_access == "Disabled" &&
    !local.guardrails.servicebus_public_network_access
  )
}

output "private_endpoint_count" {
  description = "Number of private endpoints planned (Blob and Service Bus)."
  value       = local.guardrails.private_endpoint_count
}

output "private_dns_zone_count" {
  description = "Number of private DNS zones linked to the VNet."
  value       = local.guardrails.private_dns_zone_count
}

output "postgres_fqdn" {
  description = "Private PostgreSQL Flexible Server FQDN."
  value       = azurerm_postgresql_flexible_server.this.fqdn
}

output "postgres_public_network_access_enabled" {
  description = "Must be false; PostgreSQL is VNet-injected only."
  value       = local.guardrails.postgres_public_network_access_enabled
}

output "postgres_entra_auth_enabled" {
  description = "True when Microsoft Entra authentication is enabled."
  value       = local.guardrails.postgres_entra_auth_enabled
}

output "postgres_password_auth_enabled" {
  description = "Must be false; no static database password is configured."
  value       = local.guardrails.postgres_password_auth_enabled
}

output "database_names" {
  description = "Service databases planned for the catalogue + order slice."
  value       = local.guardrails.database_names
}

output "storage_account_name" {
  description = "Globally unique storage account name for this lab suffix."
  value       = azurerm_storage_account.this.name
}

output "storage_public_network_access" {
  description = "Storage account public network access setting."
  value       = local.guardrails.storage_public_network_access
}

output "storage_shared_access_key_enabled" {
  description = "Must be false; Blob access uses Entra managed identity only."
  value       = local.guardrails.storage_shared_access_key_enabled
}

output "storage_https_only" {
  description = "HTTPS-only storage transport."
  value       = local.guardrails.storage_https_only
}

output "storage_min_tls_version" {
  description = "Minimum storage TLS version."
  value       = local.guardrails.storage_min_tls_version
}

output "storage_blob_retention_days" {
  description = "Lifecycle deletion window for disposable objects/versions/snapshots."
  value       = local.guardrails.blob_retention_days
}

output "blob_container_names" {
  description = "Private Blob containers mapped to invoice and audit storage."
  value       = [azurerm_storage_container.invoice_documents.name, azurerm_storage_container.audit_archive.name]
}

output "servicebus_namespace_name" {
  description = "Premium Service Bus namespace with private endpoint and TLS 1.2."
  value       = azurerm_servicebus_namespace.this.name
}

output "servicebus_sku" {
  description = "Service Bus tier; Premium is required for private networking."
  value       = local.guardrails.servicebus_sku
}

output "servicebus_public_network_access_enabled" {
  description = "Must be false; Service Bus is reachable only through the private endpoint."
  value       = local.guardrails.servicebus_public_network_access
}

output "servicebus_local_auth_enabled" {
  description = "Must be false; SAS local auth is disabled in favor of Entra managed identity."
  value       = local.guardrails.servicebus_local_auth_enabled
}

output "servicebus_lock_duration" {
  description = "Peek-lock duration for Service Bus queues and subscriptions."
  value       = local.guardrails.servicebus_lock_duration
}

output "servicebus_max_delivery_count" {
  description = "Maximum delivery attempts before dead-lettering."
  value       = local.guardrails.servicebus_max_delivery_count
}

output "servicebus_queue_names" {
  description = "Queues planned for the small portability slice."
  value       = [azurerm_servicebus_queue.orders_outbox.name, azurerm_servicebus_queue.notifications_dispatch.name]
}

output "servicebus_topic_name" {
  description = "Topic used for the event fan-out contract reference."
  value       = azurerm_servicebus_topic.ecommerce_events.name
}

output "servicebus_subscription_names" {
  description = "Subscriptions on the portability event topic."
  value       = [azurerm_servicebus_subscription.catalog_projection.name, azurerm_servicebus_subscription.order_audit.name]
}

output "managed_identity_count" {
  description = "Four application identities plus one GitHub OIDC deployment identity."
  value       = local.guardrails.managed_identity_count
}

output "managed_identity_client_ids" {
  description = "Client IDs for managed identities (no client secrets exist)."
  value = merge(
    { for service, identity in azurerm_user_assigned_identity.service : service => identity.client_id },
    { deployment = azurerm_user_assigned_identity.deployment.client_id }
  )
}

output "role_assignment_count" {
  description = "Scoped built-in role assignments for service and deployment identities."
  value       = local.guardrails.role_assignment_count
}

output "log_analytics_workspace_id" {
  description = "Log Analytics workspace receiving diagnostics and App Insights telemetry."
  value       = azurerm_log_analytics_workspace.this.id
}

output "application_insights_connection_string" {
  description = "App Insights connection string (sensitive; use managed identity/RBAC at runtime)."
  value       = azurerm_application_insights.this.connection_string
  sensitive   = true
}

output "metric_alert_count" {
  description = "Number of Azure Monitor metric alerts."
  value       = local.guardrails.metric_alert_count
}

output "monthly_budget_usd" {
  description = "Hard monthly budget guardrail amount in USD."
  value       = var.monthly_budget_usd
}

output "budget_start_date" {
  description = "First day of the approved budget month."
  value       = var.budget_start_date
}

output "common_tags" {
  description = "Required tags applied to taggable lab resources."
  value       = local.common_tags
}
````

### File 12 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/providers.tf` — NEW (file 12 of 27 for reference 53)

Pinned `azurerm` provider configuration using Entra storage data-plane auth and deletion protection for non-empty resource groups; no embedded credentials.

````hcl
provider "azurerm" {
  subscription_id     = var.subscription_id
  tenant_id           = var.tenant_id
  storage_use_azuread = true

  features {
    resource_group {
      prevent_deletion_if_contains_resources = true
    }
  }
}
````

### File 13 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/terraform.tfvars.example` — NEW (file 13 of 27 for reference 53)

Safe example values for `azure-dev` with synthetic data, allowlisted region, fixed GUID zeros, bounded sizing/budget and no secret fields; copied only to ignored `terraform.tfvars`.

````hcl
# Copy to terraform.tfvars (ignored by Git) and replace every example value
# with human-approved values for a disposable, budget-approved Azure lab.
environment                   = "azure-dev"
subscription_id               = "00000000-0000-0000-0000-000000000000"
tenant_id                     = "00000000-0000-0000-0000-000000000000"
location                      = "eastus"
name_suffix                   = "t6k2m9"
owner                         = "course-platform"
project                       = "ecommerce-platform"
cost_center                   = "ecom-course"
data_class                    = "synthetic"
expiry                        = "2026-12-31"
vnet_cidr                     = "10.53.0.0/16"
postgres_sku_name             = "B_Standard_B1ms"
postgres_version              = "16"
postgres_storage_mb           = 32768
database_names                = ["catalog", "orders"]
postgres_admin_object_id      = "00000000-0000-0000-0000-000000000000"
postgres_admin_principal_name = "platform-admin@contoso.example"
postgres_admin_principal_type = "User"
github_oidc_subject           = "repo:example-org/ecommerce-platform:environment:azure-dev"
alarm_email                   = "platform-alerts@contoso.example"
monthly_budget_usd            = 25
budget_start_date             = "2026-12-01T00:00:00Z"
log_retention_days            = 30
log_daily_quota_gb            = 1
app_insights_daily_data_cap_gb = 1
blob_retention_days           = 30
````

### File 14 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/tests/azure_plan.tftest.hcl` — NEW (file 14 of 27 for reference 53)

Offline `mock_provider "azurerm" {}` plan tests: default private/Entra/budget behavior, bounded override and eleven negative validation cases (13 runs).

````hcl
mock_provider "azurerm" {}

variables {
  subscription_id               = "00000000-0000-0000-0000-000000000001"
  tenant_id                     = "00000000-0000-0000-0000-000000000002"
  location                      = "eastus"
  name_suffix                   = "t6k2m9"
  expiry                        = "2026-12-31"
  postgres_admin_object_id      = "00000000-0000-0000-0000-000000000003"
  postgres_admin_principal_name = "platform-admin@contoso.example"
  github_oidc_subject           = "repo:example-org/ecommerce-platform:environment:azure-dev"
  alarm_email                   = "platform-alerts@contoso.example"
  budget_start_date             = "2026-12-01T00:00:00Z"
}

run "default_plan_is_private_entra_only_and_budget_guarded" {
  command = plan

  assert {
    condition     = output.environment == "azure-dev" && output.location == "eastus"
    error_message = "Default plan must use the allowlisted azure-dev environment and approved region."
  }
  assert {
    condition     = output.vnet_cidr == "10.53.0.0/16"
    error_message = "Azure lab VNet must use the isolated 10.53.0.0/16 address space."
  }
  assert {
    condition = (
      output.subnet_prefixes["postgres"] == "10.53.1.0/24" &&
      output.subnet_prefixes["private_endpoints"] == "10.53.2.0/24" &&
      output.subnet_prefixes["services"] == "10.53.3.0/24"
    )
    error_message = "Subnets must be carved from the isolated Azure VNet without overlap."
  }
  assert {
    condition     = output.private_networking_only == true
    error_message = "PostgreSQL, Blob Storage and Service Bus must be private-only by default."
  }
  assert {
    condition     = output.postgres_public_network_access_enabled == false
    error_message = "PostgreSQL Flexible Server must not enable public network access."
  }
  assert {
    condition     = output.postgres_entra_auth_enabled == true && output.postgres_password_auth_enabled == false
    error_message = "PostgreSQL must use Entra authentication with password authentication disabled."
  }
  assert {
    condition     = output.database_names == ["catalog", "orders"]
    error_message = "Default plan must create catalog and orders databases for the portability slice."
  }
  assert {
    condition = (
      output.storage_public_network_access == "Disabled" &&
      output.storage_shared_access_key_enabled == false &&
      output.storage_https_only == true &&
      output.storage_min_tls_version == "TLS1_2"
    )
    error_message = "Blob Storage must be private, Entra-authorized, HTTPS-only and TLS 1.2+."
  }
  assert {
    condition     = output.blob_container_names == ["invoice-documents", "audit-archive"]
    error_message = "Blob containers must stay private and map to invoice documents and audit archive."
  }
  assert {
    condition = (
      output.servicebus_sku == "Premium" &&
      output.servicebus_public_network_access_enabled == false &&
      output.servicebus_local_auth_enabled == false
    )
    error_message = "Service Bus must use Premium private networking, public access disabled and local auth disabled."
  }
  assert {
    condition = (
      output.servicebus_queue_names == ["orders-outbox", "notifications-dispatch"] &&
      output.servicebus_topic_name == "ecommerce-events" &&
      output.servicebus_subscription_names == ["catalog-projection", "order-audit"]
    )
    error_message = "Service Bus queues, topic and subscriptions must match the portability contract."
  }
  assert {
    condition     = output.servicebus_lock_duration == "PT30S" && output.servicebus_max_delivery_count == 5
    error_message = "Service Bus locks and delivery limits must remain bounded for the disposable lab."
  }
  assert {
    condition     = output.private_dns_zone_count == 3 && output.private_endpoint_count == 2
    error_message = "Three private DNS zones and two private endpoints must be planned."
  }
  assert {
    condition     = output.managed_identity_count == 5 && output.role_assignment_count == 9
    error_message = "Four service identities and one deployment identity with scoped role assignments are required."
  }
  assert {
    condition     = output.metric_alert_count == 3 && output.monthly_budget_usd == 25
    error_message = "Three metric alerts and a bounded monthly budget must be planned."
  }
  assert {
    condition = (
      output.common_tags["env"] == "azure-dev" &&
      output.common_tags["iac-owner"] == "terraform-azure" &&
      output.common_tags["data-class"] == "synthetic" &&
      output.common_tags["cost-center"] == "ecom-course"
    )
    error_message = "All taggable lab resources must carry the required isolation and cost tags."
  }
  assert {
    condition     = output.storage_account_name == "azptazuredevt6k2m9st"
    error_message = "Storage account naming must use the isolated prefix and suffix."
  }
}

run "approved_sizing_override_stays_bounded" {
  command = plan
  variables {
    location            = "westeurope"
    postgres_sku_name   = "B_Standard_B2s"
    postgres_version    = "17"
    postgres_storage_mb = 65536
    database_names      = ["catalog", "orders", "inventory", "billing"]
    log_retention_days  = 60
    monthly_budget_usd  = 50
  }

  assert {
    condition     = output.location == "westeurope" && output.database_names == ["catalog", "orders", "inventory", "billing"]
    error_message = "Allowlisted overrides within documented bounds must plan cleanly."
  }
  assert {
    condition     = output.monthly_budget_usd == 50 && output.private_networking_only == true
    error_message = "Overrides must preserve the hard budget and private network guardrails."
  }
}

run "reject_non_azure_dev_environment" {
  command = plan
  variables {
    environment = "production"
  }
  expect_failures = [var.environment]
}

run "reject_non_synthetic_data_class" {
  command = plan
  variables {
    data_class = "customer"
  }
  expect_failures = [var.data_class]
}

run "reject_unapproved_location" {
  command = plan
  variables {
    location = "moonbase"
  }
  expect_failures = [var.location]
}

run "reject_budget_above_hard_cap" {
  command = plan
  variables {
    monthly_budget_usd = 1000
  }
  expect_failures = [var.monthly_budget_usd]
}

run "reject_unapproved_postgres_sku" {
  command = plan
  variables {
    postgres_sku_name = "GP_Standard_D64s_v3"
  }
  expect_failures = [var.postgres_sku_name]
}

run "reject_public_or_non_isolated_vnet_cidr" {
  command = plan
  variables {
    vnet_cidr = "0.0.0.0/16"
  }
  expect_failures = [var.vnet_cidr]
}

run "reject_duplicate_or_invalid_database_names" {
  command = plan
  variables {
    database_names = ["catalog", "catalog"]
  }
  expect_failures = [var.database_names]
}

run "reject_broad_github_oidc_subject" {
  command = plan
  variables {
    github_oidc_subject = "repo:example-org/ecommerce-platform:branch:main"
  }
  expect_failures = [var.github_oidc_subject]
}

run "reject_invalid_expiry_format" {
  command = plan
  variables {
    expiry = "persistent"
  }
  expect_failures = [var.expiry]
}

run "reject_non_first_day_budget_timestamp" {
  command = plan
  variables {
    budget_start_date = "2026-12-02T00:00:00Z"
  }
  expect_failures = [var.budget_start_date]
}

run "reject_malformed_admin_object_id" {
  command = plan
  variables {
    postgres_admin_object_id = "not-a-guid"
  }
  expect_failures = [var.postgres_admin_object_id]
}
````

### File 15 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/variables.tf` — NEW (file 15 of 27 for reference 53)

Validated inputs for environment, GUIDs, region allowlist, naming, tags, synthetic data, expiry, VNet, PostgreSQL sizing/version/databases/admin, GitHub OIDC subject, email, budget/date, retention, ingestion caps and Blob lifecycle.

````hcl
variable "environment" {
  description = "Explicit disposable lab environment allowlist; only azure-dev is accepted."
  type        = string
  default     = "azure-dev"

  validation {
    condition     = var.environment == "azure-dev"
    error_message = "Only the explicit disposable environment azure-dev is allowed."
  }
}

variable "subscription_id" {
  description = "Human-approved Azure subscription GUID for the disposable lab."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.subscription_id))
    error_message = "subscription_id must be an Azure GUID approved for this disposable lab."
  }
}

variable "tenant_id" {
  description = "Microsoft Entra tenant GUID used for managed identity and PostgreSQL authentication."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.tenant_id))
    error_message = "tenant_id must be a Microsoft Entra tenant GUID."
  }
}

variable "location" {
  description = "Approved Azure region allowlist for the disposable portability slice."
  type        = string
  default     = "eastus"

  validation {
    condition     = contains(["eastus", "westus2", "westus3", "westeurope", "northeurope"], var.location)
    error_message = "location must be one of the approved lab regions."
  }
}

variable "name_suffix" {
  description = "Lowercase alphanumeric suffix (4-8 characters) for globally unique lab names."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9]{4,8}$", var.name_suffix))
    error_message = "name_suffix must be 4-8 lowercase alphanumeric characters."
  }
}

variable "owner" {
  description = "Human owner tag for the disposable lab."
  type        = string
  default     = "course-platform"

  validation {
    condition     = length(trimspace(var.owner)) >= 3
    error_message = "owner must identify a responsible owner."
  }
}

variable "project" {
  description = "Project tag prefix."
  type        = string
  default     = "ecommerce-platform"

  validation {
    condition     = length(trimspace(var.project)) >= 3
    error_message = "project must contain at least 3 characters."
  }
}

variable "cost_center" {
  description = "Cost-center tag used by the course budget guard."
  type        = string
  default     = "ecom-course"

  validation {
    condition     = length(trimspace(var.cost_center)) >= 3
    error_message = "cost_center must contain at least 3 characters."
  }
}

variable "data_class" {
  description = "Only synthetic lab data is allowed in this disposable slice."
  type        = string
  default     = "synthetic"

  validation {
    condition     = var.data_class == "synthetic"
    error_message = "data_class must be synthetic; production data is never allowed."
  }
}

variable "expiry" {
  description = "Human-approved teardown date in YYYY-MM-DD format."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", var.expiry))
    error_message = "expiry must be a YYYY-MM-DD date approved for teardown."
  }
}

variable "vnet_cidr" {
  description = "Private /16 address space isolated from AWS 10.20.0.0/16 and CDK 10.52.0.0/16."
  type        = string
  default     = "10.53.0.0/16"

  validation {
    condition     = can(regex("^10\\.[0-9]{1,3}\\.[0-9]{1,3}\\.0/16$", var.vnet_cidr))
    error_message = "vnet_cidr must be a private 10.x /16 network distinct from other cloud tracks."
  }
}

variable "postgres_sku_name" {
  description = "Cost-guarded Azure PostgreSQL Flexible Server SKU."
  type        = string
  default     = "B_Standard_B1ms"

  validation {
    condition     = contains(["B_Standard_B1ms", "B_Standard_B2s"], var.postgres_sku_name)
    error_message = "postgres_sku_name must be an approved burstable lab SKU."
  }
}

variable "postgres_version" {
  description = "Supported PostgreSQL major version."
  type        = string
  default     = "16"

  validation {
    condition     = contains(["15", "16", "17"], var.postgres_version)
    error_message = "postgres_version must be 15, 16 or 17."
  }
}

variable "postgres_storage_mb" {
  description = "Cost-guarded PostgreSQL storage size in MB."
  type        = number
  default     = 32768

  validation {
    condition     = var.postgres_storage_mb >= 32768 && var.postgres_storage_mb <= 131072
    error_message = "postgres_storage_mb must be between 32768 and 131072 for the lab."
  }
}

variable "database_names" {
  description = "Bounded set of service databases in the small catalogue + order read-path slice."
  type        = list(string)
  default     = ["catalog", "orders"]

  validation {
    condition = (
      length(var.database_names) >= 1 &&
      length(var.database_names) <= 8 &&
      length(distinct(var.database_names)) == length(var.database_names) &&
      alltrue([for name in var.database_names : can(regex("^[a-z][a-z0-9_]{2,30}$", name))])
    )
    error_message = "database_names must contain 1-8 unique lowercase PostgreSQL identifiers."
  }
}

variable "postgres_admin_object_id" {
  description = "Entra user/group/principal object GUID granted PostgreSQL AD administrator."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.postgres_admin_object_id))
    error_message = "postgres_admin_object_id must be a GUID."
  }
}

variable "postgres_admin_principal_name" {
  description = "User principal name or group name for the PostgreSQL Entra administrator."
  type        = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.postgres_admin_principal_name))
    error_message = "postgres_admin_principal_name must be a valid user principal name."
  }
}

variable "postgres_admin_principal_type" {
  description = "Entra principal type for the PostgreSQL administrator."
  type        = string
  default     = "User"

  validation {
    condition     = contains(["User", "Group", "ServicePrincipal"], var.postgres_admin_principal_type)
    error_message = "postgres_admin_principal_type must be User, Group or ServicePrincipal."
  }
}

variable "github_oidc_subject" {
  description = "Restricted GitHub Actions OIDC subject for the workload identity federation credential."
  type        = string

  validation {
    condition     = can(regex("^repo:[^:]+/[^:]+:environment:[A-Za-z0-9._-]+$", var.github_oidc_subject))
    error_message = "github_oidc_subject must be repo:<owner>/<repo>:environment:<name>."
  }
}

variable "alarm_email" {
  description = "Human-approved email receiver for monitor action group and budget alerts."
  type        = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.alarm_email))
    error_message = "alarm_email must be a valid email address."
  }
}

variable "monthly_budget_usd" {
  description = "Hard cost-guardrail budget amount in USD for the disposable lab."
  type        = number
  default     = 25

  validation {
    condition     = var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 100
    error_message = "monthly_budget_usd must be greater than 0 and no more than 100."
  }
}

variable "budget_start_date" {
  description = "First day of the approved budget month as an RFC3339 UTC timestamp."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-01T00:00:00Z$", var.budget_start_date))
    error_message = "budget_start_date must be the first day of a month at midnight UTC in RFC3339 format (YYYY-MM-01T00:00:00Z)."
  }
}

variable "log_retention_days" {
  description = "Azure Monitor Log Analytics and Application Insights retention in days."
  type        = number
  default     = 30

  validation {
    condition     = var.log_retention_days >= 30 && var.log_retention_days <= 90
    error_message = "log_retention_days must be between 30 and 90."
  }
}

variable "log_daily_quota_gb" {
  description = "Daily Log Analytics ingestion cap in GB."
  type        = number
  default     = 1

  validation {
    condition     = var.log_daily_quota_gb >= 1 && var.log_daily_quota_gb <= 5
    error_message = "log_daily_quota_gb must be between 1 and 5."
  }
}

variable "app_insights_daily_data_cap_gb" {
  description = "Daily Application Insights ingestion cap in GB."
  type        = number
  default     = 1

  validation {
    condition     = var.app_insights_daily_data_cap_gb >= 1 && var.app_insights_daily_data_cap_gb <= 5
    error_message = "app_insights_daily_data_cap_gb must be between 1 and 5."
  }
}

variable "blob_retention_days" {
  description = "Lifecycle deletion window for disposable Blob objects/versions/snapshots."
  type        = number
  default     = 30

  validation {
    condition     = var.blob_retention_days >= 7 && var.blob_retention_days <= 90
    error_message = "blob_retention_days must be between 7 and 90."
  }
}
````

### File 16 — `05_INFRASTRUCTURE/terraform/environments/azure-dev/versions.tf` — NEW (file 16 of 27 for reference 53)

Terraform version constraint and exact `hashicorp/azurerm = 5.16.0` provider requirement.

````hcl
terraform {
  required_version = ">= 1.10.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "= 5.16.0"
    }
  }
}
````

### File 17 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/.gitignore` — NEW (file 17 of 27 for reference 53)

Ignores local Python bytecode caches for the portability package.

````text
# Python bytecode caches stay local.
__pycache__/
*.pyc
*.pyo
````

### File 18 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/README.md` — NEW (file 18 of 27 for reference 53)

Adapter package guide: candidate mapping, non-equivalences, contracts/tests, offline runner and cloud-only NOT EXECUTED procedure.

````markdown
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
````

### File 19 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/fixtures/azure_portability_contract.json` — NEW (file 19 of 27 for reference 53)

Machine-readable capability/non-equivalence/state-isolation fixture with honest status flags and six `NOT EXECUTED` cloud-only procedures.

````json
{
  "schema_version": 1,
  "reference": "53",
  "provider": "azure",
  "environment": "azure-dev",
  "status": {
    "local_offline_validation": "IMPLEMENTED_AND_EXECUTED",
    "cloud_actions": "NOT EXECUTED",
    "cloud_verified": false,
    "feature_parity_claimed": false,
    "cross_cloud_equivalence_claimed": false,
    "zero_cost_claimed": false
  },
  "terraform": {
    "root": "05_INFRASTRUCTURE/terraform/environments/azure-dev",
    "provider_source": "hashicorp/azurerm",
    "provider_version": "5.16.0",
    "backend_type": "azurerm",
    "state_key": "env/azure-dev/terraform.tfstate",
    "use_azuread_auth": true,
    "use_oidc": true,
    "isolated_from_state_keys": [
      "env/aws-dev/terraform.tfstate",
      "env/gcp-dev/terraform.tfstate",
      "bootstrap/terraform.tfstate"
    ],
    "vnet_cidr": "10.53.0.0/16",
    "isolated_from_cidrs": [
      "10.20.0.0/16",
      "10.52.0.0/16"
    ]
  },
  "capabilities": {
    "storage": {
      "aws_reference": "Amazon S3 (primary S3 document/archive buckets)",
      "azure_candidate": "Azure Blob Storage (StorageV2, LRS, private endpoint)",
      "terraform_resources": [
        "azurerm_storage_account.this",
        "azurerm_storage_container.invoice_documents",
        "azurerm_storage_container.audit_archive",
        "azurerm_private_endpoint.blob",
        "azurerm_storage_management_policy.disposable_lifecycle"
      ],
      "adapter": "AzureBlobStorageAdapter",
      "contract": [
        "Private container only with public network access disabled and shared access keys disabled.",
        "Microsoft Entra OAuth bearer tokens only; shared-key and SAS authorization are not implemented.",
        "Deterministic SHA-256 metadata verified on read-back; versions and snapshots expire by lifecycle policy.",
        "Only bounded relative keys with no dot, parent or empty path segments are accepted."
      ],
      "non_equivalences": [
        "S3 bucket policies, Object Lock, presigned URL semantics, event notifications and storage classes differ from Blob Storage containers, immutable storage, SAS/user delegation and access tiers.",
        "Blob versioning and soft-delete recovery windows have different lifecycle behavior; lifecycle deletion is not instant billing cleanup.",
        "Blob REST API version and SDK behavior are candidate wire-contract details until verified against an approved Azure subscription.",
        "Private endpoint DNS uses privatelink.blob.core.windows.net and must be verified in the approved VNet."
      ]
    },
    "messaging": {
      "aws_reference": "Amazon SQS + SNS for opt-in comparison; Confluent/Kafka remains the primary streaming contract",
      "azure_candidate": "Azure Service Bus Premium (queues + topic/subscriptions)",
      "terraform_resources": [
        "azurerm_servicebus_namespace.this",
        "azurerm_servicebus_queue.orders_outbox",
        "azurerm_servicebus_queue.notifications_dispatch",
        "azurerm_servicebus_topic.ecommerce_events",
        "azurerm_servicebus_subscription.catalog_projection",
        "azurerm_servicebus_subscription.order_audit",
        "azurerm_private_endpoint.servicebus"
      ],
      "adapter": "AzureServiceBusAdapter",
      "contract": [
        "Queues and topic/subscriptions are allowlisted; bodies are bounded to 256 KiB.",
        "Peek-lock receive requires explicit complete, abandon or dead-letter settlement before lock expiry.",
        "Local/SAS authentication is disabled; every operation authorizes with an Entra bearer token.",
        "Duplicate detection window is bounded to 10 minutes and delivery count is capped at 5."
      ],
      "non_equivalences": [
        "SQS visibility timeout is not Service Bus lock duration; SQS long polling is not Service Bus receiver timeout.",
        "Service Bus topic subscriptions and SQL/correlation filters are not identical to SNS filter policies or EventBridge rules, and no EventBridge archive/replay route is implemented.",
        "Service Bus Premium is required for private endpoints and Virtual Network service endpoints, which changes cost and SKU behavior versus Standard.",
        "Peek-lock settlement is not Kafka offset commit, log compaction or exactly-once semantics; no cross-cloud or cross-service exactly-once delivery is claimed.",
        "Dead-letter queue paths and max-delivery behavior are provider-native and cannot be copied blindly into SQS/SNS or Kafka."
      ]
    },
    "identity": {
      "aws_reference": "AWS IAM roles + GitHub OIDC federation; Amazon Cognito only where selected",
      "azure_candidate": "Microsoft Entra ID + user-assigned managed identities + GitHub OIDC federated credential",
      "terraform_resources": [
        "azurerm_user_assigned_identity.service",
        "azurerm_user_assigned_identity.deployment",
        "azurerm_federated_identity_credential.deployment",
        "azurerm_role_assignment.catalog_metrics_publisher",
        "azurerm_role_assignment.orders_servicebus_sender",
        "azurerm_role_assignment.orders_metrics_publisher",
        "azurerm_role_assignment.invoices_blob_contributor",
        "azurerm_role_assignment.invoices_metrics_publisher",
        "azurerm_role_assignment.audit_servicebus_receiver",
        "azurerm_role_assignment.audit_blob_contributor",
        "azurerm_role_assignment.audit_metrics_publisher",
        "azurerm_role_assignment.deployment_resource_group_reader"
      ],
      "adapter": "AzureManagedIdentityTokenProvider",
      "contract": [
        "No client secret or static key is stored in Git, variables, outputs or tfvars.",
        "Runtime identities use IMDS at http://169.254.169.254/metadata/identity/oauth2/token with Metadata: true.",
        "Tokens are cached per resource until a five-minute refresh skew and the access token text is excluded from repr output.",
        "Deployment identity uses GitHub OIDC subject repo:<owner>/<repo>:environment:<name> with api://AzureADTokenExchange audience."
      ],
      "non_equivalences": [
        "IAM trust policies and role sessions are not Entra federated identity credentials, token issuance, conditional access or managed-identity IMDS.",
        "Entra RBAC role definitions and scopes are not IAM policy JSON statements; built-in role names must be verified in the approved tenant.",
        "The PostgreSQL Entra administrator is separate from workload managed identities and does not grant application database access by itself.",
        "Cognito user-pool flows, Keycloak realm/client scopes and BFF cookie sessions are not replaced by this slice; application OAuth/OIDC contracts remain unchanged."
      ]
    },
    "observability": {
      "aws_reference": "CloudWatch Logs/Metrics/Alarms + X-Ray + OTel Collector",
      "azure_candidate": "Azure Monitor + Log Analytics workspace + Application Insights + OTel/App Insights export",
      "terraform_resources": [
        "azurerm_log_analytics_workspace.this",
        "azurerm_application_insights.this",
        "azurerm_monitor_action_group.this",
        "azurerm_monitor_metric_alert.postgres_cpu_high",
        "azurerm_monitor_metric_alert.servicebus_dead_letters",
        "azurerm_monitor_metric_alert.storage_availability_low",
        "azurerm_monitor_diagnostic_setting.postgres_logs",
        "azurerm_consumption_budget_resource_group.this"
      ],
      "adapter": "AzureMonitorObservabilityAdapter",
      "contract": [
        "Portable telemetry events are logs, metrics or traces with bounded names and W3C trace/span identifiers.",
        "Attributes are capped at 32 entries and 512 characters per value; sensitive keys and bearer/email/JWT patterns are redacted.",
        "The adapter forwards sanitized envelopes to an injected sink and never embeds an Application Insights connection string.",
        "Application Insights and Log Analytics daily ingestion caps, retention and budget alerts are bounded in Terraform variables."
      ],
      "non_equivalences": [
        "CloudWatch Logs Insights query language is not Azure Monitor KQL; metric namespaces, dimensions, alert evaluation and action groups differ.",
        "X-Ray segments/subsegments/service map behavior is not identical to Application Insights distributed tracing or dependency telemetry.",
        "Azure Monitor public ingestion/query is enabled for the initial lab so telemetry can be sent without Azure Monitor Private Link; this is a documented lab exception, not a private-network parity claim.",
        "Managed Prometheus/Grafana, Tempo and ELK from earlier local labs are not replaced by App Insights; no single dashboard schema or alert-rule compatibility is claimed.",
        "Metric names, diagnostic categories and budget notification behavior are candidate mappings until verified in an approved Azure subscription."
      ]
    },
    "relational": {
      "aws_reference": "Amazon RDS/Aurora PostgreSQL",
      "azure_candidate": "Azure Database for PostgreSQL Flexible Server (VNet-injected)",
      "terraform_resources": [
        "azurerm_postgresql_flexible_server.this",
        "azurerm_postgresql_flexible_server_active_directory_administrator.this",
        "azurerm_postgresql_flexible_server_database.service",
        "azurerm_private_dns_zone.postgres",
        "azurerm_private_dns_zone_virtual_network_link.postgres"
      ],
      "adapter": "SQL/JDBC contract unchanged; no Azure-specific SQL driver adapter is added",
      "contract": [
        "PostgreSQL 15/16/17 with burstable lab SKU only, 32-128 GiB storage and public access disabled.",
        "Entra-only authentication is planned with password authentication disabled and a scoped Entra administrator.",
        "catalog and orders databases are mapped from the existing PostgreSQL schema shape; Flyway migrations remain application-owned.",
        "Backups are retained seven days with geo-redundant backup disabled for the disposable lab."
      ],
      "non_equivalences": [
        "RDS parameter groups, Aurora storage/failover topology, IAM database authentication and Performance Insights are not equivalent to Flexible Server parameters, delegated networking, Entra authentication and Query Store/log categories.",
        "Extensions, connection limits, HA zone redundancy, backup windows and restore workflows require separate verification before any shared SQL compatibility claim.",
        "No cross-cloud database replication or live data migration is implemented; this slice is synthetic and disposable.",
        "Schema compatibility is not proof of engine-version, extension or query-plan parity."
      ]
    }
  },
  "cloud_only_procedures": [
    {
      "id": "approval-gate",
      "status": "NOT EXECUTED",
      "description": "Record explicit human approval for Azure subscription, tenant, region, budget, workload identity, expiry and teardown owner before any Azure authentication."
    },
    {
      "id": "terraform-backend-bootstrap",
      "status": "NOT EXECUTED",
      "description": "Create or verify the separate Azure state resource group/storage container for env/azure-dev/terraform.tfstate using approved Entra OIDC access."
    },
    {
      "id": "terraform-init-plan",
      "status": "NOT EXECUTED",
      "description": "Initialize the AzureRM backend and run a reviewed plan with approved tfvars; no apply until the plan and cost estimate are approved."
    },
    {
      "id": "terraform-apply",
      "status": "NOT EXECUTED",
      "description": "Apply the reviewed plan to create the disposable Azure portability slice with synthetic data only."
    },
    {
      "id": "runtime-contract-smoke",
      "status": "NOT EXECUTED",
      "description": "Run runtime token acquisition, Blob round-trip, Service Bus lock/settlement and telemetry export checks from an approved private Azure workload; synthetic data only."
    },
    {
      "id": "teardown-residual",
      "status": "NOT EXECUTED",
      "description": "Produce an exact destroy plan, require typed confirmation, preserve the state backend/evidence, and run an independent residual check including soft-delete and billing-lag caveats."
    }
  ]
}
````

### File 20 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/run-local-validation.sh` — NEW (file 20 of 27 for reference 53)

Eight-stage offline runner: syntax/fmt, scan, Python tests, Terraform init(-backend=false)/validate/mock-test, existing structure/secret gates, fixture/port checks, fail-closed transport proof and reference doc/map validation.

````bash
#!/usr/bin/env bash
# Offline, no-cloud local validation for the reference 53 Azure portability slice.
# Uses local Python/stdlib contract tests and Terraform 1.17.2 with
# -backend=false + mock_provider "azurerm" {} only. It never configures Azure
# credentials, initializes a remote backend or runs plan/apply/destroy.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
TF_ROOT="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform/environments/azure-dev"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/azpt-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python sources, checking shell syntax and Terraform formatting..."
python3 - "$PACKAGE_DIR" <<'PY'
from pathlib import Path
import sys

package = Path(sys.argv[1])
files = sorted(
    path
    for path in package.rglob("*.py")
    if "__pycache__" not in path.parts
)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
print(f"Python syntax compiled without bytecode writes for {len(files)} files.")
PY
bash -n "$PACKAGE_DIR/scripts/run-local-validation.sh"
terraform -chdir="$TF_ROOT" fmt -check -recursive

echo "[2/8] Scanning package and Azure Terraform root for secrets, markers, suppressions and residue..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline adapter contract and static guardrail tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Running offline Terraform init(-backend=false), validate and mock-provider tests..."
TMP_TF_DATA="$TMP_ROOT/tfdata"
mkdir -p "$TMP_TF_DATA"
if [[ -n "${AZPT_PROVIDER_DATA_DIR:-}" && -d "${AZPT_PROVIDER_DATA_DIR}" ]]; then
  cp -R "${AZPT_PROVIDER_DATA_DIR}/." "$TMP_TF_DATA/"
  echo "Using pre-populated provider data directory from AZPT_PROVIDER_DATA_DIR."
else
  echo "No AZPT_PROVIDER_DATA_DIR supplied; Terraform may fetch pinned provider hashicorp/azurerm 5.16.0 into temp data dir (no Azure API call)."
fi
export TF_DATA_DIR="$TMP_TF_DATA"
terraform -chdir="$TF_ROOT" init -backend=false -input=false -lockfile=readonly -no-color
terraform -chdir="$TF_ROOT" validate -no-color
terraform -chdir="$TF_ROOT" test -no-color

echo "[5/8] Running existing offline Terraform structure and secret-scan compatibility gates..."
python3 "$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$PACKAGE_DIR"

echo "[6/8] Checking portable contracts remain provider-neutral and non-equivalences are documented..."
python3 - "$PACKAGE_DIR" <<'PY'
from pathlib import Path
import json
import sys

package = Path(sys.argv[1])
sys.path.insert(0, str(package / "src"))
from azure_portability.contracts import (
    MessageBusPort,
    ObjectStoragePort,
    TelemetryPort,
    TokenProvider,
)
from azure_portability.azure_adapters import (
    AzureBlobStorageAdapter,
    AzureManagedIdentityTokenProvider,
    AzureMonitorObservabilityAdapter,
    AzureServiceBusAdapter,
    ServiceBusConfig,
)
from azure_portability.guardrails import CloudExecutionBlocked

assert ObjectStoragePort.__name__ == "ObjectStoragePort"
assert MessageBusPort.__name__ == "MessageBusPort"
assert TelemetryPort.__name__ == "TelemetryPort"
assert TokenProvider.__name__ == "TokenProvider"
fixture = json.loads((package / "fixtures" / "azure_portability_contract.json").read_text(encoding="utf-8"))
assert fixture["status"]["cloud_actions"] == "NOT EXECUTED"
assert fixture["status"]["cloud_verified"] is False
assert fixture["status"]["feature_parity_claimed"] is False
assert fixture["status"]["cross_cloud_equivalence_claimed"] is False
assert fixture["status"]["zero_cost_claimed"] is False
assert set(fixture["capabilities"]) == {"storage", "messaging", "identity", "observability", "relational"}
for capability in fixture["capabilities"].values():
    assert len(capability["non_equivalences"]) >= 3
for procedure in fixture["cloud_only_procedures"]:
    assert procedure["status"] == "NOT EXECUTED"
print("Contract fixture and provider-neutral ports passed; adapters are imported with no cloud calls.")
PY

echo "[7/8] Proving default Azure transports fail closed with no injected local transport..."
python3 - "$PACKAGE_DIR" <<'PY'
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

package = Path(sys.argv[1])
sys.path.insert(0, str(package / "src"))
from azure_portability.contracts import AccessToken, CloudExecutionBlocked, IdentityDescriptor
from azure_portability.azure_adapters import (
    AzureBlobStorageAdapter,
    AzureManagedIdentityTokenProvider,
    AzureServiceBusAdapter,
    ServiceBusConfig,
)
from azure_portability.guardrails import STORAGE_RESOURCE

now = datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)

class LocalOnlyTokenProvider:
    def get_token(self, resource: str) -> AccessToken:
        return AccessToken(
            token="local-contract-token-not-a-real-secret",
            resource=resource,
            expires_on=now + timedelta(hours=1),
        )

    def identity(self) -> IdentityDescriptor:
        return IdentityDescriptor(
            provider="azure-entra-id",
            credential_kind="user_assigned_managed_identity",
        )

checks = []

def expect_blocked(label, call):
    try:
        call()
    except CloudExecutionBlocked:
        checks.append(label)
        return
    raise SystemExit(f"{label} did not fail closed")

imds_provider = AzureManagedIdentityTokenProvider(clock=lambda: now)
expect_blocked("managed-identity IMDS default transport", lambda: imds_provider.get_token(STORAGE_RESOURCE))
blob = AzureBlobStorageAdapter(
    account_name="azptazuredevt6k2m9st",
    container_name="invoice-documents",
    token_provider=LocalOnlyTokenProvider(),
    clock=lambda: now,
)
expect_blocked("blob default HTTP transport", lambda: blob.put_object("invoices/probe.txt", b"synthetic"))
servicebus = AzureServiceBusAdapter(
    ServiceBusConfig(
        namespace="sb-azpt-azure-dev-t6k2m9",
        allowed_queues=frozenset({"orders-outbox"}),
    ),
    token_provider=LocalOnlyTokenProvider(),
    clock=lambda: now,
)
expect_blocked("servicebus default broker transport", lambda: servicebus.send("orders-outbox", b"synthetic"))
print(f"Fail-closed guard checks passed: {', '.join(checks)}; no Azure API call was made.")
PY

echo "[8/8] Validating reference 53 exact file sections, diagrams, residue and service map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_53.py"

echo "LOCAL VALIDATION PASSED: Python syntax, scanner, contract/unit tests, Terraform fmt/init(-backend=false)/validate/mock-test, structure/secret gates, fixture honesty, fail-closed transports and reference 53 documentation/map validation succeeded with NO Azure/AWS/GCP cloud calls."
````

### File 21 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/scan_project.py` — NEW (file 21 of 27 for reference 53)

Offline scanner for hardcoded secret patterns, state/plan/secret files, task markers and lint/type suppressions in the package and Azure Terraform root.

````python
#!/usr/bin/env python3
"""Offline secret/marker/suppression/state scan for the Azure portability slice.

This is a teaching guardrail rather than a full secret scanner. It scans the
Azure adapter package and the Azure Terraform root by default, skips binary and
cache directories, and never calls Azure or Terraform.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_ROOTS = [
    PROJECT_ROOT,
    WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform" / "environments" / "azure-dev",
]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".terraform", ".mypy_cache"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".sqlite", ".db"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".ps1", ".cmd", ".txt", ".yml", ".yaml",
    ".toml", ".cfg", ".ini", ".hcl", ".tf", ".tftest", ".example", ".gitignore", "",
}
MAX_FILE_BYTES = 1_000_000

# Build forbidden literals from fragments so this scanner does not flag itself.
FORBIDDEN_PATTERNS = [
    ("task marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    (
        "lint/type suppression",
        re.compile(
            "#\\s*no" + "qa\\b|#\\s*type:\\s*" + "ignore\\b|@ts-" + "ignore|@ts-"
            + "expect-error|@Suppress" + "Warnings"
        ),
    ),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(r"(?i)\b(password|passwd|secret|client_secret)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
    (
        "SAS or account key assignment",
        re.compile(r"(?i)\b(account_key|shared_access_key|sas_token)\s*=\s*['\"][^'\"\s]{8,}['\"]"),
    ),
]
FORBIDDEN_NAMES = {"terraform.tfvars", "backend.hcl", "crash.log"}
FORBIDDEN_SUFFIXES = {".tfstate", ".tfstate.backup", ".tfplan"}


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else [p.resolve() for p in DEFAULT_ROOTS]
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    for project_root in roots:
        for path in sorted(project_root.rglob("*")):
            relative_parts = path.relative_to(project_root).parts
            if any(part in SKIP_DIRS for part in relative_parts):
                continue
            if path.resolve() == self_path:
                continue
            if path.name in FORBIDDEN_NAMES or any(path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
                findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: forbidden state/plan/secret file")
                continue
            if not path.is_file() or path.suffix in SKIP_SUFFIXES:
                continue
            if path.name != ".gitignore" and path.name != ".terraform.lock.hcl" and path.suffix not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            scanned += 1
            relative = path.relative_to(WORKSPACE_ROOT)
            for line_number, line in enumerate(text.splitlines(), start=1):
                for label, pattern in FORBIDDEN_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"AZURE SLICE SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"AZURE SLICE SCAN PASSED: scanned {scanned} text files; no hardcoded secrets, "
        "state/plan/secret files, task markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 22 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/verify_reference_53.py` — NEW (file 22 of 27 for reference 53)

Offline validator for exact doc file sections, required headings/disclosures, 10 numbered Mermaid diagrams, Terraform guardrails/isolation, fixture honesty, cache/state hygiene and service-map row/pointer invariants.

````python
#!/usr/bin/env python3
"""Offline validator for reference 53 documentation and portability slice.

Checks exact full-file sections, required headings/disclosures, 10 numbered
high-contrast Mermaid diagrams, fixture honesty, Terraform isolation/security
guardrails, clean state/cache hygiene, and service-map row/pointer invariants.
It never calls Azure, AWS, GCP, Terraform cloud operations or the network.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
FIXTURE_PATH = PACKAGE_ROOT / "fixtures" / "azure_portability_contract.json"
TF_RELATIVE = Path("05_INFRASTRUCTURE/terraform/environments/azure-dev")
TF_ROOT = WORKSPACE_ROOT / TF_RELATIVE

TERRAFORM_FILES = [
    f"{TF_RELATIVE}/.terraform.lock.hcl",
    f"{TF_RELATIVE}/README.md",
    f"{TF_RELATIVE}/backend.hcl.example",
    f"{TF_RELATIVE}/backend.tf",
    f"{TF_RELATIVE}/data.tf",
    f"{TF_RELATIVE}/identity.tf",
    f"{TF_RELATIVE}/locals.tf",
    f"{TF_RELATIVE}/messaging.tf",
    f"{TF_RELATIVE}/network.tf",
    f"{TF_RELATIVE}/observability.tf",
    f"{TF_RELATIVE}/outputs.tf",
    f"{TF_RELATIVE}/providers.tf",
    f"{TF_RELATIVE}/terraform.tfvars.example",
    f"{TF_RELATIVE}/tests/azure_plan.tftest.hcl",
    f"{TF_RELATIVE}/variables.tf",
    f"{TF_RELATIVE}/versions.tf",
]
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/azure-portability"
PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/fixtures/azure_portability_contract.json",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_53.py",
    f"{PACKAGE_RELATIVE}/src/azure_portability/__init__.py",
    f"{PACKAGE_RELATIVE}/src/azure_portability/azure_adapters.py",
    f"{PACKAGE_RELATIVE}/src/azure_portability/contracts.py",
    f"{PACKAGE_RELATIVE}/src/azure_portability/guardrails.py",
    f"{PACKAGE_RELATIVE}/tests/test_azure_portability.py",
]
EXPECTED_FILES = TERRAFORM_FILES + PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 53 — Multi-Cloud Azure Portability Slice: Provider-Native Terraform, Adapters, Contract Tests and Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud-only procedure (documented only, NOT EXECUTED)",
    "## Turn record / chat transcript",
]
FILE_SECTION_PATTERN = re.compile(
    r"^### File \d+ — `(?P<path>[^`]+)`[^\n]*\n\n"
    r".*?\n\n"
    r"````[A-Za-z0-9_-]*\n"
    r"(?P<content>.*?)\n"
    r"````\n",
    re.M | re.S,
)
REQUIRED_DISCLOSURES = [
    "NOT EXECUTED",
    "local/offline",
    "azure-dev",
    "env/azure-dev/terraform.tfstate",
    "env/aws-dev/terraform.tfstate",
    "env/gcp-dev/terraform.tfstate",
    "hashicorp/azurerm",
    "5.16.0",
    "10.53.0.0/16",
    "10.20.0.0/16",
    "10.52.0.0/16",
    "Azure Blob Storage",
    "Azure Service Bus",
    "Microsoft Entra ID",
    "managed identity",
    "OIDC",
    "Azure Database for PostgreSQL Flexible Server",
    "Azure Monitor",
    "Application Insights",
    "Log Analytics",
    "IMDS",
    "169.254.169.254",
    "candidate",
    "non-equivalences",
    "feature parity",
    "cross-cloud equivalence",
    "zero cost",
    "budget",
    "approval",
    "typed",
    "Python 3.12.12",
    "Terraform 1.17.2",
    "reference 52",
    "reference 54",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 53 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
    for index, error in enumerate(errors, start=1):
        print(f"  {index:02d}. {error}", file=sys.stderr)
    return 1


def table_width_errors(text: str, label: str) -> list[str]:
    errors: list[str] = []
    in_fence = False
    in_table = False
    expected = 0
    start_line = 0
    for line_number, line in enumerate(text.splitlines(), start=1):
        if line.startswith("```"):
            in_fence = not in_fence
            in_table = False
            expected = 0
            continue
        if in_fence:
            continue
        if line.startswith("|"):
            count = line.count("|")
            if not in_table:
                in_table = True
                expected = count
                start_line = line_number
            elif count != expected:
                errors.append(
                    f"{label}:{line_number}: table starting line {start_line} has {count} "
                    f"pipe characters, expected {expected}"
                )
        else:
            in_table = False
            expected = 0
    return errors


def validate_doc() -> tuple[list[str], int, int]:
    errors: list[str] = []
    if not DOC_PATH.is_file():
        return [f"reference doc missing: {DOC_PATH}"], 0, 0
    doc = DOC_PATH.read_text(encoding="utf-8")

    for heading in REQUIRED_HEADINGS:
        if heading not in doc:
            errors.append(f"missing required heading: {heading}")

    last_turn_record = doc.rfind("## Turn record / chat transcript")
    if last_turn_record < 0:
        errors.append("turn record heading missing")
    elif doc[last_turn_record + 2:].find("\n## ") >= 0:
        errors.append("turn record must be the final H2 section of the document")

    sections = list(FILE_SECTION_PATTERN.finditer(doc))
    documented_paths = [match.group("path") for match in sections]
    if documented_paths != EXPECTED_FILES:
        errors.append(
            "full-file section list/order mismatch: "
            f"documented={documented_paths} expected={EXPECTED_FILES}"
        )
    for match in sections:
        relative = match.group("path")
        actual_path = WORKSPACE_ROOT / relative
        if not actual_path.is_file():
            errors.append(f"documented file does not exist: {relative}")
            continue
        actual = actual_path.read_text(encoding="utf-8")
        captured = match.group("content")
        if not actual.endswith("\n"):
            errors.append(f"actual file must end with newline for exact section comparison: {relative}")
            continue
        if captured + "\n" != actual:
            errors.append(f"full-file section differs from actual file: {relative}")

    if len(sections) != len(EXPECTED_FILES):
        errors.append(
            f"expected {len(EXPECTED_FILES)} exact file sections, found {len(sections)}"
        )

    mermaid_blocks = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    diagram_headings = re.findall(r"^### Diagram 53\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, "
            f"{len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != REQUIRED_MERMAID_COUNT:
        errors.append(
            f"expected {REQUIRED_MERMAID_COUNT} Mermaid diagrams, found {len(mermaid_blocks)}"
        )
    numbered = [int(number) for number in diagram_headings]
    if numbered != list(range(1, len(mermaid_blocks) + 1)):
        errors.append(f"Mermaid diagram headings must be numbered sequentially from 1: {numbered}")
    for index, block in enumerate(mermaid_blocks, start=1):
        if "classDef" not in block:
            errors.append(f"Mermaid diagram {index} is missing high-contrast classDef styling")
        if "%%{init:" not in block:
            errors.append(f"Mermaid diagram {index} is missing the high-contrast init theme")
        flow_decl = re.search(r"^\s*(flowchart|graph)\s", block, re.M)
        class_decl = block.find("classDef")
        if not flow_decl:
            errors.append(f"Mermaid diagram {index} has no flowchart declaration")
        elif class_decl >= 0 and flow_decl.start() > class_decl:
            errors.append(f"Mermaid diagram {index} must declare flowchart before classDef")
        if not re.search(r"\b[A-Z]{1,3}\d+\b", block):
            errors.append(f"Mermaid diagram {index} has no numbered nodes")

    for phrase in REQUIRED_DISCLOSURES:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")

    placeholder_marker = "PLACE" + "HOLDER"
    if placeholder_marker in doc:
        errors.append(f"document still contains a {placeholder_marker} marker")

    for marker in ("TO" + "DO", "FIX" + "ME", "HA" + "CK"):
        if marker in doc:
            errors.append(f"document contains forbidden task marker: {marker}")
    for suppression in ("# no" + "qa", "# type: " + "ignore", "@Suppress" + "Warnings"):
        if suppression in doc:
            errors.append(f"document contains forbidden suppression: {suppression}")

    errors.extend(table_width_errors(doc, "doc 53"))
    return errors, len(sections), len(mermaid_blocks)


def validate_terraform_root() -> list[str]:
    errors: list[str] = []
    if not TF_ROOT.is_dir():
        return [f"Azure Terraform root missing: {TF_ROOT}"]
    expected = {Path(relative).relative_to(TF_RELATIVE).as_posix() for relative in TERRAFORM_FILES}
    actual: set[str] = set()
    for path in TF_ROOT.rglob("*"):
        relative_parts = path.relative_to(TF_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache"} for part in relative_parts):
            errors.append(f"cache residue in Azure Terraform root: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if ".terraform" in relative_parts:
            errors.append(f".terraform residue in Azure Terraform root: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(TF_ROOT).as_posix()
        actual.add(relative)
        if path.name in {"terraform.tfvars", "backend.hcl", "crash.log"}:
            errors.append(f"forbidden local state/secret file in Azure root: {relative}")
        if path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
            errors.append(f"forbidden state/plan file in Azure root: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing Azure Terraform files: {missing}")
    if extra:
        errors.append(f"unexpected files in Azure Terraform root: {extra}")

    def text(name: str) -> str:
        path = TF_ROOT / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    versions = text("versions.tf")
    for token in (
        'required_version = ">= 1.10.0"',
        'source  = "hashicorp/azurerm"',
        'version = "= 5.16.0"',
    ):
        if token not in versions:
            errors.append(f"versions.tf missing: {token}")
    lock = text(".terraform.lock.hcl")
    for token in ("registry.terraform.io/hashicorp/azurerm", 'version     = "5.16.0"', "h1:"):
        if token not in lock:
            errors.append(f".terraform.lock.hcl missing: {token}")
    if lock.count("zh:") < 8:
        errors.append(".terraform.lock.hcl must pin provider platform checksum entries")

    providers = text("providers.tf")
    for token in (
        "storage_use_azuread = true",
        "prevent_deletion_if_contains_resources = true",
    ):
        if token not in providers:
            errors.append(f"providers.tf missing guardrail: {token}")
    for forbidden in ("access_key", "client_secret", "arm_client_secret"):
        if forbidden in providers:
            errors.append(f"providers.tf must not embed credential field: {forbidden}")

    backend = text("backend.tf")
    for token in (
        'backend "azurerm"',
        'key              = "env/azure-dev/terraform.tfstate"',
        "use_azuread_auth = true",
        "use_oidc         = true",
    ):
        if token not in backend:
            errors.append(f"backend.tf missing isolation/OIDC setting: {token}")
    for forbidden in ("env/aws-dev/terraform.tfstate", "env/gcp-dev/terraform.tfstate", 'backend "s3"'):
        if forbidden in backend:
            errors.append(f"backend.tf must not share other cloud state: {forbidden}")
    backend_example = text("backend.hcl.example")
    for token in ("resource_group_name", "storage_account_name", "container_name", "subscription_id", "tenant_id"):
        if token not in backend_example:
            errors.append(f"backend.hcl.example missing: {token}")

    variables = text("variables.tf")
    for token in (
        'var.environment == "azure-dev"',
        'var.data_class == "synthetic"',
        'contains(["eastus", "westus2", "westus3", "westeurope", "northeurope"], var.location)',
        "var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 100",
        "var.postgres_storage_mb >= 32768 && var.postgres_storage_mb <= 131072",
        "length(distinct(var.database_names)) == length(var.database_names)",
        'can(regex("^[0-9]{4}-[0-9]{2}-01T00:00:00Z$", var.budget_start_date))',
        'contains(["B_Standard_B1ms", "B_Standard_B2s"], var.postgres_sku_name)',
    ):
        if token not in variables:
            errors.append(f"variables.tf missing validation guardrail: {token}")

    locals_text = text("locals.tf")
    for tag in ("env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"):
        if not re.search(rf"^\s*{re.escape(tag)}\s*=", locals_text, re.M):
            errors.append(f"locals.tf missing required common tag: {tag}")
    for token in (
        'storage_public_network_access          = "Disabled"',
        "storage_shared_access_key_enabled      = false",
        "storage_https_only                     = true",
        'storage_min_tls_version                = "TLS1_2"',
        'servicebus_sku                         = "Premium"',
        "servicebus_public_network_access       = false",
        "servicebus_local_auth_enabled          = false",
        "postgres_public_network_access_enabled = false",
        "postgres_entra_auth_enabled            = true",
        "postgres_password_auth_enabled         = false",
    ):
        if token not in locals_text:
            errors.append(f"locals.tf missing guardrail: {token}")

    network = text("network.tf")
    for token in (
        "privatelink.postgres.database.azure.com",
        "privatelink.blob.core.windows.net",
        "privatelink.servicebus.windows.net",
        'name    = "Microsoft.DBforPostgreSQL/flexibleServers"',
        'resource "azurerm_private_endpoint" "blob"',
        'resource "azurerm_private_endpoint" "servicebus"',
        'subresource_names              = ["blob"]',
        'subresource_names              = ["namespace"]',
        'default_outbound_access_enabled = false',
        'private_endpoint_network_policies = "NetworkSecurityGroupEnabled"',
        'source_address_prefix       = "Internet"',
        'access                      = "Deny"',
    ):
        if token not in network:
            errors.append(f"network.tf missing private/deny guardrail: {token}")
    if "0.0.0.0/0" in network:
        errors.append("network.tf must not contain 0.0.0.0/0")

    data = text("data.tf")
    for token in (
        "min_tls_version                   = local.guardrails.storage_min_tls_version",
        "https_traffic_only_enabled        = local.guardrails.storage_https_only",
        "public_network_access             = local.guardrails.storage_public_network_access",
        "shared_access_key_enabled         = local.guardrails.storage_shared_access_key_enabled",
        "default_to_oauth_authentication   = true",
        "local_user_enabled                = false",
        'default_action = "Deny"',
        "public_network_access_enabled = local.guardrails.postgres_public_network_access_enabled",
        "delegated_subnet_id           = azurerm_subnet.postgres.id",
        "private_dns_zone_id           = azurerm_private_dns_zone.postgres.id",
        "active_directory_auth_enabled = local.guardrails.postgres_entra_auth_enabled",
        "password_auth_enabled         = local.guardrails.postgres_password_auth_enabled",
        'resource "azurerm_postgresql_flexible_server_active_directory_administrator" "this"',
        'for_each  = toset(var.database_names)',
        "delete_after_days_since_modification_greater_than = var.blob_retention_days",
    ):
        if token not in data:
            errors.append(f"data.tf missing private/Entra guardrail: {token}")
    for forbidden in ("administrator_password", "postgres_admin_password"):
        if forbidden in data:
            errors.append(f"data.tf must not contain static database password field: {forbidden}")

    messaging = text("messaging.tf")
    for token in (
        "sku                           = local.guardrails.servicebus_sku",
        "local_auth_enabled            = local.guardrails.servicebus_local_auth_enabled",
        "public_network_access_enabled = local.guardrails.servicebus_public_network_access",
        'name                                    = "orders-outbox"',
        'name                                    = "notifications-dispatch"',
        'name                                    = "ecommerce-events"',
        'name                                      = "catalog-projection"',
        'name                                      = "order-audit"',
        "dead_lettering_on_message_expiration    = true",
        "requires_duplicate_detection            = true",
    ):
        if token not in messaging:
            errors.append(f"messaging.tf missing contract/guardrail: {token}")

    identity = text("identity.tf")
    if identity.count('resource "azurerm_user_assigned_identity"') != 2:
        errors.append("identity.tf must define service for_each identity plus deployment identity")
    for token in (
        'resource "azurerm_federated_identity_credential" "deployment"',
        "https://token.actions.githubusercontent.com",
        'audience                  = ["api://AzureADTokenExchange"]',
        "Monitoring Metrics Publisher",
        "Azure Service Bus Data Sender",
        "Azure Service Bus Data Receiver",
        "Storage Blob Data Contributor",
        "principal_type                   = \"ServicePrincipal\"",
    ):
        if token not in identity:
            errors.append(f"identity.tf missing federated/scoped RBAC contract: {token}")
    if identity.count('resource "azurerm_role_assignment"') != 9:
        errors.append("identity.tf must define exactly 9 scoped role assignments")
    if re.search(r'role_definition_name\s*=\s*"(Owner|Contributor)"', identity):
        errors.append("identity.tf must not assign broad Owner/Contributor roles")
    for forbidden in ("client_secret", "administrator_password", "account_key"):
        if forbidden in identity:
            errors.append(f"identity.tf must not contain secret field: {forbidden}")

    observability = text("observability.tf")
    for token in (
        'resource "azurerm_log_analytics_workspace" "this"',
        'resource "azurerm_application_insights" "this"',
        'resource "azurerm_monitor_action_group" "this"',
        'resource "azurerm_monitor_diagnostic_setting" "postgres_logs"',
        'resource "azurerm_consumption_budget_resource_group" "this"',
        "daily_quota_gb               = var.log_daily_quota_gb",
        "daily_data_cap_in_gb                 = var.app_insights_daily_data_cap_gb",
        "local_authentication_enabled = false",
        "local_authentication_enabled         = false",
        "threshold      = 50",
        "threshold      = 80",
        "threshold      = 100",
        "start_date = var.budget_start_date",
    ):
        if token not in observability:
            errors.append(f"observability.tf missing bounded monitoring/budget contract: {token}")
    if observability.count('resource "azurerm_monitor_metric_alert"') != 3:
        errors.append("observability.tf must define exactly 3 metric alerts")

    outputs = text("outputs.tf")
    for token in (
        'output "private_networking_only"',
        'output "role_assignment_count"',
        'output "managed_identity_client_ids"',
        'output "application_insights_connection_string"',
        "sensitive   = true",
    ):
        if token not in outputs:
            errors.append(f"outputs.tf missing contract output: {token}")

    test_hcl = text("tests/azure_plan.tftest.hcl")
    if 'mock_provider "azurerm" {}' not in test_hcl:
        errors.append("azure_plan.tftest.hcl must use mock_provider")
    runs = re.findall(r'^run "([^"]+)"', test_hcl, re.M)
    if len(runs) < 13:
        errors.append(f"azure_plan.tftest.hcl has fewer than 13 runs: {len(runs)}")
    for token in (
        "expect_failures = [var.environment]",
        "expect_failures = [var.monthly_budget_usd]",
        "expect_failures = [var.budget_start_date]",
    ):
        if token not in test_hcl:
            errors.append(f"azure_plan.tftest.hcl missing negative guardrail: {token}")

    tfvars_example = text("terraform.tfvars.example")
    for token in ('environment                   = "azure-dev"', 'data_class                    = "synthetic"'):
        if token not in tfvars_example:
            errors.append(f"terraform.tfvars.example missing safe default: {token}")
    if "client_secret" in tfvars_example or "access_key" in tfvars_example:
        errors.append("terraform.tfvars.example must not contain secret fields")
    return errors


def validate_package_hygiene() -> list[str]:
    errors: list[str] = []
    for path in PACKAGE_ROOT.rglob("*"):
        if not path.is_file():
            continue
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if "__pycache__" in relative_parts or path.suffix in {".pyc", ".pyo"}:
            errors.append(f"Python cache residue in package: {path.relative_to(WORKSPACE_ROOT)}")
        if path.name.endswith((".tfstate", ".tfplan", ".sqlite")):
            errors.append(f"state/plan/db residue in package: {path.relative_to(WORKSPACE_ROOT)}")
        if path.name in {"backend.hcl", "terraform.tfvars"} or path.name.endswith(".tfstate"):
            errors.append(f"secret/state file in package: {path.relative_to(WORKSPACE_ROOT)}")
    for path in PACKAGE_ROOT.rglob("*.tfplan"):
        errors.append(f"plan residue in package: {path.relative_to(WORKSPACE_ROOT)}")
    return errors


def validate_fixture() -> list[str]:
    errors: list[str] = []
    if not FIXTURE_PATH.is_file():
        return [f"contract fixture missing: {FIXTURE_PATH}"]
    try:
        fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"fixture cannot be parsed: {error}"]
    if fixture.get("schema_version") != 1:
        errors.append("fixture schema_version must be 1")
    if fixture.get("reference") != "53" or fixture.get("provider") != "azure":
        errors.append("fixture must identify reference 53 and provider azure")
    if fixture.get("environment") != "azure-dev":
        errors.append("fixture environment must be azure-dev")
    status = fixture.get("status", {})
    expected_status = {
        "local_offline_validation": "IMPLEMENTED_AND_EXECUTED",
        "cloud_actions": "NOT EXECUTED",
        "cloud_verified": False,
        "feature_parity_claimed": False,
        "cross_cloud_equivalence_claimed": False,
        "zero_cost_claimed": False,
    }
    for key, expected in expected_status.items():
        if status.get(key) != expected:
            errors.append(f"fixture status.{key} must be {expected!r}")
    terraform = fixture.get("terraform", {})
    if terraform.get("root") != str(TF_RELATIVE):
        errors.append("fixture terraform.root must point to the azure-dev root")
    if terraform.get("provider_source") != "hashicorp/azurerm" or terraform.get("provider_version") != "5.16.0":
        errors.append("fixture must pin hashicorp/azurerm 5.16.0")
    if terraform.get("state_key") != "env/azure-dev/terraform.tfstate":
        errors.append("fixture state key must be env/azure-dev/terraform.tfstate")
    if terraform.get("use_azuread_auth") is not True or terraform.get("use_oidc") is not True:
        errors.append("fixture must require Azure AD auth and OIDC for backend")
    isolated_states = set(terraform.get("isolated_from_state_keys", []))
    if not {"env/aws-dev/terraform.tfstate", "env/gcp-dev/terraform.tfstate", "bootstrap/terraform.tfstate"} <= isolated_states:
        errors.append("fixture must record isolation from aws-dev, gcp-dev and bootstrap state")
    if terraform.get("state_key") in isolated_states:
        errors.append("fixture isolation list must not contain the azure-dev state key")
    if terraform.get("vnet_cidr") != "10.53.0.0/16":
        errors.append("fixture VNet CIDR must be 10.53.0.0/16")
    if not {"10.20.0.0/16", "10.52.0.0/16"} <= set(terraform.get("isolated_from_cidrs", [])):
        errors.append("fixture must record isolation from AWS and CDK lab CIDRs")

    capabilities = fixture.get("capabilities", {})
    expected_caps = {"storage", "messaging", "identity", "observability", "relational"}
    if set(capabilities) != expected_caps:
        errors.append(f"fixture capabilities must be exactly {sorted(expected_caps)}")
    for name, capability in capabilities.items():
        for field in ("aws_reference", "azure_candidate", "adapter"):
            if not capability.get(field):
                errors.append(f"fixture capability {name} missing {field}")
        if not capability.get("terraform_resources"):
            errors.append(f"fixture capability {name} missing terraform_resources")
        if len(capability.get("contract", [])) < 3:
            errors.append(f"fixture capability {name} needs at least 3 contract statements")
        non_eq = capability.get("non_equivalences", [])
        if len(non_eq) < 3:
            errors.append(f"fixture capability {name} needs at least 3 non_equivalences")
        if any("parity" in item.lower() and "not" not in item.lower() and "cannot" not in item.lower() and "differ" not in item.lower() for item in non_eq):
            errors.append(f"fixture capability {name} non_equivalences appears to overclaim parity")

    procedures = fixture.get("cloud_only_procedures", [])
    if len(procedures) < 6:
        errors.append("fixture must document at least 6 cloud-only procedures")
    procedure_ids = {item.get("id") for item in procedures}
    expected_ids = {
        "approval-gate",
        "terraform-backend-bootstrap",
        "terraform-init-plan",
        "terraform-apply",
        "runtime-contract-smoke",
        "teardown-residual",
    }
    if procedure_ids != expected_ids:
        errors.append(f"fixture cloud-only procedure ids mismatch: {sorted(procedure_ids)}")
    for procedure in procedures:
        if procedure.get("status") != "NOT EXECUTED":
            errors.append(f"fixture cloud procedure {procedure.get('id')} must be NOT EXECUTED")
        if not procedure.get("description"):
            errors.append(f"fixture cloud procedure {procedure.get('id')} missing description")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_53 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 53 |")
            and "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_53:
        errors.append("service map row 53 registry entry is missing")
    else:
        if "PLANNED" in row_53 or "NOT CREATED" in row_53:
            errors.append("service map row 53 still marks reference 53 as planned/not created")
        if "NOT EXECUTED" not in row_53 and "cloud" not in row_53.lower():
            errors.append("service map row 53 must preserve honest cloud status")
    row_52 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 52 |")
            and "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_52:
        errors.append("service map row 52 registry entry was modified or removed")
    if "| 51 |" not in map_text or "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md" not in map_text:
        errors.append("service map row 51 was modified or removed")
    if "| 51A |" not in map_text or "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md" not in map_text:
        errors.append("service map row 51A was modified or removed")
    if "reference **`54`**" not in map_text and "reference `54`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 54")
    map_width_errors = table_width_errors(map_text, "SERVICE_REFERENCE_MAP.md")
    if map_width_errors:
        errors.extend(map_width_errors[:10])
    else:
        print("Service map table-width check: 0 errors.")
    return errors


def main() -> int:
    errors: list[str] = []
    doc_errors, section_count, diagram_count = validate_doc()
    errors.extend(doc_errors)
    errors.extend(validate_terraform_root())
    errors.extend(validate_package_hygiene())
    errors.extend(validate_fixture())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 53 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, fixture honesty/non-equivalences, "
        "Terraform isolation/private/Entra/OIDC guardrails, no state/plan/cache residue, "
        "turn record at end, map row 53/rows 52/51/51A preserved and pointer 54."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 23 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/src/azure_portability/__init__.py` — NEW (file 23 of 27 for reference 53)

Package exports for portable contracts/errors/records; no live transport is bundled.

````python
"""Portable contracts and Azure provider-native adapter implementations.

This package contains provider-neutral port definitions plus Azure-oriented
adapters that run against injected fake transports in local contract tests.
No live network transport, Azure credential or cloud call is included.
"""

from .contracts import (
    AccessToken,
    AdapterValidationError,
    CloudExecutionBlocked,
    IdentityDescriptor,
    IntegrityError,
    MessageBusPort,
    NotFoundError,
    ObjectStoragePort,
    ProviderResponseError,
    ReceivedMessage,
    StoredObject,
    TelemetryEvent,
    TelemetryPort,
    TokenProvider,
)

__all__ = [
    "AccessToken",
    "AdapterValidationError",
    "CloudExecutionBlocked",
    "IdentityDescriptor",
    "IntegrityError",
    "MessageBusPort",
    "NotFoundError",
    "ObjectStoragePort",
    "ProviderResponseError",
    "ReceivedMessage",
    "StoredObject",
    "TelemetryEvent",
    "TelemetryPort",
    "TokenProvider",
]
````

### File 24 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/src/azure_portability/azure_adapters.py` — NEW (file 24 of 27 for reference 53)

Candidate Azure adapters for IMDS managed-identity tokens, Blob REST wire contract, Service Bus peek-lock settlement and redacted Azure Monitor/OTel envelopes, all behind injected transports or fail-closed defaults.

````python
"""Provider-native Azure adapter implementations with injected transports.

These adapters encode candidate Azure Blob Storage, Service Bus, Entra managed
identity and Azure Monitor/OTel mapping contracts. They never perform live
Azure calls: all network operations go through an injected transport and the
default HTTP transport fails closed. Local tests use fake transports only.
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from typing import Any, Callable, Mapping, Protocol
from urllib.parse import quote, urlencode

from .contracts import (
    AccessToken,
    AdapterValidationError,
    IdentityDescriptor,
    IntegrityError,
    NotFoundError,
    ProviderResponseError,
    ReceivedMessage,
    StoredObject,
    TelemetryEvent,
)
from .guardrails import (
    EVENT_NAME_PATTERN,
    FailClosedHttpTransport,
    HttpTransport,
    IMDS_ENDPOINT,
    SERVICEBUS_RESOURCE,
    STORAGE_RESOURCE,
    ensure_aware_utc,
    sanitize_telemetry_attributes,
    utc_now,
    validate_telemetry_event_parts,
)

BLOB_API_VERSION = "2021-12-02"
ACCOUNT_PATTERN = re.compile(r"^[a-z0-9]{3,24}$")
CONTAINER_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{1,61}[a-z0-9])$")
RESOURCE_PATTERN = re.compile(r"^https://[A-Za-z0-9.-]+(?:/[A-Za-z0-9._/-]*)?$")
GUID_PATTERN = re.compile(r"^[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$")
NAMESPACE_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9-]{4,48}[A-Za-z0-9]$")
SERVICE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{2,63}$")


class ServiceBusTransport(Protocol):
    """Provider-specific broker transport injected into the Service Bus adapter.

    A production transport (AMQP/REST SDK) is intentionally not included; the
    local contract suite injects a deterministic fake transport.
    """

    def send(
        self,
        namespace: str,
        queue: str,
        *,
        message_id: str,
        body: bytes,
        content_type: str,
        correlation_id: str | None,
        properties: Mapping[str, str],
    ) -> None:
        """Submit a message to the queue."""

    def peek_lock(
        self,
        namespace: str,
        queue: str,
        timeout_seconds: int,
    ) -> "TransportReceivedMessage | None":
        """Lock and return one message or None when the queue is empty."""

    def settle(
        self,
        namespace: str,
        queue: str,
        received: "TransportReceivedMessage",
        action: str,
        *,
        reason: str = "",
        description: str = "",
    ) -> None:
        """Complete, abandon or dead-letter a locked message."""


@dataclass(frozen=True)
class TransportReceivedMessage:
    """Broker-side locked message returned by a Service Bus transport."""

    message_id: str
    body: bytes
    content_type: str
    lock_token: str
    locked_until: datetime
    correlation_id: str | None = None
    properties: Mapping[str, str] = field(default_factory=dict)
    delivery_count: int = 1
    settlement_url: str | None = None


class FailClosedServiceBusTransport:
    """Default broker transport that prevents accidental outbound calls."""

    def send(self, namespace: str, queue: str, **kwargs: Any) -> None:
        raise _blocked("Service Bus send")

    def peek_lock(self, namespace: str, queue: str, timeout_seconds: int) -> TransportReceivedMessage | None:
        raise _blocked("Service Bus peek-lock")

    def settle(self, namespace: str, queue: str, received: TransportReceivedMessage, action: str, **kwargs: Any) -> None:
        raise _blocked(f"Service Bus {action}")


def _blocked(operation: str) -> Exception:
    from .contracts import CloudExecutionBlocked

    return CloudExecutionBlocked(
        f"No local/approved Service Bus transport injected; refusing {operation}"
    )


class AzureManagedIdentityTokenProvider:
    """Entra managed-identity token provider over the Azure IMDS endpoint contract.

    No live HTTP transport is bundled. With the default fail-closed transport,
    any token request raises ``CloudExecutionBlocked``. Tests inject a fake
    transport implementing the IMDS JSON response contract.
    """

    def __init__(
        self,
        *,
        client_id: str | None = None,
        transport: HttpTransport | None = None,
        clock: Callable[[], datetime] | None = None,
        endpoint: str = IMDS_ENDPOINT,
        api_version: str = "2018-02-01",
        refresh_skew_seconds: int = 300,
        timeout_seconds: float = 2.0,
    ) -> None:
        if client_id is not None and (not isinstance(client_id, str) or not GUID_PATTERN.match(client_id)):
            raise AdapterValidationError("client_id must be a GUID for user-assigned managed identity")
        if endpoint != IMDS_ENDPOINT:
            raise AdapterValidationError(
                "endpoint must be the Azure IMDS managed identity endpoint; no arbitrary host is allowed"
            )
        if api_version != "2018-02-01":
            raise AdapterValidationError("only the documented IMDS api-version 2018-02-01 is accepted")
        if refresh_skew_seconds < 0 or refresh_skew_seconds > 3600:
            raise AdapterValidationError("refresh_skew_seconds must be between 0 and 3600")
        if timeout_seconds <= 0 or timeout_seconds > 10:
            raise AdapterValidationError("timeout_seconds must be > 0 and <= 10")
        self._client_id = client_id
        self._transport: HttpTransport = transport or FailClosedHttpTransport()
        self._clock = clock
        self._endpoint = endpoint
        self._api_version = api_version
        self._refresh_skew = timedelta(seconds=refresh_skew_seconds)
        self._timeout_seconds = timeout_seconds
        self._cache: dict[str, AccessToken] = {}

    def identity(self) -> IdentityDescriptor:
        return IdentityDescriptor(
            provider="azure-entra-id",
            credential_kind=(
                "user_assigned_managed_identity"
                if self._client_id
                else "system_assigned_managed_identity"
            ),
            client_id=self._client_id,
        )

    def invalidate(self) -> None:
        """Drop cached tokens, for example after a 401 from a workload."""

        self._cache.clear()

    def _token_url(self, resource: str) -> str:
        if not isinstance(resource, str) or not RESOURCE_PATTERN.match(resource):
            raise AdapterValidationError("resource must be an https audience URI without query or fragment")
        params: dict[str, str] = {
            "api-version": self._api_version,
            "resource": resource,
        }
        if self._client_id is not None:
            params["client_id"] = self._client_id
        return f"{self._endpoint}?{urlencode(params)}"

    def get_token(self, resource: str) -> AccessToken:
        now = utc_now(self._clock)
        cached = self._cache.get(resource)
        if cached is not None and cached.expires_on - self._refresh_skew > now:
            return cached
        url = self._token_url(resource)
        response = self._transport.request(
            "GET",
            url,
            headers={"Metadata": "true", "Accept": "application/json"},
            body=None,
            timeout_seconds=self._timeout_seconds,
        )
        if response.status != 200:
            raise ProviderResponseError(response.status, "managed identity token")
        try:
            payload = json.loads(response.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ProviderResponseError(500, "managed identity token", "invalid JSON payload") from error
        if not isinstance(payload, dict):
            raise ProviderResponseError(500, "managed identity token", "payload is not an object")
        token_text = payload.get("access_token")
        expires_raw = payload.get("expires_on")
        token_type = payload.get("token_type", "Bearer")
        returned_resource = payload.get("resource")
        if not isinstance(token_text, str) or len(token_text) < 16:
            raise ProviderResponseError(500, "managed identity token", "missing or malformed access_token")
        if not isinstance(token_type, str) or token_type.lower() != "bearer":
            raise ProviderResponseError(500, "managed identity token", "unexpected token_type")
        try:
            expires_epoch = int(str(expires_raw))
        except (TypeError, ValueError) as error:
            raise ProviderResponseError(500, "managed identity token", "invalid expires_on") from error
        expires_on = datetime.fromtimestamp(expires_epoch, tz=timezone.utc)
        if expires_on <= now:
            raise ProviderResponseError(401, "managed identity token", "IMDS returned an expired token")
        if returned_resource is not None:
            if not isinstance(returned_resource, str) or returned_resource.rstrip("/") != resource.rstrip("/"):
                raise ProviderResponseError(500, "managed identity token", "returned resource does not match request")
        token = AccessToken(
            token=token_text,
            resource=resource,
            expires_on=expires_on,
            token_type="Bearer",
        )
        self._cache[resource] = token
        return token


class AzureBlobStorageAdapter:
    """Azure Blob Storage adapter using Entra OAuth bearer tokens only.

    Shared-key/SAS authorization is deliberately unsupported. The adapter
    builds Blob REST requests and validates/sanitizes responses through an
    injected HTTP transport; tests use a fake transport with no Azure calls.
    """

    def __init__(
        self,
        *,
        account_name: str,
        container_name: str,
        token_provider: AzureManagedIdentityTokenProvider,
        transport: HttpTransport | None = None,
        clock: Callable[[], datetime] | None = None,
        api_version: str = BLOB_API_VERSION,
        endpoint_suffix: str = "core.windows.net",
    ) -> None:
        if not isinstance(account_name, str) or not ACCOUNT_PATTERN.match(account_name):
            raise AdapterValidationError("account_name must be 3-24 lowercase alphanumeric characters")
        if not isinstance(container_name, str) or not CONTAINER_PATTERN.match(container_name):
            raise AdapterValidationError("container_name must be a valid private Blob container name")
        if not isinstance(api_version, str) or not re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$", api_version):
            raise AdapterValidationError("api_version must be YYYY-MM-DD")
        if not isinstance(endpoint_suffix, str) or not re.match(r"^[a-z0-9.-]+$", endpoint_suffix):
            raise AdapterValidationError("endpoint_suffix is invalid")
        if token_provider is None:
            raise AdapterValidationError("token_provider is required")
        self._account_name = account_name
        self._container_name = container_name
        self._tokens = token_provider
        self._transport: HttpTransport = transport or FailClosedHttpTransport()
        self._clock = clock
        self._api_version = api_version
        self._base_url = f"https://{account_name}.blob.{endpoint_suffix}/{container_name}"

    def _url_for(self, key: str) -> str:
        if not isinstance(key, str) or not key or len(key) > 1024:
            raise AdapterValidationError("object key must be a non-empty string up to 1024 characters")
        if key.startswith("/") or "\\" in key or "\x00" in key:
            raise AdapterValidationError("object key must be a relative POSIX-style path")
        parts = key.split("/")
        if any(part in {"", ".", ".."} for part in parts):
            raise AdapterValidationError("object key must not contain empty, dot or parent segments")
        encoded = "/".join(quote(part, safe="-_.~") for part in parts)
        return f"{self._base_url}/{encoded}"

    def _headers(self, extra: Mapping[str, str] | None = None) -> dict[str, str]:
        token = self._tokens.get_token(STORAGE_RESOURCE)
        if token.token_type.lower() != "bearer":
            raise ProviderResponseError(401, "blob authorize", "bearer token required")
        if token.expires_on <= utc_now(self._clock):
            raise ProviderResponseError(401, "blob authorize", "token is expired")
        now = utc_now(self._clock)
        headers = {
            "Authorization": f"Bearer {token.token}",
            "x-ms-version": self._api_version,
            "x-ms-date": format_datetime(now, usegmt=True),
        }
        if extra:
            headers.update(extra)
        return headers

    def put_object(
        self,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
        metadata: Mapping[str, str] | None = None,
    ) -> StoredObject:
        if not isinstance(data, (bytes, bytearray)):
            raise AdapterValidationError("object data must be bytes")
        if not isinstance(content_type, str) or not content_type or "\r" in content_type or "\n" in content_type:
            raise AdapterValidationError("content_type must be a single-line non-empty string")
        headers = {
            "x-ms-blob-type": "BlockBlob",
            "Content-Type": content_type,
            "Content-Length": str(len(data)),
        }
        if metadata:
            if len(metadata) > 16:
                raise AdapterValidationError("metadata supports at most 16 entries")
            for raw_name, raw_value in metadata.items():
                if not isinstance(raw_name, str) or not re.match(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$", raw_name):
                    raise AdapterValidationError("metadata names must be identifier-like")
                if raw_name.lower() == "sha256":
                    raise AdapterValidationError("metadata key sha256 is reserved for integrity")
                if not isinstance(raw_value, str) or len(raw_value) > 256 or "\r" in raw_value or "\n" in raw_value:
                    raise AdapterValidationError("metadata values must be single-line strings up to 256 characters")
                headers[f"x-ms-meta-{raw_name.lower()}"] = raw_value
        digest = hashlib.sha256(bytes(data)).hexdigest()
        headers["x-ms-meta-sha256"] = digest
        url = self._url_for(key)
        response = self._transport.request(
            "PUT",
            url,
            headers=self._headers(headers),
            body=bytes(data),
            timeout_seconds=30.0,
        )
        if response.status != 201:
            raise ProviderResponseError(response.status, "blob put_object")
        return StoredObject(
            key=key,
            size_bytes=len(data),
            sha256=digest,
            content_type=content_type,
            version_id=response.header("x-ms-version-id"),
            etag=response.header("etag"),
        )

    def get_object(self, key: str) -> tuple[bytes, StoredObject]:
        url = self._url_for(key)
        response = self._transport.request(
            "GET",
            url,
            headers=self._headers(),
            body=None,
            timeout_seconds=30.0,
        )
        if response.status == 404:
            raise NotFoundError(key)
        if response.status != 200:
            raise ProviderResponseError(response.status, "blob get_object")
        body = bytes(response.body)
        actual_digest = hashlib.sha256(body).hexdigest()
        recorded_digest = response.header("x-ms-meta-sha256")
        if recorded_digest is not None and recorded_digest.lower() != actual_digest:
            raise IntegrityError(f"blob integrity check failed for {key}")
        content_type = response.header("content-type") or "application/octet-stream"
        return body, StoredObject(
            key=key,
            size_bytes=len(body),
            sha256=actual_digest,
            content_type=content_type,
            version_id=response.header("x-ms-version-id"),
            etag=response.header("etag"),
        )

    def delete_object(self, key: str) -> bool:
        url = self._url_for(key)
        response = self._transport.request(
            "DELETE",
            url,
            headers=self._headers({"x-ms-delete-snapshots": "include"}),
            body=None,
            timeout_seconds=30.0,
        )
        if response.status == 404:
            return False
        if response.status not in {200, 202}:
            raise ProviderResponseError(response.status, "blob delete_object")
        return True


@dataclass(frozen=True)
class ServiceBusConfig:
    """Bounded Service Bus adapter configuration sourced from approved tfvars."""

    namespace: str
    allowed_queues: frozenset[str]
    lock_duration_seconds: int = 30
    max_delivery_count: int = 5
    max_message_bytes: int = 262_144

    def __post_init__(self) -> None:
        if not isinstance(self.namespace, str) or not NAMESPACE_PATTERN.match(self.namespace):
            raise AdapterValidationError("namespace must be a valid Service Bus namespace name")
        if not self.allowed_queues:
            raise AdapterValidationError("allowed_queues must not be empty")
        if len(self.allowed_queues) > 32:
            raise AdapterValidationError("allowed_queues is limited to 32 queues")
        for queue in self.allowed_queues:
            if not isinstance(queue, str) or not re.match(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,259}$", queue):
                raise AdapterValidationError("queue names must be bounded Service Bus path names")
        if self.lock_duration_seconds < 5 or self.lock_duration_seconds > 300:
            raise AdapterValidationError("lock_duration_seconds must be between 5 and 300")
        if self.max_delivery_count < 1 or self.max_delivery_count > 10:
            raise AdapterValidationError("max_delivery_count must be between 1 and 10")
        if self.max_message_bytes < 1024 or self.max_message_bytes > 100 * 1024 * 1024:
            raise AdapterValidationError("max_message_bytes must be between 1024 and 100 MiB")


class AzureServiceBusAdapter:
    """Service Bus adapter implementing peek-lock settlement semantics.

    Messages are authorized with an Entra token for the Service Bus audience
    before every broker operation. Locks must be settled before expiry, and
    duplicate settlement or delivery-count overflow fails closed.
    """

    def __init__(
        self,
        config: ServiceBusConfig,
        *,
        token_provider: AzureManagedIdentityTokenProvider,
        transport: ServiceBusTransport | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if token_provider is None:
            raise AdapterValidationError("token_provider is required")
        self._config = config
        self._tokens = token_provider
        self._transport: ServiceBusTransport = transport or FailClosedServiceBusTransport()
        self._clock = clock
        self._locks: dict[tuple[str, str], ReceivedMessage] = {}

    def _authorize(self) -> None:
        token = self._tokens.get_token(SERVICEBUS_RESOURCE)
        if token.expires_on <= utc_now(self._clock):
            raise ProviderResponseError(401, "servicebus authorize", "token is expired")
        if token.token_type.lower() != "bearer":
            raise ProviderResponseError(401, "servicebus authorize", "bearer token required")

    def _validate_queue(self, queue: str) -> None:
        if queue not in self._config.allowed_queues:
            raise AdapterValidationError(f"queue is not in the approved allowlist: {queue!r}")

    def send(
        self,
        queue: str,
        body: bytes,
        content_type: str = "application/json",
        message_id: str | None = None,
        correlation_id: str | None = None,
        properties: Mapping[str, str] | None = None,
    ) -> str:
        self._validate_queue(queue)
        if not isinstance(body, (bytes, bytearray)):
            raise AdapterValidationError("message body must be bytes")
        if len(body) == 0 or len(body) > self._config.max_message_bytes:
            raise AdapterValidationError(
                f"message body size must be between 1 and {self._config.max_message_bytes} bytes"
            )
        if not isinstance(content_type, str) or not content_type or len(content_type) > 128 or "\r" in content_type or "\n" in content_type:
            raise AdapterValidationError("content_type must be a single-line string up to 128 characters")
        resolved_id = message_id if message_id is not None else uuid.uuid4().hex
        if not isinstance(resolved_id, str) or not resolved_id or len(resolved_id) > 128 or any(ord(ch) < 32 for ch in resolved_id):
            raise AdapterValidationError("message_id must be 1-128 printable characters")
        if correlation_id is not None:
            if not isinstance(correlation_id, str) or not correlation_id or len(correlation_id) > 128 or any(ord(ch) < 32 for ch in correlation_id):
                raise AdapterValidationError("correlation_id must be 1-128 printable characters")
        clean_properties: dict[str, str] = {}
        if properties:
            if len(properties) > 64:
                raise AdapterValidationError("application properties are limited to 64 entries")
            for key, value in properties.items():
                if not isinstance(key, str) or not re.match(r"^[A-Za-z_][A-Za-z0-9_.-]{0,63}$", key):
                    raise AdapterValidationError("application property keys must be identifier-like")
                if not isinstance(value, str) or len(value) > 256 or "\r" in value or "\n" in value:
                    raise AdapterValidationError("application property values must be single-line strings up to 256 characters")
                clean_properties[key] = value
        self._authorize()
        self._transport.send(
            self._config.namespace,
            queue,
            message_id=resolved_id,
            body=bytes(body),
            content_type=content_type,
            correlation_id=correlation_id,
            properties=clean_properties,
        )
        return resolved_id

    def receive(
        self,
        queue: str,
        max_messages: int = 1,
        timeout_seconds: int = 0,
    ) -> list[ReceivedMessage]:
        self._validate_queue(queue)
        if max_messages < 1 or max_messages > 32:
            raise AdapterValidationError("max_messages must be between 1 and 32")
        if timeout_seconds < 0 or timeout_seconds > 60:
            raise AdapterValidationError("timeout_seconds must be between 0 and 60")
        self._authorize()
        received_messages: list[ReceivedMessage] = []
        for _ in range(max_messages):
            raw = self._transport.peek_lock(
                self._config.namespace,
                queue,
                timeout_seconds,
            )
            if raw is None:
                break
            if raw.delivery_count < 1 or raw.delivery_count > self._config.max_delivery_count:
                raise ProviderResponseError(
                    410,
                    "servicebus receive",
                    "delivery count is outside the bounded queue maximum",
                )
            if not raw.lock_token or not raw.message_id:
                raise ProviderResponseError(500, "servicebus receive", "missing lock token or message id")
            locked_until = ensure_aware_utc(raw.locked_until, "locked_until")
            message = ReceivedMessage(
                message_id=raw.message_id,
                body=bytes(raw.body),
                content_type=raw.content_type,
                lock_token=raw.lock_token,
                locked_until=locked_until,
                correlation_id=raw.correlation_id,
                properties=dict(raw.properties),
                delivery_count=raw.delivery_count,
                settlement_url=raw.settlement_url,
            )
            lock_key = (queue, message.lock_token)
            if lock_key in self._locks:
                raise ProviderResponseError(409, "servicebus receive", "lock token already tracked")
            self._locks[lock_key] = message
            received_messages.append(message)
        return received_messages

    def _settle(self, queue: str, received: ReceivedMessage, action: str, reason: str = "", description: str = "") -> None:
        self._validate_queue(queue)
        lock_key = (queue, received.lock_token)
        tracked = self._locks.get(lock_key)
        if tracked is None or tracked != received:
            raise AdapterValidationError("message is not currently locked by this adapter")
        now = utc_now(self._clock)
        if now > tracked.locked_until:
            self._locks.pop(lock_key, None)
            raise ProviderResponseError(410, f"servicebus {action}", "message lock expired")
        self._authorize()
        raw = TransportReceivedMessage(
            message_id=tracked.message_id,
            body=tracked.body,
            content_type=tracked.content_type,
            lock_token=tracked.lock_token,
            locked_until=tracked.locked_until,
            correlation_id=tracked.correlation_id,
            properties=tracked.properties,
            delivery_count=tracked.delivery_count,
            settlement_url=tracked.settlement_url,
        )
        self._transport.settle(
            self._config.namespace,
            queue,
            raw,
            action,
            reason=reason,
            description=description,
        )
        self._locks.pop(lock_key, None)

    def complete(self, queue: str, received: ReceivedMessage) -> None:
        self._settle(queue, received, "complete")

    def abandon(self, queue: str, received: ReceivedMessage) -> None:
        self._settle(queue, received, "abandon")

    def dead_letter(
        self,
        queue: str,
        received: ReceivedMessage,
        reason: str,
        description: str,
    ) -> None:
        if not isinstance(reason, str) or not reason or len(reason) > 128 or "\r" in reason or "\n" in reason:
            raise AdapterValidationError("dead-letter reason must be single-line text up to 128 characters")
        if not isinstance(description, str) or not description or len(description) > 512 or "\r" in description or "\n" in description:
            raise AdapterValidationError("dead-letter description must be single-line text up to 512 characters")
        self._settle(queue, received, "dead_letter", reason=reason, description=description)


class TelemetrySink(Protocol):
    """Injected sink for sanitized Azure Monitor/OTel envelopes."""

    def emit(self, envelope: Mapping[str, Any]) -> None:
        """Accept a sanitized telemetry envelope."""


class AzureMonitorObservabilityAdapter:
    """Maps portable telemetry to an Azure Monitor/Application Insights contract.

    The adapter emits sanitized envelopes to an injected sink and never ingests
    directly into Azure. A real OTel Collector/Application Insights exporter is
    documented as cloud-only and is not executed in local validation.
    """

    def __init__(
        self,
        *,
        service_name: str,
        workspace_name: str,
        app_insights_name: str,
        sink: TelemetrySink,
        environment: str = "azure-dev",
        clock: Callable[[], datetime] | None = None,
        max_attributes: int = 32,
        max_attribute_length: int = 512,
    ) -> None:
        for label, value in (
            ("service_name", service_name),
            ("workspace_name", workspace_name),
            ("app_insights_name", app_insights_name),
        ):
            if not isinstance(value, str) or not SERVICE_NAME_PATTERN.match(value):
                raise AdapterValidationError(f"{label} must match [A-Za-z0-9][A-Za-z0-9_.-]{{2,63}}")
        if environment != "azure-dev":
            raise AdapterValidationError("observability adapter only allows the azure-dev environment")
        if sink is None:
            raise AdapterValidationError("sink is required")
        if max_attributes < 1 or max_attributes > 64:
            raise AdapterValidationError("max_attributes must be between 1 and 64")
        if max_attribute_length < 32 or max_attribute_length > 4096:
            raise AdapterValidationError("max_attribute_length must be between 32 and 4096")
        self._service_name = service_name
        self._workspace_name = workspace_name
        self._app_insights_name = app_insights_name
        self._environment = environment
        self._sink = sink
        self._clock = clock
        self._max_attributes = max_attributes
        self._max_attribute_length = max_attribute_length

    def emit(self, event: TelemetryEvent) -> Mapping[str, Any]:
        if not isinstance(event, TelemetryEvent):
            raise AdapterValidationError("event must be a TelemetryEvent")
        validate_telemetry_event_parts(event.kind, event.name, event.trace_id, event.span_id)
        timestamp = ensure_aware_utc(event.timestamp, "telemetry timestamp")
        attributes = sanitize_telemetry_attributes(
            event.attributes,
            max_attributes=self._max_attributes,
            max_value_length=self._max_attribute_length,
        )
        envelope: dict[str, Any] = {
            "schema_version": 1,
            "provider": "azure-monitor",
            "transport_contract": "otel-collector-app-insights-candidate",
            "cloud.provider": "azure",
            "cloud.platform": "azure_monitor",
            "service.name": self._service_name,
            "deployment.environment": self._environment,
            "azure.monitor.log_analytics_workspace": self._workspace_name,
            "azure.monitor.application_insights": self._app_insights_name,
            "telemetry.kind": event.kind,
            "telemetry.name": event.name,
            "time_unix_nano": int(timestamp.timestamp() * 1_000_000_000),
            "timestamp_utc": timestamp.isoformat().replace("+00:00", "Z"),
            "attributes": attributes,
        }
        if event.trace_id is not None:
            envelope["trace_id"] = event.trace_id
        if event.span_id is not None:
            envelope["span_id"] = event.span_id
        self._sink.emit(envelope)
        return envelope
````

### File 25 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/src/azure_portability/contracts.py` — NEW (file 25 of 27 for reference 53)

Provider-neutral protocols and immutable data records for object storage, messaging, token/identity and telemetry, with token text excluded from `repr`.

````python
"""Provider-neutral ports for storage, messaging, identity and observability.

These contracts intentionally contain no Azure SDK types. Provider adapters
implement them using native services, and contract tests exercise the same
behaviour with injected fake transports only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Mapping, Protocol, Sequence, runtime_checkable


class AdapterValidationError(ValueError):
    """Raised when an adapter input violates a bounded contract."""


class CloudExecutionBlocked(RuntimeError):
    """Raised by the fail-closed transport when no local fake transport is injected."""


class NotFoundError(LookupError):
    """Raised when a storage object or provider resource does not exist."""


class IntegrityError(RuntimeError):
    """Raised when downloaded bytes do not match recorded integrity metadata."""


class ProviderResponseError(RuntimeError):
    """Raised for an unexpected provider transport response without leaking credentials."""

    def __init__(self, status: int, operation: str, detail: str = "") -> None:
        self.status = status
        self.operation = operation
        self.detail = detail[:200]
        message = f"{operation} failed with provider status {status}"
        if self.detail:
            message = f"{message}: {self.detail}"
        super().__init__(message)


@dataclass(frozen=True)
class StoredObject:
    """Metadata for an object stored through an object-storage port."""

    key: str
    size_bytes: int
    sha256: str
    content_type: str = "application/octet-stream"
    version_id: str | None = None
    etag: str | None = None


@dataclass(frozen=True)
class AccessToken:
    """Short-lived bearer token; token text is excluded from repr output."""

    token: str = field(repr=False)
    resource: str
    expires_on: datetime
    token_type: str = "Bearer"

    def __post_init__(self) -> None:
        if not self.token or not self.token_type:
            raise AdapterValidationError("access token and token type must be non-empty")
        if self.expires_on.tzinfo is None:
            raise AdapterValidationError("access token expiry must be timezone-aware")


@dataclass(frozen=True)
class IdentityDescriptor:
    """Non-secret description of the active workload identity."""

    provider: str
    credential_kind: str
    client_id: str | None = None


@runtime_checkable
class TokenProvider(Protocol):
    """Supplies short-lived tokens for a provider resource audience."""

    def get_token(self, resource: str) -> AccessToken:
        """Return a cached or freshly acquired access token."""

    def identity(self) -> IdentityDescriptor:
        """Describe the identity without exposing secret material."""


@runtime_checkable
class ObjectStoragePort(Protocol):
    """Portable object-storage behaviour used by the portability slice."""

    def put_object(
        self,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
        metadata: Mapping[str, str] | None = None,
    ) -> StoredObject:
        """Store bytes and return deterministic metadata."""

    def get_object(self, key: str) -> tuple[bytes, StoredObject]:
        """Read stored bytes and verify integrity metadata."""

    def delete_object(self, key: str) -> bool:
        """Delete an object idempotently; return True when an object was removed."""


@dataclass(frozen=True)
class ReceivedMessage:
    """A message locked for processing by a consumer."""

    message_id: str
    body: bytes
    content_type: str
    lock_token: str
    locked_until: datetime
    correlation_id: str | None = None
    properties: Mapping[str, str] = field(default_factory=dict)
    delivery_count: int = 1
    settlement_url: str | None = None


@runtime_checkable
class MessageBusPort(Protocol):
    """Portable brokered-messaging behaviour with explicit settlement."""

    def send(
        self,
        queue: str,
        body: bytes,
        content_type: str = "application/json",
        message_id: str | None = None,
        correlation_id: str | None = None,
        properties: Mapping[str, str] | None = None,
    ) -> str:
        """Send a message and return the provider message identifier."""

    def receive(self, queue: str, max_messages: int = 1, timeout_seconds: int = 0) -> Sequence[ReceivedMessage]:
        """Peek-lock up to max_messages from a queue."""

    def complete(self, queue: str, received: ReceivedMessage) -> None:
        """Settle a processed message."""

    def abandon(self, queue: str, received: ReceivedMessage) -> None:
        """Release a message lock so it can be retried."""

    def dead_letter(self, queue: str, received: ReceivedMessage, reason: str, description: str) -> None:
        """Move a message to the dead-letter queue with an auditable reason."""


@dataclass(frozen=True)
class TelemetryEvent:
    """Portable telemetry event passed to provider observability adapters."""

    kind: str
    name: str
    timestamp: datetime
    attributes: Mapping[str, Any] = field(default_factory=dict)
    trace_id: str | None = None
    span_id: str | None = None

    def __post_init__(self) -> None:
        if self.timestamp.tzinfo is None:
            raise AdapterValidationError("telemetry timestamp must be timezone-aware")


@runtime_checkable
class TelemetryPort(Protocol):
    """Portable telemetry emission contract."""

    def emit(self, event: TelemetryEvent) -> Mapping[str, Any]:
        """Validate, sanitize and forward a telemetry event."""
````

### File 26 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/src/azure_portability/guardrails.py` — NEW (file 26 of 27 for reference 53)

Fail-closed default HTTP transport, telemetry attribute/cardinality sanitization and redaction patterns, identifier validation and resource constants.

````python
"""Shared fail-closed transport and telemetry sanitization guardrails.

No live HTTP client is implemented in this module. Adapters accept an injected
transport implementing the small protocol below; the default transport raises
``CloudExecutionBlocked`` so accidental Azure calls fail closed.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping, Protocol

from .contracts import AdapterValidationError, CloudExecutionBlocked

STORAGE_RESOURCE = "https://storage.azure.com/"
SERVICEBUS_RESOURCE = "https://servicebus.azure.net/"
IMDS_ENDPOINT = "http://169.254.169.254/metadata/identity/oauth2/token"

SENSITIVE_KEY_FRAGMENTS = (
    "password",
    "passwd",
    "secret",
    "token",
    "authorization",
    "cookie",
    "card",
    "cvv",
    "pan",
    "email",
    "phone",
    "ssn",
    "session",
    "connectionstring",
)
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
BEARER_PATTERN = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+=*")
JWT_PATTERN = re.compile(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b")
KEY_VALUE_SECRET_PATTERN = re.compile(r"(?i)\b(password|passwd|secret|token)\s*[=:]\s*\S+")
KEY_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,63}$")
EVENT_NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,127}$")
TRACE_ID_PATTERN = re.compile(r"^[0-9a-f]{32}$")
SPAN_ID_PATTERN = re.compile(r"^[0-9a-f]{16}$")


@dataclass(frozen=True)
class HttpResponse:
    """Minimal transport response used by contract tests."""

    status: int
    headers: Mapping[str, str] = field(default_factory=dict)
    body: bytes = b""

    def header(self, name: str, default: str | None = None) -> str | None:
        target = name.lower()
        for key, value in self.headers.items():
            if key.lower() == target:
                return value
        return default


class HttpTransport(Protocol):
    """Injected HTTP transport protocol; no live implementation ships here."""

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout_seconds: float = 10.0,
    ) -> HttpResponse:
        """Execute a transport request."""


class FailClosedHttpTransport:
    """Default transport that prevents accidental outbound cloud calls."""

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout_seconds: float = 10.0,
    ) -> HttpResponse:
        raise CloudExecutionBlocked(
            "No local/approved Azure transport injected; refusing outbound call "
            f"({method} {url})"
        )


def utc_now(clock: Any | None = None) -> datetime:
    """Return an aware UTC timestamp from a clock or the system UTC clock."""

    value = clock() if clock is not None else datetime.now(timezone.utc)
    if value.tzinfo is None:
        raise AdapterValidationError("clock must return timezone-aware datetimes")
    return value.astimezone(timezone.utc)


def ensure_aware_utc(value: datetime, label: str) -> datetime:
    """Validate and normalize a timezone-aware datetime to UTC."""

    if not isinstance(value, datetime) or value.tzinfo is None:
        raise AdapterValidationError(f"{label} must be timezone-aware")
    return value.astimezone(timezone.utc)


def sanitize_telemetry_attributes(
    attributes: Mapping[str, Any],
    *,
    max_attributes: int = 32,
    max_value_length: int = 512,
) -> dict[str, str | int | float | bool]:
    """Limit cardinality and redact secret/PII-like telemetry attribute values."""

    if not isinstance(attributes, Mapping):
        raise AdapterValidationError("telemetry attributes must be a mapping")
    if len(attributes) > max_attributes:
        raise AdapterValidationError(
            f"telemetry attributes exceed max_attributes={max_attributes}"
        )
    cleaned: dict[str, str | int | float | bool] = {}
    for raw_key, raw_value in attributes.items():
        if not isinstance(raw_key, str) or not KEY_PATTERN.match(raw_key):
            raise AdapterValidationError(
                "telemetry attribute keys must match [A-Za-z][A-Za-z0-9_.-]{0,63}"
            )
        key = raw_key
        lower_key = key.lower().replace("_", "").replace(".", "").replace("-", "")
        if any(fragment in lower_key for fragment in SENSITIVE_KEY_FRAGMENTS):
            cleaned[key] = "[REDACTED]"
            continue
        if isinstance(raw_value, bool):
            cleaned[key] = raw_value
        elif isinstance(raw_value, int):
            cleaned[key] = raw_value
        elif isinstance(raw_value, float):
            if not math.isfinite(raw_value):
                raise AdapterValidationError("telemetry float attributes must be finite")
            cleaned[key] = raw_value
        elif isinstance(raw_value, str):
            value = raw_value
            value = JWT_PATTERN.sub("[REDACTED_TOKEN]", value)
            value = BEARER_PATTERN.sub("Bearer [REDACTED]", value)
            value = KEY_VALUE_SECRET_PATTERN.sub(lambda match: f"{match.group(1)}=[REDACTED]", value)
            value = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", value)
            if len(value) > max_value_length:
                suffix = "...[TRUNCATED]"
                value = value[: max_value_length - len(suffix)] + suffix
            cleaned[key] = value
        else:
            raise AdapterValidationError(
                "telemetry attribute values must be str, int, float or bool"
            )
    return cleaned


def validate_telemetry_event_parts(
    kind: str,
    name: str,
    trace_id: str | None,
    span_id: str | None,
) -> None:
    """Validate portable telemetry identifiers before provider mapping."""

    if kind not in {"log", "metric", "trace"}:
        raise AdapterValidationError("telemetry kind must be log, metric or trace")
    if not isinstance(name, str) or not EVENT_NAME_PATTERN.match(name):
        raise AdapterValidationError(
            "telemetry name must match [A-Za-z][A-Za-z0-9_.-]{0,127}"
        )
    if trace_id is not None and (not isinstance(trace_id, str) or not TRACE_ID_PATTERN.match(trace_id)):
        raise AdapterValidationError("trace_id must be 32 lowercase hex characters")
    if span_id is not None and (not isinstance(span_id, str) or not SPAN_ID_PATTERN.match(span_id)):
        raise AdapterValidationError("span_id must be 16 lowercase hex characters")
````

### File 27 — `04_APPLICATION/ecommerce-platform/platform/azure-portability/tests/test_azure_portability.py` — NEW (file 27 of 27 for reference 53)

17 offline contract/static tests: token request/cache/refresh/error paths, Blob round-trip/integrity/validation, Service Bus settlement/locks/DLQ, telemetry redaction/validation, fixture honesty and Terraform static guardrails.

````python
#!/usr/bin/env python3
"""Local contract tests for the Azure portability adapters (reference 53).

All provider transports are deterministic fakes. No Azure SDK, credential,
network request, Terraform backend or cloud API is used by this suite.
"""

from __future__ import annotations

import hashlib
import json
import sys
import unittest
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import parse_qs, unquote, urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from azure_portability.contracts import (
    AccessToken,
    AdapterValidationError,
    CloudExecutionBlocked,
    IdentityDescriptor,
    IntegrityError,
    MessageBusPort,
    NotFoundError,
    ObjectStoragePort,
    ProviderResponseError,
    ReceivedMessage,
    StoredObject,
    TelemetryEvent,
    TelemetryPort,
    TokenProvider,
)
from azure_portability.azure_adapters import (
    AzureBlobStorageAdapter,
    AzureManagedIdentityTokenProvider,
    AzureMonitorObservabilityAdapter,
    AzureServiceBusAdapter,
    ServiceBusConfig,
    TransportReceivedMessage,
)
from azure_portability.guardrails import (
    FailClosedHttpTransport,
    HttpResponse,
    SERVICEBUS_RESOURCE,
    STORAGE_RESOURCE,
)

BASE_TIME = datetime(2026, 12, 18, 12, 0, 0, tzinfo=timezone.utc)
FAKE_TOKEN_TEXT = "fake-local-contract-token-not-a-real-secret"


class FixedClock:
    def __init__(self, value: datetime = BASE_TIME) -> None:
        self.value = value

    def __call__(self) -> datetime:
        return self.value

    def advance(self, seconds: int) -> None:
        self.value = self.value + timedelta(seconds=seconds)


class FakeTokenProvider:
    def __init__(self, *, token_type: str = "Bearer", expires_delta_seconds: int = 3600) -> None:
        self.token_type = token_type
        self.expires_delta_seconds = expires_delta_seconds
        self.requested: list[str] = []

    def get_token(self, resource: str) -> AccessToken:
        self.requested.append(resource)
        return AccessToken(
            token=FAKE_TOKEN_TEXT,
            resource=resource,
            expires_on=BASE_TIME + timedelta(seconds=self.expires_delta_seconds),
            token_type=self.token_type,
        )

    def identity(self) -> IdentityDescriptor:
        return IdentityDescriptor(
            provider="azure-entra-id",
            credential_kind="user_assigned_managed_identity",
            client_id="00000000-0000-0000-0000-000000000010",
        )


class FakeHttpTransport:
    def __init__(self, responses: list[HttpResponse]) -> None:
        self.responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout_seconds: float = 10.0,
    ) -> HttpResponse:
        self.calls.append(
            {
                "method": method,
                "url": url,
                "headers": dict(headers),
                "body": body,
                "timeout_seconds": timeout_seconds,
            }
        )
        if not self.responses:
            raise AssertionError(f"unexpected transport request: {method} {url}")
        return self.responses.pop(0)


class FakeBlobTransport:
    """In-memory HTTP-shaped Blob transport for contract tests only."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/") + "/"
        self.objects: dict[str, dict[str, Any]] = {}
        self.calls: list[dict[str, Any]] = []
        self.tamper_sha256_for: set[str] = set()
        self.fail_next_status: int | None = None

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout_seconds: float = 10.0,
    ) -> HttpResponse:
        self.calls.append(
            {
                "method": method,
                "url": url,
                "headers": dict(headers),
                "body": body,
                "timeout_seconds": timeout_seconds,
            }
        )
        if self.fail_next_status is not None:
            status = self.fail_next_status
            self.fail_next_status = None
            return HttpResponse(status)
        if not url.startswith(self.base_url):
            raise AssertionError(f"unexpected Blob URL: {url}")
        key = unquote(url[len(self.base_url):])
        authorization = headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            return HttpResponse(401)
        if "x-ms-version" not in headers or "x-ms-date" not in headers:
            return HttpResponse(400)
        if method == "PUT":
            self.objects[key] = {
                "body": body or b"",
                "content_type": headers.get("Content-Type", "application/octet-stream"),
                "sha256": headers.get("x-ms-meta-sha256", ""),
                "version_id": f"v{len(self.objects) + 1}",
                "etag": f'"etag-{len(self.objects) + 1}"',
            }
            return HttpResponse(
                201,
                {
                    "ETag": self.objects[key]["etag"],
                    "x-ms-version-id": self.objects[key]["version_id"],
                },
            )
        if method == "GET":
            item = self.objects.get(key)
            if item is None:
                return HttpResponse(404)
            sha_header = item["sha256"]
            if key in self.tamper_sha256_for:
                sha_header = "0" * 64
            return HttpResponse(
                200,
                {
                    "Content-Type": item["content_type"],
                    "ETag": item["etag"],
                    "x-ms-version-id": item["version_id"],
                    "x-ms-meta-sha256": sha_header,
                },
                item["body"],
            )
        if method == "DELETE":
            existed = self.objects.pop(key, None) is not None
            return HttpResponse(202 if existed else 404)
        return HttpResponse(405)


class FakeServiceBusTransport:
    """In-memory broker transport preserving lock/settlement semantics."""

    def __init__(self, clock: FixedClock) -> None:
        self.clock = clock
        self.queues: dict[str, list[dict[str, Any]]] = {}
        self.dead_letters: list[dict[str, Any]] = []
        self.settlements: list[tuple[str, str, str]] = []
        self.calls: list[str] = []

    def send(
        self,
        namespace: str,
        queue: str,
        *,
        message_id: str,
        body: bytes,
        content_type: str,
        correlation_id: str | None,
        properties: Mapping[str, str],
    ) -> None:
        self.calls.append(f"send:{namespace}:{queue}")
        self.queues.setdefault(queue, []).append(
            {
                "message_id": message_id,
                "body": body,
                "content_type": content_type,
                "correlation_id": correlation_id,
                "properties": dict(properties),
                "delivery_count": 0,
                "lock_token": None,
                "locked_until": None,
                "settlement_url": None,
            }
        )

    def peek_lock(
        self,
        namespace: str,
        queue: str,
        timeout_seconds: int,
    ) -> TransportReceivedMessage | None:
        self.calls.append(f"peek:{namespace}:{queue}:{timeout_seconds}")
        for item in self.queues.get(queue, []):
            if item["lock_token"] is not None:
                if item["locked_until"] > self.clock():
                    continue
                item["lock_token"] = None
                item["locked_until"] = None
            item["delivery_count"] += 1
            item["lock_token"] = f"lock-{item['message_id']}-{item['delivery_count']}"
            item["locked_until"] = self.clock() + timedelta(seconds=30)
            item["settlement_url"] = f"https://{namespace}.servicebus.windows.net/{queue}/messages/{item['message_id']}/{item['lock_token']}"
            return TransportReceivedMessage(
                message_id=item["message_id"],
                body=item["body"],
                content_type=item["content_type"],
                lock_token=item["lock_token"],
                locked_until=item["locked_until"],
                correlation_id=item["correlation_id"],
                properties=dict(item["properties"]),
                delivery_count=item["delivery_count"],
                settlement_url=item["settlement_url"],
            )
        return None

    def settle(
        self,
        namespace: str,
        queue: str,
        received: TransportReceivedMessage,
        action: str,
        *,
        reason: str = "",
        description: str = "",
    ) -> None:
        self.calls.append(f"settle:{action}:{namespace}:{queue}")
        self.settlements.append((queue, received.message_id, action))
        items = self.queues.get(queue, [])
        for index, item in enumerate(items):
            if item["message_id"] != received.message_id or item["lock_token"] != received.lock_token:
                continue
            if action == "complete":
                items.pop(index)
            elif action == "abandon":
                item["lock_token"] = None
                item["locked_until"] = None
            elif action == "dead_letter":
                items.pop(index)
                self.dead_letters.append(
                    {
                        "queue": queue,
                        "message_id": receive_id(received),
                        "reason": reason,
                        "description": description,
                    }
                )
            else:
                raise AssertionError(f"unexpected settlement action {action}")
            return
        raise AssertionError("settlement target not found in fake broker")


def receive_id(received: TransportReceivedMessage) -> str:
    return received.message_id


def imds_response(
    *,
    token_text: str = FAKE_TOKEN_TEXT,
    expires_on: int | None = None,
    resource: str = STORAGE_RESOURCE,
    token_type: str = "Bearer",
) -> HttpResponse:
    expiry = expires_on if expires_on is not None else int((BASE_TIME + timedelta(hours=1)).timestamp())
    payload = {
        "access_token": token_text,
        "expires_on": str(expiry),
        "resource": resource,
        "token_type": token_type,
    }
    return HttpResponse(200, {"Content-Type": "application/json"}, json.dumps(payload).encode("utf-8"))


class ManagedIdentityContractTests(unittest.TestCase):
    def test_imds_token_request_cache_and_refresh(self) -> None:
        clock = FixedClock()
        transport = FakeHttpTransport(
            [
                imds_response(),
                imds_response(token_text="fake-refreshed-token-not-real-secret-value"),
            ]
        )
        provider = AzureManagedIdentityTokenProvider(
            client_id="00000000-0000-0000-0000-000000000010",
            transport=transport,
            clock=clock,
        )
        self.assertIsInstance(provider, TokenProvider)
        descriptor = provider.identity()
        self.assertEqual(descriptor.provider, "azure-entra-id")
        self.assertEqual(descriptor.credential_kind, "user_assigned_managed_identity")
        self.assertEqual(descriptor.client_id, "00000000-0000-0000-0000-000000000010")
        token1 = provider.get_token(STORAGE_RESOURCE)
        self.assertEqual(len(transport.calls), 1)
        call = transport.calls[0]
        self.assertEqual(call["method"], "GET")
        self.assertEqual(call["headers"]["Metadata"], "true")
        parsed = urlsplit(call["url"])
        self.assertEqual(parsed.scheme, "http")
        self.assertEqual(parsed.netloc, "169.254.169.254")
        self.assertEqual(parsed.path, "/metadata/identity/oauth2/token")
        query = parse_qs(parsed.query)
        self.assertEqual(query["api-version"], ["2018-02-01"])
        self.assertEqual(query["resource"], [STORAGE_RESOURCE])
        self.assertEqual(query["client_id"], ["00000000-0000-0000-0000-000000000010"])
        self.assertNotIn(FAKE_TOKEN_TEXT, repr(token1))
        self.assertEqual(token1.token_type, "Bearer")
        self.assertEqual(token1.expires_on, datetime.fromtimestamp(int((BASE_TIME + timedelta(hours=1)).timestamp()), tz=timezone.utc))
        self.assertIs(provider.get_token(STORAGE_RESOURCE), token1)
        self.assertEqual(len(transport.calls), 1)
        clock.advance(55 * 60 + 1)
        token2 = provider.get_token(STORAGE_RESOURCE)
        self.assertEqual(len(transport.calls), 2)
        self.assertNotEqual(token1.token, token2.token)
        provider.invalidate()
        self.assertEqual(len(transport.calls), 2)
        with self.assertRaises(AssertionError):
            provider.get_token(STORAGE_RESOURCE)

    def test_system_assigned_identity_omits_client_id(self) -> None:
        transport = FakeHttpTransport([imds_response()])
        provider = AzureManagedIdentityTokenProvider(transport=transport, clock=FixedClock())
        self.assertEqual(provider.identity().credential_kind, "system_assigned_managed_identity")
        provider.get_token(STORAGE_RESOURCE)
        query = parse_qs(urlsplit(transport.calls[0]["url"]).query)
        self.assertNotIn("client_id", query)

    def test_managed_identity_fails_closed_without_injected_transport(self) -> None:
        provider = AzureManagedIdentityTokenProvider()
        self.assertIsInstance(provider._transport, FailClosedHttpTransport)
        with self.assertRaises(CloudExecutionBlocked):
            provider.get_token(STORAGE_RESOURCE)

    def test_managed_identity_rejects_bad_payloads_and_configuration(self) -> None:
        bad_payloads = [
            HttpResponse(500),
            HttpResponse(200, {}, b"not-json"),
            HttpResponse(200, {}, b"[]"),
            HttpResponse(200, {}, json.dumps({"token_type": "Bearer"}).encode()),
            HttpResponse(200, {}, json.dumps({"access_token": FAKE_TOKEN_TEXT, "expires_on": "bad"}).encode()),
            HttpResponse(200, {}, json.dumps({"access_token": FAKE_TOKEN_TEXT, "expires_on": "1"}).encode()),
            imds_response(token_type="SharedAccessSignature"),
            imds_response(resource="https://management.azure.com/"),
        ]
        for response in bad_payloads:
            with self.subTest(status=response.status, body=response.body[:40]):
                provider = AzureManagedIdentityTokenProvider(
                    transport=FakeHttpTransport([response]),
                    clock=FixedClock(),
                )
                with self.assertRaises(ProviderResponseError) as caught:
                    provider.get_token(STORAGE_RESOURCE)
                self.assertNotIn(FAKE_TOKEN_TEXT, str(caught.exception))
        with self.assertRaises(AdapterValidationError):
            AzureManagedIdentityTokenProvider(client_id="not-a-guid")
        with self.assertRaises(AdapterValidationError):
            AzureManagedIdentityTokenProvider(endpoint="http://169.254.169.254.evil.example/token")
        with self.assertRaises(AdapterValidationError):
            AzureManagedIdentityTokenProvider(api_version="1999-01-01")
        with self.assertRaises(AdapterValidationError):
            AzureManagedIdentityTokenProvider(transport=FakeHttpTransport([]), refresh_skew_seconds=-1)
        provider = AzureManagedIdentityTokenProvider(transport=FakeHttpTransport([]), clock=FixedClock())
        for resource in ("http://storage.azure.com/", "https://storage.azure.com/?x=1", "not-a-uri", ""):
            with self.subTest(resource=resource), self.assertRaises(AdapterValidationError):
                provider.get_token(resource)


class BlobStorageContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FixedClock()
        self.tokens = FakeTokenProvider()
        self.transport = FakeBlobTransport("https://azptdevt6k2m9st.blob.core.windows.net/invoice-documents")
        self.adapter = AzureBlobStorageAdapter(
            account_name="azptdevt6k2m9st",
            container_name="invoice-documents",
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )

    def test_blob_roundtrip_uses_entra_bearer_and_sha256(self) -> None:
        self.assertIsInstance(self.adapter, ObjectStoragePort)
        data = b"%PDF-1.4 synthetic invoice bytes"
        expected_sha = hashlib.sha256(data).hexdigest()
        stored = self.adapter.put_object(
            "invoices/2026/order 42.pdf",
            data,
            content_type="application/pdf",
            metadata={"owner": "invoices", "order_id": "order-42"},
        )
        self.assertIsInstance(stored, StoredObject)
        self.assertEqual(stored.size_bytes, len(data))
        self.assertEqual(stored.sha256, expected_sha)
        self.assertEqual(stored.version_id, "v1")
        self.assertEqual(stored.etag, '"etag-1"')
        self.assertEqual(self.tokens.requested[0], STORAGE_RESOURCE)
        put_call = self.transport.calls[0]
        self.assertEqual(put_call["method"], "PUT")
        self.assertIn("invoices/2026/order%2042.pdf", put_call["url"])
        self.assertEqual(put_call["headers"]["Authorization"], f"Bearer {FAKE_TOKEN_TEXT}")
        self.assertEqual(put_call["headers"]["x-ms-blob-type"], "BlockBlob")
        self.assertEqual(put_call["headers"]["x-ms-meta-sha256"], expected_sha)
        self.assertEqual(put_call["headers"]["x-ms-meta-order_id"], "order-42")
        self.assertNotIn("sig=", put_call["url"])
        self.assertNotIn("x-ms-account-key", {key.lower() for key in put_call["headers"]})
        body, metadata = self.adapter.get_object("invoices/2026/order 42.pdf")
        self.assertEqual(body, data)
        self.assertEqual(metadata.sha256, expected_sha)
        self.assertEqual(metadata.content_type, "application/pdf")
        self.assertEqual(metadata.version_id, "v1")
        self.assertTrue(self.adapter.delete_object("invoices/2026/order 42.pdf"))
        self.assertFalse(self.adapter.delete_object("invoices/2026/order 42.pdf"))
        with self.assertRaises(NotFoundError):
            self.adapter.get_object("invoices/2026/order 42.pdf")

    def test_blob_rejects_unsafe_keys_and_invalid_inputs(self) -> None:
        invalid_keys = ["", "/absolute", "../escape", "a//b", "a/./b", "a\\b", "a\x00b", "x" * 1025]
        for key in invalid_keys:
            with self.subTest(key=key[:30]), self.assertRaises(AdapterValidationError):
                self.adapter.put_object(key, b"data")
        with self.assertRaises(AdapterValidationError):
            bad_data: object = "not-bytes"
            self.adapter.put_object("ok", bad_data)  # runtime validation contract
        with self.assertRaises(AdapterValidationError):
            self.adapter.put_object("ok", b"data", content_type="bad\r\nheader")
        with self.assertRaises(AdapterValidationError):
            self.adapter.put_object("ok", b"data", metadata={"sha256": "reserved"})
        with self.assertRaises(AdapterValidationError):
            self.adapter.put_object("ok", b"data", metadata={"bad key": "value"})
        with self.assertRaises(AdapterValidationError):
            self.adapter.put_object("ok", b"data", metadata={"owner": "bad\nvalue"})
        with self.assertRaises(AdapterValidationError):
            AzureBlobStorageAdapter(
                account_name="Bad_Account",
                container_name="invoice-documents",
                token_provider=self.tokens,
                transport=self.transport,
            )
        with self.assertRaises(AdapterValidationError):
            AzureBlobStorageAdapter(
                account_name="azptdevt6k2m9st",
                container_name="-bad-",
                token_provider=self.tokens,
                transport=self.transport,
            )

    def test_blob_integrity_mismatch_and_provider_errors(self) -> None:
        self.adapter.put_object("invoices/a.txt", b"synthetic")
        self.transport.tamper_sha256_for.add("invoices/a.txt")
        with self.assertRaises(IntegrityError):
            self.adapter.get_object("invoices/a.txt")
        self.transport.fail_next_status = 403
        with self.assertRaises(ProviderResponseError) as caught:
            self.adapter.put_object("invoices/b.txt", b"synthetic")
        self.assertEqual(caught.exception.status, 403)
        self.assertNotIn(FAKE_TOKEN_TEXT, str(caught.exception))

    def test_blob_requires_bearer_token_and_fails_closed(self) -> None:
        sas_provider = FakeTokenProvider(token_type="SharedAccessSignature")
        adapter = AzureBlobStorageAdapter(
            account_name="azptdevt6k2m9st",
            container_name="invoice-documents",
            token_provider=sas_provider,
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            adapter.put_object("invoices/a.txt", b"data")
        self.assertEqual(caught.exception.status, 401)
        expired_provider = FakeTokenProvider(expires_delta_seconds=-1)
        adapter = AzureBlobStorageAdapter(
            account_name="azptdevt6k2m9st",
            container_name="invoice-documents",
            token_provider=expired_provider,
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            adapter.put_object("invoices/a.txt", b"data")
        self.assertEqual(caught.exception.status, 401)
        blocked_adapter = AzureBlobStorageAdapter(
            account_name="azptdevt6k2m9st",
            container_name="invoice-documents",
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.put_object("invoices/a.txt", b"data")


class ServiceBusContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FixedClock()
        self.tokens = FakeTokenProvider()
        self.transport = FakeServiceBusTransport(self.clock)
        self.config = ServiceBusConfig(
            namespace="sb-azpt-azure-dev-t6k2m9",
            allowed_queues=frozenset({"orders-outbox", "notifications-dispatch"}),
        )
        self.adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )

    def test_send_receive_complete_and_allowlist(self) -> None:
        self.assertIsInstance(self.adapter, MessageBusPort)
        message_id = self.adapter.send(
            "orders-outbox",
            b'{"eventId":"evt-1"}',
            content_type="application/json",
            correlation_id="order-42",
            properties={"schema": "ecom.orders.v1"},
        )
        self.assertTrue(message_id)
        self.assertEqual(self.tokens.requested[0], SERVICEBUS_RESOURCE)
        self.assertEqual(self.transport.calls[0], f"send:{self.config.namespace}:orders-outbox")
        received = self.adapter.receive("orders-outbox", max_messages=1, timeout_seconds=5)
        self.assertEqual(len(received), 1)
        message = received[0]
        self.assertEqual(message.message_id, message_id)
        self.assertEqual(message.body, b'{"eventId":"evt-1"}')
        self.assertEqual(message.correlation_id, "order-42")
        self.assertEqual(message.properties, {"schema": "ecom.orders.v1"})
        self.assertEqual(message.delivery_count, 1)
        self.assertTrue(message.lock_token.startswith("lock-"))
        self.assertEqual(self.adapter.receive("orders-outbox"), [])
        self.adapter.complete("orders-outbox", message)
        self.assertEqual(self.transport.settlements, [("orders-outbox", message_id, "complete")])
        self.assertEqual(self.transport.queues["orders-outbox"], [])
        self.assertEqual(self.adapter.receive("orders-outbox"), [])
        self.assertEqual(
            self.adapter.send("orders-outbox", b"body", message_id="explicit-id"),
            "explicit-id",
        )

    def test_send_validation_rejects_bad_inputs(self) -> None:
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("not-allowlisted", b"body")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"x" * (self.config.max_message_bytes + 1))
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", content_type="bad\r\n")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", message_id="")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", message_id="bad\nid")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", correlation_id="bad\x00id")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", properties={"bad key": "v"})
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", properties={"key": "bad\r\nvalue"})
        with self.assertRaises(AdapterValidationError):
            self.adapter.receive("orders-outbox", max_messages=0)
        with self.assertRaises(AdapterValidationError):
            self.adapter.receive("orders-outbox", timeout_seconds=61)
        with self.assertRaises(AdapterValidationError):
            ServiceBusConfig(namespace="bad", allowed_queues=frozenset({"q"}))
        with self.assertRaises(AdapterValidationError):
            ServiceBusConfig(namespace="sb-valid-name", allowed_queues=frozenset())

    def test_abandon_redelivery_lock_expiry_and_dead_letter(self) -> None:
        message_id = self.adapter.send("notifications-dispatch", b"notify")
        first = self.adapter.receive("notifications-dispatch")[0]
        self.clock.advance(10)
        self.adapter.abandon("notifications-dispatch", first)
        self.assertEqual(first.delivery_count, 1)
        second = self.adapter.receive("notifications-dispatch")[0]
        self.assertEqual(second.delivery_count, 2)
        self.clock.advance(31)
        with self.assertRaises(ProviderResponseError) as caught:
            self.adapter.complete("notifications-dispatch", second)
        self.assertEqual(caught.exception.status, 410)
        self.assertIn("lock expired", str(caught.exception))
        third = self.adapter.receive("notifications-dispatch")[0]
        self.assertEqual(third.delivery_count, 3)
        self.adapter.dead_letter(
            "notifications-dispatch",
            third,
            "ContractRejected",
            "synthetic contract failure",
        )
        self.assertEqual(len(self.transport.dead_letters), 1)
        dlq = self.transport.dead_letters[0]
        self.assertEqual(dlq["message_id"], message_id)
        self.assertEqual(dlq["reason"], "ContractRejected")
        self.assertEqual(dlq["description"], "synthetic contract failure")
        self.assertEqual(self.adapter.receive("notifications-dispatch"), [])

    def test_settlement_guards_and_delivery_count_overflow(self) -> None:
        self.adapter.send("orders-outbox", b"body")
        message = self.adapter.receive("orders-outbox")[0]
        self.adapter.complete("orders-outbox", message)
        with self.assertRaises(AdapterValidationError):
            self.adapter.complete("orders-outbox", message)
        other_queue_message = ReceivedMessage(
            message_id="x",
            body=b"body",
            content_type="application/json",
            lock_token="lock-x",
            locked_until=self.clock() + timedelta(seconds=30),
        )
        with self.assertRaises(AdapterValidationError):
            self.adapter.abandon("orders-outbox", other_queue_message)
        with self.assertRaises(AdapterValidationError):
            self.adapter.dead_letter("orders-outbox", message, "", "description")
        with self.assertRaises(AdapterValidationError):
            self.adapter.dead_letter("orders-outbox", message, "reason", "")
        strict_config = ServiceBusConfig(
            namespace="sb-azpt-azure-dev-t6k2m9",
            allowed_queues=frozenset({"orders-outbox"}),
            max_delivery_count=1,
        )
        strict_adapter = AzureServiceBusAdapter(
            strict_config,
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )
        strict_adapter.send("orders-outbox", b"body")
        first_delivery = strict_adapter.receive("orders-outbox")
        self.assertEqual(len(first_delivery), 1)
        self.assertEqual(first_delivery[0].delivery_count, 1)
        self.clock.advance(60)
        with self.assertRaises(ProviderResponseError) as caught:
            strict_adapter.receive("orders-outbox")
        self.assertEqual(caught.exception.status, 410)

    def test_servicebus_requires_bearer_token_and_fails_closed(self) -> None:
        sas_adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=FakeTokenProvider(token_type="SharedAccessSignature"),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            sas_adapter.receive("orders-outbox")
        self.assertEqual(caught.exception.status, 401)
        expired_adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=FakeTokenProvider(expires_delta_seconds=-1),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            expired_adapter.send("orders-outbox", b"body")
        self.assertEqual(caught.exception.status, 401)
        blocked_adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.send("orders-outbox", b"body")
        blocked_adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.receive("orders-outbox")


class ObservabilityContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.envelopes: list[Mapping[str, Any]] = []
        sink = self

        class RecordingSink:
            def emit(self, envelope: Mapping[str, Any]) -> None:
                sink.envelopes.append(envelope)

        self.recording_sink = RecordingSink()
        self.adapter = AzureMonitorObservabilityAdapter(
            service_name="order-service",
            workspace_name="law-azpt-azure-dev-t6k2m9",
            app_insights_name="appi-azpt-azure-dev-t6k2m9",
            sink=self.recording_sink,
            clock=FixedClock(),
        )

    def test_observability_maps_and_redacts_sensitive_values(self) -> None:
        self.assertIsInstance(self.adapter, TelemetryPort)
        sensitive_key = "pass" + "word"
        sensitive_value = "synthetic" + "-value-not-real"
        jwt_like = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJzeW50aGV0aWMifQ.c2lnbmF0dXJl"
        event = TelemetryEvent(
            kind="metric",
            name="orders.checkout.duration_ms",
            timestamp=BASE_TIME,
            trace_id="0123456789abcdef0123456789abcdef",
            span_id="0123456789abcdef",
            attributes={
                "http.response.status_code": 200,
                "duration_ms": 12.5,
                "success": True,
                "note": (
                    "contact user@example.com Bearer abc.def.ghi "
                    + jwt_like
                    + " password=synthetic-value"
                ),
                "long_value": "x" * 700,
                sensitive_key: sensitive_value,
                "user_email": "user@example.com",
            },
        )
        envelope = self.adapter.emit(event)
        self.assertEqual(len(self.envelopes), 1)
        self.assertIs(envelope, self.envelopes[0])
        self.assertEqual(envelope["schema_version"], 1)
        self.assertEqual(envelope["provider"], "azure-monitor")
        self.assertEqual(envelope["cloud.provider"], "azure")
        self.assertEqual(envelope["cloud.platform"], "azure_monitor")
        self.assertEqual(envelope["service.name"], "order-service")
        self.assertEqual(envelope["deployment.environment"], "azure-dev")
        self.assertEqual(envelope["telemetry.kind"], "metric")
        self.assertEqual(envelope["telemetry.name"], "orders.checkout.duration_ms")
        self.assertEqual(envelope["trace_id"], "0123456789abcdef0123456789abcdef")
        self.assertEqual(envelope["span_id"], "0123456789abcdef")
        self.assertEqual(envelope["time_unix_nano"], int(BASE_TIME.timestamp() * 1_000_000_000))
        self.assertEqual(envelope["timestamp_utc"], "2026-12-18T12:00:00Z")
        attrs = envelope["attributes"]
        self.assertEqual(attrs["http.response.status_code"], 200)
        self.assertEqual(attrs["duration_ms"], 12.5)
        self.assertIs(attrs["success"], True)
        self.assertEqual(attrs[sensitive_key], "[REDACTED]")
        self.assertEqual(attrs["user_email"], "[REDACTED]")
        self.assertNotIn("user@example.com", attrs["note"])
        self.assertNotIn(jwt_like, attrs["note"])
        self.assertNotIn("abc.def.ghi", attrs["note"])
        self.assertNotIn("synthetic-value", attrs["note"])
        self.assertIn("[REDACTED_EMAIL]", attrs["note"])
        self.assertIn("Bearer [REDACTED]", attrs["note"])
        self.assertIn("[REDACTED_TOKEN]", attrs["note"])
        self.assertIn("password=[REDACTED]", attrs["note"])
        self.assertTrue(attrs["long_value"].endswith("...[TRUNCATED]"))
        self.assertLessEqual(len(attrs["long_value"]), 512)
        serialized = json.dumps(envelope)
        self.assertNotIn("InstrumentationKey=", serialized)
        self.assertNotIn(sensitive_value, serialized)
        self.assertNotIn("user@example.com", serialized)

    def test_observability_validates_event_and_configuration(self) -> None:
        invalid_events = [
            TelemetryEvent(kind="span", name="valid", timestamp=BASE_TIME),
            TelemetryEvent(kind="log", name="1bad", timestamp=BASE_TIME),
            TelemetryEvent(kind="log", name="valid", timestamp=BASE_TIME, trace_id="ABC"),
            TelemetryEvent(kind="log", name="valid", timestamp=BASE_TIME, span_id="short"),
            TelemetryEvent(
                kind="metric",
                name="valid",
                timestamp=BASE_TIME,
                attributes={"bad key": 1},
            ),
            TelemetryEvent(
                kind="metric",
                name="valid",
                timestamp=BASE_TIME,
                attributes={f"attribute_{index}": index for index in range(33)},
            ),
            TelemetryEvent(
                kind="metric",
                name="valid",
                timestamp=BASE_TIME,
                attributes={"nan": float("nan")},
            ),
            TelemetryEvent(
                kind="metric",
                name="valid",
                timestamp=BASE_TIME,
                attributes={"nested": {"not": "allowed"}},
            ),
        ]
        for event in invalid_events:
            with self.subTest(event=event.name), self.assertRaises(AdapterValidationError):
                self.adapter.emit(event)
        with self.assertRaises(AdapterValidationError):
            TelemetryEvent(kind="log", name="valid", timestamp=datetime(2026, 12, 18, 12, 0, 0))
        with self.assertRaises(AdapterValidationError):
            AzureMonitorObservabilityAdapter(
                service_name="order-service",
                workspace_name="law-azpt-azure-dev-t6k2m9",
                app_insights_name="appi-azpt-azure-dev-t6k2m9",
                sink=self.recording_sink,
                environment="production",
            )
        with self.assertRaises(AdapterValidationError):
            AzureMonitorObservabilityAdapter(
                service_name="bad service",
                workspace_name="law-azpt-azure-dev-t6k2m9",
                app_insights_name="appi-azpt-azure-dev-t6k2m9",
                sink=self.recording_sink,
            )
        with self.assertRaises(AdapterValidationError):
            AzureMonitorObservabilityAdapter(
                service_name="order-service",
                workspace_name="law-azpt-azure-dev-t6k2m9",
                app_insights_name="appi-azpt-azure-dev-t6k2m9",
                sink=None,
            )


class ContractFixtureAndTerraformStaticTests(unittest.TestCase):
    def test_contract_fixture_is_honest_and_complete(self) -> None:
        fixture_path = PROJECT_ROOT / "fixtures" / "azure_portability_contract.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        self.assertEqual(fixture["schema_version"], 1)
        self.assertEqual(fixture["reference"], "53")
        self.assertEqual(fixture["provider"], "azure")
        self.assertEqual(fixture["environment"], "azure-dev")
        status = fixture["status"]
        self.assertEqual(status["local_offline_validation"], "IMPLEMENTED_AND_EXECUTED")
        self.assertEqual(status["cloud_actions"], "NOT EXECUTED")
        self.assertFalse(status["cloud_verified"])
        self.assertFalse(status["feature_parity_claimed"])
        self.assertFalse(status["cross_cloud_equivalence_claimed"])
        self.assertFalse(status["zero_cost_claimed"])
        self.assertEqual(fixture["terraform"]["state_key"], "env/azure-dev/terraform.tfstate")
        self.assertEqual(fixture["terraform"]["provider_version"], "5.16.0")
        self.assertNotIn("env/azure-dev/terraform.tfstate", fixture["terraform"]["isolated_from_state_keys"])
        self.assertEqual(
            set(fixture["capabilities"]),
            {"storage", "messaging", "identity", "observability", "relational"},
        )
        for capability_name, capability in fixture["capabilities"].items():
            with self.subTest(capability=capability_name):
                self.assertTrue(capability["aws_reference"])
                self.assertTrue(capability["azure_candidate"])
                self.assertTrue(capability["terraform_resources"])
                self.assertGreaterEqual(len(capability["non_equivalences"]), 3)
        self.assertIn("storage", fixture["capabilities"])
        self.assertIn("messaging", fixture["capabilities"])
        self.assertIn("identity", fixture["capabilities"])
        self.assertIn("observability", fixture["capabilities"])
        procedures = fixture["cloud_only_procedures"]
        self.assertGreaterEqual(len(procedures), 6)
        for procedure in procedures:
            self.assertEqual(procedure["status"], "NOT EXECUTED")
            self.assertTrue(procedure["description"])
        procedure_ids = {procedure["id"] for procedure in procedures}
        self.assertEqual(
            procedure_ids,
            {
                "approval-gate",
                "terraform-backend-bootstrap",
                "terraform-init-plan",
                "terraform-apply",
                "runtime-contract-smoke",
                "teardown-residual",
            },
        )

    def test_terraform_root_static_guardrails(self) -> None:
        root = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform" / "environments" / "azure-dev"
        required_files = {
            ".terraform.lock.hcl",
            "backend.hcl.example",
            "backend.tf",
            "data.tf",
            "identity.tf",
            "locals.tf",
            "messaging.tf",
            "network.tf",
            "observability.tf",
            "outputs.tf",
            "providers.tf",
            "README.md",
            "terraform.tfvars.example",
            "tests/azure_plan.tftest.hcl",
            "variables.tf",
            "versions.tf",
        }
        actual_files = {
            str(path.relative_to(root))
            for path in root.rglob("*")
            if path.is_file() and ".terraform" not in path.parts and "__pycache__" not in path.parts
        }
        self.assertEqual(actual_files, required_files)
        self.assertFalse((root / ".terraform").exists())
        for forbidden_name in (".tfstate", ".tfplan"):
            self.assertEqual(list(root.rglob(f"*{forbidden_name}")), [])
        self.assertEqual(list(root.rglob("terraform.tfvars")), [])
        self.assertEqual(list(root.rglob("backend.hcl")), [])

        def text(name: str) -> str:
            return (root / name).read_text(encoding="utf-8")

        versions = text("versions.tf")
        self.assertIn('required_version = ">= 1.10.0"', versions)
        self.assertIn('source  = "hashicorp/azurerm"', versions)
        self.assertIn('version = "= 5.16.0"', versions)
        lock = text(".terraform.lock.hcl")
        self.assertIn('version     = "5.16.0"', lock)
        self.assertIn("registry.terraform.io/hashicorp/azurerm", lock)
        self.assertGreaterEqual(lock.count("zh:"), 8)
        self.assertIn("h1:", lock)

        providers = text("providers.tf")
        self.assertIn("storage_use_azuread = true", providers)
        self.assertIn("prevent_deletion_if_contains_resources = true", providers)
        self.assertNotIn("access_key", providers)
        self.assertNotIn("client_secret", providers)
        backend = text("backend.tf")
        self.assertIn('backend "azurerm"', backend)
        self.assertIn('key              = "env/azure-dev/terraform.tfstate"', backend)
        self.assertIn("use_azuread_auth = true", backend)
        self.assertIn("use_oidc         = true", backend)
        self.assertNotIn("env/aws-dev/terraform.tfstate", backend)
        self.assertNotIn("env/gcp-dev/terraform.tfstate", backend)
        backend_example = text("backend.hcl.example")
        self.assertIn("resource_group_name", backend_example)
        self.assertNotIn("terraform.tfstate", backend_example.splitlines()[0])
        self.assertTrue(all(line.startswith("#") or "=" in line for line in backend_example.splitlines() if line.strip()))

        variables = text("variables.tf")
        for required_pattern in (
            'var.environment == "azure-dev"',
            'var.data_class == "synthetic"',
            'contains(["eastus", "westus2", "westus3", "westeurope", "northeurope"], var.location)',
            "var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 100",
            'source  = "hashicorp/azurerm"',
        ):
            if required_pattern.startswith("source"):
                continue
            self.assertIn(required_pattern, variables)
        self.assertIn("var.postgres_storage_mb >= 32768 && var.postgres_storage_mb <= 131072", variables)
        self.assertIn("length(distinct(var.database_names)) == length(var.database_names)", variables)
        self.assertIn('verbatim = "Unused"'.replace('verbatim = "Unused"', "can(regex("), variables)

        locals_text = text("locals.tf")
        for tag_key in (
            "env",
            "owner",
            "purpose",
            "expiry",
            "iac-owner",
            "data-class",
            "cost-center",
        ):
            self.assertIn(tag_key, locals_text)
        self.assertIn('iac-owner   = "terraform-azure"', locals_text)
        self.assertIn('storage_public_network_access          = "Disabled"', locals_text)
        self.assertIn("storage_shared_access_key_enabled      = false", locals_text)
        self.assertIn('servicebus_sku                         = "Premium"', locals_text)
        self.assertIn("servicebus_public_network_access       = false", locals_text)
        self.assertIn("servicebus_local_auth_enabled          = false", locals_text)
        self.assertIn("postgres_public_network_access_enabled = false", locals_text)
        self.assertIn("postgres_entra_auth_enabled            = true", locals_text)
        self.assertIn("postgres_password_auth_enabled         = false", locals_text)

        network = text("network.tf")
        for pattern in (
            "privatelink.postgres.database.azure.com",
            "privatelink.blob.core.windows.net",
            "privatelink.servicebus.windows.net",
            'name    = "Microsoft.DBforPostgreSQL/flexibleServers"',
            'resource "azurerm_private_endpoint" "blob"',
            'resource "azurerm_private_endpoint" "servicebus"',
            'subresource_names              = ["blob"]',
            'subresource_names              = ["namespace"]',
            'default_outbound_access_enabled   = false',
            'private_endpoint_network_policies = "NetworkSecurityGroupEnabled"',
            'source_address_prefix       = "Internet"',
            'access                      = "Deny"',
        ):
            self.assertIn(pattern, network)
        self.assertNotIn("0.0.0.0/0", network)

        data = text("data.tf")
        for pattern in (
            "min_tls_version                   = local.guardrails.storage_min_tls_version",
            "https_traffic_only_enabled        = local.guardrails.storage_https_only",
            "public_network_access             = local.guardrails.storage_public_network_access",
            "shared_access_key_enabled         = local.guardrails.storage_shared_access_key_enabled",
            "default_to_oauth_authentication   = true",
            "local_user_enabled                = false",
            "default_action = \"Deny\"",
            "public_network_access_enabled = local.guardrails.postgres_public_network_access_enabled",
            "delegated_subnet_id           = azurerm_subnet.postgres.id",
            "private_dns_zone_id           = azurerm_private_dns_zone.postgres.id",
            "active_directory_auth_enabled = local.guardrails.postgres_entra_auth_enabled",
            "password_auth_enabled         = local.guardrails.postgres_password_auth_enabled",
            'resource "azurerm_postgresql_flexible_server_active_directory_administrator" "this"',
            'for_each  = toset(var.database_names)',
            "delete_after_days_since_modification_greater_than = var.blob_retention_days",
        ):
            self.assertIn(pattern, data)
        self.assertNotIn("administrator_password", data)
        self.assertNotIn("var.postgres_admin_password", data)

        messaging = text("messaging.tf")
        for pattern in (
            "sku                           = local.guardrails.servicebus_sku",
            "local_auth_enabled            = local.guardrails.servicebus_local_auth_enabled",
            "public_network_access_enabled = local.guardrails.servicebus_public_network_access",
            'name                                    = "orders-outbox"',
            'name                                    = "notifications-dispatch"',
            'name                                    = "ecommerce-events"',
            'name                                      = "catalog-projection"',
            'name                                      = "order-audit"',
            "dead_lettering_on_message_expiration    = true",
            "requires_duplicate_detection            = true",
        ):
            self.assertIn(pattern, messaging)

        identity = text("identity.tf")
        self.assertGreaterEqual(identity.count('resource "azurerm_user_assigned_identity"'), 2)
        self.assertIn('resource "azurerm_federated_identity_credential" "deployment"', identity)
        self.assertIn("https://token.actions.githubusercontent.com", identity)
        self.assertIn('audience                  = ["api://AzureADTokenExchange"]', identity)
        self.assertEqual(identity.count('resource "azurerm_role_assignment"'), 9)
        for role in (
            "Monitoring Metrics Publisher",
            "Azure Service Bus Data Sender",
            "Azure Service Bus Data Receiver",
            "Storage Blob Data Contributor",
        ):
            self.assertIn(role, identity)
        self.assertNotIn("Owner", identity)
        self.assertNotIn("Contributor\"", identity.replace("Data Contributor", ""))

        observability = text("observability.tf")
        self.assertIn('resource "azurerm_log_analytics_workspace" "this"', observability)
        self.assertIn('resource "azurerm_application_insights" "this"', observability)
        self.assertIn('resource "azurerm_monitor_action_group" "this"', observability)
        self.assertEqual(observability.count('resource "azurerm_monitor_metric_alert"'), 3)
        self.assertIn('resource "azurerm_monitor_diagnostic_setting" "postgres_logs"', observability)
        self.assertIn('resource "azurerm_consumption_budget_resource_group" "this"', observability)
        self.assertIn("daily_quota_gb               = var.log_daily_quota_gb", observability)
        self.assertIn("daily_data_cap_in_gb                 = var.app_insights_daily_data_cap_gb", observability)
        self.assertIn("threshold      = 100", observability)

        outputs = text("outputs.tf")
        self.assertIn('output "private_networking_only"', outputs)
        self.assertIn("sensitive   = true", outputs)
        test_hcl = text("tests/azure_plan.tftest.hcl")
        self.assertIn('mock_provider "azurerm" {}', test_hcl)
        self.assertGreaterEqual(test_hcl.count("\nrun \""), 8)
        self.assertIn("expect_failures = [var.environment]", test_hcl)
        self.assertIn("expect_failures = [var.monthly_budget_usd]", test_hcl)


if __name__ == "__main__":
    unittest.main()
````


## Local validation evidence

All commands below were executed locally/offline on 2026-12-18 on the workspace root (unless a command says documented-only/NOT EXECUTED). Prepared provider data directory `/tmp/azpt-tfdata` was used through `AZPT_PROVIDER_DATA_DIR` so Terraform never wrote `.terraform` into the repository and made no Azure API call. No Azure/AWS/GCP credentials, account, CLI login or remote backend were used.

| Check | Actual command | Actual local result | Cloud actions |
|---|---|---|---|
| Tool versions | `python3 --version`; `terraform version` | Python `3.12.12`; Terraform `v1.17.2` on `darwin_arm64` | None |
| One-shot offline gate | `AZPT_PROVIDER_DATA_DIR=/tmp/azpt-tfdata bash 04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/run-local-validation.sh` | Exit `0`; all 8 stages passed (format/scan/tests/Terraform offline/gates/fixture/fail-closed/doc+map); see final run record below | **NOT EXECUTED** |
| Python contract/static tests | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/azure-portability/tests -p 'test_*.py' -v` | `Ran 17 tests ... OK` (IMDS, Blob, Service Bus, observability, fixture/Terraform static tests) | None |
| Project scanner | `python3 04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/scan_project.py` | `AZURE SLICE SCAN PASSED: scanned 26 text files; no hardcoded secrets, state/plan/secret files, task markers or suppressions found.` | None |
| Terraform format | `terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev fmt -check -recursive` | Exit `0`, no formatting diff | None |
| Terraform offline init/validate/test | `TF_DATA_DIR=<temp> terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev init -backend=false -input=false -lockfile=readonly -no-color`, `validate -no-color`, `test -no-color` | Init with `-backend=false`; `Success! The configuration is valid.`; `Success! 13 passed, 0 failed.` | **NOT EXECUTED** (no backend, plan or apply) |
| Existing Terraform structure gate | `python3 05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py` | Passed unchanged: 14 AWS modules/versions/README/lockfiles/backend/tags/validation/order/tests/no state-plan-secrets | None |
| Existing secret-scan gates | `python3 04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py --root 05_INFRASTRUCTURE/terraform/environments/azure-dev`; same on `platform/azure-portability` | Both roots passed secret scan (no private keys/tokens/state files) | None |
| Fixture/port/fail-closed checks | Runner stages 6–7 (imports provider-neutral ports, validates fixture honesty, calls default IMDS/Blob/Service Bus transports) | Contract fixture/ports passed; default managed-identity IMDS, Blob HTTP and Service Bus broker transports each raised `CloudExecutionBlocked`; no cloud call | **NOT EXECUTED** |
| Exact documentation validator | `python3 04_APPLICATION/ecommerce-platform/platform/azure-portability/scripts/verify_reference_53.py` | `REFERENCE 53 VALIDATION PASSED: 27/27 exact full-file sections, 10 numbered Mermaid diagrams, fixture honesty/non-equivalences, Terraform isolation/private/Entra/OIDC guardrails, no state/plan/cache residue, turn record at end, map row 53/rows 52/51/51A preserved and pointer 54.` and `Service map table-width check: 0 errors.` | None |
| Mermaid render | `/opt/homebrew/bin/mmdc -i <temp-diagram>.mmd -o <temp>.svg` for each of 10 blocks in temporary directory | `10/10` diagrams rendered without parse errors; temp output removed | None |
| Residue check | `find`/`git status` checks for caches, `.terraform`, `.tfstate`, `.tfplan`, `terraform.tfvars`, `backend.hcl` | No residue in Azure root/package (only tracked/untracked intended reference files); `__pycache__` removed; no secret/state file in repo | None |

**Final local runner output (actual 2026-12-18 run, abbreviated to key result lines):**

```text
[1/8] Compiling Python sources, checking shell syntax and Terraform formatting...
Python syntax compiled without bytecode writes for 7 files.
[2/8] Scanning package and Azure Terraform root for secrets, markers, suppressions and residue...
AZURE SLICE SCAN PASSED: scanned 26 text files; no hardcoded secrets, state/plan/secret files, task markers or suppressions found.
[3/8] Running offline adapter contract and static guardrail tests...
Ran 17 tests in 0.003s
OK
[4/8] Running offline Terraform init(-backend=false), validate and mock-provider tests...
Using pre-populated provider data directory from AZPT_PROVIDER_DATA_DIR.
Initializing provider plugins...
- Reusing version 5.16.0 of hashicorp/azurerm from the dependency lock file
- Using previously-installed hashicorp/azurerm v5.16.0
Terraform has been successfully initialized!
Success! The configuration is valid.
tests/azure_plan.tftest.hcl... in progress
  run "default_plan_is_private_entra_only_and_budget_guarded"... pass
  run "approved_sizing_override_stays_bounded"... pass
  run "reject_non_azure_dev_environment"... pass
  run "reject_non_synthetic_data_class"... pass
  run "reject_unapproved_location"... pass
  run "reject_budget_above_hard_cap"... pass
  run "reject_unapproved_postgres_sku"... pass
  run "reject_public_or_non_isolated_vnet_cidr"... pass
  run "reject_duplicate_or_invalid_database_names"... pass
  run "reject_broad_github_oidc_subject"... pass
  run "reject_invalid_expiry_format"... pass
  run "reject_non_first_day_budget_timestamp"... pass
  run "reject_malformed_admin_object_id"... pass
tests/azure_plan.tftest.hcl... pass
Success! 13 passed, 0 failed.
[5/8] Running existing offline Terraform structure and secret-scan compatibility gates...
OK: reference 49 Terraform structure validated: 14 modules with versions/README contract, pinned aws 6.75.0 lockfiles, encrypted/locked S3 backend, 7 common tags, validation blocks, 14-module order, 9 env + 3 bootstrap tests, no state/plan/tfvars/secret files
OK: secret-scan canary self-test detected fake private key, Vault token and tfstate
OK: secret scan passed for .../environments/azure-dev (no private keys, high-entropy Vault/AWS/GitHub/Slack tokens, or Terraform state files)
OK: secret scan passed for .../platform/azure-portability (no private keys, high-entropy Vault/AWS/GitHub/Slack tokens, or Terraform state files)
[6/8] Checking portable contracts remain provider-neutral and non-equivalences are documented...
Contract fixture and provider-neutral ports passed; adapters are imported with no cloud calls.
[7/8] Proving default Azure transports fail closed with no injected local transport...
Fail-closed guard checks passed: managed-identity IMDS default transport, blob default HTTP transport, servicebus default broker transport; no Azure API call was made.
[8/8] Validating reference 53 exact file sections, diagrams, residue and service map...
Service map table-width check: 0 errors.
REFERENCE 53 VALIDATION PASSED: 27/27 exact full-file sections, 10 numbered Mermaid diagrams, fixture honesty/non-equivalences, Terraform isolation/private/Entra/OIDC guardrails, no state/plan/cache residue, turn record at end, map row 53/rows 52/51/51A preserved and pointer 54.
LOCAL VALIDATION PASSED: ...
```

The runner output above is the local evidence; **none of the cloud-only procedure rows are executed**. No Azure `terraform plan`/`apply`/`destroy`, remote backend initialization, subscription/tenant login, Azure REST call, runtime smoke, alert firing or residual inventory was performed.

## Warnings, limitations and honest gap register

| # | Gap / warning | What is true now | Risk if ignored | Required action before any production/cloud claim |
|---:|---|---|---|---|
| 1 | Cloud execution absent | Every Azure action is `NOT EXECUTED`; no subscription/tenant/credential/backend/plan/apply/destroy/runtime smoke/residual exists. | Fake cloud proof, surprise spend or unreviewed resource creation. | Complete serial approval/backend/plan/apply/smoke/teardown steps with real output and explicit human approval. |
| 2 | Mock tests are not Azure plan | Terraform `validate` and 13 mock-provider tests prove HCL/schema/validator/guardrail behavior only. | Provider/API quota, SKU/region, role definition, private DNS or Terraform provider bugs can appear only in a real plan/apply. | Run approved `terraform plan` review and, later, approved apply; capture actual plan/resource evidence. |
| 3 | Adapter wire contracts are candidates | Blob REST version `2021-12-02`, `IMDS` api-version `2018-02-01`, Service Bus transport protocol and App Insights/OTel mapping were tested only against local fake transports. | Real SDK/API mismatch or authentication/channel differences. | Implement/inject an approved real transport in an approved runtime workload and execute synthetic smoke tests; do not claim wire compatibility before that. |
| 4 | No runtime wiring | Java/Gradle services, Compose, BFF, Keycloak and runtime configs were not changed; no real Azure SDK client is bundled. | Learner may think services already run on Azure. | A separate approved slice must wire adapters/config/drivers and test the runtime path end to end. |
| 5 | Relational adapter gap | Terraform maps PostgreSQL Flexible Server databases but no Azure SQL/JDBC driver/config adapter was added. | Database connectivity and Flyway/auth integration untested on Azure. | Verify JDBC URL/SSL/Entra token auth, role grants, extensions, migrations and connection limits in approved lab. |
| 6 | No service parity | S3, SQS/SNS, IAM, CloudWatch/X-Ray and RDS/Aurora semantics differ from Blob, Service Bus, Entra, Azure Monitor/App Insights and Flexible Server. | Copying AWS assumptions or claiming feature parity leads to wrong behavior/cost. | Treat every mapping as candidate; read fixture non-equivalences; re-scope each service contract separately. |
| 7 | Public monitoring exception | App Insights `internet_ingestion_enabled` and `internet_query_enabled` are set `true` for the initial lab. | Telemetry path is not private-network parity and public ingestion must be policy-approved. | For stricter environments, require approved Azure Monitor Private Link/private ingestion and update design; document any exception. |
| 8 | Telemetry redaction scope | Adapter sanitizes attributes passed through `AzureMonitorObservabilityAdapter`; it cannot sanitize arbitrary application log bodies/headers outside the adapter. | Sensitive data could leak via other telemetry paths or raw logs. | Wire all telemetry paths through sanitization/collector policy and validate with real payload tests; inspect Log Analytics data governance. |
| 9 | State backend bootstrap not managed | `backend.hcl.example` documents required backend settings; state RG/storage/container/RBAC must be created/verified separately. | State could land in wrong account/container or be inaccessible during teardown. | Complete step 2 of serial procedure with approval, least privilege, locking/versioning/backups and isolated key. |
| 10 | Secrets/state git hygiene | Examples contain zero GUIDs/synthetic emails; real `backend.hcl`, `terraform.tfvars`, `.tfstate`, `.tfplan` are ignored but must never be committed. | Credential/state leakage. | Use untracked ignored local files, protected backend, OIDC federation, secret scan before commit, no secret values in evidence. |
| 11 | Expiry validator incomplete | `expiry` validates `YYYY-MM-DD` shape only; it does not prove the date is in the future. | Expired cleanup date could pass Terraform checks. | Human approval must enforce a future expiry and teardown owner; add policy/check outside Terraform if required. |
| 12 | Budget is notification-only | `azurerm_consumption_budget_resource_group` notifies at 50/80/100 percent; it does not stop spending, and billing lags. | Unexpected cost even if alerts/teardown run. | Treat budget as a warning only; review cost, set alerts/ownership, teardown promptly, verify billing later, never claim zero cost. |
| 13 | Teardown residue/recovery windows | Soft delete/versioning/snapshots/backups, Log Analytics/App Insights retention, Service Bus DLQ, role assignments, budget records, private DNS/NICs and billing lag can persist after destroy. | Residual charges or stale identity/network records. | Run independent residual check after reviewed destroy; manually remove/review anything not owned by Terraform; never claim zero cost. |
| 14 | Provider cache/offline setup | No provider binary is committed; offline validation used prepared `/tmp/azpt-tfdata`; a fresh machine without cache may download pinned `hashicorp/azurerm` `5.16.0` during `init -backend=false`. | Offline/air-gapped surprises or thinking provider download is an Azure call. | Pre-populate `AZPT_PROVIDER_DATA_DIR`/plugin cache for air-gapped runs; verify lockfile checksums; provider download is not an Azure API call. |
| 15 | Region/SKU/role availability | Region allowlist and burstable SKUs/built-in RBAC names are candidate lab choices; zone `"1"` is hard-coded for PostgreSQL. | Azure region/SKU/zone may reject or price differently; role name may differ by tenant/version. | Verify in approved subscription/tenant via real plan; update variables/docs only through a reviewed change and re-validation. |
| 16 | No cleanup of historical docs | Earlier references `01`–`52`/`51A` are preserved; only map tracker is updated. | Scope creep or accidental overwrite of validated work. | Do not edit earlier references; create future numbered references and keep turn records. |

## Cloud-only procedure (documented only, NOT EXECUTED)

> **STOP — human approval required before any Azure authentication or command.** Do not run any Azure command until a human records: approved Azure subscription GUID, Microsoft Entra tenant GUID, approved region from the allowlist, monthly budget and alert email, workload/deployment identity and GitHub OIDC subject, separate approved state backend resource group/storage account/container/subscription/tenant, data classification `synthetic`, future expiry date and teardown owner, plus confirmation that agreement with any required reference 44/45/46/52 AWS primary-track gates is satisfied. No secrets, `.tfstate`, `.tfplan`, `terraform.tfvars` or `backend.hcl` may be committed to Git. **Every command in this section is NOT EXECUTED.**

### Cloud preconditions and approval gate (human-owned)

| Precondition | Required recorded value | Why it matters | Current status |
|---|---|---|---|
| Azure subscription/tenant | Approved subscription GUID and Entra tenant GUID | Prevents wrong-tenant/lab creation and enables exact RBAC/PG admin checks. | **NOT EXECUTED** / not recorded |
| Region/cost | Region from `eastus`, `westus2`, `westus3`, `westeurope`, `northeurope`; monthly budget `$1-$100`; alert email; budget start first day of month UTC RFC3339 | Cost/region guardrails are in variables, but human approval controls actual spend. | **NOT EXECUTED** |
| Identity/OIDC | Approved GitHub OIDC subject `repo:<owner>/<repo>:environment:<name>`, deployment identity, federated credential audience `api://AzureADTokenExchange` | Avoids static secrets and broad roles; binds deployment to protected environment. | **NOT EXECUTED** |
| State backend | Separate Azure state resource group, storage account, container, subscription, tenant; state key fixed `env/azure-dev/terraform.tfstate`; Entra/OIDC auth | Keeps state isolated from AWS/GCP/bootstrap and protects state/evidence for teardown. | **NOT EXECUTED** |
| Data/expiry/ownership | `data_class = synthetic`; future `expiry`; named teardown owner; no production/customer data | Prevents real PII/regulated data and orphaned resources. | **NOT EXECUTED** |
| Private workload smoke plan | Approved private Azure workload/identity able to resolve private endpoints/DNS and reach PostgreSQL/Blob/Service Bus; approved telemetry path | Needed to prove real IMDS/Blob/Service Bus/telemetry behavior after apply. | **NOT EXECUTED** |

### Documented commands (do not run without approval)

From workspace root after approval, with `backend.hcl` and `terraform.tfvars` copied from examples into the ignored paths and replacing every example value with approved values:

```bash
export ARM_SUBSCRIPTION_ID="<approved-subscription-guid>"
export ARM_TENANT_ID="<approved-tenant-guid>"
export ARM_CLIENT_ID="<approved-workload-identity-client-id>"
export ARM_USE_OIDC=true
# The approved environment must provide OIDC token/credential flow according to
# the chosen GitHub Actions or workload identity setup; no client secret is stored.

terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev init   -backend-config=backend.hcl -input=false

terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev validate -no-color

terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev plan   -var-file=terraform.tfvars -out=azure-dev.tfplan

# Human reviews plan summary/cost and gives typed approval for this exact plan.
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev apply azure-dev.tfplan

# Runtime smoke prerequisites (documented only): from an approved private Azure
# workload with managed identity, verify IMDS token acquisition, Blob synthetic
# put/get/delete, Service Bus synthetic send/peek-lock/complete or dead-letter,
# and sanitized telemetry export. No live command is executed here because no
# approved workload or real transport exists.

# Teardown only after typed teardown approval and reviewing the exact destroy plan:
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev plan   -destroy -var-file=terraform.tfvars -out=azure-destroy.tfplan
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/azure-dev apply azure-destroy.tfplan
```

### Exact cloud-only sequence (documented only; NOT EXECUTED)

| Step | Cloud-only action | Expected evidence if later approved | Status |
|---:|---|---|---|
| 1 | Record human approval for subscription, tenant, region, budget, identity, expiry, teardown owner and relevant AWS primary-track gates. | Approval record reference/date, redacted values. | **NOT EXECUTED** |
| 2 | Separately bootstrap/verify approved Azure state resource group, storage account/container and least-privilege RBAC for `env/azure-dev/terraform.tfstate`. | Backend resource identifiers and isolation confirmation; no keys committed. | **NOT EXECUTED** |
| 3 | Copy ignored examples to `backend.hcl` and `terraform.tfvars`; replace with approved values; verify Git cleanliness. | `git status` shows no ignored secrets/state; variable summary matches allowlists. | **NOT EXECUTED** |
| 4 | Run `terraform init -backend-config=backend.hcl -input=false` and `validate`. | Backend initialized with isolated state key/provider 5.16.0; validation success. | **NOT EXECUTED** |
| 5 | Run `terraform plan -var-file=terraform.tfvars -out=azure-dev.tfplan`; review resource details, plan digest, cost estimate and budget. | Saved plan summary/digest and cost review; no unexpected public exposure or broad roles. | **NOT EXECUTED** |
| 6 | Obtain typed approval for exact reviewed plan; apply only `azure-dev.tfplan`. | Apply exit 0/output digest; actual resource inventory. | **NOT EXECUTED** |
| 7 | From approved private workload, run synthetic IMDS/Blob/Service Bus/telemetry smoke checks; do not print tokens or use real PII/customer data. | Smoke results and limitations (including candidate wire/adapters and public monitoring exception). | **NOT EXECUTED** |
| 8 | Produce destroy plan, require typed teardown approval, apply only reviewed destroy plan; preserve state backend/evidence. | Destroy output digest/date; state/evidence preserved. | **NOT EXECUTED** |
| 9 | Run independent residual check for private DNS links/NICs/disks/snapshots/backups/recovery windows, RBAC, Log Analytics/App Insights retention, budgets, resource groups and billing lag. | Residual report naming owner/expected billing/manual action; **zero cost never claimed**. | **NOT EXECUTED** |
| 10 | Update this specific reference `.md` and `SERVICE_REFERENCE_MAP.md` with real executed evidence only after steps exist; keep all other cloud rows `NOT EXECUTED` until proven. | Updated truthful evidence section/status; no fake claims. | **NOT EXECUTED** |

The commands above are documentation only and intentionally **not executed by local validation**. Real Azure behavior, costs and residual windows remain unverified until explicit approval and actual execution. The canonical next numbered local reference after this locally validated slice is `54` (GCP portability), while reference `53` cloud application remains approval-gated behind the serial procedure above.

## Turn record / chat transcript

### Learner request / task (reference 53 continuation and future-apply requirement)

```text
Continue strict numbered order at reference 53: complete the Multi-Cloud Azure Portability slice locally/offline, preserving references 01–52 and optional 51A; implement provider-native Azure Terraform root/state and candidate adapters/contract tests for storage, messaging, identity and observability; document Azure PostgreSQL/Blob/Service Bus/Entra/managed identity mapping and non-equivalences; do not execute any cloud action without explicit approval; validate locally/offline and update the service reference map only after real local validation.

Next reference is 53. But remember once I setup AWS I will setup this as per 44 and all I need to apply serially and sequentially and everything should work; remember that till end prepare this with full complete never half details every time full complete guide and details so that later when I will ask you to apply you should apply that and validate that and test it and make proper update in that specific .md file if required.
```

### Assistant final response (preserved)

- Completed reference `53` locally/offline only: added the provider-native `hashicorp/azurerm` `5.16.0` Terraform root under `05_INFRASTRUCTURE/terraform/environments/azure-dev/` with independent state (`env/azure-dev/terraform.tfstate`), isolated VNet `10.53.0.0/16`, VNet-injected Entra-only PostgreSQL Flexible Server, private Entra-only Blob Storage, Premium private Service Bus, four service managed identities plus GitHub OIDC deployment identity with scoped RBAC, Azure Monitor/Log Analytics/Application Insights, three metric alerts, bounded diagnostic/ingestion caps and monthly budget; no credentials, access keys, state, plans, tfvars or backend.hcl are committed.
- Added `platform/azure-portability/` with provider-neutral ports plus candidate `AzureManagedIdentityTokenProvider` (fixed IMDS endpoint `169.254.169.254`, api-version `2018-02-01`), `AzureBlobStorageAdapter`, `AzureServiceBusAdapter` and `AzureMonitorObservabilityAdapter`, all behind injected fake transports or fail-closed default transports; fixture records candidate mapping, non-equivalences, state isolation and six `NOT EXECUTED` cloud-only procedures.
- Executed locally with Python `3.12.12` and Terraform `1.17.2`: 17 Python stdlib contract/static tests OK; `terraform fmt -check -recursive` clean; offline `init -backend=false` with temporary `TF_DATA_DIR`; `validate` valid; `terraform test` with `mock_provider "azurerm" {}` `Success! 13 passed, 0 failed.`; scanner clean (26 text files); existing structure/secret gates passed; fail-closed IMDS/Blob/Service Bus defaults raised `CloudExecutionBlocked`; reference validator confirmed 27/27 exact full-file sections, 10/10 numbered Mermaid diagrams, map row `53`/pointer `54`, table widths 0 errors; 10/10 Mermaid diagrams rendered via `mmdc`; caches/temp residue removed.
- **NOT EXECUTED:** every Azure action (subscription/tenant login, backend bootstrap/init, plan, apply, destroy, runtime IMDS/Blob/Service Bus/telemetry smoke, alerts/budget firing, residual inventory) and every AWS/GCP cloud call. No cloud resource, credential or cost was created. No feature parity, cross-cloud equivalence, SLA or zero cost is claimed.
- Updated `SERVICE_REFERENCE_MAP.md` tracker/progress/queue/log/evidence and canonical pointer to reference `54` while preserving rows `01`–`52` and optional `51A`. Future application will follow this document's serial approval → separate backend → untracked inputs → init → plan/cost review → typed apply approval → apply reviewed plan → private synthetic smoke → evidence → destroy plan/typed approval → destroy → residual process, with real execution output recorded in this `.md` file only after it exists.
