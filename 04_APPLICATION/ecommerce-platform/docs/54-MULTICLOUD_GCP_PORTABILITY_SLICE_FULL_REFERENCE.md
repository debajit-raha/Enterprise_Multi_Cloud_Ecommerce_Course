# 54 — Multi-Cloud GCP Portability Slice: Provider-Native Terraform, Adapters, Contract Tests and Full Reference

> **Reference order:** numbered reference `54` in strict canonical order immediately after reference `53`; optional non-numbered extension `51A` remains preserved.
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md`
> **Service/scope:** provider-neutral portability contracts and candidate Google Cloud provider-native adapters under `04_APPLICATION/ecommerce-platform/platform/gcp-portability/` plus the isolated GCP Terraform environment root under `05_INFRASTRUCTURE/terraform/environments/gcp-dev/`.
> **Environments:** only allowlisted disposable `gcp-dev`; no production/shared environment, no cross-cloud equivalence and no GCP credentials, ADC file or cloud calls.
> **Document status:** **IMPLEMENTED AND VALIDATED LOCALLY/OFFLINE ON 2026-12-18.** Terraform `fmt`, `validate` and 13 mock-provider tests passed with `hashicorp/google` `8.2.0`; 17 Python stdlib contract/static tests passed; scanner and offline gates passed; 10 numbered Mermaid diagrams rendered. **Every GCP cloud action is `NOT EXECUTED` (no project, billing account, ADC/workload identity, `gcloud` CLI, backend init, plan, apply, destroy, runtime smoke or residual check).**
> **Applied in actual repository:** **LOCAL GCP TERRAFORM ROOT, ADAPTER PACKAGE, FIXTURE, TESTS, SCRIPTS, README AND DOC CREATED AND LOCALLY/OFFLINE VALIDATED; NO GCP/AWS/AZURE CLOUD RESOURCE CREATED, CHANGED OR DESTROYED.**
> **Predecessor reference:** `53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md` (local/offline validated; all Azure cloud actions NOT EXECUTED).
> **Canonical successor in numbered queue:** `55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md` (reference `55`, not yet created).
> **Governing contracts:** `02_ARCHITECTURE/adr/ADR-0011-multi-cloud-portability.md` and `02_ARCHITECTURE/INFRASTRUCTURE_AND_CLOUD_MAPPING.md`.
> **Future apply instruction:** when the learner later asks to apply this reference after AWS setup, follow the serial approval/backend/plan/apply/smoke/teardown sequence in this document in order, validate every step, and update this specific `.md` file with real evidence only after execution. Until then every cloud line remains **NOT EXECUTED**.

## Clear classification

- **IMPLEMENTED AND EXECUTED LOCALLY/OFFLINE IN THIS SLICE:**
  - Complete pinned GCP Terraform root `05_INFRASTRUCTURE/terraform/environments/gcp-dev/` with 16 files: `versions.tf`, `providers.tf`, `backend.tf`, `backend.hcl.example`, `terraform.tfvars.example`, `.terraform.lock.hcl`, `locals.tf`, `variables.tf`, `network.tf`, `data.tf`, `messaging.tf`, `identity.tf`, `observability.tf`, `outputs.tf`, `tests/gcp_plan.tftest.hcl` and `README.md`.
  - Candidate GCP mapping implemented as Terraform configuration: `Cloud SQL for PostgreSQL` (private IP, private service access, IAM database auth), `Cloud Storage` (uniform access, public access prevention enforced, versioning, lifecycle, soft delete), `Pub/Sub` (topics, subscriptions, DLQ topics, ack deadline, message storage policy), `Cloud IAM` service accounts plus `Workload Identity Federation` with GitHub `OIDC`, `Cloud Monitoring` plus `Cloud Logging` and monthly billing budget.
  - Independent state isolation per ADR-0011: GCS backend prefix `env/gcp-dev/terraform.tfstate`, distinct from `env/aws-dev/terraform.tfstate`, `env/azure-dev/terraform.tfstate` and `bootstrap/terraform.tfstate`; VPC `10.54.0.0/16` isolated from AWS `10.20.0.0/16`, CDK `10.52.0.0/16` and Azure `10.53.0.0/16`.
  - Provider-neutral ports/records and candidate GCP adapters under `platform/gcp-portability/src/gcp_portability/`: `GcpMetadataTokenProvider` (fixed `metadata.google.internal` endpoint with `Metadata-Flavor: Google`, cache/refresh skew, token excluded from `repr`), `GcsObjectStorageAdapter` (bearer-only, SHA-256 metadata integrity, bounded relative keys), `GcpPubSubAdapter` (topic/subscription allowlists, pull lease/ack/modack/dead-letter, ack-deadline and delivery-count guards), `CloudMonitoringObservabilityAdapter` (bounded/redacted telemetry envelopes to an injected sink).
  - Fail-closed default transports (`FailClosedHttpTransport`, `FailClosedPubSubTransport`) raise `CloudExecutionBlocked`; no live HTTP/Pub/Sub/OTel client, Google Cloud SDK, ADC credential or cloud call is bundled.
  - Machine-readable fixture `fixtures/gcp_portability_contract.json` documenting candidate mapping, non-equivalences, state isolation, honest status flags and six `NOT EXECUTED` cloud-only procedures.
  - 17 offline Python tests in `tests/test_gcp_portability.py` using deterministic fake transports/clocks; `scripts/scan_project.py`; `scripts/run-local-validation.sh`; `scripts/verify_reference_54.py`; package `README.md`; this full reference with 27 exact full-file sections and 10 numbered high-contrast Mermaid diagrams.
- **EXECUTED LOCALLY/OFFLINE (proven):**
  - Python `3.12.12` standard-library contract tests: **17 tests OK**.
  - Terraform `1.17.2` offline: `fmt -check -recursive` clean; `init -backend=false -input=false -lockfile=readonly` with temporary `TF_DATA_DIR`; `validate` returned `Success! The configuration is valid.`; `test` with `mock_provider "google" {}` returned `Success! 13 passed, 0 failed.` including eleven negative validation runs.
  - Project scanner scanned 26 text files with no hardcoded secrets, state/plan/secret files, task markers or lint/type suppressions; existing Terraform structure and secret-scan compatibility gates passed on the offline roots; no `.terraform`, `.tfstate`, `.tfplan`, `terraform.tfvars` or `backend.hcl` residue in the GCP root.
  - Reference validator confirmed 27/27 exact full-file sections, 10 numbered Mermaid diagrams, required disclosures, fixture honesty/non-equivalence coverage, Terraform guardrails/isolation and map row `54`/pointer `55` invariants; `mmdc` rendered 10/10 diagrams into a temporary output folder.
- **DOCUMENTED PROCEDURES — NOT EXECUTED AGAINST GCP (cloud-only, require separate explicit approval):**
  - No GCP project, billing account, ADC file, service-account key JSON, workload identity federation login, API enablement, VPC, firewall, Cloud SQL instance, Cloud Storage bucket, Pub/Sub topic/subscription, service account, IAM binding, monitoring channel/alert policy, billing budget or state bucket was created or inspected.
  - No `terraform init` with remote backend, `terraform plan` against GCP, `terraform apply`, `terraform destroy`, `terraform output` from cloud state, `terraform import`, drift check, `gcloud`/`gsutil` command, REST/SDK call, live metadata-server request, GCS round-trip, Pub/Sub publish/pull/ack, telemetry export, alert firing or budget notification was executed.
  - No AWS or Azure call, credential, account or CLI command was executed in this slice either. `aws-dev`, `azure-dev` and CDK lab state/network boundaries are design guards only here.
- **BRUTAL HONESTY — WHAT THIS SLICE DOES NOT PROVE:**
  - Terraform `validate` and mocked `terraform test` prove HCL type/schema/validation behavior with a mocked `google` provider; they are **not** a real GCP plan and do not prove project API enablement latency, quotas, region/tier availability, GCP API acceptance, VPC private service access peering, Cloud SQL IAM auth propagation, IAM eventual consistency, provider bugs or cost.
  - GCS XML-style wire operations/statuses, metadata-server token response shape, Pub/Sub pull/ack/modack transport and Cloud Monitoring alert filter mapping are **candidate** contracts validated only against deterministic local fake transports. No real GCP wire compatibility is claimed.
  - No feature parity, cross-cloud equivalence, SLA, security certification, production readiness, migration readiness or price/zero-cost claim is made. S3 is not Cloud Storage, SQS/SNS is not Pub/Sub, IAM is not Cloud IAM/WIF, CloudWatch/X-Ray is not Cloud Monitoring/Cloud Trace and RDS/Aurora PostgreSQL is not Cloud SQL for PostgreSQL.
  - Existing Java/Gradle services are unchanged. The adapters are portable contract/library code, not wired into `catalog-service`, `order-service`, `invoice-service`, `audit-service`, `bff-service`, Docker Compose, Gradle dependencies or runtime configuration. No GCP-specific SQL/JDBC driver adapter was added.
  - Cloud SQL workload IAM database users and database grants are not created for the four service accounts; only a human IAM admin user and databases are mapped. Application Flyway/DB role bootstrap remains an approved runtime step.
  - GCS backend uses `prefix = "env/gcp-dev/terraform.tfstate"`. GCS backend semantics may append `/default.tfstate` to the object path; the exact object location must be verified during approved state bootstrap and recorded before relying on it for teardown.
  - Cloud Monitoring public API ingestion/query, OTel Collector export and Cloud Logging routing are not configured by this root; the local adapter only proves sanitized envelope shape and redaction. Cloud Monitoring public ingestion is not a private-network parity claim.
  - `expiry` is only required to match `YYYY-MM-DD`; no Terraform validator proves the date is in the future. A human approval gate must enforce a future teardown date and budget.
  - GCS soft delete/versions, Cloud SQL backups, Pub/Sub retained/dead-letter messages, IAM bindings, monitoring policies, budgets and billing lag can remain after destroy; **zero cost is never claimed**.
- **Removed files:** None.

## Start here

**Story in plain words (the school play and the borrowed arts centre):** The school already built its main stage (AWS primary track) and a borrowed community arts centre plan for Azure (reference `53`). Now it wants to test the same play script at a **different borrowed community arts centre in another town** (`gcp-dev`) without pretending that the equipment is identical. The script is unchanged: store a document, send and settle a message, obtain a short-lived identity token, and emit safe telemetry. The travel adapters translate each scene to the new arts centre's own equipment: `Cloud Storage` for documents, `Pub/Sub` for brokered messages, `Cloud IAM` service accounts plus `Workload Identity Federation` and the metadata server for tokens, and `Cloud Monitoring`/`Cloud Logging` for telemetry.

Each adapter has a **safety cover**: if nobody plugs in a real approved transport, the default transport trips immediately (`CloudExecutionBlocked`) rather than secretly phoning Google Cloud. The new building plan is the provider-native Terraform root under `05_INFRASTRUCTURE/terraform/environments/gcp-dev/`. It has its own address (`10.54.0.0/16`), own locked state prefix (`env/gcp-dev/terraform.tfstate`) in a separate GCS state bucket, own labels and budget alarm. It never borrows keys to the AWS stage (`env/aws-dev/terraform.tfstate`, `10.20.0.0/16`), the Azure room (`env/azure-dev/terraform.tfstate`, `10.53.0.0/16`) or the separate portable classroom (`10.52.0.0/16`, optional reference `51A`). The private doors are different too: Cloud SQL for PostgreSQL has no public IPv4 and uses private service access, Cloud Storage enforces public access prevention and uniform bucket-level access, Pub/Sub has no public push endpoint and uses DLQ policies, and people enter with short-lived service-account tokens or GitHub OIDC federation—not stored service-account key JSON.

**The rehearsal is deliberately local.** The school builds a cardboard model of every GCP box and plugs in fake local transports: an in-memory metadata server, an in-memory GCS endpoint and an in-memory Pub/Sub broker. It runs 17 Python contract tests and 13 Terraform mock-provider tests. Those tests prove that the plugs fit the script, the guards reject bad input, and the private/IAM/budget settings are present. They **do not** prove that the real arts centre's wiring, peering, IAM propagation, Cloud SQL tier availability, monitoring metric labels, prices or stagehands behave the same way.

**Actually visiting the arts centre is a separate, serial, signed procedure.** Before any GCP command, a human records the project ID and number, billing account, allowlisted region, monthly budget and alert email, GitHub repository/environment, separate state bucket and `env/gcp-dev/terraform.tfstate` prefix, synthetic-only data rule, future expiry date and teardown owner. Then an approved person creates/verifies the separate state bucket and permissions, initializes the GCS backend, reviews a saved plan and cost estimate, gives typed approval, applies only that plan, runs synthetic smoke tests from an approved private GCP workload, records real evidence, and later produces a reviewed destroy plan with typed teardown approval, preserves state/evidence, and runs an independent residual check. Billing lag, soft delete, GCS versions, Cloud SQL backups and Pub/Sub retention mean the final report is a receipt, **not a certificate of zero cost**. All cloud steps are currently **NOT EXECUTED**.

**Serial apply and future update promise:** no step is skipped, merged or reordered. When the learner later asks to apply this after AWS setup, this document's serial sequence is the runbook: approval gate → separate GCS state backend → untracked inputs → backend init → plan/cost review → typed apply approval → apply reviewed plan → private runtime smoke → evidence → destroy plan/typed approval → destroy → residual check. This `.md` file is updated with real command output only after each real action exists; otherwise it stays `NOT EXECUTED`. Reference `55` continues the numbered course only after reference `54` local completion, with its own separate scope/evidence.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Same play script, different theatre | Provider-neutral `ObjectStoragePort`, `MessageBusPort`, `TokenProvider`, `TelemetryPort` | Keeps business contracts independent of one cloud SDK. | Coupling every service to provider-specific calls makes later portability a rewrite. |
| Plug converters with safety covers | Candidate GCP adapters plus fail-closed default transports | Translate contracts to GCP-shaped requests only through injected transports. | Tests or accidental calls could reach a real cloud endpoint or hide a missing transport. |
| Rehearsal with cardboard boxes | Deterministic fake metadata server, GCS HTTP and Pub/Sub transports | Proves request shape, guards, integrity, settlement and redaction locally. | Mock tests would be mistaken for live GCP proof. |
| Separate address and locked state cupboard | VPC `10.54.0.0/16`, GCS state prefix `env/gcp-dev/terraform.tfstate`, separate state bucket | Prevents state corruption, network overlap and wrong-environment blast radius. | Shared state or CIDRs can corrupt AWS/Azure/CDK tracks and confuse teardown. |
| Private doors with named guards | Private services subnet, private service access range, private-IP Cloud SQL, no public bucket access, firewall deny | Keeps data services off the public internet and limits east-west traffic. | Public database/bucket/Pub/Sub endpoints can expose data and violate the lab contract. |
| Short-lived wristbands, not stored keys | Cloud IAM service accounts, Workload Identity Federation, GitHub OIDC, metadata-server tokens | Removes saved key JSON and limits each workload to its own data/telemetry scope. | Saved key JSON or broad Owner/Editor roles create credential leakage and over-permission. |
| Different building equipment is not identical | Fixture `non_equivalences` and honest limitations | Records exactly why S3/SQS/SNS/IAM/CloudWatch/RDS mappings are candidates, not clones. | A learner may claim feature parity or copy S3/Kafka assumptions into GCP incorrectly. |
| Fire alarm and spending meter | Cloud Monitoring alerts, Cloud Logging writer bindings and monthly budget at 50/80/100 percent | Adds bounded telemetry and a spend warning before accidental lab cost grows. | Unbounded logs or missing budget alarms hide cost until the invoice arrives. |
| Signed field trip and clean-up checklist | Approval gate, reviewed plan, typed apply/destroy approval, residual check | Forces human approval, exact plan review and teardown evidence. | Unreviewed apply/destroy creates surprise spend or leaves soft-deleted/backup resources. |
| Only the rehearsal happened today | Local/offline validation executed; cloud actions `NOT EXECUTED` | Keeps evidence truthful and avoids fake cloud claims. | A later learner cannot tell what was actually proven or what still needs approval. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---:|---|---|---|
| 1 | Read ADR-0011, `INFRASTRUCTURE_AND_CLOUD_MAPPING.md`, `gcp-dev/README.md`, the package `README.md`, the contract fixture and this document. | Establishes state/network isolation, candidate mapping, non-equivalences and cloud approval gate before running anything. | Fixture reports `cloud_actions: NOT EXECUTED`, `cloud_verified: false`, no parity/equivalence/zero-cost claim; state keys and CIDRs match ADR-0011. |
| 2 | Confirm tools: `python3 --version` and `terraform version`; Terraform must be `1.17.2` (root also allows `>= 1.10.0`), Python `3.12.12`. | Prevents mixed-tool surprises; the provider is pinned `hashicorp/google = 8.2.0`. | Python `3.12.12`; Terraform `v1.17.2`; `.terraform.lock.hcl` pins `8.2.0`. |
| 3 | From workspace root run `GCP_PROVIDER_DATA_DIR=/tmp/gcp-provider-data bash 04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/run-local-validation.sh` (or run steps 4–11 individually). | One reproducible offline gate covers syntax, scan, Python tests, Terraform offline tests, existing gates, fixture honesty, fail-closed transports, doc and map checks. | Exit `0`; 8 stages print success; 17 Python tests OK; Terraform 13 mock tests passed; no GCP/AWS/Azure call. |
| 4 | `terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev fmt -check -recursive`. | Proves canonical Terraform formatting. | Exit `0` with no diff output. |
| 5 | Set a temporary `TF_DATA_DIR` with a prepared `hashicorp/google` 8.2.0 provider copy, then run `terraform -chdir=... init -backend=false -input=false -lockfile=readonly -no-color`. | Copies/downloads the pinned provider only into temp data; never configures remote GCS backend. | Init succeeds with `-backend=false`; no `.terraform`, state, plan, tfvars or backend.hcl appears in repo root. |
| 6 | With the same `TF_DATA_DIR`, run `terraform -chdir=... validate -no-color` and `terraform -chdir=... test -no-color`. | Schema-validates configuration and runs `mock_provider "google" {}` tests for default guardrails, bounded override and negative inputs. | `Success! The configuration is valid.` and `Success! 13 passed, 0 failed.` |
| 7 | Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/gcp-portability/tests -p 'test_*.py' -v`. | Exercises metadata server, GCS, Pub/Sub, observability, fixture honesty and static Terraform guardrails using fakes only. | 17 tests OK; no network, no Google Cloud SDK, no real token or service-account key. |
| 8 | Run `python3 04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/scan_project.py` and the existing secret/structure gates listed below. | Checks for hardcoded secret patterns, state/plan/secret files, task markers, suppressions and existing Terraform structure compatibility. | Scanner reports 26 text files clean; structure validator and secret scans pass. |
| 9 | Inspect guardrails in `providers.tf`, `backend.tf`, `locals.tf`, `data.tf`, `messaging.tf`, `identity.tf`, `observability.tf`, `network.tf`. | Confirms state isolation, private-only data planes, IAM-only auth, scoped roles and budget cap by reading source, not assumptions. | State prefix `env/gcp-dev/terraform.tfstate`; VPC `10.54.0.0/16`; no static DB password; no Owner/Editor; three alerts and budget thresholds 50/80/100. |
| 10 | Run `python3 04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/verify_reference_54.py`; render diagrams with `/opt/homebrew/bin/mmdc` into a temp folder. | Proves doc sections match actual files byte-for-byte, disclosures/diagrams/map invariants hold and Mermaid parses. | 27/27 exact sections; 10/10 Mermaid rendered; map row `54` local status and pointer `55`; table widths 0 errors. |
| 11 | Clean generated caches/temp output and confirm `find ... -name __pycache__`, `.terraform`, state/plan/tfvars/backend.hcl are absent. | Keeps repo clean and prevents secret/state residue. | No residue found. |
| 12 | **Cloud-only, NOT EXECUTED:** obtain and record explicit human approval for GCP project ID/number, billing account, allowlisted region, monthly budget and email, GitHub repository/environment, separate state bucket/permissions and `env/gcp-dev/terraform.tfstate` prefix, synthetic data only, expiry and teardown owner; also confirm relevant reference 44/45/46/52 AWS primary-track gates as required. | Makes the human accountable for project, identity, region, spend and cleanup before any GCP authentication. | Signed approval record exists outside Git secrets; otherwise stop. |
| 13 | **Cloud-only, NOT EXECUTED:** create/verify separate approved GCS state bucket, permissions, versioning/locking and prefix; copy examples to untracked `backend.hcl`/`terraform.tfvars`; run backend init and save a plan; review cost and obtain typed approval; apply only that plan. | Ensures state isolation and reviewed spend before creating resources. | Only after real output: record plan digest/approved budget/apply evidence in this doc and map; until then **NOT EXECUTED**. |
| 14 | **Cloud-only, NOT EXECUTED:** from an approved private workload smoke-test metadata token acquisition, GCS round-trip, Pub/Sub pull/ack and sanitized telemetry with synthetic data; later run destroy plan, typed approval, reviewed destroy, preserve backend/evidence and independent residual check. | Proves real runtime contracts and safe teardown with honest residual/cost accounting. | Real evidence required; soft delete/versions/backups and billing lag remain; **zero cost never claimed**. |

### Verification and validation checklist (executed locally/offline for reference 54)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
python3 --version
terraform version
GCP_PROVIDER_DATA_DIR=/tmp/gcp-provider-data bash 04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/run-local-validation.sh
python3 04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/verify_reference_54.py
```

**Honest status:** executed locally/offline with Python `3.12.12`, GNU bash `5.3.3` and Terraform `1.17.2`; `gcloud`, GCP credentials, ADC and project/billing account were not used. `/tmp/gcp-provider-data` contained a prepared copy of the pinned `hashicorp/google` `8.2.0` provider data; no provider binary is committed to this repository. **NO GCP, AWS or Azure cloud call was made; NO cloud Terraform init with backend, plan, apply, destroy, runtime smoke or residual check was executed; no cloud resource or cost was created.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 54.1 — Portable contracts, candidate GCP adapters and provider-native Terraform slice

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
S1["1. Portable ports in contracts.py<br/>ObjectStoragePort, MessageBusPort, TokenProvider, TelemetryPort"]:::step
    S2["2. GcsObjectStorageAdapter<br/>OAuth Bearer only, SHA-256 metadata, bounded relative keys"]:::data
    S3["3. GcpPubSubAdapter<br/>topic/subscription allowlists, pull lease, ack/modack/dead-letter"]:::data
    S4["4. GcpMetadataTokenProvider<br/>metadata.google.internal, Metadata-Flavor Google, cache and refresh skew"]:::security
    S5["5. CloudMonitoringObservabilityAdapter<br/>sanitized envelopes, redaction, injected sink only"]:::verify
    S6["6. Injected fake transports for deterministic local tests<br/>no Google Cloud SDK, ADC file or credential bundled"]:::verify
    S7["7. FailClosedHttpTransport and FailClosedPubSubTransport<br/>default transports raise CloudExecutionBlocked"]:::warn
    S8["8. gcp-dev Terraform root with pinned hashicorp/google 8.2.0<br/>Cloud Storage, Cloud SQL, Pub/Sub, Cloud IAM WIF, Cloud Monitoring"]:::security
    S9["9. Candidate GCP mapping and documented non-equivalences<br/>no feature parity or cross-cloud equivalence claimed"]:::step
    S10["10. Local/offline validation only; cloud actions NOT EXECUTED<br/>requires recorded project, billing account, region, budget and approval"]:::warn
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

### Diagram 54.2 — Isolation boundaries: state keys, VPCs, labels and cloud tracks

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
I1["1. aws-dev Terraform state env/aws-dev/terraform.tfstate<br/>AWS VPC 10.20.0.0/16, primary reference track"]:::step
    I2["2. Isolated CDK labs reference 51 and optional 51A<br/>VPC 10.52.0.0/16, separate ownership labels"]:::step
    I3["3. azure-dev Terraform state env/azure-dev/terraform.tfstate<br/>Azure VNet 10.53.0.0/16, reference 53"]:::step
    I4["4. gcp-dev GCS backend prefix env/gcp-dev/terraform.tfstate<br/>independent state bucket, never shared with AWS/Azure"]:::security
    I5["5. gcp-dev VPC 10.54.0.0/16<br/>private service range 10.54.0.0/24, services subnet 10.54.1.0/24"]:::data
    I6["6. State bucket bootstrap is separate and NOT EXECUTED<br/>backend.hcl and terraform.tfvars stay untracked"]:::warn
    I7["7. No state, VPC, prefix or resource sharing<br/>gcp-gcp-dev-suffix prefix is isolated"]:::verify
    I8["8. Required labels on label-supporting resources<br/>env, owner, purpose, expiry, iac-owner, data-class, cost-center, track"]:::data
    I9["9. Guarded limits: gcp-dev only, synthetic only, budget 1-100 USD<br/>region allowlist and non-overlapping private 10.x/16 only"]:::security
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

### Diagram 54.3 — gcp-dev network, private service access and data-plane topology

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
N1["1. Isolated VPC 10.54.0.0/16<br/>auto_create_subnetworks false and default routes discarded"]:::step
    N2["2. Services subnet 10.54.1.0/24<br/>private_ip_google_access true, flow logs enabled, no NAT or public IP"]:::data
    N3["3. Reserved private service access range 10.54.0.0/24<br/>google_compute_global_address VPC_PEERING"]:::data
    N4["4. Service networking connection<br/>servicenetworking.googleapis.com with reserved peering range"]:::security
    N5["5. Explicit allow firewall only from services subnet<br/>to tagged internal workloads on PostgreSQL 5432 and TLS 443"]:::security
    N6["6. Explicit deny firewall for Internet ingress<br/>source 0.0.0.0/0, deny protocol all, priority 4000"]:::security
    N7["7. Cloud SQL for PostgreSQL private IP<br/>ipv4_enabled false, private_network VPC, ssl_mode ENCRYPTED_ONLY"]:::data
    N8["8. Cloud SQL IAM database auth flag on and IAM admin user<br/>no static database password is configured"]:::security
    N9["9. Cloud Storage and Pub/Sub are managed regional services<br/>no public bucket access, no public push endpoint"]:::data
    N10["10. Private connectivity is a candidate contract only<br/>GCP VPC/firewall/DNS path NOT verified against a project"]:::warn
    N1 --> N2
    N1 --> N3 --> N4
    N2 --> N5
    N1 --> N6
    N4 --> N7 --> N8
    N1 --> N9
    N5 --> N10
    N6 --> N10
    N8 --> N10
    N9 --> N10
```

### Diagram 54.4 — Service accounts, GitHub OIDC Workload Identity Federation and scoped IAM bindings

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
A1["1. Four service accounts: catalog, orders, invoices, audit<br/>google_service_account.service for_each, no static keys"]:::security
    A2["2. One deployment service account<br/>no service-account key JSON is created"]:::security
    A3["3. Workload Identity Pool and GitHub OIDC provider<br/>issuer token.actions.githubusercontent.com"]:::security
    A4["4. Attribute condition restricts repository and environment<br/>principalSet uses projects/project-number/.../attribute.repository"]:::verify
    A5["5. Service accounts get only monitoring.metricWriter and logging.logWriter<br/>catalog and orders also get cloudsql.client"]:::data
    A6["6. orders gets Pub/Sub publisher on orders-outbox topic<br/>audit gets subscriber on order-audit subscription"]:::data
    A7["7. invoices gets Storage objectAdmin on invoice-documents bucket<br/>audit gets Storage objectAdmin on audit-archive bucket"]:::data
    A8["8. Deployment identity gets only roles/viewer on the project<br/>no Owner or Editor project role is granted"]:::verify
    A9["9. Role and principalSet behavior remains candidate<br/>built-in roles, WIF audience and IAM propagation need real verification"]:::warn
    A10["10. No static key path is implemented<br/>application OAuth/OIDC/BFF contracts remain unchanged"]:::warn
    A1 --> A5
    A1 --> A6
    A1 --> A7
    A2 --> A8
    A2 --> A4
    A3 --> A4
    A5 --> A9
    A6 --> A9
    A7 --> A9
    A8 --> A9
    A9 --> A10
```

### Diagram 54.5 — Metadata-server token acquisition with cache, refresh skew and fail-closed transport

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
T1["1. Caller requests token for allowlisted GCP OAuth scope<br/>storage, pubsub or monitoring resource"]:::step
    T2["2. Validate service account is default or valid GCP SA email<br/>refresh skew 0-3600 and timeout 0-10 seconds"]:::security
    T3["3. Check in-memory cache per resource scope<br/>cached token returned only before five-minute refresh skew"]:::data
    T4["4. Build fixed metadata endpoint URL<br/>metadata.google.internal computeMetadata v1 instance service-accounts"]:::security
    T5["5. Send GET with Metadata-Flavor Google and Accept application/json<br/>default FailClosedHttpTransport raises CloudExecutionBlocked"]:::warn
    T6["6. Injected local fake transport returns synthetic metadata JSON<br/>tests prove request shape without any network call"]:::data
    T7["7. Validate status 200, JSON object, bearer token, expires_in bounds<br/>access token length and token type are checked"]:::security
    T8["8. Compute expiry from clock plus expires_in<br/>cache token; AccessToken repr excludes token text"]:::verify
    T9["9. invalidate clears cache after simulated unauthorized response<br/>provider errors do not leak synthetic token values"]:::security
    T10["10. Arbitrary hosts, scopes and malformed payloads are rejected<br/>no live metadata-server or GCP call is executed locally"]:::warn
    T1 --> T2 --> T3
    T3 --> T6 --> T7 --> T8
    T3 --> T4 --> T5
    T5 --> T9
    T7 --> T9
    T8 --> T10
    T9 --> T10
```

### Diagram 54.6 — GCS adapter round-trip, integrity check and fail-closed behavior

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
B1["1. GcsObjectStorageAdapter validates bucket name and endpoint suffix<br/>token_provider required, no service-account key or signed URL path"]:::step
    B2["2. Object key must be relative POSIX path up to 1024 chars<br/>reject absolute, empty, dot, parent, backslash and NUL segments"]:::security
    B3["3. Authorized request asks token for storage OAuth scope<br/>token_type must be Bearer and not expired"]:::security
    B4["4. PUT sends x-goog-api-version 2 and x-goog-meta-sha256<br/>Authorization is Bearer; default transport fails closed"]:::data
    B5["5. Fake transport stores synthetic bytes and returns generation/etag<br/>GCS XML-style wire details are candidate until verified"]:::verify
    B6["6. GET verifies SHA-256 metadata; mismatch raises IntegrityError<br/>404 raises NotFoundError and other status raises ProviderResponseError"]:::security
    B7["7. DELETE returns False on 404 and True on 200 or 204<br/>no claim of instant billing or soft-delete cleanup"]:::data
    B8["8. Local fake tests error redaction and unsafe key rejection<br/>no token text appears in provider error messages"]:::verify
    B9["9. No live GCS endpoint or Google SDK client is bundled<br/>real DNS/TLS/XML API calls are NOT EXECUTED"]:::warn
    B10["10. Terraform lifecycle expires disposable objects/versions and soft delete keeps 7 days<br/>deletion is not instant billing or recovery cleanup"]:::warn
    B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7
    B8 --> B9
    B7 --> B10
```

### Diagram 54.7 — Pub/Sub pull leasing, ack/modack settlement, ack deadline and dead-letter contract

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
M1["1. GcpPubSubAdapter validates project ID and bounded allowlists<br/>orders-outbox and notifications-dispatch approved locally"]:::step
    M2["2. send validates body 256 KiB ceiling, identifiers and properties<br/>Bearer token for pubsub scope acquired before publish"]:::security
    M3["3. Default FailClosedPubSubTransport raises CloudExecutionBlocked<br/>injected fake broker implements publish, pull and settle"]:::warn
    M4["4. receive pulls 1-32 messages from an allowlisted subscription<br/>timeout 0-60 seconds; ack id and message id required"]:::data
    M5["5. Track lease by subscription and ack id with locked_until deadline<br/>delivery count stays within max_delivery_attempts"]:::security
    M6["6. complete sends ack settlement and removes message lease<br/>settlement with stale or unrelated ack id is rejected"]:::data
    M7["7. abandon sends modack settlement so fake broker redelivers<br/>duplicate settlement after ack is rejected"]:::data
    M8["8. dead_letter requires single-line reason and description<br/>message moves to fake dead-letter collection for audit"]:::data
    M9["9. Ack deadline expiry returns provider status 410<br/>delivery-count overflow returns 410 before processing"]:::warn
    M10["10. Pull ack settlement is not Kafka offset commit or exactly-once<br/>real Pub/Sub pull-streaming transport and broker NOT EXECUTED"]:::warn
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

### Diagram 54.8 — Observability sanitization, Cloud Monitoring mapping, alerts and budget guardrails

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
    O5["5. CloudMonitoringObservabilityAdapter emits sanitized envelope to injected sink<br/>provider gcp-cloud-monitoring; transport contract is candidate"]:::data
    O6["6. Cloud Monitoring email notification channel and three alert policies<br/>Cloud SQL CPU, Pub/Sub dead-letter messages, Cloud Storage request errors"]:::data
    O7["7. Cloud Logging logWriter and Cloud Monitoring metricWriter bindings<br/>scoped service accounts only, no public push endpoint"]:::security
    O8["8. Alert metric filters and thresholds are candidate mappings<br/>CloudWatch/X-Ray and Azure Monitor equivalence NOT claimed"]:::warn
    O9["9. Monthly billing budget targets the approved project number<br/>thresholds 50, 80 and 100 percent via email channel"]:::data
    O10["10. Budget alerting is notification-only and billing can lag<br/>zero cost is never claimed and real alert delivery is NOT EXECUTED"]:::warn
    O1 --> O2 --> O3 --> O4 --> O5
    O5 --> O6
    O6 --> O7
    O6 --> O8
    O7 --> O9
    O8 --> O10
    O9 --> O10
```

### Diagram 54.9 — Offline validation pipeline and documentation/evidence gates

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
V1["1. Python syntax compile without bytecode and bash -n runner check<br/>terraform fmt -check -recursive on GCP root"]:::step
    V2["2. Project scanner over package and GCP root<br/>26 text files scanned, no secrets, markers, suppressions or residue"]:::security
    V3["3. Python unittest discovery: 17 contract and static tests<br/>fake transports only, deterministic clocks, no GCP SDK"]:::verify
    V4["4. Terraform init -backend=false with temporary TF_DATA_DIR<br/>pinned provider copied or fetched; no backend configured or cloud call"]:::security
    V5["5. Terraform validate and terraform test with mock_provider google<br/>13 runs pass including negative environment/budget/billing cases"]:::verify
    V6["6. Existing Terraform structure validator and secret-scan gates<br/>no GCP/AWS/Azure cloud plan apply or destroy"]:::step
    V7["7. Provider-neutral imports, fixture honesty and fail-closed default transports<br/>metadata, GCS and Pub/Sub default calls raise CloudExecutionBlocked"]:::security
    V8["8. Exact reference validation: 27 full-file sections and 10 Mermaid diagrams<br/>required disclosures, table widths, residue checks and map pointer 55"]:::verify
    V9["9. Mermaid render check via mmdc into temporary output only<br/>temporary artifacts removed after rendering"]:::data
    V10["10. No GCP, AWS or Azure cloud call; no cloud credential or account used<br/>all cloud-only steps remain NOT EXECUTED"]:::warn
    V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7 --> V8 --> V9 --> V10
```

### Diagram 54.10 — Documented cloud-only serial sequence and future apply/update protocol

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Human approval gate: GCP project ID/number, billing account, region, budget, identity, expiry and teardown owner"]:::security
    C2["2. Confirm reference 44 and 45 and 46 and 52 AWS primary-track gates as required by human plan"]:::step
    C3["3. Separate approved GCS state bucket, permissions, versioning/locking and env/gcp-dev prefix are manually verified"]:::security
    C4["4. Copy examples to untracked backend.hcl and terraform.tfvars; replace values with approved inputs"]:::security
    C5["5. terraform init -backend-config=backend.hcl and terraform plan -out=gcp-dev.tfplan; review and estimate cost"]:::step
    C6["6. Typed human approval for exact reviewed plan and budget; no apply from stale or unreviewed plan"]:::security
    C7["7. Apply the reviewed plan only; capture outputs and synthetic smoke evidence from private approved workload"]:::data
    C8["8. Document actual evidence in reference 54 and map row 54 only after real execution output exists"]:::verify
    C9["9. Produce destroy plan, require typed teardown approval, apply reviewed destroy plan and preserve state/evidence"]:::security
    C10["10. Independent residual check includes GCS versions/soft delete, Cloud SQL backups, Pub/Sub retention and billing lag; zero cost never claimed"]:::warn
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8 --> C9 --> C10
    C1 --> C10
```


## Component-by-component comparison

### Candidate GCP mapping versus AWS/Azure references and non-equivalences

| Capability | AWS primary reference | Azure candidate reference 53 | Candidate GCP service | GCP Terraform resources | Portable adapter/contract | Documented non-equivalences / status |
|---|---|---|---|---|---|---|
| Object storage | Amazon S3 primary buckets for invoice documents/audit archive | Azure Blob Storage candidate | `Cloud Storage` uniform bucket-level access, public access prevention enforced, versioning, soft delete, lifecycle | `google_storage_bucket.invoice_documents`, `google_storage_bucket.audit_archive`, bucket IAM members, project APIs | `GcsObjectStorageAdapter`; OAuth bearer-only, SHA-256 metadata verified on read-back, relative key validation | Candidate only. S3 bucket policies/Object Lock/presigned URLs/storage classes differ from GCS IAM conditions, bucket lock/retention, signed URLs and classes. GCS XML-style wire contract is fake-tested only; lifecycle and soft delete are not instant billing cleanup. |
| Messaging | Amazon SQS + SNS optional comparison; Confluent/Kafka primary streaming | Azure Service Bus candidate | `Pub/Sub` topics, subscriptions, DLQ topics, ack deadline and regional storage policy | Three primary topics, three DLQ topics, four subscriptions with dead-letter policy | `GcpPubSubAdapter` with `PubSubConfig`; allowlist, bounded body/properties, pull lease and explicit ack/modack/dead-letter | Candidate only. SQS visibility timeout/long polling differs from Pub/Sub ack deadline/pull streaming; Pub/Sub subscriptions/filters differ from SNS/EventBridge; ack settlement is not Kafka offset/compaction or exactly-once semantics. No real Pub/Sub transport is bundled. |
| Identity | AWS IAM roles plus GitHub OIDC federation | Microsoft Entra ID managed identity + GitHub OIDC candidate | `Cloud IAM` service accounts + `Workload Identity Federation` with GitHub `OIDC` and metadata-server tokens | Four service accounts, deployment account, WIF pool/provider, WIF principal binding, 15 scoped role bindings | `GcpMetadataTokenProvider`; fixed `metadata.google.internal` endpoint, `Metadata-Flavor: Google`, bearer cache/refresh skew, `repr` redaction | Candidate only. IAM trust/role sessions are not Cloud IAM service accounts, WIF attribute mappings, attribute conditions or metadata-server tokens; role names/principalSet semantics need verification; no service-account key JSON; Cloud SQL admin user is separate from workload identities. |
| Observability | CloudWatch Logs/Metrics/Alarms + X-Ray + OTel Collector | Azure Monitor + Log Analytics + Application Insights candidate | `Cloud Monitoring` + `Cloud Logging` + OTel export candidate | Email notification channel, three candidate metric alert policies, log/metric writer bindings, monthly billing budget | `CloudMonitoringObservabilityAdapter`; bounded attributes, sensitive-key/email/Bearer/JWT redaction, injected telemetry sink | Candidate only. CloudWatch Logs Insights is not Cloud Logging query language or Cloud Monitoring MQL/PromQL; metric namespaces/labels/alerts differ; X-Ray segments are not Cloud Trace spans; public API ingestion/OTel export configuration remains cloud-only; no Grafana/Tempo/ELK replacement is claimed. |
| Relational | Amazon RDS/Aurora PostgreSQL | Azure Database for PostgreSQL Flexible Server candidate | `Cloud SQL for PostgreSQL`, private IP, private service access, IAM database authentication | `google_sql_database_instance.this`, `google_sql_user.sql_admin`, `google_sql_database.service`, private service access range/connection, VPC/subnet | SQL/JDBC contract unchanged; **no GCP SQL driver adapter is added**; Terraform maps `catalog` and `orders` databases | Candidate only. RDS parameter groups/Aurora storage/failover/IAM DB auth/Performance Insights differ from Cloud SQL flags, Enterprise single-zone lab topology, IAM DB auth and Query Insights; no cross-cloud replication/migration; synthetic data only. |
| State/network isolation | `env/aws-dev/terraform.tfstate`, VPC `10.20.0.0/16`; CDK lab `10.52.0.0/16` | `env/azure-dev/terraform.tfstate`, VNet `10.53.0.0/16` | Independent GCS state prefix `env/gcp-dev/terraform.tfstate`, VPC `10.54.0.0/16` | `backend.tf`, `backend.hcl.example`, `network.tf` (`10.54.0.0/24` private service range, `10.54.1.0/24` services subnet) | No shared state/adapter resource; fixture records isolated state keys and CIDRs | Candidate isolation contract; GCS state bucket bootstrap and real GCP state are NOT EXECUTED. GCS backend `prefix` may append `/default.tfstate`; verify actual object path during approved bootstrap. |

### Terraform root resource and guardrail inventory (local/offline validated only)

| Area | Terraform resources/objects | Guardrail proven locally | Cloud status |
|---|---|---|---|
| Core/backend | `google_project_service.required` (13 required APIs); `backend "gcs"` with `prefix = "env/gcp-dev/terraform.tfstate"`; `provider "google"` with project/region only | State prefix and VPC are isolated; no credentials, key JSON or token embedded; backend example expects separate state bucket and prefix | **NOT EXECUTED** |
| Network | `google_compute_network.this` (auto subnets false, default routes removed), `google_compute_subnetwork.services` (`10.54.1.0/24`, private Google access, flow logs), `google_compute_global_address.private_services` (`10.54.0.0/24`, `VPC_PEERING`), `google_service_networking_connection.private_vpc_connection`, allow firewall only from services subnet to tagged 5432/443, explicit deny firewall for `0.0.0.0/0` on protocol all | No public IP, NAT or public ingress; no subnet auto-creation; reserved peering range isolated from AWS/Azure/CDK; explicit deny internet ingress | **NOT EXECUTED** |
| Cloud Storage | `google_storage_bucket.invoice_documents`, `google_storage_bucket.audit_archive` (STANDARD, uniform access, public access prevention enforced, versioning, 7-day soft delete, lifecycle delete after `blob_retention_days`, `force_destroy = false`); bucket IAM objectAdmin for invoices/audit identities | Public access prevention enforced, uniform bucket-level access, versioning and lifecycle configured; no public bucket; no static HMAC/service-account key | **NOT EXECUTED** |
| Cloud SQL | `google_sql_database_instance.this` (Enterprise, shared-core `db-f1-micro`/`db-g1-small`, 10-128 GB, single-zone, private IP only, private VPC network, `ssl_mode = "ENCRYPTED_ONLY"`, IAM auth flag on, backup 7 retained, PITR off, query insights off, deletion protection off for disposable lab), `google_sql_user.sql_admin` (`CLOUD_IAM_USER`), `google_sql_database.service` for_each over 1-8 unique names | `ipv4_enabled = false`; private service access + VPC; no static password/root password field; IAM admin user only; databases mapped | **NOT EXECUTED** |
| Pub/Sub | Six topics (`orders-outbox`, `notifications-dispatch`, `ecommerce-events`, three DLQ topics) with regional storage policy and in-transit enforcement; four subscriptions (`orders-outbox-worker`, `notifications-dispatch-worker`, `catalog-projection`, `order-audit`) with ack deadline, 7-day retention, 31-day expiry, dead-letter policy and bounded max delivery attempts | Subscription/topic allowlists, bounded ack deadline 10-600s and delivery attempts 5-10; DLQ policy present; no public push endpoint | **NOT EXECUTED** |
| Identity/IAM | Four `google_service_account.service` for_each (`catalog`, `orders`, `invoices`, `audit`) plus deployment service account; Workload Identity Pool/provider with issuer `https://token.actions.githubusercontent.com`, attribute condition on repository/environment and audience scoped to pool/provider; WIF principal binding; 15 role bindings: monitoring.metricWriter + logging.logWriter for 4 services, Cloud SQL client for catalog/orders, Pub/Sub publisher for orders, Pub/Sub subscriber for audit, per-bucket objectAdmin for invoices/audit, project Viewer for deployment | No service-account key JSON; no Owner/Editor; no static credential; deployment is read-only Viewer; WIF subject restricted; exactly 15 workload/deployment role bindings + 1 WIF binding | **NOT EXECUTED** |
| Observability/budget | `google_monitoring_notification_channel.email`, three `google_monitoring_alert_policy` policies (Cloud SQL CPU > 0.8, Pub/Sub dead-letter messages > 0, Cloud Storage non-OK request count > 0), `google_billing_budget.monthly` scoped to project number with 50/80/100 percent thresholds and email notifications | Metric filter strings, thresholds and budget bounds are statically/mock validated; budget is notification-only; real alert delivery/metric namespaces remain candidate | **NOT EXECUTED** |
| Labels/variables | `locals.common_labels`: `env`, `owner`, `purpose`, `expiry`, `iac-owner = "terraform-gcp"`, `data-class`, `cost-center`, `track`; variables validate environment `gcp-dev`, `data_class = synthetic`, region allowlist `us-central1`, `us-east1`, `us-west1`, `europe-west1`, `europe-west4`, private non-overlapping `10.x.0.0/16`, lowercase suffix, project/billing/GUID-like IDs, SQL tier/version/storage, database names, admin email, GitHub repository/environment, budget `$1-$100`, GCS retention 7-90 days, ack deadline 10-600s, max delivery 5-10 | 13 mock runs include default guardrails, bounded override and 11 negative validation cases (`production`, non-synthetic, unapproved region, budget 1000, unapproved SQL tier, overlapping CIDR, duplicate/invalid DB names, broad GitHub URL, malformed expiry, malformed admin email, malformed billing account) | **NOT EXECUTED** |

### Portable contract and adapter comparison

| Port/record | Adapter/implementation | Local fake-transport coverage | Boundary / fail-closed rule | Cloud status |
|---|---|---|---|---|
| `ObjectStoragePort`, `StoredObject` | `GcsObjectStorageAdapter` | PUT/GET/DELETE round-trip, bearer header, SHA-256 metadata, generation/ETag, unsafe key rejection, reserved metadata rejection, integrity mismatch, provider 403, non-bearer/expired token rejection, default transport blocked | bucket 3-63 chars, endpoint suffix regex, key relative POSIX path up to 1024 chars, metadata <=16 entries/256 chars, no signed URL/key path, default `FailClosedHttpTransport` | **NOT EXECUTED** against GCP |
| `MessageBusPort`, `ReceivedMessage`, `PubSubConfig` | `GcpPubSubAdapter` | publish/pull/ack, allowlists, size/property validation, modack redelivery count increment, ack deadline expiry HTTP 410, duplicate settlement rejection, dead-letter reason/description, delivery-count overflow, bearer-only and default transport blocked | project ID regex, topics/subscriptions <=32, ack deadline 10-600s, max delivery 5-10, body 1-256 KiB, properties <=64 entries, settlement only for tracked ack IDs, default `FailClosedPubSubTransport` | **NOT EXECUTED** against GCP |
| `TokenProvider`, `AccessToken`, `IdentityDescriptor` | `GcpMetadataTokenProvider` | named vs default service account, `Metadata-Flavor: Google`, fixed host/path, allowlisted OAuth scopes, cache hit, refresh after refresh skew, `repr` token exclusion, invalid/expired/malformed JSON payloads, configuration guards, default transport blocked | fixed `METADATA_TOKEN_ENDPOINT` only, refresh skew 0-3600s, timeout 0-10s, allowlisted https scope, token type `Bearer`, expires_in 1-86400, no token in error message | **NOT EXECUTED** against GCP |
| `TelemetryPort`, `TelemetryEvent` | `CloudMonitoringObservabilityAdapter` | log/metric/trace envelope mapping, project/service/channel fields, timestamp/trace/span validation, attribute count/key/value type checks, sensitive-key/email/Bearer/JWT/key-value redaction, long value truncation, invalid config/environment rejection | project ID regex, service name bounded, notification channel full resource path, environment only `gcp-dev`, sink required, max attributes 1-64, value length 32-4096, no embedded credential, injected sink required | **NOT EXECUTED** against GCP |
| Fixture/status contract | `fixtures/gcp_portability_contract.json` | Fixture parsed and asserted by unit test and validator: schema/version/provider/environment/state/network/status/capabilities/non-equivalence count/cloud procedure ids and statuses | `cloud_actions = NOT EXECUTED`, `cloud_verified = false`, `feature_parity_claimed = false`, `cross_cloud_equivalence_claimed = false`, `zero_cost_claimed = false`; six procedure ids all `NOT EXECUTED` | **NOT EXECUTED** |

### Serial apply and future documentation-update protocol (NOT EXECUTED)

| Serial step | Exact action to take when human later approves | Gate/verification before moving on | Documentation action after real execution | Current status |
|---:|---|---|---|---|
| 1 | Confirm human approval record: GCP project ID/number, billing account ID, allowlisted region, monthly budget and alert email, GitHub repository/environment, separate GCS state bucket/prefix/permissions, synthetic data only, future expiry and teardown owner; confirm reference 44/45/46/52 AWS gates as required by human. | Written approval with named owner and budget; no secrets/credentials committed; values fit `variables.tf` allowlists. | Record approval reference and date in doc 54 cloud evidence; never record secret values. | **NOT EXECUTED** |
| 2 | Separately create/verify approved GCS state bucket, permissions, versioning/locking controls and `env/gcp-dev/terraform.tfstate` prefix using approved Workload Identity/ADC identity. | State bucket protected and separate from AWS/Azure/bootstrap; actual object path semantics (`prefix` possibly appending `/default.tfstate`) confirmed; backup/versioning/retention understood. | Record bucket/prefix metadata only, not credentials. | **NOT EXECUTED** |
| 3 | Copy `backend.hcl.example` to ignored `backend.hcl` and `terraform.tfvars.example` to ignored `terraform.tfvars`; replace example values with approved values; ensure Git ignores both. | `git status --short` shows neither file; no `.tfstate`/`.tfplan`/key JSON tracked; `data_class = synthetic`, budget bounded, expiry future. | Do not commit ignored files; record redacted variable summary only. | **NOT EXECUTED** |
| 4 | From `05_INFRASTRUCTURE/terraform/environments/gcp-dev/`, authenticate with approved Workload Identity/ADC and run `terraform init -backend-config=backend.hcl -input=false`. | Backend initializes into `env/gcp-dev/terraform.tfstate`; provider 8.2.0 matches lockfile; no other cloud state touched. | Record init output/state prefix confirmation, including actual object key. | **NOT EXECUTED** |
| 5 | Run `terraform plan -var-file=terraform.tfvars -out=gcp-dev.tfplan`, then review plan (API enablement, VPC/firewall, private service access, SQL, buckets, Pub/Sub, IAM/WIF, alerts/budget) and estimate cost. | Plan is saved, digest recorded, no unexpected public access or broad role; cost/budget accepted by human. | Record plan summary/digest and cost review, not secrets. | **NOT EXECUTED** |
| 6 | Obtain typed human approval for the exact reviewed plan and budget; only then run `terraform apply gcp-dev.tfplan` (never apply an unreviewed saved plan or auto-approve blindly). | Approval ties to plan digest; apply output captured; no manual drift creation. | Record apply output digest/evidence and actual resource inventory. | **NOT EXECUTED** |
| 7 | From an approved private GCP workload with an assigned service account, smoke-test metadata-server token acquisition, GCS put/get/delete with synthetic data, Pub/Sub publish/pull/ack or dead-letter with synthetic messages, and sanitized telemetry export via an approved OTel/Cloud Monitoring path. | All traffic private where required; synthetic data only; tokens/keys not printed; no real secrets/PII. | Record exact smoke outputs/digests and adapters used; if a real transport is not yet implemented, state that and keep runtime adapter smoke NOT EXECUTED. | **NOT EXECUTED** |
| 8 | Produce destroy plan: `terraform plan -destroy -var-file=terraform.tfvars -out=gcp-destroy.tfplan`; review; require typed teardown approval; apply only that reviewed destroy plan. | Destroy output captured; state bucket/evidence preserved (not destroyed with lab unless separately approved). | Record destroy output digest/date and preserved backend/evidence paths. | **NOT EXECUTED** |
| 9 | Run independent residual check outside Terraform for GCS objects/versions/soft delete, Cloud SQL backups/snapshots, Pub/Sub retained/dead-letter messages, service accounts/WIF/IAM bindings, monitoring policies, budget, VPC/firewall/private service access and billing lag. | Residual report names owner, expected billing/manual action and confirms cleanup status; never says zero cost. | Record residual report and open manual items; update map row `54` honest status. | **NOT EXECUTED** |

**Rule for this document:** while any row above is `NOT EXECUTED`, this file and the map must say `NOT EXECUTED`. Only after real outputs exist may the specific evidence row move to executed, with command/output digest and any discovered deviations recorded truthfully. Do not rewrite earlier references `01`–`53` or optional `51A`.

## Complete file contents

### Complete file tree with status markers

```text
05_INFRASTRUCTURE/terraform/environments/gcp-dev/                              # GCP Terraform environment root (reference 54)
├── .terraform.lock.hcl                 # NEW (ref 54) pinned google 8.2.0 provider checksums
├── README.md                           # NEW (ref 54) candidate mapping, guardrails, offline/cloud procedure
├── backend.hcl.example                 # NEW (ref 54) example separate GCS state backend config
├── backend.tf                          # NEW (ref 54) GCS backend, isolated state prefix
├── data.tf                             # NEW (ref 54) Cloud Storage + Cloud SQL for PostgreSQL
├── identity.tf                         # NEW (ref 54) service accounts, GitHub OIDC WIF, scoped IAM
├── locals.tf                           # NEW (ref 54) labels, naming, ranges and guardrail locals
├── messaging.tf                        # NEW (ref 54) Pub/Sub topics/DLQ/subscriptions
├── network.tf                          # NEW (ref 54) VPC, subnet, private service access, firewalls
├── observability.tf                    # NEW (ref 54) Cloud Monitoring alerts + billing budget
├── outputs.tf                          # NEW (ref 54) contract/guardrail outputs
├── providers.tf                        # NEW (ref 54) google provider, no embedded credentials
├── terraform.tfvars.example            # NEW (ref 54) safe example values (ignored copy is terraform.tfvars)
├── tests/
│   └── gcp_plan.tftest.hcl             # NEW (ref 54) 13 mock-provider plan/validation runs
├── variables.tf                        # NEW (ref 54) validated inputs and allowlists
└── versions.tf                         # NEW (ref 54) Terraform/provider version pins

04_APPLICATION/ecommerce-platform/platform/gcp-portability/                             # portable ports + candidate GCP adapters (reference 54)
├── .gitignore                          # NEW (ref 54) Python cache ignore
├── README.md                           # NEW (ref 54) package guide and honesty/non-equivalence notes
├── fixtures/
│   └── gcp_portability_contract.json   # NEW (ref 54) machine-readable mapping/non-equivalences/status
├── scripts/
│   ├── run-local-validation.sh         # NEW (ref 54) offline 8-stage validation runner
│   ├── scan_project.py                 # NEW (ref 54) secret/marker/suppression/state scanner
│   └── verify_reference_54.py          # NEW (ref 54) exact doc/Mermaid/Terraform/fixture/map validator
├── src/
│   └── gcp_portability/
│       ├── __init__.py                 # NEW (ref 54) package exports
│       ├── contracts.py                # NEW (ref 54) provider-neutral protocols/dataclasses
│       ├── gcp_adapters.py             # NEW (ref 54) candidate GCP adapters with injected transports
│       └── guardrails.py               # NEW (ref 54) fail-closed transport, redaction, validation
└── tests/
    └── test_gcp_portability.py         # NEW (ref 54) 17 offline contract/static tests

04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md
                                        # UPDATED (tracker only in this turn; status/progress/log/pointer)
04_APPLICATION/ecommerce-platform/docs/54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md
                                        # NEW (this complete reference; not self-listed as a File section)
```

### Complete file-purpose table

| # | Status | Workspace-relative full path | Application-relative path (where under app repo) | Purpose |
|---:|---|---|---|---|
| 1 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/.terraform.lock.hcl` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/.terraform.lock.hcl` | Pinned Terraform provider lockfile: `hashicorp/google` 8.2.0 with registry, version, `h1:` and multi-platform `zh:` checksums. |
| 2 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/README.md` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/README.md` | GCP Terraform root guide: candidate mapping, isolation/safety guardrails, offline validation commands and documented cloud-only procedure that is NOT EXECUTED. |
| 3 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/backend.hcl.example` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/backend.hcl.example` | Example GCS remote-state backend settings for an approved separate state bucket and the isolated `env/gcp-dev/terraform.tfstate` prefix; the real `backend.hcl` stays untracked. |
| 4 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/backend.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/backend.tf` | GCS backend declaration with isolated state prefix `env/gcp-dev/terraform.tfstate`; never shares AWS/Azure/bootstrap state. |
| 5 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/data.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/data.tf` | Private uniform-access Cloud Storage buckets with versioning/soft delete/lifecycle, private-IP Cloud SQL for PostgreSQL, IAM admin user and bounded service databases. |
| 6 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/identity.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/identity.tf` | Four service accounts plus deployment service account, GitHub OIDC workload identity pool/provider, WIF binding and 15 scoped IAM role bindings. |
| 7 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/locals.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/locals.tf` | Name prefix, service/API allowlists, required labels, subnet/private-service range derivation and central private/IAM/budget guardrail values. |
| 8 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/messaging.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/messaging.tf` | Pub/Sub topics, dead-letter topics and subscriptions with regional message storage policy, in-transit enforcement, bounded ack deadlines and dead-letter policies. |
| 9 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/network.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/network.tf` | Isolated VPC `10.54.0.0/16`, private services subnet, reserved private service access range/connection, explicit private allow firewall and internet-ingress deny firewall. |
| 10 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/observability.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/observability.tf` | Cloud Monitoring email channel, three candidate metric alert policies and monthly billing budget notifications at 50/80/100 percent thresholds. |
| 11 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/outputs.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/outputs.tf` | Contract outputs proving privacy/IAM/label/isolation guardrails and selecting names/counts/budget values. |
| 12 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/providers.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/providers.tf` | Pinned `google` provider configuration using approved project/region and ambient ADC or workload identity; no embedded credentials or key JSON. |
| 13 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/terraform.tfvars.example` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/terraform.tfvars.example` | Safe example values for `gcp-dev` with synthetic data, allowlisted region, bounded SQL/budget/Pub/Sub settings and no credential/key fields; copied only to ignored `terraform.tfvars`. |
| 14 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/tests/gcp_plan.tftest.hcl` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/tests/gcp_plan.tftest.hcl` | Offline `mock_provider "google" {}` plan tests: default private/IAM/budget behavior, bounded override and eleven negative validation cases (13 runs). |
| 15 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/variables.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/variables.tf` | Validated inputs for environment, project ID/number, billing account, region allowlist, naming, labels, synthetic data, expiry, VPC, SQL sizing/version/databases/admin, GitHub repository/environment, email, budget, GCS retention and Pub/Sub bounds. |
| 16 | NEW | `05_INFRASTRUCTURE/terraform/environments/gcp-dev/versions.tf` | `../05_INFRASTRUCTURE/terraform/environments/gcp-dev/versions.tf` | Terraform version constraint and exact `hashicorp/google = 8.2.0` provider requirement. |
| 17 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/.gitignore` | `platform/gcp-portability/.gitignore` | Ignores local Python bytecode caches for the portability package. |
| 18 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/README.md` | `platform/gcp-portability/README.md` | Adapter package guide: candidate mapping, non-equivalences, contracts/tests, offline runner and cloud-only NOT EXECUTED procedure. |
| 19 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/fixtures/gcp_portability_contract.json` | `platform/gcp-portability/fixtures/gcp_portability_contract.json` | Machine-readable capability/non-equivalence/state-isolation fixture with honest status flags and six `NOT EXECUTED` cloud-only procedures. |
| 20 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/run-local-validation.sh` | `platform/gcp-portability/scripts/run-local-validation.sh` | Eight-stage offline runner: syntax/fmt, scan, Python tests, Terraform init(-backend=false)/validate/mock-test, existing structure/secret gates, fixture/port checks, fail-closed transport proof and reference doc/map validation. |
| 21 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/scan_project.py` | `platform/gcp-portability/scripts/scan_project.py` | Offline scanner for hardcoded GCP/AWS/GitHub/Vault secret patterns, state/plan/secret files, task markers and lint/type suppressions in the package and GCP Terraform root. |
| 22 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/verify_reference_54.py` | `platform/gcp-portability/scripts/verify_reference_54.py` | Offline validator for exact doc file sections, required headings/disclosures, 10 numbered Mermaid diagrams, Terraform guardrails/isolation, fixture honesty, cache/state hygiene and service-map row/pointer invariants. |
| 23 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/src/gcp_portability/__init__.py` | `platform/gcp-portability/src/gcp_portability/__init__.py` | Package exports for portable contracts/errors/records; no live transport is bundled. |
| 24 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/src/gcp_portability/contracts.py` | `platform/gcp-portability/src/gcp_portability/contracts.py` | Provider-neutral protocols and immutable data records for object storage, messaging, token/identity and telemetry, with token text excluded from `repr`. |
| 25 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/src/gcp_portability/gcp_adapters.py` | `platform/gcp-portability/src/gcp_portability/gcp_adapters.py` | Candidate GCP adapters for metadata-server tokens, GCS object wire contract, Pub/Sub pull/ack settlement and redacted Cloud Monitoring/OTel envelopes, all behind injected transports or fail-closed defaults. |
| 26 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/src/gcp_portability/guardrails.py` | `platform/gcp-portability/src/gcp_portability/guardrails.py` | Fail-closed default HTTP transport, telemetry attribute/cardinality sanitization and redaction patterns, identifier validation and GCP OAuth scope constants. |
| 27 | NEW | `04_APPLICATION/ecommerce-platform/platform/gcp-portability/tests/test_gcp_portability.py` | `platform/gcp-portability/tests/test_gcp_portability.py` | 17 offline contract/static tests: metadata request/cache/refresh/error paths, GCS round-trip/integrity/validation, Pub/Sub settlement/deadlines/DLQ, telemetry redaction/validation, fixture honesty and Terraform static guardrails. |
| 28 | UPDATED | `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | `docs/SERVICE_REFERENCE_MAP.md` | Tracker-only update: row `54` local validated/cloud NOT EXECUTED, status/progress/queue/log/evidence and pointer `55`; existing rows `01`–`53` and `51A` preserved. |

### File 1 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/.terraform.lock.hcl` — NEW (file 1 of 27 for reference 54)

Pinned Terraform provider lockfile: `hashicorp/google` 8.2.0 with registry, version, `h1:` and multi-platform `zh:` checksums.

````hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/google" {
  version     = "8.2.0"
  constraints = "8.2.0"
  hashes = [
    "h1:3rpSc3TKTZZn+SzBQmSwtBoNy9jdCIVAyuszMGMbAJk=",
    "zh:33d5af72bbd029230ce646afe0758bce51def93eeca10c84888cbc6d1528d196",
    "zh:389f386f3127ba71d1b4dfd421dea33d370e15d0d5ae72aaa59aff680d1e389c",
    "zh:6267367e2f7316be0599720e232cc4299d591389576857cb399d69e05bc31c5a",
    "zh:682c5a03828e2b28ae1f7749bcee662b00fb4bf70f630a7c5a7e99c464fb70f9",
    "zh:746bafbd3ec77c44acc07eb5b2926c019e5b4b75ad12d85eae1fb045323e8564",
    "zh:8347ff1cbb406c112099a7d586a6b0d7270d548721de13abfc796039687bdbf2",
    "zh:c5e0e6014dbcd99df763bd71d6b8c5e50251c25643e2f381610e6fc4c48e28b1",
    "zh:c7909c30cad99f08d5fc5c0eb8fbfb2d59a6c755aa208d831c68dac483b653e4",
    "zh:d578c86354d0abf6a1be0788639b1cd491363d8ca43b2db9d40b64c0503ac9db",
    "zh:d6c106186f21ab8016a7876e17a0b2fa4ac89406439ed582f84e50035c5aa805",
    "zh:f1e6883783fa8cb5817a0b60b7dee29cd30979c804cd6dfff626aaab143a5ea5",
    "zh:f569b65999264a9416862bca5cd2a6177d94ccb0424f3a4ef424428912b9cb3c",
  ]
}
````

### File 2 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/README.md` — NEW (file 2 of 27 for reference 54)

GCP Terraform root guide: candidate mapping, isolation/safety guardrails, offline validation commands and documented cloud-only procedure that is NOT EXECUTED.

````markdown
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
````

### File 3 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/backend.hcl.example` — NEW (file 3 of 27 for reference 54)

Example GCS remote-state backend settings for an approved separate state bucket and the isolated `env/gcp-dev/terraform.tfstate` prefix; the real `backend.hcl` stays untracked.

````hcl
# Copy to backend.hcl (ignored by Git) after a separate approved GCS state
# bucket, permissions and locking/versioning controls exist. Keep state
# independent from AWS and Azure; never reuse env/aws-dev or env/azure-dev state.
bucket = "REPLACE_WITH_APPROVED_GCS_STATE_BUCKET"
prefix = "env/gcp-dev/terraform.tfstate"
````

### File 4 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/backend.tf` — NEW (file 4 of 27 for reference 54)

GCS backend declaration with isolated state prefix `env/gcp-dev/terraform.tfstate`; never shares AWS/Azure/bootstrap state.

````hcl
terraform {
  backend "gcs" {
    prefix = "env/gcp-dev/terraform.tfstate"
  }
}
````

### File 5 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/data.tf` — NEW (file 5 of 27 for reference 54)

Private uniform-access Cloud Storage buckets with versioning/soft delete/lifecycle, private-IP Cloud SQL for PostgreSQL, IAM admin user and bounded service databases.

````hcl
resource "google_storage_bucket" "invoice_documents" {
  name                        = "${local.name_prefix}-invoice-documents"
  project                     = var.project_id
  location                    = var.region
  storage_class               = "STANDARD"
  uniform_bucket_level_access = local.guardrails.storage_uniform_bucket_level_access
  public_access_prevention    = local.guardrails.storage_public_access_prevention
  force_destroy               = false
  labels                      = local.common_labels

  versioning {
    enabled = local.guardrails.storage_versioning_enabled
  }

  soft_delete_policy {
    retention_duration_seconds = 604800
  }

  lifecycle_rule {
    condition {
      age        = var.blob_retention_days
      with_state = "ANY"
    }

    action {
      type = "Delete"
    }
  }

  depends_on = [google_project_service.required]
}

resource "google_storage_bucket" "audit_archive" {
  name                        = "${local.name_prefix}-audit-archive"
  project                     = var.project_id
  location                    = var.region
  storage_class               = "STANDARD"
  uniform_bucket_level_access = local.guardrails.storage_uniform_bucket_level_access
  public_access_prevention    = local.guardrails.storage_public_access_prevention
  force_destroy               = false
  labels                      = local.common_labels

  versioning {
    enabled = local.guardrails.storage_versioning_enabled
  }

  soft_delete_policy {
    retention_duration_seconds = 604800
  }

  lifecycle_rule {
    condition {
      age        = var.blob_retention_days
      with_state = "ANY"
    }

    action {
      type = "Delete"
    }
  }

  depends_on = [google_project_service.required]
}

resource "google_sql_database_instance" "this" {
  name                = "sql-${local.name_prefix}"
  project             = var.project_id
  region              = var.region
  database_version    = var.sql_database_version
  deletion_protection = false

  settings {
    tier                        = var.sql_tier
    edition                     = "ENTERPRISE"
    disk_size                   = var.sql_disk_size_gb
    disk_type                   = "PD_SSD"
    disk_autoresize             = false
    availability_type           = "ZONAL"
    deletion_protection_enabled = false
    user_labels                 = local.common_labels

    database_flags {
      name  = "cloudsql_iam_authentication"
      value = "on"
    }

    ip_configuration {
      ipv4_enabled                                  = local.guardrails.cloud_sql_public_ip_enabled
      private_network                               = google_compute_network.this.id
      ssl_mode                                      = "ENCRYPTED_ONLY"
      enable_private_path_for_google_cloud_services = true
    }

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = false
      start_time                     = "03:00"

      backup_retention_settings {
        retained_backups = 7
        retention_unit   = "COUNT"
      }
    }

    location_preference {
      zone = "${var.region}-a"
    }

    insights_config {
      query_insights_enabled = false
    }
  }

  depends_on = [
    google_project_service.required,
    google_service_networking_connection.private_vpc_connection,
  ]
}

resource "google_sql_user" "sql_admin" {
  project  = var.project_id
  instance = google_sql_database_instance.this.name
  name     = var.sql_admin_iam_email
  type     = "CLOUD_IAM_USER"
}

resource "google_sql_database" "service" {
  for_each = toset(var.database_names)

  project  = var.project_id
  instance = google_sql_database_instance.this.name
  name     = each.value
  charset  = "UTF8"
}
````

### File 6 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/identity.tf` — NEW (file 6 of 27 for reference 54)

Four service accounts plus deployment service account, GitHub OIDC workload identity pool/provider, WIF binding and 15 scoped IAM role bindings.

````hcl
resource "google_service_account" "service" {
  for_each = local.app_services

  project      = var.project_id
  account_id   = "sa-${local.name_prefix}-${each.key}"
  display_name = "GCP portability ${each.key} service identity"
  description  = "Disposable least-privilege service identity for the ${each.key} portability contract; no static key is created."

  depends_on = [google_project_service.required]
}

resource "google_service_account" "deployment" {
  project      = var.project_id
  account_id   = "sa-${local.name_prefix}-deploy"
  display_name = "GCP portability deployment identity"
  description  = "Deployment identity intended for GitHub OIDC workload identity federation; no static key is created."

  depends_on = [google_project_service.required]
}

resource "google_iam_workload_identity_pool" "github" {
  project                   = var.project_id
  workload_identity_pool_id = "wif-${local.name_prefix}"
  display_name              = "GitHub Actions OIDC pool for ${var.environment}"
  description               = "Isolated workload identity pool for restricted GitHub OIDC federation; no AWS/Azure pool reuse."

  depends_on = [google_project_service.required]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  project                            = var.project_id
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"
  display_name                       = "GitHub Actions OIDC provider"
  description                        = "OIDC provider restricted by repository and environment attribute condition."

  attribute_mapping = {
    "google.subject"        = "assertion.sub"
    "attribute.repository"  = "assertion.repository"
    "attribute.environment" = "assertion.environment"
  }

  attribute_condition = "assertion.repository == \"${var.github_repository}\" && assertion.environment == \"${var.github_environment}\""

  oidc {
    issuer_uri        = "https://token.actions.githubusercontent.com"
    allowed_audiences = [local.wif_audience]
  }
}

resource "google_service_account_iam_member" "github_wif_user" {
  service_account_id = google_service_account.deployment.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/projects/${var.project_number}/locations/global/workloadIdentityPools/${google_iam_workload_identity_pool.github.workload_identity_pool_id}/attribute.repository/${var.github_repository}"
}

resource "google_project_iam_member" "service_metric_writer" {
  for_each = local.app_services

  project = var.project_id
  role    = "roles/monitoring.metricWriter"
  member  = "serviceAccount:${google_service_account.service[each.key].email}"
}

resource "google_project_iam_member" "service_log_writer" {
  for_each = local.app_services

  project = var.project_id
  role    = "roles/logging.logWriter"
  member  = "serviceAccount:${google_service_account.service[each.key].email}"
}

resource "google_project_iam_member" "service_cloudsql_client" {
  for_each = toset(["catalog", "orders"])

  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.service[each.key].email}"
}

resource "google_project_iam_member" "deployment_viewer" {
  project = var.project_id
  role    = "roles/viewer"
  member  = "serviceAccount:${google_service_account.deployment.email}"
}

resource "google_pubsub_topic_iam_member" "orders_publisher" {
  project = var.project_id
  topic   = google_pubsub_topic.orders_outbox.name
  role    = "roles/pubsub.publisher"
  member  = "serviceAccount:${google_service_account.service["orders"].email}"
}

resource "google_pubsub_subscription_iam_member" "audit_subscriber" {
  project      = var.project_id
  subscription = google_pubsub_subscription.order_audit.name
  role         = "roles/pubsub.subscriber"
  member       = "serviceAccount:${google_service_account.service["audit"].email}"
}

resource "google_storage_bucket_iam_member" "invoices_object_admin" {
  bucket = google_storage_bucket.invoice_documents.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.service["invoices"].email}"
}

resource "google_storage_bucket_iam_member" "audit_object_admin" {
  bucket = google_storage_bucket.audit_archive.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.service["audit"].email}"
}
````

### File 7 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/locals.tf` — NEW (file 7 of 27 for reference 54)

Name prefix, service/API allowlists, required labels, subnet/private-service range derivation and central private/IAM/budget guardrail values.

````hcl
locals {
  name_prefix  = "gcp-${var.environment}-${var.name_suffix}"
  app_services = toset(["catalog", "orders", "invoices", "audit"])

  required_services = toset([
    "cloudbilling.googleapis.com",
    "cloudresourcemanager.googleapis.com",
    "compute.googleapis.com",
    "iam.googleapis.com",
    "iamcredentials.googleapis.com",
    "logging.googleapis.com",
    "monitoring.googleapis.com",
    "pubsub.googleapis.com",
    "serviceusage.googleapis.com",
    "servicenetworking.googleapis.com",
    "sqladmin.googleapis.com",
    "storage.googleapis.com",
    "billingbudgets.googleapis.com",
  ])

  common_labels = {
    env         = var.environment
    owner       = var.owner
    purpose     = "${var.project}-gcp-portability-lab"
    expiry      = var.expiry
    iac-owner   = "terraform-gcp"
    data-class  = var.data_class
    cost-center = var.cost_center
    track       = "gcp-portability-disposable"
  }

  subnet_prefixes = {
    private_services = cidrsubnet(var.vpc_cidr, 8, 0)
    services         = cidrsubnet(var.vpc_cidr, 8, 1)
  }

  wif_audience = "https://iam.googleapis.com/projects/${var.project_number}/locations/global/workloadIdentityPools/wif-${local.name_prefix}/providers/github"

  guardrails = {
    required_service_count              = length(local.required_services)
    cloud_sql_public_ip_enabled         = false
    cloud_sql_private_network_enabled   = true
    cloudsql_iam_auth_enabled           = true
    storage_public_access_prevention    = "enforced"
    storage_uniform_bucket_level_access = true
    storage_versioning_enabled          = true
    pubsub_dead_letter_enabled          = true
    pubsub_message_retention            = "604800s"
    pubsub_ack_deadline_seconds         = var.ack_deadline_seconds
    pubsub_max_delivery_attempts        = var.max_delivery_attempts
    metric_alert_count                  = 3
    service_account_count               = length(local.app_services) + 1
    role_assignment_count               = 15
    wif_binding_count                   = 1
    database_names                      = [for name in var.database_names : name]
  }
}
````

### File 8 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/messaging.tf` — NEW (file 8 of 27 for reference 54)

Pub/Sub topics, dead-letter topics and subscriptions with regional message storage policy, in-transit enforcement, bounded ack deadlines and dead-letter policies.

````hcl
resource "google_pubsub_topic" "orders_outbox" {
  name                       = "orders-outbox"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "notifications_dispatch" {
  name                       = "notifications-dispatch"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "ecommerce_events" {
  name                       = "ecommerce-events"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "orders_outbox_dlq" {
  name                       = "orders-outbox-dlq"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "notifications_dispatch_dlq" {
  name                       = "notifications-dispatch-dlq"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "ecommerce_events_dlq" {
  name                       = "ecommerce-events-dlq"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_subscription" "orders_outbox_worker" {
  name                       = "orders-outbox-worker"
  project                    = var.project_id
  topic                      = google_pubsub_topic.orders_outbox.id
  ack_deadline_seconds       = local.guardrails.pubsub_ack_deadline_seconds
  message_retention_duration = local.guardrails.pubsub_message_retention
  retain_acked_messages      = false
  enable_message_ordering    = false
  labels                     = local.common_labels

  expiration_policy {
    ttl = "2678400s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.orders_outbox_dlq.id
    max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts
  }
}

resource "google_pubsub_subscription" "notifications_dispatch_worker" {
  name                       = "notifications-dispatch-worker"
  project                    = var.project_id
  topic                      = google_pubsub_topic.notifications_dispatch.id
  ack_deadline_seconds       = local.guardrails.pubsub_ack_deadline_seconds
  message_retention_duration = local.guardrails.pubsub_message_retention
  retain_acked_messages      = false
  enable_message_ordering    = false
  labels                     = local.common_labels

  expiration_policy {
    ttl = "2678400s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.notifications_dispatch_dlq.id
    max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts
  }
}

resource "google_pubsub_subscription" "catalog_projection" {
  name                       = "catalog-projection"
  project                    = var.project_id
  topic                      = google_pubsub_topic.ecommerce_events.id
  ack_deadline_seconds       = local.guardrails.pubsub_ack_deadline_seconds
  message_retention_duration = local.guardrails.pubsub_message_retention
  retain_acked_messages      = false
  enable_message_ordering    = false
  labels                     = local.common_labels

  expiration_policy {
    ttl = "2678400s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.ecommerce_events_dlq.id
    max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts
  }
}

resource "google_pubsub_subscription" "order_audit" {
  name                       = "order-audit"
  project                    = var.project_id
  topic                      = google_pubsub_topic.ecommerce_events.id
  ack_deadline_seconds       = local.guardrails.pubsub_ack_deadline_seconds
  message_retention_duration = local.guardrails.pubsub_message_retention
  retain_acked_messages      = false
  enable_message_ordering    = false
  labels                     = local.common_labels

  expiration_policy {
    ttl = "2678400s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.ecommerce_events_dlq.id
    max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts
  }
}
````

### File 9 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/network.tf` — NEW (file 9 of 27 for reference 54)

Isolated VPC `10.54.0.0/16`, private services subnet, reserved private service access range/connection, explicit private allow firewall and internet-ingress deny firewall.

````hcl
resource "google_project_service" "required" {
  for_each = local.required_services

  project = var.project_id
  service = each.value

  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_compute_network" "this" {
  name                            = "vpc-${local.name_prefix}"
  project                         = var.project_id
  auto_create_subnetworks         = false
  routing_mode                    = "REGIONAL"
  delete_default_routes_on_create = true
  description                     = "Isolated 10.54.0.0/16 VPC for the disposable GCP portability slice."
}

resource "google_compute_subnetwork" "services" {
  name                     = "snet-${local.name_prefix}-services"
  project                  = var.project_id
  region                   = var.region
  network                  = google_compute_network.this.id
  ip_cidr_range            = local.subnet_prefixes.services
  private_ip_google_access = true
  description              = "Private services subnet with no public IP allocation; no NAT gateway is provisioned."

  log_config {
    aggregation_interval = "INTERVAL_5_SEC"
    flow_sampling        = 0.5
    metadata             = "INCLUDE_ALL_METADATA"
  }

  depends_on = [google_project_service.required]
}

resource "google_compute_global_address" "private_services" {
  name          = "psa-${local.name_prefix}"
  project       = var.project_id
  purpose       = "VPC_PEERING"
  address_type  = "INTERNAL"
  network       = google_compute_network.this.id
  address       = cidrhost(local.subnet_prefixes.private_services, 0)
  prefix_length = 24
  description   = "Reserved range for private service access from the isolated VPC to managed services."

  depends_on = [google_project_service.required]
}

resource "google_service_networking_connection" "private_vpc_connection" {
  network                 = google_compute_network.this.id
  service                 = "servicenetworking.googleapis.com"
  reserved_peering_ranges = [google_compute_global_address.private_services.name]

  depends_on = [
    google_project_service.required,
    google_compute_global_address.private_services,
  ]
}

resource "google_compute_firewall" "allow_private_services" {
  name        = "fw-${local.name_prefix}-allow-private-services"
  project     = var.project_id
  network     = google_compute_network.this.name
  direction   = "INGRESS"
  priority    = 1000
  description = "Allow only the private services subnet to reach tagged internal workloads on PostgreSQL and TLS ports."

  source_ranges = [local.subnet_prefixes.services]
  target_tags   = ["gcp-portability-services"]

  allow {
    protocol = "tcp"
    ports    = ["5432", "443"]
  }

  log_config {
    metadata = "INCLUDE_ALL_METADATA"
  }

  depends_on = [google_project_service.required]
}

resource "google_compute_firewall" "deny_internet_ingress" {
  name        = "fw-${local.name_prefix}-deny-internet-ingress"
  project     = var.project_id
  network     = google_compute_network.this.name
  direction   = "INGRESS"
  priority    = 4000
  description = "Explicitly deny all internet ingress; no public listener, public IP or ingress edge is provisioned in this slice."

  source_ranges = ["0.0.0.0/0"]

  deny {
    protocol = "all"
  }

  log_config {
    metadata = "INCLUDE_ALL_METADATA"
  }

  depends_on = [google_project_service.required]
}
````

### File 10 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/observability.tf` — NEW (file 10 of 27 for reference 54)

Cloud Monitoring email channel, three candidate metric alert policies and monthly billing budget notifications at 50/80/100 percent thresholds.

````hcl
resource "google_monitoring_notification_channel" "email" {
  project      = var.project_id
  display_name = "GCP portability alerts ${var.environment}"
  type         = "email"
  enabled      = true
  labels = {
    email_address = var.alarm_email
  }
  user_labels = local.common_labels

  depends_on = [google_project_service.required]
}

resource "google_monitoring_alert_policy" "cloudsql_cpu_high" {
  project               = var.project_id
  display_name          = "GCP portability Cloud SQL CPU high ${local.name_prefix}"
  combiner              = "OR"
  enabled               = true
  severity              = "ERROR"
  user_labels           = local.common_labels
  notification_channels = [google_monitoring_notification_channel.email.id]

  conditions {
    display_name = "Cloud SQL CPU utilization above 0.8"

    condition_threshold {
      filter          = "resource.type=\"cloudsql_database\" AND metric.type=\"cloudsql.googleapis.com/database/cpu/utilization\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0.8
      duration        = "300s"

      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_MEAN"
      }

      trigger {
        count = 1
      }
    }
  }

  documentation {
    mime_type = "text/markdown"
    subject   = "GCP portability Cloud SQL CPU alert"
    content   = "Candidate Cloud SQL CPU alert for the disposable gcp-dev portability lab; metric availability must be verified in an approved project before apply."
  }

  depends_on = [google_project_service.required]
}

resource "google_monitoring_alert_policy" "pubsub_dead_letter_messages" {
  project               = var.project_id
  display_name          = "GCP portability Pub/Sub dead-letter messages ${local.name_prefix}"
  combiner              = "OR"
  enabled               = true
  severity              = "ERROR"
  user_labels           = local.common_labels
  notification_channels = [google_monitoring_notification_channel.email.id]

  conditions {
    display_name = "Pub/Sub subscription dead-letter messages greater than zero"

    condition_threshold {
      filter          = "resource.type=\"pubsub_subscription\" AND metric.type=\"pubsub.googleapis.com/subscription/dead_letter_message_count\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0
      duration        = "300s"

      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_RATE"
      }

      trigger {
        count = 1
      }
    }
  }

  documentation {
    mime_type = "text/markdown"
    subject   = "GCP portability Pub/Sub dead-letter alert"
    content   = "Candidate Pub/Sub dead-letter alert. This is not a claim of Cloud Monitoring metric or alert parity with CloudWatch/SNS."
  }

  depends_on = [google_project_service.required]
}

resource "google_monitoring_alert_policy" "storage_request_errors" {
  project               = var.project_id
  display_name          = "GCP portability Storage request errors ${local.name_prefix}"
  combiner              = "OR"
  enabled               = true
  severity              = "ERROR"
  user_labels           = local.common_labels
  notification_channels = [google_monitoring_notification_channel.email.id]

  conditions {
    display_name = "Cloud Storage non-OK API request count greater than zero"

    condition_threshold {
      filter          = "resource.type=\"gcs_bucket\" AND metric.type=\"storage.googleapis.com/api/request_count\" AND metric.labels.response_code!=\"OK\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0
      duration        = "300s"

      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_RATE"
      }

      trigger {
        count = 1
      }
    }
  }

  documentation {
    mime_type = "text/markdown"
    subject   = "GCP portability Cloud Storage error alert"
    content   = "Candidate Cloud Storage API error alert for the disposable gcp-dev lab; response-code label behavior and alert delivery must be verified before cloud apply."
  }

  depends_on = [google_project_service.required]
}

resource "google_billing_budget" "monthly" {
  billing_account = var.billing_account_id
  display_name    = "budget-${local.name_prefix}-monthly"

  budget_filter {
    projects        = ["projects/${var.project_number}"]
    calendar_period = "MONTH"
  }

  amount {
    specified_amount {
      currency_code = "USD"
      units         = tostring(var.monthly_budget_usd)
    }
  }

  threshold_rules {
    threshold_percent = 0.5
    spend_basis       = "CURRENT_SPEND"
  }

  threshold_rules {
    threshold_percent = 0.8
    spend_basis       = "CURRENT_SPEND"
  }

  threshold_rules {
    threshold_percent = 1.0
    spend_basis       = "CURRENT_SPEND"
  }

  all_updates_rule {
    monitoring_notification_channels = [google_monitoring_notification_channel.email.id]
    disable_default_iam_recipients   = true
  }

  depends_on = [google_project_service.required]
}
````

### File 11 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/outputs.tf` — NEW (file 11 of 27 for reference 54)

Contract outputs proving privacy/IAM/label/isolation guardrails and selecting names/counts/budget values.

````hcl
output "environment" {
  description = "Explicit allowlisted disposable environment."
  value       = var.environment
}

output "project_id" {
  description = "Approved Google Cloud project ID."
  value       = var.project_id
}

output "project_number" {
  description = "Approved numeric project number used for workload identity principal sets."
  value       = var.project_number
}

output "region" {
  description = "Approved GCP region allowlist value."
  value       = var.region
}

output "name_prefix" {
  description = "Naming prefix proving isolation from AWS/Azure/CDK tracks."
  value       = local.name_prefix
}

output "vpc_cidr" {
  description = "Isolated private address space."
  value       = var.vpc_cidr
}

output "vpc_name" {
  description = "Isolated VPC name."
  value       = google_compute_network.this.name
}

output "subnet_prefixes" {
  description = "Private subnet and private service access ranges derived from vpc_cidr."
  value       = local.subnet_prefixes
}

output "private_networking_only" {
  description = "True when Cloud SQL public IP is disabled and private network plus private services range are configured."
  value = (
    !local.guardrails.cloud_sql_public_ip_enabled &&
    local.guardrails.cloud_sql_private_network_enabled
  )
}

output "cloud_sql_public_ip_enabled" {
  description = "Must be false; Cloud SQL has no public IPv4 address."
  value       = local.guardrails.cloud_sql_public_ip_enabled
}

output "cloud_sql_private_network_enabled" {
  description = "True when Cloud SQL is configured for the isolated private VPC network."
  value       = local.guardrails.cloud_sql_private_network_enabled
}

output "cloudsql_iam_auth_enabled" {
  description = "True when Cloud SQL IAM database authentication flag is configured."
  value       = local.guardrails.cloudsql_iam_auth_enabled
}

output "sql_instance_name" {
  description = "Cloud SQL instance name (private IP, Enterprise edition, single-zone lab)."
  value       = google_sql_database_instance.this.name
}

output "database_names" {
  description = "Service databases planned for the catalogue + order slice."
  value       = local.guardrails.database_names
}

output "storage_bucket_names" {
  description = "Private uniform-access buckets mapped to invoice documents and audit archive."
  value       = [google_storage_bucket.invoice_documents.name, google_storage_bucket.audit_archive.name]
}

output "storage_public_access_prevention" {
  description = "GCS public access prevention setting."
  value       = local.guardrails.storage_public_access_prevention
}

output "storage_uniform_bucket_level_access" {
  description = "True when uniform bucket-level access is enabled."
  value       = local.guardrails.storage_uniform_bucket_level_access
}

output "storage_versioning_enabled" {
  description = "True when GCS object versioning is enabled."
  value       = local.guardrails.storage_versioning_enabled
}

output "storage_blob_retention_days" {
  description = "Lifecycle deletion age for disposable GCS objects and noncurrent versions."
  value       = var.blob_retention_days
}

output "pubsub_topic_names" {
  description = "Pub/Sub topics covering queues, event fan-out and dead-letter routes."
  value = [
    google_pubsub_topic.orders_outbox.name,
    google_pubsub_topic.notifications_dispatch.name,
    google_pubsub_topic.ecommerce_events.name,
    google_pubsub_topic.orders_outbox_dlq.name,
    google_pubsub_topic.notifications_dispatch_dlq.name,
    google_pubsub_topic.ecommerce_events_dlq.name,
  ]
}

output "pubsub_subscription_names" {
  description = "Pub/Sub subscriptions covering worker queues and event fan-out consumers."
  value = [
    google_pubsub_subscription.orders_outbox_worker.name,
    google_pubsub_subscription.notifications_dispatch_worker.name,
    google_pubsub_subscription.catalog_projection.name,
    google_pubsub_subscription.order_audit.name,
  ]
}

output "pubsub_dead_letter_enabled" {
  description = "True when all Pub/Sub subscriptions configure a dead-letter policy."
  value       = local.guardrails.pubsub_dead_letter_enabled
}

output "pubsub_ack_deadline_seconds" {
  description = "Bounded acknowledgement deadline for Pub/Sub subscriptions."
  value       = local.guardrails.pubsub_ack_deadline_seconds
}

output "pubsub_max_delivery_attempts" {
  description = "Bounded maximum delivery attempts before dead-lettering."
  value       = local.guardrails.pubsub_max_delivery_attempts
}

output "service_account_count" {
  description = "Four service accounts plus one deployment service account."
  value       = local.guardrails.service_account_count
}

output "role_assignment_count" {
  description = "Scoped workload and deployment IAM bindings (excluding the WIF principal binding)."
  value       = local.guardrails.role_assignment_count
}

output "wif_binding_count" {
  description = "Workload Identity Federation principal binding count for the deployment identity."
  value       = local.guardrails.wif_binding_count
}

output "metric_alert_count" {
  description = "Number of candidate Cloud Monitoring alert policies."
  value       = local.guardrails.metric_alert_count
}

output "monthly_budget_usd" {
  description = "Hard monthly budget guardrail amount in USD."
  value       = var.monthly_budget_usd
}

output "common_labels" {
  description = "Required labels applied to label-supporting lab resources."
  value       = local.common_labels
}
````

### File 12 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/providers.tf` — NEW (file 12 of 27 for reference 54)

Pinned `google` provider configuration using approved project/region and ambient ADC or workload identity; no embedded credentials or key JSON.

````hcl
provider "google" {
  project = var.project_id
  region  = var.region
}
````

### File 13 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/terraform.tfvars.example` — NEW (file 13 of 27 for reference 54)

Safe example values for `gcp-dev` with synthetic data, allowlisted region, bounded SQL/budget/Pub/Sub settings and no credential/key fields; copied only to ignored `terraform.tfvars`.

````hcl
# Copy to terraform.tfvars (ignored by Git) and replace every example value
# with human-approved values for a disposable, budget-approved GCP lab.
environment            = "gcp-dev"
project_id             = "example-gcp-portability-lab"
project_number         = "000000000000"
billing_account_id     = "000000-000000-000000"
region                 = "us-central1"
name_suffix            = "t6k2m9"
owner                  = "course-platform"
project                = "ecommerce-platform"
cost_center            = "ecom-course"
data_class             = "synthetic"
expiry                 = "2026-12-31"
vpc_cidr               = "10.54.0.0/16"
sql_tier               = "db-f1-micro"
sql_database_version   = "POSTGRES_16"
sql_disk_size_gb       = 10
database_names         = ["catalog", "orders"]
sql_admin_iam_email    = "platform-admin@example.com"
github_repository      = "example-org/ecommerce-platform"
github_environment     = "gcp-dev"
alarm_email            = "platform-alerts@example.com"
monthly_budget_usd     = 25
blob_retention_days    = 30
ack_deadline_seconds   = 30
max_delivery_attempts  = 5
````

### File 14 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/tests/gcp_plan.tftest.hcl` — NEW (file 14 of 27 for reference 54)

Offline `mock_provider "google" {}` plan tests: default private/IAM/budget behavior, bounded override and eleven negative validation cases (13 runs).

````hcl
mock_provider "google" {}

variables {
  project_id          = "example-gcp-portability-lab"
  project_number      = "000000000000"
  billing_account_id  = "000000-000000-000000"
  region              = "us-central1"
  name_suffix         = "t6k2m9"
  expiry              = "2026-12-31"
  sql_admin_iam_email = "platform-admin@example.com"
  github_repository   = "example-org/ecommerce-platform"
  github_environment  = "gcp-dev"
  alarm_email         = "platform-alerts@example.com"
}

run "default_plan_is_private_iam_only_and_budget_guarded" {
  command = plan

  assert {
    condition     = output.environment == "gcp-dev" && output.region == "us-central1"
    error_message = "Default plan must use the allowlisted gcp-dev environment and approved region."
  }
  assert {
    condition     = output.vpc_cidr == "10.54.0.0/16" && output.vpc_name == "vpc-gcp-gcp-dev-t6k2m9"
    error_message = "GCP lab VPC must use the isolated 10.54.0.0/16 address space and isolated prefix."
  }
  assert {
    condition = (
      output.subnet_prefixes["private_services"] == "10.54.0.0/24" &&
      output.subnet_prefixes["services"] == "10.54.1.0/24"
    )
    error_message = "Private service access range and services subnet must be carved from the isolated VPC."
  }
  assert {
    condition     = output.private_networking_only == true
    error_message = "Cloud SQL must be private-only with no public IPv4 address."
  }
  assert {
    condition     = output.cloud_sql_public_ip_enabled == false && output.cloud_sql_private_network_enabled == true
    error_message = "Cloud SQL must disable public IPv4 and use the isolated VPC network."
  }
  assert {
    condition     = output.cloudsql_iam_auth_enabled == true
    error_message = "Cloud SQL IAM database authentication flag must be enabled."
  }
  assert {
    condition     = output.database_names == ["catalog", "orders"]
    error_message = "Default plan must create catalog and orders databases for the portability slice."
  }
  assert {
    condition     = output.sql_instance_name == "sql-gcp-gcp-dev-t6k2m9"
    error_message = "Cloud SQL instance name must use the isolated gcp-dev prefix."
  }
  assert {
    condition = (
      output.storage_public_access_prevention == "enforced" &&
      output.storage_uniform_bucket_level_access == true &&
      output.storage_versioning_enabled == true
    )
    error_message = "GCS buckets must enforce public access prevention, uniform access and versioning."
  }
  assert {
    condition     = output.storage_bucket_names == ["gcp-gcp-dev-t6k2m9-invoice-documents", "gcp-gcp-dev-t6k2m9-audit-archive"]
    error_message = "GCS bucket names must map to invoice documents and audit archive using the isolated prefix."
  }
  assert {
    condition = (
      output.pubsub_topic_names == [
        "orders-outbox",
        "notifications-dispatch",
        "ecommerce-events",
        "orders-outbox-dlq",
        "notifications-dispatch-dlq",
        "ecommerce-events-dlq",
      ] &&
      output.pubsub_subscription_names == [
        "orders-outbox-worker",
        "notifications-dispatch-worker",
        "catalog-projection",
        "order-audit",
      ]
    )
    error_message = "Pub/Sub topics and subscriptions must match the portability contract."
  }
  assert {
    condition = (
      output.pubsub_dead_letter_enabled == true &&
      output.pubsub_ack_deadline_seconds == 30 &&
      output.pubsub_max_delivery_attempts == 5
    )
    error_message = "Pub/Sub subscriptions must use bounded ack deadlines and dead-letter policies."
  }
  assert {
    condition     = output.service_account_count == 5 && output.role_assignment_count == 15 && output.wif_binding_count == 1
    error_message = "Four service accounts plus one deployment identity and scoped workload/deployment IAM bindings are required."
  }
  assert {
    condition     = output.metric_alert_count == 3 && output.monthly_budget_usd == 25
    error_message = "Three candidate metric alerts and a bounded monthly budget must be planned."
  }
  assert {
    condition = (
      output.common_labels["env"] == "gcp-dev" &&
      output.common_labels["iac-owner"] == "terraform-gcp" &&
      output.common_labels["data-class"] == "synthetic" &&
      output.common_labels["cost-center"] == "ecom-course"
    )
    error_message = "All label-supporting lab resources must carry the required isolation and cost labels."
  }
}

run "approved_sizing_override_stays_bounded" {
  command = plan
  variables {
    region                = "europe-west1"
    sql_tier              = "db-g1-small"
    sql_database_version  = "POSTGRES_17"
    sql_disk_size_gb      = 20
    database_names        = ["catalog", "orders", "inventory", "billing"]
    blob_retention_days   = 60
    ack_deadline_seconds  = 60
    max_delivery_attempts = 10
    monthly_budget_usd    = 50
  }

  assert {
    condition = (
      output.region == "europe-west1" &&
      output.database_names == ["catalog", "orders", "inventory", "billing"] &&
      output.pubsub_ack_deadline_seconds == 60 &&
      output.pubsub_max_delivery_attempts == 10
    )
    error_message = "Allowlisted overrides within documented bounds must plan cleanly."
  }
  assert {
    condition     = output.monthly_budget_usd == 50 && output.private_networking_only == true
    error_message = "Overrides must preserve the hard budget and private network guardrails."
  }
}

run "reject_non_gcp_dev_environment" {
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

run "reject_unapproved_region" {
  command = plan
  variables {
    region = "moon-base-1"
  }
  expect_failures = [var.region]
}

run "reject_budget_above_hard_cap" {
  command = plan
  variables {
    monthly_budget_usd = 1000
  }
  expect_failures = [var.monthly_budget_usd]
}

run "reject_unapproved_sql_tier" {
  command = plan
  variables {
    sql_tier = "db-custom-64-262144"
  }
  expect_failures = [var.sql_tier]
}

run "reject_overlapping_or_public_vpc_cidr" {
  command = plan
  variables {
    vpc_cidr = "10.53.0.0/16"
  }
  expect_failures = [var.vpc_cidr]
}

run "reject_duplicate_or_invalid_database_names" {
  command = plan
  variables {
    database_names = ["catalog", "catalog"]
  }
  expect_failures = [var.database_names]
}

run "reject_broad_github_repository" {
  command = plan
  variables {
    github_repository = "https://github.com/example-org/ecommerce-platform"
  }
  expect_failures = [var.github_repository]
}

run "reject_invalid_expiry_format" {
  command = plan
  variables {
    expiry = "persistent"
  }
  expect_failures = [var.expiry]
}

run "reject_malformed_admin_email" {
  command = plan
  variables {
    sql_admin_iam_email = "not-an-email"
  }
  expect_failures = [var.sql_admin_iam_email]
}

run "reject_malformed_billing_account" {
  command = plan
  variables {
    billing_account_id = "not-a-billing-account"
  }
  expect_failures = [var.billing_account_id]
}
````

### File 15 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/variables.tf` — NEW (file 15 of 27 for reference 54)

Validated inputs for environment, project ID/number, billing account, region allowlist, naming, labels, synthetic data, expiry, VPC, SQL sizing/version/databases/admin, GitHub repository/environment, email, budget, GCS retention and Pub/Sub bounds.

````hcl
variable "environment" {
  description = "Explicit disposable lab environment allowlist; only gcp-dev is accepted."
  type        = string
  default     = "gcp-dev"

  validation {
    condition     = var.environment == "gcp-dev"
    error_message = "Only the explicit disposable environment gcp-dev is allowed."
  }
}

variable "project_id" {
  description = "Human-approved Google Cloud project ID for the disposable lab."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "project_id must be a valid 6-30 character lowercase GCP project ID."
  }
}

variable "project_number" {
  description = "Numeric project number used in workload identity federation principal sets."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{6,20}$", var.project_number))
    error_message = "project_number must be a numeric GCP project number."
  }
}

variable "billing_account_id" {
  description = "Human-approved billing account ID used only for the monthly budget resource."
  type        = string

  validation {
    condition     = can(regex("^[0-9A-Fa-f]{6}-[0-9A-Fa-f]{6}-[0-9A-Fa-f]{6}$", var.billing_account_id))
    error_message = "billing_account_id must match the GCP billing account format XXXXXX-XXXXXX-XXXXXX."
  }
}

variable "region" {
  description = "Approved GCP region allowlist for the disposable portability slice."
  type        = string
  default     = "us-central1"

  validation {
    condition     = contains(["us-central1", "us-east1", "us-west1", "europe-west1", "europe-west4"], var.region)
    error_message = "region must be one of the approved lab regions."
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
  description = "Human owner label for the disposable lab."
  type        = string
  default     = "course-platform"

  validation {
    condition     = length(trimspace(var.owner)) >= 3
    error_message = "owner must identify a responsible owner."
  }
}

variable "project" {
  description = "Project label prefix."
  type        = string
  default     = "ecommerce-platform"

  validation {
    condition     = length(trimspace(var.project)) >= 3
    error_message = "project must contain at least 3 characters."
  }
}

variable "cost_center" {
  description = "Cost-center label used by the course budget guard."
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
  description = "Human-approved teardown date in YYYY-MM-DD format; approval must enforce a future date."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", var.expiry))
    error_message = "expiry must be a YYYY-MM-DD date approved for teardown."
  }
}

variable "vpc_cidr" {
  description = "Private /16 address space isolated from AWS 10.20.0.0/16, CDK 10.52.0.0/16 and Azure 10.53.0.0/16."
  type        = string
  default     = "10.54.0.0/16"

  validation {
    condition = (
      can(regex("^10\\.[0-9]{1,3}\\.[0-9]{1,3}\\.0/16$", var.vpc_cidr)) &&
      !contains(["10.20.0.0/16", "10.52.0.0/16", "10.53.0.0/16"], var.vpc_cidr)
    )
    error_message = "vpc_cidr must be a private 10.x /16 network distinct from the AWS, CDK and Azure tracks."
  }
}

variable "sql_tier" {
  description = "Cost-guarded Cloud SQL shared-core lab tier."
  type        = string
  default     = "db-f1-micro"

  validation {
    condition     = contains(["db-f1-micro", "db-g1-small"], var.sql_tier)
    error_message = "sql_tier must be an approved shared-core lab tier."
  }
}

variable "sql_database_version" {
  description = "Supported PostgreSQL major version for Cloud SQL."
  type        = string
  default     = "POSTGRES_16"

  validation {
    condition     = contains(["POSTGRES_15", "POSTGRES_16", "POSTGRES_17"], var.sql_database_version)
    error_message = "sql_database_version must be POSTGRES_15, POSTGRES_16 or POSTGRES_17."
  }
}

variable "sql_disk_size_gb" {
  description = "Cost-guarded Cloud SQL disk size in GB."
  type        = number
  default     = 10

  validation {
    condition     = var.sql_disk_size_gb >= 10 && var.sql_disk_size_gb <= 128
    error_message = "sql_disk_size_gb must be between 10 and 128 GB for the lab."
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

variable "sql_admin_iam_email" {
  description = "Human-approved Google Workspace/Cloud Identity principal email for Cloud SQL IAM admin user."
  type        = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.sql_admin_iam_email))
    error_message = "sql_admin_iam_email must be a valid principal email address."
  }
}

variable "github_repository" {
  description = "Restricted GitHub repository owner/name allowed to federate into GCP workload identity."
  type        = string

  validation {
    condition     = can(regex("^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", var.github_repository))
    error_message = "github_repository must be owner/repository without scheme or extra path."
  }
}

variable "github_environment" {
  description = "Restricted GitHub Actions environment allowed by the OIDC attribute condition."
  type        = string
  default     = "gcp-dev"

  validation {
    condition     = can(regex("^[A-Za-z0-9._-]+$", var.github_environment))
    error_message = "github_environment must contain only letters, digits, dot, underscore or hyphen."
  }
}

variable "alarm_email" {
  description = "Human-approved email receiver for Cloud Monitoring alerts and budget notifications."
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

variable "blob_retention_days" {
  description = "Lifecycle deletion age for disposable GCS objects/versions."
  type        = number
  default     = 30

  validation {
    condition     = var.blob_retention_days >= 7 && var.blob_retention_days <= 90
    error_message = "blob_retention_days must be between 7 and 90."
  }
}

variable "ack_deadline_seconds" {
  description = "Bounded Pub/Sub subscription acknowledgement deadline in seconds."
  type        = number
  default     = 30

  validation {
    condition     = var.ack_deadline_seconds >= 10 && var.ack_deadline_seconds <= 600
    error_message = "ack_deadline_seconds must be between 10 and 600."
  }
}

variable "max_delivery_attempts" {
  description = "Bounded Pub/Sub dead-letter maximum delivery attempts."
  type        = number
  default     = 5

  validation {
    condition     = var.max_delivery_attempts >= 5 && var.max_delivery_attempts <= 10
    error_message = "max_delivery_attempts must be between 5 and 10."
  }
}
````

### File 16 — `05_INFRASTRUCTURE/terraform/environments/gcp-dev/versions.tf` — NEW (file 16 of 27 for reference 54)

Terraform version constraint and exact `hashicorp/google = 8.2.0` provider requirement.

````hcl
terraform {
  required_version = ">= 1.10.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "= 8.2.0"
    }
  }
}
````

### File 17 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/.gitignore` — NEW (file 17 of 27 for reference 54)

Ignores local Python bytecode caches for the portability package.

````text
# Python bytecode caches stay local.
__pycache__/
*.pyc
*.pyo
````

### File 18 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/README.md` — NEW (file 18 of 27 for reference 54)

Adapter package guide: candidate mapping, non-equivalences, contracts/tests, offline runner and cloud-only NOT EXECUTED procedure.

````markdown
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
````

### File 19 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/fixtures/gcp_portability_contract.json` — NEW (file 19 of 27 for reference 54)

Machine-readable capability/non-equivalence/state-isolation fixture with honest status flags and six `NOT EXECUTED` cloud-only procedures.

````json
{
  "schema_version": 1,
  "reference": "54",
  "provider": "gcp",
  "environment": "gcp-dev",
  "status": {
    "local_offline_validation": "IMPLEMENTED_AND_EXECUTED",
    "cloud_actions": "NOT EXECUTED",
    "cloud_verified": false,
    "feature_parity_claimed": false,
    "cross_cloud_equivalence_claimed": false,
    "zero_cost_claimed": false
  },
  "terraform": {
    "root": "05_INFRASTRUCTURE/terraform/environments/gcp-dev",
    "provider_source": "hashicorp/google",
    "provider_version": "8.2.0",
    "backend_type": "gcs",
    "state_key": "env/gcp-dev/terraform.tfstate",
    "isolated_from_state_keys": [
      "env/aws-dev/terraform.tfstate",
      "env/azure-dev/terraform.tfstate",
      "bootstrap/terraform.tfstate"
    ],
    "vpc_cidr": "10.54.0.0/16",
    "isolated_from_cidrs": [
      "10.20.0.0/16",
      "10.52.0.0/16",
      "10.53.0.0/16"
    ]
  },
  "capabilities": {
    "storage": {
      "aws_reference": "Amazon S3 (primary S3 document/archive buckets)",
      "azure_reference": "Azure Blob Storage candidate (reference 53)",
      "gcp_candidate": "Cloud Storage (uniform bucket-level access, public access prevention, versioning, private service access)",
      "terraform_resources": [
        "google_storage_bucket.invoice_documents",
        "google_storage_bucket.audit_archive",
        "google_storage_bucket_iam_member.invoices_object_admin",
        "google_storage_bucket_iam_member.audit_object_admin",
        "google_project_service.required"
      ],
      "adapter": "GcsObjectStorageAdapter",
      "contract": [
        "Buckets enforce public access prevention and uniform bucket-level access with versioning and lifecycle expiry.",
        "OAuth bearer tokens only; no service-account key JSON, HMAC key or signed URL implementation is bundled.",
        "Deterministic SHA-256 metadata is verified on read-back; generations and versions expire by lifecycle/soft-delete policy.",
        "Only bounded relative keys with no dot, parent, backslash, NUL or empty path segments are accepted."
      ],
      "non_equivalences": [
        "S3 bucket policies, Object Lock, presigned URL semantics, event notifications and storage classes differ from GCS IAM conditions, bucket lock/retention, signed URLs, Pub/Sub notifications and storage classes.",
        "GCS soft delete, versioning and lifecycle behavior differ from S3 versioning/lifecycle; lifecycle deletion is not instant billing cleanup.",
        "GCS XML-style upload/delete headers and status codes are candidate wire-contract details until verified against an approved GCP project.",
        "Private service access and VPC firewall rules are not identical to S3 gateway endpoints or bucket policies, and no public bucket path is allowed."
      ]
    },
    "messaging": {
      "aws_reference": "Amazon SQS + SNS for opt-in comparison; Confluent/Kafka remains the primary streaming contract",
      "azure_reference": "Azure Service Bus candidate (reference 53)",
      "gcp_candidate": "Pub/Sub topics, subscriptions, DLQ topics and ack-deadline leasing",
      "terraform_resources": [
        "google_pubsub_topic.orders_outbox",
        "google_pubsub_topic.notifications_dispatch",
        "google_pubsub_topic.ecommerce_events",
        "google_pubsub_topic.orders_outbox_dlq",
        "google_pubsub_topic.notifications_dispatch_dlq",
        "google_pubsub_topic.ecommerce_events_dlq",
        "google_pubsub_subscription.orders_outbox_worker",
        "google_pubsub_subscription.notifications_dispatch_worker",
        "google_pubsub_subscription.catalog_projection",
        "google_pubsub_subscription.order_audit"
      ],
      "adapter": "GcpPubSubAdapter",
      "contract": [
        "Topics and subscriptions are allowlisted; bodies are bounded to 256 KiB by the local adapter.",
        "Pull delivery uses a bounded ack deadline and explicit ack, modack or dead-letter settlement.",
        "OAuth bearer tokens are required; no static service-account key or public push endpoint is configured.",
        "Dead-letter policies and delivery attempts are bounded; no exactly-once delivery is claimed."
      ],
      "non_equivalences": [
        "SQS visibility timeout is not a Pub/Sub ack deadline, and SQS long polling is not Pub/Sub pull streaming.",
        "Pub/Sub subscriptions/filters and dead-letter topics are not identical to SNS filter policies, EventBridge rules or Service Bus subscriptions; no EventBridge archive/replay route is implemented.",
        "Pub/Sub is pull/streaming oriented and does not expose an SQS-style per-message visibility change; ack deadline extension and modack semantics require separate verification.",
        "Ack settlement is not Kafka offset commit, log compaction or exactly-once semantics; no cross-cloud or cross-service exactly-once delivery is claimed.",
        "Pub/Sub retention, dead-letter routing, ordering keys and billing dimensions differ from SQS/SNS and Kafka."
      ]
    },
    "identity": {
      "aws_reference": "AWS IAM roles + GitHub OIDC federation; Amazon Cognito only where selected",
      "azure_reference": "Microsoft Entra ID managed identity + GitHub OIDC (reference 53)",
      "gcp_candidate": "Cloud IAM service accounts + Workload Identity Federation with GitHub OIDC and metadata-server tokens",
      "terraform_resources": [
        "google_service_account.service",
        "google_service_account.deployment",
        "google_iam_workload_identity_pool.github",
        "google_iam_workload_identity_pool_provider.github",
        "google_service_account_iam_member.github_wif_user",
        "google_project_iam_member.service_metric_writer",
        "google_project_iam_member.service_log_writer",
        "google_project_iam_member.service_cloudsql_client",
        "google_project_iam_member.deployment_viewer",
        "google_pubsub_topic_iam_member.orders_publisher",
        "google_pubsub_subscription_iam_member.audit_subscriber",
        "google_storage_bucket_iam_member.invoices_object_admin",
        "google_storage_bucket_iam_member.audit_object_admin"
      ],
      "adapter": "GcpMetadataTokenProvider",
      "contract": [
        "No service-account key JSON or client secret is stored in Git, variables, outputs or tfvars.",
        "Runtime identities use the GCP metadata server endpoint at metadata.google.internal with Metadata-Flavor: Google.",
        "Tokens are cached per allowlisted OAuth scope until a five-minute refresh skew and token text is excluded from repr output.",
        "Deployment uses GitHub OIDC workload identity federation restricted by repository and environment attribute condition."
      ],
      "non_equivalences": [
        "AWS IAM trust policies/role sessions are not GCP service accounts, Workload Identity Federation attribute mappings or metadata-server tokens.",
        "Cloud IAM role bindings are not IAM policy JSON statements; built-in role names and principalSet semantics must be verified in an approved GCP project before apply.",
        "The Cloud SQL IAM admin user is separate from workload service accounts and does not grant application database access by itself.",
        "Cognito user-pool flows, Keycloak realm/client scopes and BFF cookie sessions are not replaced by this slice; application OAuth/OIDC contracts remain unchanged."
      ]
    },
    "observability": {
      "aws_reference": "CloudWatch Logs/Metrics/Alarms + X-Ray + OTel Collector",
      "azure_reference": "Azure Monitor + Log Analytics + Application Insights (reference 53)",
      "gcp_candidate": "Cloud Monitoring + Cloud Logging + OTel export candidate with email alerts and billing budget",
      "terraform_resources": [
        "google_monitoring_notification_channel.email",
        "google_monitoring_alert_policy.cloudsql_cpu_high",
        "google_monitoring_alert_policy.pubsub_dead_letter_messages",
        "google_monitoring_alert_policy.storage_request_errors",
        "google_billing_budget.monthly",
        "google_project_iam_member.service_log_writer",
        "google_project_iam_member.service_metric_writer"
      ],
      "adapter": "CloudMonitoringObservabilityAdapter",
      "contract": [
        "Portable telemetry events are logs, metrics or traces with bounded names and W3C trace/span identifiers.",
        "Attributes are capped at 32 entries and 512 characters per value; sensitive keys and bearer/email/JWT patterns are redacted.",
        "The adapter forwards sanitized envelopes to an injected sink and never embeds a credential or service-account key.",
        "Alert policies and a monthly billing budget with 50/80/100 percent thresholds are bounded in Terraform."
      ],
      "non_equivalences": [
        "CloudWatch Logs Insights query language is not Cloud Logging query language or Cloud Monitoring MQL/PromQL; metric namespaces, labels, alert policies and notification channels differ.",
        "X-Ray segments/subsegments/service map behavior is not identical to Cloud Trace spans or Cloud Monitoring uptime/alerting.",
        "Cloud Monitoring public API ingestion/query is not Azure Monitor Private Link or an AWS X-Ray daemon sidecar; OTel Collector/export configuration remains cloud-only.",
        "Managed Prometheus/Grafana, Tempo and ELK from earlier local labs are not replaced by Cloud Monitoring/Logging; no dashboard schema or alert-rule compatibility is claimed.",
        "Metric names, label filters and budget notification behavior are candidate mappings until verified in an approved GCP project."
      ]
    },
    "relational": {
      "aws_reference": "Amazon RDS/Aurora PostgreSQL",
      "azure_reference": "Azure Database for PostgreSQL Flexible Server (reference 53)",
      "gcp_candidate": "Cloud SQL for PostgreSQL with private IP, private service access and IAM database authentication",
      "terraform_resources": [
        "google_sql_database_instance.this",
        "google_sql_user.sql_admin",
        "google_sql_database.service",
        "google_compute_global_address.private_services",
        "google_service_networking_connection.private_vpc_connection",
        "google_compute_network.this",
        "google_compute_subnetwork.services"
      ],
      "adapter": "SQL/JDBC contract unchanged; no GCP-specific SQL driver adapter is added",
      "contract": [
        "Cloud SQL for PostgreSQL 15/16/17 on a shared-core Enterprise lab tier, 10-128 GB, single-zone, no public IPv4.",
        "Private service access is reserved from the isolated VPC range; IAM database authentication flag is enabled and no static DB password is configured.",
        "catalog and orders databases are mapped from the existing PostgreSQL schema shape; Flyway migrations remain application-owned.",
        "Seven backups are retained; PITR and geo/HA redundancy are disabled for the disposable lab and must be verified before any production claim."
      ],
      "non_equivalences": [
        "RDS parameter groups, Aurora storage/failover topology, IAM database auth and Performance Insights are not equivalent to Cloud SQL flags, Cloud SQL Enterprise single-zone topology, IAM database authentication and Query Insights.",
        "Cloud SQL connection limits, extensions, connector enforcement, SSL modes, backup/restore and maintenance behavior require separate verification before any shared SQL compatibility claim.",
        "No cross-cloud database replication or live data migration is implemented; this slice is synthetic and disposable.",
        "Schema compatibility is not proof of engine-version, extension or query-plan parity."
      ]
    }
  },
  "cloud_only_procedures": [
    {
      "id": "approval-gate",
      "status": "NOT EXECUTED",
      "description": "Record explicit human approval for GCP project ID/number, billing account, region, budget, workload identity, expiry, teardown owner and state bucket before any GCP authentication."
    },
    {
      "id": "terraform-backend-bootstrap",
      "status": "NOT EXECUTED",
      "description": "Create or verify the separate GCS state bucket, permissions, versioning/locking controls and env/gcp-dev/terraform.tfstate prefix using approved Workload Identity/ADC access."
    },
    {
      "id": "terraform-init-plan",
      "status": "NOT EXECUTED",
      "description": "Initialize the GCS backend and run a reviewed plan with approved tfvars; no apply until the plan and cost estimate are approved."
    },
    {
      "id": "terraform-apply",
      "status": "NOT EXECUTED",
      "description": "Apply the reviewed plan to create the disposable GCP portability slice with synthetic data only."
    },
    {
      "id": "runtime-contract-smoke",
      "status": "NOT EXECUTED",
      "description": "Run metadata-server token acquisition, GCS round-trip, Pub/Sub pull/ack and Cloud Monitoring/OTel export checks from an approved private GCP workload; synthetic data only."
    },
    {
      "id": "teardown-residual",
      "status": "NOT EXECUTED",
      "description": "Produce an exact destroy plan, require typed confirmation, preserve the state bucket/evidence, and run an independent residual check including GCS versions/soft delete, Cloud SQL backups and billing lag."
    }
  ]
}
````

### File 20 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/run-local-validation.sh` — NEW (file 20 of 27 for reference 54)

Eight-stage offline runner: syntax/fmt, scan, Python tests, Terraform init(-backend=false)/validate/mock-test, existing structure/secret gates, fixture/port checks, fail-closed transport proof and reference doc/map validation.

````bash
#!/usr/bin/env bash
# Offline, no-cloud local validation for the reference 54 GCP portability slice.
# Uses local Python/stdlib contract tests and Terraform 1.17.2 with
# -backend=false + mock_provider "google" {} only. It never configures GCP
# credentials, initializes a remote backend or runs plan/apply/destroy.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
TF_ROOT="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform/environments/gcp-dev"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/gcppt-validation.XXXXXX")"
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

echo "[2/8] Scanning package and GCP Terraform root for secrets, markers, suppressions and residue..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline adapter contract and static guardrail tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Running offline Terraform init(-backend=false), validate and mock-provider tests..."
TMP_TF_DATA="$TMP_ROOT/tfdata"
mkdir -p "$TMP_TF_DATA"
if [[ -n "${GCP_PROVIDER_DATA_DIR:-}" && -d "${GCP_PROVIDER_DATA_DIR}" ]]; then
  cp -R "${GCP_PROVIDER_DATA_DIR}/." "$TMP_TF_DATA/"
  echo "Using pre-populated provider data directory from GCP_PROVIDER_DATA_DIR."
else
  echo "No GCP_PROVIDER_DATA_DIR supplied; Terraform may fetch pinned provider hashicorp/google 8.2.0 into temp data dir (no GCP API call)."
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
from gcp_portability.contracts import (
    MessageBusPort,
    ObjectStoragePort,
    TelemetryPort,
    TokenProvider,
)
from gcp_portability.gcp_adapters import (
    CloudMonitoringObservabilityAdapter,
    GcpMetadataTokenProvider,
    GcpPubSubAdapter,
    GcsObjectStorageAdapter,
    PubSubConfig,
)
from gcp_portability.guardrails import CloudExecutionBlocked

assert ObjectStoragePort.__name__ == "ObjectStoragePort"
assert MessageBusPort.__name__ == "MessageBusPort"
assert TelemetryPort.__name__ == "TelemetryPort"
assert TokenProvider.__name__ == "TokenProvider"
fixture = json.loads((package / "fixtures" / "gcp_portability_contract.json").read_text(encoding="utf-8"))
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

echo "[7/8] Proving default GCP transports fail closed with no injected local transport..."
python3 - "$PACKAGE_DIR" <<'PY'
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

package = Path(sys.argv[1])
sys.path.insert(0, str(package / "src"))
from gcp_portability.contracts import AccessToken, CloudExecutionBlocked, IdentityDescriptor
from gcp_portability.gcp_adapters import (
    GcpMetadataTokenProvider,
    GcpPubSubAdapter,
    GcsObjectStorageAdapter,
    PubSubConfig,
)
from gcp_portability.guardrails import STORAGE_RESOURCE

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
            provider="gcp-iam",
            credential_kind="metadata_server_service_account",
        )

checks = []

def expect_blocked(label, call):
    try:
        call()
    except CloudExecutionBlocked:
        checks.append(label)
        return
    raise SystemExit(f"{label} did not fail closed")

metadata_provider = GcpMetadataTokenProvider(clock=lambda: now)
expect_blocked("metadata-server default transport", lambda: metadata_provider.get_token(STORAGE_RESOURCE))
gcs = GcsObjectStorageAdapter(
    bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
    token_provider=LocalOnlyTokenProvider(),
    clock=lambda: now,
)
expect_blocked("gcs default HTTP transport", lambda: gcs.put_object("invoices/probe.txt", b"synthetic"))
pubsub = GcpPubSubAdapter(
    PubSubConfig(
        project_id="example-gcp-portability-lab",
        allowed_topics=frozenset({"orders-outbox"}),
        allowed_subscriptions=frozenset({"orders-outbox-worker"}),
    ),
    token_provider=LocalOnlyTokenProvider(),
    clock=lambda: now,
)
expect_blocked("pubsub default broker transport", lambda: pubsub.send("orders-outbox", b"synthetic"))
print(f"Fail-closed guard checks passed: {', '.join(checks)}; no GCP API call was made.")
PY

echo "[8/8] Validating reference 54 exact file sections, diagrams, residue and service map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_54.py"

echo "LOCAL VALIDATION PASSED: Python syntax, scanner, contract/unit tests, Terraform fmt/init(-backend=false)/validate/mock-test, structure/secret gates, fixture honesty, fail-closed transports and reference 54 documentation/map validation succeeded with NO GCP/AWS/Azure cloud calls."
````

### File 21 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/scan_project.py` — NEW (file 21 of 27 for reference 54)

Offline scanner for hardcoded GCP/AWS/GitHub/Vault secret patterns, state/plan/secret files, task markers and lint/type suppressions in the package and GCP Terraform root.

````python
#!/usr/bin/env python3
"""Offline secret/marker/suppression/state scan for the GCP portability slice.

This is a teaching guardrail rather than a full secret scanner. It scans the
GCP adapter package and the GCP Terraform root by default, skips binary and
cache directories, and never calls GCP or Terraform.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_ROOTS = [
    PROJECT_ROOT,
    WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform" / "environments" / "gcp-dev",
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
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("GCP OAuth access token", re.compile(r"\b" + "ya" + r"29\.[0-9A-Za-z_-]{20,}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(r"(?i)\b(password|passwd|secret|client_secret|private_key)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
]
FORBIDDEN_NAMES = {"terraform.tfvars", "backend.hcl", "crash.log", "gcp-credentials.json", "application_default_credentials.json"}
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
        print(f"GCP SLICE SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"GCP SLICE SCAN PASSED: scanned {scanned} text files; no hardcoded secrets, "
        "state/plan/secret files, task markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 22 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/verify_reference_54.py` — NEW (file 22 of 27 for reference 54)

Offline validator for exact doc file sections, required headings/disclosures, 10 numbered Mermaid diagrams, Terraform guardrails/isolation, fixture honesty, cache/state hygiene and service-map row/pointer invariants.

````python
#!/usr/bin/env python3
"""Offline validator for reference 54 documentation and portability slice.

Checks exact full-file sections, required headings/disclosures, 10 numbered
high-contrast Mermaid diagrams, fixture honesty, Terraform isolation/security
guardrails, clean state/cache hygiene, and service-map row/pointer invariants.
It never calls GCP, AWS, Azure, Terraform cloud operations or the network.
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
    "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
FIXTURE_PATH = PACKAGE_ROOT / "fixtures" / "gcp_portability_contract.json"
TF_RELATIVE = Path("05_INFRASTRUCTURE/terraform/environments/gcp-dev")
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
    f"{TF_RELATIVE}/tests/gcp_plan.tftest.hcl",
    f"{TF_RELATIVE}/variables.tf",
    f"{TF_RELATIVE}/versions.tf",
]
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/gcp-portability"
PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/fixtures/gcp_portability_contract.json",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_54.py",
    f"{PACKAGE_RELATIVE}/src/gcp_portability/__init__.py",
    f"{PACKAGE_RELATIVE}/src/gcp_portability/contracts.py",
    f"{PACKAGE_RELATIVE}/src/gcp_portability/gcp_adapters.py",
    f"{PACKAGE_RELATIVE}/src/gcp_portability/guardrails.py",
    f"{PACKAGE_RELATIVE}/tests/test_gcp_portability.py",
]
EXPECTED_FILES = TERRAFORM_FILES + PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 54 — Multi-Cloud GCP Portability Slice: Provider-Native Terraform, Adapters, Contract Tests and Full Reference",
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
    "gcp-dev",
    "env/gcp-dev/terraform.tfstate",
    "env/aws-dev/terraform.tfstate",
    "env/azure-dev/terraform.tfstate",
    "hashicorp/google",
    "8.2.0",
    "10.54.0.0/16",
    "10.20.0.0/16",
    "10.52.0.0/16",
    "10.53.0.0/16",
    "Cloud SQL for PostgreSQL",
    "Cloud Storage",
    "Pub/Sub",
    "Cloud IAM",
    "Workload Identity Federation",
    "Cloud Monitoring",
    "Cloud Logging",
    "OIDC",
    "metadata.google.internal",
    "Metadata-Flavor: Google",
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
    "reference 53",
    "reference 55",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 54 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 54\.(\d+) — ", doc, re.M)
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

    errors.extend(table_width_errors(doc, "doc 54"))
    return errors, len(sections), len(mermaid_blocks)


def validate_terraform_root() -> list[str]:
    errors: list[str] = []
    if not TF_ROOT.is_dir():
        return [f"GCP Terraform root missing: {TF_ROOT}"]
    expected = {Path(relative).relative_to(TF_RELATIVE).as_posix() for relative in TERRAFORM_FILES}
    actual: set[str] = set()
    for path in TF_ROOT.rglob("*"):
        relative_parts = path.relative_to(TF_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache"} for part in relative_parts):
            errors.append(f"cache residue in GCP Terraform root: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if ".terraform" in relative_parts:
            errors.append(f".terraform residue in GCP Terraform root: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(TF_ROOT).as_posix()
        actual.add(relative)
        if path.name in {"terraform.tfvars", "backend.hcl", "crash.log", "gcp-credentials.json", "application_default_credentials.json"}:
            errors.append(f"forbidden local state/secret file in GCP root: {relative}")
        if path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
            errors.append(f"forbidden state/plan file in GCP root: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing GCP Terraform files: {missing}")
    if extra:
        errors.append(f"unexpected files in GCP Terraform root: {extra}")

    def text(name: str) -> str:
        path = TF_ROOT / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    versions = text("versions.tf")
    for token in (
        'required_version = ">= 1.10.0"',
        'source  = "hashicorp/google"',
        'version = "= 8.2.0"',
    ):
        if token not in versions:
            errors.append(f"versions.tf missing: {token}")
    lock = text(".terraform.lock.hcl")
    for token in ("registry.terraform.io/hashicorp/google", 'version     = "8.2.0"', "h1:"):
        if token not in lock:
            errors.append(f".terraform.lock.hcl missing: {token}")
    if lock.count("zh:") < 8:
        errors.append(".terraform.lock.hcl must pin provider platform checksum entries")

    providers = text("providers.tf")
    for token in ("project = var.project_id", "region  = var.region"):
        if token not in providers:
            errors.append(f"providers.tf missing configuration: {token}")
    for forbidden in ("credentials", "private_key", "access_token"):
        if forbidden in providers:
            errors.append(f"providers.tf must not embed credential field: {forbidden}")

    backend = text("backend.tf")
    for token in (
        'backend "gcs"',
        'prefix = "env/gcp-dev/terraform.tfstate"',
    ):
        if token not in backend:
            errors.append(f"backend.tf missing isolation setting: {token}")
    for forbidden in ("env/aws-dev/terraform.tfstate", "env/azure-dev/terraform.tfstate", 'backend "azurerm"', 'backend "s3"'):
        if forbidden in backend:
            errors.append(f"backend.tf must not share other cloud state: {forbidden}")
    backend_example = text("backend.hcl.example")
    for token in ("bucket", "prefix", "env/gcp-dev/terraform.tfstate"):
        if token not in backend_example:
            errors.append(f"backend.hcl.example missing: {token}")

    variables = text("variables.tf")
    for token in (
        'var.environment == "gcp-dev"',
        'var.data_class == "synthetic"',
        'contains(["us-central1", "us-east1", "us-west1", "europe-west1", "europe-west4"], var.region)',
        "var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 100",
        "var.sql_disk_size_gb >= 10 && var.sql_disk_size_gb <= 128",
        "length(distinct(var.database_names)) == length(var.database_names)",
        'contains(["db-f1-micro", "db-g1-small"], var.sql_tier)',
        '!contains(["10.20.0.0/16", "10.52.0.0/16", "10.53.0.0/16"], var.vpc_cidr)',
        'contains(["POSTGRES_15", "POSTGRES_16", "POSTGRES_17"], var.sql_database_version)',
    ):
        if token not in variables:
            errors.append(f"variables.tf missing validation guardrail: {token}")

    locals_text = text("locals.tf")
    for label in ("env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center", "track"):
        if not re.search(rf"^\s*{re.escape(label)}\s*=", locals_text, re.M):
            errors.append(f"locals.tf missing required common label: {label}")
    for token in (
        'iac-owner   = "terraform-gcp"',
        'storage_public_access_prevention    = "enforced"',
        "storage_uniform_bucket_level_access = true",
        "storage_versioning_enabled          = true",
        "cloud_sql_public_ip_enabled         = false",
        "cloud_sql_private_network_enabled   = true",
        "cloudsql_iam_auth_enabled           = true",
        "pubsub_dead_letter_enabled          = true",
    ):
        if token not in locals_text:
            errors.append(f"locals.tf missing guardrail: {token}")

    network = text("network.tf")
    for token in (
        'resource "google_project_service" "required"',
        'resource "google_compute_network" "this"',
        "auto_create_subnetworks         = false",
        "delete_default_routes_on_create = true",
        "private_ip_google_access = true",
        'purpose       = "VPC_PEERING"',
        'service                 = "servicenetworking.googleapis.com"',
        'resource "google_compute_firewall" "allow_private_services"',
        'resource "google_compute_firewall" "deny_internet_ingress"',
        'source_ranges = ["0.0.0.0/0"]',
        'protocol = "all"',
    ):
        if token not in network:
            errors.append(f"network.tf missing private/deny guardrail: {token}")

    data = text("data.tf")
    for token in (
        "public_access_prevention    = local.guardrails.storage_public_access_prevention",
        "uniform_bucket_level_access = local.guardrails.storage_uniform_bucket_level_access",
        "versioning {",
        "lifecycle_rule {",
        'resource "google_sql_database_instance" "this"',
        'edition                     = "ENTERPRISE"',
        "ipv4_enabled                                  = local.guardrails.cloud_sql_public_ip_enabled",
        "private_network                               = google_compute_network.this.id",
        'ssl_mode                                      = "ENCRYPTED_ONLY"',
        'name  = "cloudsql_iam_authentication"',
        'value = "on"',
        'resource "google_sql_user" "sql_admin"',
        'type     = "CLOUD_IAM_USER"',
        'resource "google_sql_database" "service"',
        "for_each = toset(var.database_names)",
    ):
        if token not in data:
            errors.append(f"data.tf missing private/IAM guardrail: {token}")
    for forbidden in ("password =", "administrator_password", "root_password"):
        if forbidden in data:
            errors.append(f"data.tf must not contain static database password field: {forbidden}")

    messaging = text("messaging.tf")
    for token in (
        'name                       = "orders-outbox"',
        'name                       = "notifications-dispatch"',
        'name                       = "ecommerce-events"',
        'name                       = "orders-outbox-worker"',
        'name                       = "notifications-dispatch-worker"',
        'name                       = "catalog-projection"',
        'name                       = "order-audit"',
        "dead_letter_policy {",
        "max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts",
        "enforce_in_transit          = true",
    ):
        if token not in messaging:
            errors.append(f"messaging.tf missing contract/guardrail: {token}")

    identity = text("identity.tf")
    for token in (
        'resource "google_service_account" "service"',
        'resource "google_service_account" "deployment"',
        'resource "google_iam_workload_identity_pool" "github"',
        'resource "google_iam_workload_identity_pool_provider" "github"',
        'issuer_uri        = "https://token.actions.githubusercontent.com"',
        "attribute_condition",
        'role               = "roles/iam.workloadIdentityUser"',
        'role    = "roles/monitoring.metricWriter"',
        'role    = "roles/logging.logWriter"',
        'role    = "roles/cloudsql.client"',
        'role    = "roles/viewer"',
        'role    = "roles/pubsub.publisher"',
        'role         = "roles/pubsub.subscriber"',
        'role   = "roles/storage.objectAdmin"',
    ):
        if token not in identity:
            errors.append(f"identity.tf missing federated/scoped IAM contract: {token}")
    for forbidden in ("google_service_account_key", "private_key", "client_secret"):
        if forbidden in identity:
            errors.append(f"identity.tf must not contain static key/secret field: {forbidden}")
    if re.search(r'role\s*=\s*"roles/(Owner|Editor)"', identity):
        errors.append("identity.tf must not assign broad Owner/Editor roles")

    observability = text("observability.tf")
    for token in (
        'resource "google_monitoring_notification_channel" "email"',
        'resource "google_billing_budget" "monthly"',
        'threshold_percent = 0.5',
        'threshold_percent = 0.8',
        'threshold_percent = 1.0',
        'calendar_period = "MONTH"',
        "disable_default_iam_recipients   = true",
    ):
        if token not in observability:
            errors.append(f"observability.tf missing bounded monitoring/budget contract: {token}")
    if observability.count('resource "google_monitoring_alert_policy"') != 3:
        errors.append("observability.tf must define exactly 3 metric alert policies")

    outputs = text("outputs.tf")
    for token in (
        'output "private_networking_only"',
        'output "role_assignment_count"',
        'output "wif_binding_count"',
        'output "metric_alert_count"',
        'output "storage_public_access_prevention"',
        'output "pubsub_dead_letter_enabled"',
    ):
        if token not in outputs:
            errors.append(f"outputs.tf missing contract output: {token}")

    test_hcl = text("tests/gcp_plan.tftest.hcl")
    if 'mock_provider "google" {}' not in test_hcl:
        errors.append("gcp_plan.tftest.hcl must use mock_provider")
    runs = re.findall(r'^run "([^"]+)"', test_hcl, re.M)
    if len(runs) < 13:
        errors.append(f"gcp_plan.tftest.hcl has fewer than 13 runs: {len(runs)}")
    for token in (
        "expect_failures = [var.environment]",
        "expect_failures = [var.monthly_budget_usd]",
        "expect_failures = [var.billing_account_id]",
    ):
        if token not in test_hcl:
            errors.append(f"gcp_plan.tftest.hcl missing negative guardrail: {token}")

    tfvars_example = text("terraform.tfvars.example")
    if not re.search(r'^environment\s*=\s*"gcp-dev"$', tfvars_example, re.M):
        errors.append("terraform.tfvars.example missing safe gcp-dev default")
    if not re.search(r'^data_class\s*=\s*"synthetic"$', tfvars_example, re.M):
        errors.append("terraform.tfvars.example missing safe synthetic default")
    if "credentials" in tfvars_example or "private_key" in tfvars_example:
        errors.append("terraform.tfvars.example must not contain secret/credential fields")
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
        if path.name in {"backend.hcl", "terraform.tfvars", "gcp-credentials.json"}:
            errors.append(f"secret/state file in package: {path.relative_to(WORKSPACE_ROOT)}")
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
    if fixture.get("reference") != "54" or fixture.get("provider") != "gcp":
        errors.append("fixture must identify reference 54 and provider gcp")
    if fixture.get("environment") != "gcp-dev":
        errors.append("fixture environment must be gcp-dev")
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
        errors.append("fixture terraform.root must point to the gcp-dev root")
    if terraform.get("provider_source") != "hashicorp/google" or terraform.get("provider_version") != "8.2.0":
        errors.append("fixture must pin hashicorp/google 8.2.0")
    if terraform.get("state_key") != "env/gcp-dev/terraform.tfstate":
        errors.append("fixture state key must be env/gcp-dev/terraform.tfstate")
    isolated_states = set(terraform.get("isolated_from_state_keys", []))
    if not {"env/aws-dev/terraform.tfstate", "env/azure-dev/terraform.tfstate", "bootstrap/terraform.tfstate"} <= isolated_states:
        errors.append("fixture must record isolation from aws-dev, azure-dev and bootstrap state")
    if terraform.get("state_key") in isolated_states:
        errors.append("fixture isolation list must not contain the gcp-dev state key")
    if terraform.get("vpc_cidr") != "10.54.0.0/16":
        errors.append("fixture VPC CIDR must be 10.54.0.0/16")
    if not {"10.20.0.0/16", "10.52.0.0/16", "10.53.0.0/16"} <= set(terraform.get("isolated_from_cidrs", [])):
        errors.append("fixture must record isolation from AWS, CDK and Azure CIDRs")

    capabilities = fixture.get("capabilities", {})
    expected_caps = {"storage", "messaging", "identity", "observability", "relational"}
    if set(capabilities) != expected_caps:
        errors.append(f"fixture capabilities must be exactly {sorted(expected_caps)}")
    for name, capability in capabilities.items():
        for field in ("aws_reference", "gcp_candidate", "adapter"):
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
    row_54 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 54 |")
            and "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_54:
        errors.append("service map row 54 registry entry is missing")
    else:
        if "PLANNED" in row_54 or "NOT CREATED" in row_54:
            errors.append("service map row 54 still marks reference 54 as planned/not created")
        if "NOT EXECUTED" not in row_54 and "cloud" not in row_54.lower():
            errors.append("service map row 54 must preserve honest cloud status")
    for row_number, filename in (
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`55`**" not in map_text and "reference `55`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 55")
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
        "REFERENCE 54 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, fixture honesty/non-equivalences, "
        "Terraform isolation/private/IAM/OIDC guardrails, no state/plan/cache residue, "
        "turn record at end, map row 54/rows 53/52/51/51A preserved and pointer 55."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 23 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/src/gcp_portability/__init__.py` — NEW (file 23 of 27 for reference 54)

Package exports for portable contracts/errors/records; no live transport is bundled.

````python
"""Portable contracts and candidate Google Cloud provider-native adapters.

This package contains provider-neutral port definitions plus GCP-oriented
adapters that run against injected fake transports in local contract tests.
No live network transport, Google credential, ADC file or cloud call is included.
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

### File 24 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/src/gcp_portability/contracts.py` — NEW (file 24 of 27 for reference 54)

Provider-neutral protocols and immutable data records for object storage, messaging, token/identity and telemetry, with token text excluded from `repr`.

````python
"""Provider-neutral ports for GCS, Pub/Sub, workload identity and Cloud Monitoring.

These contracts intentionally contain no Google Cloud SDK types. Candidate GCP
adapters implement them using native service wire contracts and injected local
transports only; no live network transport or credential is bundled.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Mapping, Protocol, Sequence, runtime_checkable


class AdapterValidationError(ValueError):
    """Raised when an adapter input violates a bounded contract."""


class CloudExecutionBlocked(RuntimeError):
    """Raised by a fail-closed transport when no local fake transport is injected."""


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
    generation: str | None = None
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
    service_account: str = "default"


@runtime_checkable
class TokenProvider(Protocol):
    """Supplies short-lived tokens for a provider resource scope/audience."""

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
    """A Pub/Sub message locked by an acknowledgement deadline."""

    message_id: str
    body: bytes
    content_type: str
    ack_id: str
    locked_until: datetime
    correlation_id: str | None = None
    properties: Mapping[str, str] = field(default_factory=dict)
    delivery_count: int = 1
    subscription: str | None = None


@runtime_checkable
class MessageBusPort(Protocol):
    """Portable brokered-messaging behaviour with explicit Pub/Sub acknowledgement."""

    def send(
        self,
        topic: str,
        body: bytes,
        content_type: str = "application/json",
        message_id: str | None = None,
        correlation_id: str | None = None,
        properties: Mapping[str, str] | None = None,
    ) -> str:
        """Publish a message and return the provider message identifier."""

    def receive(self, subscription: str, max_messages: int = 1, timeout_seconds: int = 0) -> Sequence[ReceivedMessage]:
        """Pull up to max_messages from an allowlisted subscription."""

    def complete(self, subscription: str, received: ReceivedMessage) -> None:
        """Acknowledge a processed message."""

    def abandon(self, subscription: str, received: ReceivedMessage) -> None:
        """Release a message for redelivery by not acknowledging it."""

    def dead_letter(self, subscription: str, received: ReceivedMessage, reason: str, description: str) -> None:
        """Route a message through the dead-letter policy with an auditable reason."""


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

### File 25 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/src/gcp_portability/gcp_adapters.py` — NEW (file 25 of 27 for reference 54)

Candidate GCP adapters for metadata-server tokens, GCS object wire contract, Pub/Sub pull/ack settlement and redacted Cloud Monitoring/OTel envelopes, all behind injected transports or fail-closed defaults.

````python
"""Candidate Google Cloud adapters with injected transports and fail-closed defaults.

These adapters encode candidate Cloud Storage XML-style object operations,
Pub/Sub publish/pull/ack wire-contract behaviour, GCP metadata-server token
acquisition and Cloud Monitoring/OTel envelope mapping. They never perform live
GCP calls: all network operations go through an injected transport and the
default transports fail closed. Local tests use fake transports only.
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Mapping, Protocol
from urllib.parse import quote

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
    ALLOWED_TOKEN_RESOURCES,
    FailClosedHttpTransport,
    HttpTransport,
    METADATA_TOKEN_ENDPOINT,
    PUBSUB_RESOURCE,
    STORAGE_RESOURCE,
    ensure_aware_utc,
    sanitize_telemetry_attributes,
    utc_now,
    validate_telemetry_event_parts,
)

BUCKET_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]{1,61}[a-z0-9]$")
PROJECT_PATTERN = re.compile(r"^[a-z][a-z0-9-]{4,28}[a-z0-9]$")
SERVICE_ACCOUNT_PATTERN = re.compile(r"^(?:default|[a-z0-9-]{6,30}@[a-z0-9-]+\.iam\.gserviceaccount\.com)$")
RESOURCE_PATTERN = re.compile(r"^https://[A-Za-z0-9.-]+(?:/[A-Za-z0-9._/-]*)?$")
SERVICE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{2,63}$")
NOTIFICATION_CHANNEL_PATTERN = re.compile(
    r"^projects/[a-z][a-z0-9-]{4,28}[a-z0-9]/notificationChannels/[A-Za-z0-9_-]{4,64}$"
)
GCP_NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{2,254}$")
GCS_ENDPOINT_PATTERN = re.compile(r"^[a-z0-9.-]+$")


class GcpMetadataTokenProvider:
    """Candidate GCP metadata-server token provider with fail-closed default.

    The metadata server contract uses ``Metadata-Flavor: Google`` and the fixed
    ``metadata.google.internal`` host. No live HTTP transport is bundled; tests
    inject a deterministic fake transport.
    """

    def __init__(
        self,
        *,
        service_account: str = "default",
        transport: HttpTransport | None = None,
        clock: Callable[[], datetime] | None = None,
        endpoint: str = METADATA_TOKEN_ENDPOINT,
        refresh_skew_seconds: int = 300,
        timeout_seconds: float = 2.0,
    ) -> None:
        if not isinstance(service_account, str) or not SERVICE_ACCOUNT_PATTERN.match(service_account):
            raise AdapterValidationError(
                "service_account must be 'default' or a valid GCP service-account email"
            )
        if endpoint != METADATA_TOKEN_ENDPOINT:
            raise AdapterValidationError(
                "endpoint must be the GCP metadata server token endpoint; no arbitrary host is allowed"
            )
        if refresh_skew_seconds < 0 or refresh_skew_seconds > 3600:
            raise AdapterValidationError("refresh_skew_seconds must be between 0 and 3600")
        if timeout_seconds <= 0 or timeout_seconds > 10:
            raise AdapterValidationError("timeout_seconds must be > 0 and <= 10")
        self._service_account = service_account
        self._transport: HttpTransport = transport or FailClosedHttpTransport()
        self._clock = clock
        self._endpoint = endpoint
        self._refresh_skew = timedelta(seconds=refresh_skew_seconds)
        self._timeout_seconds = timeout_seconds
        self._cache: dict[str, AccessToken] = {}
        self._escaped_service_account = quote(service_account, safe="@.-_")

    def identity(self) -> IdentityDescriptor:
        return IdentityDescriptor(
            provider="gcp-iam",
            credential_kind="metadata_server_service_account",
            service_account=self._service_account,
        )

    def invalidate(self) -> None:
        """Drop cached tokens, for example after a 401 from a workload."""

        self._cache.clear()

    def _token_url(self) -> str:
        return f"{self._endpoint}/{self._escaped_service_account}/token"

    def _validate_resource(self, resource: str) -> None:
        if not isinstance(resource, str) or not RESOURCE_PATTERN.match(resource):
            raise AdapterValidationError("resource must be an https audience/scope URI without query or fragment")
        if resource not in ALLOWED_TOKEN_RESOURCES:
            raise AdapterValidationError("resource must be one of the allowlisted GCP OAuth scopes")

    def get_token(self, resource: str) -> AccessToken:
        self._validate_resource(resource)
        now = utc_now(self._clock)
        cached = self._cache.get(resource)
        if cached is not None and cached.expires_on - self._refresh_skew > now:
            return cached
        response = self._transport.request(
            "GET",
            self._token_url(),
            headers={"Metadata-Flavor": "Google", "Accept": "application/json"},
            body=None,
            timeout_seconds=self._timeout_seconds,
        )
        if response.status != 200:
            raise ProviderResponseError(response.status, "metadata token")
        try:
            payload = json.loads(response.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ProviderResponseError(500, "metadata token", "invalid JSON payload") from error
        if not isinstance(payload, dict):
            raise ProviderResponseError(500, "metadata token", "payload is not an object")
        token_text = payload.get("access_token")
        expires_in = payload.get("expires_in")
        token_type = payload.get("token_type", "Bearer")
        if not isinstance(token_text, str) or len(token_text) < 16:
            raise ProviderResponseError(500, "metadata token", "missing or malformed access_token")
        if not isinstance(token_type, str) or token_type.lower() != "bearer":
            raise ProviderResponseError(500, "metadata token", "unexpected token_type")
        try:
            expires_seconds = int(expires_in)
        except (TypeError, ValueError) as error:
            raise ProviderResponseError(500, "metadata token", "invalid expires_in") from error
        if expires_seconds <= 0 or expires_seconds > 86400:
            raise ProviderResponseError(500, "metadata token", "expires_in is outside the bounded range")
        expires_on = now + timedelta(seconds=expires_seconds)
        token = AccessToken(
            token=token_text,
            resource=resource,
            expires_on=expires_on,
            token_type="Bearer",
        )
        self._cache[resource] = token
        return token


class GcsObjectStorageAdapter:
    """Candidate Cloud Storage XML-style adapter using Entra-like OAuth bearer tokens.

    No service-account key JSON or signed URL path is supported. Endpoint and
    header details are candidate wire-contract behaviour tested against a local
    fake transport only; they must be verified in an approved GCP project.
    """

    def __init__(
        self,
        *,
        bucket_name: str,
        token_provider: GcpMetadataTokenProvider,
        transport: HttpTransport | None = None,
        clock: Callable[[], datetime] | None = None,
        endpoint_suffix: str = "storage.googleapis.com",
    ) -> None:
        if not isinstance(bucket_name, str) or not BUCKET_PATTERN.match(bucket_name):
            raise AdapterValidationError("bucket_name must be a valid 3-63 character GCS bucket name")
        if not isinstance(endpoint_suffix, str) or not GCS_ENDPOINT_PATTERN.match(endpoint_suffix):
            raise AdapterValidationError("endpoint_suffix is invalid")
        if token_provider is None:
            raise AdapterValidationError("token_provider is required")
        self._bucket_name = bucket_name
        self._tokens = token_provider
        self._transport: HttpTransport = transport or FailClosedHttpTransport()
        self._clock = clock
        self._base_url = f"https://{bucket_name}.{endpoint_suffix}"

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
            raise ProviderResponseError(401, "gcs authorize", "bearer token required")
        if token.expires_on <= utc_now(self._clock):
            raise ProviderResponseError(401, "gcs authorize", "token is expired")
        headers = {
            "Authorization": f"Bearer {token.token}",
            "x-goog-api-version": "2",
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
                headers[f"x-goog-meta-{raw_name.lower()}"] = raw_value
        digest = hashlib.sha256(bytes(data)).hexdigest()
        headers["x-goog-meta-sha256"] = digest
        url = self._url_for(key)
        response = self._transport.request(
            "PUT",
            url,
            headers=self._headers(headers),
            body=bytes(data),
            timeout_seconds=30.0,
        )
        if response.status != 200:
            raise ProviderResponseError(response.status, "gcs put_object")
        return StoredObject(
            key=key,
            size_bytes=len(data),
            sha256=digest,
            content_type=content_type,
            generation=response.header("x-goog-generation"),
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
            raise ProviderResponseError(response.status, "gcs get_object")
        body = bytes(response.body)
        actual_digest = hashlib.sha256(body).hexdigest()
        recorded_digest = response.header("x-goog-meta-sha256")
        if recorded_digest is not None and recorded_digest.lower() != actual_digest:
            raise IntegrityError(f"gcs integrity check failed for {key}")
        content_type = response.header("content-type") or "application/octet-stream"
        return body, StoredObject(
            key=key,
            size_bytes=len(body),
            sha256=actual_digest,
            content_type=content_type,
            generation=response.header("x-goog-generation"),
            etag=response.header("etag"),
        )

    def delete_object(self, key: str) -> bool:
        url = self._url_for(key)
        response = self._transport.request(
            "DELETE",
            url,
            headers=self._headers(),
            body=None,
            timeout_seconds=30.0,
        )
        if response.status == 404:
            return False
        if response.status not in {200, 204}:
            raise ProviderResponseError(response.status, "gcs delete_object")
        return True


@dataclass(frozen=True)
class PubSubConfig:
    """Bounded Pub/Sub adapter configuration sourced from approved tfvars."""

    project_id: str
    allowed_topics: frozenset[str]
    allowed_subscriptions: frozenset[str]
    ack_deadline_seconds: int = 30
    max_delivery_attempts: int = 5
    max_message_bytes: int = 262_144

    def __post_init__(self) -> None:
        if not isinstance(self.project_id, str) or not PROJECT_PATTERN.match(self.project_id):
            raise AdapterValidationError("project_id must be a valid GCP project ID")
        if not self.allowed_topics or len(self.allowed_topics) > 32:
            raise AdapterValidationError("allowed_topics must contain 1-32 topic names")
        if not self.allowed_subscriptions or len(self.allowed_subscriptions) > 32:
            raise AdapterValidationError("allowed_subscriptions must contain 1-32 subscription names")
        for name in (*self.allowed_topics, *self.allowed_subscriptions):
            if not isinstance(name, str) or not GCP_NAME_PATTERN.match(name):
                raise AdapterValidationError("Pub/Sub topic/subscription names must be bounded GCP names")
        if self.ack_deadline_seconds < 10 or self.ack_deadline_seconds > 600:
            raise AdapterValidationError("ack_deadline_seconds must be between 10 and 600")
        if self.max_delivery_attempts < 5 or self.max_delivery_attempts > 10:
            raise AdapterValidationError("max_delivery_attempts must be between 5 and 10")
        if self.max_message_bytes < 1024 or self.max_message_bytes > 10 * 1024 * 1024:
            raise AdapterValidationError("max_message_bytes must be between 1024 and 10 MiB")


class PubSubTransport(Protocol):
    """Provider-specific Pub/Sub transport injected into the GCP adapter."""

    def publish(
        self,
        project_id: str,
        topic: str,
        *,
        message_id: str,
        body: bytes,
        content_type: str,
        correlation_id: str | None,
        properties: Mapping[str, str],
    ) -> None:
        """Publish a message to a topic."""

    def pull(
        self,
        project_id: str,
        subscription: str,
        max_messages: int,
        timeout_seconds: int,
    ) -> list["TransportReceivedMessage"]:
        """Pull and lease up to max_messages from a subscription."""

    def settle(
        self,
        project_id: str,
        subscription: str,
        received: "TransportReceivedMessage",
        action: str,
        *,
        reason: str = "",
        description: str = "",
    ) -> None:
        """Acknowledge, modify-ack-deadline or dead-letter a leased message."""


@dataclass(frozen=True)
class TransportReceivedMessage:
    """Broker-side leased message returned by a Pub/Sub transport."""

    message_id: str
    body: bytes
    content_type: str
    ack_id: str
    locked_until: datetime
    correlation_id: str | None = None
    properties: Mapping[str, str] = field(default_factory=dict)
    delivery_count: int = 1


class FailClosedPubSubTransport:
    """Default broker transport that prevents accidental outbound GCP calls."""

    def publish(self, project_id: str, topic: str, **kwargs: Any) -> None:
        raise _blocked("Pub/Sub publish")

    def pull(self, project_id: str, subscription: str, max_messages: int, timeout_seconds: int) -> list[TransportReceivedMessage]:
        raise _blocked("Pub/Sub pull")

    def settle(
        self,
        project_id: str,
        subscription: str,
        received: TransportReceivedMessage,
        action: str,
        **kwargs: Any,
    ) -> None:
        raise _blocked(f"Pub/Sub {action}")


def _blocked(operation: str) -> Exception:
    from .contracts import CloudExecutionBlocked

    return CloudExecutionBlocked(
        f"No local/approved Pub/Sub transport injected; refusing {operation}"
    )


class GcpPubSubAdapter:
    """Pub/Sub adapter implementing topic/subscription allowlists and ack-deadline leasing.

    Messages are authorized with a short-lived bearer token for the Pub/Sub
    scope before every broker operation. Ack deadlines are explicit; duplicate
    leases and settlement after expiry fail closed.
    """

    def __init__(
        self,
        config: PubSubConfig,
        *,
        token_provider: GcpMetadataTokenProvider,
        transport: PubSubTransport | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if token_provider is None:
            raise AdapterValidationError("token_provider is required")
        self._config = config
        self._tokens = token_provider
        self._transport: PubSubTransport = transport or FailClosedPubSubTransport()
        self._clock = clock
        self._locks: dict[tuple[str, str], ReceivedMessage] = {}

    def _authorize(self) -> None:
        token = self._tokens.get_token(PUBSUB_RESOURCE)
        if token.expires_on <= utc_now(self._clock):
            raise ProviderResponseError(401, "pubsub authorize", "token is expired")
        if token.token_type.lower() != "bearer":
            raise ProviderResponseError(401, "pubsub authorize", "bearer token required")

    def _validate_topic(self, topic: str) -> None:
        if topic not in self._config.allowed_topics:
            raise AdapterValidationError(f"topic is not in the approved allowlist: {topic!r}")

    def _validate_subscription(self, subscription: str) -> None:
        if subscription not in self._config.allowed_subscriptions:
            raise AdapterValidationError(f"subscription is not in the approved allowlist: {subscription!r}")

    def send(
        self,
        topic: str,
        body: bytes,
        content_type: str = "application/json",
        message_id: str | None = None,
        correlation_id: str | None = None,
        properties: Mapping[str, str] | None = None,
    ) -> str:
        self._validate_topic(topic)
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
        self._transport.publish(
            self._config.project_id,
            topic,
            message_id=resolved_id,
            body=bytes(body),
            content_type=content_type,
            correlation_id=correlation_id,
            properties=clean_properties,
        )
        return resolved_id

    def receive(self, subscription: str, max_messages: int = 1, timeout_seconds: int = 0) -> list[ReceivedMessage]:
        self._validate_subscription(subscription)
        if max_messages < 1 or max_messages > 32:
            raise AdapterValidationError("max_messages must be between 1 and 32")
        if timeout_seconds < 0 or timeout_seconds > 60:
            raise AdapterValidationError("timeout_seconds must be between 0 and 60")
        self._authorize()
        raw_messages = self._transport.pull(
            self._config.project_id,
            subscription,
            max_messages,
            timeout_seconds,
        )
        if len(raw_messages) > max_messages:
            raise ProviderResponseError(500, "pubsub pull", "transport returned more messages than requested")
        received_messages: list[ReceivedMessage] = []
        for raw in raw_messages:
            if raw.delivery_count < 1 or raw.delivery_count > self._config.max_delivery_attempts:
                raise ProviderResponseError(
                    410,
                    "pubsub pull",
                    "delivery count is outside the bounded subscription maximum",
                )
            if not raw.ack_id or not raw.message_id:
                raise ProviderResponseError(500, "pubsub pull", "missing ack id or message id")
            locked_until = ensure_aware_utc(raw.locked_until, "locked_until")
            message = ReceivedMessage(
                message_id=raw.message_id,
                body=bytes(raw.body),
                content_type=raw.content_type,
                ack_id=raw.ack_id,
                locked_until=locked_until,
                correlation_id=raw.correlation_id,
                properties=dict(raw.properties),
                delivery_count=raw.delivery_count,
                subscription=subscription,
            )
            lock_key = (subscription, message.ack_id)
            if lock_key in self._locks:
                raise ProviderResponseError(409, "pubsub pull", "ack id already tracked")
            self._locks[lock_key] = message
            received_messages.append(message)
        return received_messages

    def _settle(self, subscription: str, received: ReceivedMessage, action: str, reason: str = "", description: str = "") -> None:
        self._validate_subscription(subscription)
        lock_key = (subscription, received.ack_id)
        tracked = self._locks.get(lock_key)
        if tracked is None or tracked != received:
            raise AdapterValidationError("message is not currently leased by this adapter")
        now = utc_now(self._clock)
        if now > tracked.locked_until:
            self._locks.pop(lock_key, None)
            raise ProviderResponseError(410, f"pubsub {action}", "ack deadline expired")
        self._authorize()
        raw = TransportReceivedMessage(
            message_id=tracked.message_id,
            body=tracked.body,
            content_type=tracked.content_type,
            ack_id=tracked.ack_id,
            locked_until=tracked.locked_until,
            correlation_id=tracked.correlation_id,
            properties=tracked.properties,
            delivery_count=tracked.delivery_count,
        )
        self._transport.settle(
            self._config.project_id,
            subscription,
            raw,
            action,
            reason=reason,
            description=description,
        )
        self._locks.pop(lock_key, None)

    def complete(self, subscription: str, received: ReceivedMessage) -> None:
        self._settle(subscription, received, "ack")

    def abandon(self, subscription: str, received: ReceivedMessage) -> None:
        self._settle(subscription, received, "modack")

    def dead_letter(self, subscription: str, received: ReceivedMessage, reason: str, description: str) -> None:
        if not isinstance(reason, str) or not reason or len(reason) > 128 or "\r" in reason or "\n" in reason:
            raise AdapterValidationError("dead-letter reason must be single-line text up to 128 characters")
        if not isinstance(description, str) or not description or len(description) > 512 or "\r" in description or "\n" in description:
            raise AdapterValidationError("dead-letter description must be single-line text up to 512 characters")
        self._settle(subscription, received, "dead_letter", reason=reason, description=description)


class TelemetrySink(Protocol):
    """Injected sink for sanitized GCP Cloud Monitoring/OTel envelopes."""

    def emit(self, envelope: Mapping[str, Any]) -> None:
        """Accept a sanitized telemetry envelope."""


class CloudMonitoringObservabilityAdapter:
    """Maps portable telemetry to a candidate Cloud Monitoring/OTel contract.

    The adapter emits sanitized envelopes to an injected sink and never ingests
    directly into GCP. A real OTel Collector/Cloud Monitoring exporter is
    documented as cloud-only and is not executed in local validation.
    """

    def __init__(
        self,
        *,
        project_id: str,
        service_name: str,
        notification_channel: str,
        sink: TelemetrySink,
        environment: str = "gcp-dev",
        clock: Callable[[], datetime] | None = None,
        max_attributes: int = 32,
        max_attribute_length: int = 512,
    ) -> None:
        if not isinstance(project_id, str) or not PROJECT_PATTERN.match(project_id):
            raise AdapterValidationError("project_id must be a valid GCP project ID")
        if not isinstance(service_name, str) or not SERVICE_NAME_PATTERN.match(service_name):
            raise AdapterValidationError("service_name must match [A-Za-z0-9][A-Za-z0-9_.-]{2,63}")
        if not isinstance(notification_channel, str) or not NOTIFICATION_CHANNEL_PATTERN.match(notification_channel):
            raise AdapterValidationError(
                "notification_channel must match projects/<project-id>/notificationChannels/<channel-id>"
            )
        if environment != "gcp-dev":
            raise AdapterValidationError("observability adapter only allows the gcp-dev environment")
        if sink is None:
            raise AdapterValidationError("sink is required")
        if max_attributes < 1 or max_attributes > 64:
            raise AdapterValidationError("max_attributes must be between 1 and 64")
        if max_attribute_length < 32 or max_attribute_length > 4096:
            raise AdapterValidationError("max_attribute_length must be between 32 and 4096")
        self._project_id = project_id
        self._service_name = service_name
        self._notification_channel = notification_channel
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
            "provider": "gcp-cloud-monitoring",
            "transport_contract": "otel-collector-cloud-monitoring-candidate",
            "cloud.provider": "gcp",
            "cloud.platform": "gcp_cloud_monitoring",
            "gcp.project_id": self._project_id,
            "gcp.monitoring.notification_channel": self._notification_channel,
            "service.name": self._service_name,
            "deployment.environment": self._environment,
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

### File 26 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/src/gcp_portability/guardrails.py` — NEW (file 26 of 27 for reference 54)

Fail-closed default HTTP transport, telemetry attribute/cardinality sanitization and redaction patterns, identifier validation and GCP OAuth scope constants.

````python
"""Shared fail-closed transport and telemetry sanitization guardrails.

No live HTTP client is implemented in this module. Adapters accept an injected
transport implementing the small protocol below; the default transport raises
``CloudExecutionBlocked`` so accidental GCP calls fail closed.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping, Protocol

from .contracts import AdapterValidationError, CloudExecutionBlocked

STORAGE_RESOURCE = "https://www.googleapis.com/auth/devstorage.read_write"
PUBSUB_RESOURCE = "https://www.googleapis.com/auth/pubsub"
MONITORING_RESOURCE = "https://www.googleapis.com/auth/monitoring.write"
METADATA_TOKEN_ENDPOINT = "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts"
ALLOWED_TOKEN_RESOURCES = frozenset({STORAGE_RESOURCE, PUBSUB_RESOURCE, MONITORING_RESOURCE})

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
    "privatekey",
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
    """Default transport that prevents accidental outbound GCP calls."""

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout_seconds: float = 10.0,
    ) -> HttpResponse:
        raise CloudExecutionBlocked(
            "No local/approved GCP transport injected; refusing outbound call "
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

### File 27 — `04_APPLICATION/ecommerce-platform/platform/gcp-portability/tests/test_gcp_portability.py` — NEW (file 27 of 27 for reference 54)

17 offline contract/static tests: metadata request/cache/refresh/error paths, GCS round-trip/integrity/validation, Pub/Sub settlement/deadlines/DLQ, telemetry redaction/validation, fixture honesty and Terraform static guardrails.

````python
#!/usr/bin/env python3
"""Local contract tests for the GCP portability adapters (reference 54).

All provider transports are deterministic fakes. No Google Cloud SDK, ADC file,
credential, network request, Terraform backend or cloud API is used by this suite.
"""

from __future__ import annotations

import hashlib
import json
import sys
import unittest
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import unquote, urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from gcp_portability.contracts import (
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
from gcp_portability.gcp_adapters import (
    CloudMonitoringObservabilityAdapter,
    GcpMetadataTokenProvider,
    GcpPubSubAdapter,
    GcsObjectStorageAdapter,
    PubSubConfig,
    TransportReceivedMessage,
)
from gcp_portability.guardrails import (
    FailClosedHttpTransport,
    HttpResponse,
    METADATA_TOKEN_ENDPOINT,
    PUBSUB_RESOURCE,
    STORAGE_RESOURCE,
)

BASE_TIME = datetime(2026, 12, 18, 12, 0, 0, tzinfo=timezone.utc)
FAKE_TOKEN_TEXT = "fake-local-contract-token-not-a-real-secret"
SERVICE_ACCOUNT = "gcp-portability@example-project.iam.gserviceaccount.com"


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
            provider="gcp-iam",
            credential_kind="metadata_server_service_account",
            service_account=SERVICE_ACCOUNT,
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


class FakeGcsTransport:
    """In-memory GCS XML-style HTTP transport for contract tests only."""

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
            raise AssertionError(f"unexpected GCS URL: {url}")
        key = unquote(url[len(self.base_url):])
        authorization = headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            return HttpResponse(401)
        if headers.get("x-goog-api-version") != "2":
            return HttpResponse(400)
        if method == "PUT":
            self.objects[key] = {
                "body": body or b"",
                "content_type": headers.get("Content-Type", "application/octet-stream"),
                "sha256": headers.get("x-goog-meta-sha256", ""),
                "generation": str(len(self.objects) + 1),
                "etag": f'"etag-{len(self.objects) + 1}"',
            }
            return HttpResponse(
                200,
                {
                    "ETag": self.objects[key]["etag"],
                    "x-goog-generation": self.objects[key]["generation"],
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
                    "x-goog-generation": item["generation"],
                    "x-goog-meta-sha256": sha_header,
                },
                item["body"],
            )
        if method == "DELETE":
            existed = self.objects.pop(key, None) is not None
            return HttpResponse(204 if existed else 404)
        return HttpResponse(405)


class FakePubSubTransport:
    """In-memory Pub/Sub transport preserving ack-deadline/leasing semantics."""

    def __init__(self, clock: FixedClock) -> None:
        self.clock = clock
        self.queues: dict[str, list[dict[str, Any]]] = {}
        self.dead_letters: list[dict[str, Any]] = []
        self.settlements: list[tuple[str, str, str]] = []
        self.calls: list[str] = []
        self.topic_subscriptions: dict[str, list[str]] = {
            "orders-outbox": ["orders-outbox-worker"],
            "notifications-dispatch": ["notifications-dispatch-worker"],
        }

    def publish(
        self,
        project_id: str,
        topic: str,
        *,
        message_id: str,
        body: bytes,
        content_type: str,
        correlation_id: str | None,
        properties: Mapping[str, str],
    ) -> None:
        self.calls.append(f"publish:{project_id}:{topic}")
        for subscription in self.topic_subscriptions.get(topic, []):
            self.queues.setdefault(subscription, []).append(
                {
                    "message_id": message_id,
                    "body": body,
                    "content_type": content_type,
                    "correlation_id": correlation_id,
                    "properties": dict(properties),
                    "delivery_count": 0,
                    "ack_id": None,
                    "locked_until": None,
                }
            )

    def pull(
        self,
        project_id: str,
        subscription: str,
        max_messages: int,
        timeout_seconds: int,
    ) -> list[TransportReceivedMessage]:
        self.calls.append(f"pull:{project_id}:{subscription}:{timeout_seconds}")
        leased: list[TransportReceivedMessage] = []
        for item in self.queues.get(subscription, []):
            if len(leased) >= max_messages:
                break
            if item["ack_id"] is not None:
                if item["locked_until"] > self.clock():
                    continue
                item["ack_id"] = None
                item["locked_until"] = None
            item["delivery_count"] += 1
            item["ack_id"] = f"ack-{item['message_id']}-{item['delivery_count']}"
            item["locked_until"] = self.clock() + timedelta(seconds=30)
            leased.append(
                TransportReceivedMessage(
                    message_id=item["message_id"],
                    body=item["body"],
                    content_type=item["content_type"],
                    ack_id=item["ack_id"],
                    locked_until=item["locked_until"],
                    correlation_id=item["correlation_id"],
                    properties=dict(item["properties"]),
                    delivery_count=item["delivery_count"],
                )
            )
        return leased

    def settle(
        self,
        project_id: str,
        subscription: str,
        received: TransportReceivedMessage,
        action: str,
        *,
        reason: str = "",
        description: str = "",
    ) -> None:
        self.calls.append(f"settle:{action}:{project_id}:{subscription}")
        self.settlements.append((subscription, received.message_id, action))
        items = self.queues.get(subscription, [])
        for index, item in enumerate(items):
            if item["message_id"] != received.message_id or item["ack_id"] != received.ack_id:
                continue
            if action == "ack":
                items.pop(index)
            elif action == "modack":
                item["ack_id"] = None
                item["locked_until"] = None
            elif action == "dead_letter":
                items.pop(index)
                self.dead_letters.append(
                    {
                        "subscription": subscription,
                        "message_id": received.message_id,
                        "reason": reason,
                        "description": description,
                    }
                )
            else:
                raise AssertionError(f"unexpected settlement action {action}")
            return
        raise AssertionError("settlement target not found in fake broker")


def metadata_response(
    *,
    token_text: str = FAKE_TOKEN_TEXT,
    expires_in: int = 3600,
    token_type: str = "Bearer",
) -> HttpResponse:
    payload = {
        "access_token": token_text,
        "expires_in": expires_in,
        "token_type": token_type,
    }
    return HttpResponse(200, {"Content-Type": "application/json"}, json.dumps(payload).encode("utf-8"))


class WorkloadIdentityContractTests(unittest.TestCase):
    def test_metadata_token_request_cache_and_refresh(self) -> None:
        clock = FixedClock()
        transport = FakeHttpTransport(
            [
                metadata_response(),
                metadata_response(token_text="fake-refreshed-token-not-real-secret-value"),
            ]
        )
        provider = GcpMetadataTokenProvider(
            service_account=SERVICE_ACCOUNT,
            transport=transport,
            clock=clock,
        )
        self.assertIsInstance(provider, TokenProvider)
        descriptor = provider.identity()
        self.assertEqual(descriptor.provider, "gcp-iam")
        self.assertEqual(descriptor.credential_kind, "metadata_server_service_account")
        self.assertEqual(descriptor.service_account, SERVICE_ACCOUNT)
        token1 = provider.get_token(STORAGE_RESOURCE)
        self.assertEqual(len(transport.calls), 1)
        call = transport.calls[0]
        self.assertEqual(call["method"], "GET")
        self.assertEqual(call["headers"]["Metadata-Flavor"], "Google")
        self.assertEqual(call["headers"]["Accept"], "application/json")
        parsed = urlsplit(call["url"])
        self.assertEqual(parsed.scheme, "http")
        self.assertEqual(parsed.netloc, "metadata.google.internal")
        self.assertEqual(
            parsed.path,
            "/computeMetadata/v1/instance/service-accounts/"
            + SERVICE_ACCOUNT
            + "/token",
        )
        self.assertEqual(parsed.query, "")
        self.assertNotIn(FAKE_TOKEN_TEXT, repr(token1))
        self.assertEqual(token1.token_type, "Bearer")
        self.assertEqual(token1.expires_on, BASE_TIME + timedelta(seconds=3600))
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

    def test_default_service_account_and_allowed_scope(self) -> None:
        transport = FakeHttpTransport([metadata_response()])
        provider = GcpMetadataTokenProvider(transport=transport, clock=FixedClock())
        self.assertEqual(provider.identity().service_account, "default")
        token = provider.get_token(PUBSUB_RESOURCE)
        self.assertEqual(token.resource, PUBSUB_RESOURCE)
        parsed = urlsplit(transport.calls[0]["url"])
        self.assertEqual(
            parsed.path,
            "/computeMetadata/v1/instance/service-accounts/default/token",
        )

    def test_metadata_fails_closed_without_injected_transport(self) -> None:
        provider = GcpMetadataTokenProvider()
        self.assertIsInstance(provider._transport, FailClosedHttpTransport)
        with self.assertRaises(CloudExecutionBlocked):
            provider.get_token(STORAGE_RESOURCE)

    def test_metadata_rejects_bad_payloads_and_configuration(self) -> None:
        bad_payloads = [
            HttpResponse(500),
            HttpResponse(200, {}, b"not-json"),
            HttpResponse(200, {}, b"[]"),
            HttpResponse(200, {}, json.dumps({"token_type": "Bearer"}).encode()),
            HttpResponse(200, {}, json.dumps({"access_token": FAKE_TOKEN_TEXT, "expires_in": "bad"}).encode()),
            HttpResponse(200, {}, json.dumps({"access_token": FAKE_TOKEN_TEXT, "expires_in": 0}).encode()),
            metadata_response(token_type="MAC"),
        ]
        for response in bad_payloads:
            with self.subTest(status=response.status, body=response.body[:40]):
                provider = GcpMetadataTokenProvider(
                    transport=FakeHttpTransport([response]),
                    clock=FixedClock(),
                )
                with self.assertRaises(ProviderResponseError) as caught:
                    provider.get_token(STORAGE_RESOURCE)
                self.assertNotIn(FAKE_TOKEN_TEXT, str(caught.exception))
        with self.assertRaises(AdapterValidationError):
            GcpMetadataTokenProvider(service_account="bad service account")
        with self.assertRaises(AdapterValidationError):
            GcpMetadataTokenProvider(endpoint="http://metadata.google.internal.evil.example/token")
        with self.assertRaises(AdapterValidationError):
            GcpMetadataTokenProvider(transport=FakeHttpTransport([]), refresh_skew_seconds=-1)
        with self.assertRaises(AdapterValidationError):
            GcpMetadataTokenProvider(transport=FakeHttpTransport([]), timeout_seconds=11)
        provider = GcpMetadataTokenProvider(transport=FakeHttpTransport([]), clock=FixedClock())
        for resource in ("http://storage.googleapis.com", "https://example.com/auth", "not-a-uri", ""):
            with self.subTest(resource=resource), self.assertRaises(AdapterValidationError):
                provider.get_token(resource)


class GcsStorageContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FixedClock()
        self.tokens = FakeTokenProvider()
        self.transport = FakeGcsTransport(
            "https://gcp-gcp-dev-t6k2m9-invoice-documents.storage.googleapis.com"
        )
        self.adapter = GcsObjectStorageAdapter(
            bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )

    def test_gcs_roundtrip_uses_bearer_and_sha256(self) -> None:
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
        self.assertEqual(stored.generation, "1")
        self.assertEqual(stored.etag, '"etag-1"')
        self.assertEqual(self.tokens.requested[0], STORAGE_RESOURCE)
        put_call = self.transport.calls[0]
        self.assertEqual(put_call["method"], "PUT")
        self.assertIn("invoices/2026/order%2042.pdf", put_call["url"])
        self.assertEqual(put_call["headers"]["Authorization"], f"Bearer {FAKE_TOKEN_TEXT}")
        self.assertEqual(put_call["headers"]["x-goog-api-version"], "2")
        self.assertEqual(put_call["headers"]["x-goog-meta-sha256"], expected_sha)
        self.assertEqual(put_call["headers"]["x-goog-meta-order_id"], "order-42")
        self.assertNotIn("X-Goog-Signature", {key.lower() for key in put_call["headers"]})
        body, metadata = self.adapter.get_object("invoices/2026/order 42.pdf")
        self.assertEqual(body, data)
        self.assertEqual(metadata.sha256, expected_sha)
        self.assertEqual(metadata.content_type, "application/pdf")
        self.assertEqual(metadata.generation, "1")
        self.assertTrue(self.adapter.delete_object("invoices/2026/order 42.pdf"))
        self.assertFalse(self.adapter.delete_object("invoices/2026/order 42.pdf"))
        with self.assertRaises(NotFoundError):
            self.adapter.get_object("invoices/2026/order 42.pdf")

    def test_gcs_rejects_unsafe_keys_and_invalid_inputs(self) -> None:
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
            GcsObjectStorageAdapter(
                bucket_name="Bad_Bucket",
                token_provider=self.tokens,
                transport=self.transport,
            )
        with self.assertRaises(AdapterValidationError):
            GcsObjectStorageAdapter(
                bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
                token_provider=self.tokens,
                transport=self.transport,
                endpoint_suffix="bad suffix",
            )

    def test_gcs_integrity_mismatch_and_provider_errors(self) -> None:
        self.adapter.put_object("invoices/a.txt", b"synthetic")
        self.transport.tamper_sha256_for.add("invoices/a.txt")
        with self.assertRaises(IntegrityError):
            self.adapter.get_object("invoices/a.txt")
        self.transport.fail_next_status = 403
        with self.assertRaises(ProviderResponseError) as caught:
            self.adapter.put_object("invoices/b.txt", b"synthetic")
        self.assertEqual(caught.exception.status, 403)
        self.assertNotIn(FAKE_TOKEN_TEXT, str(caught.exception))

    def test_gcs_requires_bearer_token_and_fails_closed(self) -> None:
        token_adapter = GcsObjectStorageAdapter(
            bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
            token_provider=FakeTokenProvider(token_type="MAC"),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            token_adapter.put_object("invoices/a.txt", b"data")
        self.assertEqual(caught.exception.status, 401)
        expired_adapter = GcsObjectStorageAdapter(
            bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
            token_provider=FakeTokenProvider(expires_delta_seconds=-1),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            expired_adapter.put_object("invoices/a.txt", b"data")
        self.assertEqual(caught.exception.status, 401)
        blocked_adapter = GcsObjectStorageAdapter(
            bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.put_object("invoices/a.txt", b"data")


class PubSubContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FixedClock()
        self.tokens = FakeTokenProvider()
        self.transport = FakePubSubTransport(self.clock)
        self.config = PubSubConfig(
            project_id="example-gcp-portability-lab",
            allowed_topics=frozenset({"orders-outbox", "notifications-dispatch"}),
            allowed_subscriptions=frozenset({"orders-outbox-worker", "notifications-dispatch-worker"}),
        )
        self.adapter = GcpPubSubAdapter(
            self.config,
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )

    def test_publish_pull_ack_and_allowlist(self) -> None:
        self.assertIsInstance(self.adapter, MessageBusPort)
        message_id = self.adapter.send(
            "orders-outbox",
            b'{"eventId":"evt-1"}',
            content_type="application/json",
            correlation_id="order-42",
            properties={"schema": "ecom.orders.v1"},
        )
        self.assertTrue(message_id)
        self.assertEqual(self.tokens.requested[0], PUBSUB_RESOURCE)
        self.assertEqual(self.transport.calls[0], "publish:example-gcp-portability-lab:orders-outbox")
        received = self.adapter.receive("orders-outbox-worker", max_messages=1, timeout_seconds=5)
        self.assertEqual(len(received), 1)
        message = received[0]
        self.assertEqual(message.message_id, message_id)
        self.assertEqual(message.body, b'{"eventId":"evt-1"}')
        self.assertEqual(message.correlation_id, "order-42")
        self.assertEqual(message.properties, {"schema": "ecom.orders.v1"})
        self.assertEqual(message.delivery_count, 1)
        self.assertTrue(message.ack_id.startswith("ack-"))
        self.assertEqual(message.subscription, "orders-outbox-worker")
        self.assertEqual(self.adapter.receive("orders-outbox-worker"), [])
        self.adapter.complete("orders-outbox-worker", message)
        self.assertEqual(self.transport.settlements, [("orders-outbox-worker", message_id, "ack")])
        self.assertEqual(self.transport.queues["orders-outbox-worker"], [])
        self.assertEqual(self.adapter.receive("orders-outbox-worker"), [])
        self.assertEqual(
            self.adapter.send("orders-outbox", b"body", message_id="explicit-id"),
            "explicit-id",
        )

    def test_publish_validation_rejects_bad_inputs(self) -> None:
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
            self.adapter.receive("not-allowlisted")
        with self.assertRaises(AdapterValidationError):
            self.adapter.receive("orders-outbox-worker", max_messages=0)
        with self.assertRaises(AdapterValidationError):
            self.adapter.receive("orders-outbox-worker", timeout_seconds=61)
        with self.assertRaises(AdapterValidationError):
            PubSubConfig(
                project_id="Bad Project",
                allowed_topics=frozenset({"orders-outbox"}),
                allowed_subscriptions=frozenset({"orders-outbox-worker"}),
            )
        with self.assertRaises(AdapterValidationError):
            PubSubConfig(
                project_id="example-gcp-portability-lab",
                allowed_topics=frozenset(),
                allowed_subscriptions=frozenset({"orders-outbox-worker"}),
            )
        with self.assertRaises(AdapterValidationError):
            PubSubConfig(
                project_id="example-gcp-portability-lab",
                allowed_topics=frozenset({"orders-outbox"}),
                allowed_subscriptions=frozenset({"orders-outbox-worker"}),
                ack_deadline_seconds=5,
            )

    def test_abandon_redelivery_deadline_expiry_and_dead_letter(self) -> None:
        message_id = self.adapter.send("notifications-dispatch", b"notify")
        first = self.adapter.receive("notifications-dispatch-worker")[0]
        self.clock.advance(10)
        self.adapter.abandon("notifications-dispatch-worker", first)
        self.assertEqual(first.delivery_count, 1)
        second = self.adapter.receive("notifications-dispatch-worker")[0]
        self.assertEqual(second.delivery_count, 2)
        self.clock.advance(31)
        with self.assertRaises(ProviderResponseError) as caught:
            self.adapter.complete("notifications-dispatch-worker", second)
        self.assertEqual(caught.exception.status, 410)
        self.assertIn("ack deadline expired", str(caught.exception))
        third = self.adapter.receive("notifications-dispatch-worker")[0]
        self.assertEqual(third.delivery_count, 3)
        self.adapter.dead_letter(
            "notifications-dispatch-worker",
            third,
            "ContractRejected",
            "synthetic contract failure",
        )
        self.assertEqual(len(self.transport.dead_letters), 1)
        dlq = self.transport.dead_letters[0]
        self.assertEqual(dlq["message_id"], message_id)
        self.assertEqual(dlq["reason"], "ContractRejected")
        self.assertEqual(dlq["description"], "synthetic contract failure")
        self.assertEqual(self.adapter.receive("notifications-dispatch-worker"), [])

    def test_settlement_guards_and_delivery_count_overflow(self) -> None:
        self.adapter.send("orders-outbox", b"body")
        message = self.adapter.receive("orders-outbox-worker")[0]
        self.adapter.complete("orders-outbox-worker", message)
        with self.assertRaises(AdapterValidationError):
            self.adapter.complete("orders-outbox-worker", message)
        other_subscription_message = ReceivedMessage(
            message_id="x",
            body=b"body",
            content_type="application/json",
            ack_id="ack-x",
            locked_until=self.clock() + timedelta(seconds=30),
        )
        with self.assertRaises(AdapterValidationError):
            self.adapter.abandon("orders-outbox-worker", other_subscription_message)
        with self.assertRaises(AdapterValidationError):
            self.adapter.dead_letter("orders-outbox-worker", message, "", "description")
        with self.assertRaises(AdapterValidationError):
            self.adapter.dead_letter("orders-outbox-worker", message, "reason", "")
        strict_config = PubSubConfig(
            project_id="example-gcp-portability-lab",
            allowed_topics=frozenset({"orders-outbox"}),
            allowed_subscriptions=frozenset({"orders-outbox-worker"}),
            max_delivery_attempts=5,
        )
        strict_adapter = GcpPubSubAdapter(
            strict_config,
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )
        strict_adapter.send("orders-outbox", b"body")
        for expected_delivery in range(1, 6):
            delivered = strict_adapter.receive("orders-outbox-worker")
            self.assertEqual(len(delivered), 1)
            self.assertEqual(delivered[0].delivery_count, expected_delivery)
            strict_adapter.abandon("orders-outbox-worker", delivered[0])
        with self.assertRaises(ProviderResponseError) as caught:
            strict_adapter.receive("orders-outbox-worker")
        self.assertEqual(caught.exception.status, 410)

    def test_pubsub_requires_bearer_token_and_fails_closed(self) -> None:
        token_adapter = GcpPubSubAdapter(
            self.config,
            token_provider=FakeTokenProvider(token_type="MAC"),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            token_adapter.receive("orders-outbox-worker")
        self.assertEqual(caught.exception.status, 401)
        expired_adapter = GcpPubSubAdapter(
            self.config,
            token_provider=FakeTokenProvider(expires_delta_seconds=-1),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            expired_adapter.send("orders-outbox", b"body")
        self.assertEqual(caught.exception.status, 401)
        blocked_adapter = GcpPubSubAdapter(
            self.config,
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.send("orders-outbox", b"body")
        blocked_adapter = GcpPubSubAdapter(
            self.config,
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.receive("orders-outbox-worker")


class ObservabilityContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.envelopes: list[Mapping[str, Any]] = []
        sink = self

        class RecordingSink:
            def emit(self, envelope: Mapping[str, Any]) -> None:
                sink.envelopes.append(envelope)

        self.recording_sink = RecordingSink()
        self.adapter = CloudMonitoringObservabilityAdapter(
            project_id="example-gcp-portability-lab",
            service_name="order-service",
            notification_channel="projects/example-gcp-portability-lab/notificationChannels/1234567890",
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
        self.assertEqual(envelope["provider"], "gcp-cloud-monitoring")
        self.assertEqual(envelope["cloud.provider"], "gcp")
        self.assertEqual(envelope["cloud.platform"], "gcp_cloud_monitoring")
        self.assertEqual(envelope["gcp.project_id"], "example-gcp-portability-lab")
        self.assertEqual(envelope["service.name"], "order-service")
        self.assertEqual(envelope["deployment.environment"], "gcp-dev")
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
            CloudMonitoringObservabilityAdapter(
                project_id="example-gcp-portability-lab",
                service_name="order-service",
                notification_channel="projects/example-gcp-portability-lab/notificationChannels/1234567890",
                sink=self.recording_sink,
                environment="production",
            )
        with self.assertRaises(AdapterValidationError):
            CloudMonitoringObservabilityAdapter(
                project_id="Bad Project",
                service_name="order-service",
                notification_channel="projects/example-gcp-portability-lab/notificationChannels/1234567890",
                sink=self.recording_sink,
            )
        with self.assertRaises(AdapterValidationError):
            CloudMonitoringObservabilityAdapter(
                project_id="example-gcp-portability-lab",
                service_name="order-service",
                notification_channel="projects/example-gcp-portability-lab/notificationChannels/1234567890",
                sink=None,
            )


class ContractFixtureAndTerraformStaticTests(unittest.TestCase):
    def test_contract_fixture_is_honest_and_complete(self) -> None:
        fixture_path = PROJECT_ROOT / "fixtures" / "gcp_portability_contract.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        self.assertEqual(fixture["schema_version"], 1)
        self.assertEqual(fixture["reference"], "54")
        self.assertEqual(fixture["provider"], "gcp")
        self.assertEqual(fixture["environment"], "gcp-dev")
        status = fixture["status"]
        self.assertEqual(status["local_offline_validation"], "IMPLEMENTED_AND_EXECUTED")
        self.assertEqual(status["cloud_actions"], "NOT EXECUTED")
        self.assertFalse(status["cloud_verified"])
        self.assertFalse(status["feature_parity_claimed"])
        self.assertFalse(status["cross_cloud_equivalence_claimed"])
        self.assertFalse(status["zero_cost_claimed"])
        self.assertEqual(fixture["terraform"]["state_key"], "env/gcp-dev/terraform.tfstate")
        self.assertEqual(fixture["terraform"]["provider_version"], "8.2.0")
        self.assertEqual(fixture["terraform"]["vpc_cidr"], "10.54.0.0/16")
        self.assertNotIn("env/gcp-dev/terraform.tfstate", fixture["terraform"]["isolated_from_state_keys"])
        self.assertTrue(
            {"env/aws-dev/terraform.tfstate", "env/azure-dev/terraform.tfstate", "bootstrap/terraform.tfstate"}
            <= set(fixture["terraform"]["isolated_from_state_keys"])
        )
        self.assertTrue({"10.20.0.0/16", "10.52.0.0/16", "10.53.0.0/16"} <= set(fixture["terraform"]["isolated_from_cidrs"]))
        self.assertEqual(
            set(fixture["capabilities"]),
            {"storage", "messaging", "identity", "observability", "relational"},
        )
        for capability_name, capability in fixture["capabilities"].items():
            with self.subTest(capability=capability_name):
                self.assertTrue(capability["aws_reference"])
                self.assertTrue(capability["gcp_candidate"])
                self.assertTrue(capability["terraform_resources"])
                self.assertGreaterEqual(len(capability["non_equivalences"]), 3)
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
        root = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform" / "environments" / "gcp-dev"
        required_files = {
            ".terraform.lock.hcl",
            "README.md",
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
            "terraform.tfvars.example",
            "tests/gcp_plan.tftest.hcl",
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
        self.assertIn('source  = "hashicorp/google"', versions)
        self.assertIn('version = "= 8.2.0"', versions)
        lock = text(".terraform.lock.hcl")
        self.assertIn('version     = "8.2.0"', lock)
        self.assertIn("registry.terraform.io/hashicorp/google", lock)
        self.assertGreaterEqual(lock.count("zh:"), 8)
        self.assertIn("h1:", lock)

        providers = text("providers.tf")
        self.assertIn("project = var.project_id", providers)
        self.assertIn("region  = var.region", providers)
        self.assertNotIn("credentials", providers)
        self.assertNotIn("private_key", providers)
        backend = text("backend.tf")
        self.assertIn('backend "gcs"', backend)
        self.assertIn('prefix = "env/gcp-dev/terraform.tfstate"', backend)
        self.assertNotIn("env/aws-dev/terraform.tfstate", backend)
        self.assertNotIn("env/azure-dev/terraform.tfstate", backend)
        backend_example = text("backend.hcl.example")
        self.assertIn("bucket", backend_example)
        self.assertIn("prefix", backend_example)
        self.assertIn("env/gcp-dev/terraform.tfstate", backend_example)
        self.assertTrue(all(line.startswith("#") or "=" in line for line in backend_example.splitlines() if line.strip()))

        variables = text("variables.tf")
        for required_pattern in (
            'var.environment == "gcp-dev"',
            'var.data_class == "synthetic"',
            'contains(["us-central1", "us-east1", "us-west1", "europe-west1", "europe-west4"], var.region)',
            "var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 100",
            "var.sql_disk_size_gb >= 10 && var.sql_disk_size_gb <= 128",
            "length(distinct(var.database_names)) == length(var.database_names)",
            'contains(["db-f1-micro", "db-g1-small"], var.sql_tier)',
            '!contains(["10.20.0.0/16", "10.52.0.0/16", "10.53.0.0/16"], var.vpc_cidr)',
        ):
            self.assertIn(required_pattern, variables)

        locals_text = text("locals.tf")
        for label_key in ("env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center", "track"):
            self.assertIn(label_key, locals_text)
        self.assertIn('iac-owner   = "terraform-gcp"', locals_text)
        self.assertIn('storage_public_access_prevention', locals_text)
        self.assertIn('"enforced"', locals_text)
        self.assertIn("storage_uniform_bucket_level_access = true", locals_text)
        self.assertIn("cloud_sql_public_ip_enabled         = false", locals_text)
        self.assertIn("cloud_sql_private_network_enabled   = true", locals_text)
        self.assertIn("cloudsql_iam_auth_enabled           = true", locals_text)

        network = text("network.tf")
        for pattern in (
            'resource "google_project_service" "required"',
            'resource "google_compute_network" "this"',
            "auto_create_subnetworks         = false",
            "delete_default_routes_on_create = true",
            "private_ip_google_access = true",
            'purpose       = "VPC_PEERING"',
            "servicenetworking.googleapis.com",
            'resource "google_compute_firewall" "allow_private_services"',
            'resource "google_compute_firewall" "deny_internet_ingress"',
            'source_ranges = ["0.0.0.0/0"]',
            'protocol = "all"',
        ):
            self.assertIn(pattern, network)

        data = text("data.tf")
        for pattern in (
            'public_access_prevention    = local.guardrails.storage_public_access_prevention',
            'uniform_bucket_level_access = local.guardrails.storage_uniform_bucket_level_access',
            'versioning {',
            'lifecycle_rule {',
            'resource "google_sql_database_instance" "this"',
            'edition                     = "ENTERPRISE"',
            'ipv4_enabled                                  = local.guardrails.cloud_sql_public_ip_enabled',
            'private_network                               = google_compute_network.this.id',
            'ssl_mode                                      = "ENCRYPTED_ONLY"',
            'name  = "cloudsql_iam_authentication"',
            'value = "on"',
            'resource "google_sql_user" "sql_admin"',
            'type     = "CLOUD_IAM_USER"',
            'resource "google_sql_database" "service"',
            'for_each = toset(var.database_names)',
        ):
            self.assertIn(pattern, data)
        self.assertNotIn("password =", data)
        self.assertNotIn("administrator_password", data)

        messaging = text("messaging.tf")
        for pattern in (
            'name                       = "orders-outbox"',
            'name                       = "notifications-dispatch"',
            'name                       = "ecommerce-events"',
            'name                       = "orders-outbox-worker"',
            'name                       = "notifications-dispatch-worker"',
            'name                       = "catalog-projection"',
            'name                       = "order-audit"',
            "dead_letter_policy {",
            "max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts",
            'enforce_in_transit          = true',
        ):
            self.assertIn(pattern, messaging)

        identity = text("identity.tf")
        self.assertIn('resource "google_service_account" "service"', identity)
        self.assertIn('resource "google_service_account" "deployment"', identity)
        self.assertIn('resource "google_iam_workload_identity_pool" "github"', identity)
        self.assertIn('resource "google_iam_workload_identity_pool_provider" "github"', identity)
        self.assertIn('issuer_uri        = "https://token.actions.githubusercontent.com"', identity)
        self.assertIn("attribute_condition", identity)
        self.assertIn('role               = "roles/iam.workloadIdentityUser"', identity)
        self.assertIn('role    = "roles/monitoring.metricWriter"', identity)
        self.assertIn('role    = "roles/logging.logWriter"', identity)
        self.assertIn('role    = "roles/cloudsql.client"', identity)
        self.assertIn('role    = "roles/viewer"', identity)
        self.assertIn('role    = "roles/pubsub.publisher"', identity)
        self.assertIn('role         = "roles/pubsub.subscriber"', identity)
        self.assertIn('role   = "roles/storage.objectAdmin"', identity)
        self.assertNotIn("google_service_account_key", identity)
        self.assertNotIn("Owner", identity)
        self.assertNotIn("Editor", identity)

        observability = text("observability.tf")
        self.assertIn('resource "google_monitoring_notification_channel" "email"', observability)
        self.assertEqual(observability.count('resource "google_monitoring_alert_policy"'), 3)
        self.assertIn('resource "google_billing_budget" "monthly"', observability)
        self.assertIn('threshold_percent = 0.5', observability)
        self.assertIn('threshold_percent = 1.0', observability)
        self.assertIn('calendar_period = "MONTH"', observability)

        outputs = text("outputs.tf")
        self.assertIn('output "private_networking_only"', outputs)
        self.assertIn('output "role_assignment_count"', outputs)
        self.assertIn('output "wif_binding_count"', outputs)
        self.assertIn('output "metric_alert_count"', outputs)
        test_hcl = text("tests/gcp_plan.tftest.hcl")
        self.assertIn('mock_provider "google" {}', test_hcl)
        self.assertEqual(test_hcl.count("\nrun \""), 13)
        self.assertIn("expect_failures = [var.environment]", test_hcl)
        self.assertIn("expect_failures = [var.monthly_budget_usd]", test_hcl)
        self.assertIn("expect_failures = [var.billing_account_id]", test_hcl)


if __name__ == "__main__":
    unittest.main()
````


## Local validation evidence

All commands below were executed locally/offline on 2026-12-18 on the workspace root (unless a command says documented-only/NOT EXECUTED). Prepared provider data directory `/tmp/gcp-provider-data` was used through `GCP_PROVIDER_DATA_DIR` so Terraform never wrote `.terraform` into the repository and made no GCP API call. No GCP/AWS/Azure credentials, ADC file, project, billing account, `gcloud` CLI login or remote backend were used.

| Check | Actual command | Actual local result | Cloud actions |
|---|---|---|---|
| Tool versions | `python3 --version`; `terraform version` | Python `3.12.12`; Terraform `v1.17.2` on `darwin_arm64` | None |
| One-shot offline gate | `GCP_PROVIDER_DATA_DIR=/tmp/gcp-provider-data bash 04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/run-local-validation.sh` | Exit `0`; all 8 stages passed (format/scan/tests/Terraform offline/gates/fixture/fail-closed/doc+map); see final run record below | **NOT EXECUTED** |
| Python contract/static tests | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/gcp-portability/tests -p 'test_*.py' -v` | `Ran 17 tests ... OK` (metadata server, GCS, Pub/Sub, observability, fixture/Terraform static tests) | None |
| Project scanner | `python3 04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/scan_project.py` | `GCP SLICE SCAN PASSED: scanned 26 text files; no hardcoded secrets, state/plan/secret files, task markers or suppressions found.` | None |
| Terraform format | `terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev fmt -check -recursive` | Exit `0`, no formatting diff | None |
| Terraform offline init/validate/test | `TF_DATA_DIR=<temp> terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev init -backend=false -input=false -lockfile=readonly -no-color`, `validate -no-color`, `test -no-color` | Init with `-backend=false` reusing pinned google 8.2.0; `Success! The configuration is valid.`; `Success! 13 passed, 0 failed.` | **NOT EXECUTED** (no backend, plan or apply) |
| Existing Terraform structure gate | `python3 05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py` | Passed unchanged: 14 AWS modules/versions/README/lockfiles/backend/tags/validation/order/tests/no state-plan-secrets | None |
| Existing secret-scan gates | `python3 04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py --root 05_INFRASTRUCTURE/terraform/environments/gcp-dev`; same on `platform/gcp-portability` | Both roots passed secret scan (no private keys/tokens/state files) | None |
| Fixture/port/fail-closed checks | Runner stages 6–7 (imports provider-neutral ports, validates fixture honesty, calls default metadata/GCS/Pub/Sub transports) | Contract fixture/ports passed; default metadata-server, GCS HTTP and Pub/Sub broker transports each raised `CloudExecutionBlocked`; no cloud call | **NOT EXECUTED** |
| Exact documentation validator | `python3 04_APPLICATION/ecommerce-platform/platform/gcp-portability/scripts/verify_reference_54.py` | `REFERENCE 54 VALIDATION PASSED: 27/27 exact full-file sections, 10 numbered Mermaid diagrams, fixture honesty/non-equivalences, Terraform isolation/private/IAM/OIDC guardrails, no state/plan/cache residue, turn record at end, map row 54/rows 53/52/51/51A preserved and pointer 55.` and `Service map table-width check: 0 errors.` | None |
| Mermaid render | `/opt/homebrew/bin/mmdc -i <temp-diagram>.mmd -o <temp>.svg` for each of 10 blocks in temporary directory | `10/10` diagrams rendered without parse errors; temp output removed | None |
| Residue check | `find`/`git status` checks for caches, `.terraform`, `.tfstate`, `.tfplan`, `terraform.tfvars`, `backend.hcl`, credential files | No residue in GCP root/package; `__pycache__` removed; no secret/state file in repo | None |

**Final local runner output (actual 2026-12-18 run, abbreviated to key result lines):**

```text
[1/8] Compiling Python sources, checking shell syntax and Terraform formatting...
Python syntax compiled without bytecode writes for 7 files.
[2/8] Scanning package and GCP Terraform root for secrets, markers, suppressions and residue...
GCP SLICE SCAN PASSED: scanned 26 text files; no hardcoded secrets, state/plan/secret files, task markers or suppressions found.
[3/8] Running offline adapter contract and static guardrail tests...
Ran 17 tests in 0.004s
OK
[4/8] Running offline Terraform init(-backend=false), validate and mock-provider tests...
Using pre-populated provider data directory from GCP_PROVIDER_DATA_DIR.
Initializing provider plugins...
- Reusing version 8.2.0 of hashicorp/google from the dependency lock file
- Using previously-installed hashicorp/google v8.2.0
Terraform has been successfully initialized!
Success! The configuration is valid.
tests/gcp_plan.tftest.hcl... in progress
  run "default_plan_is_private_iam_only_and_budget_guarded"... pass
  run "approved_sizing_override_stays_bounded"... pass
  run "reject_non_gcp_dev_environment"... pass
  run "reject_non_synthetic_data_class"... pass
  run "reject_unapproved_region"... pass
  run "reject_budget_above_hard_cap"... pass
  run "reject_unapproved_sql_tier"... pass
  run "reject_overlapping_or_public_vpc_cidr"... pass
  run "reject_duplicate_or_invalid_database_names"... pass
  run "reject_broad_github_repository"... pass
  run "reject_invalid_expiry_format"... pass
  run "reject_malformed_admin_email"... pass
  run "reject_malformed_billing_account"... pass
tests/gcp_plan.tftest.hcl... pass
Success! 13 passed, 0 failed.
[5/8] Running existing offline Terraform structure and secret-scan compatibility gates...
OK: reference 49 Terraform structure validated: 14 modules with versions/README contract, pinned aws 6.75.0 lockfiles, encrypted/locked S3 backend, 7 common tags, validation blocks, 14-module order, 9 env + 3 bootstrap tests, no state/plan/tfvars/secret files
OK: secret-scan canary self-test detected fake private key, Vault token and tfstate
OK: secret scan passed for .../environments/gcp-dev (no private keys, high-entropy Vault/AWS/GitHub/Slack tokens, or Terraform state files)
OK: secret scan passed for .../platform/gcp-portability (no private keys, high-entropy Vault/AWS/GitHub/Slack tokens, or Terraform state files)
[6/8] Checking portable contracts remain provider-neutral and non-equivalences are documented...
Contract fixture and provider-neutral ports passed; adapters are imported with no cloud calls.
[7/8] Proving default GCP transports fail closed with no injected local transport...
Fail-closed guard checks passed: metadata-server default transport, gcs default HTTP transport, pubsub default broker transport; no GCP API call was made.
[8/8] Validating reference 54 exact file sections, diagrams, residue and service map...
Service map table-width check: 0 errors.
REFERENCE 54 VALIDATION PASSED: 27/27 exact full-file sections, 10 numbered Mermaid diagrams, fixture honesty/non-equivalences, Terraform isolation/private/IAM/OIDC guardrails, no state/plan/cache residue, turn record at end, map row 54/rows 53/52/51/51A preserved and pointer 55.
LOCAL VALIDATION PASSED: ...
```

The runner output above is the local evidence; **none of the cloud-only procedure rows are executed**. No GCP `terraform plan`/`apply`/`destroy`, remote GCS backend initialization, project/billing login, GCP REST call, runtime smoke, alert firing or residual inventory was performed.

## Warnings, limitations and honest gap register

| # | Gap / warning | What is true now | Risk if ignored | Required action before any production/cloud claim |
|---:|---|---|---|---|
| 1 | Cloud execution absent | Every GCP action is `NOT EXECUTED`; no project/billing account/ADC/backend/plan/apply/destroy/runtime smoke/residual exists. | Fake cloud proof, surprise spend or unreviewed resource creation. | Complete serial approval/backend/plan/apply/smoke/teardown steps with real output and explicit human approval. |
| 2 | Mock tests are not a GCP plan | Terraform `validate` and 13 mock-provider tests prove HCL/schema/validator/guardrail behavior only. | API enablement latency, project quotas, region/tier availability, IAM propagation, private service access or provider bugs appear only in a real plan/apply. | Run approved `terraform plan` review and, later, approved apply; capture actual plan/resource evidence. |
| 3 | Adapter wire contracts are candidates | GCS XML-style operations/statuses, metadata-server token shape, Pub/Sub pull/ack/modack transport and Cloud Monitoring alert filter mapping were tested only against local fake transports. | Real SDK/API mismatch or authentication/channel differences. | Implement/inject an approved real transport in an approved private workload and execute synthetic smoke tests; do not claim wire compatibility before that. |
| 4 | No runtime wiring | Java/Gradle services, Compose, BFF, Keycloak and runtime configs were not changed; no real Google Cloud SDK client is bundled. | Learner may think services already run on GCP. | A separate approved slice must wire adapters/config/drivers and test the runtime path end to end. |
| 5 | Relational adapter and DB users gap | Terraform maps Cloud SQL databases, IAM auth flag and an IAM admin user but no GCP SQL driver/config adapter and no workload IAM database users/grants for the four service accounts. | Database connectivity, Flyway, SSL/connector and IAM auth integration untested on GCP. | Verify JDBC/Cloud SQL connector/SSL/IAM token auth, role grants, extensions, migrations and connection limits in an approved lab. |
| 6 | No service parity | S3, SQS/SNS, IAM, CloudWatch/X-Ray and RDS/Aurora semantics differ from Cloud Storage, Pub/Sub, Cloud IAM/WIF, Cloud Monitoring/Trace and Cloud SQL for PostgreSQL. | Copying AWS assumptions or claiming feature parity leads to wrong behavior/cost. | Treat every mapping as candidate; read fixture non-equivalences; re-scope each service contract separately. |
| 7 | GCS backend prefix semantics | `backend.tf` uses `prefix = "env/gcp-dev/terraform.tfstate"`; GCS backend may append `/default.tfstate` to the object path. | State object may not be at the exact logical path if the bucket bootstrap assumes a literal object key. | Confirm real object key behavior during approved state bootstrap and record it before apply/teardown. |
| 8 | Telemetry/export scope | Adapter sanitizes attributes passed through `CloudMonitoringObservabilityAdapter`; it cannot sanitize arbitrary application log bodies/headers outside the adapter. Cloud Monitoring public API/OTel export is not configured locally. | Sensitive data could leak via other telemetry paths or raw logs; Cloud Monitoring alerts may need real metric label/filter tuning. | Wire all telemetry paths through sanitization/collector policy; validate metric filters, labels, budget notification and logging retention in approved project. |
| 9 | State backend bootstrap not managed | `backend.hcl.example` documents required GCS bucket/prefix; state bucket/permissions/versioning/locking must be created/verified separately. | State could land in wrong project/bucket or be inaccessible during teardown. | Complete step 2 of serial procedure with approval, least privilege, versioning/locking/retention and isolated prefix. |
| 10 | Secrets/state git hygiene | Examples contain synthetic IDs/emails; real `backend.hcl`, `terraform.tfvars`, `.tfstate`, `.tfplan`, credential/key JSON are ignored/scanned but must never be committed. | Credential/state leakage. | Use untracked ignored local files, protected state bucket, Workload Identity Federation/approved ADC, secret scan before commit, no secret values in evidence. |
| 11 | Expiry validator incomplete | `expiry` validates `YYYY-MM-DD` shape only; it does not prove the date is in the future. | Expired cleanup date could pass Terraform checks. | Human approval must enforce a future expiry and teardown owner; add policy/check outside Terraform if required. |
| 12 | Budget is notification-only | `google_billing_budget` notifies at 50/80/100 percent; it does not stop spending, and billing lags. | Unexpected cost even if alerts/teardown run. | Treat budget as a warning only; review cost, set alerts/ownership, teardown promptly, verify billing later, never claim zero cost. |
| 13 | Teardown residue/recovery windows | GCS soft delete/versions/lifecycle, Cloud SQL backups/snapshots, Pub/Sub retained/dead-letter messages, IAM/WIF bindings, monitoring policies, budget, VPC/firewall/private service access and billing lag can persist after destroy. | Residual charges or stale identity/network records. | Run independent residual check after reviewed destroy; manually remove/review anything not owned by Terraform; never claim zero cost. |
| 14 | Provider cache/offline setup | No provider binary is committed; offline validation used prepared `/tmp/gcp-provider-data`; a fresh machine without cache may download pinned `hashicorp/google` `8.2.0` during `init -backend=false`. | Offline/air-gapped surprises or thinking provider download is a GCP call. | Pre-populate `GCP_PROVIDER_DATA_DIR`/plugin cache for air-gapped runs; verify lockfile checksums; provider download is not a GCP API call. |
| 15 | Region/SKU/role/API availability | Region allowlist, shared-core tiers, Cloud SQL `POSTGRES_*` versions, Cloud Monitoring metric filters and built-in IAM roles are candidate lab choices; API enablement and private service access peering need real project permissions. | GCP project/region may reject or price differently; IAM role/principalSet behavior or alert filters may differ. | Verify in approved project via real plan/apply/smoke; update variables/docs only through reviewed change and re-validation. |
| 16 | No cleanup of historical docs | Earlier references `01`–`53`/`51A` are preserved; only map tracker is updated. | Scope creep or accidental overwrite of validated work. | Do not edit earlier references; create future numbered references and keep turn records. |

## Cloud-only procedure (documented only, NOT EXECUTED)

> **STOP — human approval required before any GCP authentication or command.** Do not run any GCP command until a human records: approved GCP project ID and project number, billing account ID, approved region from the allowlist, monthly budget and alert email, service accounts/Workload Identity Federation and GitHub repository/environment restriction (with OIDC), separate approved GCS state bucket, permissions and `env/gcp-dev/terraform.tfstate` prefix, data classification `synthetic`, future expiry date and teardown owner, plus confirmation that agreement with any required reference 44/45/46/52 AWS primary-track gates is satisfied. No service-account key JSON, credentials, `.tfstate`, `.tfplan`, `terraform.tfvars` or `backend.hcl` may be committed to Git. **Every command in this section is NOT EXECUTED.**

### Cloud preconditions and approval gate (human-owned)

| Precondition | Required recorded value | Why it matters | Current status |
|---|---|---|---|
| GCP project/billing | Approved project ID and numeric project number, billing account ID `XXXXXX-XXXXXX-XXXXXX` | Prevents wrong-project/billing creation and enables exact budget/WIF principal sets. | **NOT EXECUTED** / not recorded |
| Region/cost | Region from `us-central1`, `us-east1`, `us-west1`, `europe-west1`, `europe-west4`; monthly budget `$1-$100`; alert email | Cost/region guardrails are in variables, but human approval controls actual spend. | **NOT EXECUTED** |
| Identity/WIF | Approved GitHub repository `owner/repo`, environment name, workload identity pool/provider, Workload Identity Federation grant, approved runtime service accounts | Avoids static key JSON and broad roles; binds deployment to restricted OIDC condition. | **NOT EXECUTED** |
| State backend | Separate GCS state bucket, IAM permissions, versioning/locking/retention; prefix/env key `env/gcp-dev/terraform.tfstate` | Keeps state isolated from AWS/Azure/bootstrap and protects state/evidence for teardown; verify actual object path if backend appends `/default.tfstate`. | **NOT EXECUTED** |
| Data/expiry/ownership | `data_class = synthetic`; future `expiry`; named teardown owner; no production/customer data | Prevents real PII/regulated data and orphaned resources. | **NOT EXECUTED** |
| Private workload smoke plan | Approved private GCP workload/identity able to reach private service access/Cloud SQL, GCS and Pub/Sub; approved OTel/Cloud Monitoring path | Needed to prove real metadata/GCS/Pub/Sub/telemetry behavior after apply. | **NOT EXECUTED** |

### Documented commands (do not run without approval)

From workspace root after approval, with `backend.hcl` and `terraform.tfvars` copied from examples into the ignored paths and replacing every example value with approved values:

```bash
export GOOGLE_CLOUD_PROJECT="<approved-project-id>"
# Use approved Application Default Credentials or Workload Identity Federation; no static
# service-account key JSON is stored in Git or tfvars.

terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev init   -backend-config=backend.hcl -input=false

terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev validate -no-color

terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev plan   -var-file=terraform.tfvars -out=gcp-dev.tfplan

# Human reviews plan summary/cost and gives typed approval for this exact plan.
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev apply gcp-dev.tfplan

# Runtime smoke prerequisites (documented only): from an approved private GCP workload,
# verify metadata-server token acquisition, GCS synthetic put/get/delete, Pub/Sub synthetic
# publish/pull/ack or dead-letter and sanitized telemetry export. No live command is executed
# here because no approved workload or real transport exists.

# Teardown only after typed teardown approval and reviewing the exact destroy plan:
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev plan   -destroy -var-file=terraform.tfvars -out=gcp-destroy.tfplan
terraform -chdir=05_INFRASTRUCTURE/terraform/environments/gcp-dev apply gcp-destroy.tfplan
```

### Exact cloud-only sequence (documented only; NOT EXECUTED)

| Step | Cloud-only action | Expected evidence if later approved | Status |
|---:|---|---|---|
| 1 | Record human approval for project ID/number, billing account, region, budget, identity, expiry, teardown owner and relevant AWS primary-track gates. | Approval record reference/date, redacted values. | **NOT EXECUTED** |
| 2 | Separately bootstrap/verify approved GCS state bucket, permissions, versioning/locking and `env/gcp-dev/terraform.tfstate` prefix. | Backend bucket/prefix and actual object-path confirmation; no credentials committed. | **NOT EXECUTED** |
| 3 | Copy ignored examples to `backend.hcl` and `terraform.tfvars`; replace with approved values; verify Git cleanliness. | `git status` shows no ignored secrets/state; variable summary matches allowlists. | **NOT EXECUTED** |
| 4 | Run `terraform init -backend-config=backend.hcl -input=false` and `validate`. | Backend initialized with isolated state prefix/provider 8.2.0; validation success. | **NOT EXECUTED** |
| 5 | Run `terraform plan -var-file=terraform.tfvars -out=gcp-dev.tfplan`; review resource details, plan digest, cost estimate and budget. | Saved plan summary/digest and cost review; no unexpected public exposure or broad roles. | **NOT EXECUTED** |
| 6 | Obtain typed approval for exact reviewed plan; apply only `gcp-dev.tfplan`. | Apply exit 0/output digest; actual resource inventory. | **NOT EXECUTED** |
| 7 | From approved private workload, run synthetic metadata/GCS/Pub/Sub/telemetry smoke checks; do not print tokens/keys or use real PII/customer data. | Smoke results and limitations (including candidate wire/adapters and API/OTel exceptions). | **NOT EXECUTED** |
| 8 | Produce destroy plan, require typed teardown approval, apply only reviewed destroy plan; preserve state bucket/evidence. | Destroy output digest/date; state/evidence preserved. | **NOT EXECUTED** |
| 9 | Run independent residual check for GCS objects/versions/soft delete, Cloud SQL backups/snapshots, Pub/Sub retained/dead-letter messages, IAM/WIF, monitoring policies, budget, VPC/firewall/private service access, resource labels and billing lag. | Residual report naming owner/expected billing/manual action; **zero cost never claimed**. | **NOT EXECUTED** |
| 10 | Update this specific reference `.md` and `SERVICE_REFERENCE_MAP.md` with real executed evidence only after steps exist; keep all other cloud rows `NOT EXECUTED` until proven. | Updated truthful evidence section/status; no fake claims. | **NOT EXECUTED** |

The commands above are documentation only and intentionally **not executed by local validation**. Real GCP behavior, costs and residual windows remain unverified until explicit approval and actual execution. The canonical next numbered local reference after this locally validated slice is `55` (performance/load/high-throughput CRUD/stress test), while reference `54` cloud application remains approval-gated behind the serial procedure above.

## Turn record / chat transcript

### Learner request / task (reference 54 continuation and future-apply requirement)

```text
do the same for next

Continue strict numbered order at reference 54 after reference 53: complete the Multi-Cloud GCP Portability slice locally/offline, preserving references 01–53 and optional 51A; implement provider-native GCP Terraform root/state and candidate adapters/contract tests for Cloud SQL, Cloud Storage, Pub/Sub, Cloud IAM/Workload Identity Federation and Cloud Monitoring/Logging; document non-equivalences; do not execute any cloud action without explicit approval; validate locally/offline and update the service reference map only after real local validation. Prepare the full serial apply sequence so that later, after AWS setup, the learner can ask to apply and it will be validated/tested and documented in this specific .md file.
```

### Assistant final response (preserved)

- Completed reference `54` locally/offline only: added the provider-native `hashicorp/google` `8.2.0` Terraform root under `05_INFRASTRUCTURE/terraform/environments/gcp-dev/` with independent GCS state prefix (`env/gcp-dev/terraform.tfstate`), isolated VPC `10.54.0.0/16`, private service access range `10.54.0.0/24` and services subnet `10.54.1.0/24`, private-IP IAM-auth Cloud SQL for PostgreSQL, private uniform-access Cloud Storage buckets with public access prevention/versioning/soft delete/lifecycle, Pub/Sub topics/DLQ topics/subscriptions with bounded ack deadlines and dead-letter policies, four service accounts plus deployment service account with GitHub OIDC Workload Identity Federation and 15 scoped IAM role bindings, Cloud Monitoring email channel/three candidate alerts/monthly billing budget; no credentials, key JSON, state, plans, tfvars or backend.hcl are committed.
- Added `platform/gcp-portability/` with provider-neutral ports plus candidate `GcpMetadataTokenProvider` (fixed `metadata.google.internal` endpoint, `Metadata-Flavor: Google`), `GcsObjectStorageAdapter`, `GcpPubSubAdapter` and `CloudMonitoringObservabilityAdapter`, all behind injected fake transports or fail-closed default transports; fixture records candidate mapping, non-equivalences, state isolation and six `NOT EXECUTED` cloud-only procedures.
- Executed locally/offline with Python `3.12.12` and Terraform `1.17.2`: 17 Python stdlib contract/static tests OK; `terraform fmt -check -recursive` clean; offline `init -backend=false` with temporary `TF_DATA_DIR`; `validate` valid; `terraform test` with `mock_provider "google" {}` returned `Success! 13 passed, 0 failed.`; scanner clean (26 text files); existing structure/secret gates passed; fail-closed metadata/GCS/Pub/Sub defaults raised `CloudExecutionBlocked`; reference validator confirmed 27/27 exact full-file sections, 10/10 numbered Mermaid diagrams, map row `54`/pointer `55`, table widths 0 errors; 10/10 Mermaid diagrams rendered via `mmdc`; caches/temp residue removed.
- **NOT EXECUTED:** every GCP action (project/billing login, ADC/workload identity, state bucket bootstrap, backend init, plan, apply, destroy, runtime metadata/GCS/Pub/Sub/telemetry smoke, alerts/budget firing, residual inventory) and every AWS/Azure cloud call. No cloud resource, credential or cost was created. No feature parity, cross-cloud equivalence, SLA or zero cost is claimed.
- Updated `SERVICE_REFERENCE_MAP.md` tracker/progress/queue/log/evidence and canonical pointer to reference `55` while preserving rows `01`–`53`/optional `51A`. Future application will follow doc 54's serial approval → separate GCS state bucket/prefix → untracked inputs → init → plan/cost review → typed apply approval → apply reviewed plan → private synthetic metadata/GCS/Pub/Sub/telemetry smoke → evidence → destroy plan/typed approval → destroy → residual process, with real execution output recorded in doc 54 only after it exists.
