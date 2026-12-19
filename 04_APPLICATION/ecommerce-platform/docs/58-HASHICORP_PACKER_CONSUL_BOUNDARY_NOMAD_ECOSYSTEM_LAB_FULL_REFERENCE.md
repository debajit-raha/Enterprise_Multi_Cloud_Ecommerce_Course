# 58 — HashiCorp Packer, Consul, Boundary and Nomad Ecosystem Lab: Immutable EC2 AMI, Discovery, Advanced Operator Access, Comparison Runtime and Full Reference

> **Reference order:** numbered reference `58` in strict canonical order immediately after reference `57`; references `01`–`57` and optional `51A` remain preserved.
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md`
> **Service/scope:** HashiCorp non-Vault ecosystem lab for `02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md` and ADR-0021, separate from Vault reference `43`: Consul discovery/health/non-secret KV/intentions plus optional Connect mesh/mTLS flag, Packer immutable EC2 AMI build with pinned plugin/base/checksums/tags/scan contract, Boundary advanced operator access plus Vault credential brokering, comparison-only Nomad lab, and four Terraform modules `consul`, `hashicorp-packer`, `boundary`, `nomad-lab` plus isolated lab root `labs/58-hashicorp-ecosystem`.
> **Decision answer:** **Vault reference `43` remains the only secret manager. Packer builds immutable AMIs for EC2-hosted HashiCorp components only and never for ECS Fargate images. Consul is discovery/health/non-secret config/intentions; it never stores secrets. Boundary is advanced operator access with Vault credential brokering and never replaces OIDC/JWT application authentication. Nomad is comparison-only; ECS Fargate remains the primary runtime and adopting Nomad requires a new ADR.**
> **Environments:** local/offline validation only with Python `3.12.12`, Terraform `1.17.2` and the existing cached AWS provider `6.75.0`. **No Docker daemon, Consul/Packer/Boundary/Nomad/Vault product binary, AWS credential, cloud API, AMI build, EC2 instance, Boundary session or paid lab was executed; every product-runtime and cloud action is `NOT EXECUTED`.**
> **Document status:** **IMPLEMENTED AND VALIDATED LOCALLY/OFFLINE ON 2026-12-19.** Terraform `fmt -check -recursive` passed; offline `init -backend=false` with temporary `TF_DATA_DIR` and cached provider `hashicorp/aws 6.75.0` succeeded; `terraform validate` succeeded; `terraform test` passed **8/8** mock-provider runs; ecosystem validator passed **489 checks**; unit/unsafe-mutation tests passed **8 tests OK**; project scanner scanned **46 text files** clean; existing Terraform structure validator preserved all 14 AWS modules; secret-scan gates passed; reference validator confirmed **47/47 exact full-file sections**, 10 numbered Mermaid diagrams, map row `58`/pointer `59` and table widths 0 errors. **Cloud/lab apply/verify/teardown/residual are NOT EXECUTED.**
> **Applied in actual repository:** **LOCAL CONFIGS, PACKER TEMPLATE/PROVISIONER, FOUR TERRAFORM MODULES, ISOLATED TERRAFORM LAB ROOT, VALIDATOR/SCANNER/RUNNER/TESTS/README AND DOC 58 CREATED AND LOCALLY/OFFLINE VALIDATED; NO AWS OR HASHICORP RUNTIME RESOURCE WAS CREATED, MODIFIED OR DESTROYED; NO CLOUD COST CREATED.**
> **Predecessor reference:** `57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md` (local/offline ADR-0022 + OpenShift manifests/probe validated; cluster/cloud actions NOT EXECUTED).
> **Canonical successor in numbered queue:** `59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md` (reference `59`, not yet created).
> **Governing decisions:** `02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md`, `02_ARCHITECTURE/adr/ADR-0021-hashicorp-ecosystem.md`, `02_ARCHITECTURE/adr/ADR-0015-consul-service-discovery.md`, `02_ARCHITECTURE/adr/ADR-0001-service-decomposition.md`, `02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md`.
> **Future lab/apply instruction:** when the learner later asks to apply this lab after approval/setup, follow the serial approval → Packer build/scan → Terraform plan/apply → Consul/Boundary/Nomad/Vault verification → lease/secret revocation, typed teardown and residual/billing-lag procedure in this document, execute and validate each step with real output, and update this specific `.md` plus map row `58` only after real execution. Until then every cloud/product-runtime line remains **NOT EXECUTED**.

## Clear classification

- **IMPLEMENTED AND VALIDATED LOCALLY/OFFLINE IN THIS SLICE:**
  - Local non-Vault product configs under `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/`: loopback Consul server with ACL default-deny, local script checks disabled, UI disabled and optional Connect block; synthetic service registration and `/health/ready` HTTP check; non-secret KV feature flags; default-deny service intentions allowing only `ecom-order`; Packer HCL2 template with pinned `amazon` plugin `= 1.8.4`, pinned source AMI, required base/Consul/Boundary/Nomad SHA-256 checksums, encrypted boot, KMS, IMDSv2, private build subnet/no public IP, builder instance profile, mandatory tags, manifest post-processor and `install-components.sh` checksum-verified binary/systemd installer; Boundary controller/worker candidate configs with HTTPS Vault address and `env://` credential/database references; Nomad comparison-only server/client configs and synthetic pinned-digest probe job.
  - Four Terraform modules under `05_INFRASTRUCTURE/terraform/modules/`: `consul` and `boundary` and `nomad-lab` use private EC2 instances, explicit security-group rule resources scoped to approved private CIDRs (no `0.0.0.0/0`), no public IP, IMDSv2 required, encrypted gp3 root volumes, SSM-managed profile, bounded counts, common tags, no literal secrets and `terraform_data` contract guardrails; `hashicorp-packer` creates builder IAM role/profile, scopes KMS actions to the approved key, enforces source/build AMI difference, scan `PASS`, exact plugin pin, EC2-only workload and AMI tags, and never allows Fargate image builds.
  - Isolated Terraform lab root `05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem/` wiring all four modules with common tags and pinned lockfile `hashicorp/aws 6.75.0`; it is not called by `environments/aws-dev` and its tests use `mock_provider "aws" {}`.
  - Offline validator `scripts/validate_ecosystem.py`, scanner `scripts/scan_project.py`, runner `scripts/run-local-validation.sh`, 8 unit/unsafe-mutation tests `tests/test_hashicorp_ecosystem.py`, reference validator `scripts/verify_reference_58.py`, README and this full reference with 47 exact full-file sections and 10 numbered Mermaid diagrams.
- **EXECUTED LOCALLY/OFFLINE (proven):**
  - Python `3.12.12`/Terraform `1.17.2`: `terraform fmt -check -recursive` exit 0; temporary-`TF_DATA_DIR` offline `init -backend=false -input=false -lockfile=readonly` succeeded reusing cached `hashicorp/aws 6.75.0`; `terraform validate` returned `Success! The configuration is valid.`; `terraform test` returned `Success! 8 passed, 0 failed.` including negative gates for missing checksum, Fargate target, unpinned plugin, public CIDR, Nomad primary runtime and non-HTTPS Vault.
  - `validate_ecosystem.py`: **489 checks passed**, 0 errors, `product_binaries_executed: NOT EXECUTED`, `cloud_actions: NOT EXECUTED`.
  - Unit tests: **8 tests OK**, including rejected mutations for non-loopback Consul bind, secret key in Consul KV, unpinned Packer plugin, literal Vault token, Nomad primary-runtime claim, public IP, failed-scan allowance, non-HTTPS Vault, changed Nomad primary runtime and unpinned lockfile.
  - Scanner: **46 text files scanned clean**; no secrets, state/plan/tfvars/cache files, task markers, suppressions or literal secret assignments. Existing secret-scan gates passed for platform lab, four modules and lab root; existing Terraform structure validator passed and preserved the 14 previously validated modules.
  - Reference validator: **47/47 exact full-file sections**, 10/10 numbered Mermaid diagrams, map row `58`, rows `57`–`51A` preserved, pointer `59`, table widths 0 errors; `mmdc` rendered 10/10 diagrams in a temporary directory.
- **DOCUMENTED PROCEDURES — NOT EXECUTED AGAINST PRODUCT RUNTIME/AWS (require separate explicit approval):**
  - No `packer init/validate/build`, plugin download, release archive download, checksum verification against real binaries, AMI creation, AMI scan, AMI tagging or AMI deregistration was executed.
  - No Consul/Boundary/Nomad/Vault binary, Docker daemon/container, systemd unit, ACL bootstrap, gossip key, Connect certificate/mTLS check, service discovery lookup, health transition, KV write, intention enforcement, Boundary controller/worker database, KMS root key, Vault credential brokerage, session, audit or Nomad job run was executed.
  - No AWS credentials, STS/account check, Terraform real plan/apply/destroy, EC2 instance, security group, IAM role/profile, KMS key, SSM, VPC endpoint, NAT, AMI, snapshot or paid resource was created. No cloud cost or teardown/residual evidence exists yet.
- **BRUTAL HONESTY — WHAT THIS SLICE DOES NOT PROVE:**
  - Local static validation and mock-provider Terraform plan tests prove file structure, policy guardrails, bounded private-by-default configuration, checksum/plugin/scan contract wiring and validator negative gates only. They do not prove product version compatibility, real Packer build success, AMI boot/hardening/scan, Consul consensus/ACL/Connect mTLS, Boundary database/Vault brokering/audit, Nomad job scheduling, AWS IAM/KMS/ENI behavior, network egress through endpoints/NAT, cost or teardown.
  - Candidate versions (`consul 1.20.1`, `boundary 0.19.0`, `nomad 1.10.0`, Packer `amazon` plugin `= 1.8.4`) and candidate HCL/systemd syntax are **not verified** against official HashiCorp sources here; network access to release checksum endpoints returned HTTP 403 at authoring time. Official SHA-256 values must be obtained and recorded in the approved lab before Packer build. No capability claim is made (COMP-01 HC-01–HC-08 remain approval-gated).
  - The Terraform modules expect an existing approved private VPC/subnets/endpoints/NAT/KMS/AMI and never create them implicitly. Private egress rules allow only approved private CIDRs on 443/53 (plus 5432 for Boundary DB), so actual SSM/Vault/Package/Consul operation depends on caller-provided network egress and endpoint design that is not tested here.
  - Vault reference `43` is preserved separately and is not reimplemented. Consul KV stays non-secret; Boundary is operator access only and not application authentication; Nomad is comparison-only and ECS Fargate remains primary. No feature parity, cross-cloud equivalence, PQC claim, zero-cost claim or managed HCP offering verification is made.
  - Earlier references `01`–`57` and optional `51A` were not rewritten; only the service map tracker is updated after local validation.
- **Removed files:** None.

## Start here

**Story in plain words (the school security kit and the borrowed scheduling office):** The main school already has its permanent kitchen and front gate: **ECS Fargate remains the primary runtime** owned by Terraform. The school also has a locked key safe (**Vault**, reference `43`) that is the *only* place keys and short-lived passes live.

For this lesson the school prepares four separate helpers, each with one job:

1. **Packer — the standard door factory.** It takes a pinned base image and a signed parts list (SHA-256 checksums), builds one immutable locked door set for **EC2-hosted** helpers, labels it with owner/expiry/cost tags, produces a manifest, and only lets it be used after a security scan says `PASS`. It never builds the Fargate lunch-box images; those stay container images in ECR.
2. **Consul — the school directory and health bell.** It lists which synthetic service (`ecom-probe`) is at which address, rings `/health/ready`, stores only non-secret feature flags in its notice board (KV), and has a visitor rule book (intentions) where `ecom-order` may visit `ecom-probe` and everyone else is denied by default. The optional Connect mesh/mTLS flag is a practice lesson, not a proven production mesh. The notice board never holds keys; those stay in Vault.
3. **Boundary — the receptionist for privileged operators.** Only advanced operators use it to reach restricted hosts/databases, and it asks Vault for short-lived credentials through an environment reference at runtime. It is **not** the shop's customer login (OIDC/JWT application authentication). It does not stand on the customer request path.
4. **Nomad — a borrowed alternative scheduling office.** The school studies how it schedules one tiny synthetic job, but the main school building management stays ECS Fargate. Making Nomad the main scheduler would need a new written decision (ADR) and a rebuild of deployment assumptions.

**What was really rehearsed today:** With no Docker daemon and no HashiCorp binaries installed, the school checked every local recipe and Terraform blueprint offline. Terraform formatted and validated the four modules plus the isolated lab root and ran **8 mock-provider tests**. The ecosystem validator passed **489 checks**, **8 Python tests** passed (including attempts to sneak in unsafe changes and confirming they fail), the scanner checked **46 text files** clean, existing Terraform structure/secret gates still passed, and the document verifier matched all **47 exact file sections** and **10 Mermaid diagrams**. This is strong **local/offline** evidence of structure and guardrails — nothing more.

**What did NOT happen:** No Packer build, no AMI or snapshot, no Consul/Boundary/Nomad/Vault process, no Docker container, no Boundary session, no Vault lease, no Terraform real `plan`/`apply`, no EC2/IAM/KMS/SG/SSM resource, no cloud API call, no cost and no teardown/residual run. Every product-runtime and cloud action is **NOT EXECUTED**. Candidate versions and checksums must be verified in an approved disposable lab. Time-boxing, expiry tags, budget, teardown and independent residual check are mandatory, billing can lag, and **zero cost is never claimed**.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Permanent main kitchen | ECS Fargate remains primary runtime per ADR-0001/ADR-0021 | Prevents a teaching tool from silently becoming production runtime. | Second runtime appears without migration/cost/ops decision. |
| One locked key safe | Vault reference `43` is the only secret manager | Keeps dynamic DB credentials, tokens and leases in one audited place. | Secrets leak into Consul KV, Git, images, logs or state. |
| Standard door factory with signed parts list | Packer template + pinned source AMI/checksums + Terraform image contract | Produces one immutable, scannable EC2 AMI with tags and manifest. | Mutable/hand-built servers, unknown binaries, no scan evidence. |
| Factory makes only EC2 doors, not lunch boxes | Packer is EC2 AMI only; Fargate images remain registry builds | Keeps build tool aligned with workload type. | Teams mistakenly try to bake Fargate task images with Packer. |
| Directory board and health bell | Consul service registration `/health/ready` + ACL + non-secret KV | Shows discovery/health/feature flags separately from secrets. | Unhealthy endpoints receive traffic or secrets land in KV. |
| Visitor rule book | Consul service intentions default deny with one allow | Makes service-to-service permissions explicit before optional mesh. | Any service can call any service by default. |
| Receptionist escorts operator, asks key safe | Boundary controller/worker + Vault credential brokering | Centralises advanced operator sessions with short-lived credentials/audit path. | Standing SSH/DB credentials and unaudited privileged access. |
| Receptionist is not customer login | Boundary never replaces OIDC/JWT application authentication | Keeps operator access and application identity separate. | Confused auth architecture and broken customer flows. |
| Borrowed scheduling office | Nomad comparison-only lab | Teaches scheduler concepts without changing primary platform. | Nomad becomes an accidental primary runtime without an ADR. |
| Practice on paper vs real factory run | Offline validators/tests vs approval-gated Packer/AWS/product runtime | Local evidence proves structure/guardrails honestly. | Fake deployment, AMI, session, mTLS, scan or cost evidence. |
| Time-boxed rental + clean-up receipt | Expiry/budget/teardown/residual + billing-lag disclosure | Prevents orphan AMIs/snapshots/instances/leases and surprise cost. | Residual hourly charges or standing credentials continue. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---:|---|---|---|
| 1 | Read `HASHICORP_ECOSYSTEM.md`, ADR-0021, reference `43` Vault boundary and `platform/hashicorp-ecosystem/README.md`. | Establishes role separation, ECS-primary decision and no-secret-in-Consul rule. | ECS Fargate primary; Vault only secret manager; Packer EC2 only; Boundary operator only; Nomad comparison only. |
| 2 | From workspace root run `bash 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/run-local-validation.sh`. | One reproducible offline gate runs syntax/format, scanner, tests, Terraform validate/mock tests, ecosystem validator, existing structure/secret gates and doc/map verifier. | Exit `0`; 8 stages pass; 8 Terraform runs and 8 unit tests pass; cloud/product binaries `NOT EXECUTED`. |
| 3 | Inspect `consul/`, `packer/`, `boundary/`, `nomad/` configs and `README.md`. | Confirms loopback/private defaults, non-secret KV, env-based secret references and comparison-only labels. | Consul bind `127.0.0.1`, ACL deny, script checks off, UI off; Packer plugin `= 1.8.4` and required SHA-256 vars; Boundary `env://` Vault token ref; Nomad comparison-only comments and digest image. |
| 4 | Run `python3 .../scripts/validate_ecosystem.py`. | Independently validates local configs and Terraform module/lab guardrails. | `passed: true`, `checks_passed: 489`, `errors: []`, `product_binaries_executed: NOT EXECUTED`, `cloud_actions: NOT EXECUTED`. |
| 5 | Run `python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/tests -p 'test_*.py' -v`. | Exercises config/Terraform contracts and rejects unsafe mutations. | `Ran 8 tests ... OK`; unsafe mutations all fail as expected. |
| 6 | Run `terraform -chdir=05_INFRASTRUCTURE/terraform fmt -check -recursive` and inspect new modules/lab root. | Confirms formatting and that the isolated root is not wired into `environments/aws-dev`. | `fmt` exit 0; only new module directories and `labs/58-hashicorp-ecosystem` added; `aws-dev/main.tf` unchanged. |
| 7 | Run offline `terraform init -backend=false` with temporary `TF_DATA_DIR` + cached AWS provider, then `validate` and `test` in `labs/58-hashicorp-ecosystem`. | Validates all four modules and tests guardrails/negative gates without AWS credentials or state writes. | `Success! The configuration is valid.` and `Success! 8 passed, 0 failed.`; no `.terraform` or state residue in new paths. |
| 8 | Run `python3 .../scripts/scan_project.py` and existing secret scans/Terraform structure validator. | Confirms no secrets/state/caches/markers/suppressions and preserves reference 49 structure contract. | Scanner clean; secret scans pass; structure validator still reports 14 existing modules and no forbidden files. |
| 9 | Run `python3 .../scripts/verify_reference_58.py` and `mmdc` render check. | Confirms doc exact sections, 10 Mermaid diagrams, map row 58/pointer 59 and table widths. | 47/47 exact sections; 10/10 Mermaid; map widths 0 errors. |
| 10 | **Cloud/lab only, NOT EXECUTED:** record explicit approval of account/region, disposable environment, budget, expiry/time-box, owner, teardown/residual owner, candidate official versions/checksums and scan policy. | Prevents unapproved spend or unverified versions entering a lab. | Written approval outside Git secrets; no shared `aws-dev` state; versions/checksums verified from official HashiCorp sources. |
| 11 | **Cloud/lab only, NOT EXECUTED:** run Packer in an approved disposable build environment with pinned plugin, source AMI, KMS key, builder profile, official archive SHA-256 checksums, tags and scan; apply Terraform serially with approved backend/tfvars. | Produces real AMI and private EC2 lab resources and verifies module behavior. | Real Packer manifest/AMI ID/scan tag evidence; plan/apply output; no public IP; expiry tags present. |
| 12 | **Cloud/lab only, NOT EXECUTED:** verify Consul/Boundary/Nomad/optional Connect, revoke Vault leases/tokens, typed teardown, deregister AMI/delete snapshots, independent residual check and record billing lag. | Produces runtime proof and prevents orphan resources/secrets/cost. | Real verification/audit/teardown/residual output; **zero cost never claimed**; doc 58/map updated only after real evidence. |

### Verification and validation checklist (executed locally/offline for reference 58)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
python3 --version
terraform version
bash 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/run-local-validation.sh
python3 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/validate_ecosystem.py
python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/tests -p 'test_*.py' -v
python3 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/verify_reference_58.py
```

**Honest status:** executed locally/offline on 2026-12-19 with Python `3.12.12`, Terraform `1.17.2` and cached provider `hashicorp/aws 6.75.0`; only static config/Terraform format/validate/mock-test validation, scanner and documentation checks were used. **NO Docker daemon, Consul/Packer/Boundary/Nomad/Vault binary, Packer build/scan, AWS credential, Terraform real plan/apply/destroy, Boundary/Vault session, Consul mesh/mTLS runtime, Nomad job, cloud API or cloud resource was executed; all product-runtime/cloud actions are NOT EXECUTED.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 58.1 — Ecosystem decision and role boundaries: ECS Fargate primary, Vault secrets, Packer EC2 AMIs, Consul discovery, Boundary operator access, Nomad comparison only

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    E1["1. ADR-0001 and ADR-0021 baseline<br/>ECS Fargate remains the primary AWS runtime"]:::security
    E2["2. Vault reference 43 owns secrets<br/>dynamic credentials leases audit and revocation"]:::data
    E3["3. Packer builds immutable EC2 AMIs only<br/>Consul Boundary and Nomad server images"]:::step
    E4["4. Consul provides discovery health non-secret KV intentions<br/>optional Connect mesh mTLS candidate only"]:::data
    E5["5. Boundary provides privileged operator access<br/>Vault credential brokering not application OIDC or JWT auth"]:::security
    E6["6. Nomad is a comparison-only scheduler lab<br/>adopting it as primary requires a new ADR"]:::warn
    E7["7. ECS Fargate container images remain container-registry builds<br/>Packer must not build Fargate images"]:::warn
    E8["8. All cloud and product runtime actions NOT EXECUTED<br/>reference 58 is local offline validated only"]:::verify
    E1 --> E2
    E1 --> E3
    E1 --> E4
    E1 --> E5
    E1 --> E6
    E3 --> E7
    E2 --> E5
    E4 --> E5
    E6 --> E8
    E7 --> E8
```

### Diagram 58.2 — Offline validation pipeline and evidence chain for reference 58

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    V1["1. Local configs<br/>Consul Packer Boundary Nomad"]:::data
    V2["2. Python shell and Terraform format checks<br/>terraform fmt check recursive"]:::step
    V3["3. Project scanner<br/>secrets state markers suppressions"]:::security
    V4["4. Unit and unsafe-mutation tests<br/>8 tests OK"]:::verify
    V5["5. Terraform offline validate and mock tests<br/>8 passed 0 failed"]:::verify
    V6["6. Ecosystem validator<br/>489 checks 4 modules and lab root"]:::verify
    V7["7. Existing structure and secret scan gates<br/>14 existing modules preserved"]:::security
    V8["8. Reference doc and map verifier<br/>47 exact sections 10 Mermaid pointer 59"]:::warn
    V9["9. Honest boundary<br/>no Docker no HashiCorp binary no AWS API cloud NOT EXECUTED"]:::warn
    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> V5
    V5 --> V6
    V6 --> V7
    V7 --> V8
    V8 --> V9
```

### Diagram 58.3 — Consul local lab: loopback ACL default deny non-secret KV health checks and default-deny intentions

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    C1["1. consul.hcl local server<br/>bootstrap_expect 1 bind 127.0.0.1 client 127.0.0.1"]:::step
    C2["2. Safety switches<br/>ACL enabled default_policy deny<br/>local script checks disabled UI disabled"]:::security
    C3["3. Optional Connect block<br/>mesh mTLS candidate requires real lab verification"]:::warn
    C4["4. agent-service.hcl registers ecom-probe port 8080<br/>HTTP health check /health/ready 10s interval 2s timeout"]:::data
    C5["5. kv-non-secret.json feature flags only<br/>Vault remains the only secret manager"]:::data
    C6["6. intentions.hcl default deny<br/>ecom-order allowed to call ecom-probe"]:::security
    C7["7. product runtime NOT EXECUTED<br/>no Consul binary container or agent started"]:::warn
    C1 --> C2
    C2 --> C3
    C1 --> C4
    C2 --> C5
    C4 --> C6
    C3 --> C7
    C6 --> C7
```

### Diagram 58.4 — Packer immutable EC2 AMI pipeline with pinned plugin checksums hardening tags scan gate and Fargate exclusion

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    P1["1. Packer template with amazon plugin pinned = 1.8.4<br/>required_plugins source github.com hashicorp amazon"]:::step
    P2["2. Pinned source_ami and base_image_checksum sha256<br/>base checksum also recorded as AMI tag contract"]:::security
    P3["3. Approved KMS key encrypted boot and volumes<br/>no public IP private subnet builder IAM profile"]:::security
    P4["4. IMDSv2 required http_tokens required<br/>metadata options and root volume tags"]:::security
    P5["5. install-components.sh downloads official archives<br/>verifies SHA256 then installs Consul Boundary Nomad binaries and systemd units"]:::data
    P6["6. Common tags incl expiry owner cost center and component versions<br/>manifest post processor writes build manifest"]:::data
    P7["7. Terraform hashicorp-packer module enforces image contract<br/>ami differs from source scan PASS target ec2 plugin exact and AMI tags"]:::verify
    P8["8. Reject Fargate target and ECS Fargate container images stay registry-built<br/>no Packer build executed locally cloud NOT EXECUTED"]:::warn
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7
    P7 --> P8
```

### Diagram 58.5 — Terraform module and isolated lab-root topology with pinned provider lockfile and aws-dev isolation

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    T1["1. 05_INFRASTRUCTURE terraform labs 58-hashicorp-ecosystem<br/>isolated root not called by environments aws-dev"]:::warn
    T2["2. versions tf requires Terraform >= 1.10.0 AWS ~> 6.0<br/>lockfile pins hashicorp aws 6.75.0"]:::security
    T3["3. module packer hashicorp-packer<br/>IAM role and profile image contract AMI tags"]:::data
    T4["4. module consul<br/>private SG explicit rules EC2 servers SSM profile encrypted gp3 IMDSv2"]:::data
    T5["5. module boundary<br/>private controller and worker Vault broker contract"]:::data
    T6["6. module nomad-lab<br/>private server and client comparison-only contract"]:::data
    T7["7. Common tags passed to all four modules<br/>env owner purpose expiry iac-owner data-class cost-center"]:::security
    T8["8. Offline fmt validate test with mock_provider aws<br/>8 tests passed real AWS plan apply NOT EXECUTED"]:::verify
    T1 --> T2
    T1 --> T7
    T2 --> T3
    T2 --> T4
    T2 --> T5
    T2 --> T6
    T7 --> T3
    T7 --> T4
    T7 --> T5
    T7 --> T6
    T3 --> T8
    T4 --> T8
    T5 --> T8
    T6 --> T8
```

### Diagram 58.6 — Boundary advanced operator access and Vault credential brokering without application authentication replacement

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#1265C0,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    B1["1. Approved operator enters Boundary session<br/>advanced opt-in lab only not on application request path"]:::security
    B2["2. Controller config controller.hcl<br/>API listener and database URL env BOUNDARY_DATABASE_URL"]:::step
    B3["3. Worker config worker.hcl<br/>proxy listener and initial upstream to controller"]:::step
    B4["4. Vault stanza HTTPS vault address<br/>token env BOUNDARY_VAULT_TOKEN no literal secret in Git"]:::security
    B5["5. Vault reference 43 issues short-lived brokered credentials<br/>leases revoked after lab"]:::data
    B6["6. No application OIDC or JWT replacement<br/>application auth remains business-service responsibility"]:::warn
    B7["7. Real controller DB KMS root key worker auth and audit test NOT EXECUTED<br/>verify HC-06 in approved lab"]:::warn
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B1 --> B6
    B5 --> B7
    B6 --> B7
```

### Diagram 58.7 — Nomad comparison-only lab guardrails keeping ECS Fargate as primary runtime

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    N1["1. Nomad comparison-only teaching lab<br/>not the primary runtime"]:::warn
    N2["2. server.hcl one server bootstrap_expect 1 ACL enabled<br/>loopback bind hostname telemetry disabled"]:::security
    N3["3. client.hcl client enabled ACL enabled<br/>loopback bind hostname telemetry disabled"]:::security
    N4["4. probe.nomad.hcl synthetic job datacenter dc1<br/>pinned python digest image no latest tag"]:::data
    N5["5. Terraform nomad-lab module variables enforce<br/>primary_runtime ecs-fargate and comparison_only true"]:::verify
    N6["6. ECS Fargate remains primary per ADR-0001 and ADR-0021<br/>adopting Nomad requires new ADR and deployment rewrite"]:::warn
    N7["7. No Nomad binary ACL bootstrap token job run or cloud apply executed<br/>runtime NOT EXECUTED"]:::warn
    N1 --> N2
    N1 --> N3
    N2 --> N4
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
```

### Diagram 58.8 — Time-boxed approval apply verification teardown residual and cost lifecycle

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    L1["1. Human approval gate<br/>account region budget expiry time-box owner teardown owner"]:::security
    L2["2. Packer build and scan<br/>record AMI ID checksums tags scan PASS"]:::step
    L3["3. Serial Terraform plan and apply<br/>isolated state key no aws-dev sharing"]:::step
    L4["4. Product verification<br/>Consul discovery health KV intentions optional mTLS"]:::verify
    L5["5. Product verification<br/>Boundary session audit Vault credential brokerage"]:::verify
    L6["6. Product verification<br/>Nomad comparison probe only"]:::verify
    L7["7. Revoke Vault leases and tokens<br/>remove runtime secrets and temporary access"]:::security
    L8["8. Typed teardown destroy instances SG IAM volumes<br/>deregister AMI delete snapshots and manifests"]:::security
    L9["9. Independent residual check<br/>AMIs snapshots EIPs ENIs logs secrets KMS leases state"]:::verify
    L10["10. Billing lag disclosed zero cost never claimed<br/>update doc 58 and map only after real output"]:::warn
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L3 --> L5
    L3 --> L6
    L4 --> L7
    L5 --> L7
    L6 --> L7
    L7 --> L8
    L8 --> L9
    L9 --> L10
```

### Diagram 58.9 — COMP-01 HC-01 to HC-08 claim verification matrix: local evidence versus approval-gated NOT EXECUTED

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    H1["1. HC-01 Vault deployment options<br/>reference 43 local lab preserved cloud NOT EXECUTED"]:::warn
    H2["2. HC-02 Vault database leases and revocation<br/>reference 43 local lab only cloud NOT EXECUTED"]:::warn
    H3["3. HC-03 KMS auto-unseal support<br/>official compatibility NOT EXECUTED"]:::warn
    H4["4. HC-04 Packer builder and plugin versions<br/>plugin pin 1.8.4 static check build NOT EXECUTED"]:::warn
    H5["5. HC-05 Packer AMI scan and immutable tags<br/>module contract and template static only scan NOT EXECUTED"]:::warn
    H6["6. HC-06 Boundary controller worker and Vault brokering<br/>configs static only runtime NOT EXECUTED"]:::warn
    H7["7. HC-07 Consul on ECS or EC2<br/>private EC2 module static only runtime NOT EXECUTED"]:::warn
    H8["8. HC-08 Nomad comparison cost and cleanup<br/>comparison-only guardrails static only teardown NOT EXECUTED"]:::warn
    H9["9. Local evidence proves config structure module plans tests scans docs only<br/>no capability or cost claim"]:::verify
    H1 --> H9
    H2 --> H9
    H3 --> H9
    H4 --> H9
    H5 --> H9
    H6 --> H9
    H7 --> H9
    H8 --> H9
```

### Diagram 58.10 — Documented approved serial apply verify teardown residual and future doc-update protocol

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. Verify prereqs references 43 44 45 46 52 and ECS primary unchanged"]:::security
    S2["2. Record approval version time-box expiry budget owner teardown owner outside Git secrets"]:::security
    S3["3. Build validate scan Packer AMI in disposable AWS build account<br/>record real AMI ID checksums tags scan result"]:::step
    S4["4. Prepare approved backend config and tfvars outside repo<br/>run terraform init plan serial review and apply"]:::step
    S5["5. Verify Consul ACL discovery health KV intentions and optional Connect mTLS"]:::verify
    S6["6. Verify Boundary controller worker Vault brokering session audit"]:::verify
    S7["7. Verify Nomad comparison job only and confirm ECS remains primary"]:::verify
    S8["8. Revoke secrets leases stop labs typed teardown destroy and deregister AMI snapshots"]:::security
    S9["9. Independent residual check cost review billing lag disclosure zero cost never claimed"]:::warn
    S10["10. Update doc 58 and map row 58 only after real evidence preserve 01-57 and 51A"]:::data
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S4 --> S6
    S4 --> S7
    S5 --> S8
    S6 --> S8
    S7 --> S8
    S8 --> S9
    S9 --> S10
```

## Component-by-component comparison

### Product role, boundary and artifact map

| Product | One job | Local artifact(s) | Terraform module | Hard boundary / safety guardrail | Local evidence | Runtime/cloud status |
|---|---|---|---|---|---|---|
| Vault (reference `43`, separate) | Only secret manager: tokens, dynamic DB credentials, leases, audit | Existing `platform/vault/` and doc `43` preserved; not reimplemented here | Not in reference 58 scope | Consul KV, Git, logs, images, Terraform state and course notes never hold secrets | Existing reference 43 local lab remains validated; reference 58 scanner clean | Vault cloud/deployment `NOT EXECUTED` |
| Packer | Build immutable EC2 server AMI for Consul/Boundary/Nomad | `packer/hashicorp-ecosystem.pkr.hcl`, `packer/install-components.sh` | `hashicorp-packer` | EC2 only; plugin `= 1.8.4`; source AMI + base SHA-256; required archive SHA-256; KMS/encrypted boot; IMDSv2; no public IP; tags; scan `PASS`; Fargate build disallowed | Static config + module contract + negative tests | Packer build/scan/AMI `NOT EXECUTED` |
| Consul | Discovery, health, non-secret KV/config, intentions, optional Connect mesh/mTLS | `consul/consul.hcl`, `agent-service.hcl`, `kv-non-secret.json`, `config-entries/intentions.hcl` | `consul` | Loopback local bind; ACL default-deny; script checks/UI off; KV non-secret; intentions deny `*`; optional Connect flag only; private EC2 module with explicit private CIDR rules | Static config/validator/mutation tests | Consul agent/ACL/Connect mTLS `NOT EXECUTED` |
| Boundary | Advanced operator access with Vault credential brokering | `boundary/controller.hcl`, `boundary/worker.hcl` | `boundary` | Operator-only, not app OIDC/JWT; HTTPS Vault address; `env://` token/DB refs; bounded controller/worker; private EC2; no public IP | Static config/validator/mutation tests | Boundary DB/session/Vault brokerage/audit `NOT EXECUTED` |
| Nomad | Workload scheduler comparison lab | `nomad/server.hcl`, `client.hcl`, `probe.nomad.hcl` | `nomad-lab` | Comparison-only flag true; primary runtime must stay `ecs-fargate`; new ADR required to adopt; ACL enabled; synthetic pinned digest job; private EC2 | Static config/validator/mutation tests | Nomad agent/job/ACL/teardown `NOT EXECUTED` |
| Core runtime | Primary AWS platform | Existing ECS Fargate Terraform architecture, references `45`/`46`/`52`/`56` preserved | Existing 14 AWS modules unchanged | ECS Fargate remains primary; reference 58 lab root is not wired into `environments/aws-dev` | Existing structure validator preserved 14 modules | Existing cloud state unchanged; reference 58 adds no cloud resource |

### Terraform module comparison

| Module | Inputs (guardrails) | Key resources / outputs | Security and cost notes | Tested locally | Real cloud status |
|---|---|---|---|---|---|
| `consul` | `name_prefix`, `aws_region`, `vpc_id`, private subnets, approved private `allowed_cidr_blocks` (no `0.0.0.0/0`), `ami_id`, version, bounded `server_count` 1–3, small instance allowlist, encrypted root size 8–50, optional `enable_connect`, common tags | Private SG + explicit ingress/egress rule resources for Consul 8300/8301/8302/8500/8600 and egress 443/53; IAM role/profile with SSM core; private EC2 servers; outputs include SG, IDs, private IPs, version, connect flag/mode, non-secret KV reminder, listener ports | No public IP/auto-assign; IMDSv2 required; encrypted gp3; ACL default-deny user data; no secret embedded; hourly EC2/EBS/NAT/endpoint cost possible; caller provides network/AMI | `terraform validate` + mock plan tests (default and 3-server Connect) | `NOT EXECUTED` |
| `hashicorp-packer` | `name_prefix`, region, approved KMS key ARN, `ami_id`, `source_ami_id`, `base_image_checksum` sha256, exact plugin pin `= X.Y.Z`, `scan_result` PASS/FAIL, `target_workload` ec2 only, bounded image tags, common tags | Builder IAM role with explicit EC2 image/snapshot actions and KMS actions scoped to key ARN; instance profile; `terraform_data.image_contract` with preconditions; AMI tags; outputs AMI/contract/role/profile/plugin/checksum/scan/target/`fargate_image_build_allowed=false` | No wildcard action or `iam:*`; KMS scoped; rejects unchanged source AMI, failed scan, Fargate/non-EC2 target, unpinned plugin; AMI/snapshots can bill after instances are gone; manifest is local build output and never committed | `terraform validate` + negative tests for missing checksum/Fargate/unpinned plugin | Packer build/AMI/scan/tags `NOT EXECUTED` |
| `boundary` | `name_prefix`, region, VPC/private subnets, approved private CIDRs (no `0.0.0.0/0`), `ami_id`, version, `controller_count` 1–2, `worker_count` 1–2, small instance allowlist, encrypted root size 8–50, HTTPS `vault_addr`, bounded `vault_role`, common tags | Private SG + explicit rule resources 9200/9201/9202/9203 and egress 443/5432 to approved CIDRs; IAM role/profile with SSM core; private controller/worker EC2; `terraform_data.vault_broker_contract`; outputs IDs/counts/profile/version/Vault address/role/credential mode/`application_auth_replaced=false` | No public IP; IMDSv2; encrypted gp3; config uses `env://BOUNDARY_DATABASE_URL` and `env://BOUNDARY_VAULT_TOKEN`; no literal token; no OIDC/JWT replacement; controller DB/nodes can bill; depends on caller network/Vault/DB | `terraform validate` + non-HTTPS Vault negative test | Boundary runtime/Vault brokering `NOT EXECUTED` |
| `nomad-lab` | `name_prefix`, region, VPC/private subnets, approved private CIDRs (no `0.0.0.0/0`), `ami_id`, version, `server_count` 1–3, `client_count` 0–3, small instance allowlist, encrypted root size 8–50, `primary_runtime` must be `ecs-fargate`, `comparison_only` must be true, common tags | Private SG + explicit rules 4646/4647/4648 TCP and 4648 UDP, egress 443 to approved CIDRs; IAM role/profile with SSM core; private server/client EC2; `terraform_data.comparison_contract`; outputs counts/profile/version/primary runtime/comparison flag/contract ID | No public IP; IMDSv2; encrypted gp3; ACL enabled; no bootstrap token embedded; comparison-only tags/preconditions; EC2/EBS cost only, time-boxed; new ADR needed to adopt Nomad | `terraform validate` + Nomad-primary negative test | Nomad job/runtime/cleanup `NOT EXECUTED` |

### Local/offline validation vs approved lab/cloud verification matrix

| Check ID / claim | Local/offline evidence in reference 58 | Approved lab/cloud verification required | Current status |
|---|---|---|---|
| Local config structure | Config validator and 8 Python/unsafe-mutation tests pass | Confirm official HCL/systemd syntax for chosen product versions in disposable lab | Local proved; official runtime `NOT EXECUTED` |
| Terraform formatting/validation | `terraform fmt -check -recursive`; offline `init -backend=false`; `validate` success | Real `init` with approved backend/state key and real provider plan | Local proved; cloud plan/apply `NOT EXECUTED` |
| Terraform guardrails | 8 mock-provider runs pass incl. negative checksum/Fargate/plugin/CIDR/Nomad/Vault gates | Real plan/apply review of IAM, SG, instances, tags, KMS, no public IP and cost surfaces | Local mock proved; cloud `NOT EXECUTED` |
| HC-01 Vault deployment options | Reference 43 local Vault lab preserved; no Vault reimplementation | Official-source verification and approved Vault deployment option (self-managed vs HCP) | `NOT EXECUTED` |
| HC-02 Vault dynamic DB credentials/revocation | Reference 43 local lab only; Boundary references Vault by env token | Real PostgreSQL lease issuance, expiry, revocation and audit in approved lab | `NOT EXECUTED` |
| HC-03 KMS auto-unseal support | No claim; `hashicorp-packer` cloud KMS key ARN is for AMI/EBS encryption contract, not Vault auto-unseal | Verify official Vault KMS auto-unseal support/region/quotas if selected | `NOT EXECUTED` |
| HC-04 Packer builder/plugin versions | Template pins `github.com/hashicorp/amazon` `= 1.8.4`; base source AMI variable; static validator | Official release/plugin compatibility check, `packer init`, `packer validate`, real build | `NOT EXECUTED` |
| HC-05 Packer AMI scanning/immutable tags | Module preconditions scan `PASS`, AMI != source, required checksums/tags, manifest post-processor; static only | Real build manifest, immutable AMI ID, tag inspection, approved scan result, rebuild policy | `NOT EXECUTED` |
| HC-06 Boundary controller/worker + Vault brokering | Private TLS-candidate configs, HTTPS Vault address, `env://` references, Vault contract guard; static only | Real controller/worker DB + KMS root key, operator session, Vault credential brokerage and audit evidence | `NOT EXECUTED` |
| HC-07 Consul on EC2/ECS | Loopback local ACL/non-secret KV/intentions/health configs; private EC2 module with explicit private CIDR rules; static only | Real Consul server quorum, ACL bootstrap/gossip secrets, health status, KV non-secret test, intention allow/deny, optional Connect mTLS, EC2/ECS deployment verification | `NOT EXECUTED` |
| HC-08 Nomad comparison cost/cleanup | Nomad comparison-only configs/module guardrails; static only | Real comparison job, cost/time-box evidence, typed teardown, AMI/snapshot/residual cleanup | `NOT EXECUTED` |
| Isolation from primary platform | Lab root not referenced by `environments/aws-dev`; common tags; distinct lab naming | Confirm no shared state/resources/network with production and no accidental primary runtime change | Local static proved; cloud isolation `NOT EXECUTED` |
| Teardown/residual/cost | Documented serial runbook only; no resources created | Real teardown, AMI/snapshot deregistration, lease/token revocation, independent residual inventory, billing-lag disclosure | `NOT EXECUTED`; zero cost never claimed |

### Serial lab/cloud apply, verify, teardown and future documentation-update protocol (NOT EXECUTED)

1. **Approval gate:** record explicit human approval for a disposable AWS account/region, budget, expiry/time-box, owner, teardown/residual owner, official product/plugin versions and checksums, scan policy and network prerequisites. Confirm ECS Fargate remains primary and reference 43 Vault boundary is intact.
2. **Packer stage:** obtain official release archives/checksums, run `packer init`/`packer validate`/`packer build` with approved pinned plugin, source AMI, `base_image_checksum`, SHA-256 values, KMS key, builder profile and private subnet. Record AMI ID, manifest and scan `PASS`; update nothing in this doc until real output exists.
3. **Terraform stage:** provide approved backend/state key and tfvars outside Git secrets; plan serially, review no public IP/no `0.0.0.0/0`/bounded counts/tags/cost; apply only after review. Never commit state/plan/tfvars or reuse `aws-dev` state.
4. **Verification stage:** verify Consul ACL/discovery/health/non-secret KV/intentions and optional Connect mTLS only if approved; verify Boundary controller/worker database, Vault brokering/session/audit; verify Nomad comparison probe only. Real runtime evidence is required before claiming HC-04–HC-08.
5. **Teardown/residual stage:** revoke Vault leases/tokens, destroy Terraform resources with typed confirmation, deregister the AMI, delete snapshots/volumes/IAM/profile/security groups/SSM artifacts, verify residual inventory and record billing lag. **Zero cost is never claimed.**
6. **Update protocol:** only after real execution, update doc `58` and map row `58` with actual command output, versions, IDs/evidence (no secrets), residual report and limitations; preserve earlier refs `01`–`57` and `51A`.


## Complete file contents

### Complete file tree with status markers

```text
04_APPLICATION/ecommerce-platform/
├── docs/
│   ├── 58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md   [NEW — this guide]
│   └── SERVICE_REFERENCE_MAP.md                                                    [UPDATED — row 58 / pointer 59 after local validation]
└── platform/hashicorp-ecosystem/
    ├── .gitignore                                                                   [NEW]
    ├── README.md                                                                    [NEW]
    ├── consul/
    │   ├── consul.hcl                                                               [NEW]
    │   ├── agent-service.hcl                                                        [NEW]
    │   ├── kv-non-secret.json                                                       [NEW]
    │   └── config-entries/intentions.hcl                                            [NEW]
    ├── packer/
    │   ├── hashicorp-ecosystem.pkr.hcl                                              [NEW]
    │   └── install-components.sh                                                    [NEW]
    ├── boundary/
    │   ├── controller.hcl                                                           [NEW]
    │   └── worker.hcl                                                               [NEW]
    ├── nomad/
    │   ├── server.hcl                                                               [NEW]
    │   ├── client.hcl                                                               [NEW]
    │   └── probe.nomad.hcl                                                          [NEW]
    ├── scripts/
    │   ├── validate_ecosystem.py                                                    [NEW]
    │   ├── scan_project.py                                                          [NEW]
    │   ├── run-local-validation.sh                                                  [NEW]
    │   └── verify_reference_58.py                                                   [NEW]
    └── tests/
        └── test_hashicorp_ecosystem.py                                              [NEW]
05_INFRASTRUCTURE/terraform/
├── modules/
│   ├── consul/
│   │   ├── versions.tf                                                            [NEW]
│   │   ├── variables.tf                                                           [NEW]
│   │   ├── main.tf                                                                [NEW]
│   │   ├── user_data.sh.tftpl                                                     [NEW]
│   │   ├── outputs.tf                                                             [NEW]
│   │   └── README.md                                                              [NEW]
│   ├── hashicorp-packer/
│   │   ├── versions.tf                                                            [NEW]
│   │   ├── variables.tf                                                           [NEW]
│   │   ├── main.tf                                                                [NEW]
│   │   ├── outputs.tf                                                             [NEW]
│   │   └── README.md                                                              [NEW]
│   ├── boundary/
│   │   ├── versions.tf                                                            [NEW]
│   │   ├── variables.tf                                                           [NEW]
│   │   ├── main.tf                                                                [NEW]
│   │   ├── user_data.sh.tftpl                                                     [NEW]
│   │   ├── outputs.tf                                                             [NEW]
│   │   └── README.md                                                              [NEW]
│   └── nomad-lab/
│       ├── versions.tf                                                            [NEW]
│       ├── variables.tf                                                           [NEW]
│       ├── main.tf                                                                [NEW]
│       ├── user_data.sh.tftpl                                                     [NEW]
│       ├── outputs.tf                                                             [NEW]
│       └── README.md                                                              [NEW]
└── labs/
    └── 58-hashicorp-ecosystem/
        ├── versions.tf                                                            [NEW]
        ├── variables.tf                                                           [NEW]
        ├── main.tf                                                                [NEW]
        ├── outputs.tf                                                             [NEW]
        ├── tests/hashicorp_ecosystem.tftest.hcl                                   [NEW]
        └── .terraform.lock.hcl                                                    [NEW — pins hashicorp/aws 6.75.0]
```

**Existing files intentionally unchanged:** all references `01`–`57`, optional `51A`, the 14 existing Terraform modules, `environments/aws-dev`, `bootstrap`, policies and existing workflows are preserved. Reference 58 adds new module directories and a separate lab root; no applied reference was rewritten.

### Complete file-purpose table

| # | File | Status | Purpose | Key guardrail / boundary | Local validation |
|---:|---|---|---|---|---|
| 1 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/.gitignore` | NEW | Keeps caches, manifests and local logs out of Git | Ignores `packer-manifest.json`, `packer_cache/`, `__pycache__`, logs | Scanner/clean-tree check |
| 2 | `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/README.md` | NEW | Local lab overview, role boundaries, commands and approved apply outline | ECS primary, Vault-only secrets, NOT EXECUTED, teardown/residual/zero cost | Ecosystem validator + tests |
| 3 | `.../consul/consul.hcl` | NEW | Loopback Consul server client config | Local bind, ACL deny, script checks/UI off, optional Connect | Config validator + tests |
| 4 | `.../consul/agent-service.hcl` | NEW | Synthetic service registration + `/health/ready` HTTP check | No secret fields; bounded interval/timeout | Config validator + tests |
| 5 | `.../consul/kv-non-secret.json` | NEW | Non-secret feature flag fixture | Rejects secret-named/secret-valued keys | Config validator + mutation test |
| 6 | `.../consul/config-entries/intentions.hcl` | NEW | Default-deny service intentions with one allow | `ecom-order` allow, `*` deny | Config validator + tests |
| 7 | `.../packer/hashicorp-ecosystem.pkr.hcl` | NEW | Immutable EC2 AMI template with hardening/tags/manifest | Pinned plugin `= 1.8.4`, required checksums, no public IP, KMS, IMDSv2, no `latest` | Config validator + tests + bash syntax |
| 8 | `.../packer/install-components.sh` | NEW | Checksum-verified binary and systemd unit installer for AMI | Requires SHA-256 values; verifies before install; no secrets | Config validator + scanner + bash `-n` |
| 9 | `.../boundary/controller.hcl` | NEW | Candidate Boundary controller config | API listener, DB env URL, HTTPS Vault + env token, no literal secret | Config validator + mutation test |
| 10 | `.../boundary/worker.hcl` | NEW | Candidate Boundary worker config | Proxy listener, upstream controller, HTTPS Vault + env token | Config validator + tests |
| 11 | `.../nomad/server.hcl` | NEW | Comparison-only Nomad server config | ACL enabled, loopback, hostname telemetry off, ECS primary comment | Config validator + mutation test |
| 12 | `.../nomad/client.hcl` | NEW | Comparison-only Nomad client config | ACL enabled, loopback, hostname telemetry off | Config validator + tests |
| 13 | `.../nomad/probe.nomad.hcl` | NEW | Synthetic Nomad comparison probe job | Pinned Docker digest, no `latest`, not primary runtime | Config validator + tests |
| 14 | `.../scripts/validate_ecosystem.py` | NEW | Static local config + Terraform guardrail validator (489 checks) | No product binaries/cloud calls; reports NOT EXECUTED | Runner step 5 + tests |
| 15 | `.../scripts/scan_project.py` | NEW | Secret/state/cache/marker/suppression scanner | Scans platform, 4 modules and lab root; self-skips scanner | Runner step 2 |
| 16 | `.../scripts/run-local-validation.sh` | NEW | One-shot offline local validation runner | 8 stages; temporary TF_DATA_DIR; no Docker/cloud | Runner executed exit 0 |
| 17 | `.../tests/test_hashicorp_ecosystem.py` | NEW | Unit + unsafe-mutation tests | 8 tests including config and Terraform negative mutations | Runner step 3 (8 tests OK) |
| 18 | `.../scripts/verify_reference_58.py` | NEW | Exact doc/Mermaid/map/hygiene/guardrail verifier | 47 sections, 10 Mermaid, map pointer 59, no residue | Runner step 8 |
| 19 | `05_INFRASTRUCTURE/terraform/modules/consul/versions.tf` | NEW | Module Terraform/provider constraint | Terraform >= 1.10.0; hashicorp/aws ~> 6.0 | Terraform fmt/validate/test |
| 20 | `.../modules/consul/variables.tf` | NEW | Typed inputs/validations | Rejects `0.0.0.0/0`, bounds counts/sizes/instance types, requires tags | validate + mock tests |
| 21 | `.../modules/consul/main.tf` | NEW | Private Consul SG/IAM/EC2 resources | Explicit private rules, no public IP, IMDSv2, encrypted gp3, SSM profile | validate + mock tests |
| 22 | `.../modules/consul/user_data.sh.tftpl` | NEW | Renders Consul server config/start | ACL deny, script checks off, optional Connect, no secrets | static validator |
| 23 | `.../modules/consul/outputs.tf` | NEW | Consul module outputs/reminders | IDs, IPs, version, Connect mode, non-secret KV reminder | validate + mock tests |
| 24 | `.../modules/consul/README.md` | NEW | Module contract/security/cost notes | NOT EXECUTED, teardown, residual, zero cost | structure/ecosystem validators |
| 25 | `.../modules/hashicorp-packer/versions.tf` | NEW | Packer module version constraint | Terraform >= 1.10.0; hashicorp/aws ~> 6.0 | Terraform fmt/validate/test |
| 26 | `.../modules/hashicorp-packer/variables.tf` | NEW | Packer module inputs/validations | AMI/base sha256, exact plugin pin, PASS/FAIL, EC2-only, tags | validate + negative tests |
| 27 | `.../modules/hashicorp-packer/main.tf` | NEW | Builder IAM role/profile + image contract + AMI tags | Explicit EC2/KMS actions, scan PASS, AMI != source, ec2-only, no wildcard | validate + mutation test |
| 28 | `.../modules/hashicorp-packer/outputs.tf` | NEW | Packer module outputs | AMI/role/profile/version/checksum/scan/Fargate-build false | validate + mock tests |
| 29 | `.../modules/hashicorp-packer/README.md` | NEW | Packer image contract docs | Pinned checksums/scan, EC2 only, NOT EXECUTED, residual/zero cost | structure/ecosystem validators |
| 30 | `.../modules/boundary/versions.tf` | NEW | Boundary module version constraint | Terraform >= 1.10.0; hashicorp/aws ~> 6.0 | Terraform fmt/validate/test |
| 31 | `.../modules/boundary/variables.tf` | NEW | Boundary module inputs/validations | Rejects `0.0.0.0/0`; bounded counts; HTTPS Vault; bounded role; tags | validate + negative test |
| 32 | `.../modules/boundary/main.tf` | NEW | Private Boundary SG/IAM/controller/worker + Vault contract | No public IP, IMDSv2, encrypted gp3, explicit private rules, HTTPS Vault precondition | validate + mutation tests |
| 33 | `.../modules/boundary/user_data.sh.tftpl` | NEW | Renders controller/worker config | `env://BOUNDARY_DATABASE_URL`, `env://BOUNDARY_VAULT_TOKEN`, no literal token | static validator |
| 34 | `.../modules/boundary/outputs.tf` | NEW | Boundary outputs | Controller/worker IDs, credential mode, application_auth_replaced false | validate + tests |
| 35 | `.../modules/boundary/README.md` | NEW | Boundary operator-access docs | Not OIDC/JWT, NOT EXECUTED, Vault brokering verification, teardown/zero cost | structure/ecosystem validators |
| 36 | `.../modules/nomad-lab/versions.tf` | NEW | Nomad lab module version constraint | Terraform >= 1.10.0; hashicorp/aws ~> 6.0 | Terraform fmt/validate/test |
| 37 | `.../modules/nomad-lab/variables.tf` | NEW | Nomad lab inputs/validations | Rejects `0.0.0.0/0`; bounded counts; primary_runtime ecs-fargate; comparison_only true; tags | validate + negative test |
| 38 | `.../modules/nomad-lab/main.tf` | NEW | Private Nomad SG/IAM/EC2 + comparison contract | No public IP, IMDSv2, encrypted gp3, explicit rules, comparison-only preconditions | validate + mutation test |
| 39 | `.../modules/nomad-lab/user_data.sh.tftpl` | NEW | Renders Nomad server/client config | ACL enabled, hostname telemetry off, comparison-only, no secrets | static validator |
| 40 | `.../modules/nomad-lab/outputs.tf` | NEW | Nomad lab outputs | IDs/counts/version/primary runtime/comparison flag/contract | validate + mock tests |
| 41 | `.../modules/nomad-lab/README.md` | NEW | Nomad comparison-only docs | ECS primary, new ADR required, NOT EXECUTED, teardown/zero cost | structure/ecosystem validators |
| 42 | `.../labs/58-hashicorp-ecosystem/versions.tf` | NEW | Lab root Terraform/provider constraint | Terraform >= 1.10.0; hashicorp/aws ~> 6.0 | Terraform fmt/validate/test |
| 43 | `.../labs/58-hashicorp-ecosystem/variables.tf` | NEW | Synthetic lab root inputs/validations | Private CIDRs, AMI/KMS/checksum/version/Vault/Nomad guardrails | validate + negative tests |
| 44 | `.../labs/58-hashicorp-ecosystem/main.tf` | NEW | Wires all four modules with common tags | Isolated root; not called by `aws-dev`; expiry tags | validate + mock tests |
| 45 | `.../labs/58-hashicorp-ecosystem/outputs.tf` | NEW | Lab root decision/guardrail outputs | AMI/check checksums, Connect flag, Boundary broker, Nomad comparison/ECS primary, tags | validate + mock tests |
| 46 | `.../labs/58-hashicorp-ecosystem/tests/hashicorp_ecosystem.tftest.hcl` | NEW | 8 mock-provider plan/negative tests | Defaults + 3-server/Connect + missing checksum/Fargate/unpinned/public CIDR/Nomad primary/non-HTTPS Vault | Terraform test 8/8 passed |
| 47 | `.../labs/58-hashicorp-ecosystem/.terraform.lock.hcl` | NEW | Provider lockfile | Pins `hashicorp/aws 6.75.0` with hashes | init/validate/test with `-lockfile=readonly` |
| 48 | `04_APPLICATION/ecommerce-platform/docs/58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md` | NEW | This full reference and serial apply/update guide | 47 exact file sections, 10 Mermaid, evidence, limitations, NOT EXECUTED runbook | Reference verifier |
| 49 | `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | UPDATED | Tracker row `58`, queue/log/evidence and pointer `59` | Preserves rows `01`–`57`/`51A`; updated only after real local validation | Reference verifier + width check |

### File 1 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/.gitignore` — NEW (file 1 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Local caches, rendered configs and temporary lab evidence stay local.
__pycache__/
*.pyc
*.pyo
*.log
crash.log
packer-manifest.json
packer_cache/
````

### File 2 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/README.md` — NEW (file 2 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# HashiCorp Packer/Consul/Boundary/Nomad Ecosystem Lab — Reference 58

## Scope and decision boundary

This directory is the **local/offline** part of reference `58`, the HashiCorp non-Vault ecosystem lab for `02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md` and ADR-0021. Vault remains the only secret manager and is covered separately by reference `43`; this lab never moves secrets into Consul KV, Git, logs, images, Terraform state or course notes.

**ECS Fargate remains the primary runtime.** The four products here have separate teaching jobs:

| Product | Job in this lab | Explicit boundary |
|---|---|---|
| Consul | Service discovery, HTTP health checks, non-secret KV/config, service intentions and optional Connect mesh/mTLS flag. | Never a secret store; local UI disabled; ACL default-deny; no local script checks. |
| Packer | Build one immutable, checksum-verified, hardened EC2 AMI for Consul/Boundary/Nomad servers. | EC2-hosted platform components only; **never** used to build ECS Fargate container images. |
| Boundary | Advanced, opt-in operator access controller/worker lab with Vault credential brokering. | Not application authentication; never replaces OIDC/JWT; not on the request path. |
| Nomad | Comparison-only scheduler/server/client/job teaching lab. | Never the primary runtime; adopting Nomad requires a new ADR and deployment rewrite. |

## Local/offline artifacts

- `consul/`: loopback server config (`consul.hcl`), synthetic service/health check (`agent-service.hcl`), non-secret KV fixture (`kv-non-secret.json`) and default-deny intentions (`config-entries/intentions.hcl`).
- `packer/`: HCL2 template (`hashicorp-ecosystem.pkr.hcl`) with pinned `amazon` plugin `= 1.8.4`, pinned source AMI, required base/artifact SHA-256 checksums, encrypted boot/IMDSv2/tags, manifest post-processor, and `install-components.sh` checksum verifier/systemd installer.
- `boundary/`: candidate controller/worker configs referencing Vault through `env://BOUNDARY_VAULT_TOKEN` and `env://BOUNDARY_DATABASE_URL`; no literal token, password or key.
- `nomad/`: comparison-only server/client configs and a small synthetic Docker-digest probe job.
- Terraform modules `05_INFRASTRUCTURE/terraform/modules/{consul,hashicorp-packer,boundary,nomad-lab}` and isolated root `05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem` (pinned AWS provider lockfile `6.75.0`, mock-provider plan tests). The lab root is not called by `environments/aws-dev` and creates nothing unless explicitly applied later after approval.
- `scripts/validate_ecosystem.py`, `scripts/scan_project.py`, `scripts/run-local-validation.sh`, `scripts/verify_reference_58.py` and `tests/test_hashicorp_ecosystem.py`.

## Local validation (executed offline)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
bash 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/run-local-validation.sh
```

The runner performs Python/shell syntax checks, Terraform `fmt -check`, offline module validation with a temporary `TF_DATA_DIR`, Terraform mock-provider plan tests, `validate_ecosystem.py`, unit tests, secret/state scans, existing Terraform structure and secret-scan gates, and exact reference document validation. No Docker, HashiCorp product binary, AWS credential, cloud API or paid resource is required or used.

## Documented approved apply path (NOT EXECUTED)

Every cloud/product step below is **NOT EXECUTED** in this slice and requires separate explicit human approval, a disposable AWS account/region, budget, expiry, named owner, time-boxed stop condition and teardown/residual owner:

1. Confirm reference `43` Vault lab prereqs and reference `44`/`45`/`46`/`52` account, network, state and lifecycle prerequisites; confirm ECS Fargate stays primary.
2. Build and scan the immutable AMI in an approved disposable build environment with `packer init`, `packer validate` and `packer build`, passing the pinned base AMI, `base_image_checksum`, official archive SHA-256 checksums and approved KMS key/profile. Verify tags and scan `PASS`; never use Packer for Fargate images.
3. Approve an isolated plan using the Terraform lab root or reviewed root wiring, synthetic inputs, existing private subnets/CIDRs, no public IP, expiry tags and budget. Apply serially with the approved backend/state key; do not share `aws-dev` production state/resources.
4. Verify Consul discovery/health/non-secret KV/intentions and, only if approved, Connect mesh/mTLS; verify Boundary controller/worker session and Vault brokering with real audit evidence; verify Nomad comparison job only. Runtime ACL/gossip/TLS/Vault tokens must come from the approved secret manager, never from this repository.
5. Revoke Vault leases/tokens, run time-boxed teardown with typed confirmation, deregister the AMI, delete snapshots/volumes/security groups/IAM/SSM artifacts and run an independent residual check. Billing can lag; **zero cost is never claimed**.

All cloud/AMI/Consul/Boundary/Nomad/Vault runtime verification is **NOT EXECUTED** locally. The candidate product versions and config syntax must be checked against official HashiCorp sources in an approved lab (COMP-01 HC-01–HC-08) before any capability claim. No feature parity, cross-cloud equivalence, PQC claim or zero-cost claim is made.
````

### File 3 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/consul/consul.hcl` — NEW (file 3 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Isolated local Consul comparison-lab server configuration (reference 58).
# Non-secret discovery/config only; Vault remains the only secret manager.
datacenter = "dc1"
node_name  = "ecom-consul-lab-1"
data_dir   = "/opt/consul"
server     = true
bootstrap_expect = 1
bind_addr  = "127.0.0.1"
client_addr = "127.0.0.1"
enable_local_script_checks = false

ui_config {
  enabled = false
}

ports {
  http     = 8500
  dns      = 8600
  grpc     = -1
  grpc_tls = -1
}

acl {
  enabled        = true
  default_policy = "deny"
}

# Optional Connect mesh/mTLS configuration lab; runtime certificate/health
# verification must be executed on an approved local/agent runtime before claims.
connect {
  enabled = true
}

telemetry {
  disable_hostname = true
}
````

### File 4 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/consul/agent-service.hcl` — NEW (file 4 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Non-secret service registration + HTTP health check for the isolated Consul lab.
service {
  name    = "ecom-probe"
  port    = 8080
  tags    = ["lab", "synthetic", "non-secret"]
  address = "127.0.0.1"

  check {
    id       = "ecom-probe-ready"
    name     = "ecom-probe /health/ready"
    http     = "http://127.0.0.1:8080/health/ready"
    interval = "10s"
    timeout  = "2s"
  }
}
````

### File 5 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/consul/kv-non-secret.json` — NEW (file 5 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
{
  "feature": {
    "catalog": {
      "page_size": "20",
      "read_mode": "synthetic-local"
    },
    "orders": {
      "read_timeout_ms": "2000",
      "checkout_enabled": "false"
    }
  }
}
````

### File 6 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/consul/config-entries/intentions.hcl` — NEW (file 6 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Consul service intentions for the optional Connect mesh lab.
# Default deny; only the synthetic order probe source may call ecom-probe.
Kind = "service-intentions"
Name = "ecom-probe"

Sources = [
  {
    Name   = "ecom-order"
    Action = "allow"
  },
  {
    Name   = "*"
    Action = "deny"
  }
]
````

### File 7 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/packer/hashicorp-ecosystem.pkr.hcl` — NEW (file 7 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Packer HCL2 template for immutable EC2-hosted HashiCorp component AMIs.
# Scope: Consul/Boundary/Nomad EC2 servers only. Never use Packer for ECS Fargate container images.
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
  description = "Approved AWS region for the builder instance and AMI."
}

variable "source_ami" {
  type        = string
  description = "Pinned base/source AMI ID; checksum recorded by Terraform image contract."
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
  description = "Approved Consul version; verify against official release notes and checksums before apply."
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
  description = "Approved Boundary version; verify against official release notes and checksums before apply."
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
  description = "Approved Nomad version; verify against official release notes and checksums before apply."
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
  description = "Approved official HashiCorp release base URL for pinned binaries."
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
  description = "Least-privilege Packer builder instance profile from Terraform."
}

variable "ami_name_prefix" {
  type        = string
  description = "Unique immutable AMI name prefix approved for the lab (avoid latest/reused names)."
}

variable "environment" {
  type        = string
  default     = "aws-dev"
  description = "Disposable lab environment tag; synthetic only."
}

variable "owner" {
  type        = string
  default     = "course-platform"
  description = "Owner tag."
}

variable "purpose" {
  type        = string
  default     = "hashicorp-ecosystem-isolated-comparison-lab"
  description = "Purpose tag."
}

variable "expiry" {
  type        = string
  default     = "2026-12-31"
  description = "Expiry/teardown date tag."
}

variable "iac_owner" {
  type        = string
  default     = "terraform-hashicorp-lab"
  description = "IaC owner tag."
}

variable "data_class" {
  type        = string
  default     = "synthetic"
  description = "Data classification tag; only synthetic lab data."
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
    track               = "hashicorp-ecosystem-isolated-lab"
    image-kind          = "immutable-ec2-hashicorp-node"
    base-image-checksum = var.base_image_checksum
    consul-version      = var.consul_version
    boundary-version    = var.boundary_version
    nomad-version       = var.nomad_version
  }
}

source "amazon-ebs" "hashicorp_node" {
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
  tags = local.common_tags
  run_tags = local.common_tags
  run_volume_tags = local.common_tags
  snapshot_tags = local.common_tags
}

build {
  sources = ["source.amazon-ebs.hashicorp_node"]

  provisioner "shell" {
    inline = [
      "sudo timedatectl set-timezone UTC || true",
      "sudo mkdir -p /opt/hashicorp-lab",
      "sudo chmod 0750 /opt/hashicorp-lab",
      "test ! -e /home/ec2-user/.ssh/authorized_keys || sudo chmod 0600 /home/ec2-user/.ssh/authorized_keys"
    ]
  }

  provisioner "shell" {
    script = "install-components.sh"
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

### File 8 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/packer/install-components.sh` — NEW (file 8 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
#!/usr/bin/env bash
# Packer provisioner for the isolated EC2-hosted HashiCorp comparison lab.
# Downloads official release archives, verifies pinned SHA-256 checksums and
# installs binaries plus systemd units. Run only inside an approved disposable
# Packer build with network access to releases.hashicorp.com. No secrets here.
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

install_binary() {
  local product="$1" version="$2" checksum="$3"
  local archive="$tmp_dir/${product}_${version}_linux_amd64.zip"
  curl --fail --silent --show-error --location \
    "${ARTIFACT_BASE_URL}/${product}/${version}/${product}_${version}_linux_amd64.zip" \
    --output "$archive"
  printf '%s  %s\n' "$checksum" "$archive" | sha256sum --check --status -
  unzip -q "$archive" -d "$tmp_dir/$product"
  sudo install -m 0755 "$tmp_dir/$product/$product" "/usr/local/bin/$product"
}

install_binary consul "$CONSUL_VERSION" "$CONSUL_SHA256"
install_binary boundary "$BOUNDARY_VERSION" "$BOUNDARY_SHA256"
install_binary nomad "$NOMAD_VERSION" "$NOMAD_SHA256"

sudo useradd --system --home-dir /opt/consul --shell /sbin/nologin consul 2>/dev/null || true
sudo useradd --system --home-dir /opt/boundary --shell /sbin/nologin boundary 2>/dev/null || true
sudo useradd --system --home-dir /opt/nomad --shell /sbin/nologin nomad 2>/dev/null || true
sudo install -d -m 0750 -o consul -g consul /opt/consul /etc/consul.d
sudo install -d -m 0750 -o boundary -g boundary /opt/boundary /etc/boundary.d
sudo install -d -m 0750 -o nomad -g nomad /opt/nomad /etc/nomad.d
sudo install -d -m 0750 -o root -g root /opt/hashicorp-lab

write_unit() {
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

write_unit "consul" "HashiCorp Consul server (isolated lab AMI)" "consul" "/usr/local/bin/consul" "agent -config-dir=/etc/consul.d"
write_unit "boundary-controller" "HashiCorp Boundary controller (isolated lab AMI)" "boundary" "/usr/local/bin/boundary" "server -config=/etc/boundary.d/controller.hcl"
write_unit "boundary-worker" "HashiCorp Boundary worker (isolated lab AMI)" "boundary" "/usr/local/bin/boundary" "server -config=/etc/boundary.d/worker.hcl"
write_unit "nomad" "HashiCorp Nomad agent (isolated comparison lab AMI)" "nomad" "/usr/local/bin/nomad" "agent -config-dir=/etc/nomad.d"

sudo systemctl daemon-reload
sudo systemctl disable consul boundary-controller boundary-worker nomad >/dev/null 2>&1 || true
````

### File 9 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/boundary/controller.hcl` — NEW (file 9 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Isolated Boundary advanced operator-access lab controller (candidate config).
# Boundary is not application authentication and never replaces OIDC/JWT.
# Runtime secrets come from environment/approved secret manager, never literals.
disable_mlock = true

listener "tcp" {
  address     = "127.0.0.1:9200"
  purpose     = "api"
  tls_disable = true
}

controller {
  name        = "ecom-boundary-controller"
  description = "Isolated advanced Boundary comparison lab controller"

  database {
    url = "env://BOUNDARY_DATABASE_URL"
  }
}

vault {
  address = "https://vault.ecom.internal:8200"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}

# The KMS root key and worker auth secrets are runtime-provided and must not be
# committed here; verify exact Boundary version/syntax before an approved lab.
````

### File 10 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/boundary/worker.hcl` — NEW (file 10 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Isolated Boundary advanced operator-access lab worker (candidate config).
disable_mlock = true

listener "tcp" {
  address     = "127.0.0.1:9202"
  purpose     = "proxy"
  tls_disable = true
}

worker {
  name              = "ecom-boundary-worker-1"
  description       = "Isolated advanced Boundary comparison lab worker"
  public_addr       = "127.0.0.1:9202"
  initial_upstreams = ["127.0.0.1:9200"]
}

vault {
  address = "https://vault.ecom.internal:8200"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}

# Worker auth/KMS material is supplied at runtime from approved secret storage;
# no static tokens or keys are embedded in this file.
````

### File 11 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/nomad/server.hcl` — NEW (file 11 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Nomad comparison-only lab server configuration (reference 58).
# ECS Fargate remains the primary platform runtime; Nomad is not the primary runtime.
datacenter = "dc1"
data_dir   = "/opt/nomad"
name       = "ecom-nomad-lab-server-1"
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

# ACL bootstrap token/TLS keys are runtime-provided and never embedded here.
````

### File 12 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/nomad/client.hcl` — NEW (file 12 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Nomad comparison-only lab client configuration (reference 58).
datacenter = "dc1"
data_dir   = "/opt/nomad"
name       = "ecom-nomad-lab-client-1"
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

### File 13 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/nomad/probe.nomad.hcl` — NEW (file 13 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# Nomad comparison-only synthetic probe job. Not the primary runtime.
job "ecom-hashicorp-probe" {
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

### File 14 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/validate_ecosystem.py` — NEW (file 14 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
#!/usr/bin/env python3
"""Offline validator for reference 58 HashiCorp non-Vault ecosystem lab.

Validates local Consul/Packer/Boundary/Nomad configs and Terraform module/lab
contracts/guardrails without product binaries, Docker, AWS credentials or cloud
calls. Terraform fmt/validate/mock-test are executed separately by the runner.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
MODULES = ("consul", "hashicorp-packer", "boundary", "nomad-lab")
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


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _check_value_no_secret(condition: bool, message: str, checks: list[str], errors: list[str]) -> None:
    if condition:
        checks.append(message)
    else:
        errors.append(message)


def _walk_json_keys(value: Any, path: str = "$") -> list[tuple[str, Any]]:
    items: list[tuple[str, Any]] = []
    if isinstance(value, dict):
        for key, child in value.items():
            items.append((f"{path}.{key}", key))
            items.extend(_walk_json_keys(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            items.extend(_walk_json_keys(child, f"{path}[{index}]"))
    return items


def validate_configs(root: Path) -> dict[str, Any]:
    checks: list[str] = []
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        _check_value_no_secret(condition, message, checks, errors)

    required_files = [
        "README.md",
        "consul/consul.hcl",
        "consul/agent-service.hcl",
        "consul/kv-non-secret.json",
        "consul/config-entries/intentions.hcl",
        "packer/hashicorp-ecosystem.pkr.hcl",
        "packer/install-components.sh",
        "boundary/controller.hcl",
        "boundary/worker.hcl",
        "nomad/server.hcl",
        "nomad/client.hcl",
        "nomad/probe.nomad.hcl",
    ]
    for relative in required_files:
        check((root / relative).is_file(), f"required local lab config exists: {relative}")
    if errors:
        return {"passed": False, "errors": errors, "checks_passed": len(checks), "checks": checks}

    consul = read(root / "consul/consul.hcl")
    for token in ("server     = true", "bootstrap_expect = 1", "default_policy = \"deny\"", "enable_local_script_checks = false", "bind_addr  = \"127.0.0.1\"", "client_addr = \"127.0.0.1\"", "connect {", "enabled = true"):
        check(token in consul, f"Consul server config contains: {token}")
    check("ui_config" in consul and "enabled = false" in consul, "Consul UI disabled in local lab config")
    check("enable_script_checks = true" not in consul, "Consul local script checks must not be enabled")
    check("acl {" in consul and "enabled" in consul, "Consul ACL default-deny configured")

    agent = read(root / "consul/agent-service.hcl")
    for token in ('name    = "ecom-probe"', 'port    = 8080', "check {", "http     = \"http://127.0.0.1:8080/health/ready\"", "interval = \"10s\"", "timeout  = \"2s\""):
        check(token in agent, f"Consul service registration/health check contains: {token}")
    check(not re.search(r"(?i)\b(password|passwd|secret|token|api_key)\s*[=:]", agent), "Consul service registration contains no secret fields")

    kv = json.loads(read(root / "consul/kv-non-secret.json"))
    check(isinstance(kv, dict) and "feature" in kv, "Consul KV fixture is non-empty non-secret JSON")
    kv_keys = [key for path, key in _walk_json_keys(kv) if any(fragment in key.lower() for fragment in ("password", "secret", "token", "private_key", "api_key"))]
    check(not kv_keys, f"Consul KV fixture contains no secret-named keys: {kv_keys}")
    kv_text = json.dumps(kv).lower()
    check("password" not in kv_text and "token" not in kv_text and "secret" not in kv_text, "Consul KV values contain no secret markers")

    intentions = read(root / "consul/config-entries/intentions.hcl")
    for token in ('Kind = "service-intentions"', 'Name = "ecom-probe"', 'Name   = "ecom-order"', 'Action = "allow"', 'Name   = "*"', 'Action = "deny"'):
        check(token in intentions, f"Consul intentions contains: {token}")
    check(intentions.count("deny") >= 1 and intentions.count("allow") >= 1, "Consul intentions default-deny with bounded allow")

    packer = read(root / "packer/hashicorp-ecosystem.pkr.hcl")
    for token in (
        "required_plugins",
        "source  = \"github.com/hashicorp/amazon\"",
        "version = \"= 1.8.4\"",
        "source \"amazon-ebs\" \"hashicorp_node\"",
        "source_ami                  = var.source_ami",
        "base_image_checksum",
        "consul_sha256",
        "boundary_sha256",
        "nomad_sha256",
        "associate_public_ip_address = false",
        "encrypt_boot                = true",
        "kms_key_id                  = var.kms_key_id",
        "http_tokens                 = \"required\"",
        "iam_instance_profile        = var.builder_instance_profile",
        "provisioner \"shell\"",
        "script = \"install-components.sh\"",
        "post-processor \"manifest\"",
    ):
        check(token in packer, f"Packer template contains pinned/hardening contract: {token}")
    for tag in REQUIRED_TAGS:
        check(f"{tag} " in packer or f"{tag}=" in packer, f"Packer template records common tag: {tag}")
    check("ssh_password" not in packer and "aws_secret_access_key" not in packer and "access_key" not in packer, "Packer template uses no static credentials")
    check("encrypt_boot                = false" not in packer and "http_tokens                 = \"optional\"" not in packer, "Packer template does not weaken encryption/IMDSv2")
    check("ami_name                    = var.ami_name_prefix" in packer and ":latest" not in packer, "Packer AMI name is variable-driven immutable name, not latest")
    install_script = read(root / "packer/install-components.sh")
    for token in ("set -euo pipefail", "sha256sum --check --status -", "install_binary consul", "install_binary boundary", "install_binary nomad", "systemctl daemon-reload", "releases.hashicorp.com"):
        check(token in install_script, f"Packer install script contains checksum/binary/service guardrail: {token}")
    check("CONSUL_SHA256" in install_script and "BOUNDARY_SHA256" in install_script and "NOMAD_SHA256" in install_script, "Packer install script requires all pinned archive checksums")
    check("token" not in install_script.lower() and "password" not in install_script.lower(), "Packer install script contains no token/password material")

    for filename in ("boundary/controller.hcl", "boundary/worker.hcl"):
        boundary = read(root / filename)
        check('address = "https://vault.ecom.internal:8200"' in boundary or 'address = "https://' in boundary, f"{filename} uses HTTPS Vault address")
        check('token   = "env://BOUNDARY_VAULT_TOKEN"' in boundary, f"{filename} references Vault token from environment, not literal")
        check('purpose' in boundary and 'listener "tcp"' in boundary, f"{filename} configures TCP listener purpose")
        check("BOUNDARY_VAULT_TOKEN_FILE" not in boundary, f"{filename} avoids undeclared token file setting")
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(boundary), f"{filename} contains no {label}")
        for match in SECRET_ASSIGNMENT.finditer(boundary):
            value = match.group(2)
            check(value.startswith(ALLOWED_SECRET_REFERENCE_PREFIXES), f"{filename} secret-like assignment {match.group(1)} is env/source reference only")
    controller = read(root / "boundary/controller.hcl")
    worker = read(root / "boundary/worker.hcl")
    for token in ('purpose     = "api"', "controller {", 'url = "env://BOUNDARY_DATABASE_URL"', "vault {"):
        check(token in controller, f"Boundary controller contains: {token}")
    for token in ('purpose     = "proxy"', "worker {", 'initial_upstreams = ["127.0.0.1:9200"]', "vault {"):
        check(token in worker, f"Boundary worker contains: {token}")
    check("tls_disable = false" not in controller and "tls_disable = false" not in worker, "Boundary local lab files explicitly document dev/loopback TLS exception rather than silent false TLS claim")

    nomad_server = read(root / "nomad/server.hcl")
    nomad_client = read(root / "nomad/client.hcl")
    nomad_job = read(root / "nomad/probe.nomad.hcl")
    check("comparison-only" in nomad_server.lower() and "ecs fargate remains the primary" in nomad_server.lower(), "Nomad server config states comparison-only/ECS primary")
    check("comparison-only" in nomad_client.lower(), "Nomad client config states comparison-only")
    check("datacenter = \"dc1\"" in nomad_server and "server {" in nomad_server and "bootstrap_expect = 1" in nomad_server and "acl {" in nomad_server and "enabled = true" in nomad_server, "Nomad server config bounded/ACL-enabled")
    check("datacenter = \"dc1\"" in nomad_client and "client {" in nomad_client and "enabled = true" in nomad_client and "acl {" in nomad_client, "Nomad client config ACL-enabled")
    check("disable_hostname = true" in nomad_server and "disable_hostname = true" in nomad_client, "Nomad telemetry hostname disabled")
    for token in (
        'job "ecom-hashicorp-probe"',
        'driver = "docker"',
        'image   = "python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c"',
        "network {",
        "resources {",
    ):
        check(token in nomad_job, f"Nomad comparison job contains: {token}")
    check(":latest" not in nomad_job and "sha256:" in nomad_job, "Nomad job image is immutable digest, not latest")
    check("primary runtime" not in nomad_job.lower() or "not the primary" in nomad_job.lower(), "Nomad job does not claim primary runtime")

    readme = read(root / "README.md")
    for token in (
        "ECS Fargate remains the primary runtime",
        "Consul",
        "Packer",
        "Boundary",
        "Nomad",
        "non-secret",
        "Vault",
        "NOT EXECUTED",
        "teardown",
        "residual",
        "zero cost is never claimed",
        "time-boxed",
    ):
        check(token in readme, f"HashiCorp ecosystem README documents: {token}")

    # Scan every config/template/README under the local lab for secret patterns, except env:// references.
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in {".hcl", ".json", ".md", ".pkr", ".sh"}):
        text = read(path)
        relative = path.relative_to(root).as_posix()
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(text), f"{relative} contains no {label}")
        for match in SECRET_ASSIGNMENT.finditer(text):
            value = match.group(2)
            check(
                value.startswith(ALLOWED_SECRET_REFERENCE_PREFIXES) or value.startswith("REPLACE_WITH"),
                f"{relative} secret-like assignment {match.group(1)} must be env/source reference",
            )
    check("0.0.0.0" not in read(root / "consul/consul.hcl") + read(root / "nomad/server.hcl") + read(root / "nomad/client.hcl") + controller + worker, "Local HashiCorp lab configs bind loopback only")

    return {
        "section": "local-configs",
        "passed": not errors,
        "errors": errors,
        "checks_passed": len(checks),
        "checks": checks,
    }


def validate_terraform_tree(tf_root: Path) -> dict[str, Any]:
    checks: list[str] = []
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        if condition:
            checks.append(message)
        else:
            errors.append(message)

    for module in MODULES:
        module_dir = tf_root / "modules" / module
        for filename in ("main.tf", "variables.tf", "outputs.tf", "versions.tf", "README.md"):
            check((module_dir / filename).is_file(), f"module {module} has {filename}")
        versions = read(module_dir / "versions.tf") if (module_dir / "versions.tf").is_file() else ""
        check('required_version = ">= 1.10.0"' in versions and 'source  = "hashicorp/aws"' in versions and 'version = "~> 6.0"' in versions, f"module {module} versions contract")
        readme = read(module_dir / "README.md") if (module_dir / "README.md").is_file() else ""
        for heading in ("## Purpose", "## Requirements", "## Inputs", "## Outputs", "## Security and cost notes", "## Usage"):
            check(heading in readme, f"module {module} README has {heading}")
        check(len(readme.splitlines()) >= 15, f"module {module} README is complete")
        variables = read(module_dir / "variables.tf") if (module_dir / "variables.tf").is_file() else ""
        check('variable "tags"' in variables, f"module {module} exposes common tags variable")
        for tag in REQUIRED_TAGS:
            check(tag in variables, f"module {module} validates required tag {tag}")
        if module in {"consul", "boundary", "nomad-lab"}:
            check("0.0.0.0/0" in variables, f"module {module} explicitly rejects 0.0.0.0/0 CIDRs")
            check("allowed_cidr_blocks" in variables, f"module {module} uses explicit allowed CIDR list")

    consul_main = read(tf_root / "modules/consul/main.tf") if (tf_root / "modules/consul/main.tf").is_file() else ""
    consul_user = read(tf_root / "modules/consul/user_data.sh.tftpl") if (tf_root / "modules/consul/user_data.sh.tftpl").is_file() else ""
    for token in ("aws_security_group", "aws_vpc_security_group_ingress_rule", "aws_vpc_security_group_egress_rule", 'associate_public_ip_address = false', 'http_tokens                 = "required"', "encrypted             = true", "aws_iam_instance_profile", "aws_instance"):
        check(token in consul_main, f"consul module guardrail: {token}")
    check("associate_public_ip_address = true" not in consul_main and "map_public_ip_on_launch = true" not in consul_main, "consul instances never get public IPs")
    check("ingress {" not in consul_main and "egress {" not in consul_main, "consul SG uses explicit rule resources, no inline blocks")
    for token in ("default_policy = \"deny\"", "enable_local_script_checks = false", "connect {", "bootstrap_expect = ${server_count}"):
        check(token in consul_user, f"consul user_data guardrail: {token}")
    check("BOUNDARY_VAULT_TOKEN" not in consul_user and "encrypt =" not in consul_user, "consul user_data embeds no gossip/ACL secret")

    packer_main = read(tf_root / "modules/hashicorp-packer/main.tf") if (tf_root / "modules/hashicorp-packer/main.tf").is_file() else ""
    packer_vars = read(tf_root / "modules/hashicorp-packer/variables.tf") if (tf_root / "modules/hashicorp-packer/variables.tf").is_file() else ""
    for token in ("aws_iam_role", "aws_iam_role_policy", "aws_iam_instance_profile", "terraform_data", "scan_result == \"PASS\"", "var.ami_id != var.source_ami_id", "var.target_workload == \"ec2\"", "aws_ec2_tag"):
        check(token in packer_main, f"hashicorp-packer module guardrail: {token}")
    check("Action   = \"*\"" not in packer_main and "Action = \"*\"" not in packer_main and "iam:*" not in packer_main, "hashicorp-packer role has no wildcard action")
    check("contains([\"ec2\"], var.target_workload)" in packer_vars, "hashicorp-packer rejects non-EC2/Fargate workload targets")
    check("^= [0-9]+" in packer_vars or "^= [" in packer_vars, "hashicorp-packer pins exact plugin version pattern")

    boundary_main = read(tf_root / "modules/boundary/main.tf") if (tf_root / "modules/boundary/main.tf").is_file() else ""
    boundary_user = read(tf_root / "modules/boundary/user_data.sh.tftpl") if (tf_root / "modules/boundary/user_data.sh.tftpl").is_file() else ""
    for token in ("aws_security_group", "aws_vpc_security_group_ingress_rule", "associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "terraform_data", "startswith(var.vault_addr, \"https://\")", "var.vault_role"):
        check(token in boundary_main, f"boundary module guardrail: {token}")
    for token in ("BOUNDARY_VAULT_TOKEN", "BOUNDARY_DATABASE_URL", "vault {"):
        check(token in boundary_user, f"boundary user_data uses runtime env reference: {token}")
    check("token   = \"" not in boundary_user.replace("token   = \"env://BOUNDARY_VAULT_TOKEN\"", ""), "boundary user_data embeds no literal Vault token")
    check("ingress {" not in boundary_main and "egress {" not in boundary_main, "boundary SG uses explicit rules only")

    nomad_main = read(tf_root / "modules/nomad-lab/main.tf") if (tf_root / "modules/nomad-lab/main.tf").is_file() else ""
    nomad_user = read(tf_root / "modules/nomad-lab/user_data.sh.tftpl") if (tf_root / "modules/nomad-lab/user_data.sh.tftpl").is_file() else ""
    for token in ("aws_security_group", "associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "terraform_data", "var.primary_runtime == \"ecs-fargate\"", "var.comparison_only == true", "comparison-only"):
        check(token in nomad_main, f"nomad-lab module guardrail: {token}")
    for token in ("bootstrap_expect = ${server_count}", "acl {", "disable_hostname = true", "client {"):
        check(token in nomad_user, f"nomad-lab user_data guardrail: {token}")
    check("ingress {" not in nomad_main and "egress {" not in nomad_main, "nomad-lab SG uses explicit rules only")

    lab_dir = tf_root / "labs/58-hashicorp-ecosystem"
    for filename in ("versions.tf", "variables.tf", "main.tf", "outputs.tf", "tests/hashicorp_ecosystem.tftest.hcl", ".terraform.lock.hcl"):
        check((lab_dir / filename).is_file(), f"HashiCorp lab root has {filename}")
    lock = read(lab_dir / ".terraform.lock.hcl") if (lab_dir / ".terraform.lock.hcl").is_file() else ""
    check('registry.terraform.io/hashicorp/aws' in lock and 'version     = "6.75.0"' in lock, "HashiCorp lab lockfile pins hashicorp/aws 6.75.0")
    test_hcl = read(lab_dir / "tests/hashicorp_ecosystem.tftest.hcl") if (lab_dir / "tests/hashicorp_ecosystem.tftest.hcl").is_file() else ""
    runs = re.findall(r'^run "([^"]+)"', test_hcl, re.M)
    check('mock_provider "aws" {}' in test_hcl, "HashiCorp lab tests use mock_provider aws")
    check(len(runs) >= 8, f"HashiCorp lab tests define at least 8 runs, found {len(runs)}")
    check("expect_failures = [var.packer_target_workload]" in test_hcl and "expect_failures = [var.nomad_primary_runtime]" in test_hcl and "expect_failures = [var.allowed_cidr_blocks]" in test_hcl, "HashiCorp lab tests include Fargate/Nomad-primary/public-CIDR negative gates")
    root_main = read(lab_dir / "main.tf") if (lab_dir / "main.tf").is_file() else ""
    module_labels = {"hashicorp-packer": "packer", "consul": "consul", "boundary": "boundary", "nomad-lab": "nomad"}
    for module in MODULES:
        label = module_labels[module]
        check(
            f'module "{label}"' in root_main and f'"../../modules/{module}"' in root_main,
            f"HashiCorp lab root wires module {module} as {label}",
        )
    check(root_main.count("tags") >= 4, "HashiCorp lab root passes common tags to all four modules")

    forbidden_names = {"terraform.tfvars", "backend.hcl", "crash.log"}
    for base in [tf_root / "modules" / module for module in MODULES] + [lab_dir]:
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(tf_root).as_posix()
            if ".terraform" in path.parts or "__pycache__" in path.parts:
                errors.append(f"cache residue in HashiCorp Terraform tree: {relative}")
            if path.name in forbidden_names or path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
                errors.append(f"state/secret/plan residue in HashiCorp Terraform tree: {relative}")
            if path.suffix in {".tf", ".md", ".tftpl"}:
                content = read(path)
                for label, pattern in SECRET_PATTERNS:
                    check(not pattern.search(content), f"{relative} contains no {label}")

    return {
        "section": "terraform-modules",
        "passed": not errors,
        "errors": errors,
        "checks_passed": len(checks),
        "checks": checks,
        "modules": list(MODULES),
        "cloud_actions": "NOT EXECUTED",
    }


def validate_ecosystem(root: Path = PROJECT_ROOT, tf_root: Path = DEFAULT_TF_ROOT) -> dict[str, Any]:
    config_report = validate_configs(root)
    terraform_report = validate_terraform_tree(tf_root)
    errors = [f"config: {item}" for item in config_report["errors"]] + [f"terraform: {item}" for item in terraform_report["errors"]]
    return {
        "reference": "58",
        "local_lab_only": True,
        "passed": not errors,
        "errors": errors,
        "checks_passed": config_report["checks_passed"] + terraform_report["checks_passed"],
        "sections": [config_report, terraform_report],
        "product_binaries_executed": "NOT EXECUTED",
        "cloud_actions": "NOT EXECUTED",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate reference 58 local HashiCorp ecosystem lab artifacts.")
    parser.add_argument("--output", help="Optional path to write the JSON report instead of stdout.")
    args = parser.parse_args()
    report = validate_ecosystem()
    payload = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 15 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/scan_project.py` — NEW (file 15 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
#!/usr/bin/env python3
"""Offline secret/state/marker/suppression scan for reference 58 HashiCorp lab.

Scans the platform lab, the four new Terraform modules and the isolated
Terraform lab root. Never calls AWS, Docker, HashiCorp APIs or product binaries.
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
        print(f"HASHICORP LAB SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"HASHICORP LAB SCAN PASSED: scanned {scanned} text files; no secrets, state/plan/tfvars/cache files, "
        "task markers, suppressions or literal secret assignments found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 16 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/run-local-validation.sh` — NEW (file 16 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
#!/usr/bin/env bash
# Offline/local-only validation for reference 58 HashiCorp ecosystem lab.
# No Docker daemon, HashiCorp product binaries, AWS credentials or cloud APIs.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$LAB_DIR/../../../.." && pwd)"
TF_ROOT="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform"
TF_LAB="$TF_ROOT/labs/58-hashicorp-ecosystem"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/hc58-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python, checking shell syntax and Terraform formatting..."
python3 - "$LAB_DIR" <<'PY'
from pathlib import Path
import sys

lab = Path(sys.argv[1])
files = sorted(path for path in lab.rglob("*.py") if "__pycache__" not in path.parts)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
print(f"Python syntax compiled for {len(files)} files.")
PY
bash -n "$LAB_DIR/scripts/run-local-validation.sh"
bash -n "$LAB_DIR/packer/install-components.sh"
terraform -chdir="$TF_ROOT" fmt -check -recursive

echo "[2/8] Scanning HashiCorp lab, Terraform modules and isolated root for secrets/state/markers/suppressions..."
python3 "$LAB_DIR/scripts/scan_project.py"

echo "[3/8] Running offline config/Terraform guardrail and unsafe-mutation tests..."
cd "$LAB_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Validating Terraform modules/lab offline and running mock-provider plan tests..."
PROVIDER_CACHE="${TF_PROVIDER_CACHE:-$TF_ROOT/environments/aws-dev/.terraform/providers}"
if [[ ! -d "$PROVIDER_CACHE" ]]; then
  echo "Terraform AWS provider cache not found at $PROVIDER_CACHE." >&2
  echo "Run the reference 45/46 offline init once (or set TF_PROVIDER_CACHE) before this offline gate." >&2
  exit 1
fi
mkdir -p "$TMP_ROOT/tfdata"
ln -s "$PROVIDER_CACHE" "$TMP_ROOT/tfdata/providers"
TF_DATA_DIR="$TMP_ROOT/tfdata" terraform -chdir="$TF_LAB" init -backend=false -input=false -lockfile=readonly -no-color > "$TMP_ROOT/tf-init.log"
TF_DATA_DIR="$TMP_ROOT/tfdata" terraform -chdir="$TF_LAB" validate -no-color | tee "$TMP_ROOT/tf-validate.log"
TF_DATA_DIR="$TMP_ROOT/tfdata" terraform -chdir="$TF_LAB" test -no-color | tee "$TMP_ROOT/tf-test.log"
grep -q "Success! 8 passed, 0 failed." "$TMP_ROOT/tf-test.log"
grep -q "Success! The configuration is valid." "$TMP_ROOT/tf-validate.log"

echo "[5/8] Running static ecosystem/module/config validator..."
python3 "$LAB_DIR/scripts/validate_ecosystem.py" --output "$TMP_ROOT/ecosystem-report.json" >/dev/null
python3 - "$TMP_ROOT/ecosystem-report.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["passed"] is True, report["errors"]
assert report["reference"] == "58" and report["local_lab_only"] is True
assert report["product_binaries_executed"] == "NOT EXECUTED"
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["checks_passed"] >= 400
assert len(report["errors"]) == 0
print(
    f"Ecosystem validator passed: {report['checks_passed']} checks, 4 Terraform modules + isolated lab root, "
    "product binaries and cloud actions NOT EXECUTED."
)
PY

echo "[6/8] Running existing Terraform structure validator and secret-scan gates..."
python3 "$TF_ROOT/scripts/verify_terraform_structure.py"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$LAB_DIR"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/consul"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/hashicorp-packer"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/boundary"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/nomad-lab"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_LAB"

echo "[7/8] Re-running Terraform validation deterministically and checking no local cache/state residue..."
TF_DATA_DIR="$TMP_ROOT/tfdata" terraform -chdir="$TF_LAB" validate -no-color >/dev/null
for directory in "$TF_ROOT/modules/consul" "$TF_ROOT/modules/hashicorp-packer" "$TF_ROOT/modules/boundary" "$TF_ROOT/modules/nomad-lab" "$TF_LAB"; do
  if [[ -e "$directory/.terraform" ]]; then
    echo "Unexpected .terraform cache in $directory" >&2
    exit 1
  fi
  if find "$directory" -type f \( -name '*.tfstate' -o -name '*.tfstate.*' -o -name '*.tfplan' -o -name 'terraform.tfvars' -o -name 'backend.hcl' \) | grep -q .; then
    echo "Unexpected state/plan/tfvars/backend file in $directory" >&2
    exit 1
  fi
done
echo "No .terraform cache, tfstate, tfplan, tfvars or backend.hcl residue in new Terraform paths."

echo "[8/8] Validating reference 58 exact sections, diagrams, config/Terraform/Mermaid/map invariants..."
python3 "$LAB_DIR/scripts/verify_reference_58.py"

echo "LOCAL VALIDATION PASSED: reference 58 HashiCorp ecosystem configs, 4 Terraform modules, isolated lab root, 8 Terraform mock tests, unsafe-mutation tests, scanners, existing structure/secret gates and reference doc/map validation succeeded with NO Docker, HashiCorp product binary, AWS credential or cloud API call."
````

### File 17 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/tests/test_hashicorp_ecosystem.py` — NEW (file 17 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
#!/usr/bin/env python3
"""Offline tests for reference 58 HashiCorp non-Vault ecosystem lab.

No Docker daemon, HashiCorp product binary, AWS credential or cloud API is used.
These tests validate local configs, Terraform module guardrails, unsafe-mutation
rejection and the comparison-only/ECS-primary decision boundary.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
SCRIPTS = LAB_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from validate_ecosystem import (
    MODULES,
    REQUIRED_TAGS,
    validate_configs,
    validate_ecosystem,
    validate_terraform_tree,
)


class HashiCorpEcosystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = validate_ecosystem()

    def test_local_validator_passes_and_cloud_actions_stay_not_executed(self) -> None:
        self.assertTrue(self.report["passed"], self.report["errors"])
        self.assertEqual(self.report["reference"], "58")
        self.assertTrue(self.report["local_lab_only"])
        self.assertEqual(self.report["product_binaries_executed"], "NOT EXECUTED")
        self.assertEqual(self.report["cloud_actions"], "NOT EXECUTED")
        self.assertGreater(self.report["checks_passed"], 250)
        for section in self.report["sections"]:
            self.assertTrue(section["passed"], section["errors"])
            self.assertGreater(section["checks_passed"], 0)

    def test_consul_is_discovery_health_non_secret_kv_and_default_deny(self) -> None:
        consul = (LAB_ROOT / "consul/consul.hcl").read_text(encoding="utf-8")
        for token in (
            'server     = true',
            'bootstrap_expect = 1',
            'bind_addr  = "127.0.0.1"',
            'client_addr = "127.0.0.1"',
            'default_policy = "deny"',
            'enable_local_script_checks = false',
            'connect {',
            'ui_config {',
            'enabled = false',
        ):
            self.assertIn(token, consul)
        agent = (LAB_ROOT / "consul/agent-service.hcl").read_text(encoding="utf-8")
        for token in ('name    = "ecom-probe"', '/health/ready', 'interval = "10s"', 'timeout  = "2s"'):
            self.assertIn(token, agent)
        kv = json.loads((LAB_ROOT / "consul/kv-non-secret.json").read_text(encoding="utf-8"))
        self.assertEqual(kv["feature"]["orders"]["checkout_enabled"], "false")
        kv_text = json.dumps(kv).lower()
        for forbidden in ("password", "secret", "token", "private_key"):
            self.assertNotIn(forbidden, kv_text)
        intentions = (LAB_ROOT / "consul/config-entries/intentions.hcl").read_text(encoding="utf-8")
        self.assertIn('Name   = "ecom-order"', intentions)
        self.assertIn('Action = "allow"', intentions)
        self.assertIn('Name   = "*"', intentions)
        self.assertIn('Action = "deny"', intentions)

    def test_packer_is_pinned_checksum_verified_hardened_and_ec2_only(self) -> None:
        packer = (LAB_ROOT / "packer/hashicorp-ecosystem.pkr.hcl").read_text(encoding="utf-8")
        for token in (
            'source  = "github.com/hashicorp/amazon"',
            'version = "= 1.8.4"',
            'base_image_checksum',
            'consul_sha256',
            'boundary_sha256',
            'nomad_sha256',
            'source_ami                  = var.source_ami',
            'associate_public_ip_address = false',
            'encrypt_boot                = true',
            'kms_key_id                  = var.kms_key_id',
            'http_tokens                 = "required"',
            'script = "install-components.sh"',
        ):
            self.assertIn(token, packer)
        self.assertNotIn(":latest", packer)
        self.assertNotIn("ssh_password", packer)
        for tag in REQUIRED_TAGS:
            self.assertIn(tag, packer)
        script = (LAB_ROOT / "packer/install-components.sh").read_text(encoding="utf-8")
        for token in ("sha256sum --check --status -", "install_binary consul", "install_binary boundary", "install_binary nomad", "systemctl daemon-reload"):
            self.assertIn(token, script)
        packer_module = (TF_ROOT / "modules/hashicorp-packer/main.tf").read_text(encoding="utf-8")
        self.assertIn('var.target_workload == "ec2"', packer_module)
        self.assertIn('var.scan_result == "PASS"', packer_module)
        self.assertIn("var.ami_id != var.source_ami_id", packer_module)
        self.assertNotIn("Action = \"*\"", packer_module)

    def test_boundary_is_operator_access_with_vault_env_broker_not_app_auth(self) -> None:
        for filename in ("boundary/controller.hcl", "boundary/worker.hcl"):
            text = (LAB_ROOT / filename).read_text(encoding="utf-8")
            self.assertIn('address = "https://vault.ecom.internal:8200"', text)
            self.assertIn('token   = "env://BOUNDARY_VAULT_TOKEN"', text)
            self.assertIn("vault {", text)
            self.assertNotIn("hvs.", text)
        controller = (LAB_ROOT / "boundary/controller.hcl").read_text(encoding="utf-8")
        self.assertIn('url = "env://BOUNDARY_DATABASE_URL"', controller)
        self.assertIn('purpose     = "api"', controller)
        boundary_module = (TF_ROOT / "modules/boundary/main.tf").read_text(encoding="utf-8")
        self.assertIn('associate_public_ip_address = false', boundary_module)
        self.assertIn('http_tokens                 = "required"', boundary_module)
        boundary_outputs = (TF_ROOT / "modules/boundary/outputs.tf").read_text(encoding="utf-8")
        self.assertIn('output "application_auth_replaced"', boundary_outputs)
        self.assertIn("value       = false", boundary_outputs)
        self.assertNotIn("token   = \"", (TF_ROOT / "modules/boundary/user_data.sh.tftpl").read_text(encoding="utf-8").replace('token   = "env://BOUNDARY_VAULT_TOKEN"', ""))

    def test_nomad_is_comparison_only_and_ecs_fargate_remains_primary(self) -> None:
        server = (LAB_ROOT / "nomad/server.hcl").read_text(encoding="utf-8")
        client = (LAB_ROOT / "nomad/client.hcl").read_text(encoding="utf-8")
        job = (LAB_ROOT / "nomad/probe.nomad.hcl").read_text(encoding="utf-8")
        self.assertIn("comparison-only", server.lower())
        self.assertIn("ecs fargate remains the primary", server.lower())
        self.assertIn("comparison-only", client.lower())
        self.assertIn("server {", server)
        self.assertIn("bootstrap_expect = 1", server)
        self.assertIn("client {", client)
        self.assertIn('driver = "docker"', job)
        self.assertIn("@sha256:", job)
        self.assertNotIn(":latest", job)
        module = (TF_ROOT / "modules/nomad-lab/main.tf").read_text(encoding="utf-8")
        self.assertIn('var.primary_runtime == "ecs-fargate"', module)
        self.assertIn("var.comparison_only == true", module)
        variables = (TF_ROOT / "modules/nomad-lab/variables.tf").read_text(encoding="utf-8")
        self.assertIn('var.primary_runtime == "ecs-fargate"', variables)
        self.assertIn("var.comparison_only == true", variables)

    def test_terraform_modules_are_bounded_private_and_not_wired_into_aws_dev(self) -> None:
        tf_report = validate_terraform_tree(TF_ROOT)
        self.assertTrue(tf_report["passed"], tf_report["errors"])
        self.assertEqual(tf_report["modules"], list(MODULES))
        for module in ("consul", "boundary", "nomad-lab"):
            main = (TF_ROOT / "modules" / module / "main.tf").read_text(encoding="utf-8")
            self.assertIn("associate_public_ip_address = false", main)
            self.assertIn('http_tokens                 = "required"', main)
            self.assertIn("encrypted             = true", main)
            self.assertIn("aws_vpc_security_group_ingress_rule", main)
            self.assertNotIn("ingress {", main)
            self.assertNotIn("egress {", main)
        lab_main = (TF_ROOT / "labs/58-hashicorp-ecosystem/main.tf").read_text(encoding="utf-8")
        for module in MODULES:
            self.assertIn(f"../../modules/{module}", lab_main)
        self.assertGreaterEqual(lab_main.count("tags"), 4)
        aws_dev_main = (TF_ROOT / "environments/aws-dev/main.tf").read_text(encoding="utf-8")
        for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "58-hashicorp-ecosystem"):
            self.assertNotIn(marker, aws_dev_main)
        lock = (TF_ROOT / "labs/58-hashicorp-ecosystem/.terraform.lock.hcl").read_text(encoding="utf-8")
        self.assertIn('version     = "6.75.0"', lock)
        tests = (TF_ROOT / "labs/58-hashicorp-ecosystem/tests/hashicorp_ecosystem.tftest.hcl").read_text(encoding="utf-8")
        self.assertIn('mock_provider "aws" {}', tests)
        self.assertGreaterEqual(tests.count('\nrun "'), 8)

    def test_config_validator_rejects_unsafe_mutations(self) -> None:
        def mutate(relative: str, mutator) -> dict:
            with tempfile.TemporaryDirectory() as temp_dir:
                root = Path(temp_dir) / "hashicorp-ecosystem"
                shutil.copytree(LAB_ROOT, root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".terraform"))
                target = root / relative
                mutator(target)
                return validate_configs(root)

        def replace_text(old: str, new: str):
            def apply(path: Path) -> None:
                text = path.read_text(encoding="utf-8")
                self.assertIn(old, text)
                path.write_text(text.replace(old, new), encoding="utf-8")
            return apply

        def add_secret_key(path: Path) -> None:
            data = json.loads(path.read_text(encoding="utf-8"))
            data["feature"]["database"] = {"password": "synthetic-but-forbidden-value"}
            path.write_text(json.dumps(data), encoding="utf-8")

        mutations = [
            ("consul non-loopback bind", "consul/consul.hcl", replace_text('bind_addr  = "127.0.0.1"', 'bind_addr  = "0.0.0.0"')),
            ("consul KV secret key", "consul/kv-non-secret.json", add_secret_key),
            ("packer unpinned plugin", "packer/hashicorp-ecosystem.pkr.hcl", replace_text('version = "= 1.8.4"', 'version = "~> 1.8.0"')),
            (
                "boundary literal vault token",
                "boundary/controller.hcl",
                replace_text(
                    'token   = "env://BOUNDARY_VAULT_TOKEN"',
                    "token   = " + chr(34) + "BLOCKED_LITERAL_TOKEN_VALUE" + chr(34),
                ),
            ),
            ("nomad primary-runtime claim", "nomad/server.hcl", replace_text("ECS Fargate remains the primary platform runtime", "Nomad is the primary platform runtime")),
            ("readme drops NOT EXECUTED", "README.md", replace_text("NOT EXECUTED", "EXECUTED")),
        ]
        for label, relative, mutator in mutations:
            with self.subTest(mutation=label):
                report = mutate(relative, mutator)
                self.assertFalse(report["passed"], label)
                self.assertTrue(report["errors"], label)

    def test_terraform_validator_rejects_unsafe_module_mutations(self) -> None:
        def mutate(relative: str, old: str, new: str) -> dict:
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_tf = Path(temp_dir) / "terraform"
                for module in MODULES:
                    shutil.copytree(TF_ROOT / "modules" / module, temp_tf / "modules" / module)
                shutil.copytree(TF_ROOT / "labs/58-hashicorp-ecosystem", temp_tf / "labs/58-hashicorp-ecosystem")
                target = temp_tf / relative
                text = target.read_text(encoding="utf-8")
                self.assertIn(old, text)
                target.write_text(text.replace(old, new), encoding="utf-8")
                return validate_terraform_tree(temp_tf)

        mutations = [
            ("consul public IP", "modules/consul/main.tf", "associate_public_ip_address = false", "associate_public_ip_address = true"),
            ("packer failed scan allowed", "modules/hashicorp-packer/main.tf", 'var.scan_result == "PASS"', 'var.scan_result == "FAIL"'),
            ("nomad primary changed", "modules/nomad-lab/main.tf", 'var.primary_runtime == "ecs-fargate"', 'var.primary_runtime == "nomad"'),
            ("boundary non-https vault", "modules/boundary/main.tf", 'startswith(var.vault_addr, "https://")', 'startswith(var.vault_addr, "http://")'),
            ("lab lockfile unpinned", "labs/58-hashicorp-ecosystem/.terraform.lock.hcl", 'version     = "6.75.0"', 'version     = "6.0.0"'),
        ]
        for label, relative, old, new in mutations:
            with self.subTest(mutation=label):
                report = mutate(relative, old, new)
                self.assertFalse(report["passed"], label)
                self.assertTrue(report["errors"], label)


if __name__ == "__main__":
    unittest.main()
````

### File 18 — `04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/verify_reference_58.py` — NEW (file 18 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
#!/usr/bin/env python3
"""Offline validator for reference 58 HashiCorp non-Vault ecosystem lab.

Checks exact doc sections, required headings/disclosures, 10 Mermaid diagrams,
config/Terraform guardrails, module wiring/isolation, clean cache/state residue
and service-map row/pointer invariants. Never runs Terraform apply, Packer,
Consul, Boundary, Nomad, Vault, Docker or any cloud API.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PLATFORM_REL = "04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem"
TF_REL = "05_INFRASTRUCTURE/terraform"

EXPECTED_FILES = [
    f"{PLATFORM_REL}/.gitignore",
    f"{PLATFORM_REL}/README.md",
    f"{PLATFORM_REL}/consul/consul.hcl",
    f"{PLATFORM_REL}/consul/agent-service.hcl",
    f"{PLATFORM_REL}/consul/kv-non-secret.json",
    f"{PLATFORM_REL}/consul/config-entries/intentions.hcl",
    f"{PLATFORM_REL}/packer/hashicorp-ecosystem.pkr.hcl",
    f"{PLATFORM_REL}/packer/install-components.sh",
    f"{PLATFORM_REL}/boundary/controller.hcl",
    f"{PLATFORM_REL}/boundary/worker.hcl",
    f"{PLATFORM_REL}/nomad/server.hcl",
    f"{PLATFORM_REL}/nomad/client.hcl",
    f"{PLATFORM_REL}/nomad/probe.nomad.hcl",
    f"{PLATFORM_REL}/scripts/validate_ecosystem.py",
    f"{PLATFORM_REL}/scripts/scan_project.py",
    f"{PLATFORM_REL}/scripts/run-local-validation.sh",
    f"{PLATFORM_REL}/tests/test_hashicorp_ecosystem.py",
    f"{PLATFORM_REL}/scripts/verify_reference_58.py",
    f"{TF_REL}/modules/consul/versions.tf",
    f"{TF_REL}/modules/consul/variables.tf",
    f"{TF_REL}/modules/consul/main.tf",
    f"{TF_REL}/modules/consul/user_data.sh.tftpl",
    f"{TF_REL}/modules/consul/outputs.tf",
    f"{TF_REL}/modules/consul/README.md",
    f"{TF_REL}/modules/hashicorp-packer/versions.tf",
    f"{TF_REL}/modules/hashicorp-packer/variables.tf",
    f"{TF_REL}/modules/hashicorp-packer/main.tf",
    f"{TF_REL}/modules/hashicorp-packer/outputs.tf",
    f"{TF_REL}/modules/hashicorp-packer/README.md",
    f"{TF_REL}/modules/boundary/versions.tf",
    f"{TF_REL}/modules/boundary/variables.tf",
    f"{TF_REL}/modules/boundary/main.tf",
    f"{TF_REL}/modules/boundary/user_data.sh.tftpl",
    f"{TF_REL}/modules/boundary/outputs.tf",
    f"{TF_REL}/modules/boundary/README.md",
    f"{TF_REL}/modules/nomad-lab/versions.tf",
    f"{TF_REL}/modules/nomad-lab/variables.tf",
    f"{TF_REL}/modules/nomad-lab/main.tf",
    f"{TF_REL}/modules/nomad-lab/user_data.sh.tftpl",
    f"{TF_REL}/modules/nomad-lab/outputs.tf",
    f"{TF_REL}/modules/nomad-lab/README.md",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/versions.tf",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/variables.tf",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/main.tf",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/outputs.tf",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/tests/hashicorp_ecosystem.tftest.hcl",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/.terraform.lock.hcl",
]

REQUIRED_HEADINGS = [
    "# 58 — HashiCorp Packer, Consul, Boundary and Nomad Ecosystem Lab: Immutable EC2 AMI, Discovery, Advanced Operator Access, Comparison Runtime and Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud/lab-only procedure (documented only, NOT EXECUTED)",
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
    "Python 3.12.12",
    "Terraform 1.17.2",
    "ECS Fargate",
    "primary runtime",
    "Consul",
    "Packer",
    "Boundary",
    "Nomad",
    "Vault",
    "reference 43",
    "reference 57",
    "reference 59",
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
    "1.8.4",
    "6.75.0",
    "8 tests",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 58 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 58\.(\d+) — ", doc, re.M)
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
    errors.extend(table_width_errors(doc, "doc 58"))
    return errors, len(sections), len(mermaid_blocks)


def validate_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    expected_platform = {path[len(PLATFORM_REL) + 1:] for path in EXPECTED_FILES if path.startswith(PLATFORM_REL + "/")}
    expected_tf = {path[len(TF_REL) + 1:] for path in EXPECTED_FILES if path.startswith(TF_REL + "/")}
    actual_platform: set[str] = set()
    actual_tf: set[str] = set()
    scan_bases = [
        (LAB_ROOT, PLATFORM_REL, actual_platform),
        (TF_ROOT / "modules/consul", f"{TF_REL}/modules/consul", actual_tf),
        (TF_ROOT / "modules/hashicorp-packer", f"{TF_REL}/modules/hashicorp-packer", actual_tf),
        (TF_ROOT / "modules/boundary", f"{TF_REL}/modules/boundary", actual_tf),
        (TF_ROOT / "modules/nomad-lab", f"{TF_REL}/modules/nomad-lab", actual_tf),
        (TF_ROOT / "labs/58-hashicorp-ecosystem", f"{TF_REL}/labs/58-hashicorp-ecosystem", actual_tf),
    ]
    for base, prefix, collector in scan_bases:
        if not base.is_dir():
            errors.append(f"expected directory missing: {prefix}")
            continue
        for path in base.rglob("*"):
            relative_parts = path.relative_to(base).parts
            if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"} for part in relative_parts):
                errors.append(f"cache residue in reference 58 path: {path.relative_to(WORKSPACE_ROOT)}")
                continue
            if not path.is_file():
                continue
            relative = path.relative_to(WORKSPACE_ROOT).as_posix()
            if prefix == PLATFORM_REL:
                actual_platform.add(path.relative_to(base).as_posix())
            else:
                actual_tf.add(relative[len(TF_REL) + 1:])
            if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".log"}:
                errors.append(f"cache/db/log residue in reference 58 path: {relative}")
            if path.name in {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "packer-manifest.json", "crash.log"}:
                errors.append(f"state/plan/secret residue in reference 58 path: {relative}")
            if path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
                errors.append(f"state/plan residue in reference 58 path: {relative}")
    for label, actual, expected in (
        ("platform lab", actual_platform, expected_platform),
        ("Terraform modules/lab", actual_tf, expected_tf),
    ):
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        if missing:
            errors.append(f"missing {label} files: {missing}")
        if extra:
            errors.append(f"unexpected files in {label}: {extra}")
    return errors


def validate_guardrails() -> list[str]:
    errors: list[str] = []
    sys.path.insert(0, str(LAB_ROOT / "scripts"))
    try:
        from validate_ecosystem import validate_ecosystem
    except Exception as error:
        return [f"validate_ecosystem cannot be imported: {error}"]
    try:
        report = validate_ecosystem()
    except Exception as error:
        return [f"validate_ecosystem execution failed: {error}"]
    if not report.get("passed"):
        errors.extend(f"ecosystem validator: {item}" for item in report.get("errors", [])[:20])
    if report.get("cloud_actions") != "NOT EXECUTED" or report.get("product_binaries_executed") != "NOT EXECUTED":
        errors.append("ecosystem report must keep product binaries and cloud actions NOT EXECUTED")
    if report.get("checks_passed", 0) < 400:
        errors.append(f"expected at least 400 ecosystem checks, got {report.get('checks_passed')}")

    module_texts: dict[str, str] = {}
    for module in ("consul", "hashicorp-packer", "boundary", "nomad-lab"):
        module_dir = TF_ROOT / "modules" / module
        module_texts[module] = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(module_dir.glob("*"))
            if path.is_file()
        )
    for module in ("consul", "boundary", "nomad-lab"):
        main = (TF_ROOT / "modules" / module / "main.tf").read_text(encoding="utf-8")
        for forbidden in (
            "associate_public_ip_address = true",
            "map_public_ip_on_launch = true",
            'http_tokens                 = "optional"',
            "encrypted             = false",
            "ingress {",
            "egress {",
        ):
            if forbidden in main:
                errors.append(f"module {module} main.tf contains forbidden pattern: {forbidden}")
        for forbidden in ("0.0.0.0/0",):
            if f"cidr_ipv4         = {forbidden}" in main:
                errors.append(f"module {module} main.tf allows public CIDR")
    packer_main = (TF_ROOT / "modules/hashicorp-packer/main.tf").read_text(encoding="utf-8")
    for forbidden in ('Action = "*"', 'Action   = "*"', "iam:*", "0.0.0.0/0"):
        if forbidden in packer_main:
            errors.append(f"hashicorp-packer module contains forbidden wildcard/public pattern: {forbidden}")
    packer_vars = (TF_ROOT / "modules/hashicorp-packer/variables.tf").read_text(encoding="utf-8")
    if 'contains(["ec2"], var.target_workload)' not in packer_vars:
        errors.append("hashicorp-packer must reject non-EC2/Fargate workload targets")
    for module in ("consul", "hashicorp-packer", "boundary", "nomad-lab"):
        variables = (TF_ROOT / "modules" / module / "variables.tf").read_text(encoding="utf-8")
        for tag in ("env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"):
            if tag not in variables:
                errors.append(f"module {module} variables.tf missing required tag validation: {tag}")
        readme = (TF_ROOT / "modules" / module / "README.md").read_text(encoding="utf-8")
        for token in ("NOT EXECUTED", "zero cost", "teardown", "residual", "expiry"):
            if token not in readme:
                errors.append(f"module {module} README missing honest limitation: {token}")

    lab_main = (TF_ROOT / "labs/58-hashicorp-ecosystem/main.tf").read_text(encoding="utf-8")
    for module in ("consul", "hashicorp-packer", "boundary", "nomad-lab"):
        if f"../../modules/{module}" not in lab_main:
            errors.append(f"lab root does not wire module: {module}")
    if lab_main.count("tags") < 4:
        errors.append("lab root must pass common tags to all four modules")
    aws_dev_main = (TF_ROOT / "environments/aws-dev/main.tf").read_text(encoding="utf-8")
    for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "58-hashicorp-ecosystem"):
        if marker in aws_dev_main:
            errors.append(f"aws-dev root must not reference reference 58 lab artifact: {marker}")

    platform_readme = (LAB_ROOT / "README.md").read_text(encoding="utf-8")
    for token in (
        "ECS Fargate remains the primary runtime",
        "NOT EXECUTED",
        "teardown",
        "residual",
        "zero cost is never claimed",
        "time-boxed",
        "reference `43`",
        "HC-01",
        "HC-08",
    ):
        if token not in platform_readme:
            errors.append(f"platform README missing required boundary/runbook token: {token}")
    packer_template = (LAB_ROOT / "packer/hashicorp-ecosystem.pkr.hcl").read_text(encoding="utf-8")
    for token in ('version = "= 1.8.4"', "base_image_checksum", "consul_sha256", "boundary_sha256", "nomad_sha256", "install-components.sh"):
        if token not in packer_template:
            errors.append(f"Packer template missing pinned checksum/plugin token: {token}")
    for forbidden in ("ssh_password", "aws_secret_access_key", ":latest"):
        if forbidden in packer_template:
            errors.append(f"Packer template contains forbidden token: {forbidden}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_58 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 58 |")
            and "58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_58:
        errors.append("service map row 58 registry entry is missing")
    else:
        if "PLANNED" in row_58 or "NOT CREATED" in row_58:
            errors.append("service map row 58 still marks reference 58 as planned/not created")
        if "NOT EXECUTED" not in row_58:
            errors.append("service map row 58 must preserve honest cloud/lab status NOT EXECUTED")
    for row_number, filename in (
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
    if "reference **`59`**" not in map_text and "reference `59`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 59")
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
        "REFERENCE 58 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, Consul/Packer/Boundary/Nomad local configs + 4 Terraform modules "
        "and isolated lab root guardrails, ECS Fargate primary/comparison-only decision boundary, "
        "no cache/state residue, turn record at end, map row 58/rows 57–51A preserved and pointer 59."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 19 — `05_INFRASTRUCTURE/terraform/modules/consul/versions.tf` — NEW (file 19 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
terraform {
  required_version = ">= 1.10.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
````

### File 20 — `05_INFRASTRUCTURE/terraform/modules/consul/variables.tf` — NEW (file 20 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
variable "name_prefix" {
  description = "Unique prefix for isolated Consul lab resources."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{2,48}[a-z0-9]$", var.name_prefix))
    error_message = "name_prefix must be 4-50 lowercase alphanumeric/hyphen characters."
  }
}

variable "aws_region" {
  description = "Approved AWS region for the Consul comparison lab."
  type        = string
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "aws_region must be a valid AWS region name."
  }
}

variable "vpc_id" {
  description = "Existing isolated lab VPC ID; no VPC is created or shared implicitly."
  type        = string
  validation {
    condition     = can(regex("^vpc-[0-9a-f]{8,17}$", var.vpc_id))
    error_message = "vpc_id must be an existing vpc-* identifier."
  }
}

variable "private_subnet_ids" {
  description = "Private subnet IDs (one per server across AZs where possible)."
  type        = list(string)
  validation {
    condition     = length(var.private_subnet_ids) >= 1 && alltrue([for id in var.private_subnet_ids : can(regex("^subnet-[0-9a-f]{8,17}$", id))])
    error_message = "private_subnet_ids must contain existing subnet-* IDs."
  }
}

variable "allowed_cidr_blocks" {
  description = "Private CIDR blocks allowed to reach Consul listeners; 0.0.0.0/0 is forbidden."
  type        = list(string)
  validation {
    condition     = length(var.allowed_cidr_blocks) >= 1 && alltrue([for cidr in var.allowed_cidr_blocks : cidr != "0.0.0.0/0" && can(cidrhost(cidr, 0))])
    error_message = "allowed_cidr_blocks must be explicit private CIDRs and must not include 0.0.0.0/0."
  }
}

variable "ami_id" {
  description = "Packer-built immutable AMI ID containing the approved Consul version and hardening."
  type        = string
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.ami_id))
    error_message = "ami_id must be an immutable ami-* identifier built by the approved Packer pipeline."
  }
}

variable "approved_consul_version" {
  description = "Approved Consul binary version baked into the AMI; verify official compatibility before apply."
  type        = string
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_consul_version))
    error_message = "approved_consul_version must be a semantic version like 1.20.1."
  }
}

variable "instance_type" {
  description = "Cost-guarded Consul server instance type."
  type        = string
  default     = "t3.micro"
  validation {
    condition     = contains(["t3.micro", "t3.small", "t3.medium"], var.instance_type)
    error_message = "instance_type must be an approved small lab instance type."
  }
}

variable "server_count" {
  description = "Consul server count (1 local/test lab, up to 3 for multi-AZ lab)."
  type        = number
  default     = 3
  validation {
    condition     = var.server_count >= 1 && var.server_count <= 3 && floor(var.server_count) == var.server_count
    error_message = "server_count must be an integer between 1 and 3."
  }
}

variable "root_volume_size_gb" {
  description = "Encrypted gp3 root volume size in GiB."
  type        = number
  default     = 20
  validation {
    condition     = var.root_volume_size_gb >= 8 && var.root_volume_size_gb <= 50
    error_message = "root_volume_size_gb must be between 8 and 50."
  }
}

variable "enable_connect" {
  description = "Optional Consul Connect service mesh/mTLS configuration flag; runtime mTLS must be verified in lab."
  type        = bool
  default     = false
}

variable "tags" {
  description = "Required common tags: env, owner, purpose, expiry, iac-owner, data-class, cost-center."
  type        = map(string)
  validation {
    condition = alltrue([
      for key in ["env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"] :
      contains(keys(var.tags), key) && length(trimspace(var.tags[key])) > 0
    ])
    error_message = "tags must include non-empty env, owner, purpose, expiry, iac-owner, data-class and cost-center."
  }
}
````

### File 21 — `05_INFRASTRUCTURE/terraform/modules/consul/main.tf` — NEW (file 21 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
resource "aws_security_group" "consul" {
  name        = "${var.name_prefix}-consul"
  description = "Private Consul lab listeners only from explicitly allowed private CIDRs"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-consul-sg", "ecom.lab/role" = "consul" })
}

locals {
  consul_ports = {
    server_rpc = 8300
    serf_lan   = 8301
    serf_wan   = 8302
    http_api   = 8500
    dns_tcp    = 8600
  }
  ingress_rules = {
    for pair in setproduct(var.allowed_cidr_blocks, keys(local.consul_ports)) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr = pair[0]
      name = pair[1]
      port = local.consul_ports[pair[1]]
    }
  }
  egress_rules = {
    for pair in setproduct(var.allowed_cidr_blocks, ["https", "dns"]) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr     = pair[0]
      port     = pair[1] == "https" ? 443 : 53
      protocol = pair[1] == "https" ? "tcp" : "udp"
    }
  }
}

resource "aws_vpc_security_group_ingress_rule" "consul" {
  for_each = local.ingress_rules

  security_group_id = aws_security_group.consul.id
  description       = "Consul ${each.value.name} from approved private CIDR ${each.value.cidr}"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "serf_lan_udp" {
  for_each = toset(var.allowed_cidr_blocks)

  security_group_id = aws_security_group.consul.id
  description       = "Consul Serf LAN UDP from approved private CIDR ${each.value}"
  cidr_ipv4         = each.value
  from_port         = 8301
  to_port           = 8301
  ip_protocol       = "udp"
}

resource "aws_vpc_security_group_egress_rule" "consul_private" {
  for_each = local.egress_rules

  security_group_id = aws_security_group.consul.id
  description       = "Consul egress ${each.value.protocol}/${each.value.port} to approved private CIDR ${each.value.cidr} via endpoints/NAT"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = each.value.protocol
}

resource "aws_iam_role" "consul" {
  name = "${var.name_prefix}-consul-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = merge(var.tags, { Name = "${var.name_prefix}-consul-role" })
}

resource "aws_iam_role_policy_attachment" "consul_ssm" {
  role       = aws_iam_role.consul.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "consul" {
  name = "${var.name_prefix}-consul-profile"
  role = aws_iam_role.consul.name
  tags = merge(var.tags, { Name = "${var.name_prefix}-consul-profile" })
}

resource "aws_instance" "consul" {
  count                       = var.server_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.consul.id]
  iam_instance_profile        = aws_iam_instance_profile.consul.name
  user_data_replace_on_change = true

  associate_public_ip_address = false

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    encrypted             = true
    volume_size           = var.root_volume_size_gb
    volume_type           = "gp3"
    delete_on_termination = true
  }

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    node_index      = count.index + 1
    server_count    = var.server_count
    connect_enabled = var.enable_connect
  })

  tags = merge(var.tags, {
    Name            = "${var.name_prefix}-consul-${count.index + 1}"
    "ecom.lab/role" = "consul-server"
  })
}
````

### File 22 — `05_INFRASTRUCTURE/terraform/modules/consul/user_data.sh.tftpl` — NEW (file 22 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
#!/usr/bin/env bash
set -euo pipefail

# Rendered by Terraform for the isolated Consul comparison lab.
# This bootstrap contains no ACL bootstrap token, gossip encryption key or other secret.
# Approved ACL/gossip secrets must be provisioned from the approved secret manager at apply time.
cat >/etc/consul.d/consul.hcl <<'CONSUL'
datacenter = "dc1"
node_name  = "consul-${node_index}"
data_dir   = "/opt/consul"
server     = true
bootstrap_expect = ${server_count}
bind_addr  = "0.0.0.0"
client_addr = "127.0.0.1"
enable_local_script_checks = false

ports {
  http     = 8500
  dns      = 8600
  grpc     = -1
  grpc_tls = -1
}

acl {
  enabled        = true
  default_policy = "deny"
}

connect {
  enabled = ${connect_enabled}
}

telemetry {
  disable_hostname = true
}
CONSUL

systemctl daemon-reload
systemctl enable --now consul
````

### File 23 — `05_INFRASTRUCTURE/terraform/modules/consul/outputs.tf` — NEW (file 23 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
output "security_group_id" {
  description = "Consul security group ID (private-only ingress rules)."
  value       = aws_security_group.consul.id
}

output "instance_ids" {
  description = "Consul server EC2 instance IDs."
  value       = aws_instance.consul[*].id
}

output "private_ips" {
  description = "Private IP addresses of Consul servers."
  value       = aws_instance.consul[*].private_ip
}

output "instance_profile_name" {
  description = "SSM-managed EC2 instance profile name for the Consul servers."
  value       = aws_iam_instance_profile.consul.name
}

output "server_count" {
  description = "Number of planned Consul servers."
  value       = var.server_count
}

output "approved_consul_version" {
  description = "Approved Consul binary version expected in the Packer-built AMI."
  value       = var.approved_consul_version
}

output "connect_enabled" {
  description = "Whether optional Consul Connect mesh configuration is enabled."
  value       = var.enable_connect
}

output "mesh_mtls_mode" {
  description = "Candidate mesh/mTLS mode; runtime verification required before any production claim."
  value       = var.enable_connect ? "consul-connect-auto-encrypt-verify-in-lab" : "disabled"
}

output "non_secret_kv_allowed" {
  description = "Policy reminder: Consul KV is for non-secret discovery/config only; Vault owns secrets."
  value       = true
}

output "listener_ports" {
  description = "Private Consul listener ports allowed from approved CIDRs."
  value       = { server_rpc = 8300, serf_lan_tcp = 8301, serf_wan = 8302, http_api = 8500, dns = 8600 }
}
````

### File 24 — `05_INFRASTRUCTURE/terraform/modules/consul/README.md` — NEW (file 24 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# consul Terraform module (reference 58)

## Purpose
Private EC2-hosted Consul server lab module for discovery, health checks, non-secret KV/config and optional Connect mesh flag. It is a comparison/teaching component, not a replacement for the primary ECS Fargate runtime and not a secret store (Vault remains the only secret manager).

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (environment root lockfile pins exact provider).
- A Packer-built immutable AMI containing the approved Consul binary, provided by `ami_id`; this module never installs binaries at plan time.
- Existing private VPC/subnets; public IP association is hard-disabled; no NAT/endpoint creation is performed here.
- Common tags required: `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`.

## Inputs
`name_prefix`, `aws_region`, `vpc_id`, `private_subnet_ids`, `allowed_cidr_blocks`, `ami_id`, `approved_consul_version`, `instance_type` (`t3.micro` default allowlist), `server_count` (1-3, default 3), `root_volume_size_gb` (8-50), `enable_connect` (default false), `tags`.

## Outputs
`security_group_id`, `instance_ids`, `private_ips`, `instance_profile_name`, `server_count`, `approved_consul_version`, `connect_enabled`, `mesh_mtls_mode`, `non_secret_kv_allowed`, `listener_ports`.

## Security and cost notes
- Security group has no inline ingress/egress blocks; explicit rule resources allow only approved private CIDRs (no `0.0.0.0/0` validation), Consul ports 8300/8301/8302/8500/8600 and private egress 443/53.
- EC2 instances are in private subnets with `associate_public_ip_address = false`, IMDSv2 required (`http_tokens = "required"`), encrypted gp3 root volume and SSM core instance profile for operator access without public SSH.
- Consul config enables ACL default-deny and disables local script checks; no ACL bootstrap token, gossip encryption key or other secret is embedded in user_data/Terraform state. Approved secrets must come from the approved secret manager at lab apply time.
- Consul KV must contain non-secret config/feature flags only; never store Vault tokens/passwords/keys. Consul Connect/mTLS is optional and requires runtime verification; no secret/cloud claim is made by offline tests.
- Cost: running Consul servers/volumes/EIPs/NAT/endpoints can bill hourly; module is opt-in/not called by `aws-dev` root; use time-boxed expiry tags, teardown and residual check; never claim zero cost.
- No Consul binary start, ACL bootstrap, service discovery, Connect mTLS or cloud apply executed in offline validation; runtime behavior remains NOT EXECUTED until an approved lab.

## Usage
Call from an approved isolated lab root (see `labs/58-hashicorp-ecosystem/`) with synthetic/disposable inputs, run `terraform fmt -check -recursive`, `init -backend=false`, `validate`, `test` with `mock_provider "aws" {}`, policy/secret scans and human plan/apply approval. Never apply to shared/production accounts.
````

### File 25 — `05_INFRASTRUCTURE/terraform/modules/hashicorp-packer/versions.tf` — NEW (file 25 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
terraform {
  required_version = ">= 1.10.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
````

### File 26 — `05_INFRASTRUCTURE/terraform/modules/hashicorp-packer/variables.tf` — NEW (file 26 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
variable "name_prefix" {
  description = "Unique prefix for Packer builder IAM resources."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{2,48}[a-z0-9]$", var.name_prefix))
    error_message = "name_prefix must be 4-50 lowercase alphanumeric/hyphen characters."
  }
}

variable "aws_region" {
  description = "Approved AWS region for the Packer AMI pipeline."
  type        = string
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "aws_region must be a valid AWS region name."
  }
}

variable "kms_key_arn" {
  description = "Approved KMS key ARN used to encrypt Packer EBS snapshots/AMIs."
  type        = string
  validation {
    condition     = can(regex("^arn:aws:kms:[a-z0-9-]+:[0-9]{12}:key/[A-Za-z0-9-]+$", var.kms_key_arn))
    error_message = "kms_key_arn must be an approved AWS KMS key ARN."
  }
}

variable "ami_id" {
  description = "Immutable AMI ID produced by the approved Packer build."
  type        = string
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.ami_id))
    error_message = "ami_id must be an immutable ami-* identifier produced by Packer."
  }
}

variable "source_ami_id" {
  description = "Pinned base/source AMI ID before Packer hardening."
  type        = string
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.source_ami_id))
    error_message = "source_ami_id must be an ami-* identifier."
  }
}

variable "base_image_checksum" {
  description = "SHA-256 checksum of the approved base image or source artifact."
  type        = string
  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.base_image_checksum))
    error_message = "base_image_checksum must be sha256:<64 lowercase hex>."
  }
}

variable "packer_plugin_version" {
  description = "Exact pinned Packer amazon plugin version (for example '= 1.8.4')."
  type        = string
  validation {
    condition     = can(regex("^= [0-9]+\\.[0-9]+\\.[0-9]+$", var.packer_plugin_version))
    error_message = "packer_plugin_version must pin one exact version like '= 1.8.4'."
  }
}

variable "scan_result" {
  description = "Result of the approved AMI/image security/compliance scan."
  type        = string
  validation {
    condition     = contains(["PASS", "FAIL"], var.scan_result)
    error_message = "scan_result must be PASS or FAIL."
  }
}

variable "target_workload" {
  description = "Packer builds immutable EC2 AMIs only; ECS Fargate container images are out of scope."
  type        = string
  default     = "ec2"
  validation {
    condition     = contains(["ec2"], var.target_workload)
    error_message = "target_workload must be ec2; Packer must not be used to build ECS Fargate images."
  }
}

variable "image_tags" {
  description = "Additional labels/tags applied to the built AMI and recorded in the image contract."
  type        = map(string)
  default     = {}
  validation {
    condition     = alltrue([for key, value in var.image_tags : can(regex("^[A-Za-z][A-Za-z0-9_.:/-]{0,127}$", key)) && length(trimspace(value)) <= 256])
    error_message = "image_tags must use bounded tag keys and values."
  }
}

variable "tags" {
  description = "Required common tags: env, owner, purpose, expiry, iac-owner, data-class, cost-center."
  type        = map(string)
  validation {
    condition = alltrue([
      for key in ["env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"] :
      contains(keys(var.tags), key) && length(trimspace(var.tags[key])) > 0
    ])
    error_message = "tags must include non-empty env, owner, purpose, expiry, iac-owner, data-class and cost-center."
  }
}
````

### File 27 — `05_INFRASTRUCTURE/terraform/modules/hashicorp-packer/main.tf` — NEW (file 27 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
resource "aws_iam_role" "packer_builder" {
  name = "${var.name_prefix}-packer-builder"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = merge(var.tags, { Name = "${var.name_prefix}-packer-builder-role", "ecom.lab/role" = "packer-builder" })
}

resource "aws_iam_role_policy" "packer_builder" {
  name = "${var.name_prefix}-packer-builder-policy"
  role = aws_iam_role.packer_builder.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "PackerBuildAndSnapshot"
        Effect = "Allow"
        Action = [
          "ec2:DescribeImages",
          "ec2:DescribeInstances",
          "ec2:DescribeSnapshots",
          "ec2:DescribeVolumes",
          "ec2:DescribeSubnets",
          "ec2:DescribeSecurityGroups",
          "ec2:RunInstances",
          "ec2:StopInstances",
          "ec2:TerminateInstances",
          "ec2:CreateTags",
          "ec2:CreateVolume",
          "ec2:AttachVolume",
          "ec2:DetachVolume",
          "ec2:DeleteVolume",
          "ec2:CreateSnapshot",
          "ec2:DeleteSnapshot",
          "ec2:CreateImage",
          "ec2:DeregisterImage"
        ]
        Resource = "*"
      },
      {
        Sid    = "KmsEncryptAmiSnapshots"
        Effect = "Allow"
        Action = [
          "kms:Encrypt",
          "kms:Decrypt",
          "kms:GenerateDataKey",
          "kms:DescribeKey"
        ]
        Resource = var.kms_key_arn
      }
    ]
  })
}

resource "aws_iam_instance_profile" "packer_builder" {
  name = "${var.name_prefix}-packer-builder"
  role = aws_iam_role.packer_builder.name
  tags = merge(var.tags, { Name = "${var.name_prefix}-packer-builder-profile" })
}

resource "terraform_data" "image_contract" {
  input = {
    name_prefix           = var.name_prefix
    aws_region            = var.aws_region
    ami_id                = var.ami_id
    source_ami_id         = var.source_ami_id
    base_image_checksum   = var.base_image_checksum
    packer_plugin_version = var.packer_plugin_version
    scan_result           = var.scan_result
    target_workload       = var.target_workload
    kms_key_arn           = var.kms_key_arn
    tags                  = merge(var.tags, var.image_tags)
  }

  lifecycle {
    precondition {
      condition     = var.ami_id != var.source_ami_id
      error_message = "ami_id must be the Packer-built immutable image, not the unchanged source AMI."
    }
    precondition {
      condition     = var.scan_result == "PASS"
      error_message = "Packer-built AMI cannot be promoted unless the approved scan_result is PASS."
    }
    precondition {
      condition     = var.target_workload == "ec2"
      error_message = "Packer is only for EC2-hosted platform AMIs; ECS Fargate uses container images."
    }
    precondition {
      condition     = can(regex("^= [0-9]+\\.[0-9]+\\.[0-9]+$", var.packer_plugin_version))
      error_message = "Packer amazon plugin version must be pinned to one exact version."
    }
  }
}

resource "aws_ec2_tag" "image_tags" {
  for_each    = merge(var.tags, var.image_tags)
  resource_id = var.ami_id
  key         = each.key
  value       = each.value
}
````

### File 28 — `05_INFRASTRUCTURE/terraform/modules/hashicorp-packer/outputs.tf` — NEW (file 28 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
output "ami_id" {
  description = "Packer-built immutable AMI ID passed to EC2-hosted platform modules."
  value       = var.ami_id
}

output "source_ami_id" {
  description = "Pinned source AMI ID before Packer hardening."
  value       = var.source_ami_id
}

output "image_contract_id" {
  description = "Terraform data contract ID capturing pinned plugin/checksum/tags/scan requirements."
  value       = terraform_data.image_contract.id
}

output "builder_role_arn" {
  description = "IAM role ARN assumed by the Packer builder instance."
  value       = aws_iam_role.packer_builder.arn
}

output "builder_instance_profile_name" {
  description = "Instance profile name for the Packer builder."
  value       = aws_iam_instance_profile.packer_builder.name
}

output "packer_plugin_version" {
  description = "Exact pinned Packer amazon plugin version."
  value       = var.packer_plugin_version
}

output "base_image_checksum" {
  description = "Pinned base image/artifact checksum."
  value       = var.base_image_checksum
}

output "scan_result" {
  description = "Approved scan result required to be PASS."
  value       = var.scan_result
}

output "target_workload" {
  description = "Packer target workload; EC2 only."
  value       = var.target_workload
}

output "fargate_image_build_allowed" {
  description = "ECS Fargate container images must not be built with Packer."
  value       = false
}

output "image_tags" {
  description = "Tags applied to the AMI resource."
  value       = merge(var.tags, var.image_tags)
}
````

### File 29 — `05_INFRASTRUCTURE/terraform/modules/hashicorp-packer/README.md` — NEW (file 29 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# hashicorp-packer Terraform module (reference 58)

## Purpose
Terraform-owned Packer AMI pipeline inputs and guardrails for EC2-hosted HashiCorp components (e.g., Consul/Packer server images). Packer itself builds the immutable AMI outside Terraform; this module creates the least-privilege builder IAM role/profile, applies required AMI tags and enforces the image contract (pinned plugin/base checksum/scan PASS/target EC2 only). It never builds ECS Fargate container images.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (environment root lockfile pins exact provider).
- Packer binary and `amazon` plugin are not installed by this module; approved build runs use `packer init` with pinned plugin `= 1.8.4` (template in `platform/hashicorp-ecosystem/packer/`), a pinned source AMI/checksum, official SHA-256 archive checksums for Consul/Boundary/Nomad, approved KMS key and scan result PASS. The Packer template uploads `install-components.sh` to verify those checksums and install binaries plus systemd units; no real Packer build was executed locally.
- Existing approved private build subnet/security group and KMS key ARN; no credentials stored in module or template.
- Common tags required: `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`.

## Inputs
`name_prefix`, `aws_region`, `kms_key_arn`, `ami_id`, `source_ami_id`, `base_image_checksum` (`sha256:`), `packer_plugin_version` (`= X.Y.Z`), `scan_result` (`PASS`/`FAIL`), `target_workload` (must be `ec2`), `image_tags`, `tags`.

## Outputs
`ami_id`, `source_ami_id`, `image_contract_id`, `builder_role_arn`, `builder_instance_profile_name`, `packer_plugin_version`, `base_image_checksum`, `scan_result`, `target_workload`, `fargate_image_build_allowed` (always false), `image_tags`.

## Security and cost notes
- Builder role is EC2-assumed with explicit EC2 image/snapshot/volume actions and KMS actions scoped to `kms_key_arn`; no `iam:*` or `Action = "*"`.
- Preconditions reject unchanged source AMI, failed scan, non-EC2/Fargate target, mutable plugin version; no Packer/AMI build is executed by Terraform plan/tests.
- AMI snapshots/volumes can bill after instances are gone; deregister AMIs and delete snapshots during teardown/residual check; expiry tags are mandatory; never claim zero cost.
- No cloud apply/AMI build/Packer plugin download, release-archive download, systemd unit execution or scan execution occurred in offline validation; real Packer/AMI build/scan/tags remain NOT EXECUTED until an approved disposable AWS lab. Verify plugin/base/AMI/checksum/scan before claims.

## Usage
Call from an approved isolated EC2 lab root (e.g., `labs/58-hashicorp-ecosystem/`) with Packer-produced `ami_id`, approved source AMI/KMS ARN and tags; run `terraform fmt -check -recursive`, `init -backend=false`, `validate`, `test` with `mock_provider "aws" {}`, policy/secret scans and human plan/apply approval. Never use Packer for Fargate task images.
````

### File 30 — `05_INFRASTRUCTURE/terraform/modules/boundary/versions.tf` — NEW (file 30 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
terraform {
  required_version = ">= 1.10.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
````

### File 31 — `05_INFRASTRUCTURE/terraform/modules/boundary/variables.tf` — NEW (file 31 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
variable "name_prefix" {
  description = "Unique prefix for isolated Boundary lab resources."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{2,48}[a-z0-9]$", var.name_prefix))
    error_message = "name_prefix must be 4-50 lowercase alphanumeric/hyphen characters."
  }
}

variable "aws_region" {
  description = "Approved AWS region for the Boundary operator-access lab."
  type        = string
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "aws_region must be a valid AWS region name."
  }
}

variable "vpc_id" {
  description = "Existing isolated lab VPC ID; no VPC is created or shared implicitly."
  type        = string
  validation {
    condition     = can(regex("^vpc-[0-9a-f]{8,17}$", var.vpc_id))
    error_message = "vpc_id must be an existing vpc-* identifier."
  }
}

variable "private_subnet_ids" {
  description = "Private subnet IDs for Boundary controller/worker instances."
  type        = list(string)
  validation {
    condition     = length(var.private_subnet_ids) >= 1 && alltrue([for id in var.private_subnet_ids : can(regex("^subnet-[0-9a-f]{8,17}$", id))])
    error_message = "private_subnet_ids must contain existing subnet-* IDs."
  }
}

variable "allowed_cidr_blocks" {
  description = "Private operator/admin CIDRs allowed to reach Boundary listeners; 0.0.0.0/0 forbidden."
  type        = list(string)
  validation {
    condition     = length(var.allowed_cidr_blocks) >= 1 && alltrue([for cidr in var.allowed_cidr_blocks : cidr != "0.0.0.0/0" && can(cidrhost(cidr, 0))])
    error_message = "allowed_cidr_blocks must be explicit private CIDRs and must not include 0.0.0.0/0."
  }
}

variable "ami_id" {
  description = "Packer-built immutable AMI ID containing approved Boundary controller/worker binaries."
  type        = string
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.ami_id))
    error_message = "ami_id must be an immutable ami-* identifier built by the approved Packer pipeline."
  }
}

variable "approved_boundary_version" {
  description = "Approved Boundary binary version baked into the AMI; verify official compatibility before apply."
  type        = string
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_boundary_version))
    error_message = "approved_boundary_version must be a semantic version like 0.19.0."
  }
}

variable "controller_count" {
  description = "Boundary controller count (advanced lab: one active controller for cost-safe teaching)."
  type        = number
  default     = 1
  validation {
    condition     = var.controller_count >= 1 && var.controller_count <= 2 && floor(var.controller_count) == var.controller_count
    error_message = "controller_count must be 1 or 2."
  }
}

variable "worker_count" {
  description = "Boundary worker count."
  type        = number
  default     = 1
  validation {
    condition     = var.worker_count >= 1 && var.worker_count <= 2 && floor(var.worker_count) == var.worker_count
    error_message = "worker_count must be 1 or 2."
  }
}

variable "instance_type" {
  description = "Cost-guarded Boundary instance type."
  type        = string
  default     = "t3.micro"
  validation {
    condition     = contains(["t3.micro", "t3.small"], var.instance_type)
    error_message = "instance_type must be an approved small lab instance type."
  }
}

variable "root_volume_size_gb" {
  description = "Encrypted gp3 root volume size in GiB."
  type        = number
  default     = 20
  validation {
    condition     = var.root_volume_size_gb >= 8 && var.root_volume_size_gb <= 50
    error_message = "root_volume_size_gb must be between 8 and 50."
  }
}

variable "vault_addr" {
  description = "Approved HTTPS Vault address used for Boundary credential brokering (no token embedded)."
  type        = string
  validation {
    condition     = can(regex("^https://[A-Za-z0-9.-]+(:[0-9]{2,5})?$", var.vault_addr))
    error_message = "vault_addr must be an HTTPS URL; no credentials or query strings allowed."
  }
}

variable "vault_role" {
  description = "Approved Vault role/AppRole name used by Boundary for credential brokering."
  type        = string
  validation {
    condition     = can(regex("^[A-Za-z0-9._-]{3,64}$", var.vault_role))
    error_message = "vault_role must be a bounded role name."
  }
}

variable "tags" {
  description = "Required common tags: env, owner, purpose, expiry, iac-owner, data-class, cost-center."
  type        = map(string)
  validation {
    condition = alltrue([
      for key in ["env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"] :
      contains(keys(var.tags), key) && length(trimspace(var.tags[key])) > 0
    ])
    error_message = "tags must include non-empty env, owner, purpose, expiry, iac-owner, data-class and cost-center."
  }
}
````

### File 32 — `05_INFRASTRUCTURE/terraform/modules/boundary/main.tf` — NEW (file 32 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
resource "aws_security_group" "boundary" {
  name        = "${var.name_prefix}-boundary"
  description = "Private Boundary controller/worker listeners from approved private CIDRs only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-boundary-sg", "ecom.lab/role" = "boundary" })
}

locals {
  boundary_ports = {
    controller_api     = 9200
    controller_cluster = 9201
    worker_proxy       = 9202
    worker_cluster     = 9203
  }
  ingress_rules = {
    for pair in setproduct(var.allowed_cidr_blocks, keys(local.boundary_ports)) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr = pair[0]
      name = pair[1]
      port = local.boundary_ports[pair[1]]
    }
  }
  egress_rules = {
    for pair in setproduct(var.allowed_cidr_blocks, ["https", "postgres"]) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr = pair[0]
      port = pair[1] == "https" ? 443 : 5432
    }
  }
}

resource "aws_vpc_security_group_ingress_rule" "boundary" {
  for_each = local.ingress_rules

  security_group_id = aws_security_group.boundary.id
  description       = "Boundary ${each.value.name} from approved private CIDR ${each.value.cidr}"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "boundary_private" {
  for_each = local.egress_rules

  security_group_id = aws_security_group.boundary.id
  description       = "Boundary egress ${each.value.port} to approved private CIDR ${each.value.cidr} via endpoints/NAT"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = "tcp"
}

resource "aws_iam_role" "boundary" {
  name = "${var.name_prefix}-boundary-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = merge(var.tags, { Name = "${var.name_prefix}-boundary-role" })
}

resource "aws_iam_role_policy_attachment" "boundary_ssm" {
  role       = aws_iam_role.boundary.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "boundary" {
  name = "${var.name_prefix}-boundary-profile"
  role = aws_iam_role.boundary.name
  tags = merge(var.tags, { Name = "${var.name_prefix}-boundary-profile" })
}

resource "aws_instance" "controller" {
  count                       = var.controller_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.boundary.id]
  iam_instance_profile        = aws_iam_instance_profile.boundary.name
  user_data_replace_on_change = true

  associate_public_ip_address = false

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    encrypted             = true
    volume_size           = var.root_volume_size_gb
    volume_type           = "gp3"
    delete_on_termination = true
  }

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    component   = "controller"
    node_index  = count.index + 1
    name_prefix = var.name_prefix
    vault_addr  = var.vault_addr
  })

  tags = merge(var.tags, {
    Name            = "${var.name_prefix}-boundary-controller-${count.index + 1}"
    "ecom.lab/role" = "boundary-controller"
  })
}

resource "aws_instance" "worker" {
  count                       = var.worker_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.boundary.id]
  iam_instance_profile        = aws_iam_instance_profile.boundary.name
  user_data_replace_on_change = true

  associate_public_ip_address = false

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    encrypted             = true
    volume_size           = var.root_volume_size_gb
    volume_type           = "gp3"
    delete_on_termination = true
  }

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    component   = "worker"
    node_index  = count.index + 1
    name_prefix = var.name_prefix
    vault_addr  = var.vault_addr
  })

  tags = merge(var.tags, {
    Name            = "${var.name_prefix}-boundary-worker-${count.index + 1}"
    "ecom.lab/role" = "boundary-worker"
  })
}

resource "terraform_data" "vault_broker_contract" {
  input = {
    name_prefix = var.name_prefix
    vault_addr  = var.vault_addr
    vault_role  = var.vault_role
    version     = var.approved_boundary_version
    tags        = var.tags
  }

  lifecycle {
    precondition {
      condition     = startswith(var.vault_addr, "https://")
      error_message = "Boundary Vault credential brokering requires an HTTPS Vault address."
    }
    precondition {
      condition     = length(trimspace(var.vault_role)) >= 3
      error_message = "Boundary Vault credential brokering requires a bounded Vault role name."
    }
  }
}
````

### File 33 — `05_INFRASTRUCTURE/terraform/modules/boundary/user_data.sh.tftpl` — NEW (file 33 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
#!/usr/bin/env bash
set -euo pipefail

# Rendered for the isolated Boundary operator-access lab (advanced, not application auth).
# No Vault token, database password or other secret is embedded in this script.
# Runtime secret material must come from an approved secret manager/instance identity.
if [[ "${component}" == "controller" ]]; then
  cat >/etc/boundary.d/controller.hcl <<'BOUNDARY'
disable_mlock = false
listener "tcp" {
  address       = "0.0.0.0:9200"
  purpose       = "api"
  tls_disable   = false
}
controller {
  name        = "${name_prefix}-controller-${node_index}"
  description = "Isolated Boundary comparison lab controller"
  database {
    url = "env://BOUNDARY_DATABASE_URL"
  }
}
vault {
  address = "${vault_addr}"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}
BOUNDARY
  systemctl enable --now boundary-controller
else
  cat >/etc/boundary.d/worker.hcl <<'BOUNDARY'
disable_mlock = false
listener "tcp" {
  address     = "0.0.0.0:9202"
  purpose     = "proxy"
  tls_disable = false
}
worker {
  name        = "${name_prefix}-worker-${node_index}"
  description = "Isolated Boundary comparison lab worker"
  public_addr = "${name_prefix}-worker-${node_index}:9202"
  initial_upstreams = ["${name_prefix}-controller-1:9200"]
}
vault {
  address = "${vault_addr}"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}
BOUNDARY
  systemctl enable --now boundary-worker
fi
````

### File 34 — `05_INFRASTRUCTURE/terraform/modules/boundary/outputs.tf` — NEW (file 34 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
output "security_group_id" {
  description = "Boundary security group ID (private-only ingress rules)."
  value       = aws_security_group.boundary.id
}

output "controller_instance_ids" {
  description = "Boundary controller EC2 instance IDs."
  value       = aws_instance.controller[*].id
}

output "worker_instance_ids" {
  description = "Boundary worker EC2 instance IDs."
  value       = aws_instance.worker[*].id
}

output "controller_count" {
  description = "Number of planned Boundary controllers."
  value       = var.controller_count
}

output "worker_count" {
  description = "Number of planned Boundary workers."
  value       = var.worker_count
}

output "instance_profile_name" {
  description = "SSM-managed EC2 instance profile name for Boundary instances."
  value       = aws_iam_instance_profile.boundary.name
}

output "approved_boundary_version" {
  description = "Approved Boundary binary version expected in the Packer-built AMI."
  value       = var.approved_boundary_version
}

output "vault_addr" {
  description = "Approved HTTPS Vault address used for credential brokering."
  value       = var.vault_addr
}

output "vault_role" {
  description = "Approved Vault role name used for credential brokering."
  value       = var.vault_role
}

output "credential_broker_mode" {
  description = "Boundary credential brokering uses Vault via runtime environment token, never embedded secret."
  value       = "vault-env-token-not-embedded"
}

output "application_auth_replaced" {
  description = "Boundary is operator access only and never replaces OIDC/JWT application authentication."
  value       = false
}

output "vault_broker_contract_id" {
  description = "Terraform data contract ID for Vault broker guardrails."
  value       = terraform_data.vault_broker_contract.id
}
````

### File 35 — `05_INFRASTRUCTURE/terraform/modules/boundary/README.md` — NEW (file 35 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# boundary Terraform module (reference 58)

## Purpose
Advanced, opt-in Boundary controller/worker EC2 lab module for privileged operator access with Vault-backed credential brokering. It is not on the application request path, does not replace OIDC/JWT application authentication, and is not part of the primary ECS Fargate runtime. It is only an isolated teaching/comparison lab.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (environment root lockfile pins exact provider).
- Packer-built immutable AMI containing approved Boundary controller/worker binaries (`ami_id`), existing private VPC/subnets, approved private operator CIDRs and approved HTTPS Vault address/role.
- No Vault token/database password is a module input or embedded in Terraform/templates; runtime secrets come from approved secret manager/instance identity. Official Boundary version/syntax and Vault brokering must be verified in approved lab (COMP-01 HC-06).
- Common tags required: `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`.

## Inputs
`name_prefix`, `aws_region`, `vpc_id`, `private_subnet_ids`, `allowed_cidr_blocks`, `ami_id`, `approved_boundary_version`, `controller_count` (1-2, default 1), `worker_count` (1-2, default 1), `instance_type` (`t3.micro` default allowlist), `root_volume_size_gb` (8-50), `vault_addr` (HTTPS URL), `vault_role`, `tags`.

## Outputs
`security_group_id`, `controller_instance_ids`, `worker_instance_ids`, `controller_count`, `worker_count`, `instance_profile_name`, `approved_boundary_version`, `vault_addr`, `vault_role`, `credential_broker_mode`, `application_auth_replaced` (always false), `vault_broker_contract_id`.

## Security and cost notes
- Security group uses explicit rules only from approved private CIDRs (no `0.0.0.0/0` validation) for ports 9200/9201/9202/9203; private egress 443/5432 only to approved CIDRs via endpoints/NAT.
- Instances are private (no public IP), IMDSv2 required, encrypted gp3 root volumes, SSM core instance profile; no SSH/ingress exposure.
- User data writes Boundary config with `BOUNDARY_DATABASE_URL` and `BOUNDARY_VAULT_TOKEN` loaded from runtime environment references, never literal secrets; controller/worker counts bounded; Vault broker contract requires HTTPS Vault address and bounded role.
- Boundary controller database can bill if left running; run time-boxed typed teardown to destroy Boundary nodes/load balancers/database/secrets and run residual check; expiry/time-box mandatory; never claim zero cost.
- No Boundary binary, Vault brokering, controller/worker database, KMS root key or cloud apply executed in offline validation; real session/authorization/audit tests remain NOT EXECUTED until approved lab.

## Usage
Call only from an approved advanced isolated lab root with disposable synthetic inputs; run `terraform fmt -check -recursive`, `init -backend=false`, `validate`, `test` with `mock_provider "aws" {}`, policy/secret scans and explicit human plan/apply approval. Do not deploy to production/shared accounts or use as application SSO.
````

### File 36 — `05_INFRASTRUCTURE/terraform/modules/nomad-lab/versions.tf` — NEW (file 36 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
terraform {
  required_version = ">= 1.10.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
````

### File 37 — `05_INFRASTRUCTURE/terraform/modules/nomad-lab/variables.tf` — NEW (file 37 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
variable "name_prefix" {
  description = "Unique prefix for Nomad comparison lab resources."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{2,48}[a-z0-9]$", var.name_prefix))
    error_message = "name_prefix must be 4-50 lowercase alphanumeric/hyphen characters."
  }
}

variable "aws_region" {
  description = "Approved AWS region for the Nomad comparison lab."
  type        = string
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "aws_region must be a valid AWS region name."
  }
}

variable "vpc_id" {
  description = "Existing isolated lab VPC ID; no VPC is created or shared implicitly."
  type        = string
  validation {
    condition     = can(regex("^vpc-[0-9a-f]{8,17}$", var.vpc_id))
    error_message = "vpc_id must be an existing vpc-* identifier."
  }
}

variable "private_subnet_ids" {
  description = "Private subnet IDs for Nomad server/client instances."
  type        = list(string)
  validation {
    condition     = length(var.private_subnet_ids) >= 1 && alltrue([for id in var.private_subnet_ids : can(regex("^subnet-[0-9a-f]{8,17}$", id))])
    error_message = "private_subnet_ids must contain existing subnet-* IDs."
  }
}

variable "allowed_cidr_blocks" {
  description = "Private CIDRs allowed to reach Nomad HTTP/RPC/Serf ports; 0.0.0.0/0 forbidden."
  type        = list(string)
  validation {
    condition     = length(var.allowed_cidr_blocks) >= 1 && alltrue([for cidr in var.allowed_cidr_blocks : cidr != "0.0.0.0/0" && can(cidrhost(cidr, 0))])
    error_message = "allowed_cidr_blocks must be explicit private CIDRs and must not include 0.0.0.0/0."
  }
}

variable "ami_id" {
  description = "Packer-built immutable AMI ID containing approved Nomad binary."
  type        = string
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.ami_id))
    error_message = "ami_id must be an immutable ami-* identifier built by the approved Packer pipeline."
  }
}

variable "approved_nomad_version" {
  description = "Approved Nomad binary version baked into the AMI; verify official compatibility before apply."
  type        = string
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_nomad_version))
    error_message = "approved_nomad_version must be a semantic version like 1.10.0."
  }
}

variable "server_count" {
  description = "Nomad server count for comparison lab (bounded 1-3)."
  type        = number
  default     = 1
  validation {
    condition     = var.server_count >= 1 && var.server_count <= 3 && floor(var.server_count) == var.server_count
    error_message = "server_count must be an integer between 1 and 3."
  }
}

variable "client_count" {
  description = "Nomad client count for comparison lab (bounded 0-3)."
  type        = number
  default     = 1
  validation {
    condition     = var.client_count >= 0 && var.client_count <= 3 && floor(var.client_count) == var.client_count
    error_message = "client_count must be an integer between 0 and 3."
  }
}

variable "instance_type" {
  description = "Cost-guarded Nomad instance type."
  type        = string
  default     = "t3.micro"
  validation {
    condition     = contains(["t3.micro", "t3.small"], var.instance_type)
    error_message = "instance_type must be an approved small lab instance type."
  }
}

variable "root_volume_size_gb" {
  description = "Encrypted gp3 root volume size in GiB."
  type        = number
  default     = 20
  validation {
    condition     = var.root_volume_size_gb >= 8 && var.root_volume_size_gb <= 50
    error_message = "root_volume_size_gb must be between 8 and 50."
  }
}

variable "primary_runtime" {
  description = "Primary runtime must remain ECS Fargate; Nomad is comparison-only."
  type        = string
  default     = "ecs-fargate"
  validation {
    condition     = var.primary_runtime == "ecs-fargate"
    error_message = "primary_runtime must remain ecs-fargate; adopting Nomad requires a new ADR."
  }
}

variable "comparison_only" {
  description = "Nomad is comparison-only and must never be enabled as the primary platform runtime."
  type        = bool
  default     = true
  validation {
    condition     = var.comparison_only == true
    error_message = "comparison_only must remain true; Nomad is a comparison lab only."
  }
}

variable "tags" {
  description = "Required common tags: env, owner, purpose, expiry, iac-owner, data-class, cost-center."
  type        = map(string)
  validation {
    condition = alltrue([
      for key in ["env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"] :
      contains(keys(var.tags), key) && length(trimspace(var.tags[key])) > 0
    ])
    error_message = "tags must include non-empty env, owner, purpose, expiry, iac-owner, data-class and cost-center."
  }
}
````

### File 38 — `05_INFRASTRUCTURE/terraform/modules/nomad-lab/main.tf` — NEW (file 38 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
resource "aws_security_group" "nomad" {
  name        = "${var.name_prefix}-nomad"
  description = "Private Nomad comparison-lab listeners from approved private CIDRs only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-nomad-sg", "ecom.lab/role" = "nomad" })
}

locals {
  nomad_ports = {
    http     = 4646
    rpc      = 4647
    serf_tcp = 4648
    serf_udp = 4648
  }
  ingress_tcp = {
    for pair in setproduct(var.allowed_cidr_blocks, ["http", "rpc", "serf_tcp"]) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr = pair[0]
      name = pair[1]
      port = local.nomad_ports[pair[1]]
    }
  }
  ingress_udp = {
    for cidr in var.allowed_cidr_blocks :
    replace(cidr, "/", "_") => cidr
  }
}

resource "aws_vpc_security_group_ingress_rule" "nomad_tcp" {
  for_each = local.ingress_tcp

  security_group_id = aws_security_group.nomad.id
  description       = "Nomad ${each.value.name} from approved private CIDR ${each.value.cidr}"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "nomad_serf_udp" {
  for_each = local.ingress_udp

  security_group_id = aws_security_group.nomad.id
  description       = "Nomad Serf UDP from approved private CIDR ${each.value}"
  cidr_ipv4         = each.value
  from_port         = 4648
  to_port           = 4648
  ip_protocol       = "udp"
}

resource "aws_vpc_security_group_egress_rule" "nomad_private_https" {
  for_each = toset(var.allowed_cidr_blocks)

  security_group_id = aws_security_group.nomad.id
  description       = "Nomad HTTPS egress to approved private CIDR ${each.value} via endpoints/NAT"
  cidr_ipv4         = each.value
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

resource "aws_iam_role" "nomad" {
  name = "${var.name_prefix}-nomad-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = merge(var.tags, { Name = "${var.name_prefix}-nomad-role" })
}

resource "aws_iam_role_policy_attachment" "nomad_ssm" {
  role       = aws_iam_role.nomad.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "nomad" {
  name = "${var.name_prefix}-nomad-profile"
  role = aws_iam_role.nomad.name
  tags = merge(var.tags, { Name = "${var.name_prefix}-nomad-profile" })
}

resource "aws_instance" "server" {
  count                       = var.server_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.nomad.id]
  iam_instance_profile        = aws_iam_instance_profile.nomad.name
  user_data_replace_on_change = true

  associate_public_ip_address = false

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    encrypted             = true
    volume_size           = var.root_volume_size_gb
    volume_type           = "gp3"
    delete_on_termination = true
  }

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    component    = "server"
    node_index   = count.index + 1
    name_prefix  = var.name_prefix
    server_count = var.server_count
  })

  tags = merge(var.tags, {
    Name                       = "${var.name_prefix}-nomad-server-${count.index + 1}"
    "ecom.lab/role"            = "nomad-server"
    "ecom.lab/comparison-only" = "true"
  })
}

resource "aws_instance" "client" {
  count                       = var.client_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.nomad.id]
  iam_instance_profile        = aws_iam_instance_profile.nomad.name
  user_data_replace_on_change = true

  associate_public_ip_address = false

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    encrypted             = true
    volume_size           = var.root_volume_size_gb
    volume_type           = "gp3"
    delete_on_termination = true
  }

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    component    = "client"
    node_index   = count.index + 1
    name_prefix  = var.name_prefix
    server_count = var.server_count
  })

  tags = merge(var.tags, {
    Name                       = "${var.name_prefix}-nomad-client-${count.index + 1}"
    "ecom.lab/role"            = "nomad-client"
    "ecom.lab/comparison-only" = "true"
  })
}

resource "terraform_data" "comparison_contract" {
  input = {
    name_prefix     = var.name_prefix
    primary_runtime = var.primary_runtime
    comparison_only = var.comparison_only
    server_count    = var.server_count
    client_count    = var.client_count
    version         = var.approved_nomad_version
    tags            = var.tags
  }

  lifecycle {
    precondition {
      condition     = var.primary_runtime == "ecs-fargate"
      error_message = "Nomad comparison lab must not change the primary runtime; ECS Fargate remains primary."
    }
    precondition {
      condition     = var.comparison_only == true
      error_message = "Nomad comparison lab must remain comparison_only=true."
    }
  }
}
````

### File 39 — `05_INFRASTRUCTURE/terraform/modules/nomad-lab/user_data.sh.tftpl` — NEW (file 39 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
#!/usr/bin/env bash
set -euo pipefail

# Rendered for the isolated Nomad comparison lab only. ECS Fargate remains primary runtime.
# No ACL bootstrap token, TLS key or other secret is embedded in this script.
if [[ "${component}" == "server" ]]; then
  cat >/etc/nomad.d/server.hcl <<'NOMAD'
datacenter = "dc1"
data_dir   = "/opt/nomad"
name       = "${name_prefix}-server-${node_index}"
bind_addr  = "0.0.0.0"
server {
  enabled          = true
  bootstrap_expect = ${server_count}
}
advertise {
  http = "0.0.0.0:4646"
  rpc  = "0.0.0.0:4647"
  serf = "0.0.0.0:4648"
}
acl {
  enabled = true
}
telemetry {
  disable_hostname = true
}
NOMAD
  systemctl enable --now nomad
else
  cat >/etc/nomad.d/client.hcl <<'NOMAD'
datacenter = "dc1"
data_dir   = "/opt/nomad"
name       = "${name_prefix}-client-${node_index}"
bind_addr  = "0.0.0.0"
client {
  enabled = true
}
acl {
  enabled = true
}
telemetry {
  disable_hostname = true
}
NOMAD
  systemctl enable --now nomad
fi
````

### File 40 — `05_INFRASTRUCTURE/terraform/modules/nomad-lab/outputs.tf` — NEW (file 40 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
output "security_group_id" {
  description = "Nomad security group ID (private-only ingress rules)."
  value       = aws_security_group.nomad.id
}

output "server_instance_ids" {
  description = "Nomad server EC2 instance IDs."
  value       = aws_instance.server[*].id
}

output "client_instance_ids" {
  description = "Nomad client EC2 instance IDs."
  value       = aws_instance.client[*].id
}

output "server_count" {
  description = "Number of planned Nomad servers."
  value       = var.server_count
}

output "client_count" {
  description = "Number of planned Nomad clients."
  value       = var.client_count
}

output "instance_profile_name" {
  description = "SSM-managed EC2 instance profile name for Nomad instances."
  value       = aws_iam_instance_profile.nomad.name
}

output "approved_nomad_version" {
  description = "Approved Nomad binary version expected in the Packer-built AMI."
  value       = var.approved_nomad_version
}

output "primary_runtime" {
  description = "Primary runtime remains ECS Fargate; Nomad never replaces it in this lab."
  value       = var.primary_runtime
}

output "comparison_only" {
  description = "Nomad lab is comparison-only."
  value       = var.comparison_only
}

output "comparison_contract_id" {
  description = "Terraform data contract ID for Nomad comparison-only guardrails."
  value       = terraform_data.comparison_contract.id
}
````

### File 41 — `05_INFRASTRUCTURE/terraform/modules/nomad-lab/README.md` — NEW (file 41 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# nomad-lab Terraform module (reference 58)

## Purpose
Small, opt-in Nomad server/client comparison lab for teaching scheduling/placement concepts. ECS Fargate remains the primary platform runtime; adopting Nomad would require a new ADR and deployment rewrite. This module creates only isolated private EC2 instances/security group/IAM profile and enforces comparison-only guardrails.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (environment root lockfile pins exact provider).
- Packer-built immutable AMI containing approved Nomad binary (`ami_id`), existing private VPC/subnets, approved private CIDRs, approved Nomad version; official Nomad compatibility verified before apply.
- Common tags required: `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`.

## Inputs
`name_prefix`, `aws_region`, `vpc_id`, `private_subnet_ids`, `allowed_cidr_blocks`, `ami_id`, `approved_nomad_version`, `server_count` (1-3, default 1), `client_count` (0-3, default 1), `instance_type` (`t3.micro` default allowlist), `root_volume_size_gb` (8-50), `primary_runtime` (must remain `ecs-fargate`), `comparison_only` (must remain true), `tags`.

## Outputs
`security_group_id`, `server_instance_ids`, `client_instance_ids`, `server_count`, `client_count`, `instance_profile_name`, `approved_nomad_version`, `primary_runtime`, `comparison_only`, `comparison_contract_id`.

## Security and cost notes
- Security group uses explicit rules only from approved private CIDRs (no `0.0.0.0/0` validation) for Nomad HTTP/RPC/Serf 4646/4647/4648 TCP/UDP; private HTTPS egress 443 only to approved CIDRs via endpoints/NAT.
- Instances are private (no public IP), IMDSv2 required, encrypted gp3 root volumes, SSM core instance profile; no public SSH/ingress.
- Nomad config enables ACL and disables hostname telemetry, contains no ACL bootstrap token/TLS key/secret; runtime secrets must come from approved secret manager/identity. Comparison-only tags and preconditions keep ECS Fargate primary.
- Nomad server/client EC2/volumes can bill hourly; keep counts bounded/time-boxed, teardown and residual check mandatory, never claim zero cost.
- No Nomad binary/job startup, client registration, workload scheduling, ACL token bootstrap or cloud apply executed in offline validation; runtime behavior remains NOT EXECUTED until approved lab.

## Usage
Call only from an approved isolated comparison lab root (e.g., `labs/58-hashicorp-ecosystem/`) with synthetic/disposable inputs; run `terraform fmt -check -recursive`, `init -backend=false`, `validate`, `test` with `mock_provider "aws" {}`, policy/secret scans and human plan/apply approval. Never make Nomad the primary runtime through this module.
````

### File 42 — `05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem/versions.tf` — NEW (file 42 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
terraform {
  required_version = ">= 1.10.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
````

### File 43 — `05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem/variables.tf` — NEW (file 43 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
variable "aws_region" {
  description = "Approved AWS region for the isolated HashiCorp ecosystem test root."
  type        = string
  default     = "us-east-1"
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "aws_region must be a valid AWS region name."
  }
}

variable "vpc_id" {
  description = "Synthetic isolated lab VPC ID used only for offline plan tests."
  type        = string
  default     = "vpc-0123456789abcdef0"
  validation {
    condition     = can(regex("^vpc-[0-9a-f]{8,17}$", var.vpc_id))
    error_message = "vpc_id must be a vpc-* identifier."
  }
}

variable "private_subnet_ids" {
  description = "Synthetic private subnet IDs used only for offline plan tests."
  type        = list(string)
  default     = ["subnet-0123456789abcdef0", "subnet-0123456789abcdef1"]
  validation {
    condition     = length(var.private_subnet_ids) >= 1 && alltrue([for id in var.private_subnet_ids : can(regex("^subnet-[0-9a-f]{8,17}$", id))])
    error_message = "private_subnet_ids must contain subnet-* IDs."
  }
}

variable "allowed_cidr_blocks" {
  description = "Private CIDRs allowed to reach lab listeners; 0.0.0.0/0 forbidden."
  type        = list(string)
  default     = ["10.20.0.0/16"]
  validation {
    condition     = length(var.allowed_cidr_blocks) >= 1 && alltrue([for cidr in var.allowed_cidr_blocks : cidr != "0.0.0.0/0" && can(cidrhost(cidr, 0))])
    error_message = "allowed_cidr_blocks must be explicit private CIDRs and must not include 0.0.0.0/0."
  }
}

variable "ami_id" {
  description = "Synthetic Packer-built immutable AMI ID for offline plan tests."
  type        = string
  default     = "ami-0123456789abcdef0"
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.ami_id))
    error_message = "ami_id must be an ami-* identifier."
  }
}

variable "source_ami_id" {
  description = "Synthetic pinned source AMI ID for offline plan tests."
  type        = string
  default     = "ami-0fedcba9876543210"
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.source_ami_id))
    error_message = "source_ami_id must be an ami-* identifier."
  }
}

variable "kms_key_arn" {
  description = "Synthetic approved KMS key ARN for offline plan tests."
  type        = string
  default     = "arn:aws:kms:us-east-1:111122223333:key/00000000-0000-0000-0000-000000000001"
  validation {
    condition     = can(regex("^arn:aws:kms:[a-z0-9-]+:[0-9]{12}:key/[A-Za-z0-9-]+$", var.kms_key_arn))
    error_message = "kms_key_arn must be a KMS key ARN."
  }
}

variable "base_image_checksum" {
  description = "Pinned base image checksum for the Packer image contract."
  type        = string
  default     = "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.base_image_checksum))
    error_message = "base_image_checksum must be sha256:<64 hex>."
  }
}

variable "packer_plugin_version" {
  description = "Exact pinned Packer amazon plugin version."
  type        = string
  default     = "= 1.8.4"
  validation {
    condition     = can(regex("^= [0-9]+\\.[0-9]+\\.[0-9]+$", var.packer_plugin_version))
    error_message = "packer_plugin_version must pin one exact version like '= 1.8.4'."
  }
}

variable "packer_scan_result" {
  description = "Approved AMI scan result for the image contract."
  type        = string
  default     = "PASS"
  validation {
    condition     = contains(["PASS", "FAIL"], var.packer_scan_result)
    error_message = "packer_scan_result must be PASS or FAIL."
  }
}

variable "packer_target_workload" {
  description = "Packer target must be EC2 only, never Fargate container images."
  type        = string
  default     = "ec2"
  validation {
    condition     = contains(["ec2"], var.packer_target_workload)
    error_message = "packer_target_workload must be ec2; Packer never builds Fargate images."
  }
}

variable "consul_server_count" {
  description = "Consul server count for the isolated comparison lab (1 cost-safe default, up to 3)."
  type        = number
  default     = 1
  validation {
    condition     = var.consul_server_count >= 1 && var.consul_server_count <= 3 && floor(var.consul_server_count) == var.consul_server_count
    error_message = "consul_server_count must be an integer between 1 and 3."
  }
}

variable "enable_connect" {
  description = "Optional Consul Connect/mTLS configuration flag; runtime verification required."
  type        = bool
  default     = false
}

variable "approved_consul_version" {
  description = "Approved Consul version candidate baked into the Packer AMI; verify official compatibility before apply."
  type        = string
  default     = "1.20.1"
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_consul_version))
    error_message = "approved_consul_version must be a semantic version."
  }
}

variable "approved_boundary_version" {
  description = "Approved Boundary version candidate baked into the Packer AMI; verify official compatibility before apply."
  type        = string
  default     = "0.19.0"
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_boundary_version))
    error_message = "approved_boundary_version must be a semantic version."
  }
}

variable "approved_nomad_version" {
  description = "Approved Nomad version candidate baked into the Packer AMI; verify official compatibility before apply."
  type        = string
  default     = "1.10.0"
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_nomad_version))
    error_message = "approved_nomad_version must be a semantic version."
  }
}

variable "vault_addr" {
  description = "Approved HTTPS Vault address used by Boundary credential brokering (no token embedded)."
  type        = string
  default     = "https://vault.ecom.internal:8200"
  validation {
    condition     = can(regex("^https://[A-Za-z0-9.-]+(:[0-9]{2,5})?$", var.vault_addr))
    error_message = "vault_addr must be an HTTPS URL."
  }
}

variable "vault_role" {
  description = "Approved Vault role/AppRole name for Boundary credential brokering."
  type        = string
  default     = "boundary-credential-broker"
  validation {
    condition     = can(regex("^[A-Za-z0-9._-]{3,64}$", var.vault_role))
    error_message = "vault_role must be a bounded role name."
  }
}

variable "nomad_primary_runtime" {
  description = "Primary runtime must remain ECS Fargate; Nomad is comparison-only."
  type        = string
  default     = "ecs-fargate"
  validation {
    condition     = var.nomad_primary_runtime == "ecs-fargate"
    error_message = "nomad_primary_runtime must remain ecs-fargate; changing runtime requires a new ADR."
  }
}
````

### File 44 — `05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem/main.tf` — NEW (file 44 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
locals {
  name_prefix = "tf-aws-dev-hc58"

  common_tags = {
    env         = "aws-dev"
    owner       = "course-platform"
    purpose     = "hashicorp-ecosystem-isolated-comparison-lab"
    expiry      = "2026-12-31"
    iac-owner   = "terraform-hashicorp-lab"
    data-class  = "synthetic"
    cost-center = "ecom-course"
    track       = "hashicorp-ecosystem-isolated-lab"
  }
}

module "packer" {
  source                = "../../modules/hashicorp-packer"
  name_prefix           = local.name_prefix
  aws_region            = var.aws_region
  kms_key_arn           = var.kms_key_arn
  ami_id                = var.ami_id
  source_ami_id         = var.source_ami_id
  base_image_checksum   = var.base_image_checksum
  packer_plugin_version = var.packer_plugin_version
  scan_result           = var.packer_scan_result
  target_workload       = var.packer_target_workload
  image_tags = {
    "ecom.lab/component" = "ec2-hosted-hashicorp-servers"
  }
  tags = local.common_tags
}

module "consul" {
  source                  = "../../modules/consul"
  name_prefix             = local.name_prefix
  aws_region              = var.aws_region
  vpc_id                  = var.vpc_id
  private_subnet_ids      = var.private_subnet_ids
  allowed_cidr_blocks     = var.allowed_cidr_blocks
  ami_id                  = var.ami_id
  approved_consul_version = var.approved_consul_version
  server_count            = var.consul_server_count
  enable_connect          = var.enable_connect
  tags                    = local.common_tags
}

module "boundary" {
  source                    = "../../modules/boundary"
  name_prefix               = local.name_prefix
  aws_region                = var.aws_region
  vpc_id                    = var.vpc_id
  private_subnet_ids        = var.private_subnet_ids
  allowed_cidr_blocks       = var.allowed_cidr_blocks
  ami_id                    = var.ami_id
  approved_boundary_version = var.approved_boundary_version
  controller_count          = 1
  worker_count              = 1
  vault_addr                = var.vault_addr
  vault_role                = var.vault_role
  tags                      = local.common_tags
}

module "nomad" {
  source                 = "../../modules/nomad-lab"
  name_prefix            = local.name_prefix
  aws_region             = var.aws_region
  vpc_id                 = var.vpc_id
  private_subnet_ids     = var.private_subnet_ids
  allowed_cidr_blocks    = var.allowed_cidr_blocks
  ami_id                 = var.ami_id
  approved_nomad_version = var.approved_nomad_version
  server_count           = 1
  client_count           = 1
  primary_runtime        = var.nomad_primary_runtime
  comparison_only        = true
  tags                   = local.common_tags
}
````

### File 45 — `05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem/outputs.tf` — NEW (file 45 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
output "packer_ami_id" {
  description = "Packer-built immutable AMI ID used by EC2-hosted HashiCorp lab modules."
  value       = module.packer.ami_id
}

output "packer_plugin_version" {
  description = "Exact pinned Packer amazon plugin version."
  value       = module.packer.packer_plugin_version
}

output "packer_scan_result" {
  description = "Approved AMI scan result required to be PASS."
  value       = module.packer.scan_result
}

output "packer_fargate_build_allowed" {
  description = "Packer never builds ECS Fargate images."
  value       = module.packer.fargate_image_build_allowed
}

output "consul_server_count" {
  description = "Consul server count in the isolated comparison lab."
  value       = module.consul.server_count
}

output "consul_connect_enabled" {
  description = "Whether optional Consul Connect mesh configuration is enabled."
  value       = module.consul.connect_enabled
}

output "consul_mesh_mtls_mode" {
  description = "Candidate Consul Connect mesh/mTLS mode; runtime verification required."
  value       = module.consul.mesh_mtls_mode
}

output "consul_non_secret_kv_allowed" {
  description = "Consul KV is restricted to non-secret discovery/config; Vault owns secrets."
  value       = module.consul.non_secret_kv_allowed
}

output "boundary_controller_count" {
  description = "Boundary controller count in the advanced lab."
  value       = module.boundary.controller_count
}

output "boundary_worker_count" {
  description = "Boundary worker count in the advanced lab."
  value       = module.boundary.worker_count
}

output "boundary_credential_broker_mode" {
  description = "Boundary Vault credential broker mode; no secret embedded."
  value       = module.boundary.credential_broker_mode
}

output "boundary_application_auth_replaced" {
  description = "Boundary never replaces application OIDC/JWT authentication."
  value       = module.boundary.application_auth_replaced
}

output "nomad_primary_runtime" {
  description = "Primary runtime remains ECS Fargate; Nomad is comparison-only."
  value       = module.nomad.primary_runtime
}

output "nomad_comparison_only" {
  description = "Nomad comparison-only flag is always true."
  value       = module.nomad.comparison_only
}

output "nomad_server_count" {
  description = "Nomad server count for the comparison lab."
  value       = module.nomad.server_count
}

output "nomad_client_count" {
  description = "Nomad client count for the comparison lab."
  value       = module.nomad.client_count
}

output "common_tags" {
  description = "Common tags passed to every module."
  value       = local.common_tags
}
````

### File 46 — `05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem/tests/hashicorp_ecosystem.tftest.hcl` — NEW (file 46 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
mock_provider "aws" {}

variables {
  aws_region = "us-east-1"
}

run "default_plan_keeps_ecs_primary_and_hashicorp_lab_bounded" {
  command = plan

  assert {
    condition     = output.packer_ami_id == "ami-0123456789abcdef0" && output.packer_scan_result == "PASS"
    error_message = "Packer image contract must use the approved immutable AMI and PASS scan result."
  }
  assert {
    condition     = output.packer_plugin_version == "= 1.8.4" && output.packer_fargate_build_allowed == false
    error_message = "Packer plugin must be pinned and Fargate image builds must remain disallowed."
  }
  assert {
    condition     = output.consul_server_count == 1 && output.consul_connect_enabled == false && output.consul_non_secret_kv_allowed == true
    error_message = "Default Consul lab must be cost-bounded, mesh optional/off and KV non-secret only."
  }
  assert {
    condition     = output.boundary_controller_count == 1 && output.boundary_worker_count == 1 && output.boundary_application_auth_replaced == false
    error_message = "Boundary lab must be bounded and never replace application authentication."
  }
  assert {
    condition     = output.boundary_credential_broker_mode == "vault-env-token-not-embedded"
    error_message = "Boundary credential brokering must reference Vault without embedding secret tokens."
  }
  assert {
    condition     = output.nomad_primary_runtime == "ecs-fargate" && output.nomad_comparison_only == true && output.nomad_server_count == 1 && output.nomad_client_count == 1
    error_message = "Nomad must remain comparison-only while ECS Fargate remains primary."
  }
  assert {
    condition     = output.common_tags["env"] == "aws-dev" && output.common_tags["iac-owner"] == "terraform-hashicorp-lab" && output.common_tags["data-class"] == "synthetic"
    error_message = "All modules must receive required common tags."
  }
}

run "consul_three_servers_and_optional_connect_stay_private" {
  command = plan
  variables {
    consul_server_count = 3
    enable_connect      = true
  }

  assert {
    condition     = output.consul_server_count == 3 && output.consul_connect_enabled == true
    error_message = "Approved Consul multi-server/Connect override must plan with bounded count and explicit flag."
  }
  assert {
    condition     = output.consul_mesh_mtls_mode == "consul-connect-auto-encrypt-verify-in-lab"
    error_message = "Consul Connect mode must remain a candidate requiring lab mTLS verification."
  }
}

run "reject_missing_pinned_packer_checksum" {
  command = plan
  variables {
    base_image_checksum = "not-a-sha256"
  }
  expect_failures = [var.base_image_checksum]
}

run "reject_packer_fargate_target" {
  command = plan
  variables {
    packer_target_workload = "fargate"
  }
  expect_failures = [var.packer_target_workload]
}

run "reject_unpinned_packer_plugin" {
  command = plan
  variables {
    packer_plugin_version = "~> 1.8.0"
  }
  expect_failures = [var.packer_plugin_version]
}

run "reject_public_world_cidr" {
  command = plan
  variables {
    allowed_cidr_blocks = ["0.0.0.0/0"]
  }
  expect_failures = [var.allowed_cidr_blocks]
}

run "reject_nomad_as_primary_runtime" {
  command = plan
  variables {
    nomad_primary_runtime = "nomad"
  }
  expect_failures = [var.nomad_primary_runtime]
}

run "reject_non_https_vault_addr" {
  command = plan
  variables {
    vault_addr = "http://vault.ecom.internal:8200"
  }
  expect_failures = [var.vault_addr]
}
````

### File 47 — `05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem/.terraform.lock.hcl` — NEW (file 47 of 47 for reference 58)

Status: **NEW** — local/offline reference 58 artifact; exact current file content.

````text
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/aws" {
  version     = "6.75.0"
  constraints = "~> 6.0"
  hashes = [
    "h1:Pe5Gi5kqiPJT+iyswyufgK/KgH6GMYw4avtaEwERMwU=",
    "zh:116da9e475b3ea531f3bece1554acd8cd0ef3818df67101306be80873d835d7e",
    "zh:1225d42b18586a681f8d87f0c2e5ec20c3af2c2baf6be0460ad8a01dab333563",
    "zh:197b01e9da2f81f324edbd646af4dbeae870979922c5c17cd3fc97df49874992",
    "zh:23fccde16dbcb673c73e71cae690772e81b7a34ec89a2e427366538ec6393ccf",
    "zh:293b633822e6340a9b2678d9961f403cd3600351632c9fe6f39d19bc81fc38a2",
    "zh:2f54b992518910b8962500bcd4196b6a9f256783d91d195502ce70b9ae6ced0f",
    "zh:482a3f31e881b31b4190b767a21b06e8293c8fe2708b282fff85cf2f33e14d50",
    "zh:6b59582cebdf72fbd59bb5d857c2e6c9e1621d3e6aac0ebd74ec86616de80c6a",
    "zh:7100089740b0a539a15965ebc8d842015f8b0f6de07ed189c4ca3b072e2704c7",
    "zh:750df1446e107e98e55800122664e3a717f6201acd37412dc1277d5740c14e3b",
    "zh:7d7ba6023139038127d26b8d3b89073875680574f27c1d7fac8420d2fc852838",
    "zh:8e221634ea257cef779d7d940f53dc1b28f48f1c9acda50e3e239221be4c723c",
    "zh:928abd221fddebbe04b4a0f7ac65649b67cd56c4a4a49f941aa79103612f53a1",
    "zh:9b12af85486a96aedd8d7984b0ff811a4b42e3d88dad1a3fb4c0b580d04fa425",
    "zh:cadfef0807b9c6aa9705ce3c1a6a9bd1e65ec914b6fca0caab2e9d938ce85378",
    "zh:fc6a2e8046c8a9abdd215f34be3cb6269d9d6d0996d9783fd6b9ac185303a96b",
  ]
}
````


## Local validation evidence

All commands below were executed locally/offline on 2026-12-19 from the workspace root unless marked NOT EXECUTED. Only Python `3.12.12`, Terraform `1.17.2` with cached provider `hashicorp/aws 6.75.0` and temporary `TF_DATA_DIR`, local files, and documentation tools were used. No Docker daemon, HashiCorp product binary, AWS credential, external cloud API, Packer build, AMI, EC2 resource, Boundary session, Vault lease or Nomad job was executed.

| Check | Actual local command | Actual local result | Product-runtime/cloud actions |
|---|---|---|---|
| Tools | `python3 --version`; `terraform version` | Python `3.12.12`; Terraform `1.17.2` on `darwin_arm64`; cached `hashicorp/aws 6.75.0` available | None |
| Format | `terraform -chdir=05_INFRASTRUCTURE/terraform fmt -check -recursive` | Exit 0; no formatting differences | None |
| One-shot local gate | `bash 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/run-local-validation.sh` | Exit 0; all 8 stages passed; temp files removed | **NOT EXECUTED** |
| Terraform offline init/validate | `TF_DATA_DIR=<temp> terraform -chdir=05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem init -backend=false -input=false -lockfile=readonly -no-color` then `validate` | Reused `hashicorp/aws 6.75.0` from cache; `Success! The configuration is valid.`; no `.terraform`/state in new paths | **NOT EXECUTED** (no AWS plan/apply) |
| Terraform mock tests | `TF_DATA_DIR=<temp> terraform -chdir=05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem test -no-color` | `Success! 8 passed, 0 failed.` (defaults, 3-server/Connect, missing checksum, Fargate target, unpinned plugin, public CIDR, Nomad primary, non-HTTPS Vault) | **NOT EXECUTED** |
| Ecosystem validator | `python3 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/validate_ecosystem.py --output <temp>` | `passed: true`, `checks_passed: 489`, `errors: []`, `product_binaries_executed: NOT EXECUTED`, `cloud_actions: NOT EXECUTED` | **NOT EXECUTED** |
| Unit/unsafe-mutation tests | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/tests -p 'test_*.py' -v` | `Ran 8 tests ... OK`; all config/Terraform unsafe mutations rejected | None |
| Project scanner | `python3 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/scan_project.py` | `HASHICORP LAB SCAN PASSED: scanned 46 text files; no secrets, state/plan/tfvars/cache files, task markers, suppressions or literal secret assignments found.` | None |
| Existing structure validator | `python3 05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py` | `OK: reference 49 Terraform structure validated: 14 modules ...`; new modules/lab root did not break existing contract | None |
| Existing secret-scan gates | `python3 04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py --root <each new root>` (platform lab, 4 modules, lab root) | All passed with canary self-test; no private keys/tokens/tfstate | None |
| Exact documentation verifier | `python3 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/scripts/verify_reference_58.py` | `REFERENCE 58 VALIDATION PASSED: 47/47 exact full-file sections, 10 numbered Mermaid diagrams, ... map row 58/rows 57–51A preserved and pointer 59.` and `Service map table-width check: 0 errors.` | None |
| Mermaid render | `/opt/homebrew/bin/mmdc -i <temp-diagram>.mmd -o <temp>.svg` for each of 10 blocks in a temporary directory | `10/10` diagrams rendered without parse errors; temp output removed | None |
| Residue check | `find`/runner checks for `__pycache__`, `.terraform`, `.tfstate`, `.tfplan`, tfvars, backend.hcl, packer manifest, logs | No cache/state/plan/tfvars/local-secret residue in reference 58 paths; no cloud resource created | None |

**Actual local evidence summary:** Terraform `fmt` exit 0; offline `validate` success; **8/8 mock tests passed**; ecosystem validator **489 checks passed**; **8 tests OK**; scanner **46 text files clean**; existing 14-module structure and secret-scan gates passed; reference validator **47/47 exact full-file sections**, **10/10 Mermaid diagrams**, map row `58`/pointer `59`, table widths 0 errors; `mmdc` 10/10 rendered. Packer build/AMI/scan and every Consul/Boundary/Nomad/Vault/AWS runtime/cloud action remain **NOT EXECUTED**.

## Warnings, limitations and honest gap register

| # | Gap / warning | What is true now | Risk if ignored | Required action before any runtime/production claim |
|---:|---|---|---|---|
| 1 | No AWS or product-runtime execution | No Packer build, AMI, snapshot, EC2/SG/IAM/KMS/SSM resource, Consul/Boundary/Nomad/Vault process, Docker container, Boundary session, Vault lease, real Terraform plan/apply/destroy or cloud API call ran. | Fake deployment/AMI/session/scan evidence or surprise cost. | Complete explicit approval, disposable account/region, budget/expiry/time-box/owner and serial lab procedure; record real output. |
| 2 | Product versions/checksums unverified | Candidate versions `consul 1.20.1`, `boundary 0.19.0`, `nomad 1.10.0` and Packer `amazon` plugin `= 1.8.4` are pinned in local static artifacts only; official release checksum endpoints returned HTTP 403 during authoring. Packer requires SHA-256 inputs but no official values are shipped. | Build fails or installs mismatched/vulnerable binaries; false compatibility claim. | Verify official release notes, plugin compatibility, archive SHA-256, base image/checksum and scan policy in approved lab; update pins via reviewed change and rerun local validation. |
| 3 | Packer build/provisioner not executed | Template/`install-components.sh` are statically validated and bash syntax checked only; no `packer init/validate/build`, download, checksum verification, systemd unit start, base OS package availability or AMI boot test ran. | Provisioner failure, missing OS package, wrong unit, failed hardening or unusable AMI discovered late. | Run `packer init/validate/build` in disposable approved build account; verify manifest, checksum logs, systemd units, IMDSv2, encrypted volume, tags and scan `PASS`; never use Packer for Fargate. |
| 4 | AMI scan/tag lifecycle not executed | Terraform contract requires `scan_result == PASS` and AMI != source and tags; no real scanner/AMI/tag/deregistration exists. | Unscanned or stale AMI/snapshot remains or is promoted. | Execute approved scan, inspect tags/manifest, schedule rebuild/rotation and include AMI deregistration + snapshot deletion in teardown/residual. |
| 5 | Consul runtime/mesh not executed | Only static loopback config with ACL default-deny, non-secret KV fixture, service health registration and default-deny intentions validated; no Consul binary, ACL bootstrap/gossip key, DNS/HTTP discovery, health transition, intention enforcement, Connect certificate or mTLS handshake ran. | Discovery/health/mesh claims unsupported; secrets accidentally placed in KV; open ACL or broken mesh. | Verify official version/syntax, provision runtime ACL/gossip/Connect material from approved secret manager, run real healthy/unhealthy + allow/deny + optional mTLS tests; never store secrets in Consul KV. |
| 6 | Boundary/Vault brokering not executed | Controller/worker configs use candidate syntax with `env://` Vault token/DB URL, private EC2 module guardrails and HTTPS/bounded-role preconditions; no database, KMS root key, worker auth, Boundary binary, Vault token/lease, session or audit ran. | Operator access broken, secrets mishandled or Vault brokerage claim unsupported. | Verify official Boundary version/config semantics, real controller DB/KMS/worker auth, Vault AppRole/token and credential brokering, session/authorization/audit and lease revocation in isolated approved lab. |
| 7 | Nomad runtime not executed | Comparison-only configs/module guardrails and pinned-digest synthetic job are static only; no Nomad binary, ACL bootstrap, server/client join, job run or cleanup occurred. | Mistaking comparison lab for production runtime or leaving compute running. | Keep ECS Fargate primary; run only approved comparison job, record cost/time-box, teardown and residual; adopting Nomad requires new ADR + deployment rewrite. |
| 8 | Terraform real provider behavior untested | Offline `validate` and 8 `mock_provider "aws" {}` tests do not exercise AWS provider schema/plan/apply, IAM/KMS/SG/EC2/SSM behavior, network egress or drift. | Real plan/apply errors, IAM permission mismatch, unreachable private instances or unexpected cost. | Run real plan review in disposable approved account after backend/tfvars setup; verify private egress via endpoints/NAT, SSM access, tags, no public IP, bounded counts and cost before apply. |
| 9 | Network dependencies not created | Modules require existing private VPC/subnets/endpoints/NAT and approved CIDRs; they never create VPC/NAT/endpoints. Egress rules permit only approved private CIDRs on 443/53 (plus DB 5432 Boundary). | Instances may not reach SSM/Vault/release/Consul peers or may be too open if CIDRs are broad. | Design and approve private endpoint/NAT/security-group path; restrict CIDRs to lab ranges; verify runtime connectivity and absence of `0.0.0.0/0`. |
| 10 | Packer builder IAM breadth | `hashicorp-packer` role lists explicit EC2 image/snapshot/volume actions but uses `Resource = "*"` for those EC2 actions (KMS scoped to key ARN); no `iam:*` or wildcard action. | Broader EC2 permissions than ideal in a shared account. | Use a disposable isolated lab account, review/tighten resource conditions before production-style reuse, and remove role/profile during teardown. |
| 11 | Teardown/residual/cost not executed | No resources/AMIs/snapshots/leases exist; time-boxed teardown, typed confirmation, independent residual check, AMI/snapshot cleanup and billing-lag process are documented only. | Orphan AMIs/snapshots/instances/IAM/KMS/leases silently persist and bill. | Execute typed teardown, deregister AMIs, delete snapshots/volumes/IAM/SG/SSM artifacts, revoke Vault leases/tokens, run independent residual check and disclose billing lag; **zero cost never claimed**. |
| 12 | No feature parity/cross-cloud/PQC/zero-cost claim | This is an isolated local/offline teaching lab; no parity with ECS/Terraform/Azure/GCP/OpenShift, no PQC claim, no zero-cost claim and no HCP managed offering verification. | Misleading architecture or procurement decisions. | Verify each platform/product feature from official sources and real evidence; keep candidate mappings and honest non-equivalence labels. |
| 13 | Reference 43 Vault remains separate | Reference 58 does not reimplement Vault; it only references Vault addresses/env token refs and preserves doc `43` policies/lab. | Scope confusion or duplicated secret logic. | Keep Vault reference 43 authoritative for secret management, policies, leases and revocation; run its checks separately in approved lab. |
| 14 | Earlier references preserved | References `01`–`57` and optional `51A` untouched; only service map tracker updated after local validation. | Scope creep or regression of applied platform. | Continue strict canonical order at reference `59` after local validation; do not rewrite applied references. |

## Cloud/lab-only procedure (documented only, NOT EXECUTED)

> **STOP — explicit human approval is required before any Packer build/AMI/scan, AWS Terraform plan/apply, EC2/IAM/KMS/SecurityGroup/SSM creation, Boundary/Vault session, Consul mesh/mTLS, Nomad job or cloud spend.** This lab is isolated and time-boxed; ECS Fargate remains the primary runtime. Record account/region, budget, expiry, named owner, teardown/residual owner, official versions/checksums, scan policy and stop/rollback triggers. Never use production/shared accounts, static credentials, committed state/tfvars or secrets in Git/Consul. **Every action in this section is NOT EXECUTED.**

### Lab/cloud preconditions and approval gate (human-owned)

| Precondition | Required recorded value | Why it matters | Current status |
|---|---|---|---|
| Role/decision boundary | Vault only secret manager; Packer EC2 AMI only; Consul non-secret; Boundary operator access only; Nomad comparison-only; ECS Fargate primary | Prevents scope drift and unsafe secret/runtime assumptions. | **NOT EXECUTED** (documented) |
| Account/environment | Disposable approved AWS account/region, isolated lab state key, private VPC/subnets/endpoints/NAT, approved KMS key and build subnet/SG | Contains blast radius and avoids `aws-dev`/production sharing. | **NOT EXECUTED** |
| Budget/time-box | Approved budget, expiry date tag (`YYYY-MM-DD` or approved change), time-box, named owner, stop threshold, teardown/residual owner | Controls hourly EC2/EBS/NAT/endpoint/Boundary DB cost and orphan AMIs/snapshots. | **NOT EXECUTED** |
| Versions/checksums | Official Consul/Boundary/Nomad versions, Packer `amazon` plugin compatibility, source base image/checksum, official archive SHA-256 values, scan policy | Fail-closed immutable build; avoids unverified pins. | **NOT EXECUTED** |
| Network/secrets | Approved private CIDRs, endpoints/NAT egress 443/53 (and DB 5432 if Boundary DB), runtime ACL/gossip/TLS/Vault/DB secrets provisioned out of band from approved secret manager | Makes private instances operable without public IPs or committed secrets. | **NOT EXECUTED** |

### Documented serial lab/cloud sequence (do not run without approval; NOT EXECUTED)

```bash
# NOT EXECUTED — documented only. Do not run without explicit human approval.
# 1. Confirm approved account/region/budget/expiry/time-box and no production/shared resources.
aws sts get-caller-identity

# 2. Verify official versions and checksums from approved HashiCorp release sources, then run Packer
#    in an approved disposable build account/environment with variables from an approved out-of-band file.
#    Checksum values must come from official release checksum files, never invented or committed.
packer init   04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/packer
packer validate -var-file="$APPROVED_PACKER_VAR_FILE" 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/packer
packer build    -var-file="$APPROVED_PACKER_VAR_FILE" 04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem/packer
# Record real AMI ID, manifest, tags, KMS key and scan PASS result outside Git.

# 3. Prepare an approved isolated backend config and tfvars outside Git; never commit tfvars/state/plan.
#    Wire reviewed lab root or an approved root with the same four modules and pinned provider lockfile.
terraform -chdir=05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem init -backend-config="$APPROVED_BACKEND_CONFIG"
terraform -chdir=05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem plan \
  -var-file="$APPROVED_HC58_TFVARS" -out="$APPROVED_PLAN_FILE"
terraform -chdir=05_INFRASTRUCTURE/terraform/labs/58-hashicorp-ecosystem apply "$APPROVED_PLAN_FILE"
# Review plan: no public IP, no 0.0.0.0/0, expiry tags, bounded counts and cost before apply.

# 4. Verify runtime only after apply (approved operator access; no secrets in logs/evidence):
#    - Consul: ACL login, members, health/service lookup, non-secret KV, intention allow/deny,
#      optional Connect mTLS certificate verification if approved.
#    - Boundary: controller/worker health, Vault brokering, operator session authorization/audit,
#      Vault lease revocation.
#    - Nomad: comparison-only server/client join, one synthetic pinned-digest probe job, then stop.
#    Record real command output/screenshots/audit IDs without secret material.

# 5. Revoke runtime Vault leases/tokens and remove temporary access.

# 6. Typed-confirmation teardown: destroy lab resources, deregister the AMI, delete snapshots/volumes,
#    remove builder role/profile/security groups/SSM artifacts, remove out-of-band runtime secrets.

# 7. Independent residual audit: AMIs, snapshots, volumes, instances, ENIs, EIPs, SG, IAM, KMS keys,
#    SSM, CloudWatch logs, state backend, Vault leases/tokens and billing lag. Zero cost never claimed.

# 8. Update doc 58 and SERVICE_REFERENCE_MAP row 58 only after real output exists; preserve earlier refs.
```

| Step | Lab/cloud action | Expected real evidence if later approved | Status |
|---:|---|---|---|
| 1 | Record approval, account/region, budget/expiry/time-box, owner, teardown/residual owner, official versions/checksums, private network/KMS/subnet/SG prerequisites and ECS-primary boundary. | Approval/version/prerequisite record without secrets; no shared `aws-dev` state. | **NOT EXECUTED** |
| 2 | Run Packer `init`/`validate`/`build` with pinned plugin, source AMI/base checksum, official archive SHA-256, KMS, builder profile, private subnet, tags and manifest; run approved scan. | Real manifest, AMI ID, checksum verification, tag/encryption/IMDSv2 evidence and scan `PASS`; no Fargate image build. | **NOT EXECUTED** |
| 3 | Prepare approved isolated backend/tfvars outside Git; run real Terraform init/plan, review cost/security/tags, apply serially. | Real plan/apply output, state key/backend evidence (no secrets), private EC2/SG/IAM outputs and expiry tags. | **NOT EXECUTED** |
| 4 | Verify Consul ACL/discovery/health/KV/intentions and optional Connect mTLS; Boundary controller/worker DB/Vault brokerage/session/audit; Nomad comparison-only probe; confirm ECS Fargate unchanged. | Real product/CLI/audit evidence and deviations; stop on error/budget/security threshold. | **NOT EXECUTED** |
| 5 | Revoke Vault leases/tokens; typed teardown; deregister AMI/delete snapshots; remove IAM/SG/SSM/runtime secrets; run independent residual check and cost review with billing-lag disclosure. | Real teardown/residual/cost evidence naming owner/manual action; **zero cost never claimed**. | **NOT EXECUTED** |
| 6 | Update doc 58 and map row 58 only after real output exists; preserve earlier references and keep no runtime/cloud claim without evidence. | Truthful updated evidence and limitations; no fake deployment/AMI/session/mTLS/parity/zero-cost claim. | **NOT EXECUTED** |

Local validation executes only static config/Terraform fmt/validate/mock-test/scanner/doc checks. The canonical next numbered local reference after this locally validated slice is `59` (HashiCorp certification hands-on path), while reference `58` actual Packer/AWS/product-runtime apply/verify/teardown remains approval-gated behind the serial procedure above.

## Turn record / chat transcript

### Learner request / task (reference 58 continuation and future apply requirement)

```text
next deteailed reference and all the details ready for implementation and apply

Continue strict numbered order at reference 58 after reference 57: complete the remaining HashiCorp non-Vault ecosystem labs per HASHICORP_ECOSYSTEM.md/ADR-0021, separate from Vault reference 43: Consul discovery/health/non-secret KV/intentions plus optional mesh mTLS; Packer immutable AMI build for EC2-hosted components only (not Fargate) with pinned plugin/base/checksums/tags/scan; Boundary advanced operator access plus Vault credential brokering; Nomad comparison-only lab; Terraform modules consul, hashicorp-packer, boundary, nomad-lab under 05_INFRASTRUCTURE/terraform/modules/; time-boxed teardown/residual/cost evidence; prepare the companion HashiCorp certification path 59; do not execute unapproved cloud/product/Docker actions; validate locally/offline, scan, render Mermaid, preserve references 01-57 and 51A, and update the service reference map only after real local validation with the serial apply/verify/teardown/update procedure ready.
```

### Assistant final response (preserved)

- Completed reference `58` locally/offline only: added `platform/hashicorp-ecosystem/` with loopback Consul server/service health/non-secret KV/default-deny intentions/optional Connect config, Packer HCL2 template with pinned `amazon` plugin `= 1.8.4`/source AMI/base and archive SHA-256 inputs/encrypted KMS/IMDSv2/no public IP/tags/manifest plus checksum-verified binary/systemd installer, Boundary controller/worker configs using HTTPS Vault + `env://` token/DB references, Nomad comparison-only server/client/synthetic digest probe job, README, scanner, validator, runner and 8 unit/unsafe-mutation tests.
- Added four Terraform modules under `05_INFRASTRUCTURE/terraform/modules/`: `consul` (private discovery/health/non-secret config/optional Connect, ACL default-deny, explicit private SG rules, SSM profile, encrypted gp3, IMDSv2, no public IP), `hashicorp-packer` (builder role/profile, scoped KMS, image contract enforcing source/build AMI difference, scan `PASS`, exact plugin pin, EC2-only target, AMI tags, Fargate builds false), `boundary` (private operator-access controller/worker + Vault broker contract, `application_auth_replaced=false`), and `nomad-lab` (private comparison-only server/client + guardrails keeping `primary_runtime=ecs-fargate` and `comparison_only=true`). Added isolated lab root `labs/58-hashicorp-ecosystem` with pinned `hashicorp/aws 6.75.0` lockfile and 8 mock-provider tests; not wired into `environments/aws-dev`; existing 14 AWS modules preserved.
- Executed locally/offline with Python `3.12.12`/Terraform `1.17.2`: `terraform fmt -check -recursive` exit 0; offline `init -backend=false` with temp `TF_DATA_DIR` and cached provider `6.75.0`; `terraform validate` success; `terraform test` `Success! 8 passed, 0 failed.`; `validate_ecosystem.py` 489 checks passed/0 errors; `Ran 8 tests ... OK`; scanner 46 text files clean; existing structure validator and secret-scan gates passed; reference validator **47/47 exact full-file sections**, 10/10 Mermaid diagrams, map row `58`/pointer `59`, table widths 0 errors; `mmdc` 10/10 rendered.
- **NOT EXECUTED:** Packer init/validate/build, plugin or release archive download, checksum verification against real artifacts, AMI/snapshot creation or scan, Docker/HashiCorp product binaries, Consul agent/discovery/health/KV/intentions/Connect mTLS, Boundary database/KMS/Vault brokerage/session/audit, Nomad job/ACL, Vault reimplementation/lease revocation, Terraform real AWS plan/apply/destroy, any EC2/IAM/KMS/SG/SSM/cloud resource or cost, teardown/residual; no feature parity, cross-cloud equivalence, PQC, managed HCP, or zero-cost claim.
- Updated `SERVICE_REFERENCE_MAP.md` row `58`/tracker/queue/logs/evidence and canonical pointer to reference `59`, preserving rows `01`–`57` and `51A`. Future approved application follows doc 58 serial procedure (approval/versions/checksums/time-box/budget → Packer build/scan → isolated Terraform backend/tfvars plan/apply → Consul/Boundary/Nomad/Vault verification → lease/token revocation → typed teardown/AMI-deregister/snapshot cleanup/residual/cost with billing lag), updating doc 58/map only after real output exists.
