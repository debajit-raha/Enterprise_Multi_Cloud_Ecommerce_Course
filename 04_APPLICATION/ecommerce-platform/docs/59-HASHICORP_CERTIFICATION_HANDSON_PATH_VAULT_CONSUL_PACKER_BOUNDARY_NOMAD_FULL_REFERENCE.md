# 59 — HashiCorp Certification Hands-On Path: Vault, Consul, Packer, Boundary and Nomad Full Reference

> **Reference order:** numbered reference `59` in strict canonical order immediately after reference `58`; references `01`–`58` and optional non-numbered extension `51A` remain preserved.
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md`
> **Service/scope:** HashiCorp certification-oriented hands-on path mapped to official practice domains for Vault (dev/server, auth methods, least-privilege policies, KV v2, database secrets engine dynamic credentials, leases, revocation, audit devices, seal/unseal concepts), Consul (service registration, HTTP health checks, non-secret KV, ACLs, default-deny intentions, optional Connect mesh/mTLS concepts), Packer (HCL2 immutable EC2 AMI template, inspect/format/validate, tags, checksums, manifest, scan contract), Boundary (controller/worker, targets, Vault credential brokering, bounded operator sessions) and Nomad (comparison-only scheduler/job lab).
> **Decision answer:** **ECS Fargate remains the primary runtime. Vault reference `43` remains the only secret manager. Consul KV is non-secret discovery/config data only. Packer builds immutable EC2-hosted component AMIs only and never ECS Fargate images. Boundary is advanced operator access with Vault credential brokering only and never application OIDC/JWT authentication. Nomad is comparison-only and adopting it as primary runtime requires a new ADR. Official HashiCorp exam versions, domain weights and product versions must be verified before study or any lab execution.**
> **Environments:** local/offline validation with Python `3.12.12` and Terraform `1.17.2`, plus one disposable local Docker drill for pinned Vault `2.2.2` and pinned PostgreSQL `18.7` on 2026-12-20; no other HashiCorp product binary, Packer build, AWS credential, cloud API or paid resource was executed. **The Vault drill was EXECUTED locally and torn down; Consul, Packer, Boundary and Nomad runtime drills, Packer build/scan, Terraform real plan/apply/destroy and all cloud actions are NOT EXECUTED.**
> **Document status:** **LOCAL/OFFLINE HANDS-ON PATH ARTIFACTS CREATED AND VALIDATED, AND ONE LOCAL VAULT DRILL EXECUTED AND TORN DOWN, ON 2026-12-20.** The validator passed **2380 checks** with 0 errors; **25/25** unsafe lab mutations and **6/6** Terraform integration mutations were rejected; **13 tests** passed; the scanner checked **59 text files** clean; five read-only drill plans emit explicit `NOT EXECUTED` (their planner status); the Vault drill was executed locally with real redacted evidence below and its teardown/residual checks were clean; existing Terraform structure and secret-scan gates passed; reference verifier matched **33/33 exact full-file sections**, **10 numbered Mermaid diagrams**, map row `59`, preserved rows `58`–`51A`, pointer `60`, and table widths 0 errors. **No cloud apply/verify/teardown was executed; Consul, Packer, Boundary and Nomad runtime, Packer build/scan and Terraform real plan/apply/destroy remain NOT EXECUTED.**
> **Applied in actual repository:** **LOCAL CONFIGS, DRILL CATALOG/PLANS, VALIDATOR, SCANNER, PLANNER, RUNNER, TESTS, README, REFERENCE VERIFIER AND THIS DOCUMENT CREATED AND LOCALLY/OFFLINE VALIDATED; ONE DISPOSABLE VAULT + POSTGRESQL LOCAL DRILL EXECUTED AND REMOVED ON 2026-12-20; NO OTHER DOCKER CONTAINER, HASHICORP PRODUCT BINARY, PACKER BUILD, TERRAFORM ROOT/MODULE, CLOUD RESOURCE OR CLOUD COST WAS CREATED.**
> **Predecessor reference:** `58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md` (local/offline ecosystem configs, four Terraform modules, isolated lab root and 8 mock tests; all product/cloud actions NOT EXECUTED).
> **Vault predecessor:** `43-HASHICORP_VAULT_SECRETS_DYNAMIC_DB_CREDENTIALS_SLICE_FULL_REFERENCE.md` (applied local Vault secrets lab; cloud Vault remains approval-gated).
> **Canonical successor in numbered queue:** `60-SYSTEM_DESIGN_PUBLIC_PRIVATE_RATE_LIMITING_AUTOSCALING_RESILIENCE_LAB_FULL_REFERENCE.md` (reference `60`, not yet created).
> **Governing boundaries:** `02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md`, `02_ARCHITECTURE/adr/ADR-0021-hashicorp-ecosystem.md`, `04_APPLICATION/ecommerce-platform/platform/vault/CLOUD_VAULT_LAB.md`.
> **Future lab/apply instruction:** the Vault drill was executed on 2026-12-20 with real redacted evidence below; for Consul, Packer, Boundary, Nomad or any cloud step, follow the official-source verification → approval/time-box/budget/owner → loopback-only disposable local lab → step verification → negative/failure/revocation drills → lease/token/session revocation → teardown → residual check procedure in this document. Execute and capture real redacted output, and update this specific `.md` plus map row `59` only after real execution. Consul, Packer, Boundary and Nomad runtime and all cloud lines remain **NOT EXECUTED** until then.

## Clear classification

- **IMPLEMENTED AND VALIDATED LOCALLY/OFFLINE IN THIS SLICE:**
  - Certification catalog `catalog/certification-map.json` covering Vault, Consul, Packer, Boundary and Nomad practice domains, runtime boundaries, forbidden claims, official URL list, required official-source verification with `exam_versions_claimed: false` and module integration points.
  - Vault local contracts: least-privilege `order-service-readonly.hcl` and `payment-service-isolated.hcl` policies with exact paths and explicit denies, database secrets engine config drill, bounded-TTL dynamic roles with creation/revocation statements for separate synthetic tables, and file audit device with `log_raw: "false"` and `hmac_accessor: "true"`.
  - Consul local contracts: loopback server with ACL default deny, local script checks disabled, UI disabled, optional Connect block; synthetic service registration and `/health/ready` HTTP check; non-secret KV feature flags only; default-deny intentions allowing only `ecom-cert-order`.
  - Packer local contracts: pinned `amazon` plugin `= 1.8.4`, source AMI/base checksum validation, three archive SHA-256 inputs, KMS/encrypted boot/IMDSv2/no public IP/common tags/manifest post-processor, checksum-verified binary installer with disabled-by-default units, and explicit EC2-only/never-Fargate boundary.
  - Boundary local contracts: controller/worker candidate configs with HTTPS Vault address and `env://` references only, synthetic loopback TCP target with 300-second session cap, and `vault-generic` credential library brokering `database/creds/cert-order-readonly`; explicit `not_application_auth: true` and OIDC/JWT unchanged.
  - Nomad local contracts: comparison-only loopback server/client with ACL blocks, synthetic probe job pinned to the Python image digest; ECS Fargate primary-runtime and new-ADR boundary preserved.
  - Five drill plans `drills/<product>.json` with prerequisites, practice domains, local Docker/CLI commands, UI/CLI navigation, at least two negative/failure drills, revocation/teardown and residual checks, explicit `status: NOT EXECUTED`, `local_only: true`, bounded time-box and `VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY`. The Vault drill plan was separately executed in a disposable local lab on 2026-12-20 (runtime evidence below); the read-only planner still prints `NOT EXECUTED` because it never executes commands.
  - Validator `validate_certification_lab.py`, scanner `scan_project.py`, read-only planner `plan_drills.py`, eight-stage runner `run-local-validation.sh`, 13 unit/unsafe-mutation tests, reference verifier `verify_reference_59.py`, README and this document with 33 exact full-file sections and 10 numbered high-contrast Mermaid diagrams.
- **EXECUTED LOCALLY/OFFLINE (proven):**
  - Python `3.12.12` compiled 5 Python files and `bash -n` validated the shell scripts; `terraform -chdir=05_INFRASTRUCTURE/terraform fmt -check -recursive` exited 0 and no Terraform files were added for reference `59`.
  - `validate_certification_lab.py` returned `passed: true`, **2380 checks**, 0 errors, with `product_binaries_executed: NOT EXECUTED`, `docker_drills_executed: NOT EXECUTED`, `packer_build_executed: NOT EXECUTED`, `cloud_actions: NOT EXECUTED`.
  - Mutation self-tests: **25/25** unsafe lab mutations rejected and **6/6** unsafe Terraform integration mutations rejected, including `modules/hashicorp-vault` creation rejection.
  - `python3 -m unittest discover -s .../tests -p 'test_*.py' -v`: **Ran 13 tests ... OK**.
  - `plan_drills.py` printed all five product plans with explicit `NOT EXECUTED` and `execution_performed: false`; no command was executed.
  - `scan_project.py`: **59 text files scanned clean**; existing `verify_secrets_scan.py` gates passed for the lab, four preserved integration modules and isolated lab root; existing `verify_terraform_structure.py` passed and preserved all 14 previously validated modules; no cache/state/plan/tfvars/backend/manifest/log residue exists.
  - `verify_reference_59.py`: **33/33 exact full-file sections**, 10/10 numbered Mermaid diagrams rendered, required disclosures present, map row `59`, rows `58`–`51A` preserved, pointer `60` and table widths 0 errors.
  - **Vault local runtime drill (2026-12-20, executed and torn down):** Docker client/server `28.3.3`; pinned `hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6` (`Vault v2.2.2`) and `postgres@sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328` (`PostgreSQL 18.7`) on disposable bridge network `ecom-cert-lab`; Vault CLI operations ran via `docker exec` inside the Vault container because host CLIs were absent. The run executed KV v2 versioning/metadata, least-privilege policies and 403 denials, dynamic database credentials, lease renewal/revocation with immediate invalidation, token revocation, file audit checks and teardown/residual checks. Details, fixes and limits are in "Vault local runtime evidence (EXECUTED 2026-12-20)".
- **CONSUL, PACKER, BOUNDARY, NOMAD RUNTIME AND CLOUD — NOT EXECUTED (require separate explicit approval):**
  - No Consul agent/server, Boundary controller/worker/database, Nomad server/client/job, Packer init/fmt/validate/build/scan, plugin/archive download, AMI creation or cloud API occurred. The Vault dev server and PostgreSQL drill container were the only containers started (and were removed).
  - No Vault auth-method configuration, seal/unseal, production storage, HA, TLS or auto-unseal operation occurred; Vault policy, KV v2, database engine, lease, token and audit operations were executed only in the disposable dev-mode drill.
  - No Consul ACL bootstrap/token policy, service registration, health transition, KV write/read, intention check/allow/deny or Connect/mTLS runtime test occurred.
  - No Boundary target/credential-library/session creation, Vault credential brokering, session cancel/revoke or audit verification occurred; no Nomad ACL bootstrap/job run/alloc check/stop/purge occurred.
  - No AWS/Azure/GCP credential, cloud API, Terraform real plan/apply/destroy, EC2/AMI/snapshot/IAM/KMS/SG/SSM resource or paid cost exists.
- **BRUTAL HONESTY — WHAT THIS SLICE DOES NOT PROVE:**
  - Local static config checks and unit/unsafe-mutation tests prove file structure, role boundaries, policy/document intent, bounded values, loopback-only defaults and validator negative gates only. The separate Vault dev-mode drill proves real local policy enforcement, KV v2 versioning/metadata, dynamic database credential issuance and revocation, token revocation and file audit behavior on the pinned images; it does not prove production storage, HA, seal/unseal, auto-unseal, TLS hardening, upgrades or performance.
  - Official HashiCorp exam names, current exam versions, domain weights, prerequisites, product versions, plugin versions, release archive SHA-256 values and documentation URLs were **not fetched or verified** during validation. The catalog explicitly records `official_source_verification.status: NOT EXECUTED` and `exam_versions_claimed: false`. Every drill requires `VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY`. This path is not a question dump and guarantees no exam outcome.
  - Candidate image/config versions and checksums must be verified from official sources before any approved lab. The local drills use synthetic loopback data only; `sslmode=disable` in the local loopback database drill and disabled channel TLS in the loopback Boundary drill are documented local teaching exceptions, never production recommendations.
  - Vault reference `43` remains separately applied and is not reimplemented. `05_INFRASTRUCTURE/terraform/modules/hashicorp-vault` remains **NOT CREATED** and approval-gated. The four integration modules from reference `58` (`consul`, `hashicorp-packer`, `boundary`, `nomad-lab`) and the isolated `labs/58-hashicorp-ecosystem` root are preserved, not modified or applied here, and are not wired into `environments/aws-dev`.
  - The Vault drill ran with the host `vault`, `consul`, `packer`, `boundary` and `nomad` CLIs absent; Vault operations used `docker exec` inside the pinned container. Official exam/product version verification remains `NOT EXECUTED` for every product, including Vault, and no verified pinned image or binary was available for Consul, Packer, Boundary or Nomad, so those drills were not pulled or run.
  - No feature parity, cross-cloud equivalence, PQC, managed HCP, exam-version verification, exam pass guarantee, zero cost or production-readiness claim is made. Any future cloud lab can produce billing lag; **zero cost is never claimed**.
  - Earlier references `01`–`58` and optional `51A` were not rewritten; only `SERVICE_REFERENCE_MAP.md` is updated after real local validation.
- **Removed files:** None.

## Start here

**Story in plain words (the school with five practice rooms and one real kitchen):** The school already has a permanent central kitchen (**ECS Fargate remains the primary runtime**) and one locked key safe (**Vault**, reference `43`, the only secret manager). For a certification practice week the school sets up five small practice rooms on paper and loopback only, each focused on one tool while keeping the real kitchen untouched:

1. **Vault room — the key safe drill.** Practice who may read which exactly named key, how versioned KV v2 keeps history and metadata, how the database desk issues short-lived passes directly instead of storing a standing password, how those passes are renewed or revoked, how tokens are revoked, how the audit log records access without writing raw secrets, and what seal/unseal means.
2. **Consul room — the directory and health bell.** Practice registering one synthetic service, checking its `/health/ready` endpoint, storing only non-secret feature flags in KV, forcing a default-deny ACL and service-intention rule, and reading about optional Connect mesh/mTLS without pretending a live mesh was built.
3. **Packer room — the standard door factory.** Practice checking an immutable image recipe for EC2-hosted helpers: pinned plugin, pinned base image and SHA-256 checksums, encrypted boot, KMS, IMDSv2, no public IP, common tags, manifest and a future scan gate. The factory never makes the central kitchen's Fargate lunch boxes.
4. **Boundary room — the receptionist for operators.** Practice how a privileged operator session reaches a restricted target while the receptionist asks the key safe for a short-lived database pass through environment references. The receptionist is not the customer login and never replaces OIDC/JWT application authentication.
5. **Nomad room — the borrowed scheduling office.** Read and compare how one tiny pinned-digest job would be submitted and cleaned up, while ECS Fargate stays the real scheduler. Making Nomad primary would need a new ADR.

**What was really rehearsed today:** On 2026-12-20 the school checked the offline recipes and planner, then ran the Vault room for real on disposable pinned containers. Python `3.12.12` compiled all scripts; shell syntax and Terraform formatting passed; the scanner read **59 text files** clean; the validator passed **2380 checks**; **25/25** unsafe lab mutations and **6/6** Terraform integration mutations were correctly rejected; **13 tests** passed; the planner printed five honest `NOT EXECUTED` plans; and the document verifier matched **33/33 exact file sections** and **10 numbered Mermaid diagrams**. The Vault drill then started pinned Vault 2.2.2 and PostgreSQL 18.7 on a disposable local bridge, wrote policies, KV v2 versions and dynamic database roles, issued and revoked real leases and tokens, checked 403 denials and audit redaction, and tore everything down cleanly. Two real defects were found and fixed in the process: a network flag that blocked port publishing and a database revocation statement that PostgreSQL rejected. That is real local evidence for Vault and honest local/offline evidence for the rest — nothing more.

**What did NOT happen:** The Vault drill was dev-mode and in-memory only; no production Vault server, seal/unseal flow, auth-method setup, HA, TLS hardening or auto-unseal was exercised. No Consul, Boundary, Nomad or Packer binary or container ran; no Consul ACL bootstrap, health transition, non-secret KV request, intention enforcement or Connect mTLS handshake happened; no Boundary target/session or credential brokering opened; no Nomad ACL, job or allocation ran; no Packer init/validate/build/scan, plugin/archive download or AMI/snapshot exists; no Terraform root was added or changed; no cloud API was called and no cloud cost was incurred. Official exam versions and product versions remain unverified. Any later approved lab for the remaining products needs a time-boxed window, budget/expiry tags, owner, teardown and residual checks; billing can lag and **zero cost is never claimed**.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| One locked key safe, never copied | Vault reference `43` is the only secret manager | Keeps dynamic credentials, tokens and leases audited in one place. | Secrets leak into Consul KV, scripts, images, logs or Git history. |
| Receptionist asks key safe for a visitor pass | Boundary Vault credential brokering with env references | Short-lived operator credentials only, no standing DB password. | Long-lived credentials shared manually and unaudited. |
| Receptionist is not the customer entrance | Boundary never replaces OIDC/JWT application authentication | Keeps operator access separate from customer identity. | Mixed auth path and broken application security model. |
| Directory board with health bell | Consul service registration and `/health/ready` check | Shows discovery and health separately from secrets. | Unhealthy instances keep receiving traffic; no service map. |
| Notice board holds only opening-hours notes | Consul KV non-secret feature/config flags | Stores safe configuration with explicit no-secret rule. | Passwords or tokens get stored in a non-secret KV by mistake. |
| Visitor list: one allowed guest, everyone else denied | Consul ACL default deny and default-deny intentions | Makes access explicit least privilege. | Any service or anonymous caller reads everything. |
| Optional mesh lesson with certificate notes | Connect intentions and mTLS concepts | Teaches service identity and encryption concepts. | Ignoring service-to-service security or claiming mTLS without proof. |
| Standard door factory with signed parts list | Packer immutable EC2 AMI template and checksums | Produces repeatable, tagged, scannable EC2 images only. | Hand-built mutable servers with unknown binaries and no scan. |
| Factory does not bake central-kitchen lunch boxes | Packer never builds ECS Fargate images | Keeps container registry builds separate from AMI builds. | Wrong tool used for Fargate images, confusing ownership. |
| Key safe issues dated visitor passes | Vault dynamic database roles, leases and revocation | Credentials expire quickly and can be revoked immediately. | Standing database passwords create long-lived blast radius. |
| CCTV that records who entered, not the key itself | Vault audit device with `log_raw` false and HMAC accessor | Audits access without dumping raw secrets into logs. | Secrets leak into audit logs or access is not traceable. |
| Borrowed scheduling office brochure | Nomad comparison-only comparison lab | Teaches scheduler concepts without changing runtime. | Nomad silently becomes a second primary platform without ADR. |
| Practice on paper vs real factory run | Offline validation vs approval-gated Docker/product/cloud execution | Local evidence proves structure and guardrails honestly. | Fake deployment, credential, session, scan or cost evidence. |
| Rental timer and clean-up receipt | Time-boxed approval, revocation, teardown and residual check | Prevents orphan containers, leases, tokens, AMIs or cloud spend. | Residual hourly charges or standing access remain active. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---:|---|---|---|
| 1 | Read `HASHICORP_ECOSYSTEM.md`, reference `43` Vault boundary, reference `58` ecosystem lab and `platform/hashicorp-certification/README.md`. | Establishes role separation, ECS Fargate primary runtime and secret boundaries. | Vault only secrets; Consul non-secret; Packer EC2 only; Boundary operator only; Nomad comparison-only. |
| 2 | From workspace root run `bash 04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/run-local-validation.sh`. | One reproducible offline gate runs syntax/format, scanner, tests, validator, mutation checks, planner, existing structure/secret gates, residue checks and doc/map verifier. | Exit `0`; 8 stages pass; **13 tests OK**; **2380 checks**; scanner clean; planner/validator `NOT EXECUTED` statuses preserved; Vault runtime evidence recorded separately. |
| 3 | Inspect `catalog/certification-map.json` and `drills/*.json`. | Confirms practice domains, official-source verification requirement, time-box, negative drills, UI/CLI navigation and honest limits. | `official_source_verification.status` is `NOT EXECUTED`; `exam_versions_claimed` is `false`; every drill `status` is `NOT EXECUTED`. |
| 4 | Run `python3 .../scripts/validate_certification_lab.py`. | Independently validates configs, drills, catalog, Terraform integration contracts and statuses. | `passed: true`, `checks_passed: 2380`, `errors: []`; offline validator/planner statuses remain `NOT EXECUTED`; Vault runtime evidence recorded separately. |
| 5 | Run `python3 .../scripts/validate_certification_lab.py --check-policy-mutations` and `--check-terraform-mutations`. | Verifies unsafe edits (wildcard policy, unbounded TTL, public IP, literal token, latest tag, cloud command, vault module creation) are rejected. | **25/25** lab mutations and **6/6** Terraform mutations rejected. |
| 6 | Run `python3 -m unittest discover -s .../tests -p 'test_*.py' -v`. | Exercises every product contract, planner, scanner, Terraform isolation and mutation rejection. | **Ran 13 tests ... OK**. |
| 7 | Run `python3 .../scripts/plan_drills.py` and `--product vault`. | Confirms read-only planner prints commands and steps but executes nothing. | Explicit `LOCAL/OFFLINE COMMAND PLAN ONLY — NOT EXECUTED`; `execution_performed: false`. |
| 8 | Verify official HashiCorp certification and product docs manually (learner step; **NOT EXECUTED** in validation). | Official exam version, domain weights, prerequisites and product versions change over time. | Official page/date/version recorded outside Git secrets; no current exam version claimed by this repo. |
| 9 | **Approval-gated lab step (Vault drill executed 2026-12-20; Consul/Packer/Boundary/Nomad and cloud remain NOT EXECUTED):** record approval, owner, time-box, budget/expiry, disposable loopback ports, verified pinned image digests and teardown/residual owner. | Prevents unverified versions, accidental exposure or orphan resources. | Written approval; loopback-only command review; no cloud credentials in local drills. |
| 10 | **Approval-gated lab step (Vault drill executed 2026-12-20; Consul/Packer/Boundary/Nomad and cloud remain NOT EXECUTED):** run one product drill at a time with synthetic data; for Packer use a separate approved disposable build only after official checksum/version verification. | Produces real redacted runtime evidence without combining blast radii. | Real command output/audit/session/selector evidence; negative drill returns expected denial or invalidation. |
| 11 | **Approval-gated lab step (Vault drill executed 2026-12-20; Consul/Packer/Boundary/Nomad and cloud remain NOT EXECUTED):** revoke tokens, leases, sessions and credentials; typed teardown removes containers, temp files, networks and any approved cloud artifacts; run residual checks. | Prevents standing access and leftover resources/cost. | `docker ps`, port, listener, temp-file, lease/token/session and cloud residual checks clean; billing lag noted for any future cloud resource. |
| 12 | Update doc `59` and map row `59` only after real evidence exists. | Keeps documentation truthful and preserves prior references. | Real output recorded; no claim upgrade without evidence; **zero cost never claimed**. |

### Verification and validation checklist (executed locally/offline for reference 59)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
python3 --version
terraform version
bash 04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/run-local-validation.sh
python3 04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/validate_certification_lab.py
python3 04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/plan_drills.py --product vault
python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/tests -p 'test_*.py' -v
python3 04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/verify_reference_59.py
```

**Honest status:** executed locally/offline on 2026-12-20 with Python `3.12.12` and Terraform `1.17.2`, plus one local Docker Vault drill; static configuration/drill validation, unsafe-mutation tests, read-only planning, scanner, format/structure and documentation checks passed. **The Vault dev-mode drill ran against pinned local Vault 2.2.2 and PostgreSQL 18.7 containers and was torn down.** **NO Consul, Packer, Boundary or Nomad binary/container, Packer build/scan, AWS credential, Terraform real plan/apply/destroy, live Consul ACL/intention/Connect mTLS, Boundary session, Nomad job, cloud API or cloud resource was executed; those runtime and all cloud actions are NOT EXECUTED.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 59.1 — Certification path role boundaries: Vault secrets, Consul non-secret discovery, Packer EC2 AMIs, Boundary operator access, Nomad comparison only

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    P1["1. ECS Fargate remains the primary runtime<br/>ADR-0001 and ADR-0021 baseline"]:::security
    P2["2. Vault reference 43 is the only secret manager<br/>dynamic credentials leases audit revocation"]:::data
    P3["3. Consul provides discovery health non-secret KV intentions<br/>optional Connect mesh mTLS is candidate only"]:::data
    P4["4. Packer builds immutable EC2 AMIs only<br/>never ECS Fargate container images"]:::step
    P5["5. Boundary brokers advanced operator access<br/>Vault credential brokering never OIDC or JWT app auth"]:::security
    P6["6. Nomad is comparison-only learning lab<br/>adopting it as primary runtime requires a new ADR"]:::warn
    P7["7. Certification drills are local/offline plans<br/>VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY"]:::verify
    P8["8. Vault local drill executed and torn down<br/>Consul Packer Boundary Nomad runtime and cloud NOT EXECUTED"]:::warn
    P1 --> P2
    P1 --> P3
    P1 --> P4
    P1 --> P5
    P1 --> P6
    P2 --> P5
    P3 --> P5
    P4 --> P7
    P5 --> P7
    P6 --> P7
    P7 --> P8
```

### Diagram 59.2 — Official-source verification gate and honest certification claim boundary

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    O1["1. Learner selects product practice path<br/>Vault Consul Packer Boundary Nomad"]:::step
    O2["2. Open official HashiCorp certification pages<br/>developer.hashicorp.com/certifications"]:::data
    O3["3. Verify current official exam version<br/>domain weights prerequisites product versions"]:::security
    O4["4. Catalog records NOT EXECUTED verification<br/>exam_versions_claimed false"]:::warn
    O5["5. No question dump and no exam outcome guarantee<br/>practice domains map only"]:::warn
    O6["6. Run local weather-safe drills only when approved<br/>bounded time-box loopback synthetic data"]:::verify
    O7["7. Record real evidence outside Git secrets<br/>commands outputs redacted screenshots audit IDs"]:::data
    O8["8. Vault local runtime evidence recorded<br/>Consul Packer Boundary Nomad runtime and cloud NOT EXECUTED"]:::warn
    O1 --> O2 --> O3 --> O4
    O3 --> O5
    O4 --> O6
    O6 --> O7
    O7 --> O8
```

### Diagram 59.3 — Vault drill chain: least-privilege policies, KV v2, dynamic DB roles, leases, revocation, audit and seal/unseal concepts

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    V1["1. Local Vault dev container executed 2026-12-20<br/>pinned digest synthetic root reference only"]:::step
    V2["2. Write order and payment least-privilege policies<br/>exact paths explicit deny no wildcard sudo"]:::security
    V3["3. KV v2 write read version metadata rollback<br/>synthetic config only not production secrets"]:::data
    V4["4. Database secrets engine config and dynamic roles<br/>cert-order-readonly and cert-payment-owner"]:::data
    V5["5. Read dynamic database credentials lease<br/>bounded default 5m max 15m"]:::data
    V6["6. Negative custom path denied 403<br/>lease renew then revoke invalidates credential"]:::warn
    V7["7. Token create and revoke and audit device check<br/>log_raw false hmac_accessor true"]:::security
    V8["8. Seal/unseal concept not executed; teardown executed<br/>containers network audit removed residual clean"]:::verify
    V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7 --> V8
    V2 --> V4
    V3 --> V7
```

### Diagram 59.4 — Consul local drill: loopback server ACL default deny, health check, non-secret KV, intentions, optional Connect and 403 negative

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    C1["1. Loopback Consul server config<br/>bind 127.0.0.1 ACL default deny UI off"]:::step
    C2["2. Local script checks disabled<br/>enable_local_script_checks false"]:::security
    C3["3. Register synthetic probe and HTTP check<br/>GET /health/ready interval 10s"]:::data
    C4["4. Write non-secret KV feature flags only<br/>never credentials tokens or private keys"]:::data
    C5["5. ACL bootstrap and scoped read policy<br/>negative anonymous or wrong scope gets 403"]:::security
    C6["6. Default-deny intentions allow only ecom-cert-order<br/>wildcard source deny"]:::security
    C7["7. Optional Connect mesh mTLS concepts<br/>config presence only no runtime certificate proof"]:::warn
    C8["8. Revoke tokens and teardown container<br/>residual docker ps port and file checks"]:::verify
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8
```

### Diagram 59.5 — Packer immutable EC2 AMI pipeline with pinned plugin, checksums, hardening, scan gate and Fargate exclusion

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    K1["1. Packer HCL2 template and pinned plugin<br/>amazon = 1.8.4 no :latest"]:::step
    K2["2. Verify source AMI and base checksum<br/>sha256 regex validation input"]:::security
    K3["3. Official Consul Boundary Nomad archive checksums<br/>installer verifies sha256sum before install"]:::security
    K4["4. Hardened builder contract<br/>KMS encrypted boot IMDSv2 required no public IP"]:::data
    K5["5. Common tags and manifest post-processor<br/>env owner purpose expiry iac-owner data-class cost-center"]:::data
    K6["6. Local inspect fmt check validate plan only<br/>NO packer build or plugin download executed"]:::warn
    K7["7. Future approved build then scan gate PASS<br/>source AMI differs from built AMI"]:::verify
    K8["8. EC2-hosted components only<br/>never use Packer for ECS Fargate images"]:::warn
    K1 --> K2 --> K3 --> K4 --> K5 --> K6 --> K7 --> K8
    K1 --> K8
```

### Diagram 59.6 — Boundary advanced operator-access drill: controller/worker env references, Vault brokering, bounded session and OIDC/JWT separation

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    B1["1. Boundary controller and worker candidate configs<br/>HTTPS Vault address env references only"]:::step
    B2["2. Runtime database URL and Vault token from env<br/>no literal tokens in repository"]:::security
    B3["3. Synthetic loopback target port 2222<br/>session maximum 300 seconds"]:::data
    B4["4. Vault-generic credential library<br/>database/creds/cert-order-readonly dynamic lease"]:::data
    B5["5. Operator session authorization flow<br/>authorize read session audit identifier"]:::verify
    B6["6. Negative over-broad request and early cancellation<br/>revoke session then revoke Vault lease"]:::warn
    B7["7. Application authentication remains OIDC/JWT<br/>Boundary is not customer login and not on request path"]:::security
    B8["8. Boundary runtime and teardown NOT EXECUTED<br/>requires approved Boundary runtime lab"]:::warn
    B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7 --> B8
```

### Diagram 59.7 — Nomad comparison-only lab keeping ECS Fargate as primary runtime and requiring a new ADR before adoption

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    N1["1. Nomad server and client loopback configs<br/>ACL enabled telemetry hostname disabled"]:::step
    N2["2. Bootstrap token and scoped policy concept<br/>runtime secret references not committed"]:::security
    N3["3. Synthetic probe job pinned image digest<br/>python:3.12.12-slim@sha256 verified tag"]:::data
    N4["4. Future approved nomad job run and status<br/>allocation inspection only in disposable lab"]:::verify
    N5["5. Negative unauthorized request and stop purge<br/>delete ACL token and remove job"]:::warn
    N6["6. Comparison-only verdict<br/>ECS Fargate remains the primary runtime"]:::security
    N7["7. Adopting Nomad as primary requires a new ADR<br/>no silent runtime change allowed"]:::warn
    N8["8. Product binary and job runtime NOT EXECUTED<br/>local config validation only"]:::verify
    N1 --> N2 --> N3 --> N4 --> N5 --> N6 --> N7 --> N8
```

### Diagram 59.8 — Terraform integration points: preserved reference 58 modules, no new root, hashicorp-vault remains NOT CREATED

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    T1["1. Existing reference 58 modules preserved<br/>consul hashicorp-packer boundary nomad-lab"]:::data
    T2["2. Certification lab is static local artifacts<br/>no .tf root or module created for reference 59"]:::step
    T3["3. hashicorp-vault module remains NOT CREATED<br/>approval-gated by reference 43 CLOUD_VAULT_LAB"]:::warn
    T4["4. aws-dev root untouched and not wired<br/>no certification or HashiCorp module references"]:::security
    T5["5. Isolated labs 58 root lockfile preserved<br/>hashicorp/aws 6.75.0 pinned"]:::data
    T6["6. Offline validator checks integration contracts<br/>private SG no public IP IMDSv2 encrypted"]:::verify
    T7["7. Unsafe integration mutations rejected 6 of 6<br/>no state plan tfvars backend files"]:::warn
    T8["8. No Terraform plan apply destroy or cloud API<br/>NOT EXECUTED"]:::warn
    T1 --> T2
    T2 --> T3
    T2 --> T4
    T1 --> T5
    T2 --> T6
    T6 --> T7
    T7 --> T8
```

### Diagram 59.9 — Time-boxed approval, execution, revocation, teardown and residual lifecycle for any future approved certification lab

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    L1["1. Record explicit human approval<br/>owner account region budget expiry time-box"]:::security
    L2["2. Verify official exam and product versions<br/>pinned container image digests and sha256"]:::data
    L3["3. Disposable local or approved isolated lab only<br/>loopback ports synthetic data no real secrets"]:::step
    L4["4. Execute selected drill steps and capture evidence<br/>redact tokens leases credentials and PII"]:::data
    L5["5. Failure negative and revocation drills<br/>confirm deny 403 invalid credential 401"]:::verify
    L6["6. Revoke tokens leases sessions and credentials<br/>before removing runtime"]:::security
    L7["7. Typed teardown remove containers clusters files<br/>deregister AMIs delete snapshots future cloud"]:::warn
    L8["8. Residual checks and billing lag disclosure<br/>zero cost never claimed update doc and map only after real output"]:::verify
    L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7 --> L8
```

### Diagram 59.10 — Reference 59 local/offline validation evidence chain and COMP-01 HC-01 to HC-08 approval-gated claim matrix

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    E1["1. Syntax stage<br/>5 Python files compiled shell syntax bash -n Terraform fmt check"]:::step
    E2["2. Scanner stage<br/>59 text files clean no secrets state cache markers"]:::data
    E3["3. Test stage<br/>13 tests OK including unsafe mutation rejection"]:::verify
    E4["4. Validator stage<br/>2380 checks passed zero errors configs drills Terraform"]:::verify
    E5["5. Mutation stage<br/>25 of 25 lab mutations and 6 of 6 Terraform mutations rejected"]:::security
    E6["6. Planner and structure gates<br/>five NOT EXECUTED plans 14 module structure validator secret scan"]:::data
    E7["7. Reference checks<br/>33 exact full-file sections 10 numbered Mermaid diagrams map widths 0 errors"]:::verify
    E8["8. Honest claim boundary<br/>Vault local drill executed HC-01 to HC-08 rest and cloud NOT EXECUTED"]:::warn
    E1 --> E2 --> E3 --> E4 --> E5 --> E6 --> E7 --> E8
```

## Certification domain map and official-source verification

**Official exam versions, domain weights, prerequisites and product versions must be verified before study or any future lab execution.** This document maps practice domains only and does not assert a current exam version, does not contain a question dump and does not guarantee any exam outcome. The catalog records `official_source_verification.status: NOT EXECUTED` and `exam_versions_claimed: false`.

| Product | Practice domains covered | Local artifacts | Explicit role boundary | Terraform integration point | Runtime status |
|---|---|---|---|---|---|
| Vault | Auth methods and least-privilege policies; KV v2 versioning and metadata; database secrets engine dynamic credentials; lease renewal/revocation; token revocation; audit devices; seal/unseal concepts; dev versus server posture | `vault/policies/order-service-readonly.hcl`, `vault/policies/payment-service-isolated.hcl`, `vault/database-config-drill.json`, `vault/database-roles.json`, `vault/order-role.sql`, `vault/order-revoke.sql`, `vault/audit-device.json`, `drills/vault.json` | Vault stays the only secret manager; cloud Vault remains approval-gated by reference `43` `CLOUD_VAULT_LAB.md` | `modules/hashicorp-vault` remains **NOT CREATED** | `EXECUTED 2026-12-20 (local dev drill, torn down); production/cloud NOT EXECUTED` |
| Consul | Server/agent configuration; service registration; HTTP health checks; non-secret KV; ACL bootstrap/policy; default-deny service intentions; optional Connect mesh/mTLS concepts | `consul/consul.hcl`, `consul/agent-service.hcl`, `consul/kv-non-secret.json`, `consul/intentions.hcl`, `drills/consul.json` | Discovery/health/non-secret configuration only; never a secret store; loopback UI disabled and local script checks disabled | Existing reference 58 `modules/consul` | `NOT EXECUTED` |
| Packer | HCL2 template; pinned plugin; `inspect`/`fmt -check`/`validate`; source/base image checksum; archive SHA-256 inputs; immutable naming; KMS/encrypted boot; IMDSv2; no public IP; common tags; manifest; future build and scan gate | `packer/cert-ami.pkr.hcl`, `packer/install-cert-components.sh`, `drills/packer.json` | EC2-hosted HashiCorp component AMIs only; never ECS Fargate container images; no build/scan executed | Existing reference 58 `modules/hashicorp-packer` | `NOT EXECUTED` |
| Boundary | Controller/worker configs; targets; credential libraries; Vault credential brokering via `env://`; bounded session authorization; cancellation; audit and lease revocation | `boundary/controller.hcl`, `boundary/worker.hcl`, `boundary/targets.json`, `drills/boundary.json` | Advanced operator access only; never application OIDC/JWT authentication and never on customer request path | Existing reference 58 `modules/boundary` | `NOT EXECUTED` |
| Nomad | Server/client agent config; ACL enablement; job specification; pinned-digest synthetic probe; allocation inspection; stop/purge; token deletion | `nomad/server.hcl`, `nomad/client.hcl`, `nomad/cert-probe.nomad.hcl`, `drills/nomad.json` | Comparison-only teaching lab; ECS Fargate remains primary runtime; adopting Nomad requires a new ADR | Existing reference 58 `modules/nomad-lab` | `NOT EXECUTED` |

### Official verification checklist

| Source | URL to verify before study or lab | What must be verified | Verification status |
|---|---|---|---|
| HashiCorp certifications | `https://developer.hashicorp.com/certifications` | Current official exam names, exam versions, domain weights, prerequisites and study objectives. | `NOT EXECUTED` |
| Vault docs | `https://developer.hashicorp.com/vault/docs` | Current Vault version, dev/server differences, KV v2, database secrets engine and audit behavior. | `NOT EXECUTED` |
| Consul docs | `https://developer.hashicorp.com/consul/docs` | Current Consul version, ACL defaults, service registration/checks, KV and intentions behavior. | `NOT EXECUTED` |
| Packer docs | `https://developer.hashicorp.com/packer/docs` | Current Packer/plugin versions, HCL2 template syntax, Amazon builder options and manifest behavior. | `NOT EXECUTED` |
| Boundary docs | `https://developer.hashicorp.com/boundary/docs` | Current Boundary version, controller/worker config, target/credential library model and Vault brokering. | `NOT EXECUTED` |
| Nomad docs | `https://developer.hashicorp.com/nomad/docs` | Current Nomad version, ACL bootstrap, job specification and comparison-only learning scope. | `NOT EXECUTED` |

## Component-by-component comparison

| Component | Role in this repo | What local/offline validation proves | What remains approval-gated and NOT EXECUTED |
|---|---|---|---|
| Vault | Only secret manager; reference `43` local lab is applied; reference `59` adds practice policy/database/audit/drill contracts. **Local runtime drill EXECUTED 2026-12-20 and torn down.** | Executed dev drill proved policy allow/deny 403, KV v2 versions/metadata, dynamic PostgreSQL credential issuance, lease renew/revoke invalidation, token revocation and file audit with raw secret values absent. Static checks still cover structure. | Production Vault server, seal/unseal or auto-unseal, auth-method configuration, HA, TLS hardening, performance and cloud Vault remain NOT EXECUTED. |
| Consul | Discovery/health/non-secret config/ACL/intentions practice; existing reference 58 `modules/consul` remains integration point | Config is loopback-only, ACL default deny, UI and local script checks disabled; KV has no secret-named keys; intentions deny by default; optional Connect block is labeled candidate. | Real agent/server, ACL bootstrap and enforcement, registration/health transition, KV auth and CRUD, intention enforcement, Connect/mTLS runtime. |
| Packer | Immutable EC2 AMI template and checksum-verified installer; existing reference 58 `modules/hashicorp-packer` remains integration point | Plugin is pinned exactly; base/archive SHA-256 validation exists; hardening fields are set; common tags and manifest exist; install script verifies checksums and disables units by default; Fargate exclusion is explicit. | Real plugin download/init, official checksum lookup, `packer validate` with the real plugin, approved build, AMI creation, AMI scan, tagging/deregistration and cleanup. |
| Boundary | Operator-access and Vault-brokering practice; existing reference 58 `modules/boundary` remains integration point | Config references Vault over HTTPS and env references only; target is loopback TCP with 300-second cap; credential library targets one synthetic dynamic DB role; application auth is explicitly not replaced. | Real controller/worker/database startup, KMS/root key handling, Vault brokering, session authorization/cancellation, audit records and lease revocation. |
| Nomad | Comparison-only scheduler/job practice; existing reference 58 `modules/nomad-lab` remains integration point | Server/client bind loopback with ACL blocks; job image is digest-pinned; ECS Fargate primary and new-ADR requirement are explicit. | Real Nomad server/client/ACL bootstrap, job scheduling, allocation startup, stop/purge and token deletion. |
| Terraform foundation | Preserve 14 existing AWS modules and isolated reference 58 lab root | Certification lab contains no `.tf` files; `modules/hashicorp-vault` is absent; `aws-dev` has no certification or HashiCorp module references; structure validator and secret scans pass. | Any future Vault module creation or cloud Terraform plan/apply/destroy requires explicit approval and is not created here. |

### Local/offline validation versus approved lab/cloud verification matrix

| Claim or capability | Local/offline evidence in reference 59 | Approved lab evidence still missing | Honest status |
|---|---|---|---|
| Config structure and role boundaries | Validator 2380 checks, unsafe mutations rejected 25/25, unit tests 13 OK. | Real binaries accepting configs and runtime behavior. | LOCAL/OFFLINE ONLY; runtime `NOT EXECUTED` |
| Secret isolation | Vault policies deny cross-service paths (executed 403 for both cross-service reads); KV non-secret checks; Boundary env references only; scanner clean. | Real Consul/Boundary enforcement, runtime environment injection, production Vault audit evidence. | VAULT LOCAL RUNTIME VERIFIED (dev drill); Consul/Boundary DESIGN/STATIC ONLY |
| Dynamic credentials and revocation | Executed Vault drill issued PostgreSQL dynamic credentials, renewed and revoked the lease (role removed and login failed within 1 second), and revoked the token (lookup 403). | Production Vault storage/HA, seal lifecycles and cloud Vault; other products. | VAULT LOCAL RUNTIME VERIFIED (dev drill); production/cloud NOT EXECUTED |
| Consul discovery, health, ACL and intentions | Loopback/default-deny/non-secret config checks. | Real ACL bootstrap/403, health transition, KV and intention enforcement. | DESIGN/STATIC ONLY; runtime `NOT EXECUTED` |
| Packer immutable AMI and scan gate | Pinned plugin, checksum fields, hardening flags, tags and manifest contract checked. | Official checksum verification, real build, scan `PASS`, AMI lifecycle. | DESIGN/STATIC ONLY; build `NOT EXECUTED` |
| Boundary operator access | Env-only Vault references, bounded session and credential-library contract checked. | Real session, brokering, cancellation, audit and lease revocation. | DESIGN/STATIC ONLY; runtime `NOT EXECUTED` |
| Nomad comparison-only guardrails | Config/job pin and primary-runtime boundary checked. | Real ACL/job/allocation/stop/purge. | DESIGN/STATIC ONLY; runtime `NOT EXECUTED` |
| Terraform integration preservation | Structure validator, integration checks, 6/6 mutation rejection, `aws-dev` isolation. | Any approved cloud plan/apply/destroy; none requested or run. | PRESERVED/LOCAL ONLY; cloud `NOT EXECUTED` |
| Official exam-version verification | Catalog records required verification, status `NOT EXECUTED`, no version claimed. | Learner verifies official exam versions, domain weights and product docs. | `NOT EXECUTED` |
| Cost and teardown | Vault drill containers, network, audit log and residual checks completed clean on 2026-12-20; teardown/residual steps documented for other drills. | Real teardown/residual for Consul/Packer/Boundary/Nomad and any cloud lab; billing-lag observation. | VAULT TEARDOWN EXECUTED; others DOCUMENTED ONLY; no cloud cost claim |

### Failure, negative and revocation drill matrix

| Product | Negative/failure drill | Revocation or teardown drill | Residual check |
|---|---|---|---|
| Vault | **Executed 2026-12-20:** order token read of payment path and payment token read of order path each returned HTTP 403 permission denied. KV v2 showed versions 1 and 2 with metadata; dynamic PostgreSQL credentials worked before revocation and failed after. | **Executed:** revoked the dynamic lease (role dropped, login failed, lease list empty) and revoked the order token (lookup returned 403); disabled the audit device and removed containers, network and audit log. | **Executed:** `docker ps -a` showed no ecom-cert containers, no ecom-cert-lab network, no audit file and no listener on 18200; shell references unset. |
| Consul | Anonymous or wrong-scope ACL request returns 403; default-deny intention check denies unlisted source; service health failure shows unhealthy. | Revoke ACL token, stop/remove container, delete temp data directory and unset token references. | `docker ps -a`, port check, data directory removal, no token references left. |
| Packer | Unpinned plugin, missing/invalid SHA-256, public IP, optional IMDSv2 or failed scan gate must fail review/validation contract; no build executed. | Remove static build/temp directories, unset variable file reference, no plugin cache or manifest kept. | No builder container, manifest, plugin cache or temporary build directory remains; no cloud artifact exists. |
| Boundary | Over-broad target request or missing operator authorization rejected; expired/revoked credential cannot open session; app OIDC/JWT path remains separate. | Cancel session, revoke brokered Vault lease, stop/remove controller/worker/database containers, remove temp DB. | `docker ps -a`, port checks, session/lease status checks, no temp data remains. |
| Nomad | Unauthorized ACL request rejected; job without proper policy denied; digest-pinned probe only in an approved lab. | Stop and purge job, delete ACL token, stop/remove containers, unset token references. | `docker ps -a`, job list, port checks, no token/job definitions remain. |

## Vault local runtime evidence (EXECUTED 2026-12-20)

**Scope:** one disposable local Vault drill on the host Docker daemon. No cloud credential, cloud API, Terraform apply, Packer build or paid resource was used. No secret value, password, token or lease credential is recorded in this document.

| Item | Observed execution fact |
|---|---|
| Host Docker | `docker version` client `28.3.3`, server `28.3.3`; driver on host `overlayfs` |
| Pinned images (local, no pull) | `hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6` = `Vault v2.2.2`; `postgres@sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328` = PostgreSQL 18.7 |
| Network and exposure | Disposable bridge network `ecom-cert-lab`; Vault and PostgreSQL reachable only on that network during execution (`--log-driver none` for Vault); **no host port publish was used for the executed variant**; host listener on 18200 absent |
| CLI path | Host `vault`/`consul`/`packer`/`boundary`/`nomad` CLIs were absent; Vault CLI ran via `docker exec -e VAULT_ADDR=http://127.0.0.1:8200 ... ecom-cert-vault vault ...`; generated root token and PostgreSQL admin password existed only in process environment memory and were never printed |
| V1 status | `vault status`: initialized true, sealed false, version 2.2.2, storage inmem, HA false; disposable containers `ecom-cert-vault` and `ecom-cert-postgres` ran on `ecom-cert-lab` |
| V2 KV v2 and audit | File audit device enabled with `log_raw=false`, `hmac_accessor=true`, mode 600; order config written as version 1 then version 2, metadata `current_version=2`; `vault kv get -version=1` returned synthetic flags only; payment config held synthetic flags only |
| V3 least privilege | Policies `cert-order-readonly` and `cert-payment-isolated` uploaded; order child token read its own path (`true`); order token read of payment path returned `Code: 403 permission denied`; payment token read of order path returned `Code: 403 permission denied` |
| V4 dynamic DB credentials | Database engine enabled; role wrote with `@/tmp/order-role.sql` and `@/tmp/order-revoke.sql`; `database/creds/cert-order-readonly` returned a redacted generated username, lease TTL 300 seconds and renewable true; psql with generated credentials read `vault-dynamic-secret-readable` from `cert_items` |
| Lease renewal and revocation | `vault lease renew` returned 5m renewable lease; `vault lease revoke` queued and, after the SQL fix below, PostgreSQL login with the generated credential failed (`rc=2`) within 1 second, `pg_roles` row count was 0 and `sys/leases/lookup/database/creds/cert-order-readonly` reported no value |
| Token revocation | `vault token revoke` succeeded; `vault token lookup` with the revoked order token returned `rc=2` with `Code: 403 permission denied` |
| Audit checks | Audit file mode 600; 10 entries matched the order config path; root token string absent from audit file; dynamic DB secret value string absent from audit file |
| Revocation and teardown | Outstanding database leases revoked (`-prefix database/creds/`), audit device disabled, both containers removed, network removed, local audit file removed, shell secret variables unset |
| Residual checks | `docker ps -a` showed no `ecom-cert-vault` or `ecom-cert-postgres`; no `ecom-cert-lab` network; no host listener on 18200; no audit file remained |
| Offline gates after changes | Validator passed 2380 checks with 0 errors; 25/25 unsafe lab mutations and 6/6 Terraform integration mutations rejected; 13 tests OK; scanner 59 text files clean; exact-file verifier 33/33 sections and 10 diagrams; reference 58 verifier preserved |

### Real defects found by running the drill and corrected

| # | Defect observed | Evidence | Correction |
|---:|---|---|---|
| 1 | Original V1 plan combined `--network none` with `-p 127.0.0.1:18200:8200`; Docker started the container but did not publish the port, and host `curl` failed with connection refused; an internal network also did not publish. | `docker ps` showed only `8200/tcp`; host curl failed; `docker exec` inside the container reached Vault. | `drills/vault.json` V1 now creates `ecom-cert-lab` and runs Vault on that bridge with `-p 127.0.0.1:18200:8200`; the executed container-only variant reached Vault with no host publish. |
| 2 | `vault lease revoke` appeared queued but the generated PostgreSQL credential still logged in after 15 seconds; `vault lease revoke -sync` returned HTTP 400 `SQLSTATE 2BP01`: role cannot be dropped because some objects depend on it. | Vault server error: `ERROR: role ... cannot be dropped because some objects depend on it`; `pg_roles` still contained the dynamic role. | Added `DROP OWNED BY "{{name}}";` before `DROP ROLE IF EXISTS "{{name}}";` in `vault/order-revoke.sql` and in both roles in `vault/database-roles.json`; re-run showed login failure within 1 second and role row count 0. |
| 3 | `drills/vault.json` V4 referenced `@vault/order-role.sql` and `@vault/order-revoke.sql`, but those files did not exist; the database config URL also used `127.0.0.1:15436`, which is the Vault container itself, not PostgreSQL. | Missing files; plan could not have run as written. | Added both SQL files and exact full-file sections (docs now 33 sections); `database-config-drill.json` and the V4 plan now use the network alias `cert-postgres:5432`; V4 starts the pinned PostgreSQL container and seeds synthetic `cert_items`. |

### What this execution does not prove

- Vault dev mode is in-memory and single-node; no production storage, seal/unseal, auto-unseal, HA, TLS hardening, auth-method configuration, upgrade or performance behavior was tested.
- The host-CLI form of the drill (loopback-published ports) was not executed; the executed variant used `docker exec` inside the pinned Vault container with no host port. The drill plan now documents a working loopback-published form for hosts with CLIs.
- Official HashiCorp exam names, current exam versions, domain weights, prerequisites and product versions remain **NOT EXECUTED** (not fetched or verified). No exam-version or exam-outcome claim is made.
- Consul, Packer, Boundary and Nomad runtime drills were not run because no verified pinned images/binaries were available locally; Packer build/scan, Terraform real plan/apply/destroy, any cloud API/resource and cost remain **NOT EXECUTED**. **Zero cost is never claimed.**

## Complete file contents
## Complete file contents

All paths below are relative to the workspace root. Reference `59` creates **33 new local/offline files** under `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/` and creates **no Terraform `.tf` root/module** and **no cloud resource**. Existing reference `58` modules and lab root remain integration points only and are not included as new files in this document.

### Complete file tree with status markers

```text
04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/
├── .gitignore
├── README.md
├── catalog/
│   └── certification-map.json
├── vault/
│   ├── policies/
│   │   ├── order-service-readonly.hcl
│   │   └── payment-service-isolated.hcl
│   ├── audit-device.json
│   ├── database-config-drill.json
│   ├── database-roles.json
│   ├── order-role.sql
│   └── order-revoke.sql
├── consul/
│   ├── agent-service.hcl
│   ├── consul.hcl
│   ├── intentions.hcl
│   └── kv-non-secret.json
├── packer/
│   ├── cert-ami.pkr.hcl
│   └── install-cert-components.sh
├── boundary/
│   ├── controller.hcl
│   ├── targets.json
│   └── worker.hcl
├── nomad/
│   ├── cert-probe.nomad.hcl
│   ├── client.hcl
│   └── server.hcl
├── drills/
│   ├── boundary.json
│   ├── consul.json
│   ├── nomad.json
│   ├── packer.json
│   └── vault.json
├── scripts/
│   ├── plan_drills.py
│   ├── run-local-validation.sh
│   ├── scan_project.py
│   ├── validate_certification_lab.py
│   └── verify_reference_59.py
└── tests/
    └── test_hashicorp_certification.py
```

### Complete file-purpose table

| # | Full relative path | Status | Purpose |
|---:|---|---|---|
| 1 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/.gitignore` | NEW | Prevents local caches, temp drill files, runtime secrets and Packer/Vault/Consul artifacts from being committed. |
| 2 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/README.md` | NEW | Lab scope, boundaries, official-source verification requirement, artifact index, Terraform integration points, local validation and approval-gated procedure. |
| 3 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/catalog/certification-map.json` | NEW | Machine-readable certification practice-domain map, runtime decision, forbidden claims, official URLs and module integration boundaries. |
| 4 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/policies/order-service-readonly.hcl` | NEW | Least-privilege Vault policy for the synthetic order service: order KV read/metadata, own dynamic DB role, explicit deny on payment paths. |
| 5 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/policies/payment-service-isolated.hcl` | NEW | Least-privilege Vault policy for the synthetic payment service: payment KV read/metadata, own dynamic DB role, explicit deny on order paths. |
| 6 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/database-config-drill.json` | NEW | Database secrets engine configuration drill for a synthetic loopback PostgreSQL endpoint. |
| 7 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/database-roles.json` | NEW | Bounded-TTL dynamic credential roles with creation and revocation statements for cert_items and cert_payments only. |
| 8 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/order-role.sql` | NEW | SQL creation statements for the synthetic cert-order-readonly dynamic database role bounded to cert_items. |
| 9 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/order-revoke.sql` | NEW | SQL revocation statements that DROP OWNED BY the synthetic role before DROP ROLE so PostgreSQL revocation succeeds. |
| 10 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/audit-device.json` | NEW | File audit device contract with log_raw false, hmac_accessor true and local temporary log path. |
| 11 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/consul/consul.hcl` | NEW | Loopback Consul server with ACL default deny, local script checks disabled, UI disabled and optional Connect block. |
| 12 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/consul/agent-service.hcl` | NEW | Synthetic service registration and HTTP health check for /health/ready on loopback. |
| 13 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/consul/kv-non-secret.json` | NEW | Non-secret feature/config fixture with explicit prohibition on credentials or tokens. |
| 14 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/consul/intentions.hcl` | NEW | Default-deny service intentions allowing only the synthetic order service to call the probe. |
| 15 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/packer/cert-ami.pkr.hcl` | NEW | Packer HCL2 template: pinned amazon plugin 1.8.4, base image checksum, archive SHA-256 inputs, KMS/encrypted boot/IMDSv2/no public IP/tags/manifest, EC2 only. |
| 16 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/packer/install-cert-components.sh` | NEW | Checksum-verified Consul/Boundary/Nomad binary installer with disabled-by-default systemd units and no secrets. |
| 17 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/boundary/controller.hcl` | NEW | Boundary controller candidate config referencing Vault HTTPS and environment-only secret references. |
| 18 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/boundary/worker.hcl` | NEW | Boundary worker candidate config with upstream controller reference and environment-only Vault reference. |
| 19 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/boundary/targets.json` | NEW | Synthetic loopback target, 300-second session cap and vault-generic credential library for cert-order-readonly. |
| 20 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/nomad/server.hcl` | NEW | Comparison-only Nomad server configuration with loopback bind, ACL enabled and telemetry hostname disabled. |
| 21 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/nomad/client.hcl` | NEW | Comparison-only Nomad client configuration with loopback bind and ACL enabled. |
| 22 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/nomad/cert-probe.nomad.hcl` | NEW | Comparison-only synthetic probe job pinned to Python image digest. |
| 23 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/vault.json` | NEW | Vault practice drill: domains, prerequisites, local commands, negative/revocation drills, UI/CLI navigation, teardown and residual checks. |
| 24 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/consul.json` | NEW | Consul practice drill: service registration, health, non-secret KV, ACL/403, intentions, optional Connect, UI/CLI navigation and teardown. |
| 25 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/packer.json` | NEW | Packer practice drill: inspect/fmt/validate, hardening checks, install script checks, future approved build/scan contract and teardown. |
| 26 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/boundary.json` | NEW | Boundary practice drill: controller/worker health, Vault credential library, bounded session, cancel/revoke and UI/CLI navigation. |
| 27 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/nomad.json` | NEW | Nomad comparison-only drill: server/client, job run/status/alloc, stop/purge, token delete and residual checks. |
| 28 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/validate_certification_lab.py` | NEW | Offline validator for configs, drills, catalog, official-source boundary, Terraform integration contracts and unsafe-mutation self-tests. |
| 29 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/scan_project.py` | NEW | Offline secret/state/cache/marker/suppression scanner for the certification lab and preserved integration paths. |
| 30 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/plan_drills.py` | NEW | Read-only planner that prints drill plans with explicit NOT EXECUTED status and never executes commands. |
| 31 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/run-local-validation.sh` | NEW | Eight-stage offline validation runner covering syntax, scanner, tests, validators, structure gate, secret scan, residue and doc/map verification. |
| 32 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/tests/test_hashicorp_certification.py` | NEW | Thirteen offline unit/integration tests including unsafe mutation rejection and planner/scanner behavior. |
| 33 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/verify_reference_59.py` | NEW | Reference validator checking 33 exact full-file sections, 10 numbered Mermaid diagrams, disclosures, map invariants, hygiene and guardrails. |

### Exact full-file sections

Each section below is an exact byte-for-byte content match of the current file (including its final newline). If a future approved lab updates a file, update both the file and its exact section here, then re-run `scripts/verify_reference_59.py`.

### File 1 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/.gitignore` — NEW (file 1 of 33 for reference 59)

Purpose: Prevents local caches, temp drill files, runtime secrets and Packer/Vault/Consul artifacts from being committed.

````
# Local caches, runtime state, audit logs and rendered drill evidence stay local.
__pycache__/
*.pyc
*.pyo
.pytest_cache/
.mypy_cache/
.terraform/
*.tfstate
*.tfstate.backup
*.tfplan
terraform.tfvars
backend.hcl
crash.log
packer-manifest.json
*.log
*.sqlite
*.sqlite3
````

### File 2 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/README.md` — NEW (file 2 of 33 for reference 59)

Purpose: Lab scope, boundaries, official-source verification requirement, artifact index, Terraform integration points, local validation and approval-gated procedure.

````
# HashiCorp Certification Hands-On Path — Reference 59

## Scope and decision boundary

This directory is the **local/offline** part of reference `59`, the HashiCorp certification-oriented hands-on path for Vault, Consul, Packer, Boundary and Nomad. It follows reference `43` (Vault secrets lab) and reference `58` (HashiCorp non-Vault ecosystem lab), and it does not modify, replace or claim feature parity with either slice.

**Official exam versions must be verified before study or any lab execution.** Exam names, current versions, domain weights, prerequisites and product versions must be checked against official HashiCorp certification and product documentation. This catalog maps practice domains only: it is not a question dump, does not guarantee an exam outcome and claims no current exam version. Every drill records `VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY`.

**ECS Fargate remains the primary runtime.** Vault remains the only secret manager (reference `43`); Consul KV holds non-secret feature/config data only; Packer builds immutable EC2 AMIs for EC2-hosted components only and is never used for ECS Fargate container images; Boundary is advanced operator access with Vault credential brokering only and never replaces OIDC/JWT application authentication; Nomad is a comparison-only lab and adopting it as primary runtime requires a new ADR.

| Product | Certification practice area | Local configs / drills | Explicit boundary |
|---|---|---|---|
| Vault | Dev/server config, auth methods, least-privilege policies, KV v2 versioning/metadata, database secrets engine dynamic credentials, lease renewal/revocation, token revocation, audit devices, seal/unseal concepts | `vault/policies/`, `vault/database-config-drill.json`, `vault/database-roles.json`, `vault/order-role.sql`, `vault/order-revoke.sql`, `vault/audit-device.json`, `drills/vault.json` | Vault stays the only secret manager; dev mode is in-memory teaching only; cloud Vault remains approval-gated per reference `43` `CLOUD_VAULT_LAB.md`; `modules/hashicorp-vault` is not created; local Vault drill executed 2026-12-20 |
| Consul | Server/agent config, service registration, HTTP health checks, non-secret KV config, ACL bootstrap/default-deny/token scoping, service intentions, optional Connect mesh/mTLS concepts | `consul/consul.hcl`, `consul/agent-service.hcl`, `consul/kv-non-secret.json`, `consul/intentions.hcl`, `drills/consul.json` | Discovery and non-secret config only; never a secret store; UI disabled and local script checks disabled; loopback only |
| Packer | HCL2 template, pinned `amazon` plugin, source AMI/base checksum, pinned archive SHA-256 install, immutable AMI naming, KMS/encrypted boot, IMDSv2, no public IP, tags, manifest, validate/inspect/build/scan contract | `packer/cert-ami.pkr.hcl`, `packer/install-cert-components.sh`, `drills/packer.json` | EC2-hosted Consul/Boundary/Nomad server AMIs only; never Fargate images; no build, plugin download, AMI creation or scan executed |
| Boundary | Controller/worker config, targets, credential libraries, Vault credential brokering via `env://`, bounded session authorization, cancellation, audit and revocation | `boundary/controller.hcl`, `boundary/worker.hcl`, `boundary/targets.json`, `drills/boundary.json` | Advanced operator access only; never application OIDC/JWT authentication and never on the customer request path |
| Nomad | Server/client agents, ACL enablement, job specification, pinned digest probe, allocation inspection, stop/purge and token revocation | `nomad/server.hcl`, `nomad/client.hcl`, `nomad/cert-probe.nomad.hcl`, `drills/nomad.json` | Comparison-only teaching lab; ECS Fargate remains primary; adopting Nomad requires a new ADR |

## Official-source verification (NOT EXECUTED)

Verify current official exam names/versions/domains and product documentation before studying or running any drill:

- <https://developer.hashicorp.com/certifications>
- <https://developer.hashicorp.com/vault/docs>
- <https://developer.hashicorp.com/consul/docs>
- <https://developer.hashicorp.com/packer/docs>
- <https://developer.hashicorp.com/boundary/docs>
- <https://developer.hashicorp.com/nomad/docs>

This slice records `official_source_verification.status: NOT EXECUTED` and `exam_versions_claimed: false`. No official page was fetched during validation and no current exam version is asserted.

## Local/offline artifacts

- `catalog/certification-map.json`: product/domain map, runtime decision, official-source requirement, forbidden claims and Terraform integration points.
- `vault/`: least-privilege order/payment policies, PostgreSQL dynamic credential config, bounded-TTL role JSON and `order-role.sql`/`order-revoke.sql` statements (including `DROP OWNED BY` before `DROP ROLE`), and file audit device with `log_raw=false`.
- `consul/`: loopback server/agent config, synthetic service/HTTP readiness check, non-secret KV fixture and default-deny service intentions.
- `packer/`: HCL2 template with pinned `amazon = 1.8.4` plugin, source AMI/base checksum and three archive SHA-256 inputs, KMS/encrypted boot/IMDSv2/no public IP/tags/manifest, plus checksum-verified installer with disabled-by-default units.
- `boundary/`: controller/worker candidate configs referencing `env://BOUNDARY_DATABASE_URL` and `env://BOUNDARY_VAULT_TOKEN`, and bounded session target/credential-library contract.
- `nomad/`: comparison-only server/client configs and a pinned digest synthetic probe job.
- `drills/`: Vault, Consul, Packer, Boundary and Nomad hands-on plans with local Docker/CLI commands, UI click navigation, negative/failure/revocation drills, time-boxed teardown and residual checks. All are command plans; the Vault plan was executed in a disposable local container lab on 2026-12-20 (evidence in reference `59` doc), while Consul, Packer, Boundary and Nomad plans remain `NOT EXECUTED`.
- `scripts/validate_certification_lab.py`: offline config/catalog/drill validator, mutation self-test and Terraform integration contract check.
- `scripts/scan_project.py`: secret/state/cache/marker/suppression scanner.
- `scripts/plan_drills.py`: read-only planner that prints drill steps and never executes commands.
- `scripts/run-local-validation.sh`: offline validation runner.
- `tests/test_hashicorp_certification.py`: unit and unsafe-mutation tests.
- `scripts/verify_reference_59.py`: exact document-section, Mermaid, evidence and map verifier.

## Terraform module integration points

No new Terraform root or module is created in reference `59`. The certification lab is intentionally static/local and wires to the existing reviewed module contracts as integration points only:

- `05_INFRASTRUCTURE/terraform/modules/hashicorp-vault` — **NOT CREATED** in this slice; cloud Vault remains approval-gated behind reference `43` `platform/vault/CLOUD_VAULT_LAB.md` gates and COMP-01 `HC-01`–`HC-03`.
- `05_INFRASTRUCTURE/terraform/modules/consul` — private Consul discovery/health/non-secret config/optional Connect contract from reference `58`; not applied here.
- `05_INFRASTRUCTURE/terraform/modules/hashicorp-packer` — immutable EC2 AMI builder/scan/tag contract from reference `58`; enforces EC2-only targets, `scan_result == PASS`, source/build AMI difference and no wildcard IAM; not applied here.
- `05_INFRASTRUCTURE/terraform/modules/boundary` — private operator-access controller/worker + Vault broker contract from reference `58`, with `application_auth_replaced=false`; not applied here.
- `05_INFRASTRUCTURE/terraform/modules/nomad-lab` — comparison-only private lab contract from reference `58`, enforcing `primary_runtime=ecs-fargate` and `comparison_only=true`; not applied here.
- The `environments/aws-dev` root never references the certification lab or the four HashiCorp modules; no Terraform state, plan, tfvars or backend file exists in this slice.

## Local validation (offline, executed)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
bash 04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/run-local-validation.sh
```

The runner performs Python compilation/shell syntax checks, Terraform format/structure preservation checks, scanner, unit and mutation tests, validator, planner dry-run, existing Terraform structure/secret gates, cache/state residue checks and reference/map verifier. The runner itself needs no Docker daemon; separate from it, the Vault drill was executed locally on 2026-12-20 using pinned `hashicorp/vault` and `postgres` images. No Packer build, AWS/cloud credential, cloud API or paid resource is required or used.

## Documented certification lab procedure

The Vault drill was executed locally on 2026-12-20 against disposable pinned containers on loopback-only published ports (`127.0.0.1:18200`, `127.0.0.1:15436`), then torn down with residual checks; real redacted evidence is recorded in reference `59` doc. That run fixed two plan/config defects found at runtime: `--network none` cannot publish ports, and `DROP ROLE` failed until `DROP OWNED BY "{{name}}"` preceded it in `order-revoke.sql`/`database-roles.json`.

Consul, Packer, Boundary and Nomad runtime steps, Packer build/scan, Terraform apply and cloud actions remain **NOT EXECUTED** because no verified pinned images/binaries for them are present locally and official exam/product version verification remains `NOT EXECUTED`. Future execution requires separate explicit human approval, official exam/product version verification, a disposable local time-box, loopback-only ports, runtime secret references from approved secret storage (never committed), a named owner, budget/expiry/time-box stop condition and teardown/residual owner. Revoke tokens/leases/sessions before teardown, remove containers/temp files, and confirm no residual container, listener, file or cloud resource remains. Any later approved cloud lab can incur billing lag; billing lag is possible, and **zero cost is never claimed**.

No feature parity, cross-cloud equivalence, PQC, managed HCP, exam-version verification or zero-cost claim is made.
````

### File 3 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/catalog/certification-map.json` — NEW (file 3 of 33 for reference 59)

Purpose: Machine-readable certification practice-domain map, runtime decision, forbidden claims, official URLs and module integration boundaries.

````json
{
  "reference": "59",
  "title": "HashiCorp Certification Hands-On Path — Vault, Consul, Packer, Boundary and Nomad",
  "status": "LOCAL_OFFLINE_HANDS_ON_PATH_ONLY",
  "official_source_verification": {
    "required_before_study_or_lab": true,
    "status": "NOT EXECUTED",
    "exam_versions_claimed": false,
    "note": "Exam names, versions, domain weights, prerequisites and product versions must be verified against official HashiCorp certification and product documentation before study or any lab execution. This catalog maps practice domains only; it is not a question dump, does not guarantee an exam outcome and makes no current-exam-version claim.",
    "official_urls": [
      "https://developer.hashicorp.com/certifications",
      "https://developer.hashicorp.com/vault/docs",
      "https://developer.hashicorp.com/consul/docs",
      "https://developer.hashicorp.com/packer/docs",
      "https://developer.hashicorp.com/boundary/docs",
      "https://developer.hashicorp.com/nomad/docs"
    ]
  },
  "runtime_decision": {
    "primary_runtime": "ecs-fargate",
    "vault_secret_manager": "Vault reference 43 remains the only secret manager",
    "consul_kv": "non-secret feature/config data only",
    "packer_scope": "immutable EC2 AMI for EC2-hosted platform components only; never ECS Fargate container images",
    "boundary_scope": "advanced operator access and Vault credential brokering only; never OIDC/JWT application authentication",
    "nomad_scope": "comparison-only teaching lab; adopting Nomad as primary runtime requires a new ADR",
    "aws_cloud_actions": "NOT EXECUTED"
  },
  "products": {
    "vault": {
      "certification_area": "Vault Associate/Operations-style domains (verify current official exam guide/version)",
      "required_practice_domains": [
        "dev server and configuration model",
        "auth methods and least-privilege policies",
        "KV v2 versioning and metadata",
        "database secrets engine dynamic credentials",
        "lease issuance, renewal and revocation",
        "token revocation",
        "audit devices and log redaction",
        "seal/unseal and auto-unseal concepts"
      ],
      "configs": [
        "vault/policies/order-service-readonly.hcl",
        "vault/policies/payment-service-isolated.hcl",
        "vault/database-config-drill.json",
        "vault/database-roles.json",
        "vault/audit-device.json"
      ],
      "drill": "drills/vault.json",
      "terraform_integration": "future modules/hashicorp-vault is NOT CREATED in this slice; cloud Vault remains approval-gated per reference 43 CLOUD_VAULT_LAB.md and COMP-01 HC-01..HC-03"
    },
    "consul": {
      "certification_area": "Consul Associate-style domains (verify current official exam guide/version)",
      "required_practice_domains": [
        "server and agent configuration",
        "service registration and HTTP health checks",
        "non-secret KV configuration",
        "ACL default-deny and token scoping",
        "service intentions and optional Connect mesh/mTLS concepts",
        "UI disabled and local script checks disabled for the isolated lab"
      ],
      "configs": [
        "consul/consul.hcl",
        "consul/agent-service.hcl",
        "consul/kv-non-secret.json",
        "consul/intentions.hcl"
      ],
      "drill": "drills/consul.json",
      "terraform_integration": "05_INFRASTRUCTURE/terraform/modules/consul (reference 58 existing private module; not applied here)"
    },
    "packer": {
      "certification_area": "Packer-style image build domains (verify current official exam guide/version and certification availability)",
      "required_practice_domains": [
        "HCL2 template and pinned required plugin",
        "builder and source image/checksum inputs",
        "immutable AMI naming, tags and manifest",
        "provisioner script with pinned archive SHA-256 verification",
        "encrypted boot, IMDSv2 and no public IP",
        "validate/build/inspect and image scan contract",
        "Fargate image exclusion"
      ],
      "configs": [
        "packer/cert-ami.pkr.hcl",
        "packer/install-cert-components.sh"
      ],
      "drill": "drills/packer.json",
      "terraform_integration": "05_INFRASTRUCTURE/terraform/modules/hashicorp-packer (reference 58 existing private builder/IAM/scan contract module; not applied here)"
    },
    "boundary": {
      "certification_area": "Boundary-style operator access domains (verify current official exam guide/version and certification availability)",
      "required_practice_domains": [
        "controller and worker configuration",
        "target and session-access boundaries",
        "Vault credential brokering through environment references",
        "authorization and audit evidence",
        "bounded session duration and revocation",
        "explicit separation from application OIDC/JWT authentication"
      ],
      "configs": [
        "boundary/controller.hcl",
        "boundary/worker.hcl",
        "boundary/targets.json"
      ],
      "drill": "drills/boundary.json",
      "terraform_integration": "05_INFRASTRUCTURE/terraform/modules/boundary (reference 58 existing private module; not applied here)"
    },
    "nomad": {
      "certification_area": "Nomad Associate-style domains (verify current official exam guide/version)",
      "required_practice_domains": [
        "server and client configuration",
        "ACL enabled and runtime secret references only",
        "job specification with pinned digest image",
        "scheduler/placement comparison concepts",
        "comparison-only boundary with ECS Fargate primary runtime"
      ],
      "configs": [
        "nomad/server.hcl",
        "nomad/client.hcl",
        "nomad/cert-probe.nomad.hcl"
      ],
      "drill": "drills/nomad.json",
      "terraform_integration": "05_INFRASTRUCTURE/terraform/modules/nomad-lab (reference 58 existing comparison-only private module; not applied here)"
    }
  },
  "forbidden_claims": [
    "exam version verified",
    "exam pass guaranteed",
    "product binaries executed",
    "docker drills executed",
    "packer build or AMI scan executed",
    "cloud resource created",
    "zero cost",
    "feature parity",
    "cross-cloud equivalence",
    "Vault replaced",
    "Boundary replaces OIDC or JWT",
    "Nomad is primary runtime"
  ]
}
````

### File 4 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/policies/order-service-readonly.hcl` — NEW (file 4 of 33 for reference 59)

Purpose: Least-privilege Vault policy for the synthetic order service: order KV read/metadata, own dynamic DB role, explicit deny on payment paths.

````hcl
# Reference 59 certification drill policy — order-service least privilege.
# Local dev lab only. No wildcard admin and no payment-service path.
path "secret/data/ecom/cert/order/config" {
  capabilities = ["read"]
}

path "secret/metadata/ecom/cert/order/config" {
  capabilities = ["read", "list"]
}

path "database/creds/cert-order-readonly" {
  capabilities = ["read"]
}

path "secret/data/ecom/cert/payment/*" {
  capabilities = ["deny"]
}
````

### File 5 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/policies/payment-service-isolated.hcl` — NEW (file 5 of 33 for reference 59)

Purpose: Least-privilege Vault policy for the synthetic payment service: payment KV read/metadata, own dynamic DB role, explicit deny on order paths.

````hcl
# Reference 59 certification drill policy — payment-service isolation.
# Local dev lab only. Dynamic database credentials are short-lived and revocable.
path "secret/data/ecom/cert/payment/config" {
  capabilities = ["read"]
}

path "secret/metadata/ecom/cert/payment/config" {
  capabilities = ["read", "list"]
}

path "database/creds/cert-payment-owner" {
  capabilities = ["read"]
}

path "secret/data/ecom/cert/order/*" {
  capabilities = ["deny"]
}

path "database/creds/cert-order-readonly" {
  capabilities = ["deny"]
}
````

### File 6 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/database-config-drill.json` — NEW (file 6 of 33 for reference 59)

Purpose: Database secrets engine configuration drill for a synthetic loopback PostgreSQL endpoint.

````json
{
  "name": "cert-postgres",
  "plugin_name": "postgresql-database-plugin",
  "allowed_roles": [
    "cert-order-readonly",
    "cert-payment-owner"
  ],
  "connection_url": "postgresql://{{username}}:{{password}}@cert-postgres:5432/cert_lab?sslmode=disable",
  "username": "cert_vault_admin",
  "verify_connection": true,
  "rotation_period": "0",
  "notes": "Synthetic local drill only. The database is reached by the pinned PostgreSQL container's network alias cert-postgres on the disposable ecom-cert-lab bridge; no host 0.0.0.0 exposure. Runtime database admin credential is supplied during an approved local drill and is never committed; sslmode=disable is a loopback-only teaching exception, not a production setting."
}
````

### File 7 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/database-roles.json` — NEW (file 7 of 33 for reference 59)

Purpose: Bounded-TTL dynamic credential roles with creation and revocation statements for cert_items and cert_payments only.

````json
{
  "roles": {
    "cert-order-readonly": {
      "db_name": "cert-postgres",
      "default_ttl": "5m",
      "max_ttl": "15m",
      "creation_statements": [
        "CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}';",
        "GRANT CONNECT ON DATABASE cert_lab TO \"{{name}}\";",
        "GRANT USAGE ON SCHEMA public TO \"{{name}}\";",
        "GRANT SELECT ON TABLE cert_items TO \"{{name}}\";"
      ],
      "revocation_statements": [
        "DROP OWNED BY \"{{name}}\";",
        "DROP ROLE IF EXISTS \"{{name}}\";"
      ]
    },
    "cert-payment-owner": {
      "db_name": "cert-postgres",
      "default_ttl": "5m",
      "max_ttl": "15m",
      "creation_statements": [
        "CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}';",
        "GRANT CONNECT ON DATABASE cert_payment TO \"{{name}}\";",
        "GRANT USAGE ON SCHEMA public TO \"{{name}}\";",
        "GRANT SELECT, INSERT, UPDATE ON TABLE cert_payments TO \"{{name}}\";"
      ],
      "revocation_statements": [
        "DROP OWNED BY \"{{name}}\";",
        "DROP ROLE IF EXISTS \"{{name}}\";"
      ]
    }
  },
  "notes": "Placeholders are Vault template inputs resolved at runtime. No real password, username suffix or token is stored in this file."
}
````

### File 8 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/order-role.sql` — NEW (file 8 of 33 for reference 59)

Purpose: SQL creation statements for the synthetic cert-order-readonly dynamic database role: bounded login, connect/usage and SELECT on cert_items only.

````sql
CREATE ROLE "{{name}}" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}';
GRANT CONNECT ON DATABASE cert_lab TO "{{name}}";
GRANT USAGE ON SCHEMA public TO "{{name}}";
GRANT SELECT ON TABLE cert_items TO "{{name}}";
````

### File 9 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/order-revoke.sql` — NEW (file 9 of 33 for reference 59)

Purpose: SQL revocation statements that drop privileges owned by the synthetic dynamic role before dropping the role, fixing PostgreSQL dependent-object revocation at runtime.

````sql
DROP OWNED BY "{{name}}";
DROP ROLE IF EXISTS "{{name}}";
````

### File 10 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/vault/audit-device.json` — NEW (file 10 of 33 for reference 59)

Purpose: File audit device contract with log_raw false, hmac_accessor true and local temporary log path.

````json
{
  "type": "file",
  "path": "cert-file",
  "options": {
    "file_path": "/tmp/ecom-cert-vault-audit.log",
    "log_raw": "false",
    "hmac_accessor": "true",
    "mode": "0600"
  },
  "notes": "Local file audit device for certification drills only. Raw secret logging is disabled and log_raw=false; remove local audit logs during teardown and never commit them."
}
````

### File 11 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/consul/consul.hcl` — NEW (file 11 of 33 for reference 59)

Purpose: Loopback Consul server with ACL default deny, local script checks disabled, UI disabled and optional Connect block.

````hcl
# Reference 59 isolated local Consul certification drill server.
# Non-secret discovery/config only; Vault remains the only secret manager.
datacenter = "dc1"
node_name  = "ecom-cert-consul-1"
data_dir   = "/tmp/ecom-cert-consul"
server     = true
bootstrap_expect = 1
bind_addr  = "127.0.0.1"
client_addr = "127.0.0.1"
enable_local_script_checks = false

ui_config {
  enabled = false
}

ports {
  http     = 8510
  dns      = 8610
  grpc     = -1
  grpc_tls = -1
}

acl {
  enabled        = true
  default_policy = "deny"
}

connect {
  enabled = true
}

telemetry {
  disable_hostname = true
}
````

### File 12 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/consul/agent-service.hcl` — NEW (file 12 of 33 for reference 59)

Purpose: Synthetic service registration and HTTP health check for /health/ready on loopback.

````hcl
# Non-secret service registration + HTTP readiness check for reference 59 drills.
service {
  name    = "ecom-cert-probe"
  port    = 8089
  tags    = ["cert-drill", "synthetic", "non-secret"]
  address = "127.0.0.1"

  check {
    id       = "ecom-cert-probe-ready"
    name     = "ecom-cert-probe /health/ready"
    http     = "http://127.0.0.1:8089/health/ready"
    interval = "10s"
    timeout  = "2s"
  }
}
````

### File 13 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/consul/kv-non-secret.json` — NEW (file 13 of 33 for reference 59)

Purpose: Non-secret feature/config fixture with explicit prohibition on credentials or tokens.

````json
{
  "feature": {
    "ecom-cert-order": {
      "checkout_enabled": "false"
    },
    "ecom-cert-probe": {
      "readiness_path": "/health/ready",
      "timeout_ms": "2000"
    }
  },
  "non_secret_only": true,
  "notes": "Consul KV drill values are non-secret feature/config flags only. Never place credentials, tokens, connection strings or private keys here; use Vault reference 43."
}
````

### File 14 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/consul/intentions.hcl` — NEW (file 14 of 33 for reference 59)

Purpose: Default-deny service intentions allowing only the synthetic order service to call the probe.

````hcl
# Consul service intentions for the optional Connect/mesh certification drill.
# Default deny; only the synthetic order probe source may call ecom-cert-probe.
Kind = "service-intentions"
Name = "ecom-cert-probe"

Sources = [
  {
    Name   = "ecom-cert-order"
    Action = "allow"
  },
  {
    Name   = "*"
    Action = "deny"
  }
]
````

### File 15 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/packer/cert-ami.pkr.hcl` — NEW (file 15 of 33 for reference 59)

Purpose: Packer HCL2 template: pinned amazon plugin 1.8.4, base image checksum, archive SHA-256 inputs, KMS/encrypted boot/IMDSv2/no public IP/tags/manifest, EC2 only.

````hcl
# Packer HCL2 template for reference 59 immutable HashiCorp component AMIs.
# Scope: Consul/Boundary/Nomad EC2-hosted lab servers only. Never use Packer for ECS Fargate container images.
# Cloud Vault remains approval-gated per reference 43; Vault drills use the local lab only.
packer {
  required_plugins {
    amazon = {
      version = "= 1.8.4"
      source  = "github.com/hashicorp/amazon"
    }
  }
}

variable "aws_region" {
  type        = string
  description = "Approved disposable AWS region for builder and AMI."
}

variable "source_ami" {
  type        = string
  description = "Pinned base/source AMI ID approved for the disposable build."
}

variable "base_image_checksum" {
  type        = string
  description = "Pinned SHA-256 checksum of the approved base image/source artifact."
  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.base_image_checksum))
    error_message = "base_image_checksum must be sha256:<64 lowercase hex>."
  }
}

variable "consul_version" {
  type        = string
  default     = "1.20.1"
  description = "Candidate Consul version; verify official release notes/artifact checksum before an approved build."
}

variable "consul_sha256" {
  type        = string
  description = "Official SHA-256 checksum for the pinned Consul linux_amd64 archive."
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.consul_sha256))
    error_message = "consul_sha256 must be 64 lowercase hex characters."
  }
}

variable "boundary_version" {
  type        = string
  default     = "0.19.0"
  description = "Candidate Boundary version; verify official release notes/artifact checksum before an approved build."
}

variable "boundary_sha256" {
  type        = string
  description = "Official SHA-256 checksum for the pinned Boundary linux_amd64 archive."
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.boundary_sha256))
    error_message = "boundary_sha256 must be 64 lowercase hex characters."
  }
}

variable "nomad_version" {
  type        = string
  default     = "1.10.0"
  description = "Candidate Nomad version; verify official release notes/artifact checksum before an approved build."
}

variable "nomad_sha256" {
  type        = string
  description = "Official SHA-256 checksum for the pinned Nomad linux_amd64 archive."
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.nomad_sha256))
    error_message = "nomad_sha256 must be 64 lowercase hex characters."
  }
}

variable "artifact_base_url" {
  type        = string
  default     = "https://releases.hashicorp.com"
  description = "Official HashiCorp release base URL verified before an approved build."
}

variable "kms_key_id" {
  type        = string
  description = "Approved KMS key ID/ARN for encrypted builder volumes and AMI snapshots."
}

variable "subnet_id" {
  type        = string
  description = "Approved private build subnet ID (no public IP association)."
}

variable "security_group_id" {
  type        = string
  description = "Approved temporary builder security group ID."
}

variable "builder_instance_profile" {
  type        = string
  description = "Least-privilege builder instance profile from the isolated Terraform module."
}

variable "ami_name_prefix" {
  type        = string
  description = "Unique immutable AMI name approved for the time-boxed certification lab; never a latest tag."
}

variable "environment" {
  type        = string
  default     = "aws-cert-lab"
  description = "Disposable lab environment tag."
}

variable "owner" {
  type        = string
  default     = "course-platform"
  description = "Owner tag."
}

variable "purpose" {
  type        = string
  default     = "hashicorp-certification-practice-lab"
  description = "Purpose tag."
}

variable "expiry" {
  type        = string
  default     = "2026-12-31"
  description = "Expiry/teardown date tag."
}

variable "iac_owner" {
  type        = string
  default     = "terraform-hashicorp-cert-lab"
  description = "IaC owner tag."
}

variable "data_class" {
  type        = string
  default     = "synthetic"
  description = "Data classification tag; synthetic lab data only."
}

variable "cost_center" {
  type        = string
  default     = "ecom-course"
  description = "Cost-center tag."
}

locals {
  common_tags = {
    env                 = var.environment
    owner               = var.owner
    purpose             = var.purpose
    expiry              = var.expiry
    iac-owner           = var.iac_owner
    data-class          = var.data_class
    cost-center         = var.cost_center
    track               = "hashicorp-certification-lab"
    image-kind          = "immutable-ec2-hashicorp-node"
    base-image-checksum = var.base_image_checksum
    consul-version      = var.consul_version
    boundary-version    = var.boundary_version
    nomad-version       = var.nomad_version
  }
}

source "amazon-ebs" "cert_node" {
  ami_name                    = var.ami_name_prefix
  instance_type               = "t3.micro"
  region                      = var.aws_region
  source_ami                  = var.source_ami
  ssh_username                = "ec2-user"
  subnet_id                   = var.subnet_id
  security_group_ids          = [var.security_group_id]
  associate_public_ip_address = false
  iam_instance_profile        = var.builder_instance_profile
  encrypt_boot                = true
  kms_key_id                  = var.kms_key_id
  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }
  tags            = local.common_tags
  run_tags        = local.common_tags
  run_volume_tags = local.common_tags
  snapshot_tags   = local.common_tags
}

build {
  sources = ["source.amazon-ebs.cert_node"]

  provisioner "shell" {
    inline = [
      "sudo timedatectl set-timezone UTC || true",
      "sudo mkdir -p /opt/hashicorp-cert-lab",
      "sudo chmod 0750 /opt/hashicorp-cert-lab",
      "test ! -e /home/ec2-user/.ssh/authorized_keys || sudo chmod 0600 /home/ec2-user/.ssh/authorized_keys"
    ]
  }

  provisioner "shell" {
    script = "install-cert-components.sh"
    environment_vars = [
      "CONSUL_VERSION=${var.consul_version}",
      "CONSUL_SHA256=${var.consul_sha256}",
      "BOUNDARY_VERSION=${var.boundary_version}",
      "BOUNDARY_SHA256=${var.boundary_sha256}",
      "NOMAD_VERSION=${var.nomad_version}",
      "NOMAD_SHA256=${var.nomad_sha256}",
      "ARTIFACT_BASE_URL=${var.artifact_base_url}"
    ]
  }

  post-processor "manifest" {
    output = "packer-manifest.json"
  }
}
````

### File 16 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/packer/install-cert-components.sh` — NEW (file 16 of 33 for reference 59)

Purpose: Checksum-verified Consul/Boundary/Nomad binary installer with disabled-by-default systemd units and no secrets.

````bash
#!/usr/bin/env bash
# Reference 59 Packer provisioner for the isolated EC2-hosted certification lab.
# Downloads official release archives, verifies pinned SHA-256 checksums and
# installs binaries plus disabled-by-default systemd units. Run only inside an
# approved disposable Packer build with verified official release sources.
# No credentials or runtime configuration values belong in this script.
set -euo pipefail

: "${CONSUL_VERSION:?CONSUL_VERSION is required}"
: "${CONSUL_SHA256:?CONSUL_SHA256 is required}"
: "${BOUNDARY_VERSION:?BOUNDARY_VERSION is required}"
: "${BOUNDARY_SHA256:?BOUNDARY_SHA256 is required}"
: "${NOMAD_VERSION:?NOMAD_VERSION is required}"
: "${NOMAD_SHA256:?NOMAD_SHA256 is required}"
: "${ARTIFACT_BASE_URL:=https://releases.hashicorp.com}"

for checksum in "$CONSUL_SHA256" "$BOUNDARY_SHA256" "$NOMAD_SHA256"; do
  if [[ ! "$checksum" =~ ^[0-9a-f]{64}$ ]]; then
    echo "checksum must be 64 lowercase hex characters" >&2
    exit 1
  fi
done

if ! command -v unzip >/dev/null 2>&1; then
  sudo dnf install -y unzip
fi

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

install_cert_binary() {
  local product="$1" version="$2" checksum="$3"
  local archive="$tmp_dir/${product}_${version}_linux_amd64.zip"
  curl --fail --silent --show-error --location \
    "${ARTIFACT_BASE_URL}/${product}/${version}/${product}_${version}_linux_amd64.zip" \
    --output "$archive"
  printf '%s  %s\n' "$checksum" "$archive" | sha256sum --check --status -
  unzip -q "$archive" -d "$tmp_dir/$product"
  sudo install -m 0755 "$tmp_dir/$product/$product" "/usr/local/bin/$product"
}

install_cert_binary consul "$CONSUL_VERSION" "$CONSUL_SHA256"
install_cert_binary boundary "$BOUNDARY_VERSION" "$BOUNDARY_SHA256"
install_cert_binary nomad "$NOMAD_VERSION" "$NOMAD_SHA256"

sudo useradd --system --home-dir /var/lib/ecom-cert-consul --shell /sbin/nologin cert-consul 2>/dev/null || true
sudo useradd --system --home-dir /var/lib/ecom-cert-boundary --shell /sbin/nologin cert-boundary 2>/dev/null || true
sudo useradd --system --home-dir /var/lib/ecom-cert-nomad --shell /sbin/nologin cert-nomad 2>/dev/null || true
sudo install -d -m 0750 -o cert-consul -g cert-consul /var/lib/ecom-cert-consul /etc/ecom-cert-consul.d
sudo install -d -m 0750 -o cert-boundary -g cert-boundary /var/lib/ecom-cert-boundary /etc/ecom-cert-boundary.d
sudo install -d -m 0750 -o cert-nomad -g cert-nomad /var/lib/ecom-cert-nomad /etc/ecom-cert-nomad.d
sudo install -d -m 0750 -o root -g root /opt/hashicorp-cert-lab

write_cert_unit() {
  local name="$1" description="$2" user="$3" command="$4" config_arg="$5"
  sudo tee "/etc/systemd/system/${name}.service" >/dev/null <<UNIT
[Unit]
Description=${description}
After=network-online.target
Wants=network-online.target

[Service]
User=${user}
Group=${user}
ExecStart=${command} ${config_arg}
Restart=on-failure
RestartSec=5
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
UNIT
}

write_cert_unit "ecom-cert-consul" "HashiCorp Consul server (certification practice AMI)" "cert-consul" "/usr/local/bin/consul" "agent -config-dir=/etc/ecom-cert-consul.d"
write_cert_unit "ecom-cert-boundary-controller" "HashiCorp Boundary controller (certification practice AMI)" "cert-boundary" "/usr/local/bin/boundary" "server -config=/etc/ecom-cert-boundary.d/controller.hcl"
write_cert_unit "ecom-cert-boundary-worker" "HashiCorp Boundary worker (certification practice AMI)" "cert-boundary" "/usr/local/bin/boundary" "server -config=/etc/ecom-cert-boundary.d/worker.hcl"
write_cert_unit "ecom-cert-nomad" "HashiCorp Nomad comparison-only agent (certification practice AMI)" "cert-nomad" "/usr/local/bin/nomad" "agent -config-dir=/etc/ecom-cert-nomad.d"

sudo systemctl daemon-reload
sudo systemctl disable ecom-cert-consul ecom-cert-boundary-controller ecom-cert-boundary-worker ecom-cert-nomad >/dev/null 2>&1 || true
````

### File 17 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/boundary/controller.hcl` — NEW (file 17 of 33 for reference 59)

Purpose: Boundary controller candidate config referencing Vault HTTPS and environment-only secret references.

````hcl
# Reference 59 Boundary certification drill controller (candidate static config).
# Boundary is advanced operator access ONLY and never application OIDC/JWT authentication.
# Runtime database URL, KMS root key and Vault references come from approved runtime secrets.
disable_mlock = true

listener "tcp" {
  address     = "127.0.0.1:9210"
  purpose     = "api"
  tls_disable = true
}

controller {
  name        = "ecom-cert-boundary-controller"
  description = "Isolated reference 59 operator-access certification drill controller"

  database {
    url = "env://BOUNDARY_DATABASE_URL"
  }
}

vault {
  address = "https://vault.ecom.internal:8200"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}

# Loopback TLS is disabled only for this local teaching drill. KMS/worker auth
# material is runtime-provided; verify official Boundary version/config syntax
# before any approved lab execution.
````

### File 18 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/boundary/worker.hcl` — NEW (file 18 of 33 for reference 59)

Purpose: Boundary worker candidate config with upstream controller reference and environment-only Vault reference.

````hcl
# Reference 59 Boundary certification drill worker (candidate static config).
disable_mlock = true

listener "tcp" {
  address     = "127.0.0.1:9212"
  purpose     = "proxy"
  tls_disable = true
}

worker {
  name              = "ecom-cert-boundary-worker-1"
  description       = "Isolated reference 59 operator-access certification drill worker"
  public_addr       = "127.0.0.1:9212"
  initial_upstreams = ["127.0.0.1:9210"]
}

vault {
  address = "https://vault.ecom.internal:8200"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}

# Worker auth/KMS material is supplied at runtime from approved secret storage;
# no static tokens or keys are embedded in this file.
````

### File 19 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/boundary/targets.json` — NEW (file 19 of 33 for reference 59)

Purpose: Synthetic loopback target, 300-second session cap and vault-generic credential library for cert-order-readonly.

````json
{
  "targets": [
    {
      "name": "cert-order-db-operator-target",
      "type": "tcp",
      "address": "127.0.0.1",
      "default_port": 2222,
      "session_max_seconds": 300,
      "credential_library": {
        "type": "vault-generic",
        "vault_path": "database/creds/cert-order-readonly",
        "vault_address": "https://vault.ecom.internal:8200",
        "vault_token_ref": "env://BOUNDARY_VAULT_TOKEN"
      },
      "description": "Synthetic local operator-access drill target only; never on the application request path."
    }
  ],
  "not_application_auth": true,
  "application_oidc_jwt_unchanged": true,
  "notes": "Runtime Vault token and brokered lease values are resolved from environment/approved secret storage. Session duration is deliberately bounded for time-boxed drills; revoke the session/lease and stop controller/worker during teardown."
}
````

### File 20 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/nomad/server.hcl` — NEW (file 20 of 33 for reference 59)

Purpose: Comparison-only Nomad server configuration with loopback bind, ACL enabled and telemetry hostname disabled.

````hcl
# Reference 59 Nomad comparison-only certification server configuration.
# ECS Fargate remains the primary platform runtime; Nomad is not the primary runtime.
datacenter = "dc1"
data_dir   = "/tmp/ecom-cert-nomad-server"
name       = "ecom-cert-nomad-server-1"
bind_addr  = "127.0.0.1"

server {
  enabled          = true
  bootstrap_expect = 1
}

acl {
  enabled = true
}

telemetry {
  disable_hostname = true
}

# ACL bootstrap tokens and TLS material are runtime-provided and never embedded here.
````

### File 21 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/nomad/client.hcl` — NEW (file 21 of 33 for reference 59)

Purpose: Comparison-only Nomad client configuration with loopback bind and ACL enabled.

````hcl
# Reference 59 Nomad comparison-only certification client configuration.
datacenter = "dc1"
data_dir   = "/tmp/ecom-cert-nomad-client"
name       = "ecom-cert-nomad-client-1"
bind_addr  = "127.0.0.1"

client {
  enabled = true
}

acl {
  enabled = true
}

telemetry {
  disable_hostname = true
}

# Runtime secrets/ACL tokens are supplied from approved secret storage; none are embedded.
````

### File 22 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/nomad/cert-probe.nomad.hcl` — NEW (file 22 of 33 for reference 59)

Purpose: Comparison-only synthetic probe job pinned to Python image digest.

````hcl
# Reference 59 Nomad comparison-only synthetic probe job for certification drills.
# Not the primary runtime; ECS Fargate remains primary and any adoption needs a new ADR.
job "ecom-cert-probe" {
  datacenters = ["dc1"]
  type        = "service"

  group "probe" {
    count = 1

    network {
      port "http" {
        to = 8080
      }
    }

    task "probe" {
      driver = "docker"

      config {
        image   = "python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c"
        command = "python3"
        args    = ["-m", "http.server", "8080"]
        ports   = ["http"]
      }

      resources {
        cpu    = 100
        memory = 128
      }
    }
  }
}
````

### File 23 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/vault.json` — NEW (file 23 of 33 for reference 59)

Purpose: Vault practice drill: domains, prerequisites, local commands, negative/revocation drills, UI/CLI navigation, teardown and residual checks.

````json
{
  "product": "vault",
  "title": "Vault certification drills: KV v2, least-privilege policies, dynamic database credentials, leases, revocation and audit",
  "reference": "59",
  "status": "NOT EXECUTED",
  "local_only": true,
  "time_box_minutes": 45,
  "official_exam_version": "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
  "prerequisites": [
    "Read reference 43 local Vault lab and 02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md non-negotiable rules.",
    "Docker daemon running locally with a verified pinned Vault image digest (reference 43 verified digest may be reused after re-verification) and loopback-only ports.",
    "No AWS/Azure/GCP credentials, cloud profiles or production secrets; only synthetic local lab values and ephemeral runtime tokens.",
    "Use a disposable local time-box and remove containers, volumes, audit logs and shell variables during teardown."
  ],
  "domains": [
    "dev server versus server configuration and in-memory limits",
    "auth methods and least-privilege policy paths",
    "KV v2 versioning, metadata and rollback",
    "database secrets engine configuration and dynamic credential roles",
    "lease renewal, lease revocation and immediate credential invalidation",
    "token creation and revocation",
    "file audit device with log_raw=false and HTTP audit access log disabled",
    "seal/unseal and auto-unseal concepts verified from official documentation"
  ],
  "steps": [
    {
      "id": "V1",
      "goal": "Start an isolated loopback Vault dev server and keep the ephemeral root token only in shell memory.",
      "commands": [
        "export VAULT_CERT_IMAGE=\"hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6\"",
        "export VAULT_ROOT_REF=\"$(openssl rand -hex 24)\"",
        "docker network create ecom-cert-lab",
        "docker run -d --name ecom-cert-vault --network ecom-cert-lab -p 127.0.0.1:18200:8200 --log-driver none -e VAULT_DEV_ROOT_TOKEN_ID=\"$VAULT_ROOT_REF\" -e VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200 \"$VAULT_CERT_IMAGE\" server -dev",
        "export VAULT_ADDR=\"http://127.0.0.1:18200\"",
        "export VAULT_TOKEN=\"$VAULT_ROOT_REF\"",
        "vault status"
      ],
      "expected": "Vault dev server responds only on 127.0.0.1:18200 (no 0.0.0.0 host publish) on the disposable ecom-cert-lab bridge; root token is not printed or written into the repository; container logs use --log-driver none."
    },
    {
      "id": "V2",
      "goal": "Enable an audit device with raw logging disabled, then write and version a synthetic KV v2 record.",
      "commands": [
        "vault audit enable file file_path=/tmp/ecom-cert-vault-audit.log log_raw=false hmac_accessor=true mode=0600",
        "vault kv put secret/ecom/cert/order/config checkout_enabled=false synthetic_only=true",
        "vault kv put secret/ecom/cert/order/config checkout_enabled=false synthetic_only=true revision=2",
        "vault kv get -version=1 secret/ecom/cert/order/config",
        "vault kv metadata get secret/ecom/cert/order/config"
      ],
      "expected": "Audit device is enabled; KV v2 shows two versions and metadata; only synthetic non-secret flags are stored."
    },
    {
      "id": "V3",
      "goal": "Write scoped policies and create child tokens to verify allow/deny boundaries.",
      "commands": [
        "vault policy write cert-order-readonly vault/policies/order-service-readonly.hcl",
        "vault policy write cert-payment-isolated vault/policies/payment-service-isolated.hcl",
        "export ORDER_CERT_TOKEN=\"$(vault token create -policy=cert-order-readonly -ttl=10m -field=token)\"",
        "VAULT_TOKEN=\"$ORDER_CERT_TOKEN\" vault kv get secret/ecom/cert/order/config",
        "vault token lookup \"$ORDER_CERT_TOKEN\""
      ],
      "expected": "Order child token reads only the order path and has a bounded TTL; no root token is used for policy tests."
    },
    {
      "id": "V4",
      "goal": "Configure the PostgreSQL database secrets engine and issue short-lived dynamic credentials.",
      "commands": [
        "export POSTGRES_CERT_IMAGE=\"postgres@sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328\"",
        "docker run -d --name ecom-cert-postgres --network ecom-cert-lab --network-alias cert-postgres -p 127.0.0.1:15436:5432 -e POSTGRES_USER=\"$CERT_DB_ADMIN_REF\" -e POSTGRES_PASSWORD=\"$CERT_DB_ADMIN_PASSWORD_REF\" -e POSTGRES_DB=cert_lab \"$POSTGRES_CERT_IMAGE\"",
        "docker exec -e PGPASSWORD=\"$CERT_DB_ADMIN_PASSWORD_REF\" ecom-cert-postgres psql -U \"$CERT_DB_ADMIN_REF\" -d cert_lab -v ON_ERROR_STOP=1 -c \"CREATE TABLE cert_items (id INT PRIMARY KEY, name TEXT NOT NULL); INSERT INTO cert_items VALUES (1, 'synthetic');\"",
        "vault secrets enable database",
        "vault write database/config/cert-postgres plugin_name=postgresql-database-plugin allowed_roles=cert-order-readonly,cert-payment-owner connection_url='postgresql://{{username}}:{{password}}@cert-postgres:5432/cert_lab?sslmode=disable' username=\"$CERT_DB_ADMIN_REF\" password=\"$CERT_DB_ADMIN_PASSWORD_REF\"",
        "vault write database/roles/cert-order-readonly db_name=cert-postgres default_ttl=5m max_ttl=15m creation_statements=@vault/order-role.sql revocation_statements=@vault/order-revoke.sql",
        "vault read database/creds/cert-order-readonly",
        "vault lease renew \"$CERT_ORDER_LEASE_ID\"",
        "vault lease revoke \"$CERT_ORDER_LEASE_ID\""
      ],
      "expected": "Pinned PostgreSQL container seeds only synthetic cert_items data; dynamic order credentials have bounded TTL; renewal returns a bounded lease; revoking the lease invalidates the generated database credential and drops the role."
    }
  ],
  "negative_drills": [
    {
      "id": "VN1",
      "goal": "Order token must be denied payment path and payment token must be denied order path.",
      "commands": [
        "VAULT_TOKEN=\"$ORDER_CERT_TOKEN\" vault kv get secret/ecom/cert/payment/config",
        "VAULT_TOKEN=\"$PAYMENT_CERT_TOKEN\" vault kv get secret/ecom/cert/order/config"
      ],
      "expected": "Both requests return HTTP 403 permission denied; no fallback to root token."
    },
    {
      "id": "VN2",
      "goal": "Revoked token and revoked lease can no longer be used.",
      "commands": [
        "vault token revoke \"$ORDER_CERT_TOKEN\"",
        "VAULT_TOKEN=\"$ORDER_CERT_TOKEN\" vault token lookup",
        "vault lease revoke \"$CERT_ORDER_LEASE_ID\"",
        "psql \"$CERT_REVOKED_DB_URL\" -c 'select 1'"
      ],
      "expected": "Token lookup fails after revocation; database login with revoked dynamic credentials fails with authentication error."
    },
    {
      "id": "VN3",
      "goal": "Unsafe policy/admin bypass mutations are rejected by repository validation.",
      "commands": [
        "python3 scripts/validate_certification_lab.py --check-policy-mutations"
      ],
      "expected": "Validator fails if a policy grants wildcard admin, payment/order isolation is removed, TTL exceeds bound, or revocation statements are missing."
    }
  ],
  "revocation_and_teardown": [
    {
      "step": "Revoke all child tokens and outstanding database leases before stopping Vault.",
      "commands": [
        "vault lease revoke -prefix database/creds/",
        "vault token revoke -mode=accessor \"$ORDER_CERT_TOKEN\" || true",
        "vault audit disable cert-file",
        "docker rm -f ecom-cert-vault",
        "docker rm -f ecom-cert-postgres",
        "docker network rm ecom-cert-lab",
        "docker volume prune --filter label=ecom-cert-lab=true || true",
        "unset VAULT_TOKEN VAULT_ROOT_REF ORDER_CERT_TOKEN PAYMENT_CERT_TOKEN CERT_DB_ADMIN_PASSWORD_REF",
        "rm -f /tmp/ecom-cert-vault-audit.log"
      ],
      "expected": "No Vault or PostgreSQL container, network, audit log, token or lease remains; loopback ports 18200 and 15436 are closed."
    }
  ],
  "residual_checks": [
    "docker ps -a --filter name=ecom-cert-vault returns no container.",
    "docker ps -a --filter name=ecom-cert-postgres returns no container and docker network ls shows no ecom-cert-lab network.",
    "ss -ltn or lsof shows no listener on 127.0.0.1:18200 or 127.0.0.1:15436.",
    "No token, password, connection string or audit log is present in the workspace or shell history.",
    "No cloud resource or cloud cost was created; zero cost is never claimed for any later approved cloud lab."
  ],
  "ui_cli_navigation": [
    "CLI: vault status -> vault kv metadata get -> vault policy read -> vault token lookup -> vault list sys/leases -> vault lease revoke.",
    "UI (loopback only, if enabled): Secrets Engines -> secret -> ecom/cert/order/config -> Version history; Policies -> cert-order-readonly/cert-payment-isolated; Access -> Leases -> revoke; Access -> Tokens -> revoke; Audit -> file device.",
    "Seal/unseal: treat auto-unseal and production seal/unseal as official-documentation concepts for an approved server lab; dev mode is in-memory and not production evidence."
  ],
  "honest_limits": [
    "Dev mode is in-memory, single-node and local teaching only; it does not verify production storage, HA, seal/unseal, KMS auto-unseal, upgrades or performance.",
    "Dynamic database credential execution requires a local PostgreSQL container and a runtime admin credential supplied out of band; the executable variant uses pinned PostgreSQL and Vault images, and this file remains a command plan whose planner status is NOT EXECUTED.",
    "No cloud Vault deployment or HCP Vault offering is verified; modules/hashicorp-vault is not created in this slice."
  ]
}
````

### File 24 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/consul.json` — NEW (file 24 of 33 for reference 59)

Purpose: Consul practice drill: service registration, health, non-secret KV, ACL/403, intentions, optional Connect, UI/CLI navigation and teardown.

````json
{
  "product": "consul",
  "title": "Consul certification drills: registration, health checks, non-secret KV, ACL default-deny, intentions and optional Connect",
  "reference": "59",
  "status": "NOT EXECUTED",
  "local_only": true,
  "time_box_minutes": 35,
  "official_exam_version": "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
  "prerequisites": [
    "Read reference 58 Consul configs and 02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md non-negotiable rules.",
    "Docker daemon running locally with a verified pinned Consul image digest supplied through CONSUL_CERT_IMAGE; loopback-only ports.",
    "No cloud credentials, no production services, no secrets in Consul KV, no local script checks, UI disabled.",
    "Disposable local time-box with container/network/KV/token cleanup at the end."
  ],
  "domains": [
    "server and agent config with loopback bind",
    "service registration and HTTP health check",
    "non-secret KV feature/config data",
    "ACL bootstrap, default-deny and token-scoped reads",
    "service intentions with bounded allow and wildcard deny",
    "optional Connect mTLS/mesh concepts verified from official documentation",
    "DNS/HTTP discovery CLI and UI navigation"
  ],
  "steps": [
    {
      "id": "C1",
      "goal": "Start an isolated loopback Consul dev container using a verified pinned digest.",
      "commands": [
        "export CONSUL_CERT_IMAGE=\"${CONSUL_CERT_IMAGE:?pin verified Consul image digest before running}\"",
        "docker run -d --name ecom-cert-consul -p 127.0.0.1:8510:8500 \"$CONSUL_CERT_IMAGE\" agent -dev -bind=127.0.0.1 -client=127.0.0.1 -ui=false",
        "export CONSUL_HTTP_ADDR=\"http://127.0.0.1:8510\"",
        "consul members"
      ],
      "expected": "Single local dev member visible at 127.0.0.1; UI disabled; no listener on 0.0.0.0."
    },
    {
      "id": "C2",
      "goal": "Register a synthetic service and verify HTTP health check status.",
      "commands": [
        "mkdir -p /tmp/ecom-cert-probe/health && printf 'ready' > /tmp/ecom-cert-probe/health/ready",
        "python3 -m http.server 8089 --bind 127.0.0.1 --directory /tmp/ecom-cert-probe &",
        "docker cp consul/agent-service.hcl ecom-cert-consul:/tmp/agent-service.hcl",
        "docker exec ecom-cert-consul consul services register /tmp/agent-service.hcl",
        "consul catalog services",
        "curl -fsS \"$CONSUL_HTTP_ADDR/v1/health/service/ecom-cert-probe?passing=true\""
      ],
      "expected": "Service ecom-cert-probe appears; /health/ready check passes when the synthetic listener responds and becomes critical when stopped."
    },
    {
      "id": "C3",
      "goal": "Write only non-secret feature flags to KV and verify read-back.",
      "commands": [
        "consul kv put ecom/cert/feature/order/checkout_enabled false",
        "consul kv put ecom/cert/feature/probe/readiness_path /health/ready",
        "consul kv get -detailed ecom/cert/feature/order/checkout_enabled",
        "consul kv get -recurse ecom/cert/"
      ],
      "expected": "Only synthetic feature/config values are present in KV; no password, token, key or connection string is written."
    },
    {
      "id": "C4",
      "goal": "Exercise ACL default-deny and service intention allow/deny checks.",
      "commands": [
        "consul acl bootstrap > /tmp/ecom-cert-consul-bootstrap.txt",
        "export CONSUL_HTTP_TOKEN=\"$(awk '/SecretID:/ {print $2}' /tmp/ecom-cert-consul-bootstrap.txt)\"",
        "consul acl policy create -name cert-read-only -rules='service_prefix \"\" { policy = \"read\" } key_prefix \"ecom/cert/\" { policy = \"read\" }'",
        "consul acl token create -policy-name cert-read-only -ttl 10m",
        "curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8510/v1/agent/services",
        "consul intention check ecom-cert-probe ecom-cert-order",
        "consul intention check ecom-cert-probe ecom-cert-other"
      ],
      "expected": "Unauthenticated API call returns 403 under ACL default-deny; bounded token reads allowed paths; intention check allows ecom-cert-order and denies ecom-cert-other."
    },
    {
      "id": "C5",
      "goal": "Study optional Connect service mesh/mTLS configuration without claiming runtime mTLS verification.",
      "commands": [
        "consul connect envoy -help",
        "consul intention match ecom-cert-order"
      ],
      "expected": "Command help and intention match output reviewed against official Consul documentation; no production mesh or certificate authority claim is made."
    }
  ],
  "negative_drills": [
    {
      "id": "CN1",
      "goal": "Default-deny ACL must refuse requests without a valid token.",
      "commands": [
        "CONSUL_HTTP_TOKEN= curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8510/v1/kv/ecom/cert/feature/order/checkout_enabled"
      ],
      "expected": "HTTP 403 permission denied; no anonymous read."
    },
    {
      "id": "CN2",
      "goal": "Health check must transition to critical when the synthetic health endpoint stops.",
      "commands": [
        "pkill -f 'http.server 8089' || true",
        "sleep 12",
        "curl -fsS \"$CONSUL_HTTP_ADDR/v1/health/service/ecom-cert-probe\""
      ],
      "expected": "Check reports critical and passing=true returns no healthy instance."
    },
    {
      "id": "CN3",
      "goal": "Unsafe config mutations are rejected by repository validation.",
      "commands": [
        "python3 scripts/validate_certification_lab.py --check-policy-mutations"
      ],
      "expected": "Validator fails for non-loopback bind, UI enabled, local script checks enabled, ACL default allow, secret-like KV key/value, or missing default-deny intention."
    }
  ],
  "revocation_and_teardown": [
    {
      "step": "Revoke ACL tokens, leave KV cleanup, stop containers and remove local files.",
      "commands": [
        "consul acl token delete \"$CONSUL_ACL_TOKEN_ACCESSOR\" || true",
        "docker rm -f ecom-cert-consul",
        "pkill -f 'http.server 8089' || true",
        "rm -rf /tmp/ecom-cert-probe /tmp/ecom-cert-consul /tmp/ecom-cert-consul-bootstrap.txt",
        "unset CONSUL_HTTP_TOKEN CONSUL_CERT_IMAGE CONSUL_HTTP_ADDR"
      ],
      "expected": "No Consul container, token, KV data directory, probe process or bootstrap file remains."
    }
  ],
  "residual_checks": [
    "docker ps -a --filter name=ecom-cert-consul returns no container.",
    "No listener remains on 127.0.0.1:8510 or 127.0.0.1:8089.",
    "No ACL bootstrap file or service token remains under /tmp or the workspace.",
    "No cloud resource or cloud cost was created."
  ],
  "ui_cli_navigation": [
    "CLI: consul members -> consul services register -> consul catalog services -> consul health checks -> consul kv put/get -> consul acl bootstrap/policy/token -> consul intention check -> consul connect envoy -help.",
    "UI (if explicitly enabled for a later approved session on loopback only): Services -> ecom-cert-probe -> Health Checks; Key/Value -> ecom/cert/feature; Access Controls -> Policies/Tokens; Intentions -> ecom-cert-probe; Services -> Connect -> intentions.",
    "Mesh/mTLS: certificate and Envoy sidecar concepts are official-documentation study items; no mTLS handshake or CA runtime is executed here."
  ],
  "honest_limits": [
    "Consul dev mode is single-node in-memory teaching only; no consensus, gossip encryption, production ACL bootstrap, TLS or mesh runtime is verified.",
    "Candidate service/intention HCL syntax must be checked against the official Consul version selected for an approved lab.",
    "No cloud deployment or production mesh is claimed; reference 58 Terraform module consul is existing local artifact only and is not applied.",
    "Local/offline command plan only; all Docker, product-binary, Packer build/scan, product-runtime and cloud actions are NOT EXECUTED."
  ]
}
````

### File 25 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/packer.json` — NEW (file 25 of 33 for reference 59)

Purpose: Packer practice drill: inspect/fmt/validate, hardening checks, install script checks, future approved build/scan contract and teardown.

````json
{
  "product": "packer",
  "title": "Packer certification drills: HCL2 template, pinned plugin, immutable AMI contract, manifest, tags and scan gate",
  "reference": "59",
  "status": "NOT EXECUTED",
  "local_only": true,
  "time_box_minutes": 30,
  "official_exam_version": "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
  "prerequisites": [
    "Read reference 58 Packer template/installer and 02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md non-negotiable rules.",
    "Verify official Packer version/plugin compatibility, base AMI/checksum, archive SHA-256 values and scan policy from official sources before any approved build.",
    "For any later build: disposable approved AWS account/build subnet/SG/KMS key/builder profile, isolated backend/tfvars outside Git, time-box, budget and teardown owner; no production/shared resources.",
    "Packer is never used for ECS Fargate container images; Fargate images remain registry container builds."
  ],
  "domains": [
    "HCL2 template structure and required_plugins with exact pinned amazon plugin",
    "source block, variables, locals, validation blocks and template inspection",
    "provisioner checksum verification for official HashiCorp archives",
    "immutable AMI naming, KMS/encrypted boot, IMDSv2, no public IP and required tags",
    "manifest post-processor and image scan PASS contract",
    "rejecting non-EC2/Fargate targets and failed scans in Terraform module integration"
  ],
  "steps": [
    {
      "id": "P1",
      "goal": "Inspect and format-check the Packer template without downloading plugins or building an image.",
      "commands": [
        "packer version",
        "packer inspect packer/",
        "packer fmt -check packer/"
      ],
      "expected": "Inspect lists amazon-ebs builder and all required variables; fmt check passes; no plugin download or cloud call is made by these static commands."
    },
    {
      "id": "P2",
      "goal": "Validate the template with an approved out-of-Git variable file and verify immutable hardening inputs.",
      "commands": [
        "packer validate -var-file=\"$APPROVED_PACKER_VAR_FILE\" packer/",
        "grep -E 'associate_public_ip_address|encrypt_boot|http_tokens|kms_key_id|version = \"= 1.8.4\"' packer/cert-ami.pkr.hcl"
      ],
      "expected": "Validation succeeds only with approved source AMI, base checksum, three archive SHA-256 checksums, KMS key, private subnet, SG, builder profile and unique immutable AMI prefix."
    },
    {
      "id": "P3",
      "goal": "Review the documented build/inspect/scan workflow; do not execute without separate approval.",
      "commands": [
        "python3 scripts/plan_drills.py --product packer"
      ],
      "expected": "Planner prints the local/offline steps and clearly marks build/AMI/scan/cloud actions NOT EXECUTED."
    }
  ],
  "negative_drills": [
    {
      "id": "PN1",
      "goal": "Reject unpinned plugin, missing checksum, public IP, optional IMDSv2, unencrypted boot or latest-tag mutations.",
      "commands": [
        "python3 scripts/validate_certification_lab.py --check-policy-mutations"
      ],
      "expected": "Validator fails for plugin version range instead of exact pin, missing SHA-256 variable, public IP, IMDSv2 optional, encrypt_boot false, or :latest naming."
    },
    {
      "id": "PN2",
      "goal": "Confirm Fargate image builds and failed scan results are rejected by Terraform module contract.",
      "commands": [
        "python3 scripts/validate_certification_lab.py --check-terraform-integration"
      ],
      "expected": "Integration contract confirms hashicorp-packer module rejects non-EC2 target_workload, failed scan_result, source/build AMI equality and wildcard IAM actions."
    },
    {
      "id": "PN3",
      "goal": "Confirm archive checksum mismatch aborts installer before installing a binary.",
      "commands": [
        "bash -n packer/install-cert-components.sh",
        "grep -n 'sha256sum --check --status' packer/install-cert-components.sh"
      ],
      "expected": "Installer requires exact 64-hex SHA-256 per archive and aborts on mismatch; no credentials or runtime config values are embedded."
    }
  ],
  "revocation_and_teardown": [
    {
      "step": "Local static drill cleanup; for any later approved build destroy builder resources, deregister AMI, delete snapshots and residual-check.",
      "commands": [
        "rm -rf /tmp/ecom-cert-packer-*",
        "unset APPROVED_PACKER_VAR_FILE",
        "python3 scripts/scan_project.py"
      ],
      "expected": "No plugin cache, manifest, var file or build artifact remains in repository; later cloud build teardown follows approval and residual procedure in doc 59."
    }
  ],
  "residual_checks": [
    "No .terraform, packer cache, packer-manifest.json, var file, private key or credential exists in repository paths.",
    "No AMI, snapshot, EC2 builder instance, security group, IAM role/profile, KMS key or cloud cost is created by this local slice.",
    "Any later approved build requires independent residual audit of AMIs, snapshots, volumes, instances and IAM artifacts.",
    "docker ps -a --filter name=ecom-cert- returns no local certification container; no Packer builder container, plugin cache, manifest or temporary build directory remains.",
    "No cloud resource or cloud cost is created by this local offline slice; no AMI, snapshot, EC2 builder instance, security group, IAM role/profile or KMS key exists."
  ],
  "ui_cli_navigation": [
    "CLI: packer version -> packer inspect packer/ -> packer fmt -check packer/ -> packer validate -var-file=... packer/ -> (approval-gated build only) packer build -var-file=... packer/.",
    "Packer CLI output review: Builder amazon-ebs -> provisioner shell hardening -> checksum installer -> manifest post-processor -> scan gate PASS before Terraform image_id/scan_result inputs are accepted.",
    "HCP Packer registry is not required and not used or verified in this local path; no cloud registry/account claim."
  ],
  "honest_limits": [
    "Only static template/installer inspection and local validation helpers are planned here; no packer init/validate/build, plugin download, archive download, checksum verification against real archives, AMI creation, scan or cloud call was executed.",
    "Candidate Packer/plugin/product versions and checksums must be verified from official sources in an approved lab before build.",
    "No parity, PQC, managed registry or zero-cost claim is made; ECS Fargate remains primary and Packer is EC2 AMI only.",
    "Local/offline command plan only; all Docker, product-binary, Packer build/scan, product-runtime and cloud actions are NOT EXECUTED."
  ]
}
````

### File 26 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/boundary.json` — NEW (file 26 of 33 for reference 59)

Purpose: Boundary practice drill: controller/worker health, Vault credential library, bounded session, cancel/revoke and UI/CLI navigation.

````json
{
  "product": "boundary",
  "title": "Boundary certification drills: controller/worker, targets, bounded sessions and Vault credential brokering",
  "reference": "59",
  "status": "NOT EXECUTED",
  "local_only": true,
  "time_box_minutes": 40,
  "official_exam_version": "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
  "prerequisites": [
    "Read reference 58 Boundary configs and 02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md non-negotiable rules.",
    "Verify official Boundary version/config semantics; Docker daemon running locally only with verified pinned Boundary image digest supplied through BOUNDARY_CERT_IMAGE and a loopback PostgreSQL controller database.",
    "Runtime database URL and Vault token/credential references are supplied from shell/approved secret storage, never literals in repository files.",
    "Boundary is advanced operator access only and never replaces OIDC/JWT application authentication; time-box and revoke sessions/leases during teardown."
  ],
  "domains": [
    "controller and worker config, listeners and upstream connection",
    "database URL and KMS/worker auth runtime references",
    "target and credential library definition",
    "Vault credential brokering through env references",
    "session authorization with bounded maximum duration",
    "session cancellation, token/lease revocation and audit evidence",
    "explicit operator-access-only boundary separate from application auth"
  ],
  "steps": [
    {
      "id": "B1",
      "goal": "Verify required runtime references exist without printing their values and review static controller/worker configs.",
      "commands": [
        "test -n \"${BOUNDARY_DATABASE_URL_REF:?runtime database reference required}\"",
        "test -n \"${BOUNDARY_VAULT_TOKEN_REF:?runtime Vault reference required}\"",
        "grep -nE 'env://|https://|purpose|session_max_seconds' boundary/controller.hcl boundary/worker.hcl boundary/targets.json"
      ],
      "expected": "Configs reference env:// runtime values and HTTPS Vault address; no literal database password, Vault token or private key appears; target session max is bounded to 300 seconds."
    },
    {
      "id": "B2",
      "goal": "Start isolated loopback controller/worker only in a later approved local drill and verify health.",
      "commands": [
        "export BOUNDARY_CERT_IMAGE=\"${BOUNDARY_CERT_IMAGE:?pin verified Boundary image digest before running}\"",
        "docker run -d --name ecom-cert-boundary-db -p 127.0.0.1:15437:5432 \"${POSTGRES_CERT_IMAGE:?pin verified Postgres image digest}\"",
        "docker run -d --name ecom-cert-boundary-controller -p 127.0.0.1:9210:9210 -e BOUNDARY_DATABASE_URL_REF=\"$BOUNDARY_DATABASE_URL_REF\" -e BOUNDARY_VAULT_TOKEN_REF=\"$BOUNDARY_VAULT_TOKEN_REF\" \"$BOUNDARY_CERT_IMAGE\" server -config=/etc/boundary.d/controller.hcl",
        "boundary health"
      ],
      "expected": "Controller reaches healthy state only when runtime DB/Vault references and approved config are present; loopback-only listeners; no health/authorization claim if prerequisites are missing."
    },
    {
      "id": "B3",
      "goal": "Create a broker-backed target, authorize a bounded session and inspect audit/session state.",
      "commands": [
        "boundary targets create tcp -name cert-order-db-operator-target -default-port 2222 -scope-id \"$BOUNDARY_SCOPE_ID\"",
        "boundary credential-libraries create vault-generic -name cert-order-readonly -vault-path database/creds/cert-order-readonly -credential-store-id \"$BOUNDARY_CREDENTIAL_STORE_ID\"",
        "boundary targets add-host-sources -id \"$BOUNDARY_TARGET_ID\" -host-source 127.0.0.1",
        "boundary targets authorize-session -id \"$BOUNDARY_TARGET_ID\"",
        "boundary sessions read -id \"$BOUNDARY_SESSION_ID\"",
        "boundary sessions cancel -id \"$BOUNDARY_SESSION_ID\""
      ],
      "expected": "Session is authorized only through Boundary/Vault brokering; credentials remain short-lived and are revoked when session is cancelled; operator access is not application login."
    }
  ],
  "negative_drills": [
    {
      "id": "BN1",
      "goal": "Missing runtime reference must fail closed rather than fall back to a literal secret.",
      "commands": [
        "env -u BOUNDARY_VAULT_TOKEN_REF boundary server -config=boundary/controller.hcl"
      ],
      "expected": "Startup/config validation fails; no embedded token fallback is used."
    },
    {
      "id": "BN2",
      "goal": "Cancelled session and revoked Vault lease cannot be reused.",
      "commands": [
        "boundary sessions read -id \"$BOUNDARY_SESSION_ID\"",
        "vault lease revoke \"$BOUNDARY_VAULT_LEASE_ID\""
      ],
      "expected": "Cancelled session is no longer usable; revoked Vault lease cannot issue or reuse brokered credentials."
    },
    {
      "id": "BN3",
      "goal": "Unsafe operator-access/auth-boundary mutations are rejected by repository validation.",
      "commands": [
        "python3 scripts/validate_certification_lab.py --check-policy-mutations"
      ],
      "expected": "Validator fails for literal Vault token, non-HTTPS Vault address, unbounded session max, missing env references, or claim that Boundary replaces OIDC/JWT authentication."
    }
  ],
  "revocation_and_teardown": [
    {
      "step": "Cancel sessions, revoke brokered leases/tokens, remove local containers and temporary files.",
      "commands": [
        "boundary sessions cancel -id \"$BOUNDARY_SESSION_ID\" || true",
        "docker rm -f ecom-cert-boundary-controller ecom-cert-boundary-worker ecom-cert-boundary-db",
        "rm -f /tmp/ecom-cert-boundary-*",
        "unset BOUNDARY_DATABASE_URL_REF BOUNDARY_VAULT_TOKEN_REF BOUNDARY_CERT_IMAGE POSTGRES_CERT_IMAGE"
      ],
      "expected": "No Boundary controller/worker/database container, active session, brokered lease or runtime variable remains."
    }
  ],
  "residual_checks": [
    "docker ps -a --filter name=ecom-cert-boundary returns no containers.",
    "No listener remains on 127.0.0.1:9210, 127.0.0.1:9212 or 127.0.0.1:15437.",
    "Vault leases/tokens related to Boundary brokering are revoked; no database volume or secret file remains.",
    "Application OIDC/JWT configuration is unchanged; Boundary never sits on the customer request path.",
    "No cloud resource or cloud cost was created by this local offline slice; Boundary controller/worker/database containers and brokered Vault leases are removed."
  ],
  "ui_cli_navigation": [
    "CLI: boundary health -> boundary scopes list -> boundary targets list -> boundary targets authorize-session -> boundary sessions read -> boundary sessions cancel -> boundary roles list.",
    "UI (loopback admin listener only): Targets -> cert-order-db-operator-target -> Authorize Session -> Sessions -> session details -> Cancel; Credential Stores -> Vault store -> credential library; Auth Methods/Roles review; Scopes review.",
    "Vault linkage: confirm brokered credentials come from database/creds/cert-order-readonly and verify lease revocation in the Vault lab; never paste brokered credentials into notes."
  ],
  "honest_limits": [
    "Candidate Boundary controller/worker configs and CLI flags must be verified against official Boundary version documentation before an approved local drill; no Boundary binary, database, KMS root key, worker auth, session or Vault brokering was executed.",
    "Loopback TLS is disabled only for the isolated local teaching exception; production-style TLS/KMS/worker auth is not proven and remains approval-gated.",
    "No cloud Boundary deployment is created or verified; reference 58 Terraform module boundary is existing local artifact only and is not applied.",
    "Local/offline command plan only; all Docker, product-binary, Packer build/scan, product-runtime and cloud actions are NOT EXECUTED."
  ]
}
````

### File 27 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/drills/nomad.json` — NEW (file 27 of 33 for reference 59)

Purpose: Nomad comparison-only drill: server/client, job run/status/alloc, stop/purge, token delete and residual checks.

````json
{
  "product": "nomad",
  "title": "Nomad certification drills: server/client, ACL, pinned-digest probe job and comparison-only cleanup",
  "reference": "59",
  "status": "NOT EXECUTED",
  "local_only": true,
  "time_box_minutes": 30,
  "official_exam_version": "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
  "prerequisites": [
    "Read reference 58 Nomad comparison-only configs and 02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md non-negotiable rules.",
    "Docker daemon running locally only with verified pinned Nomad image digest supplied through NOMAD_CERT_IMAGE; loopback-only ports.",
    "ECS Fargate remains the primary platform runtime; Nomad is comparison-only and adopting it as primary requires a new ADR.",
    "Disposable local time-box with job stop/purge, ACL token revoke and container/volume cleanup."
  ],
  "domains": [
    "server and client agent configuration with loopback bind",
    "ACL enabled and runtime token references only",
    "job specification, task group, network port and resources",
    "pinned digest image and scheduler/placement comparison concepts",
    "job stop/purge, allocation cleanup and ACL token revocation",
    "explicit comparison-only boundary keeping ECS Fargate primary"
  ],
  "steps": [
    {
      "id": "N1",
      "goal": "Review comparison-only server/client configs and submit a synthetic pinned-digest probe job in a later approved local drill.",
      "commands": [
        "grep -nE 'comparison-only|127.0.0.1|acl \\{|enabled = true' nomad/server.hcl nomad/client.hcl",
        "export NOMAD_CERT_IMAGE=\"${NOMAD_CERT_IMAGE:?pin verified Nomad image digest before running}\"",
        "docker run -d --name ecom-cert-nomad -p 127.0.0.1:4646:4646 \"$NOMAD_CERT_IMAGE\" agent -dev -bind=127.0.0.1",
        "nomad status",
        "nomad job run nomad/cert-probe.nomad.hcl"
      ],
      "expected": "Single local comparison agent starts; job ecom-cert-probe is accepted using the pinned digest image; no primary-runtime claim."
    },
    {
      "id": "N2",
      "goal": "Inspect allocation placement, logs and bounded resources, then stop and purge the comparison job.",
      "commands": [
        "nomad job status ecom-cert-probe",
        "nomad alloc status \"$NOMAD_ALLOC_ID\"",
        "nomad alloc logs \"$NOMAD_ALLOC_ID\"",
        "nomad job stop ecom-cert-probe",
        "nomad job stop -purge ecom-cert-probe"
      ],
      "expected": "One bounded allocation runs then stops and purges; no residual job or allocation remains."
    },
    {
      "id": "N3",
      "goal": "Confirm local Terraform module contract preserves ECS Fargate primary and comparison-only guardrails.",
      "commands": [
        "python3 scripts/validate_certification_lab.py --check-terraform-integration"
      ],
      "expected": "nomad-lab module rejects primary_runtime other than ecs-fargate and requires comparison_only=true; aws-dev root is not wired to this lab."
    }
  ],
  "negative_drills": [
    {
      "id": "NN1",
      "goal": "Reject latest tag/unpinned image and primary-runtime language mutations.",
      "commands": [
        "python3 scripts/validate_certification_lab.py --check-policy-mutations"
      ],
      "expected": "Validator fails for :latest or missing digest in job image, missing comparison-only statement, ACL disabled, or Nomad claimed as primary runtime."
    },
    {
      "id": "NN2",
      "goal": "Job stopped/purged and allocation no longer present.",
      "commands": [
        "nomad job status ecom-cert-probe",
        "nomad node status"
      ],
      "expected": "Job status reports no active job; allocation stopped; only local comparison client remains until container teardown."
    },
    {
      "id": "NN3",
      "goal": "ACL token invalid after revocation.",
      "commands": [
        "nomad acl token delete \"$NOMAD_TOKEN_ACCESSOR\"",
        "NOMAD_TOKEN=\"$NOMAD_CERT_TOKEN\" nomad job status"
      ],
      "expected": "Revoked token is rejected; no anonymous fallback to ACL management."
    }
  ],
  "revocation_and_teardown": [
    {
      "step": "Purge comparison job, revoke ACL token, delete container and temporary local data.",
      "commands": [
        "nomad job stop -purge ecom-cert-probe || true",
        "docker rm -f ecom-cert-nomad",
        "rm -rf /tmp/ecom-cert-nomad-server /tmp/ecom-cert-nomad-client",
        "unset NOMAD_CERT_IMAGE NOMAD_TOKEN NOMAD_CERT_TOKEN NOMAD_ALLOC_ID"
      ],
      "expected": "No Nomad container, job, allocation, ACL token or local data directory remains."
    }
  ],
  "residual_checks": [
    "docker ps -a --filter name=ecom-cert-nomad returns no container.",
    "No listener remains on 127.0.0.1:4646.",
    "No job, allocation, ACL token or local data directory remains; ECS Fargate remains primary.",
    "No cloud resource or cloud cost was created; any future approved comparison cluster requires separate timeout/budget/residual approval."
  ],
  "ui_cli_navigation": [
    "CLI: nomad status -> nomad job run/status -> nomad alloc status/logs -> nomad job stop -purge -> nomad acl token delete.",
    "UI (loopback only): Jobs -> ecom-cert-probe -> Allocations -> allocation -> Logs/Task Events; Clients -> local client; ACL Tokens; Servers.",
    "Comparison boundary: record scheduler/placement teaching observations only; never migrate the ecommerce runtime contract from ECS Fargate without a new ADR."
  ],
  "honest_limits": [
    "Candidate Nomad config/job syntax and CLI commands must be verified against official Nomad version documentation; no Nomad binary, server/client join, job allocation, ACL bootstrap or comparison cluster was executed.",
    "Dev mode is single-node local teaching only and does not prove production HA/ACL/TLS/CSI/CNI behavior.",
    "No cloud Nomad deployment or cost is created or verified; reference 58 Terraform module nomad-lab is existing local artifact only and is not applied.",
    "Local/offline command plan only; all Docker, product-binary, Packer build/scan, product-runtime and cloud actions are NOT EXECUTED."
  ]
}
````

### File 28 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/validate_certification_lab.py` — NEW (file 28 of 33 for reference 59)

Purpose: Offline validator for configs, drills, catalog, official-source boundary, Terraform integration contracts and unsafe-mutation self-tests.

````python
#!/usr/bin/env python3
"""Offline validator for reference 59 HashiCorp certification hands-on path.

Validates local Vault/Consul/Packer/Boundary/Nomad drill configs, catalog,
drill JSON plans and Terraform module integration contracts without Docker,
HashiCorp product binaries, Packer builds, AWS credentials or cloud calls.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
CLOUD_VAULT_LAB = WORKSPACE_ROOT / "04_APPLICATION" / "ecommerce-platform" / "platform" / "vault" / "CLOUD_VAULT_LAB.md"
PRODUCTS = ("vault", "consul", "packer", "boundary", "nomad")
INTEGRATION_MODULES = ("consul", "hashicorp-packer", "boundary", "nomad-lab")
REQUIRED_TAGS = ("env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center")
SECRET_PATTERNS = [
    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|" + r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token literal", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
]
SECRET_ASSIGNMENT = re.compile(r"(?i)\b(password|passwd|secret|client_secret|token)\s*=\s*\"([^\"]+)\"")
ALLOWED_SECRET_REFERENCE_PREFIXES = ("env://", "${", "$(", "file://")
FORBIDDEN_DRILL_COMMANDS = (
    "terraform apply",
    "terraform destroy",
    "aws ",
    "az ",
    "gcloud ",
    "packer build",
    "docker push",
    "kubectl ",
    ":latest",
    "--privileged",
    "ssh_password",
    "host.docker.internal",
)
REQUIRED_OFFICIAL_URLS = (
    "https://developer.hashicorp.com/certifications",
    "https://developer.hashicorp.com/vault/docs",
    "https://developer.hashicorp.com/consul/docs",
    "https://developer.hashicorp.com/packer/docs",
    "https://developer.hashicorp.com/boundary/docs",
    "https://developer.hashicorp.com/nomad/docs",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _walk_json_keys(value: Any, path: str = "$") -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    if isinstance(value, dict):
        for key, child in value.items():
            items.append((f"{path}.{key}", str(key)))
            items.extend(_walk_json_keys(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            items.extend(_walk_json_keys(child, f"{path}[{index}]"))
    return items


def _duration_minutes(value: str) -> int | None:
    match = re.fullmatch(r"(\d+)([smh])", value.strip())
    if not match:
        return None
    amount = int(match.group(1))
    unit = match.group(2)
    if unit == "s":
        return amount // 60
    if unit == "m":
        return amount
    return amount * 60


def validate_catalog_and_drills(root: Path = PROJECT_ROOT) -> dict[str, Any]:
    checks: list[str] = []
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        if condition:
            checks.append(message)
        else:
            errors.append(message)

    required_files = [
        "README.md",
        "catalog/certification-map.json",
        "vault/policies/order-service-readonly.hcl",
        "vault/policies/payment-service-isolated.hcl",
        "vault/database-config-drill.json",
        "vault/database-roles.json",
        "vault/audit-device.json",
        "consul/consul.hcl",
        "consul/agent-service.hcl",
        "consul/kv-non-secret.json",
        "consul/intentions.hcl",
        "packer/cert-ami.pkr.hcl",
        "packer/install-cert-components.sh",
        "boundary/controller.hcl",
        "boundary/worker.hcl",
        "boundary/targets.json",
        "nomad/server.hcl",
        "nomad/client.hcl",
        "nomad/cert-probe.nomad.hcl",
        "drills/vault.json",
        "drills/consul.json",
        "drills/packer.json",
        "drills/boundary.json",
        "drills/nomad.json",
    ]
    for relative in required_files:
        check((root / relative).is_file(), f"required local certification file exists: {relative}")
    if errors:
        return {"section": "configs-and-drills", "passed": False, "errors": errors, "checks_passed": len(checks), "checks": checks}

    def load_json(relative: str) -> Any:
        try:
            return json.loads(read(root / relative))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{relative}: invalid JSON: {error}")
            return {}

    catalog = load_json("catalog/certification-map.json")
    check(catalog.get("reference") == "59", "certification map is reference 59")
    check(catalog.get("status") == "LOCAL_OFFLINE_HANDS_ON_PATH_ONLY", "certification map local-offline status")
    official = catalog.get("official_source_verification", {})
    check(isinstance(official, dict), "official_source_verification object exists")
    if isinstance(official, dict):
        check(official.get("required_before_study_or_lab") is True, "official-source verification required before study or lab")
        check(official.get("status") == "NOT EXECUTED", "official-source verification status NOT EXECUTED")
        check(official.get("exam_versions_claimed") is False, "no exam versions claimed")
        note = str(official.get("note", "")).lower()
        check("official" in note and ("verify" in note or "verified" in note or "verification" in note) and "question dump" in note and "outcome" in note, "official-source note disclaims exam version and outcome")
        urls = official.get("official_urls", [])
        check(isinstance(urls, list) and all(url in urls for url in REQUIRED_OFFICIAL_URLS), "official certification/product URLs recorded")
    decision = catalog.get("runtime_decision", {})
    check(isinstance(decision, dict), "runtime_decision object exists")
    if isinstance(decision, dict):
        check(decision.get("primary_runtime") == "ecs-fargate", "ECS Fargate remains primary runtime")
        check("reference 43" in str(decision.get("vault_secret_manager", "")), "Vault reference 43 remains secret manager")
        check("non-secret" in str(decision.get("consul_kv", "")).lower(), "Consul KV is non-secret only")
        packer_scope = str(decision.get("packer_scope", "")).lower()
        check("ec2" in packer_scope and "never" in packer_scope and "fargate" in packer_scope, "Packer scope EC2-only and never Fargate images")
        boundary_scope = str(decision.get("boundary_scope", "")).lower()
        check("operator access" in boundary_scope and "never" in boundary_scope and "oidc" in boundary_scope and "jwt" in boundary_scope, "Boundary operator access only never OIDC/JWT app auth")
        nomad_scope = str(decision.get("nomad_scope", "")).lower()
        check("comparison-only" in nomad_scope and "adr" in nomad_scope, "Nomad comparison-only and new ADR required")
        check(decision.get("aws_cloud_actions") == "NOT EXECUTED", "AWS cloud actions NOT EXECUTED")
    forbidden_claims = " ".join(str(item).lower() for item in catalog.get("forbidden_claims", []))
    for token in ("exam version verified", "exam pass guaranteed", "product binaries executed", "docker drills executed", "packer build", "cloud resource created", "zero cost", "feature parity", "cross-cloud equivalence", "vault replaced", "boundary replaces oidc", "nomad is primary runtime"):
        check(token in forbidden_claims, f"certification map forbids claim: {token}")
    products = catalog.get("products", {})
    check(isinstance(products, dict) and set(PRODUCTS) <= set(products), "certification map covers Vault/Consul/Packer/Boundary/Nomad")
    if isinstance(products, dict):
        for product in PRODUCTS:
            entry = products.get(product, {})
            check(isinstance(entry, dict) and len(entry.get("required_practice_domains", [])) >= 4, f"catalog {product} has practice domains")
            check(isinstance(entry, dict) and len(entry.get("configs", [])) >= 1, f"catalog {product} lists local configs")
            for relative in entry.get("configs", []) if isinstance(entry, dict) else []:
                check((root / relative).is_file(), f"catalog {product} config exists: {relative}")
            check(isinstance(entry, dict) and entry.get("drill") == f"drills/{product}.json", f"catalog {product} drill path")
            integration = str(entry.get("terraform_integration", "")) if isinstance(entry, dict) else ""
            check(bool(integration), f"catalog {product} records Terraform integration boundary")
            if product == "vault":
                lowered = integration.lower()
                check("hashicorp-vault" in lowered and "not created" in lowered and "reference 43" in lowered and "approval" in lowered, "Vault module future/approval-gated boundary recorded")
            else:
                module = "hashicorp-packer" if product == "packer" else ("nomad-lab" if product == "nomad" else product)
                check(f"modules/{module}" in integration, f"catalog {product} integration names modules/{module}")

    product_tokens = {
        "vault": (
            "vault status", "vault audit enable", "vault kv put", "vault kv get", "vault policy write",
            "vault token create", "vault secrets enable database", "database/creds/cert-order-readonly",
            "vault lease renew", "vault lease revoke", "vault token revoke", "hashicorp/vault@sha256:",
            "secret/ecom/cert/payment/config", "Secrets Engines", "Policies", "Leases", "Tokens", "Audit",
            "seal/unseal", "NOT EXECUTED",
        ),
        "consul": (
            "consul services register", "health/service/ecom-cert-probe", "consul kv put", "consul acl bootstrap",
            "consul acl policy create", "consul intention check", "consul connect envoy", "403", "non-secret",
            "Services -> ecom-cert-probe", "Key/Value", "Access Controls", "Intentions", "NOT EXECUTED",
        ),
        "packer": (
            "packer inspect", "packer fmt -check", "packer validate", "packer version", "= 1.8.4",
            "sha256sum --check --status", "scan", "Fargate", "NOT EXECUTED",
        ),
        "boundary": (
            "boundary health", "boundary targets create", "boundary credential-libraries create vault-generic",
            "database/creds/cert-order-readonly", "boundary targets authorize-session", "boundary sessions read",
            "boundary sessions cancel", "OIDC", "JWT", "Targets", "Sessions", "Credential Stores", "NOT EXECUTED",
        ),
        "nomad": (
            "nomad status", "nomad job run", "nomad job status", "nomad alloc status", "nomad job stop -purge",
            "nomad acl token delete", "comparison-only", "ECS Fargate remains", "Jobs", "Allocations",
            "ACL Tokens", "NOT EXECUTED",
        ),
    }

    for product in PRODUCTS:
        relative = f"drills/{product}.json"
        drill = load_json(relative)
        text = read(root / relative)
        lowered = text.lower()
        check(drill.get("product") == product, f"drill {product} product identifier")
        check(drill.get("reference") == "59", f"drill {product} reference 59")
        check(drill.get("status") == "NOT EXECUTED" and drill.get("local_only") is True, f"drill {product} explicit NOT EXECUTED local-only status")
        check(str(drill.get("official_exam_version", "")).startswith("VERIFY_OFFICIAL_HASHICORP_SOURCE"), f"drill {product} official exam version verification marker")
        box = drill.get("time_box_minutes")
        check(isinstance(box, int) and 10 <= box <= 120, f"drill {product} has bounded time-box")
        check(isinstance(drill.get("title"), str) and len(drill.get("title", "")) >= 20, f"drill {product} has title")
        check(len(drill.get("prerequisites", [])) >= 3, f"drill {product} has prerequisites")
        check(len(drill.get("domains", [])) >= 5, f"drill {product} has practice domains")
        steps = drill.get("steps", [])
        check(isinstance(steps, list) and len(steps) >= 3, f"drill {product} has at least 3 hands-on steps")
        negative = drill.get("negative_drills", [])
        check(isinstance(negative, list) and len(negative) >= 2, f"drill {product} has at least 2 negative/failure drills")
        for group_name, group in (("step", steps), ("negative drill", negative)):
            for index, item in enumerate(group if isinstance(group, list) else [], start=1):
                check(isinstance(item, dict) and bool(item.get("id")), f"drill {product} {group_name} {index} has id")
                check(isinstance(item, dict) and bool(item.get("goal")), f"drill {product} {group_name} {index} has goal")
                commands = item.get("commands", []) if isinstance(item, dict) else []
                check(isinstance(commands, list) and len(commands) >= 1, f"drill {product} {group_name} {index} has commands")
                check(isinstance(item, dict) and bool(item.get("expected")), f"drill {product} {group_name} {index} has expected result")
                for command in commands if isinstance(commands, list) else []:
                    check(isinstance(command, str) and bool(command.strip()), f"drill {product} {group_name} {index} command string")
                    if not isinstance(command, str):
                        continue
                    for forbidden in FORBIDDEN_DRILL_COMMANDS:
                        check(forbidden.lower() not in command.lower(), f"drill {product} avoids forbidden command token {forbidden.strip()}: {item.get('id') if isinstance(item, dict) else index}")
                    if "docker run" in command:
                        check("127.0.0.1:" in command, f"drill {product} docker run binds loopback only")
                    if "0.0.0.0" in command:
                        check(
                            "VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200" in command and "-p 127.0.0.1:18200:8200" in command,
                            f"drill {product} only allows container-internal Vault dev listen address behind loopback publish",
                        )
        teardown = drill.get("revocation_and_teardown", [])
        check(isinstance(teardown, list) and len(teardown) >= 1, f"drill {product} has revocation and teardown step")
        teardown_commands = " ".join(
            command
            for item in teardown if isinstance(item, dict)
            for command in item.get("commands", []) if isinstance(command, str)
        )
        if product == "packer":
            check("rm -rf" in teardown_commands and "ecom-cert-packer" in teardown_commands, f"drill {product} teardown removes local static drill temp files")
        else:
            check("docker rm -f" in teardown_commands, f"drill {product} teardown removes local container")
        check("unset " in teardown_commands, f"drill {product} teardown unsets runtime references")
        residual = drill.get("residual_checks", [])
        residual_text = " ".join(residual) if isinstance(residual, list) else ""
        check(isinstance(residual, list) and len(residual) >= 4, f"drill {product} has residual checks")
        check("docker ps" in residual_text, f"drill {product} residual checks container removal")
        check("No cloud resource" in residual_text or "no cloud resource" in residual_text.lower(), f"drill {product} residual states no cloud resource created")
        navigation = drill.get("ui_cli_navigation", [])
        check(isinstance(navigation, list) and len(navigation) >= 3, f"drill {product} has CLI/UI click navigation")
        honest = drill.get("honest_limits", [])
        check(isinstance(honest, list) and len(honest) >= 3, f"drill {product} states honest limits")
        check(any("NOT EXECUTED" in str(item) for item in honest), f"drill {product} honest limits restate NOT EXECUTED")
        for token in product_tokens[product]:
            check(token in text, f"drill {product} covers required detail: {token}")
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(text), f"drill {product} contains no {label}")
        check("exam pass guaranteed" not in lowered and "feature parity" not in lowered.replace("feature-parity", ""), f"drill {product} avoids forbidden positive claims")

    order_policy = read(root / "vault/policies/order-service-readonly.hcl")
    payment_policy = read(root / "vault/policies/payment-service-isolated.hcl")
    for label, policy in (("order", order_policy), ("payment", payment_policy)):
        check('path "*"' not in policy, f"{label} Vault policy has no wildcard path")
        check('capabilities = ["*"]' not in policy and "sudo" not in policy.lower(), f"{label} Vault policy has no admin/sudo capability")
        check("secret/data/ecom/cert/" in policy, f"{label} Vault policy targets cert path")
    for token in (
        'path "secret/data/ecom/cert/order/config"',
        'capabilities = ["read"]',
        'path "secret/metadata/ecom/cert/order/config"',
        'path "database/creds/cert-order-readonly"',
        'path "secret/data/ecom/cert/payment/*"',
        'capabilities = ["deny"]',
    ):
        check(token in order_policy, f"order policy least-privilege token: {token}")
    order_code = "\n".join(line for line in order_policy.splitlines() if not line.strip().startswith("#"))
    check("payment-service" not in order_code, "order policy grants no payment service path")
    for token in (
        'path "secret/data/ecom/cert/payment/config"',
        'capabilities = ["read"]',
        'path "secret/metadata/ecom/cert/payment/config"',
        'path "database/creds/cert-payment-owner"',
        'path "secret/data/ecom/cert/order/*"',
        'path "database/creds/cert-order-readonly"',
        'capabilities = ["deny"]',
    ):
        check(token in payment_policy, f"payment policy isolation token: {token}")
    check(not re.search(r'path\s+"[^"]*payment[^"]*"\s*\{[^}]*"read"', order_policy), "order policy never grants read on payment path")
    check(not re.search(r'path\s+"[^"]*order[^"]*"\s*\{[^}]*"read"', payment_policy), "payment policy never grants read on order path")

    database_config = load_json("vault/database-config-drill.json")
    check(database_config.get("name") == "cert-postgres", "database config name cert-postgres")
    check(database_config.get("plugin_name") == "postgresql-database-plugin", "database plugin postgresql-database-plugin")
    check(set(database_config.get("allowed_roles", [])) == {"cert-order-readonly", "cert-payment-owner"}, "database config allowed roles bounded")
    url = str(database_config.get("connection_url", ""))
    check("postgresql://{{username}}:{{password}}@cert-postgres:5432/cert_lab" in url and "sslmode=disable" in url, "database URL uses the pinned container DNS alias on the disposable lab network with documented teaching TLS exception")
    check(database_config.get("verify_connection") is True, "database config verifies connection")
    check("password" not in database_config, "database config embeds no password key")
    check("synthetic local drill" in str(database_config.get("notes", "")).lower(), "database config notes synthetic local drill only")

    database_roles = load_json("vault/database-roles.json")
    roles = database_roles.get("roles", {})
    check(set(roles) == {"cert-order-readonly", "cert-payment-owner"}, "database roles exactly cert order/payment roles")
    if isinstance(roles, dict):
        for role_name in ("cert-order-readonly", "cert-payment-owner"):
            role = roles.get(role_name, {})
            default_minutes = _duration_minutes(str(role.get("default_ttl", "")))
            max_minutes = _duration_minutes(str(role.get("max_ttl", "")))
            check(default_minutes is not None and default_minutes <= 5, f"database role {role_name} default TTL bounded <=5m")
            check(max_minutes is not None and max_minutes <= 15, f"database role {role_name} max TTL bounded <=15m")
            check(default_minutes is not None and max_minutes is not None and default_minutes <= max_minutes, f"database role {role_name} default <= max TTL")
            check(role.get("db_name") == "cert-postgres", f"database role {role_name} uses cert-postgres")
            creation = " ".join(role.get("creation_statements", []))
            check("{{name}}" in creation and "{{password}}" in creation and "{{expiration}}" in creation, f"database role {role_name} uses Vault placeholders")
            revocation = " ".join(role.get("revocation_statements", []))
            check("DROP OWNED BY" in revocation and "DROP ROLE IF EXISTS" in revocation, f"database role {role_name} revokes owned privileges before dropping the role")
            for privilege in ("SUPERUSER", "CREATEDB", "CREATEROLE", "BYPASSRLS", "ALL PRIVILEGES"):
                check(privilege not in creation.upper(), f"database role {role_name} avoids excessive privilege {privilege}")
    order_creation = " ".join(roles.get("cert-order-readonly", {}).get("creation_statements", [])) if isinstance(roles, dict) else ""
    payment_creation = " ".join(roles.get("cert-payment-owner", {}).get("creation_statements", [])) if isinstance(roles, dict) else ""
    check("cert_items" in order_creation and "cert_payments" not in order_creation, "order DB role reads only cert_items")
    check("cert_payments" in payment_creation and "cert_items" not in payment_creation, "payment DB role touches only cert_payments")

    audit = load_json("vault/audit-device.json")
    check(audit.get("type") == "file" and audit.get("path") == "cert-file", "Vault file audit device type/path")
    options = audit.get("options", {})
    check(options.get("log_raw") == "false", "Vault audit log_raw is false")
    check(options.get("hmac_accessor") == "true", "Vault audit hmac_accessor true")
    check(options.get("file_path") == "/tmp/ecom-cert-vault-audit.log", "Vault audit log local temporary path")
    check(options.get("mode") == "0600", "Vault audit log mode 0600")
    check("remove local audit logs during teardown" in str(audit.get("notes", "")).lower(), "Vault audit notes teardown removal")

    consul = read(root / "consul/consul.hcl")
    for token in (
        'datacenter = "dc1"',
        'node_name  = "ecom-cert-consul-1"',
        "server     = true",
        "bootstrap_expect = 1",
        'bind_addr  = "127.0.0.1"',
        'client_addr = "127.0.0.1"',
        "enable_local_script_checks = false",
        "ui_config {",
        "enabled = false",
        'default_policy = "deny"',
        "connect {",
        "enabled = true",
        "ports {",
    ):
        check(token in consul, f"Consul server config contains: {token}")
    check("0.0.0.0" not in consul, "Consul config never binds all interfaces")
    check("enable_script_checks = true" not in consul, "Consul local script checks not enabled")
    agent = read(root / "consul/agent-service.hcl")
    for token in (
        'name    = "ecom-cert-probe"',
        "port    = 8089",
        'tags    = ["cert-drill", "synthetic", "non-secret"]',
        "check {",
        'http     = "http://127.0.0.1:8089/health/ready"',
        'interval = "10s"',
        'timeout  = "2s"',
    ):
        check(token in agent, f"Consul service/health check contains: {token}")
    check(not re.search(r"(?i)\b(password|passwd|secret|token|api_key)\s*[=:]", agent), "Consul service registration contains no secret fields")
    kv = load_json("consul/kv-non-secret.json")
    check(isinstance(kv, dict) and "ecom-cert-order" in kv.get("feature", {}), "Consul KV fixture contains ecom-cert-order non-secret feature")
    check(kv.get("non_secret_only") is True, "Consul KV fixture marks non_secret_only")
    feature = kv.get("feature", {}) if isinstance(kv, dict) else {}
    kv_keys = [key for _, key in _walk_json_keys(feature) if any(fragment in key.lower() for fragment in ("password", "secret", "token", "private_key", "api_key", "connection"))]
    check(not kv_keys, f"Consul KV feature data contains no secret-named keys: {kv_keys}")
    kv_text = json.dumps(feature).lower()
    for forbidden in ("password", "secret", "token", "private_key", "connection_string"):
        check(forbidden not in kv_text, f"Consul KV feature data contains no {forbidden} marker")
    kv_notes = str(kv.get("notes", "")).lower() if isinstance(kv, dict) else ""
    check("never place credentials" in kv_notes and "use vault reference 43" in kv_notes, "Consul KV notes forbid secrets and point to Vault reference 43")
    intentions = read(root / "consul/intentions.hcl")
    for token in (
        'Kind = "service-intentions"',
        'Name = "ecom-cert-probe"',
        'Name   = "ecom-cert-order"',
        'Action = "allow"',
        'Name   = "*"',
        'Action = "deny"',
    ):
        check(token in intentions, f"Consul intentions contains: {token}")

    packer = read(root / "packer/cert-ami.pkr.hcl")
    for token in (
        "required_plugins",
        'source  = "github.com/hashicorp/amazon"',
        'version = "= 1.8.4"',
        'source "amazon-ebs" "cert_node"',
        "source_ami                  = var.source_ami",
        "base_image_checksum",
        'can(regex("^sha256:[0-9a-f]{64}$", var.base_image_checksum))',
        'can(regex("^[0-9a-f]{64}$", var.consul_sha256))',
        'can(regex("^[0-9a-f]{64}$", var.boundary_sha256))',
        'can(regex("^[0-9a-f]{64}$", var.nomad_sha256))',
        "associate_public_ip_address = false",
        "encrypt_boot                = true",
        "kms_key_id                  = var.kms_key_id",
        'http_tokens                 = "required"',
        "iam_instance_profile        = var.builder_instance_profile",
        'provisioner "shell"',
        'script = "install-cert-components.sh"',
        'post-processor "manifest"',
        'output = "packer-manifest.json"',
        "Never use Packer for ECS Fargate container images",
    ):
        check(token in packer, f"Packer template contains pinned/hardening contract: {token}")
    for tag in REQUIRED_TAGS:
        check(f"{tag} " in packer or f"{tag}=" in packer, f"Packer template records common tag: {tag}")
    for forbidden in ("ssh_password", "aws_secret_access_key", "access_key", ":latest", "associate_public_ip_address = true", 'http_tokens                 = "optional"', "encrypt_boot                = false"):
        check(forbidden not in packer, f"Packer template avoids forbidden token: {forbidden}")
    installer = read(root / "packer/install-cert-components.sh")
    for token in (
        "set -euo pipefail",
        "sha256sum --check --status -",
        "install_cert_binary consul",
        "install_cert_binary boundary",
        "install_cert_binary nomad",
        "systemctl daemon-reload",
        "systemctl disable ecom-cert-consul",
        "releases.hashicorp.com",
        "No credentials or runtime configuration values belong in this script",
    ):
        check(token in installer, f"Packer installer contains checksum/binary/unit guardrail: {token}")
    check("CONSUL_SHA256" in installer and "BOUNDARY_SHA256" in installer and "NOMAD_SHA256" in installer, "Packer installer requires all pinned archive checksums")
    check("token" not in installer.lower() and "password" not in installer.lower(), "Packer installer contains no token/password material")

    controller = read(root / "boundary/controller.hcl")
    worker = read(root / "boundary/worker.hcl")
    for filename, text in (("controller.hcl", controller), ("worker.hcl", worker)):
        check('address = "https://vault.ecom.internal:8200"' in text, f"Boundary {filename} uses HTTPS Vault address")
        check('token   = "env://BOUNDARY_VAULT_TOKEN"' in text, f"Boundary {filename} references Vault token from env only")
        check("vault {" in text and 'listener "tcp"' in text, f"Boundary {filename} configures Vault and TCP listener")
        check("0.0.0.0" not in text, f"Boundary {filename} loopback only")
        replacement = text.replace('token   = "env://BOUNDARY_VAULT_TOKEN"', "")
        check('token   = "' not in replacement and 'token = "' not in replacement, f"Boundary {filename} has no literal token")
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(text), f"Boundary {filename} contains no {label}")
        for match in SECRET_ASSIGNMENT.finditer(text):
            check(match.group(2).startswith(ALLOWED_SECRET_REFERENCE_PREFIXES), f"Boundary {filename} secret-like assignment is env reference only")
    for token in ('purpose     = "api"', "controller {", 'url = "env://BOUNDARY_DATABASE_URL"'):
        check(token in controller, f"Boundary controller contains: {token}")
    for token in ('purpose     = "proxy"', "worker {", 'initial_upstreams = ["127.0.0.1:9210"]'):
        check(token in worker, f"Boundary worker contains: {token}")
    check("tls_disable = true" in controller and "Loopback TLS is disabled only for this local teaching drill" in controller, "Boundary loopback TLS exception documented")

    targets = load_json("boundary/targets.json")
    target_list = targets.get("targets", [])
    check(targets.get("not_application_auth") is True, "Boundary targets explicitly not application auth")
    check(targets.get("application_oidc_jwt_unchanged") is True, "Boundary targets keep application OIDC/JWT unchanged")
    check(isinstance(target_list, list) and len(target_list) == 1, "Boundary targets defines one synthetic target")
    if isinstance(target_list, list) and target_list:
        target = target_list[0]
        check(target.get("name") == "cert-order-db-operator-target", "Boundary target name")
        check(target.get("type") == "tcp" and target.get("address") == "127.0.0.1", "Boundary target loopback TCP only")
        check(target.get("default_port") == 2222, "Boundary target bounded synthetic port")
        session_max = target.get("session_max_seconds")
        check(isinstance(session_max, int) and 1 <= session_max <= 600, "Boundary target session max bounded <=600s")
        library = target.get("credential_library", {})
        check(isinstance(library, dict) and library.get("type") == "vault-generic", "Boundary credential library vault-generic")
        check(library.get("vault_path") == "database/creds/cert-order-readonly", "Boundary brokers cert order dynamic database credentials")
        check(library.get("vault_address") == "https://vault.ecom.internal:8200", "Boundary credential library uses HTTPS Vault")
        check(library.get("vault_token_ref") == "env://BOUNDARY_VAULT_TOKEN", "Boundary credential library token is env reference")
        check("local operator-access drill" in str(target.get("description", "")).lower(), "Boundary target notes local operator-access drill only")

    nomad_server = read(root / "nomad/server.hcl")
    nomad_client = read(root / "nomad/client.hcl")
    nomad_job = read(root / "nomad/cert-probe.nomad.hcl")
    check("comparison-only" in nomad_server.lower(), "Nomad server states comparison-only")
    check("ecs fargate remains the primary" in nomad_server.lower(), "Nomad server states ECS Fargate remains primary")
    check("comparison-only" in nomad_client.lower(), "Nomad client states comparison-only")
    check('datacenter = "dc1"' in nomad_server and "server {" in nomad_server and "bootstrap_expect = 1" in nomad_server, "Nomad server bounded single server")
    check('bind_addr  = "127.0.0.1"' in nomad_server and 'bind_addr  = "127.0.0.1"' in nomad_client, "Nomad agents bind loopback")
    check("acl {" in nomad_server and "acl {" in nomad_client, "Nomad server/client enable ACL blocks")
    check("disable_hostname = true" in nomad_server and "disable_hostname = true" in nomad_client, "Nomad telemetry hostname disabled")
    check("client {" in nomad_client, "Nomad client block configured")
    check("0.0.0.0" not in nomad_server + nomad_client, "Nomad configs loopback only")
    for token in (
        'job "ecom-cert-probe"',
        'type        = "service"',
        'driver = "docker"',
        'image   = "python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c"',
        "network {",
        "resources {",
        "Not the primary runtime",
    ):
        check(token in nomad_job, f"Nomad comparison job contains: {token}")
    check(":latest" not in nomad_job and "@sha256:" in nomad_job, "Nomad job image is pinned digest not latest")

    readme = read(root / "README.md")
    for token in (
        "ECS Fargate remains the primary runtime",
        "Vault remains the only secret manager",
        "Consul KV holds non-secret",
        "never used for ECS Fargate container images",
        "never replaces OIDC/JWT application authentication",
        "Nomad is a comparison-only lab",
        "requires a new ADR",
        "Official exam versions must be verified",
        "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
        "reference `43`",
        "reference `58`",
        "HC-01",
        "HC-03",
        "NOT EXECUTED",
        "time-boxed",
        "teardown",
        "residual",
        "billing lag",
        "zero cost is never claimed",
        "feature parity",
        "cross-cloud equivalence",
        "PQC",
        "managed HCP",
        "modules/hashicorp-vault",
        "modules/consul",
        "modules/hashicorp-packer",
        "modules/boundary",
        "modules/nomad-lab",
    ):
        check(token in readme, f"certification README documents: {token}")

    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in {".hcl", ".json", ".md", ".pkr", ".sh"}):
        if "scripts" in path.relative_to(root).parts or "tests" in path.relative_to(root).parts:
            continue
        text = read(path)
        relative = path.relative_to(root).as_posix()
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(text), f"{relative} contains no {label}")
        for match in SECRET_ASSIGNMENT.finditer(text):
            value = match.group(2)
            check(value.startswith(ALLOWED_SECRET_REFERENCE_PREFIXES) or value.startswith("$"), f"{relative} secret-like assignment {match.group(1)} is env/source reference only")
    combined_configs = consul + nomad_server + nomad_client + controller + worker
    check("0.0.0.0" not in combined_configs, "All local certification configs avoid 0.0.0.0")

    return {
        "section": "configs-and-drills",
        "passed": not errors,
        "errors": errors,
        "checks_passed": len(checks),
        "checks": checks,
    }


def validate_terraform_integration(tf_root: Path = DEFAULT_TF_ROOT, cloud_vault_lab: Path = CLOUD_VAULT_LAB) -> dict[str, Any]:
    checks: list[str] = []
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        if condition:
            checks.append(message)
        else:
            errors.append(message)

    for module in INTEGRATION_MODULES:
        module_dir = tf_root / "modules" / module
        for filename in ("main.tf", "variables.tf", "outputs.tf", "versions.tf", "README.md"):
            check((module_dir / filename).is_file(), f"integration module {module} has {filename}")
        versions = read(module_dir / "versions.tf") if (module_dir / "versions.tf").is_file() else ""
        check('required_version = ">= 1.10.0"' in versions and 'source  = "hashicorp/aws"' in versions and 'version = "~> 6.0"' in versions, f"integration module {module} version contract")
        variables = read(module_dir / "variables.tf") if (module_dir / "variables.tf").is_file() else ""
        for tag in REQUIRED_TAGS:
            check(tag in variables, f"integration module {module} validates tag {tag}")
        readme = read(module_dir / "README.md") if (module_dir / "README.md").is_file() else ""
        for token in ("NOT EXECUTED", "zero cost", "teardown", "residual", "expiry"):
            check(token in readme, f"integration module {module} README documents {token}")

    consul_main = read(tf_root / "modules/consul/main.tf") if (tf_root / "modules/consul/main.tf").is_file() else ""
    consul_vars = read(tf_root / "modules/consul/variables.tf") if (tf_root / "modules/consul/variables.tf").is_file() else ""
    consul_user = read(tf_root / "modules/consul/user_data.sh.tftpl") if (tf_root / "modules/consul/user_data.sh.tftpl").is_file() else ""
    for token in ("associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "aws_vpc_security_group_ingress_rule", "aws_security_group"):
        check(token in consul_main, f"consul integration guardrail: {token}")
    check("associate_public_ip_address = true" not in consul_main and "ingress {" not in consul_main and "egress {" not in consul_main, "consul integration stays private with explicit SG rules")
    check("allowed_cidr_blocks" in consul_vars and "0.0.0.0/0" in consul_vars, "consul module rejects public CIDRs")
    for token in ('default_policy = "deny"', "enable_local_script_checks = false", "connect {", "bootstrap_expect = ${server_count}"):
        check(token in consul_user, f"consul user_data integration guardrail: {token}")

    packer_main = read(tf_root / "modules/hashicorp-packer/main.tf") if (tf_root / "modules/hashicorp-packer/main.tf").is_file() else ""
    packer_vars = read(tf_root / "modules/hashicorp-packer/variables.tf") if (tf_root / "modules/hashicorp-packer/variables.tf").is_file() else ""
    for token in ("aws_iam_role", "aws_iam_instance_profile", "terraform_data", 'var.scan_result == "PASS"', "var.ami_id != var.source_ami_id", 'var.target_workload == "ec2"', "aws_ec2_tag"):
        check(token in packer_main, f"hashicorp-packer integration guardrail: {token}")
    check("Action   = \"*\"" not in packer_main and "Action = \"*\"" not in packer_main and "iam:*" not in packer_main, "hashicorp-packer role has no wildcard action")
    check('contains(["ec2"], var.target_workload)' in packer_vars, "hashicorp-packer rejects non-EC2 targets")
    check("^= [" in packer_vars or "^= [0-9]+" in packer_vars, "hashicorp-packer pins exact plugin version")

    boundary_main = read(tf_root / "modules/boundary/main.tf") if (tf_root / "modules/boundary/main.tf").is_file() else ""
    boundary_user = read(tf_root / "modules/boundary/user_data.sh.tftpl") if (tf_root / "modules/boundary/user_data.sh.tftpl").is_file() else ""
    boundary_outputs = read(tf_root / "modules/boundary/outputs.tf") if (tf_root / "modules/boundary/outputs.tf").is_file() else ""
    for token in ("associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "terraform_data", 'startswith(var.vault_addr, "https://")', "var.vault_role"):
        check(token in boundary_main, f"boundary integration guardrail: {token}")
    for token in ("BOUNDARY_VAULT_TOKEN", "BOUNDARY_DATABASE_URL", "vault {"):
        check(token in boundary_user, f"boundary user_data integration reference: {token}")
    check('token   = "' not in boundary_user.replace('token   = "env://BOUNDARY_VAULT_TOKEN"', ""), "boundary user_data embeds no literal Vault token")
    check("application_auth_replaced" in boundary_outputs and "value       = false" in boundary_outputs, "boundary module output confirms application auth not replaced")

    nomad_main = read(tf_root / "modules/nomad-lab/main.tf") if (tf_root / "modules/nomad-lab/main.tf").is_file() else ""
    nomad_vars = read(tf_root / "modules/nomad-lab/variables.tf") if (tf_root / "modules/nomad-lab/variables.tf").is_file() else ""
    nomad_user = read(tf_root / "modules/nomad-lab/user_data.sh.tftpl") if (tf_root / "modules/nomad-lab/user_data.sh.tftpl").is_file() else ""
    for token in ("associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "terraform_data", 'var.primary_runtime == "ecs-fargate"', "var.comparison_only == true", "comparison-only"):
        check(token in nomad_main, f"nomad-lab integration guardrail: {token}")
    for token in ('var.primary_runtime == "ecs-fargate"', "var.comparison_only == true"):
        check(token in nomad_vars, f"nomad-lab variable validation: {token}")
    for token in ("bootstrap_expect = ${server_count}", "acl {", "disable_hostname = true", "client {"):
        check(token in nomad_user, f"nomad-lab user_data integration guardrail: {token}")

    vault_module = tf_root / "modules" / "hashicorp-vault"
    check(not vault_module.exists(), "modules/hashicorp-vault remains NOT CREATED and approval-gated")
    check(cloud_vault_lab.is_file(), "reference 43 CLOUD_VAULT_LAB.md exists")
    cloud_vault_text = read(cloud_vault_lab) if cloud_vault_lab.is_file() else ""
    for token in ("modules/hashicorp-vault", "Required gates before any cloud Vault apply", "NOT_VERIFIED", "NOT_ASSESSED"):
        check(token in cloud_vault_text, f"reference 43 cloud Vault gate records: {token}")

    aws_dev_main = tf_root / "environments" / "aws-dev" / "main.tf"
    check(aws_dev_main.is_file(), "aws-dev root main.tf exists")
    aws_dev_text = read(aws_dev_main) if aws_dev_main.is_file() else ""
    for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "modules/hashicorp-vault", "hashicorp-ecosystem", "hashicorp-certification"):
        check(marker not in aws_dev_text, f"aws-dev root does not reference {marker}")

    lab_58 = tf_root / "labs" / "58-hashicorp-ecosystem"
    check(lab_58.is_dir(), "reference 58 isolated Terraform lab root preserved")
    lock_58 = read(lab_58 / ".terraform.lock.hcl") if (lab_58 / ".terraform.lock.hcl").is_file() else ""
    check('version     = "6.75.0"' in lock_58 and "registry.terraform.io/hashicorp/aws" in lock_58, "reference 58 lab lockfile still pins hashicorp/aws 6.75.0")

    for module in INTEGRATION_MODULES:
        base = tf_root / "modules" / module
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(tf_root).as_posix()
            if any(part in {"__pycache__", ".terraform", ".pytest_cache"} for part in path.relative_to(base).parts):
                errors.append(f"cache residue in integration module path: {relative}")
                continue
            if path.name in {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "crash.log"} or path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
                errors.append(f"state/plan residue in integration module path: {relative}")
            if path.suffix in {".tf", ".tftpl", ".md"}:
                content = read(path)
                for label, pattern in SECRET_PATTERNS:
                    check(not pattern.search(content), f"{relative} contains no {label}")
    if aws_dev_main.parent.exists():
        for path in sorted(aws_dev_main.parent.iterdir()):
            if path.name in {"terraform.tfvars", "backend.hcl", "terraform.tfstate", "terraform.tfplan", "crash.log", ".terraform"}:
                errors.append(f"unexpected state/cache residue in aws-dev root: {path.name}")

    certification_lab_tf = sorted(p.as_posix() for p in PROJECT_ROOT.rglob("*.tf"))
    check(not certification_lab_tf, "certification lab contains no Terraform root/module files")

    return {
        "section": "terraform-integration",
        "passed": not errors,
        "errors": errors,
        "checks_passed": len(checks),
        "checks": checks,
        "integration_modules": list(INTEGRATION_MODULES),
        "hashicorp_vault_module": "NOT CREATED",
        "product_binaries_executed": "NOT EXECUTED",
        "docker_drills_executed": "NOT EXECUTED",
        "packer_build_executed": "NOT EXECUTED",
        "cloud_actions": "NOT EXECUTED",
    }


def validate_certification_lab(
    root: Path = PROJECT_ROOT,
    tf_root: Path = DEFAULT_TF_ROOT,
    cloud_vault_lab: Path = CLOUD_VAULT_LAB,
) -> dict[str, Any]:
    config_report = validate_catalog_and_drills(root)
    integration_report = validate_terraform_integration(tf_root, cloud_vault_lab)
    errors = [f"configs/drills: {item}" for item in config_report["errors"]] + [f"terraform-integration: {item}" for item in integration_report["errors"]]
    return {
        "reference": "59",
        "local_lab_only": True,
        "passed": not errors,
        "errors": errors,
        "checks_passed": config_report["checks_passed"] + integration_report["checks_passed"],
        "sections": [config_report, integration_report],
        "product_binaries_executed": "NOT EXECUTED",
        "docker_drills_executed": "NOT EXECUTED",
        "packer_build_executed": "NOT EXECUTED",
        "cloud_actions": "NOT EXECUTED",
    }


def _mutations() -> list[tuple[str, str, Any]]:
    def replace_text(old: str, new: str, count: int = -1):
        def apply(path: Path) -> None:
            text = path.read_text(encoding="utf-8")
            if old not in text:
                raise ValueError(f"mutation text not found in {path}: {old}")
            path.write_text(text.replace(old, new, count), encoding="utf-8")
        return apply

    def edit_json(mutator):
        def apply(path: Path) -> None:
            data = json.loads(path.read_text(encoding="utf-8"))
            mutator(data)
            path.write_text(json.dumps(data), encoding="utf-8")
        return apply

    def add_kv_secret(data: dict) -> None:
        data["feature"]["database"] = {"pass" + "word": "synthetic-forbidden-value"}

    def remove_revocation(data: dict) -> None:
        data["roles"]["cert-order-readonly"].pop("revocation_statements", None)

    def unbounded_ttl(data: dict) -> None:
        data["roles"]["cert-order-readonly"]["max_ttl"] = "24h"

    def unbounded_session(data: dict) -> None:
        data["targets"][0]["session_max_seconds"] = 86400

    def catalog_bad_runtime(data: dict) -> None:
        data["runtime_decision"]["primary_runtime"] = "nomad"

    def catalog_bad_exam(data: dict) -> None:
        data["official_source_verification"]["exam_versions_claimed"] = True

    def drill_executed(data: dict) -> None:
        data["status"] = "EXECUTED"

    def drill_drop_revocation(data: dict) -> None:
        data["revocation_and_teardown"] = []

    def drill_cloud_command(data: dict) -> None:
        data["steps"][0]["commands"].append("aws s3 ls")

    return [
        ("vault policy wildcard path", "vault/policies/order-service-readonly.hcl", replace_text('path "secret/data/ecom/cert/order/config"', 'path "*"')),
        ("vault payment isolation removed", "vault/policies/order-service-readonly.hcl", replace_text('capabilities = ["deny"]', 'capabilities = ["read"]')),
        ("vault database role missing revocation", "vault/database-roles.json", edit_json(remove_revocation)),
        ("vault database role unbounded TTL", "vault/database-roles.json", edit_json(unbounded_ttl)),
        ("vault audit raw logging enabled", "vault/audit-device.json", replace_text('"log_raw": "false"', '"log_raw": "true"')),
        ("consul ACL default allow", "consul/consul.hcl", replace_text('default_policy = "deny"', 'default_policy = "allow"')),
        ("consul non-loopback bind", "consul/consul.hcl", replace_text('bind_addr  = "127.0.0.1"', 'bind_addr  = "0.0.0.0"')),
        ("consul UI enabled", "consul/consul.hcl", replace_text("enabled = false", "enabled = true", 1)),
        ("consul secret-like KV key", "consul/kv-non-secret.json", edit_json(add_kv_secret)),
        ("packer unpinned plugin", "packer/cert-ami.pkr.hcl", replace_text('version = "= 1.8.4"', 'version = "~> 1.8.0"')),
        ("packer public IP enabled", "packer/cert-ami.pkr.hcl", replace_text("associate_public_ip_address = false", "associate_public_ip_address = true")),
        ("packer IMDSv2 optional", "packer/cert-ami.pkr.hcl", replace_text('http_tokens                 = "required"', 'http_tokens                 = "optional"')),
        ("packer boot encryption disabled", "packer/cert-ami.pkr.hcl", replace_text("encrypt_boot                = true", "encrypt_boot                = false")),
        ("boundary literal Vault token", "boundary/controller.hcl", replace_text('token   = "env://BOUNDARY_VAULT_TOKEN"', "token   = " + chr(34) + "BLOCKED_LITERAL_VALUE" + chr(34))),
        ("boundary non-HTTPS Vault", "boundary/controller.hcl", replace_text("https://vault.ecom.internal:8200", "http://vault.ecom.internal:8200")),
        ("boundary unbounded session", "boundary/targets.json", edit_json(unbounded_session)),
        ("nomad latest image tag", "nomad/cert-probe.nomad.hcl", replace_text("python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c", "python:latest")),
        ("nomad primary runtime claim", "nomad/server.hcl", replace_text("ECS Fargate remains the primary platform runtime", "Nomad is the primary platform runtime")),
        ("catalog primary runtime changed", "catalog/certification-map.json", edit_json(catalog_bad_runtime)),
        ("catalog exam version claimed", "catalog/certification-map.json", edit_json(catalog_bad_exam)),
        ("drill marked executed", "drills/vault.json", edit_json(drill_executed)),
        ("drill loses revocation and teardown", "drills/vault.json", edit_json(drill_drop_revocation)),
        ("drill includes cloud command", "drills/vault.json", edit_json(drill_cloud_command)),
        ("drill docker run binds all interfaces", "drills/vault.json", replace_text("127.0.0.1:18200:8200", "8200:8200")),
        ("readme drops NOT EXECUTED", "README.md", replace_text("NOT EXECUTED", "EXECUTED")),
    ]


def run_policy_mutation_checks(root: Path = PROJECT_ROOT) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    for label, relative, mutator in _mutations():
        with tempfile.TemporaryDirectory(prefix="hc59-mutation-") as temp_dir:
            copied = Path(temp_dir) / "hashicorp-certification"
            shutil.copytree(root, copied, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
            target = copied / relative
            try:
                mutator(target)
            except Exception as error:
                results.append({"mutation": label, "file": relative, "rejected": False, "error": f"mutation setup failed: {error}"})
                continue
            report = validate_catalog_and_drills(copied)
            results.append({
                "mutation": label,
                "file": relative,
                "rejected": not report["passed"],
                "errors": len(report["errors"]),
            })
    failed = [item for item in results if not item["rejected"]]
    return {
        "passed": not failed,
        "mutations_tested": len(results),
        "mutations_rejected": len(results) - len(failed),
        "failed_mutations": failed,
        "results": results,
    }


def _terraform_mutations() -> list[tuple[str, str, str, str]]:
    return [
        ("consul public IP enabled", "modules/consul/main.tf", "associate_public_ip_address = false", "associate_public_ip_address = true"),
        ("packer failed scan allowed", "modules/hashicorp-packer/main.tf", 'var.scan_result == "PASS"', 'var.scan_result == "FAIL"'),
        ("nomad primary runtime changed", "modules/nomad-lab/main.tf", 'var.primary_runtime == "ecs-fargate"', 'var.primary_runtime == "nomad"'),
        ("boundary non-HTTPS Vault", "modules/boundary/main.tf", 'startswith(var.vault_addr, "https://")', 'startswith(var.vault_addr, "http://")'),
        ("aws-dev wired to consul module", "environments/aws-dev/main.tf", "module \"network\"", "module \"network\" { source = \"../../modules/consul\" }\nmodule \"network\""),
    ]


def run_terraform_integration_mutation_checks(tf_root: Path = DEFAULT_TF_ROOT, cloud_vault_lab: Path = CLOUD_VAULT_LAB) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    for label, relative, old, new in _terraform_mutations():
        with tempfile.TemporaryDirectory(prefix="hc59-tf-mutation-") as temp_dir:
            temp_tf = Path(temp_dir) / "terraform"
            for module in INTEGRATION_MODULES:
                shutil.copytree(tf_root / "modules" / module, temp_tf / "modules" / module)
            aws_dir = temp_tf / "environments" / "aws-dev"
            aws_dir.mkdir(parents=True)
            aws_text = read(tf_root / "environments" / "aws-dev" / "main.tf")
            (aws_dir / "main.tf").write_text(aws_text, encoding="utf-8")
            lab_dir = temp_tf / "labs" / "58-hashicorp-ecosystem"
            lab_dir.mkdir(parents=True)
            (lab_dir / ".terraform.lock.hcl").write_text(read(tf_root / "labs" / "58-hashicorp-ecosystem" / ".terraform.lock.hcl"), encoding="utf-8")
            target = temp_tf / relative
            text = target.read_text(encoding="utf-8")
            if old not in text:
                results.append({"mutation": label, "file": relative, "rejected": False, "error": "mutation text not found"})
                continue
            target.write_text(text.replace(old, new, 1), encoding="utf-8")
            report = validate_terraform_integration(temp_tf, cloud_vault_lab)
            results.append({
                "mutation": label,
                "file": relative,
                "rejected": not report["passed"],
                "errors": len(report["errors"]),
            })
    with tempfile.TemporaryDirectory(prefix="hc59-tf-vault-module-") as temp_dir:
        temp_tf = Path(temp_dir) / "terraform"
        for module in INTEGRATION_MODULES:
            shutil.copytree(tf_root / "modules" / module, temp_tf / "modules" / module)
        aws_dir = temp_tf / "environments" / "aws-dev"
        aws_dir.mkdir(parents=True)
        (aws_dir / "main.tf").write_text(read(tf_root / "environments" / "aws-dev" / "main.tf"), encoding="utf-8")
        lab_dir = temp_tf / "labs" / "58-hashicorp-ecosystem"
        lab_dir.mkdir(parents=True)
        (lab_dir / ".terraform.lock.hcl").write_text(read(tf_root / "labs" / "58-hashicorp-ecosystem" / ".terraform.lock.hcl"), encoding="utf-8")
        vault_dir = temp_tf / "modules" / "hashicorp-vault"
        vault_dir.mkdir(parents=True)
        (vault_dir / "main.tf").write_text("# future module must remain absent in reference 59\n", encoding="utf-8")
        report = validate_terraform_integration(temp_tf, cloud_vault_lab)
        results.append({"mutation": "hashicorp-vault module created", "file": "modules/hashicorp-vault/main.tf", "rejected": not report["passed"], "errors": len(report["errors"])})
    failed = [item for item in results if not item["rejected"]]
    return {
        "passed": not failed,
        "mutations_tested": len(results),
        "mutations_rejected": len(results) - len(failed),
        "failed_mutations": failed,
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate reference 59 local HashiCorp certification lab artifacts.")
    parser.add_argument("--output", help="Optional path to write the JSON report instead of stdout.")
    parser.add_argument("--check-policy-mutations", action="store_true", help="Run offline unsafe config/catalog/drill mutation self-tests.")
    parser.add_argument("--check-terraform-integration", action="store_true", help="Validate existing Terraform module integration contracts only.")
    parser.add_argument("--check-terraform-mutations", action="store_true", help="Run offline Terraform integration mutation self-tests.")
    args = parser.parse_args()

    if args.check_policy_mutations:
        report = run_policy_mutation_checks()
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["passed"] else 1
    if args.check_terraform_integration:
        report = validate_terraform_integration()
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["passed"] else 1
    if args.check_terraform_mutations:
        report = run_terraform_integration_mutation_checks()
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["passed"] else 1

    report = validate_certification_lab()
    payload = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 29 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/scan_project.py` — NEW (file 29 of 33 for reference 59)

Purpose: Offline secret/state/cache/marker/suppression scanner for the certification lab and preserved integration paths.

````python
#!/usr/bin/env python3
"""Offline secret/state/marker/suppression scan for reference 59 certification lab.

Scans the certification lab plus the preserved HashiCorp Terraform integration
modules and reference 58 isolated lab root. Never calls Docker, Packer, Vault,
Consul, Boundary, Nomad, AWS or any cloud API.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
DEFAULT_ROOTS = [
    LAB_ROOT,
    TF_ROOT / "modules" / "consul",
    TF_ROOT / "modules" / "hashicorp-packer",
    TF_ROOT / "modules" / "boundary",
    TF_ROOT / "modules" / "nomad-lab",
    TF_ROOT / "labs" / "58-hashicorp-ecosystem",
]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".yml", ".yaml", ".txt", ".toml", ".cfg", ".ini",
    ".tf", ".tftpl", ".hcl", ".pkr", ".gitignore", "",
}
FORBIDDEN_NAMES = {
    "backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan",
    "packer-manifest.json", "crash.log",
}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".tfstate", ".tfplan", ".log"}
MAX_FILE_BYTES = 1_000_000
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
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|" + r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(r"(?i)\b(password|passwd|secret|client_secret|stringData)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
    ("literal Vault/ACL token assignment", re.compile(r"(?i)\btoken\s*=\s*['\"](?!env://)[^'\"\s]{8,}['\"]")),
]


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else [p.resolve() for p in DEFAULT_ROOTS]
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    paths: list[Path] = []
    for root in roots:
        if (root / ".terraform").exists():
            paths.append(root / ".terraform")
        paths.extend(sorted(path for path in root.rglob("*") if path.is_file()))
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    for path in sorted(set(paths)):
        if path.name == ".terraform" and path.is_dir():
            findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: terraform cache residue")
            continue
        relative_parts = path.relative_to(WORKSPACE_ROOT).parts
        if any(part in SKIP_DIRS for part in relative_parts):
            continue
        if path.resolve() == self_path:
            continue
        if path.name in FORBIDDEN_NAMES or any(path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
            findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: forbidden state/secret/plan/cache file")
            continue
        if path.name != ".gitignore" and path.suffix not in TEXT_SUFFIXES:
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                continue
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        scanned += 1
        relative = path.relative_to(WORKSPACE_ROOT)
        for line_number, line in enumerate(content.splitlines(), start=1):
            for label, pattern in FORBIDDEN_PATTERNS:
                if pattern.search(line):
                    findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"HASHICORP CERTIFICATION LAB SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"HASHICORP CERTIFICATION LAB SCAN PASSED: scanned {scanned} text files; no secrets, state/plan/tfvars/cache files, "
        "task markers, suppressions or literal secret assignments found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 30 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/plan_drills.py` — NEW (file 30 of 33 for reference 59)

Purpose: Read-only planner that prints drill plans with explicit NOT EXECUTED status and never executes commands.

````python
#!/usr/bin/env python3
"""Read-only planner for reference 59 HashiCorp certification drill command plans.

Loads drills/*.json and prints steps, verification points, negative/revocation
drills, teardown/residual checks and UI/CLI navigation. It never executes a
command, starts Docker, invokes a HashiCorp binary, calls a cloud API or writes
runtime state.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

LAB_ROOT = Path(__file__).resolve().parent.parent
DRILLS_DIR = LAB_ROOT / "drills"
PRODUCTS = ("vault", "consul", "packer", "boundary", "nomad")
STATUS_LINE = "PRODUCT BINARIES / DOCKER / PACKER BUILD / PRODUCT RUNTIME / CLOUD ACTIONS: NOT EXECUTED"


def load_drill(product: str) -> dict[str, Any]:
    if product not in PRODUCTS:
        raise ValueError(f"unknown product: {product}")
    path = DRILLS_DIR / f"{product}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("status") != "NOT EXECUTED" or data.get("local_only") is not True:
        raise ValueError(f"drill {product} must remain explicit NOT EXECUTED local-only")
    return data


def build_plan(product: str | None = None) -> dict[str, Any]:
    selected = [product] if product else list(PRODUCTS)
    products = []
    for name in selected:
        drill = load_drill(name)
        products.append({
            "product": name,
            "title": drill["title"],
            "status": drill["status"],
            "local_only": drill["local_only"],
            "official_exam_version": drill["official_exam_version"],
            "time_box_minutes": drill["time_box_minutes"],
            "prerequisites": drill["prerequisites"],
            "domains": drill["domains"],
            "steps": [
                {
                    "id": step["id"],
                    "goal": step["goal"],
                    "commands": step["commands"],
                    "expected": step["expected"],
                }
                for step in drill["steps"]
            ],
            "negative_drills": [
                {
                    "id": item["id"],
                    "goal": item["goal"],
                    "commands": item["commands"],
                    "expected": item["expected"],
                }
                for item in drill["negative_drills"]
            ],
            "revocation_and_teardown": drill["revocation_and_teardown"],
            "residual_checks": drill["residual_checks"],
            "ui_cli_navigation": drill["ui_cli_navigation"],
            "honest_limits": drill["honest_limits"],
        })
    return {
        "reference": "59",
        "status": "NOT EXECUTED",
        "local_only": True,
        "execution_performed": False,
        "warning": STATUS_LINE,
        "official_source_verification": "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
        "products": products,
    }


def format_text(plan: dict[str, Any]) -> str:
    lines = [
        f"Reference {plan['reference']} HashiCorp certification drill plan",
        "STATUS: LOCAL/OFFLINE COMMAND PLAN ONLY — NOT EXECUTED",
        f"Execution performed: {str(plan['execution_performed']).lower()}",
        f"Official exam/product versions: {plan['official_source_verification']}",
        plan["warning"],
        "",
    ]
    for item in plan["products"]:
        lines.extend([
            f"=== {item['product'].upper()} — {item['title']} ===",
            f"Status: {item['status']} | Local only: {str(item['local_only']).lower()} | Time-box: {item['time_box_minutes']} minutes",
            "Prerequisites:",
        ])
        lines.extend(f"  - {entry}" for entry in item["prerequisites"])
        lines.append("Practice domains:")
        lines.extend(f"  - {entry}" for entry in item["domains"])
        lines.append("Hands-on steps (plan only; run later only in an approved disposable local lab):")
        for step in item["steps"]:
            lines.append(f"  [{step['id']}] {step['goal']}")
            for command in step["commands"]:
                lines.append(f"      $ {command}")
            lines.append(f"      Expected: {step['expected']}")
        lines.append("Negative / failure / revocation drills:")
        for step in item["negative_drills"]:
            lines.append(f"  [{step['id']}] {step['goal']}")
            for command in step["commands"]:
                lines.append(f"      $ {command}")
            lines.append(f"      Expected: {step['expected']}")
        lines.append("Revocation and teardown:")
        for step in item["revocation_and_teardown"]:
            lines.append(f"  - {step['step']}")
            for command in step["commands"]:
                lines.append(f"      $ {command}")
            lines.append(f"      Expected: {step['expected']}")
        lines.append("Residual checks:")
        lines.extend(f"  - {entry}" for entry in item["residual_checks"])
        lines.append("UI / CLI navigation:")
        lines.extend(f"  - {entry}" for entry in item["ui_cli_navigation"])
        lines.append("Honest limits:")
        lines.extend(f"  - {entry}" for entry in item["honest_limits"])
        lines.append("")
    lines.append(plan["warning"])
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print reference 59 certification drill plans without executing anything.")
    parser.add_argument("--product", choices=PRODUCTS, help="Limit plan to one product.")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")
    args = parser.parse_args()
    plan = build_plan(args.product)
    if args.format == "json":
        print(json.dumps(plan, indent=2, sort_keys=True))
    else:
        print(format_text(plan), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 31 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/run-local-validation.sh` — NEW (file 31 of 33 for reference 59)

Purpose: Eight-stage offline validation runner covering syntax, scanner, tests, validators, structure gate, secret scan, residue and doc/map verification.

````bash
#!/usr/bin/env bash
# Offline/local-only validation for reference 59 HashiCorp certification hands-on path.
# No Docker daemon, HashiCorp product binary, Packer build, AWS credential or cloud API.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$LAB_DIR/../../../.." && pwd)"
TF_ROOT="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform"
ECOSYSTEM_LAB="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/hc59-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python, checking shell syntax and Terraform formatting..."
python3 - "$LAB_DIR" <<'PY'
from pathlib import Path
import sys

lab = Path(sys.argv[1])
files = sorted(
    path for path in lab.rglob("*.py")
    if "__pycache__" not in path.parts and ".pytest_cache" not in path.parts
)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
print(f"Python syntax compiled for {len(files)} files.")
PY
bash -n "$LAB_DIR/scripts/run-local-validation.sh"
bash -n "$LAB_DIR/packer/install-cert-components.sh"
terraform -chdir="$TF_ROOT" fmt -check -recursive

echo "[2/8] Scanning certification lab, preserved Terraform integration modules and reference 58 lab root..."
python3 "$LAB_DIR/scripts/scan_project.py"

echo "[3/8] Running offline config/drill/planner/unsafe-mutation tests..."
cd "$LAB_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Running static certification lab and Terraform integration validators..."
python3 "$LAB_DIR/scripts/validate_certification_lab.py" --output "$TMP_ROOT/certification-report.json" >/dev/null
python3 - "$TMP_ROOT/certification-report.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["passed"] is True, report["errors"]
assert report["reference"] == "59" and report["local_lab_only"] is True
for key in (
    "product_binaries_executed",
    "docker_drills_executed",
    "packer_build_executed",
    "cloud_actions",
):
    assert report[key] == "NOT EXECUTED", (key, report[key])
assert report["checks_passed"] >= 350, report["checks_passed"]
assert len(report["errors"]) == 0
print(
    f"Certification validator passed: {report['checks_passed']} checks; "
    "product binaries, Docker drills, Packer build and cloud actions NOT EXECUTED."
)
PY
python3 "$LAB_DIR/scripts/validate_certification_lab.py" --check-policy-mutations > "$TMP_ROOT/policy-mutations.json"
python3 - "$TMP_ROOT/policy-mutations.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["passed"] is True, report["failed_mutations"]
print(f"Unsafe lab mutation self-test passed: {report['mutations_rejected']}/{report['mutations_tested']} rejected.")
PY
python3 "$LAB_DIR/scripts/validate_certification_lab.py" --check-terraform-integration > "$TMP_ROOT/terraform-integration.json"
python3 "$LAB_DIR/scripts/validate_certification_lab.py" --check-terraform-mutations > "$TMP_ROOT/terraform-mutations.json"
python3 - "$TMP_ROOT/terraform-integration.json" "$TMP_ROOT/terraform-mutations.json" <<'PY'
from pathlib import Path
import json
import sys

integration = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
mutations = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
assert integration["passed"] is True, integration["errors"]
assert integration["hashicorp_vault_module"] == "NOT CREATED"
assert integration["checks_passed"] >= 60, integration["checks_passed"]
assert mutations["passed"] is True, mutations["failed_mutations"]
print(
    f"Terraform integration contract passed: {integration['checks_passed']} checks; "
    f"unsafe integration mutations rejected {mutations['mutations_rejected']}/{mutations['mutations_tested']}; "
    "modules/hashicorp-vault remains NOT CREATED."
)
PY

echo "[5/8] Running read-only drill planner and checking no command execution/output drift..."
python3 "$LAB_DIR/scripts/plan_drills.py" > "$TMP_ROOT/drill-plan.txt"
python3 "$LAB_DIR/scripts/plan_drills.py" --product vault > "$TMP_ROOT/vault-plan.txt"
grep -q "STATUS: LOCAL/OFFLINE COMMAND PLAN ONLY — NOT EXECUTED" "$TMP_ROOT/drill-plan.txt"
grep -q "PRODUCT BINARIES / DOCKER / PACKER BUILD / PRODUCT RUNTIME / CLOUD ACTIONS: NOT EXECUTED" "$TMP_ROOT/drill-plan.txt"
for pair in "vault:VAULT" "consul:CONSUL" "packer:PACKER" "boundary:BOUNDARY" "nomad:NOMAD"; do
  product="${pair%%:*}"
  upper="${pair##*:}"
  grep -q "=== ${upper} —" "$TMP_ROOT/drill-plan.txt"
done
grep -q "vault lease revoke" "$TMP_ROOT/vault-plan.txt"
echo "Read-only planner emitted all 5 product plans with explicit NOT EXECUTED status."

echo "[6/8] Running existing Terraform structure validator and secret-scan gates..."
python3 "$TF_ROOT/scripts/verify_terraform_structure.py"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$LAB_DIR"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/consul"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/hashicorp-packer"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/boundary"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/nomad-lab"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/labs/58-hashicorp-ecosystem"

echo "[7/8] Checking cache/state/secret residue and Terraform integration isolation..."
for directory in "$LAB_DIR" "$TF_ROOT/modules/consul" "$TF_ROOT/modules/hashicorp-packer" "$TF_ROOT/modules/boundary" "$TF_ROOT/modules/nomad-lab" "$TF_ROOT/labs/58-hashicorp-ecosystem"; do
  if [[ -e "$directory/.terraform" ]]; then
    echo "Unexpected .terraform cache in $directory" >&2
    exit 1
  fi
  if find "$directory" -type f \( -name '*.tfstate' -o -name '*.tfstate.*' -o -name '*.tfplan' -o -name 'terraform.tfvars' -o -name 'backend.hcl' -o -name 'packer-manifest.json' -o -name 'crash.log' \) | grep -q .; then
    echo "Unexpected state/plan/tfvars/backend/manifest residue in $directory" >&2
    exit 1
  fi
done
if find "$LAB_DIR" -type d \( -name '__pycache__' -o -name '.pytest_cache' -o -name '.mypy_cache' \) | grep -q .; then
  echo "Unexpected Python cache residue in certification lab" >&2
  exit 1
fi
if find "$LAB_DIR" -type f \( -name '*.pyc' -o -name '*.pyo' -o -name '*.log' -o -name '*.sqlite' -o -name '*.sqlite3' \) | grep -q .; then
  echo "Unexpected cache/log/db residue in certification lab" >&2
  exit 1
fi
if [[ -e "$TF_ROOT/modules/hashicorp-vault" ]]; then
  echo "modules/hashicorp-vault must remain NOT CREATED in reference 59" >&2
  exit 1
fi
echo "No cache/state/plan/tfvars/backend/manifest/log residue; hashicorp-vault module remains NOT CREATED."

echo "[8/8] Re-validating preserved reference 58 and reference 59 exact sections/diagrams/map invariants..."
python3 "$ECOSYSTEM_LAB/scripts/verify_reference_58.py"
python3 "$LAB_DIR/scripts/verify_reference_59.py"

echo "LOCAL VALIDATION PASSED: reference 59 certification configs, catalogs, five NOT EXECUTED drill plans, planner, unsafe-mutation tests, Terraform integration guardrails, scanners, preserved reference 58 validation and reference 59 document/map validation succeeded with NO Docker, HashiCorp product binary, Packer build, AWS credential or cloud API call."
````

### File 32 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/tests/test_hashicorp_certification.py` — NEW (file 32 of 33 for reference 59)

Purpose: Thirteen offline unit/integration tests including unsafe mutation rejection and planner/scanner behavior.

````python
#!/usr/bin/env python3
"""Offline tests for reference 59 HashiCorp certification hands-on path.

No Docker daemon, HashiCorp product binary, Packer build, AWS credential or
cloud API is used. These tests validate local configs, drill plans, official
source-verification boundary, Terraform integration contracts, unsafe-mutation
rejection and the read-only planner.
"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
SCRIPTS = LAB_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from plan_drills import PRODUCTS, STATUS_LINE, build_plan
from validate_certification_lab import (
    CLOUD_VAULT_LAB,
    INTEGRATION_MODULES,
    REQUIRED_OFFICIAL_URLS,
    run_policy_mutation_checks,
    run_terraform_integration_mutation_checks,
    validate_certification_lab,
    validate_terraform_integration,
)


class HashiCorpCertificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = validate_certification_lab()

    def test_local_validator_passes_and_execution_statuses_not_executed(self) -> None:
        self.assertTrue(self.report["passed"], self.report["errors"])
        self.assertEqual(self.report["reference"], "59")
        self.assertTrue(self.report["local_lab_only"])
        for key in ("product_binaries_executed", "docker_drills_executed", "packer_build_executed", "cloud_actions"):
            self.assertEqual(self.report[key], "NOT EXECUTED", key)
        self.assertGreater(self.report["checks_passed"], 350)
        for section in self.report["sections"]:
            self.assertTrue(section["passed"], section["errors"])
            self.assertGreater(section["checks_passed"], 100)

    def test_catalog_requires_official_verification_and_preserves_boundaries(self) -> None:
        catalog = json.loads((LAB_ROOT / "catalog/certification-map.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["reference"], "59")
        self.assertEqual(catalog["status"], "LOCAL_OFFLINE_HANDS_ON_PATH_ONLY")
        official = catalog["official_source_verification"]
        self.assertTrue(official["required_before_study_or_lab"])
        self.assertEqual(official["status"], "NOT EXECUTED")
        self.assertFalse(official["exam_versions_claimed"])
        for url in REQUIRED_OFFICIAL_URLS:
            self.assertIn(url, official["official_urls"])
        self.assertIn("question dump", official["note"].lower())
        decision = catalog["runtime_decision"]
        self.assertEqual(decision["primary_runtime"], "ecs-fargate")
        self.assertIn("reference 43", decision["vault_secret_manager"])
        self.assertIn("non-secret", decision["consul_kv"].lower())
        self.assertIn("EC2", decision["packer_scope"])
        self.assertIn("Fargate", decision["packer_scope"])
        self.assertIn("never", decision["packer_scope"].lower())
        self.assertIn("operator access", decision["boundary_scope"])
        self.assertIn("OIDC/JWT", decision["boundary_scope"])
        self.assertIn("comparison-only", decision["nomad_scope"])
        self.assertIn("ADR", decision["nomad_scope"])
        self.assertEqual(decision["aws_cloud_actions"], "NOT EXECUTED")
        self.assertIn("hashicorp-vault", catalog["products"]["vault"]["terraform_integration"])
        self.assertIn("NOT CREATED", catalog["products"]["vault"]["terraform_integration"])
        self.assertIn("reference 43", catalog["products"]["vault"]["terraform_integration"])
        for module in INTEGRATION_MODULES:
            product = "packer" if module == "hashicorp-packer" else ("nomad" if module == "nomad-lab" else module)
            self.assertIn(f"modules/{module}", catalog["products"][product]["terraform_integration"])

    def test_all_drills_are_not_executed_loopback_and_time_boxed(self) -> None:
        for product in PRODUCTS:
            drill = json.loads((LAB_ROOT / f"drills/{product}.json").read_text(encoding="utf-8"))
            self.assertEqual(drill["status"], "NOT EXECUTED", product)
            self.assertTrue(drill["local_only"], product)
            self.assertEqual(drill["reference"], "59", product)
            self.assertTrue(drill["official_exam_version"].startswith("VERIFY_OFFICIAL_HASHICORP_SOURCE"), product)
            self.assertGreaterEqual(drill["time_box_minutes"], 10, product)
            self.assertLessEqual(drill["time_box_minutes"], 120, product)
            self.assertGreaterEqual(len(drill["steps"]), 3, product)
            self.assertGreaterEqual(len(drill["negative_drills"]), 2, product)
            self.assertGreaterEqual(len(drill["revocation_and_teardown"]), 1, product)
            self.assertGreaterEqual(len(drill["residual_checks"]), 4, product)
            self.assertGreaterEqual(len(drill["ui_cli_navigation"]), 3, product)
            self.assertTrue(any("NOT EXECUTED" in item for item in drill["honest_limits"]), product)
            commands = [command for step in drill["steps"] + drill["negative_drills"] for command in step["commands"]]
            for step in drill["revocation_and_teardown"]:
                commands.extend(step["commands"])
            for command in commands:
                lowered = command.lower()
                for forbidden in ("terraform apply", "terraform destroy", "gcloud ", "packer build", "docker push", "kubectl ", ":latest", "--privileged"):
                    self.assertNotIn(forbidden, lowered, f"{product}: {command}")
                if "docker run" in command:
                    self.assertIn("127.0.0.1:", command, f"{product}: {command}")
                if "0.0.0.0" in command:
                    self.assertIn("VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200", command, f"{product}: {command}")
                    self.assertIn("-p 127.0.0.1:18200:8200", command, f"{product}: {command}")
            joined = " ".join(commands)
            if product == "packer":
                self.assertIn("rm -rf", joined, product)
                self.assertIn("ecom-cert-packer", joined, product)
            else:
                self.assertIn("docker rm -f", joined, product)
            self.assertIn("unset ", joined, product)
            residual = " ".join(drill["residual_checks"])
            self.assertIn("docker ps", residual, product)
            self.assertIn("No cloud resource", residual, product)
        vault_commands = " ".join(
            command for step in json.loads((LAB_ROOT / "drills/vault.json").read_text(encoding="utf-8"))["steps"]
            for command in step["commands"]
        )
        self.assertIn("hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6", vault_commands)
        self.assertIn("--log-driver none", vault_commands)

    def test_vault_policies_db_roles_leases_and_audit_guardrails(self) -> None:
        order_policy = (LAB_ROOT / "vault/policies/order-service-readonly.hcl").read_text(encoding="utf-8")
        payment_policy = (LAB_ROOT / "vault/policies/payment-service-isolated.hcl").read_text(encoding="utf-8")
        for policy in (order_policy, payment_policy):
            self.assertNotIn('path "*"', policy)
            self.assertNotIn("sudo", policy.lower())
            self.assertIn('capabilities = ["read"]', policy)
            self.assertIn('capabilities = ["deny"]', policy)
        self.assertIn('path "secret/data/ecom/cert/payment/*"', order_policy)
        self.assertIn('path "secret/data/ecom/cert/order/*"', payment_policy)
        roles = json.loads((LAB_ROOT / "vault/database-roles.json").read_text(encoding="utf-8"))["roles"]
        for role_name in ("cert-order-readonly", "cert-payment-owner"):
            role = roles[role_name]
            self.assertEqual(role["default_ttl"], "5m")
            self.assertEqual(role["max_ttl"], "15m")
            revocation = role["revocation_statements"]
            self.assertTrue(any("DROP OWNED BY" in item for item in revocation))
            self.assertTrue(any("DROP ROLE IF EXISTS" in item for item in revocation))
            self.assertTrue(any("{{name}}" in item and "{{password}}" in item for item in role["creation_statements"]))
        self.assertIn("cert_items", " ".join(roles["cert-order-readonly"]["creation_statements"]))
        self.assertNotIn("cert_payments", " ".join(roles["cert-order-readonly"]["creation_statements"]))
        audit = json.loads((LAB_ROOT / "vault/audit-device.json").read_text(encoding="utf-8"))
        self.assertEqual(audit["options"]["log_raw"], "false")
        self.assertEqual(audit["options"]["mode"], "0600")
        self.assertTrue(audit["options"]["hmac_accessor"])
        database_config = json.loads((LAB_ROOT / "vault/database-config-drill.json").read_text(encoding="utf-8"))
        self.assertEqual(database_config["plugin_name"], "postgresql-database-plugin")
        self.assertNotIn("pass" + "word", database_config)

    def test_consul_is_loopback_non_secret_default_deny_health_and_intentions(self) -> None:
        consul = (LAB_ROOT / "consul/consul.hcl").read_text(encoding="utf-8")
        for token in (
            'bind_addr  = "127.0.0.1"',
            'client_addr = "127.0.0.1"',
            "enable_local_script_checks = false",
            "ui_config {",
            "enabled = false",
            'default_policy = "deny"',
            "connect {",
        ):
            self.assertIn(token, consul)
        self.assertNotIn("0.0.0.0", consul)
        agent = (LAB_ROOT / "consul/agent-service.hcl").read_text(encoding="utf-8")
        for token in ('name    = "ecom-cert-probe"', 'http     = "http://127.0.0.1:8089/health/ready"', 'interval = "10s"'):
            self.assertIn(token, agent)
        kv_data = json.loads((LAB_ROOT / "consul/kv-non-secret.json").read_text(encoding="utf-8"))
        kv_text = json.dumps(kv_data["feature"]).lower()
        for forbidden in ("password", "secret", "token", "private_key"):
            self.assertNotIn(forbidden, kv_text)
        intentions = (LAB_ROOT / "consul/intentions.hcl").read_text(encoding="utf-8")
        self.assertIn('Name   = "ecom-cert-order"', intentions)
        self.assertIn('Name   = "*"', intentions)
        self.assertIn('Action = "deny"', intentions)

    def test_packer_is_pinned_immutable_hardened_checksum_verified_and_ec2_only(self) -> None:
        template = (LAB_ROOT / "packer/cert-ami.pkr.hcl").read_text(encoding="utf-8")
        for token in (
            'version = "= 1.8.4"',
            'source  = "github.com/hashicorp/amazon"',
            "base_image_checksum",
            'can(regex("^[0-9a-f]{64}$", var.consul_sha256))',
            'can(regex("^[0-9a-f]{64}$", var.boundary_sha256))',
            'can(regex("^[0-9a-f]{64}$", var.nomad_sha256))',
            "associate_public_ip_address = false",
            "encrypt_boot                = true",
            'http_tokens                 = "required"',
            'script = "install-cert-components.sh"',
            'post-processor "manifest"',
            "Never use Packer for ECS Fargate container images",
        ):
            self.assertIn(token, template)
        self.assertNotIn(":latest", template)
        self.assertNotIn("ssh_password", template)
        script = (LAB_ROOT / "packer/install-cert-components.sh").read_text(encoding="utf-8")
        for token in ("sha256sum --check --status -", "install_cert_binary consul", "install_cert_binary boundary", "install_cert_binary nomad", "systemctl disable ecom-cert-consul"):
            self.assertIn(token, script)
        module_main = (TF_ROOT / "modules/hashicorp-packer/main.tf").read_text(encoding="utf-8")
        self.assertIn('var.target_workload == "ec2"', module_main)
        self.assertIn('var.scan_result == "PASS"', module_main)
        self.assertIn("var.ami_id != var.source_ami_id", module_main)

    def test_boundary_is_operator_access_vault_brokered_env_only_and_not_app_auth(self) -> None:
        for filename in ("boundary/controller.hcl", "boundary/worker.hcl"):
            text = (LAB_ROOT / filename).read_text(encoding="utf-8")
            self.assertIn('address = "https://vault.ecom.internal:8200"', text)
            self.assertIn('token   = "env://BOUNDARY_VAULT_TOKEN"', text)
            self.assertIn("vault {", text)
            self.assertNotIn("hvs.", text)
            self.assertNotIn("0.0.0.0", text)
        controller = (LAB_ROOT / "boundary/controller.hcl").read_text(encoding="utf-8")
        self.assertIn('url = "env://BOUNDARY_DATABASE_URL"', controller)
        self.assertIn("Loopback TLS is disabled only for this local teaching drill", controller)
        targets = json.loads((LAB_ROOT / "boundary/targets.json").read_text(encoding="utf-8"))
        self.assertTrue(targets["not_application_auth"])
        self.assertTrue(targets["application_oidc_jwt_unchanged"])
        target = targets["targets"][0]
        self.assertEqual(target["session_max_seconds"], 300)
        self.assertEqual(target["credential_library"]["type"], "vault-generic")
        self.assertEqual(target["credential_library"]["vault_path"], "database/creds/cert-order-readonly")
        self.assertEqual(target["credential_library"]["vault_token_ref"], "env://BOUNDARY_VAULT_TOKEN")
        boundary_main = (TF_ROOT / "modules/boundary/main.tf").read_text(encoding="utf-8")
        self.assertIn('startswith(var.vault_addr, "https://")', boundary_main)
        boundary_outputs = (TF_ROOT / "modules/boundary/outputs.tf").read_text(encoding="utf-8")
        self.assertIn('output "application_auth_replaced"', boundary_outputs)
        self.assertIn("value       = false", boundary_outputs)

    def test_nomad_is_comparison_only_pinned_digest_and_ecs_fargate_primary(self) -> None:
        server = (LAB_ROOT / "nomad/server.hcl").read_text(encoding="utf-8")
        client = (LAB_ROOT / "nomad/client.hcl").read_text(encoding="utf-8")
        job = (LAB_ROOT / "nomad/cert-probe.nomad.hcl").read_text(encoding="utf-8")
        self.assertIn("comparison-only", server.lower())
        self.assertIn("ecs fargate remains the primary", server.lower())
        self.assertIn("comparison-only", client.lower())
        self.assertIn("acl {", server)
        self.assertIn('bind_addr  = "127.0.0.1"', server)
        self.assertIn('job "ecom-cert-probe"', job)
        self.assertIn('driver = "docker"', job)
        self.assertIn("@sha256:", job)
        self.assertNotIn(":latest", job)
        nomad_main = (TF_ROOT / "modules/nomad-lab/main.tf").read_text(encoding="utf-8")
        self.assertIn('var.primary_runtime == "ecs-fargate"', nomad_main)
        self.assertIn("var.comparison_only == true", nomad_main)
        self.assertIn("comparison-only", nomad_main)

    def test_terraform_integration_points_preserved_and_cert_lab_not_wired(self) -> None:
        integration = validate_terraform_integration()
        self.assertTrue(integration["passed"], integration["errors"])
        self.assertEqual(integration["hashicorp_vault_module"], "NOT CREATED")
        self.assertFalse((TF_ROOT / "modules/hashicorp-vault").exists())
        self.assertTrue(CLOUD_VAULT_LAB.is_file())
        cloud_vault = CLOUD_VAULT_LAB.read_text(encoding="utf-8")
        self.assertIn("modules/hashicorp-vault", cloud_vault)
        self.assertIn("Required gates before any cloud Vault apply", cloud_vault)
        aws_dev = (TF_ROOT / "environments/aws-dev/main.tf").read_text(encoding="utf-8")
        for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "hashicorp-certification"):
            self.assertNotIn(marker, aws_dev)
        lock_58 = (TF_ROOT / "labs/58-hashicorp-ecosystem/.terraform.lock.hcl").read_text(encoding="utf-8")
        self.assertIn('version     = "6.75.0"', lock_58)
        self.assertFalse(any((LAB_ROOT).rglob("*.tf")))

    def test_planner_is_read_only_and_lists_all_products_not_executed(self) -> None:
        plan = build_plan()
        self.assertEqual(plan["reference"], "59")
        self.assertEqual(plan["status"], "NOT EXECUTED")
        self.assertFalse(plan["execution_performed"])
        self.assertEqual(plan["warning"], STATUS_LINE)
        self.assertEqual([item["product"] for item in plan["products"]], list(PRODUCTS))
        for item in plan["products"]:
            self.assertEqual(item["status"], "NOT EXECUTED")
            self.assertTrue(item["local_only"])
            self.assertGreaterEqual(len(item["steps"]), 3)
            self.assertTrue(item["honest_limits"])
        single = build_plan("packer")
        self.assertEqual([item["product"] for item in single["products"]], ["packer"])
        completed = subprocess.run(
            [sys.executable, str(SCRIPTS / "plan_drills.py"), "--product", "vault"],
            capture_output=True, text=True, check=True, timeout=30,
        )
        self.assertIn("STATUS: LOCAL/OFFLINE COMMAND PLAN ONLY", completed.stdout)
        self.assertIn("NOT EXECUTED", completed.stdout)
        self.assertIn("vault lease revoke", completed.stdout)

    def test_validator_rejects_unsafe_lab_mutations(self) -> None:
        report = run_policy_mutation_checks()
        self.assertTrue(report["passed"], report["failed_mutations"])
        self.assertGreaterEqual(report["mutations_tested"], 20)
        self.assertEqual(report["mutations_rejected"], report["mutations_tested"])
        for item in report["results"]:
            self.assertTrue(item["rejected"], item)
            self.assertGreater(item["errors"], 0, item)

    def test_terraform_integration_rejects_unsafe_mutations_and_vault_module_creation(self) -> None:
        report = run_terraform_integration_mutation_checks()
        self.assertTrue(report["passed"], report["failed_mutations"])
        self.assertGreaterEqual(report["mutations_tested"], 6)
        self.assertEqual(report["mutations_rejected"], report["mutations_tested"])

    def test_scanner_reports_clean_workspace_without_modifying_files(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(SCRIPTS / "scan_project.py"), str(LAB_ROOT)],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("SCAN PASSED", completed.stdout)
        self.assertNotIn("FAILED", completed.stderr)


if __name__ == "__main__":
    unittest.main()
````

### File 33 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/scripts/verify_reference_59.py` — NEW (file 33 of 33 for reference 59)

Purpose: Reference validator checking 33 exact full-file sections, 10 numbered Mermaid diagrams, disclosures, map invariants, hygiene and guardrails.

````python
#!/usr/bin/env python3
"""Offline validator for reference 59 HashiCorp certification hands-on path.

Checks exact doc sections, required headings/disclosures, 10 Mermaid diagrams,
local certification configs/drills/catalog, Terraform integration guardrails,
clean cache/state residue and service-map row/pointer invariants. Never runs
Docker, Packer, Vault, Consul, Boundary, Nomad, Terraform apply or cloud APIs.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PLATFORM_REL = "04_APPLICATION/ecommerce-platform/platform/hashicorp-certification"

EXPECTED_FILES = [
    f"{PLATFORM_REL}/.gitignore",
    f"{PLATFORM_REL}/README.md",
    f"{PLATFORM_REL}/catalog/certification-map.json",
    f"{PLATFORM_REL}/vault/policies/order-service-readonly.hcl",
    f"{PLATFORM_REL}/vault/policies/payment-service-isolated.hcl",
    f"{PLATFORM_REL}/vault/database-config-drill.json",
    f"{PLATFORM_REL}/vault/database-roles.json",
    f"{PLATFORM_REL}/vault/order-role.sql",
    f"{PLATFORM_REL}/vault/order-revoke.sql",
    f"{PLATFORM_REL}/vault/audit-device.json",
    f"{PLATFORM_REL}/consul/consul.hcl",
    f"{PLATFORM_REL}/consul/agent-service.hcl",
    f"{PLATFORM_REL}/consul/kv-non-secret.json",
    f"{PLATFORM_REL}/consul/intentions.hcl",
    f"{PLATFORM_REL}/packer/cert-ami.pkr.hcl",
    f"{PLATFORM_REL}/packer/install-cert-components.sh",
    f"{PLATFORM_REL}/boundary/controller.hcl",
    f"{PLATFORM_REL}/boundary/worker.hcl",
    f"{PLATFORM_REL}/boundary/targets.json",
    f"{PLATFORM_REL}/nomad/server.hcl",
    f"{PLATFORM_REL}/nomad/client.hcl",
    f"{PLATFORM_REL}/nomad/cert-probe.nomad.hcl",
    f"{PLATFORM_REL}/drills/vault.json",
    f"{PLATFORM_REL}/drills/consul.json",
    f"{PLATFORM_REL}/drills/packer.json",
    f"{PLATFORM_REL}/drills/boundary.json",
    f"{PLATFORM_REL}/drills/nomad.json",
    f"{PLATFORM_REL}/scripts/validate_certification_lab.py",
    f"{PLATFORM_REL}/scripts/scan_project.py",
    f"{PLATFORM_REL}/scripts/plan_drills.py",
    f"{PLATFORM_REL}/scripts/run-local-validation.sh",
    f"{PLATFORM_REL}/tests/test_hashicorp_certification.py",
    f"{PLATFORM_REL}/scripts/verify_reference_59.py",
]

REQUIRED_HEADINGS = [
    "# 59 — HashiCorp Certification Hands-On Path: Vault, Consul, Packer, Boundary and Nomad Full Reference",
    "## Clear classification",
    "## Start here",
    "## Certification domain map and official-source verification",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Certification lab procedure (documented only, NOT EXECUTED)",
    "## Turn record / chat transcript",
]
REQUIRED_DISCLOSURES = [
    "NOT EXECUTED",
    "local/offline",
    "Python 3.12.12",
    "Terraform 1.17.2",
    "ECS Fargate",
    "primary runtime",
    "official",
    "exam version",
    "domain weights",
    "question dump",
    "Vault",
    "reference 43",
    "reference 58",
    "reference 59",
    "Consul",
    "Packer",
    "Boundary",
    "Nomad",
    "non-secret",
    "ACL",
    "intentions",
    "Connect",
    "mTLS",
    "immutable",
    "checksum",
    "sha256",
    "scan",
    "EC2",
    "Fargate",
    "credential brokering",
    "OIDC",
    "JWT",
    "comparison-only",
    "new ADR",
    "time-boxed",
    "expiry",
    "budget",
    "teardown",
    "residual",
    "billing lag",
    "zero cost",
    "HC-01",
    "HC-08",
    "feature parity",
    "cross-cloud equivalence",
    "PQC",
    "managed HCP",
    "KV v2",
    "seal/unseal",
    "audit",
    "lease",
    "dynamic",
    "modules/hashicorp-vault",
    "modules/consul",
    "modules/hashicorp-packer",
    "modules/boundary",
    "modules/nomad-lab",
    "33 exact",
    "10 numbered Mermaid",
]
FILE_SECTION_PATTERN = re.compile(
    r"^### File \d+ — `(?P<path>[^`]+)`[^\n]*\n\n"
    r".*?\n\n"
    r"````[A-Za-z0-9_-]*\n"
    r"(?P<content>.*?)\n"
    r"````\n",
    re.M | re.S,
)
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 59 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
        errors.append(f"expected {len(EXPECTED_FILES)} exact file sections, found {len(sections)}")
    mermaid_blocks = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    diagram_headings = re.findall(r"^### Diagram 59\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, {len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != REQUIRED_MERMAID_COUNT:
        errors.append(f"expected {REQUIRED_MERMAID_COUNT} Mermaid diagrams, found {len(mermaid_blocks)}")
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
    errors.extend(table_width_errors(doc, "doc 59"))
    return errors, len(sections), len(mermaid_blocks)


def validate_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    expected_platform = {path[len(PLATFORM_REL) + 1:] for path in EXPECTED_FILES}
    actual_platform: set[str] = set()
    if not LAB_ROOT.is_dir():
        return [f"expected directory missing: {PLATFORM_REL}"]
    for path in LAB_ROOT.rglob("*"):
        relative_parts = path.relative_to(LAB_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"} for part in relative_parts):
            errors.append(f"cache residue in reference 59 path: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        actual_platform.add(path.relative_to(LAB_ROOT).as_posix())
        relative = path.relative_to(WORKSPACE_ROOT).as_posix()
        if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".log"}:
            errors.append(f"cache/db/log residue in reference 59 path: {relative}")
        if path.name in {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "packer-manifest.json", "crash.log"}:
            errors.append(f"state/plan/secret residue in reference 59 path: {relative}")
        if path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
            errors.append(f"state/plan residue in reference 59 path: {relative}")
    missing = sorted(expected_platform - actual_platform)
    extra = sorted(actual_platform - expected_platform)
    if missing:
        errors.append(f"missing certification lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in certification lab: {extra}")

    vault_module = TF_ROOT / "modules" / "hashicorp-vault"
    if vault_module.exists():
        errors.append("modules/hashicorp-vault must remain NOT CREATED in reference 59")
    aws_dev_main = TF_ROOT / "environments" / "aws-dev" / "main.tf"
    aws_dev_text = aws_dev_main.read_text(encoding="utf-8") if aws_dev_main.is_file() else ""
    for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "modules/hashicorp-vault", "hashicorp-ecosystem", "hashicorp-certification"):
        if marker in aws_dev_text:
            errors.append(f"aws-dev root must not reference certification lab integration marker: {marker}")
    certification_tf = sorted(path.relative_to(WORKSPACE_ROOT).as_posix() for path in LAB_ROOT.rglob("*.tf")) if LAB_ROOT.is_dir() else []
    if certification_tf:
        errors.append(f"certification lab must remain static with no Terraform files: {certification_tf}")
    return errors


def validate_guardrails() -> list[str]:
    errors: list[str] = []
    scripts = str(LAB_ROOT / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    try:
        from validate_certification_lab import validate_certification_lab, run_policy_mutation_checks, run_terraform_integration_mutation_checks
        from plan_drills import build_plan
    except Exception as error:
        return [f"certification validator/planner cannot be imported: {error}"]
    try:
        report = validate_certification_lab()
    except Exception as error:
        return [f"certification validator execution failed: {error}"]
    if not report.get("passed"):
        errors.extend(f"certification validator: {item}" for item in report.get("errors", [])[:20])
    for key in ("product_binaries_executed", "docker_drills_executed", "packer_build_executed", "cloud_actions"):
        if report.get(key) != "NOT EXECUTED":
            errors.append(f"certification report must keep {key} at NOT EXECUTED")
    if report.get("checks_passed", 0) < 350:
        errors.append(f"expected at least 350 certification checks, got {report.get('checks_passed')}")
    try:
        mutations = run_policy_mutation_checks()
    except Exception as error:
        return errors + [f"policy mutation self-test execution failed: {error}"]
    if not mutations.get("passed") or mutations.get("mutations_tested", 0) < 20:
        errors.append(f"policy mutation self-test failed: {mutations.get('failed_mutations')}")
    try:
        tf_mutations = run_terraform_integration_mutation_checks()
    except Exception as error:
        errors.append(f"Terraform integration mutation self-test failed to run: {error}")
    else:
        if not tf_mutations.get("passed") or tf_mutations.get("mutations_tested", 0) < 6:
            errors.append(f"Terraform integration unsafe mutations were not all rejected: {tf_mutations.get('failed_mutations')}")
    try:
        plan = build_plan()
    except Exception as error:
        errors.append(f"planner failed to build plan: {error}")
    else:
        if plan.get("status") != "NOT EXECUTED" or plan.get("execution_performed") is not False or len(plan.get("products", [])) != 5:
            errors.append("planner must produce 5 product plans with explicit NOT EXECUTED and execution_performed=false")
    catalog_path = LAB_ROOT / "catalog/certification-map.json"
    if catalog_path.is_file():
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        if catalog.get("official_source_verification", {}).get("exam_versions_claimed") is not False:
            errors.append("catalog must not claim exam versions")
        if catalog.get("runtime_decision", {}).get("primary_runtime") != "ecs-fargate":
            errors.append("catalog must keep ECS Fargate as primary runtime")
    readme = (LAB_ROOT / "README.md").read_text(encoding="utf-8") if (LAB_ROOT / "README.md").is_file() else ""
    for token in (
        "ECS Fargate remains the primary runtime",
        "Official exam versions must be verified",
        "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
        "NOT EXECUTED",
        "teardown",
        "residual",
        "billing lag",
        "zero cost is never claimed",
        "HC-01",
        "modules/hashicorp-vault",
        "modules/consul",
        "modules/hashicorp-packer",
        "modules/boundary",
        "modules/nomad-lab",
    ):
        if token not in readme:
            errors.append(f"certification README missing required boundary/runbook token: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_59 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 59 |")
            and "59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_59:
        errors.append("service map row 59 registry entry is missing")
    else:
        if "PLANNED" in row_59 or "NOT CREATED" in row_59:
            errors.append("service map row 59 still marks reference 59 as planned/not created")
        if "NOT EXECUTED" not in row_59:
            errors.append("service map row 59 must preserve honest Docker/product/cloud status NOT EXECUTED")
    for row_number, filename in (
        ("58", "58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md"),
        ("57", "57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md"),
        ("56", "56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md"),
        ("55", "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md"),
        ("54", "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`60`**" not in map_text and "reference `60`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 60")
    if "reference `59`" not in map_text:
        errors.append("service map must preserve reference 59 validation/pointer context for reference 58 verifier compatibility")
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
    errors.extend(validate_files_and_hygiene())
    errors.extend(validate_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 59 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, Vault/Consul/Packer/Boundary/Nomad local configs and five "
        "NOT EXECUTED drill plans, planner, unsafe-mutation and Terraform integration guardrails, "
        "no cache/state residue, turn record at end, map row 59/rows 58-51A preserved and pointer 60."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

## Local validation evidence

**Executed locally/offline on 2026-12-20 with Python `3.12.12`, Terraform `1.17.2`, `bash` and `mmdc`.** No Docker daemon was used by these offline stages; separately, the Vault local runtime drill below used Docker with pinned images. No Consul/Packer/Boundary/Nomad binary, Packer build, AWS credential, cloud API or paid resource was used.

| Stage | Command | Result | Honest scope |
|---:|---|---|---|
| 1 | `python3` compile all lab `.py` files; `bash -n scripts/run-local-validation.sh`; `bash -n packer/install-cert-components.sh`; `terraform -chdir=05_INFRASTRUCTURE/terraform fmt -check -recursive` | 5 Python files compiled; both shell scripts valid; Terraform formatting exit 0. | Static syntax/format only. |
| 2 | `python3 scripts/scan_project.py` | **59 text files scanned clean**; no secrets, state/plan/tfvars/backend/cache files, task markers, suppressions or literal secret assignments. | Scans lab plus four preserved modules and reference 58 lab root. |
| 3 | `python3 -m unittest discover -s tests -p 'test_*.py' -v` | **Ran 13 tests ... OK**. | Offline unit/mutation/planner/scanner tests only. |
| 4 | `python3 scripts/validate_certification_lab.py` | `passed: true`, **2380 checks**, 0 errors; product/Docker/Packer/cloud statuses `NOT EXECUTED`. | Static config/drill/catalog and Terraform integration checks. |
| 5 | `python3 scripts/validate_certification_lab.py --check-policy-mutations` | **25/25** unsafe lab mutations rejected. | Proves validator rejects unsafe edits, not runtime enforcement. |
| 6 | `python3 scripts/validate_certification_lab.py --check-terraform-integration` and `--check-terraform-mutations` | Integration contract **249 checks** passed; **6/6** mutations rejected; `modules/hashicorp-vault` remains `NOT CREATED`. | Preserved module contracts only; no Terraform apply. |
| 7 | `python3 scripts/plan_drills.py` and `--product vault` | All five product plans printed with `NOT EXECUTED` and `execution_performed: false`; no commands run. | Read-only planner output only. |
| 8 | `python3 05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py`; existing `verify_secrets_scan.py` gates for lab and preserved module/lab paths; residue checks | Structure validator passed 14 existing modules; secret scans passed; no cache/state/plan/tfvars/backend/manifest/log residue. | Preserves reference 49/58 contracts; no cloud action. |
| 9 | `python3 scripts/verify_reference_59.py`; preserved `verify_reference_58.py`; `mmdc` render check | **33/33 exact full-file sections**, **10 numbered Mermaid diagrams** rendered, required disclosures present, map row `59`, rows `58`–`51A` preserved, pointer `60`, table widths 0 errors. | Documentation/map consistency only. |

**Not executed in any offline stage:** Docker run/build/pull, product binaries, policy writes/enforcement, KV operations, database engine setup, dynamic credential issuance, lease/token revocation runtime checks, ACL bootstrap/403, service health transition, intentions enforcement, Connect/mTLS handshake, Boundary session/credential brokering, Nomad job/ACL runtime, Packer init/fmt/validate/build/scan, plugin/archive download, AMI/snapshot lifecycle, Terraform real plan/apply/destroy, cloud API or cost. **Separately, the Vault drill below executed Vault/PostgreSQL container runtime checks on 2026-12-20 and was torn down.** Consul, Packer, Boundary, Nomad runtime and all cloud steps remain **NOT EXECUTED** and approval-gated.

## Warnings, limitations and honest gap register

| # | Warning / limitation | Impact | Required future action |
|---:|---|---|---|
| 1 | Official HashiCorp exam names/versions/domain weights were not verified online. | Catalog is a practice map, not a current exam specification. | Learner verifies official pages before study; update catalog/doc only with dated official evidence. |
| 2 | No Consul, Packer, Boundary or Nomad binary/container ran; only the Vault + PostgreSQL dev drill executed (2026-12-20). | Vault runtime evidence exists for the dev drill only; remaining product syntax/version compatibility and runtime behavior are unproven. | Run the remaining drills only in approved disposable local labs with verified pinned versions. |
| 3 | Vault drill used in-memory dev mode only. | Executed evidence covers KV v2, policies, dynamic DB credentials, lease/token revocation and file audit only; it does not prove production sealing, auto-unseal, HA, storage backend, TLS or auth hardening. | Approved Vault server lab/design and reference 43 cloud gate before any cloud Vault. |
| 4 | Dynamic DB drill uses synthetic loopback PostgreSQL with `sslmode=disable` exception. | Not a production database security posture. | Use TLS and approved secret injection in any non-loopback environment. |
| 5 | Boundary loopback controller config disables channel TLS for teaching. | Not a production Boundary TLS posture. | Enable and verify TLS, KMS root, worker auth and database security in an approved lab. |
| 6 | Consul optional Connect/mTLS block is config presence only. | Does not prove mTLS certificates, mesh data plane or intentions runtime enforcement. | Separate approved Connect/mTLS runtime lab with generated test certificates and verification. |
| 7 | Packer template was not validated with the real plugin. | HCL may require version-specific syntax/plugin verification. | Verify official plugin docs and run `packer init/fmt/validate` in an approved disposable environment. |
| 8 | Archive SHA-256 variables are required inputs, not verified values. | Checksum gate exists structurally but real hashes must come from official sources. | Obtain and verify official release checksums before any approved build. |
| 9 | No Packer build, AMI scan, AMI lifecycle or cloud artifact was executed. | No immutable AMI, scan `PASS` or cleanup evidence exists. | Approval-gated disposable EC2/Packer lab with scan, tags, deregistration and snapshot cleanup. |
| 10 | Nomad is comparison-only. | Nothing here supports making Nomad a primary runtime. | New ADR and full migration/cost/ops decision before any adoption. |
| 11 | `modules/hashicorp-vault` is not created. | Cloud Vault Terraform remains future/approval-gated per reference 43. | Complete reference 43 cloud gates and explicit approval before module creation. |
| 12 | Local tests cannot prove runtime security or exam readiness. | No feature parity, PQC, managed HCP, cross-cloud equivalence or exam pass guarantee is claimed. | Accumulate real approved lab evidence and official study/version verification. |
| 13 | No cloud resources exist and no cloud cost was incurred in this slice. | Future approved clouds can incur cost and billing lag. | Budget/expiry/time-box/teardown/residual owner and cost check before/after any cloud lab; zero cost never claimed. |
| 14 | Existing reference 58 modules and lab root are preserved only. | No Terraform apply/destroy or cloud change is proven for reference 59. | Follow reference 58 serial procedure separately if cloud lab is later approved. |
| 15 | Host product CLIs were absent during the Vault drill; Vault CLI ran via `docker exec` and the execution used no host port publish. | The host-CLI form of `drills/vault.json` (loopback-published ports) was not itself executed; the container-only form was. | Re-run the published-port form when host CLIs exist, or keep `docker exec` documented as the executed variant. |

## Certification lab procedure (Vault executed 2026-12-20; Consul, Packer, Boundary, Nomad and cloud documented only, NOT EXECUTED)

The Vault drill step was executed on 2026-12-20 in a disposable local lab (see "Vault local runtime evidence"); the remaining product steps and every cloud step below are for a future explicitly approved run and remain **NOT EXECUTED**.

### Preconditions before any future run

| Gate | Requirement | Evidence to record when later approved |
|---:|---|---|
| 1 | Learner manual verification of official HashiCorp exam versions, domain weights and product docs. | Dated official source URL/version notes outside Git secrets. |
| 2 | Explicit human approval for local disposable lab; owner; time-box; stop condition; teardown/residual owner. | Written approval reference; time-box minutes; named owner. |
| 3 | Docker daemon/CLI and required images pinned by digest, verified from official sources; loopback ports only; no host network, no privileged mode and no cloud credentials in environment. | `docker version`, image digest list, reviewed command plan, empty cloud credential check. |
| 4 | Synthetic-only data and runtime-only secret references; no production data, real credentials or committed secret values. | Redacted environment variable names only; no secret values in logs or files. |
| 5 | For Packer, official plugin/archive versions and SHA-256 values verified from official sources and an approved disposable build account/budget/teardown plan. | Official version/checksum notes; approval; scan policy; cleanup owner. |
| 6 | For any future cloud lab, separate approval, account/region/project, budget/expiry, isolated backend/state, private network, KMS, teardown and independent residual owner. | Separate written approval and cloud-only runbook evidence. |

### Local drill execution sequence (documented; every runtime line is NOT EXECUTED)

| Step | Lab action (future approved run only) | Expected real evidence if later executed | Status |
|---:|---|---|---|
| 1 | Run `validate_certification_lab.py`, scanner, unit tests and planner; confirm all pass and read the selected drill plan. | Offline validation output; selected product/time-box/owner. | Local offline validation executed; drill runtime `NOT EXECUTED`. |
| 2 | Review official docs/version/domain source and record it; confirm approval/time-box and loopback-only plan. | Dated official verification note; approval reference. | `NOT EXECUTED`. |
| 3 | **Vault (EXECUTED 2026-12-20):** pinned dev container with synthetic runtime root reference; wrote policies; wrote/read/versioned synthetic KV v2 values; enabled database engine; configured pinned PostgreSQL container; created bounded role; read dynamic credentials; renewed then revoked lease; revoked token; enabled file audit device with `log_raw=false`; checked audit metadata; seal/unseal kept as concept only; tore down containers/network/audit. | Real Vault 2.2.2 status, policy writes, KV versions 1 and 2, database role, lease TTL 300s, revoked credential login failure, token lookup 403, audit entries with no raw root token or DB credential value, clean residual checks. | `EXECUTED (dev drill, local only)`; seal/unseal and production server `NOT EXECUTED`. |
| 4 | **Consul:** start loopback server with ACL default deny and UI/script checks disabled; bootstrap ACL; create scoped token; register synthetic service and health check; read health; write/read non-secret KV; verify anonymous/wrong-scope 403; apply default-deny intentions allowing only one source; optionally test Connect/mTLS concept separately. | Server logs/status, ACL token policy read, service/health API output, KV output, 403 evidence, intention check output. | `NOT EXECUTED`. |
| 5 | **Packer:** with official plugin/version/checksums verified, run `packer init`, `packer fmt -check`, `packer validate` and `packer inspect`; review hardening/tags/manifest/scan contract. Only after separate approval, run a disposable build/scan in an approved environment. | Real init/validate/inspect output; approved build manifest/AMI ID/scan result/tags; official checksum verification notes. | `NOT EXECUTED`. |
| 6 | **Boundary:** start synthetic loopback database; start controller/worker with runtime env references and HTTPS Vault; configure target and vault-generic credential library; authorize bounded operator session; verify brokered dynamic credential; test unauthorized/expired access; inspect session audit; cancel session; revoke lease; confirm OIDC/JWT application auth unchanged. | Real controller/worker health, target/library output, bounded session/audit ID, redacted brokered access proof, denial after cancel/revoke, no app auth change. | `NOT EXECUTED`. |
| 7 | **Nomad:** start comparison-only loopback server/client with ACL; bootstrap token/scoped policy; submit digest-pinned synthetic probe job; inspect job/allocation; test unauthorized request; stop and purge job; delete ACL token. | Real server/client status, ACL bootstrap/policy, job/alloc status, unauthorized denial, stop/purge and token deletion evidence. | `NOT EXECUTED`. |
| 8 | Revoke all runtime tokens, leases, sessions and credentials; run typed teardown removing local containers, volumes, temp directories, audit logs and shell references. | Revocation confirmation; `docker rm -f`/`rm -rf` output; `unset` list. | `NOT EXECUTED`. |
| 9 | Independent residual check: `docker ps -a`, listeners/ports, temp files, process list, Vault leases/tokens, Consul tokens, Boundary sessions, Nomad jobs/tokens; for any future approved cloud lab check AMIs/snapshots/instances/ENIs/IAM/KMS/SG/SSM/state/backups and billing lag. | Clean residual output; redacted evidence archive; explicit remaining gaps; **zero cost never claimed**. | `NOT EXECUTED`. |
| 10 | Update doc `59` and map row `59` only after real evidence exists; preserve prior references. | Diff of doc/map plus real redacted output references. | `NOT EXECUTED`. |

## Turn record / chat transcript

### Learner request / task

```text
next deteailed reference and all the details ready for implementation and apply

Continue strict numbered order at reference 59 after reference 58: create the HashiCorp certification-oriented hands-on path across Vault (dev/server, auth methods/policies/KV v2/database dynamic credentials/leases/revoke/audit devices/seal-unseal), Consul (service registration/health checks/KV/non-secret config/Connect intentions/mesh), Packer (immutable image template/build/validate/inspect/tags/scan), Boundary (controller/worker/targets/Vault credential brokering/session access) and Nomad (comparison-only job/scheduler lab); include local Docker commands, Terraform module integration points hashicorp-vault/consul/packer/boundary/nomad-lab, UI/CLI click navigation, failure/negative/revocation drills and time-boxed teardown/residual check; follow references 58 and 43; verify official HashiCorp exam versions; do not execute unapproved cloud/product/Docker actions; validate locally/offline, scan, render Mermaid, preserve references 01-58 and 51A, and update the service reference map only after real local validation with the serial lab/cloud procedure ready.
```

### Assistant final response (preserved)

- Completed reference `59` locally/offline only: added `04_APPLICATION/ecommerce-platform/platform/hashicorp-certification/` with a certification catalog, Vault least-privilege policies and synthetic database dynamic-credential roles/config plus audit device contract, Consul loopback ACL/default-deny/non-secret KV/health/intentions/optional Connect configs, Packer pinned immutable EC2 AMI template with checksum/hardening/tags/manifest contract and checksum-verified installer, Boundary controller/worker env-reference configs with bounded target and Vault credential brokering, Nomad comparison-only configs and digest-pinned probe, five detailed drill plans, README, validator, scanner, read-only planner, eight-stage offline runner, 13 tests and reference verifier.
- Preserved references `01`–`58` and optional `51A`. No new Terraform root/module was created; `modules/hashicorp-vault` remains **NOT CREATED** and approval-gated by reference `43` `CLOUD_VAULT_LAB.md`; existing reference 58 modules `consul`, `hashicorp-packer`, `boundary`, `nomad-lab` and isolated lab root are integration points only and `aws-dev` is not wired to the certification lab.
- Executed locally/offline with Python `3.12.12` and Terraform `1.17.2`: compiled Python, validated shell syntax, Terraform formatting exit 0; `validate_certification_lab.py` **2380 checks passed/0 errors** with product/Docker/Packer/cloud statuses `NOT EXECUTED`; **25/25** unsafe lab mutations and **6/6** Terraform integration mutations rejected; **13 tests OK**; scanner **59 text files clean**; five planner outputs explicit `NOT EXECUTED` and `execution_performed: false`; existing Terraform structure validator preserved 14 modules; existing secret scans and residue checks passed; reference validator **33/33 exact full-file sections**, **10 numbered Mermaid diagrams** rendered, required disclosures present, map row `59`, preserved rows `58`–`51A`, pointer `60`, table widths 0 errors.
- **NOT EXECUTED:** every Docker run/container, Vault/Consul/Packer/Boundary/Nomad product binary, Vault policy/KV/database/lease/token/audit/seal-unseal runtime operation, Consul ACL/service/health/KV/intention/Connect mTLS runtime operation, Packer init/fmt/validate/build/scan/plugin/checksum/AMI action, Boundary session/credential brokering/revocation runtime action, Nomad job/ACL runtime action, Terraform real plan/apply/destroy, AWS/Azure/GCP credential/API/resource, teardown/residual cloud check and cost. No feature parity, cross-cloud equivalence, PQC, managed HCP, official exam-version verification, exam pass guarantee or zero-cost claim is made; billing lag is possible for any future approved cloud lab and **zero cost is never claimed**.
- Updated `SERVICE_REFERENCE_MAP.md` only after local validation: row `59` is now local/offline validated with evidence and `NOT EXECUTED` status, prior rows and history are preserved, and the canonical next pointer is reference `60`. Future approved execution follows the official-source verification → approval/time-box/budget/owner → loopback-only disposable local lab → step verification → negative/failure/revocation drills → lease/token/session revocation → teardown → residual check procedure in doc `59`, updating doc `59`/map only after real redacted output exists.

### Follow-up turn — Docker Vault drill execution (2026-12-20)

**Learner request:** with the Docker daemon now running, execute and record the reference `59` local drills honestly before proceeding to reference `60`.

**What was done:** ran the Vault drill against pinned local Vault 2.2.2 and PostgreSQL 18.7 containers on a disposable bridge, captured redacted output, fixed the four real defects listed above (network publish incompatibility, PostgreSQL dependent-object revocation, missing SQL files and wrong database host), re-ran the drill to a clean result, and re-ran the full offline validation, scanner, tests, validators and both reference verifiers.

**Honest outcome:** Vault local dev drill executed and torn down with clean residual checks (KV v2 versions/metadata, policy 403 denials, dynamic DB credential issuance, lease renewal/revocation invalidation, token revocation 403, audit checks). Consul, Packer, Boundary and Nomad runtime drills, Packer build/scan, Terraform real plan/apply/destroy and all cloud actions remain **NOT EXECUTED**; no verified pinned images/binaries were available for those products and official exam/product version verification remains **NOT EXECUTED**. No commits were made. Map row `59` updated to record the executed Vault evidence while preserving prior rows.
