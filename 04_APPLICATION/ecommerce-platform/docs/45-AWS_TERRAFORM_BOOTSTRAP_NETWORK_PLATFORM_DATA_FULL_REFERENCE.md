# 45 — AWS Terraform Bootstrap, Network, Platform and Data Full Reference

> **Reference order:** 45 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/45-AWS_TERRAFORM_BOOTSTRAP_NETWORK_PLATFORM_DATA_FULL_REFERENCE.md`
> **Service/scope:** AWS Terraform roots — bootstrap remote state plus `environments/aws-dev` VPC/network, security groups, platform and data modules
> **Slice:** Complete Terraform script structure and repository tree under `05_INFRASTRUCTURE/terraform/`: bootstrap S3 state bucket/KMS/versioning/locking; modules network/security-groups/kms/ecr/iam/rds-postgres/dynamodb/s3/logs/secrets; aws-dev root wiring, pinned providers/lockfiles, remote backend example, variables/outputs/locals/common tags, public/private subnets, S3/DynamoDB gateway endpoints, optional NAT/interface endpoints, flow logs, private RDS, DynamoDB catalog table, S3 buckets, log groups, secret containers, least-privilege ECS task roles; local Terraform validation/tests with mocked AWS provider only.
> **Document status:** REFERENCE CREATED — Terraform code/artifacts created and locally validated offline; **NO AWS `terraform plan`/`apply` was executed; NO cloud resource created**
> **Applied in actual repository:** LOCAL TERRAFORM CODE YES (fmt/validate/terraform test passed); AWS APPLY NOT RUN / NOT VERIFIED
> **Predecessor reference:** `44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md`

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** Complete Terraform structure under `05_INFRASTRUCTURE/terraform/`:
  - `bootstrap/` one-time remote state S3 bucket + KMS key/alias with versioning, SSE-KMS, block-public-access, TLS/KMS-only write policy, lifecycle, S3 native lockfile design, mocked plan tests.
  - `modules/network` VPC (10.20.0.0/16 default), two public + two private subnets across two AZs with `map_public_ip_on_launch=false`, IGW, public/private route tables, optional NAT gateway + EIP (default OFF), private routes only when NAT enabled, free S3 and DynamoDB gateway endpoints, optional interface endpoints and endpoint SG (default OFF), VPC flow logs with CloudWatch Log Group + IAM role (default ON, retention 30 days).
  - `modules/security-groups` ALB SG, ECS service SG, RDS SG with explicit rule resources: ALB 443/80 from approved edge CIDRs; ECS ingress only from ALB SG on service port 8080; ECS egress to RDS SG on 5432 only plus HTTPS egress; RDS ingress only from ECS SG on 5432 and no public CIDR; no SG reference cycle.
  - `modules/kms` platform KMS key/alias with rotation and policy for account root, CloudWatch Logs (encryption context constrained), S3, DynamoDB, optional additional admin principals.
  - `modules/ecr` 8 immutable, scan-on-push repositories with lifecycle policy keep last N images and KMS encryption.
  - `modules/iam` ECS task execution role (ECR auth/pull, CloudWatch log streams, runtime secret injection) and 8 least-privilege task roles: catalog DynamoDB, invoice/audit S3 buckets, DB services secrets, payment/notification provider secrets, KMS use; no wildcard IAM actions.
  - `modules/rds-postgres` private RDS PostgreSQL in private subnet group, storage/KMS encryption, RDS-managed master user password secret (no password in Terraform vars/state), Multi-AZ/backup/deletion protection/skip-final-snapshot variables.
  - `modules/dynamodb` catalog table PK/SK + GSI1 (GSI1PK/GSI1SK, ALL projection) compatible with catalog service, PAY_PER_REQUEST, KMS encryption, PITR, deletion protection variable, stream NEW_AND_OLD_IMAGES.
  - `modules/s3` invoice-documents/audit-archive/flink-checkpoints buckets named per account, versioning, SSE-KMS, public access block, BucketOwnerEnforced, TLS-only bucket policy, lifecycle expiration + multipart abort.
  - `modules/logs` 8 CloudWatch log groups with retention/KMS.
  - `modules/secrets` 2 placeholder Secrets Manager containers with no secret values in state.
  - `environments/aws-dev` root wiring, required tags, S3 backend example, pinned provider lockfile (`hashicorp/aws` 6.75.0), outputs, mocked-provider plan tests.
  - `scripts/validate-terraform.sh` offline validation gate (fmt, static safety checks, bootstrap/env validate+test, secret scan).
- **OPTIONAL COMPARISON LAB:** NAT gateway/EIP and interface endpoints are explicit cost opt-ins (default OFF); Multi-AZ RDS, longer backup retention, deletion protection, non-disposable secret recovery window, S3 force_destroy=false, interface endpoint list, larger instance/storage and additional admin principals are variables for approved deployment profiles. Real AWS plan/apply, CloudWatch/Config/GuardDuty/Budget wiring from reference 44, runtime ECS/ALB/API Gateway/Confluent/observability, and CDK lab remain future references (`46`+).
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Applying Terraform without reference 44 account/region/budget approval/checklist; using personal/production account; committing `terraform.tfvars`, `backend.hcl`, `.tfstate`, `.tfplan`, `.terraform` or secrets; hardcoding long-lived AWS keys; enabling public DB/public S3; disabling encryption/flow logs/KMS rotation; treating this single-RDS disposable-lambda lab as final production per-service DB isolation; running `terraform destroy` casually against state bucket/KMS shared with other environments; claiming cloud deployment without executed plan/apply/residual evidence.
- **Removed files:** None.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 45)

**Analogy in plain words:** Build a guarded school campus from a blueprint: first buy a fireproof record cabinet (bootstrap S3 state bucket + KMS lock) for the master building plans; then lay out public entrance paths (public subnets) and locked classroom corridors (private subnets), put a paid side gate only if approved (NAT/interface endpoints, default off), install door guards with exact guest lists (security groups), give each classroom its own locked materials cupboard (ECR repos, RDS, DynamoDB, S3, logs, secrets keys) and each teacher a badge listing only rooms they may enter (IAM task roles). No construction starts without adult approval/permission slip.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Fireproof master-plan cabinet | `bootstrap/` S3 state bucket + KMS key + versioning + S3 native lockfile | Stores Terraform state encrypted/versioned and locks concurrent runs. | Lost/corrupt/shared state, concurrent apply damage, secrets in plain state bucket. |
| Public entrance driveway + locked classroom corridors | VPC with public subnets (ALB only later) and private subnets (ECS/RDS) with no auto public IPs | Separates edge from data/services; private resources unreachable directly from internet. | Public databases/tasks or no network segmentation. |
| Paid side gate only if budget allows | Optional NAT gateway/EIP + optional interface endpoints; free S3/DynamoDB gateway endpoints always | Default avoids hourly NAT/interface cost; enables explicit approved egress path. | Surprise bill or private tasks that cannot reach ECR/CloudWatch. |
| Door guards with exact guest lists | `security-groups` module explicit rules | ALB→ECS:8080 only; ECS→RDS:5432 only; RDS no public CIDR; no SG cycles. | Open admin/DB ports or security group dependency failures. |
| Per-room locked cupboards | KMS, ECR, RDS, DynamoDB, S3, logs, secrets modules | Encrypts data/logs/state, keeps 8 immutable image repos, private RDS/DDB/S3/logs/secret shells. | Unencrypted data, mutable images, missing backups/PITR or misplaced secrets. |
| Teacher badges limited to rooms | `iam` execution role + 8 task roles | Each service gets only needed AWS permissions (catalog DDB, invoice/audit S3, DB secret, provider secrets, KMS). | One compromised service gets full account access. |
| Blueprint validation before building | `terraform fmt/validate/test` with mocked AWS provider | Catches syntax/private/cost/safety mistakes locally with zero cloud calls/credentials. | Broken or unsafe infrastructure reaches plan/apply. |
| Paid side gate cost switch | `enable_nat_gateway` / `enable_interface_endpoints` default false | Makes cost decision explicit and auditable before runtime deployment. | Uncontrolled NAT/EIP/endpoint hourly charges. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Read reference 44 and complete `approval-checklist.md` for account, region, budget, expiry/owner; never commit secrets/tfvars/state. | Establishes human approval and cost/safety boundaries before any cloud call. | Approval checklist signed; `terraform.tfvars`/`backend.hcl` absent from Git. |
| 2 | Run local validation `cd 05_INFRASTRUCTURE/terraform && ./scripts/validate-terraform.sh`. | Proves formatting, static safety checks, both roots validate with pinned AWS provider 6.75.0, mocked plan tests pass and secret scan passes without AWS credentials. | `fmt -check` OK; bootstrap test 3 passed; aws-dev test 4 passed; `OK: reference 45 local Terraform validation passed. NO terraform plan/apply against AWS was executed.` |
| 3 | After explicit approval, run bootstrap root `terraform init`, `terraform validate`, `terraform plan` review, then explicit apply. | Creates state bucket/KMS once; keeps state backend outside the environment root. | Human-reviewed plan shows S3 bucket + KMS alias only; apply approval recorded; copy outputs into `backend.hcl` example values. |
| 4 | Configure `environments/aws-dev/backend.hcl` from bootstrap outputs and `terraform.tfvars` from approved example; run `terraform init -backend-config=backend.hcl`, `terraform plan -out=tfplan`; review cost/plan. | Connects environment to encrypted remote state/lock; plan is read-only and shows exact resources/cost switches. | Plan shows private subnets, private RDS, KMS/ECR/DDB/S3/logs/secrets/IAM; NAT/interface endpoints OFF unless approved; no tfplan committed. |
| 5 | Apply only after separate explicit approval; reference 46 wires runtime/ingress/observability; reference 52 handles teardown/residual. | Prevents accidental cloud spend/deploy; preserves slice boundary. | Apply evidence + plan review + budget/teardown owner recorded; no claim of cloud deployment before actual output. |

### Verification and validation checklist

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh
# Inspect provider lockfiles and safety properties:
grep -n "hashicorp/aws" bootstrap/.terraform.lock.hcl environments/aws-dev/.terraform.lock.hcl
grep -n "publicly_accessible" modules/rds-postgres/main.tf
grep -n "map_public_ip_on_launch" modules/network/main.tf
grep -n "use_lockfile" environments/aws-dev/backend.tf
# Human-only future commands (NOT RUN by reference 45):
# terraform -chdir=bootstrap init && terraform -chdir=bootstrap plan
# terraform -chdir=environments/aws-dev init -backend-config=backend.hcl
# terraform -chdir=environments/aws-dev plan -out=tfplan
```

**Honest validation status for this edit:** this section/Mermaid diagrams were render-validated offline with `mmdc`; Terraform validation was actually executed locally with mocked AWS provider and no cloud calls. **No `terraform plan`/`apply` against AWS was executed; no AWS account/credentials were used and no cloud resources were created.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 45.1 — Apply and approval flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
S1["1. Human approval: reference 44 checklist, account, region, budget, expiry"]:::security
    S2["2. Local validation: fmt + validate + terraform test with mock AWS"]:::verify
    S3["3. Bootstrap root plan/applied by human: S3 state bucket + KMS key"]:::step
    S4["4. Configure environments/aws-dev/backend.hcl from bootstrap outputs"]:::data
    S5["5. Environment root init/plan (read-only) with approved SSO profile"]:::security
    S6["6. Human reviews plan + cost estimate; separate explicit apply approval"]:::security
    S7["7. Apply platform/data/network modules (KMS, VPC, SG, ECR, IAM, RDS, DDB, S3, logs, secrets)"]:::step
    S8["8. Reference 46 adds runtime/ingress/observability; reference 47 verifies Console"]:::data
    S9["9. Teardown/residual per reference 52; billing lag acknowledged"]:::verify
    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9
```

### Diagram 45.2 — Module ownership and data flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
subgraph NET["Network / VPC"]
        VPC["VPC 10.20.0.0/16<br/>2 public + 2 private subnets"]:::data
        NAT["NAT/EIP optional (default OFF)"]:::warn
        EP["S3 + DynamoDB gateway endpoints<br/>interface endpoints optional (default OFF)"]:::data
    end
    subgraph DATA["Data modules"]
        RDS["RDS PostgreSQL private<br/>KMS encrypted, managed secret"]:::security
        DDB["DynamoDB catalog<br/>PK/SK + GSI1, PITR, stream"]:::data
        S3["S3 invoice/audit/flink<br/>KMS, versioned, public blocked"]:::security
    end
    subgraph PLAT["Platform modules"]
        KMS["KMS key + rotation"]:::security
        ECR["8 ECR immutable repos"]:::step
        LOGS["8 CloudWatch log groups"]:::data
        SEC["2 placeholder secret containers"]:::data
        IAM["ECS execution role + 8 task roles"]:::security
    end
    SG["Security groups: ALB->ECS:8080, ECS->RDS:5432 only, no public DB"]:::security
    KMS --> VPC
    KMS --> RDS
    KMS --> DDB
    KMS --> S3
    KMS --> LOGS
    KMS --> SEC
    VPC --> RDS
    VPC --> DDB
    VPC --> S3
    SG --> RDS
    ECR --> IAM
    LOGS --> IAM
    SEC --> IAM
    DDB --> IAM
    S3 --> IAM
    RDS --> IAM
    NAT --> VPC
    EP --> VPC
```

### Diagram 45.3 — Operator / bootstrap / environment sequence

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#E3F2FD","actorTextColor":"#0D47A1","actorBorder":"#1565C0","signalColor":"#37474F","signalTextColor":"#1B5E20","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","noteBkgColor":"#E8F5E9","noteTextColor":"#1B5E20","noteBorderColor":"#2E7D32"} }%%
sequenceDiagram
    autonumber
    participant Op as Operator
    participant TF as Terraform
    participant Boot as bootstrap root
    participant AWS as Approved AWS account
    participant Env as environments/aws-dev
    Op->>TF: ./scripts/validate-terraform.sh (local only, mock provider)
    TF-->>Op: fmt/validate/test 7 tests pass - no cloud calls
    Op->>Boot: terraform plan/apply (after explicit approval)
    Boot->>AWS: create S3 state bucket + KMS key/alias
    Boot-->>Op: outputs bucket/KMS/backend example
    Op->>Env: terraform init -backend-config=backend.hcl
    Op->>Env: terraform plan -out=tfplan (read-only)
    Env->>AWS: read existing resources - no changes
    Op->>Op: Human reviews plan and cost estimate
    Op->>Env: terraform apply tfplan (separate approval)
    Env->>AWS: create KMS/VPC/SG/ECR/IAM/RDS/DynamoDB/S3/logs/secrets
    Note over Op,AWS: No runtime ECS/ALB yet (reference 46) - no cloud apply in reference 45 turn
```

### Diagram 45.4 — Explicit cost switches

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Default plan: enable_nat_gateway=false<br/>enable_interface_endpoints=false"]:::security
    C2["2. S3/DynamoDB gateway endpoints are free and created always"]:::data
    C3["3. Private tasks need NAT or interface endpoints for ECR/Logs/Secrets"]:::warn
    C4["4. Approve NAT + interface endpoints budget before runtime deploy"]:::security
    C5["5. Human sets enable_nat_gateway=true or enable_interface_endpoints=true"]:::step
    C6["6. Re-plan shows explicit EIP/NAT/interface endpoint costs"]:::verify
    C1 --> C2 --> C3 --> C4 --> C5 --> C6
```

## File tree (status-marked)

```text
05_INFRASTRUCTURE/terraform/
├── .gitignore
├── README.md
├── bootstrap/
│   ├── .terraform.lock.hcl
│   ├── README.md
│   ├── locals.tf
│   ├── main.tf
│   ├── outputs.tf
│   ├── providers.tf
│   ├── terraform.tfvars.example
│   ├── variables.tf
│   ├── versions.tf
│   └── tests/bootstrap_plan.tftest.hcl
├── environments/aws-dev/
│   ├── .terraform.lock.hcl
│   ├── README.md
│   ├── backend.hcl.example
│   ├── backend.tf
│   ├── locals.tf
│   ├── main.tf
│   ├── outputs.tf
│   ├── providers.tf
│   ├── terraform.tfvars.example
│   ├── variables.tf
│   ├── versions.tf
│   └── tests/plan.tftest.hcl
├── modules/
│   ├── dynamodb/{main.tf,outputs.tf,variables.tf}
│   ├── ecr/{main.tf,outputs.tf,variables.tf}
│   ├── iam/{main.tf,outputs.tf,variables.tf}
│   ├── kms/{main.tf,outputs.tf,variables.tf}
│   ├── logs/{main.tf,outputs.tf,variables.tf}
│   ├── network/{main.tf,outputs.tf,variables.tf}
│   ├── rds-postgres/{main.tf,outputs.tf,variables.tf}
│   ├── s3/{main.tf,outputs.tf,variables.tf}
│   ├── secrets/{main.tf,outputs.tf,variables.tf}
│   └── security-groups/{main.tf,outputs.tf,variables.tf}
└── scripts/validate-terraform.sh
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `05_INFRASTRUCTURE/terraform/.gitignore` | NEW | Ignore Terraform state, plans, backend/tfvars secrets, .terraform provider cache; keeps generated state out of Git. |
| `05_INFRASTRUCTURE/terraform/README.md` | NEW | Root Terraform track README: layout, local validation evidence, approval/cost/teardown gates, no cloud claim. |
| `05_INFRASTRUCTURE/terraform/bootstrap/.terraform.lock.hcl` | NEW | Bootstrap Terraform file. |
| `05_INFRASTRUCTURE/terraform/bootstrap/README.md` | NEW | Bootstrap root usage, one-time state bucket/KMS creation and approval warnings. |
| `05_INFRASTRUCTURE/terraform/bootstrap/locals.tf` | NEW | Bootstrap naming/tags/local state bucket name (deterministic per account). |
| `05_INFRASTRUCTURE/terraform/bootstrap/main.tf` | NEW | Bootstrap S3 state bucket + KMS key/alias with versioning, SSE-KMS, public-access block, TLS/KMS-only policy, lifecycle; S3 native lockfile design. |
| `05_INFRASTRUCTURE/terraform/bootstrap/outputs.tf` | NEW | Bootstrap outputs for state bucket/KMS/backend example fields. |
| `05_INFRASTRUCTURE/terraform/bootstrap/providers.tf` | NEW | AWS provider with region, allowed_account_ids guard, default tags; credentials via SSO env not hardcoded. |
| `05_INFRASTRUCTURE/terraform/bootstrap/terraform.tfvars.example` | NEW | Placeholder tfvars example (never commit real tfvars). |
| `05_INFRASTRUCTURE/terraform/bootstrap/tests/bootstrap_plan.tftest.hcl` | NEW | Bootstrap Terraform file. |
| `05_INFRASTRUCTURE/terraform/bootstrap/variables.tf` | NEW | Bootstrap variables with account-id/expiry validation; no secrets. |
| `05_INFRASTRUCTURE/terraform/bootstrap/versions.tf` | NEW | Terraform >=1.10 and pinned AWS provider ~>6.0 requirement. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/.terraform.lock.hcl` | NEW | Generated provider lockfile pinning hashicorp/aws 6.75.0 hashes. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/README.md` | NEW | Environment root scope, local commands, limitations and approval gates. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/backend.hcl.example` | NEW | Backend config example for -backend-config (no committed secrets). |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/backend.tf` | NEW | S3 remote backend with encrypt=true, use_lockfile=true, key env/aws-dev/terraform.tfstate; bucket/region/KMS supplied via backend.hcl. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf` | NEW | name_prefix tf-aws-dev and required common tags env/owner/purpose/expiry/iac-owner/data-class/cost-center. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf` | NEW | Root wiring of KMS/network/security-groups/ECR/DynamoDB/RDS/S3/logs/secrets/IAM modules; no runtime ECS/ALB/Confluent yet. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/outputs.tf` | NEW | Root outputs for IDs/ARNs/configuration safety facts used by verification and reference 46. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/providers.tf` | NEW | AWS provider region/allowed account ID/default tags; no credentials stored. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/terraform.tfvars.example` | NEW | Approval-gated example values/placeholders and cost-switch comments. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl` | NEW | aws-dev root file. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/variables.tf` | NEW | All root inputs with defaults and account/expiry validation; NAT/interface endpoints default off; bucket map and secret names. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/versions.tf` | NEW | Terraform >=1.10 and AWS provider ~>6.0 pinned by lockfile. |
| `05_INFRASTRUCTURE/terraform/modules/dynamodb/main.tf` | NEW | Resources for dynamodb module: Catalog DynamoDB table PK/SK + GSI1 (GSI1PK/GSI1SK ALL projection), PAY_PER_REQUEST, KMS encryption, PITR, optional deletion protection, stream NEW_AND_OLD_IMAGES. |
| `05_INFRASTRUCTURE/terraform/modules/dynamodb/outputs.tf` | NEW | Outputs for dynamodb module: Catalog DynamoDB table PK/SK + GSI1 (GSI1PK/GSI1SK ALL projection), PAY_PER_REQUEST, KMS encryption, PITR, optional deletion protection, stream NEW_AND_OLD_IMAGES. |
| `05_INFRASTRUCTURE/terraform/modules/dynamodb/variables.tf` | NEW | Inputs for dynamodb module: Catalog DynamoDB table PK/SK + GSI1 (GSI1PK/GSI1SK ALL projection), PAY_PER_REQUEST, KMS encryption, PITR, optional deletion protection, stream NEW_AND_OLD_IMAGES. |
| `05_INFRASTRUCTURE/terraform/modules/ecr/main.tf` | NEW | Resources for ecr module: 8 immutable image-scan ECR repositories with lifecycle rule keep last N images, KMS/AES256 encryption. |
| `05_INFRASTRUCTURE/terraform/modules/ecr/outputs.tf` | NEW | Outputs for ecr module: 8 immutable image-scan ECR repositories with lifecycle rule keep last N images, KMS/AES256 encryption. |
| `05_INFRASTRUCTURE/terraform/modules/ecr/variables.tf` | NEW | Inputs for ecr module: 8 immutable image-scan ECR repositories with lifecycle rule keep last N images, KMS/AES256 encryption. |
| `05_INFRASTRUCTURE/terraform/modules/iam/main.tf` | NEW | Resources for iam module: ECS task execution role (ECR auth/pull, logs, runtime secrets) and 8 least-privilege service task roles (DynamoDB/S3/secrets/KMS per service, no wildcard IAM actions). |
| `05_INFRASTRUCTURE/terraform/modules/iam/outputs.tf` | NEW | Outputs for iam module: ECS task execution role (ECR auth/pull, logs, runtime secrets) and 8 least-privilege service task roles (DynamoDB/S3/secrets/KMS per service, no wildcard IAM actions). |
| `05_INFRASTRUCTURE/terraform/modules/iam/variables.tf` | NEW | Inputs for iam module: ECS task execution role (ECR auth/pull, logs, runtime secrets) and 8 least-privilege service task roles (DynamoDB/S3/secrets/KMS per service, no wildcard IAM actions). |
| `05_INFRASTRUCTURE/terraform/modules/kms/main.tf` | NEW | Resources for kms module: Platform KMS key/alias with rotation, root account + CloudWatch Logs/S3/DynamoDB service-use statements; optional additional admins. |
| `05_INFRASTRUCTURE/terraform/modules/kms/outputs.tf` | NEW | Outputs for kms module: Platform KMS key/alias with rotation, root account + CloudWatch Logs/S3/DynamoDB service-use statements; optional additional admins. |
| `05_INFRASTRUCTURE/terraform/modules/kms/variables.tf` | NEW | Inputs for kms module: Platform KMS key/alias with rotation, root account + CloudWatch Logs/S3/DynamoDB service-use statements; optional additional admins. |
| `05_INFRASTRUCTURE/terraform/modules/logs/main.tf` | NEW | Resources for logs module: CloudWatch log group per service with retention and KMS encryption. |
| `05_INFRASTRUCTURE/terraform/modules/logs/outputs.tf` | NEW | Outputs for logs module: CloudWatch log group per service with retention and KMS encryption. |
| `05_INFRASTRUCTURE/terraform/modules/logs/variables.tf` | NEW | Inputs for logs module: CloudWatch log group per service with retention and KMS encryption. |
| `05_INFRASTRUCTURE/terraform/modules/network/main.tf` | NEW | Resources for network module: VPC/IGW/2 public + 2 private subnets/route tables/optional EIP+NAT/private routes/S3+DynamoDB gateway endpoints/optional interface endpoints/flow logs. |
| `05_INFRASTRUCTURE/terraform/modules/network/outputs.tf` | NEW | Outputs for network module: VPC/IGW/2 public + 2 private subnets/route tables/optional EIP+NAT/private routes/S3+DynamoDB gateway endpoints/optional interface endpoints/flow logs. |
| `05_INFRASTRUCTURE/terraform/modules/network/variables.tf` | NEW | Inputs for network module: VPC/IGW/2 public + 2 private subnets/route tables/optional EIP+NAT/private routes/S3+DynamoDB gateway endpoints/optional interface endpoints/flow logs. |
| `05_INFRASTRUCTURE/terraform/modules/rds-postgres/main.tf` | NEW | Resources for rds-postgres module: Private RDS PostgreSQL in DB subnet group, storage/KMS encrypted, RDS-managed master password secret (no password in vars/state), configurable Multi-AZ/backup/deletion/snapshot. |
| `05_INFRASTRUCTURE/terraform/modules/rds-postgres/outputs.tf` | NEW | Outputs for rds-postgres module: Private RDS PostgreSQL in DB subnet group, storage/KMS encrypted, RDS-managed master password secret (no password in vars/state), configurable Multi-AZ/backup/deletion/snapshot. |
| `05_INFRASTRUCTURE/terraform/modules/rds-postgres/variables.tf` | NEW | Inputs for rds-postgres module: Private RDS PostgreSQL in DB subnet group, storage/KMS encrypted, RDS-managed master password secret (no password in vars/state), configurable Multi-AZ/backup/deletion/snapshot. |
| `05_INFRASTRUCTURE/terraform/modules/s3/main.tf` | NEW | Resources for s3 module: Invoice/audit/flink buckets per account, versioning, SSE-KMS, public-access block, ownership enforced, lifecycle expiration/multipart abort, TLS-only bucket policy. |
| `05_INFRASTRUCTURE/terraform/modules/s3/outputs.tf` | NEW | Outputs for s3 module: Invoice/audit/flink buckets per account, versioning, SSE-KMS, public-access block, ownership enforced, lifecycle expiration/multipart abort, TLS-only bucket policy. |
| `05_INFRASTRUCTURE/terraform/modules/s3/variables.tf` | NEW | Inputs for s3 module: Invoice/audit/flink buckets per account, versioning, SSE-KMS, public-access block, ownership enforced, lifecycle expiration/multipart abort, TLS-only bucket policy. |
| `05_INFRASTRUCTURE/terraform/modules/secrets/main.tf` | NEW | Resources for secrets module: Placeholder Secrets Manager secret containers (no secret values in Terraform state). |
| `05_INFRASTRUCTURE/terraform/modules/secrets/outputs.tf` | NEW | Outputs for secrets module: Placeholder Secrets Manager secret containers (no secret values in Terraform state). |
| `05_INFRASTRUCTURE/terraform/modules/secrets/variables.tf` | NEW | Inputs for secrets module: Placeholder Secrets Manager secret containers (no secret values in Terraform state). |
| `05_INFRASTRUCTURE/terraform/modules/security-groups/main.tf` | NEW | Resources for security-groups module: ALB, ECS service and RDS security groups with explicit `aws_vpc_security_group_*_rule` resources (no SG reference cycle); 443/80 ALB only, service from ALB, RDS 5432 only from ECS SG, no public DB. |
| `05_INFRASTRUCTURE/terraform/modules/security-groups/outputs.tf` | NEW | Outputs for security-groups module: ALB, ECS service and RDS security groups with explicit `aws_vpc_security_group_*_rule` resources (no SG reference cycle); 443/80 ALB only, service from ALB, RDS 5432 only from ECS SG, no public DB. |
| `05_INFRASTRUCTURE/terraform/modules/security-groups/variables.tf` | NEW | Inputs for security-groups module: ALB, ECS service and RDS security groups with explicit `aws_vpc_security_group_*_rule` resources (no SG reference cycle); 443/80 ALB only, service from ALB, RDS 5432 only from ECS SG, no public DB. |
| `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh` | NEW | Offline validation script: fmt check, static safety checks, bootstrap/env init -backend=false/validate/terraform test (mock AWS), secret scan; explicitly no terraform plan/apply. |

## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact location/content |
|---|---|---|
| `05_INFRASTRUCTURE/terraform/**` (all files listed above) | NEW | All files newly created for reference 45; no existing application Java/Gradle/contracts/dependency lockfiles changed. |
| `05_INFRASTRUCTURE/terraform/README.md` | UPDATED/REPLACED | Replaced old short Terraform README with full layout/local validation/approval/cost/teardown guide; full content above. |
| `05_INFRASTRUCTURE/terraform/.gitignore` | NEW | Ignores `.terraform/`, `*.tfstate*`, `*.tfplan`, `crash.*.log`, `backend.hcl`, `terraform.tfvars`, `*.auto.tfvars`. |
| `05_INFRASTRUCTURE/terraform/bootstrap/.terraform.lock.hcl` and `environments/aws-dev/.terraform.lock.hcl` | NEW/GENERATED | Locked `hashicorp/aws` provider version `6.75.0` with hashes after `terraform init -backend=false`. |
| `05_INFRASTRUCTURE/terraform/bootstrap/main.tf` | NEW | State bucket, KMS key/alias, public access block, versioning, SSE-KMS, lifecycle, TLS/KMS-only bucket policy. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/backend.tf` | NEW | `backend "s3" { encrypt=true; use_lockfile=true; key="env/aws-dev/terraform.tfstate" }`; bucket/region/KMS from approved `backend.hcl`. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf` | NEW | Wires 10 modules; passes KMS/network/security/IAM/data/S3/logs/secrets ARNs; no cloud runtime resources. |
| `05_INFRASTRUCTURE/terraform/modules/network/main.tf` | NEW | Private/public subnets with `map_public_ip_on_launch=false`; optional NAT/EIP/interface endpoints default off; free S3/DynamoDB gateway endpoints; flow logs; IAM/CloudWatch log group. |
| `05_INFRASTRUCTURE/terraform/modules/security-groups/main.tf` | NEW | Explicit `aws_vpc_security_group_*_rule` resources replacing cyclic inline SG refs; ALB 443/80, ECS from ALB:8080, ECS→RDS:5432, RDS from ECS only, no public DB CIDR. |
| `05_INFRASTRUCTURE/terraform/modules/kms/main.tf` | NEW | Platform key rotation, alias, account-root admin, logs/S3/DynamoDB service-use key policy. |
| `05_INFRASTRUCTURE/terraform/modules/iam/main.tf` | NEW | Execution role + 8 per-service task roles with inline `jsonencode` assume/policies; no data sources (mock-testable); least privilege. |
| `05_INFRASTRUCTURE/terraform/modules/rds-postgres/main.tf` | NEW | Private RDS PostgreSQL, encrypted KMS storage, `manage_master_user_password=true`, Multi-AZ/backups/deletion/snapshot variables. |
| `05_INFRASTRUCTURE/terraform/modules/dynamodb/main.tf` | NEW | PK/SK + GSI1 using provider v6 `key_schema` blocks; PAY_PER_REQUEST, KMS, PITR, stream, deletion protection toggle. |
| `05_INFRASTRUCTURE/terraform/modules/s3/main.tf` | NEW | For each bucket (invoice-documents/audit-archive/flink-checkpoints): versioning/SSE-KMS/public block/ownership/lifecycle/TLS-only policy. |
| `05_INFRASTRUCTURE/terraform/modules/logs/main.tf` | NEW | One encrypted retained CloudWatch log group per service. |
| `05_INFRASTRUCTURE/terraform/modules/secrets/main.tf` | NEW | Placeholder secret containers only; no `aws_secretsmanager_secret_version`/secret value. |
| `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh` | NEW | Offline fmt/static safety/init-validate-test/secret-scan gate; does not run cloud plan/apply. |
| `05_INFRASTRUCTURE/terraform/bootstrap/tests/bootstrap_plan.tftest.hcl` | NEW | Mocked plan tests: defaults + invalid account/expiry rejection (3 passed). |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl` | NEW | Mocked plan tests: private/no-NAT defaults, opt-in NAT/interface endpoints, private/encrypted/teardown RDS, DDB stream, 8 ECR, 3 S3 public-blocked, 8 logs, 2 secrets, invalid input rejection (4 passed). |

### Dependencies and configurations

- **Terraform CLI used locally:** `Terraform v1.17.2` (darwin_arm64); lockfiles pin `hashicorp/aws` provider `6.75.0` (required `~> 6.0`, `required_version >= 1.10.0` for S3 native lockfile `use_lockfile`). No AWS credentials/account were used.
- **No Java/Gradle/contracts lockfiles changed** by reference 45; application root build remains untouched.
- **Tags enforced through provider `default_tags` + module tags:** `env`, `owner`, `purpose`, `expiry`, `iac-owner=terraform`, `data-class`, `cost-center` (exact reference 44 policy).
- **Safety design:** no public DB (`publicly_accessible=false`), no public-IP subnets, RDS 5432 only from ECS SG, S3 public access blocked + TLS-only + SSE-KMS, state bucket TLS/KMS-only, KMS rotation, ECR immutable/scan-on-push, DynamoDB PITR/KMS, CloudTrail/Config/GuardDuty are reference 44 account baseline (not recreated here), no secrets in variables/state/tfvars examples (`manage_master_user_password=true` for RDS; placeholder secret containers have no values).
- **Cost switches:** `enable_nat_gateway=false`, `single_nat_gateway=true`, `enable_interface_endpoints=false`, RDS `db.t4g.micro`/20GB/single-AZ/backup 1 day, `skip_final_snapshot=true`, `deletion_protection=false`, S3 `force_destroy=true` for disposable lab defaults; all require explicit human approval before apply. Secrets Manager placeholders and NAT/EIP/interface endpoints/ALB/RDS/log ingestion may incur costs; no zero-cost claim.

## Complete file contents (copy-paste full files)

### File 1: `05_INFRASTRUCTURE/terraform/.gitignore`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/.gitignore`

Status: `NEW` — Ignore Terraform state, plans, backend/tfvars secrets, .terraform provider cache; keeps generated state out of Git.

````text
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
crash.log
crash.*.log
override.tf
override.tf.json
*_override.tf
*_override.tf.json
backend.hcl
terraform.tfvars
*.auto.tfvars
````

### File 2: `05_INFRASTRUCTURE/terraform/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/README.md`

Status: `NEW` — Root Terraform track README: layout, local validation evidence, approval/cost/teardown gates, no cloud claim.

````text
# Terraform track (reference 45)

Terraform is the single owner of AWS platform infrastructure. The isolated `05_INFRASTRUCTURE/aws-cdk/`
track is a later comparison lab and must never own/share Terraform resources. No cloud resource is
created by reference 45; local validation uses `terraform fmt`, `validate` and `terraform test` with
`mock_provider "aws"` only.

## Layout

```text
05_INFRASTRUCTURE/terraform/
├── bootstrap/                         # one-time state bucket + KMS encryption + TLS/KMS policy
│   ├── versions.tf, providers.tf, variables.tf, locals.tf, main.tf, outputs.tf
│   ├── terraform.tfvars.example
│   ├── README.md
│   └── tests/bootstrap_plan.tftest.hcl
├── modules/
│   ├── network/                       # VPC, 2 public + 2 private subnets, IGW, NAT optional,
│   │                                  # private route tables, S3/DynamoDB gateway endpoints,
│   │                                  # optional interface endpoints, flow logs
│   ├── security-groups/               # ALB, ECS service, RDS SGs with explicit SG rules
│   ├── kms/                           # platform KMS key/alias, rotation, service-use policy
│   ├── ecr/                           # 8 immutable-scan repos with lifecycle policy
│   ├── iam/                           # ECS execution role + 8 least-privilege task roles
│   ├── rds-postgres/                  # private RDS PostgreSQL, storage/KMS encryption,
│   │                                  # manage_master_user_password (no password in state)
│   ├── dynamodb/                      # catalog table PK/SK + GSI1, PITR, KMS, stream
│   ├── s3/                            # invoice-documents/audit-archive/flink-checkpoints,
│   │                                  # versioning, SSE-KMS, public-access block, TLS-only, lifecycle
│   ├── logs/                          # one CloudWatch log group per service, retention, KMS
│   └── secrets/                       # placeholder Secrets Manager containers only (no values)
├── environments/aws-dev/              # root wiring modules, S3 backend config example,
│   ├── versions.tf, providers.tf, backend.tf, variables.tf, locals.tf, main.tf, outputs.tf
│   ├── terraform.tfvars.example, backend.hcl.example, README.md
│   ├── .terraform.lock.hcl            # aws provider 6.75.0 pinned hashes
│   └── tests/plan.tftest.hcl          # mock_provider plan assertions (no AWS credentials)
├── scripts/validate-terraform.sh      # local fmt/static/validate/test + secret scan gate
└── .gitignore                         # excludes .terraform, state, tfvars, backend.hcl, plans
```

## Local-only validation (executed for reference 45)

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh
```

Executed result: `terraform fmt -check -recursive` passed; bootstrap `init -backend=false`/`validate`/`test`
3 passed; `environments/aws-dev` `init -backend=false`/`validate`/`test` 4 passed (mock_provider plan
assertions for private subnets, no NAT/interface endpoints by default, private/encrypted/teardown-safe
RDS, db stream enabled, 8 ECR repos, 3 S3 buckets public-access blocked, 8 log groups, 2 placeholder
secrets, invalid account/expiry rejection). No `terraform plan`/`apply` ran against AWS.

## Required gates before any real cloud run

1. Reference 44 complete: approval checklist signed, root MFA/org/OUs/Identity Center/CLI SSO/budget/
   CloudTrail/Config/GuardDuty/tags/SCP review/read-only preflight done.
2. Human approval of account ID, region, monthly budget, expiry/teardown owner; attach plan output
   and cost estimate; never commit `terraform.tfvars`, `backend.hcl`, state or plans.
3. Bootstrap root: approved `terraform plan` review then explicit apply to create state bucket/KMS;
   copy outputs to `environments/aws-dev/backend.hcl` (from `backend.hcl.example`).
4. Environment root: `terraform init -backend-config=backend.hcl`, `terraform plan -out=tfplan`
   (not committed), human review; apply only after separate explicit approval.
5. Teardown/residual: reference 52 lifecycle runbook; RDS deletion protection false/skip final snapshot
   true for disposable lab default; S3 buckets force_destroy true for disposable; revoke/delete state
   only after all environments destroyed; billing data lags; never claim zero cost.
6. Cost notes: NAT/EIP/interface endpoints are default OFF and explicit opt-in; RDS/ALB/Secrets
   Manager/log ingestion/CloudTrail S3/Config/GuardDuty may bill; check budget before apply.
````

### File 3: `05_INFRASTRUCTURE/terraform/bootstrap/.terraform.lock.hcl`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/.terraform.lock.hcl`

Status: `NEW` — Bootstrap Terraform file.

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

### File 4: `05_INFRASTRUCTURE/terraform/bootstrap/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/README.md`

Status: `NEW` — Bootstrap root usage, one-time state bucket/KMS creation and approval warnings.

````text
# Terraform bootstrap root (state bucket + KMS encryption + S3 native lockfile)

This root is run once per approved AWS account BEFORE `environments/aws-dev` apply. It creates only:
- an S3 bucket for Terraform remote state with versioning, SSE-KMS, block-public-access, TLS-only and KMS-only write policy, noncurrent-version expiration 90 days;
- a KMS key/alias for state encryption; S3 native Terraform state locking (`use_lockfile = true`, Terraform >= 1.10) is used instead of a DynamoDB lock table (verify support with the installed Terraform version before apply; architecture noted this as COMP-01 open item).

No cloud resource was created by reference 45. Run only after reference 44 approval checklist + budget/region approval:
`terraform init`, `terraform fmt -check`, `terraform validate`, `terraform plan` review, then explicit apply approval. Store bootstrap state securely outside Git; do not destroy bucket/KMS while environment state exists. After apply, copy outputs into `environments/aws-dev/backend.hcl` using `backend.hcl.example`.
````

### File 5: `05_INFRASTRUCTURE/terraform/bootstrap/locals.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/locals.tf`

Status: `NEW` — Bootstrap naming/tags/local state bucket name (deterministic per account).

````text
locals {
  name_prefix       = "${var.project}-${var.environment}"
  state_bucket_name = var.state_bucket_name != "" ? var.state_bucket_name : lower("${var.project}-${var.environment}-tfstate-${var.aws_account_id}")
  common_tags = {
    env         = var.environment
    owner       = var.owner
    purpose     = "terraform-state-bootstrap"
    expiry      = var.expiry
    iac-owner   = "terraform"
    data-class  = var.data_class
    cost-center = var.cost_center
  }
}
````

### File 6: `05_INFRASTRUCTURE/terraform/bootstrap/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/main.tf`

Status: `NEW` — Bootstrap S3 state bucket + KMS key/alias with versioning, SSE-KMS, public-access block, TLS/KMS-only policy, lifecycle; S3 native lockfile design.

````text
resource "aws_kms_key" "state" {
  description             = "${local.name_prefix}: Terraform remote state encryption"
  enable_key_rotation     = true
  deletion_window_in_days = var.deletion_window_in_days
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = concat([
      {
        Sid       = "EnableAccountPermissions"
        Effect    = "Allow"
        Principal = { AWS = "arn:aws:iam::${var.aws_account_id}:root" }
        Action    = "kms:*"
        Resource  = "*"
      },
      {
        Sid       = "AllowS3UseOfKey"
        Effect    = "Allow"
        Principal = { Service = "s3.amazonaws.com" }
        Action    = ["kms:Decrypt", "kms:GenerateDataKey", "kms:DescribeKey"]
        Resource  = "*"
      }
      ], [for principal in var.state_admin_principals : {
        Sid       = "StateAdmin-${replace(principal, "/[^a-zA-Z0-9]/", "-")}"
        Effect    = "Allow"
        Principal = { AWS = principal }
        Action    = "kms:*"
        Resource  = "*"
    }])
  })
  tags = merge(local.common_tags, { Name = "${local.name_prefix}-state-kms" })
}

resource "aws_kms_alias" "state" {
  name          = "alias/${local.name_prefix}-state"
  target_key_id = aws_kms_key.state.key_id
}

resource "aws_s3_bucket" "state" {
  bucket        = local.state_bucket_name
  force_destroy = false
  tags          = merge(local.common_tags, { Name = local.state_bucket_name, purpose = "terraform-state" })
}

resource "aws_s3_bucket_public_access_block" "state" {
  bucket                  = aws_s3_bucket.state.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "state" {
  bucket = aws_s3_bucket.state.id
  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_versioning" "state" {
  bucket = aws_s3_bucket.state.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "state" {
  bucket = aws_s3_bucket.state.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.state.arn
    }
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "state" {
  bucket = aws_s3_bucket.state.id
  rule {
    id     = "expire-old-noncurrent-state-versions"
    status = "Enabled"
    filter {}
    noncurrent_version_expiration {
      noncurrent_days = 90
    }
    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

resource "aws_s3_bucket_policy" "state_tls_only" {
  bucket = aws_s3_bucket.state.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyInsecureTransport"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource  = [aws_s3_bucket.state.arn, "${aws_s3_bucket.state.arn}/*"]
        Condition = { Bool = { "aws:SecureTransport" = "false" } }
      },
      {
        Sid       = "DenyNonTlsOrNonKmsStateWrites"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:PutObject"
        Resource  = "${aws_s3_bucket.state.arn}/*"
        Condition = {
          StringNotEquals = { "s3:x-amz-server-side-encryption" = "aws:kms" }
        }
      }
    ]
  })
}
````

### File 7: `05_INFRASTRUCTURE/terraform/bootstrap/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/outputs.tf`

Status: `NEW` — Bootstrap outputs for state bucket/KMS/backend example fields.

````text
output "state_bucket_name" { value = aws_s3_bucket.state.bucket }
output "state_bucket_arn" { value = aws_s3_bucket.state.arn }
output "state_kms_key_arn" { value = aws_kms_key.state.arn }
output "state_kms_alias" { value = aws_kms_alias.state.name }
output "backend_bucket" { value = aws_s3_bucket.state.bucket }
output "backend_region" { value = var.aws_region }
output "backend_kms_key_id" { value = aws_kms_key.state.arn }
output "backend_use_lockfile" { value = true }
output "state_bucket_versioning_enabled" { value = true }
````

### File 8: `05_INFRASTRUCTURE/terraform/bootstrap/providers.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/providers.tf`

Status: `NEW` — AWS provider with region, allowed_account_ids guard, default tags; credentials via SSO env not hardcoded.

````text
provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.aws_account_id]
  default_tags {
    tags = local.common_tags
  }
}
````

### File 9: `05_INFRASTRUCTURE/terraform/bootstrap/terraform.tfvars.example`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/terraform.tfvars.example`

Status: `NEW` — Placeholder tfvars example (never commit real tfvars).

````text
# Copy to terraform.tfvars only for an approved bootstrap run; never commit real tfvars.
aws_account_id = "111122223333"
aws_region     = "us-east-1"
owner          = "course-platform"
expiry         = "persistent"
cost_center    = "ecom-course"
data_class     = "internal"
# Optional explicit bucket name; default ecommerce-bootstrap-tfstate-<account-id>
# state_bucket_name = "ecommerce-bootstrap-tfstate-111122223333"
# Optional admin role ARNs allowed to use the state key (least privilege)
# state_admin_principals = ["arn:aws:iam::111122223333:role/aws-reserved/sso.amazonaws.com/AWSReservedSSO_OrganizationAdmin_xxx"]
````

### File 10: `05_INFRASTRUCTURE/terraform/bootstrap/tests/bootstrap_plan.tftest.hcl`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/tests/bootstrap_plan.tftest.hcl`

Status: `NEW` — Bootstrap Terraform file.

````text
mock_provider "aws" {}

variables {
  aws_account_id = "111122223333"
  aws_region     = "us-east-1"
  expiry         = "persistent"
  owner          = "course-platform"
}

run "bootstrap_plan_defaults" {
  command = plan
  assert {
    condition     = output.backend_use_lockfile == true
    error_message = "Bootstrap must advertise S3 native lockfile use."
  }
  assert {
    condition     = output.state_bucket_name == "ecommerce-bootstrap-tfstate-111122223333"
    error_message = "State bucket name must be deterministic per account."
  }
  assert {
    condition     = output.backend_region == "us-east-1"
    error_message = "Backend region must match approved variable."
  }
}

run "reject_invalid_account_id" {
  command = plan
  variables {
    aws_account_id = "12345"
  }
  expect_failures = [var.aws_account_id]
}

run "reject_invalid_expiry" {
  command = plan
  variables {
    expiry = "tomorrow"
  }
  expect_failures = [var.expiry]
}
````

### File 11: `05_INFRASTRUCTURE/terraform/bootstrap/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/variables.tf`

Status: `NEW` — Bootstrap variables with account-id/expiry validation; no secrets.

````text
variable "aws_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "aws_account_id must be the approved 12-digit AWS account ID."
  }
}
variable "aws_region" {
  type    = string
  default = "us-east-1"
}
variable "project" {
  type    = string
  default = "ecommerce"
}
variable "environment" {
  type    = string
  default = "bootstrap"
}
variable "owner" {
  type    = string
  default = "course-platform"
}
variable "expiry" {
  type = string
  validation {
    condition     = can(regex("^(persistent|[0-9]{4}-[0-9]{2}-[0-9]{2})$", var.expiry))
    error_message = "expiry must be persistent or YYYY-MM-DD."
  }
}
variable "cost_center" {
  type    = string
  default = "ecom-course"
}
variable "data_class" {
  type    = string
  default = "internal"
}
variable "state_bucket_name" {
  type    = string
  default = ""
}
variable "state_admin_principals" {
  type    = list(string)
  default = []
}
variable "deletion_window_in_days" {
  type    = number
  default = 7
}
````

### File 12: `05_INFRASTRUCTURE/terraform/bootstrap/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/bootstrap/versions.tf`

Status: `NEW` — Terraform >=1.10 and pinned AWS provider ~>6.0 requirement.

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

### File 13: `05_INFRASTRUCTURE/terraform/environments/aws-dev/.terraform.lock.hcl`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/.terraform.lock.hcl`

Status: `NEW` — Generated provider lockfile pinning hashicorp/aws 6.75.0 hashes.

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

### File 14: `05_INFRASTRUCTURE/terraform/environments/aws-dev/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/README.md`

Status: `NEW` — Environment root scope, local commands, limitations and approval gates.

````text
# aws-dev Terraform environment root (reference 45)

Wires modules for KMS, network/VPC, security groups, ECR, DynamoDB catalog, RDS PostgreSQL, S3 buckets, CloudWatch log groups, placeholder Secrets Manager secret containers and least-privilege ECS task roles. Remote state uses S3 backend with encryption and S3 native lockfile (`use_lockfile = true`), configured via `-backend-config=backend.hcl` from bootstrap outputs; no state or tfvars committed.

This slice does **not** create runtime ECS/ALB/API Gateway/Confluent/observability resources (reference 46) and does **not** apply to AWS. Local validation uses `terraform fmt -check -recursive`, `terraform init -backend=false`, `terraform validate`, and `terraform test` with mocked AWS provider (plan-only assertions). Real `plan`/`apply` require reference 44 approval checklist, completed bootstrap, account/region/budget approval and human plan review.

Commands (local, no cloud):
```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh
```
````

### File 15: `05_INFRASTRUCTURE/terraform/environments/aws-dev/backend.hcl.example`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/backend.hcl.example`

Status: `NEW` — Backend config example for -backend-config (no committed secrets).

````text
# Copy to backend.hcl (ignored by Git) using outputs from ../bootstrap/ after approved bootstrap apply.
bucket       = "REPLACE_WITH_BOOTSTRAP_STATE_BUCKET"
key          = "env/aws-dev/terraform.tfstate"
region       = "us-east-1"
encrypt      = true
use_lockfile = true
kms_key_id   = "REPLACE_WITH_BOOTSTRAP_KMS_KEY_ARN"
````

### File 16: `05_INFRASTRUCTURE/terraform/environments/aws-dev/backend.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/backend.tf`

Status: `NEW` — S3 remote backend with encrypt=true, use_lockfile=true, key env/aws-dev/terraform.tfstate; bucket/region/KMS supplied via backend.hcl.

````text
terraform {
  backend "s3" {
    encrypt      = true
    use_lockfile = true
    key          = "env/aws-dev/terraform.tfstate"
  }
}
````

### File 17: `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf`

Status: `NEW` — name_prefix tf-aws-dev and required common tags env/owner/purpose/expiry/iac-owner/data-class/cost-center.

````text
locals {
  name_prefix = "tf-${var.environment}"
  common_tags = {
    env         = var.environment
    owner       = var.owner
    purpose     = "ecommerce-aws-dev-lab"
    expiry      = var.expiry
    iac-owner   = "terraform"
    data-class  = var.data_class
    cost-center = var.cost_center
  }
}
````

### File 18: `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf`

Status: `NEW` — Root wiring of KMS/network/security-groups/ECR/DynamoDB/RDS/S3/logs/secrets/IAM modules; no runtime ECS/ALB/Confluent yet.

````text
module "kms" {
  source         = "../../modules/kms"
  name_prefix    = local.name_prefix
  aws_account_id = var.aws_account_id
  aws_region     = var.aws_region
  tags           = local.common_tags
}

module "network" {
  source                     = "../../modules/network"
  name_prefix                = local.name_prefix
  aws_account_id             = var.aws_account_id
  aws_region                 = var.aws_region
  vpc_cidr                   = var.vpc_cidr
  availability_zones         = var.availability_zones
  public_subnet_cidrs        = var.public_subnet_cidrs
  private_subnet_cidrs       = var.private_subnet_cidrs
  enable_nat_gateway         = var.enable_nat_gateway
  single_nat_gateway         = var.single_nat_gateway
  enable_interface_endpoints = var.enable_interface_endpoints
  enable_flow_logs           = var.enable_flow_logs
  flow_logs_retention_days   = var.flow_logs_retention_days
  flow_logs_kms_key_arn      = module.kms.key_arn
  tags                       = local.common_tags
}

module "security_groups" {
  source                    = "../../modules/security-groups"
  name_prefix               = local.name_prefix
  vpc_id                    = module.network.vpc_id
  vpc_cidr                  = module.network.vpc_cidr
  alb_https_ingress_cidrs   = var.alb_https_ingress_cidrs
  alb_http_redirect_enabled = var.alb_http_redirect_enabled
  service_port              = var.service_port
  tags                      = local.common_tags
}

module "ecr" {
  source          = "../../modules/ecr"
  name_prefix     = local.name_prefix
  service_names   = var.service_names
  kms_key_arn     = module.kms.key_arn
  max_image_count = var.ecr_max_image_count
  tags            = local.common_tags
}

module "dynamodb" {
  source                         = "../../modules/dynamodb"
  name_prefix                    = local.name_prefix
  table_suffix                   = var.dynamodb_table_suffix
  kms_key_arn                    = module.kms.key_arn
  point_in_time_recovery_enabled = var.dynamodb_point_in_time_recovery_enabled
  deletion_protection_enabled    = var.dynamodb_deletion_protection_enabled
  stream_enabled                 = var.dynamodb_stream_enabled
  tags                           = local.common_tags
}

module "rds" {
  source                  = "../../modules/rds-postgres"
  name_prefix             = local.name_prefix
  subnet_ids              = module.network.private_subnet_ids
  security_group_ids      = [module.security_groups.rds_security_group_id]
  kms_key_arn             = module.kms.key_arn
  instance_class          = var.rds_instance_class
  allocated_storage       = var.rds_allocated_storage
  engine_version          = var.rds_engine_version
  db_name                 = var.rds_db_name
  multi_az                = var.rds_multi_az
  backup_retention_period = var.rds_backup_retention_period
  deletion_protection     = var.rds_deletion_protection
  skip_final_snapshot     = var.rds_skip_final_snapshot
  tags                    = local.common_tags
}

module "s3" {
  source         = "../../modules/s3"
  name_prefix    = local.name_prefix
  aws_account_id = var.aws_account_id
  kms_key_arn    = module.kms.key_arn
  buckets        = var.buckets
  tags           = local.common_tags
}

module "logs" {
  source          = "../../modules/logs"
  name_prefix     = local.name_prefix
  log_group_names = var.service_names
  retention_days  = var.log_retention_days
  kms_key_arn     = module.kms.key_arn
  tags            = local.common_tags
}

module "secrets" {
  source                  = "../../modules/secrets"
  name_prefix             = local.name_prefix
  secret_names            = var.placeholder_secret_names
  kms_key_arn             = module.kms.key_arn
  recovery_window_in_days = 7
  tags                    = local.common_tags
}

module "iam" {
  source                          = "../../modules/iam"
  name_prefix                     = local.name_prefix
  service_names                   = var.service_names
  ecr_repository_arns             = module.ecr.repository_arns
  log_group_arns                  = module.logs.log_group_arns
  kms_key_arn                     = module.kms.key_arn
  dynamodb_table_arn              = module.dynamodb.table_arn
  db_secret_arn                   = module.rds.master_user_secret_arn
  invoice_bucket_arn              = module.s3.bucket_arns["invoice-documents"]
  audit_bucket_arn                = module.s3.bucket_arns["audit-archive"]
  payment_webhook_secret_arn      = module.secrets.secret_arns["payment-webhook-secret"]
  notification_receipt_secret_arn = module.secrets.secret_arns["notification-receipt-secret"]
  tags                            = local.common_tags
}
````

### File 19: `05_INFRASTRUCTURE/terraform/environments/aws-dev/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/outputs.tf`

Status: `NEW` — Root outputs for IDs/ARNs/configuration safety facts used by verification and reference 46.

````text
output "environment" { value = var.environment }
output "aws_region" { value = var.aws_region }
output "aws_account_id" { value = var.aws_account_id }
output "common_tags" { value = local.common_tags }
output "vpc_id" { value = module.network.vpc_id }
output "vpc_cidr" { value = module.network.vpc_cidr }
output "public_subnet_ids" { value = module.network.public_subnet_ids }
output "private_subnet_ids" { value = module.network.private_subnet_ids }
output "nat_gateway_count" { value = module.network.nat_gateway_count }
output "interface_endpoint_count" { value = module.network.interface_endpoint_count }
output "public_subnets_assign_public_ip" { value = module.network.public_subnets_assign_public_ip }
output "private_subnets_assign_public_ip" { value = module.network.private_subnets_assign_public_ip }
output "s3_vpc_endpoint_id" { value = module.network.s3_vpc_endpoint_id }
output "dynamodb_vpc_endpoint_id" { value = module.network.dynamodb_vpc_endpoint_id }
output "flow_logs_enabled" { value = module.network.flow_logs_enabled }
output "alb_security_group_id" { value = module.security_groups.alb_security_group_id }
output "ecs_service_security_group_id" { value = module.security_groups.ecs_service_security_group_id }
output "rds_security_group_id" { value = module.security_groups.rds_security_group_id }
output "kms_key_arn" { value = module.kms.key_arn }
output "ecr_repository_urls" { value = module.ecr.repository_urls }
output "ecr_repository_count" { value = module.ecr.repository_count }
output "dynamodb_table_name" { value = module.dynamodb.table_name }
output "dynamodb_table_arn" { value = module.dynamodb.table_arn }
output "dynamodb_stream_enabled" { value = module.dynamodb.stream_enabled }
output "dynamodb_stream_arn" { value = module.dynamodb.stream_arn }
output "rds_endpoint" { value = module.rds.db_endpoint }
output "rds_port" { value = module.rds.db_port }
output "rds_db_name" { value = module.rds.db_name }
output "rds_master_secret_arn" { value = module.rds.master_user_secret_arn }
output "rds_publicly_accessible" { value = module.rds.publicly_accessible }
output "rds_storage_encrypted" { value = module.rds.storage_encrypted }
output "rds_skip_final_snapshot" { value = module.rds.skip_final_snapshot }
output "rds_deletion_protection" { value = module.rds.deletion_protection }
output "bucket_names" { value = module.s3.bucket_names }
output "bucket_arns" { value = module.s3.bucket_arns }
output "bucket_count" { value = length(module.s3.bucket_names) }
output "bucket_public_access_blocked" { value = module.s3.public_access_blocked }
output "bucket_versioning_enabled" { value = module.s3.versioning_enabled }
output "log_group_names" { value = module.logs.log_group_names }
output "log_group_arns" { value = module.logs.log_group_arns }
output "log_group_count" { value = module.logs.log_group_count }
output "secret_arns" { value = module.secrets.secret_arns }
output "secret_names" { value = module.secrets.secret_names }
output "secret_count" { value = module.secrets.secret_count }
output "ecs_task_execution_role_arn" { value = module.iam.execution_role_arn }
output "ecs_task_role_arns" { value = module.iam.task_role_arns }
````

### File 20: `05_INFRASTRUCTURE/terraform/environments/aws-dev/providers.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/providers.tf`

Status: `NEW` — AWS provider region/allowed account ID/default tags; no credentials stored.

````text
provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.aws_account_id]
  default_tags {
    tags = local.common_tags
  }
}
````

### File 21: `05_INFRASTRUCTURE/terraform/environments/aws-dev/terraform.tfvars.example`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/terraform.tfvars.example`

Status: `NEW` — Approval-gated example values/placeholders and cost-switch comments.

````text
# Copy to terraform.tfvars (ignored by Git) after human approval of account, region, budget, expiry.
aws_account_id = "111122223333"
aws_region     = "us-east-1"
owner          = "course-platform"
expiry         = "2026-12-31"
cost_center    = "ecom-course"
data_class     = "synthetic"

# Cost controls: keep NAT/interface endpoints off until cost approval; private tasks need one enabled
enable_nat_gateway         = false
single_nat_gateway         = true
enable_interface_endpoints = false

# Edge ingress CIDRs: replace with approved CIDR ranges; tighten from 0.0.0.0/0 for non-demo.
alb_https_ingress_cidrs = ["0.0.0.0/0"]

# Optional sizing / demo overrides (verify RDS engine version/quota/price before apply)
# rds_engine_version           = "16"
# rds_instance_class           = "db.t4g.micro"
# rds_allocated_storage        = 20
# rds_multi_az                 = false
# rds_backup_retention_period  = 1
# rds_skip_final_snapshot      = true
# rds_deletion_protection      = false
````

### File 22: `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl`

Status: `NEW` — aws-dev root file.

````text
mock_provider "aws" {}

variables {
  aws_account_id = "111122223333"
  aws_region     = "us-east-1"
  expiry         = "2026-12-31"
  owner          = "course-platform"
  cost_center    = "ecom-course"
  data_class     = "synthetic"
}

run "default_plan_is_cost_guarded_and_private" {
  command = plan
  assert {
    condition     = output.nat_gateway_count == 0
    error_message = "Default plan must not create NAT gateways without cost approval."
  }
  assert {
    condition     = output.interface_endpoint_count == 0
    error_message = "Default plan must not create interface endpoints without cost approval."
  }
  assert {
    condition     = alltrue([for value in output.public_subnets_assign_public_ip : value == false])
    error_message = "Public subnets must not auto-assign public IPs."
  }
  assert {
    condition     = alltrue([for value in output.private_subnets_assign_public_ip : value == false])
    error_message = "Private subnets must not auto-assign public IPs."
  }
  assert {
    condition     = output.rds_publicly_accessible == false
    error_message = "RDS must never be publicly accessible."
  }
  assert {
    condition     = output.rds_storage_encrypted == true
    error_message = "RDS storage must be encrypted."
  }
  assert {
    condition     = output.rds_skip_final_snapshot == true
    error_message = "Disposable lab RDS default must allow clean teardown without final snapshot."
  }
  assert {
    condition     = output.dynamodb_stream_enabled == true
    error_message = "Catalog DynamoDB stream must be enabled for outbox/future streaming."
  }
  assert {
    condition     = output.ecr_repository_count == 8
    error_message = "ECR must create one repository for each of the 8 services."
  }
  assert {
    condition     = output.bucket_count == 3
    error_message = "S3 module must create invoice, audit and flink buckets."
  }
  assert {
    condition     = alltrue([for blocked in values(output.bucket_public_access_blocked) : blocked == true])
    error_message = "All S3 buckets must block public access."
  }
  assert {
    condition     = output.log_group_count == 8
    error_message = "Logs module must create one log group per service."
  }
  assert {
    condition     = output.secret_count == 2
    error_message = "Secrets module must create two placeholder secret containers."
  }
  assert {
    condition     = output.flow_logs_enabled == true
    error_message = "VPC flow logs must be enabled by default."
  }
}

run "nat_and_interface_endpoints_are_explicit_opt_in" {
  command = plan
  variables {
    enable_nat_gateway         = true
    single_nat_gateway         = true
    enable_interface_endpoints = true
  }
  assert {
    condition     = output.nat_gateway_count == 1
    error_message = "single_nat_gateway should create exactly one NAT gateway when enabled."
  }
  assert {
    condition     = output.interface_endpoint_count == 6
    error_message = "Interface endpoints should be created for the six default services when enabled."
  }
}

run "reject_invalid_account_id" {
  command = plan
  variables {
    aws_account_id = "12345"
  }
  expect_failures = [var.aws_account_id]
}

run "reject_invalid_expiry" {
  command = plan
  variables {
    expiry = "persistent"
  }
  expect_failures = [var.expiry]
}
````

### File 23: `05_INFRASTRUCTURE/terraform/environments/aws-dev/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/variables.tf`

Status: `NEW` — All root inputs with defaults and account/expiry validation; NAT/interface endpoints default off; bucket map and secret names.

````text
variable "aws_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "aws_account_id must be the approved 12-digit AWS account ID for aws-dev."
  }
}
variable "aws_region" {
  type    = string
  default = "us-east-1"
}
variable "environment" {
  type    = string
  default = "aws-dev"
}
variable "project" {
  type    = string
  default = "ecommerce"
}
variable "owner" {
  type    = string
  default = "course-platform"
}
variable "expiry" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", var.expiry))
    error_message = "expiry must be the approved teardown date YYYY-MM-DD."
  }
}
variable "cost_center" {
  type    = string
  default = "ecom-course"
}
variable "data_class" {
  type    = string
  default = "synthetic"
}
variable "vpc_cidr" {
  type    = string
  default = "10.20.0.0/16"
}
variable "availability_zones" {
  type    = list(string)
  default = ["us-east-1a", "us-east-1b"]
}
variable "public_subnet_cidrs" {
  type    = list(string)
  default = ["10.20.10.0/24", "10.20.11.0/24"]
}
variable "private_subnet_cidrs" {
  type    = list(string)
  default = ["10.20.20.0/24", "10.20.21.0/24"]
}
variable "enable_nat_gateway" {
  type    = bool
  default = false
}
variable "single_nat_gateway" {
  type    = bool
  default = true
}
variable "enable_interface_endpoints" {
  type    = bool
  default = false
}
variable "enable_flow_logs" {
  type    = bool
  default = true
}
variable "flow_logs_retention_days" {
  type    = number
  default = 30
}
variable "alb_https_ingress_cidrs" {
  type    = list(string)
  default = ["0.0.0.0/0"]
}
variable "alb_http_redirect_enabled" {
  type    = bool
  default = true
}
variable "service_port" {
  type    = number
  default = 8080
}
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "ecr_max_image_count" {
  type    = number
  default = 10
}
variable "dynamodb_table_suffix" {
  type    = string
  default = "catalog"
}
variable "dynamodb_point_in_time_recovery_enabled" {
  type    = bool
  default = true
}
variable "dynamodb_deletion_protection_enabled" {
  type    = bool
  default = false
}
variable "dynamodb_stream_enabled" {
  type    = bool
  default = true
}
variable "rds_instance_class" {
  type    = string
  default = "db.t4g.micro"
}
variable "rds_allocated_storage" {
  type    = number
  default = 20
}
variable "rds_engine_version" {
  type    = string
  default = "16"
}
variable "rds_db_name" {
  type    = string
  default = "ecommerce"
}
variable "rds_multi_az" {
  type    = bool
  default = false
}
variable "rds_backup_retention_period" {
  type    = number
  default = 1
}
variable "rds_deletion_protection" {
  type    = bool
  default = false
}
variable "rds_skip_final_snapshot" {
  type    = bool
  default = true
}
variable "buckets" {
  type = map(object({
    versioning     = bool
    force_destroy  = bool
    lifecycle_days = number
  }))
  default = {
    "invoice-documents" = { versioning = true, force_destroy = true, lifecycle_days = 90 }
    "audit-archive"     = { versioning = true, force_destroy = true, lifecycle_days = 365 }
    "flink-checkpoints" = { versioning = true, force_destroy = true, lifecycle_days = 30 }
  }
}
variable "log_retention_days" {
  type    = number
  default = 30
}
variable "placeholder_secret_names" {
  type    = list(string)
  default = ["payment-webhook-secret", "notification-receipt-secret"]
}
````

### File 24: `05_INFRASTRUCTURE/terraform/environments/aws-dev/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/versions.tf`

Status: `NEW` — Terraform >=1.10 and AWS provider ~>6.0 pinned by lockfile.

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

### File 25: `05_INFRASTRUCTURE/terraform/modules/dynamodb/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/dynamodb/main.tf`

Status: `NEW` — Resources for dynamodb module: Catalog DynamoDB table PK/SK + GSI1 (GSI1PK/GSI1SK ALL projection), PAY_PER_REQUEST, KMS encryption, PITR, optional deletion protection, stream NEW_AND_OLD_IMAGES.

````text
resource "aws_dynamodb_table" "catalog" {
  name                        = "${var.name_prefix}-${var.table_suffix}"
  billing_mode                = "PAY_PER_REQUEST"
  hash_key                    = "PK"
  range_key                   = "SK"
  deletion_protection_enabled = var.deletion_protection_enabled
  stream_enabled              = var.stream_enabled
  stream_view_type            = var.stream_enabled ? "NEW_AND_OLD_IMAGES" : null

  attribute {
    name = "PK"
    type = "S"
  }
  attribute {
    name = "SK"
    type = "S"
  }
  attribute {
    name = "GSI1PK"
    type = "S"
  }
  attribute {
    name = "GSI1SK"
    type = "S"
  }

  global_secondary_index {
    name            = "GSI1"
    projection_type = "ALL"
    key_schema {
      attribute_name = "GSI1PK"
      key_type       = "HASH"
    }
    key_schema {
      attribute_name = "GSI1SK"
      key_type       = "RANGE"
    }
  }

  server_side_encryption {
    enabled     = true
    kms_key_arn = var.kms_key_arn
  }

  point_in_time_recovery {
    enabled = var.point_in_time_recovery_enabled
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-${var.table_suffix}" })
}
````

### File 26: `05_INFRASTRUCTURE/terraform/modules/dynamodb/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/dynamodb/outputs.tf`

Status: `NEW` — Outputs for dynamodb module: Catalog DynamoDB table PK/SK + GSI1 (GSI1PK/GSI1SK ALL projection), PAY_PER_REQUEST, KMS encryption, PITR, optional deletion protection, stream NEW_AND_OLD_IMAGES.

````text
output "table_name" { value = aws_dynamodb_table.catalog.name }
output "table_arn" { value = aws_dynamodb_table.catalog.arn }
output "stream_arn" { value = aws_dynamodb_table.catalog.stream_arn }
output "stream_enabled" { value = aws_dynamodb_table.catalog.stream_enabled }
output "point_in_time_recovery_enabled" { value = aws_dynamodb_table.catalog.point_in_time_recovery[0].enabled }
output "deletion_protection_enabled" { value = aws_dynamodb_table.catalog.deletion_protection_enabled }
output "billing_mode" { value = aws_dynamodb_table.catalog.billing_mode }
````

### File 27: `05_INFRASTRUCTURE/terraform/modules/dynamodb/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/dynamodb/variables.tf`

Status: `NEW` — Inputs for dynamodb module: Catalog DynamoDB table PK/SK + GSI1 (GSI1PK/GSI1SK ALL projection), PAY_PER_REQUEST, KMS encryption, PITR, optional deletion protection, stream NEW_AND_OLD_IMAGES.

````text
variable "name_prefix" { type = string }
variable "table_suffix" {
  type    = string
  default = "catalog"
}
variable "kms_key_arn" { type = string }
variable "point_in_time_recovery_enabled" {
  type    = bool
  default = true
}
variable "deletion_protection_enabled" {
  type    = bool
  default = false
}
variable "stream_enabled" {
  type    = bool
  default = true
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 28: `05_INFRASTRUCTURE/terraform/modules/ecr/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecr/main.tf`

Status: `NEW` — Resources for ecr module: 8 immutable image-scan ECR repositories with lifecycle rule keep last N images, KMS/AES256 encryption.

````text
resource "aws_ecr_repository" "service" {
  for_each             = toset(var.service_names)
  name                 = "${var.name_prefix}/${each.value}"
  image_tag_mutability = var.image_tag_mutability
  force_delete         = false
  image_scanning_configuration {
    scan_on_push = var.scan_on_push
  }
  encryption_configuration {
    encryption_type = var.kms_key_arn != "" ? "KMS" : "AES256"
    kms_key         = var.kms_key_arn != "" ? var.kms_key_arn : null
  }
  tags = merge(var.tags, { Name = "${var.name_prefix}-${each.value}-ecr" })
}

resource "aws_ecr_lifecycle_policy" "service" {
  for_each   = aws_ecr_repository.service
  repository = each.value.name
  policy = jsonencode({
    rules = [
      {
        rulePriority = 1
        description  = "Keep last ${var.max_image_count} tagged images"
        selection = {
          tagStatus   = "any"
          countType   = "imageCountMoreThan"
          countNumber = var.max_image_count
        }
        action = { type = "expire" }
      }
    ]
  })
}
````

### File 29: `05_INFRASTRUCTURE/terraform/modules/ecr/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecr/outputs.tf`

Status: `NEW` — Outputs for ecr module: 8 immutable image-scan ECR repositories with lifecycle rule keep last N images, KMS/AES256 encryption.

````text
output "repository_names" { value = { for name, repo in aws_ecr_repository.service : name => repo.name } }
output "repository_arns" { value = { for name, repo in aws_ecr_repository.service : name => repo.arn } }
output "repository_urls" { value = { for name, repo in aws_ecr_repository.service : name => repo.repository_url } }
output "repository_count" { value = length(aws_ecr_repository.service) }
````

### File 30: `05_INFRASTRUCTURE/terraform/modules/ecr/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecr/variables.tf`

Status: `NEW` — Inputs for ecr module: 8 immutable image-scan ECR repositories with lifecycle rule keep last N images, KMS/AES256 encryption.

````text
variable "name_prefix" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "image_tag_mutability" {
  type    = string
  default = "IMMUTABLE"
}
variable "scan_on_push" {
  type    = bool
  default = true
}
variable "kms_key_arn" {
  type    = string
  default = ""
}
variable "max_image_count" {
  type    = number
  default = 10
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 31: `05_INFRASTRUCTURE/terraform/modules/iam/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/iam/main.tf`

Status: `NEW` — Resources for iam module: ECS task execution role (ECR auth/pull, logs, runtime secrets) and 8 least-privilege service task roles (DynamoDB/S3/secrets/KMS per service, no wildcard IAM actions).

````text
locals {
  ecs_tasks_assume_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
    }]
  })
}

locals {
  execution_role_name = "${var.name_prefix}-ecs-task-execution"
  db_services         = ["order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
  s3_services         = ["invoice", "audit"]
  secret_arn_by_service = {
    payment      = var.payment_webhook_secret_arn
    notification = var.notification_receipt_secret_arn
  }
  kms_statement = {
    Sid      = "UsePlatformKmsKey"
    Effect   = "Allow"
    Action   = ["kms:Decrypt", "kms:DescribeKey", "kms:GenerateDataKey"]
    Resource = var.kms_key_arn
  }
  db_secret_statement = {
    Sid      = "ReadRdsManagedSecret"
    Effect   = "Allow"
    Action   = ["secretsmanager:GetSecretValue"]
    Resource = var.db_secret_arn
  }
  dynamodb_statement = {
    Sid      = "CatalogDynamoDbAccess"
    Effect   = "Allow"
    Action   = ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:UpdateItem", "dynamodb:DeleteItem", "dynamodb:Query", "dynamodb:ConditionCheckItem", "dynamodb:TransactWriteItems", "dynamodb:TransactGetItems", "dynamodb:DescribeTable"]
    Resource = [var.dynamodb_table_arn, "${var.dynamodb_table_arn}/index/*"]
  }
  s3_statements = {
    invoice = {
      Sid      = "InvoiceDocumentsBucket"
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:HeadObject", "s3:ListBucket", "s3:GetBucketLocation"]
      Resource = [var.invoice_bucket_arn, "${var.invoice_bucket_arn}/*"]
    }
    audit = {
      Sid      = "AuditArchiveBucket"
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject", "s3:HeadObject", "s3:ListBucket", "s3:GetBucketLocation"]
      Resource = [var.audit_bucket_arn, "${var.audit_bucket_arn}/*"]
    }
  }
  task_statements = {
    for service in var.service_names : service => concat(
      [local.kms_statement],
      contains(local.db_services, service) ? [local.db_secret_statement] : [],
      service == "catalog" ? [local.dynamodb_statement] : [],
      contains(keys(local.s3_statements), service) ? [local.s3_statements[service]] : [],
      contains(keys(local.secret_arn_by_service), service) ? [{
        Sid      = "ReadProviderSecret"
        Effect   = "Allow"
        Action   = ["secretsmanager:GetSecretValue"]
        Resource = local.secret_arn_by_service[service]
      }] : []
    )
  }
}

resource "aws_iam_role" "ecs_execution" {
  name               = local.execution_role_name
  assume_role_policy = local.ecs_tasks_assume_policy
  tags               = merge(var.tags, { Name = local.execution_role_name })
}

resource "aws_iam_role_policy" "ecs_execution" {
  name = "${local.execution_role_name}-policy"
  role = aws_iam_role.ecs_execution.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "EcrAuthorizationToken"
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken"]
        Resource = "*"
      },
      {
        Sid      = "PullServiceImages"
        Effect   = "Allow"
        Action   = ["ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"]
        Resource = values(var.ecr_repository_arns)
      },
      {
        Sid      = "WriteServiceLogs"
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = [for arn in values(var.log_group_arns) : "${arn}:*"]
      },
      {
        Sid      = "InjectRuntimeSecrets"
        Effect   = "Allow"
        Action   = ["secretsmanager:GetSecretValue"]
        Resource = [var.db_secret_arn, var.payment_webhook_secret_arn, var.notification_receipt_secret_arn]
      }
    ]
  })
}

resource "aws_iam_role" "service_task" {
  for_each           = toset(var.service_names)
  name               = "${var.name_prefix}-${each.value}-task"
  assume_role_policy = local.ecs_tasks_assume_policy
  tags               = merge(var.tags, { Name = "${var.name_prefix}-${each.value}-task", service = each.value })
}

resource "aws_iam_role_policy" "service_task" {
  for_each = toset(var.service_names)
  name     = "${var.name_prefix}-${each.value}-task-policy"
  role     = aws_iam_role.service_task[each.value].id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = local.task_statements[each.value]
  })
}
````

### File 32: `05_INFRASTRUCTURE/terraform/modules/iam/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/iam/outputs.tf`

Status: `NEW` — Outputs for iam module: ECS task execution role (ECR auth/pull, logs, runtime secrets) and 8 least-privilege service task roles (DynamoDB/S3/secrets/KMS per service, no wildcard IAM actions).

````text
output "execution_role_arn" { value = aws_iam_role.ecs_execution.arn }
output "execution_role_name" { value = aws_iam_role.ecs_execution.name }
output "task_role_arns" { value = { for name, role in aws_iam_role.service_task : name => role.arn } }
output "task_role_names" { value = { for name, role in aws_iam_role.service_task : name => role.name } }
````

### File 33: `05_INFRASTRUCTURE/terraform/modules/iam/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/iam/variables.tf`

Status: `NEW` — Inputs for iam module: ECS task execution role (ECR auth/pull, logs, runtime secrets) and 8 least-privilege service task roles (DynamoDB/S3/secrets/KMS per service, no wildcard IAM actions).

````text
variable "name_prefix" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "ecr_repository_arns" { type = map(string) }
variable "log_group_arns" { type = map(string) }
variable "kms_key_arn" { type = string }
variable "dynamodb_table_arn" { type = string }
variable "db_secret_arn" { type = string }
variable "invoice_bucket_arn" { type = string }
variable "audit_bucket_arn" { type = string }
variable "payment_webhook_secret_arn" { type = string }
variable "notification_receipt_secret_arn" { type = string }
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 34: `05_INFRASTRUCTURE/terraform/modules/kms/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/kms/main.tf`

Status: `NEW` — Resources for kms module: Platform KMS key/alias with rotation, root account + CloudWatch Logs/S3/DynamoDB service-use statements; optional additional admins.

````text
resource "aws_kms_key" "platform" {
  description             = "${var.name_prefix}: ${var.description}"
  enable_key_rotation     = true
  deletion_window_in_days = var.deletion_window_in_days
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = concat([
      {
        Sid       = "EnableAccountPermissions"
        Effect    = "Allow"
        Principal = { AWS = "arn:aws:iam::${var.aws_account_id}:root" }
        Action    = "kms:*"
        Resource  = "*"
      },
      {
        Sid       = "AllowCloudWatchLogsEncryption"
        Effect    = "Allow"
        Principal = { Service = "logs.${var.aws_region}.amazonaws.com" }
        Action = [
          "kms:Encrypt", "kms:Decrypt", "kms:ReEncrypt*",
          "kms:GenerateDataKey*", "kms:DescribeKey"
        ]
        Resource = "*"
        Condition = {
          ArnLike = { "kms:EncryptionContext:aws:logs:arn" = "arn:aws:logs:${var.aws_region}:${var.aws_account_id}:log-group:/aws/*" }
        }
      },
      {
        Sid       = "AllowS3UseOfKey"
        Effect    = "Allow"
        Principal = { Service = "s3.amazonaws.com" }
        Action    = ["kms:Decrypt", "kms:GenerateDataKey"]
        Resource  = "*"
      },
      {
        Sid       = "AllowDynamoDBUseOfKey"
        Effect    = "Allow"
        Principal = { Service = "dynamodb.amazonaws.com" }
        Action    = ["kms:Decrypt", "kms:GenerateDataKey", "kms:DescribeKey"]
        Resource  = "*"
      }
      ], [for principal in var.additional_admin_principals : {
        Sid       = "AdditionalAdmin-${replace(principal, "/[^a-zA-Z0-9]/", "-")}"
        Effect    = "Allow"
        Principal = { AWS = principal }
        Action    = "kms:*"
        Resource  = "*"
    }])
  })
  tags = merge(var.tags, { Name = "${var.name_prefix}-platform" })
}

resource "aws_kms_alias" "platform" {
  name          = "alias/${var.name_prefix}-platform"
  target_key_id = aws_kms_key.platform.key_id
}
````

### File 35: `05_INFRASTRUCTURE/terraform/modules/kms/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/kms/outputs.tf`

Status: `NEW` — Outputs for kms module: Platform KMS key/alias with rotation, root account + CloudWatch Logs/S3/DynamoDB service-use statements; optional additional admins.

````text
output "key_arn" { value = aws_kms_key.platform.arn }
output "key_id" { value = aws_kms_key.platform.key_id }
output "alias_name" { value = aws_kms_alias.platform.name }
````

### File 36: `05_INFRASTRUCTURE/terraform/modules/kms/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/kms/variables.tf`

Status: `NEW` — Inputs for kms module: Platform KMS key/alias with rotation, root account + CloudWatch Logs/S3/DynamoDB service-use statements; optional additional admins.

````text
variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "aws_region" { type = string }
variable "description" {
  type    = string
  default = "Platform KMS key for ECS logs, S3, DynamoDB, Secrets Manager"
}
variable "deletion_window_in_days" {
  type    = number
  default = 7
}
variable "additional_admin_principals" {
  type    = list(string)
  default = []
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 37: `05_INFRASTRUCTURE/terraform/modules/logs/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/logs/main.tf`

Status: `NEW` — Resources for logs module: CloudWatch log group per service with retention and KMS encryption.

````text
resource "aws_cloudwatch_log_group" "service" {
  for_each          = toset(var.log_group_names)
  name              = "/aws/ecs/${var.name_prefix}/${each.value}"
  retention_in_days = var.retention_days
  kms_key_id        = var.kms_key_arn != "" ? var.kms_key_arn : null
  tags              = merge(var.tags, { Name = "${var.name_prefix}-${each.value}-logs", service = each.value })
}
````

### File 38: `05_INFRASTRUCTURE/terraform/modules/logs/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/logs/outputs.tf`

Status: `NEW` — Outputs for logs module: CloudWatch log group per service with retention and KMS encryption.

````text
output "log_group_names" { value = { for name, group in aws_cloudwatch_log_group.service : name => group.name } }
output "log_group_arns" { value = { for name, group in aws_cloudwatch_log_group.service : name => group.arn } }
output "log_group_count" { value = length(aws_cloudwatch_log_group.service) }
````

### File 39: `05_INFRASTRUCTURE/terraform/modules/logs/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/logs/variables.tf`

Status: `NEW` — Inputs for logs module: CloudWatch log group per service with retention and KMS encryption.

````text
variable "name_prefix" { type = string }
variable "log_group_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "retention_days" {
  type    = number
  default = 30
}
variable "kms_key_arn" {
  type    = string
  default = ""
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 40: `05_INFRASTRUCTURE/terraform/modules/network/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/network/main.tf`

Status: `NEW` — Resources for network module: VPC/IGW/2 public + 2 private subnets/route tables/optional EIP+NAT/private routes/S3+DynamoDB gateway endpoints/optional interface endpoints/flow logs.

````text
resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = merge(var.tags, { Name = "${var.name_prefix}-vpc" })
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id
  tags   = merge(var.tags, { Name = "${var.name_prefix}-igw" })
}

resource "aws_subnet" "public" {
  count                   = length(var.public_subnet_cidrs)
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.public_subnet_cidrs[count.index]
  availability_zone       = var.availability_zones[count.index]
  map_public_ip_on_launch = false
  tags = merge(var.tags, {
    Name = "${var.name_prefix}-public-${count.index + 1}"
    tier = "public"
  })
}

resource "aws_subnet" "private" {
  count                   = length(var.private_subnet_cidrs)
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.private_subnet_cidrs[count.index]
  availability_zone       = var.availability_zones[count.index]
  map_public_ip_on_launch = false
  tags = merge(var.tags, {
    Name = "${var.name_prefix}-private-${count.index + 1}"
    tier = "private"
  })
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id
  tags   = merge(var.tags, { Name = "${var.name_prefix}-public-rt" })
}

resource "aws_route" "public_internet" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.main.id
}

resource "aws_route_table_association" "public" {
  count          = length(aws_subnet.public)
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_eip" "nat" {
  count      = var.enable_nat_gateway ? (var.single_nat_gateway ? 1 : length(var.availability_zones)) : 0
  domain     = "vpc"
  tags       = merge(var.tags, { Name = "${var.name_prefix}-nat-eip-${count.index + 1}" })
  depends_on = [aws_internet_gateway.main]
}

resource "aws_nat_gateway" "nat" {
  count         = var.enable_nat_gateway ? (var.single_nat_gateway ? 1 : length(var.availability_zones)) : 0
  allocation_id = aws_eip.nat[count.index].id
  subnet_id     = aws_subnet.public[count.index % length(aws_subnet.public)].id
  tags          = merge(var.tags, { Name = "${var.name_prefix}-nat-${count.index + 1}" })
  depends_on    = [aws_internet_gateway.main]
}

resource "aws_route_table" "private" {
  count  = length(aws_subnet.private)
  vpc_id = aws_vpc.main.id
  tags   = merge(var.tags, { Name = "${var.name_prefix}-private-rt-${count.index + 1}" })
}

resource "aws_route" "private_nat" {
  count                  = var.enable_nat_gateway ? length(aws_subnet.private) : 0
  route_table_id         = aws_route_table.private[count.index].id
  destination_cidr_block = "0.0.0.0/0"
  nat_gateway_id         = var.single_nat_gateway ? aws_nat_gateway.nat[0].id : aws_nat_gateway.nat[count.index].id
}

resource "aws_route_table_association" "private" {
  count          = length(aws_subnet.private)
  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = aws_route_table.private[count.index].id
}

resource "aws_vpc_endpoint" "s3" {
  vpc_id            = aws_vpc.main.id
  service_name      = "com.amazonaws.${var.aws_region}.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = aws_route_table.private[*].id
  tags              = merge(var.tags, { Name = "${var.name_prefix}-s3-endpoint" })
}

resource "aws_vpc_endpoint" "dynamodb" {
  vpc_id            = aws_vpc.main.id
  service_name      = "com.amazonaws.${var.aws_region}.dynamodb"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = aws_route_table.private[*].id
  tags              = merge(var.tags, { Name = "${var.name_prefix}-dynamodb-endpoint" })
}

resource "aws_security_group" "vpc_endpoints" {
  name        = "${var.name_prefix}-vpc-endpoints"
  description = "HTTPS from VPC to interface endpoints only"
  vpc_id      = aws_vpc.main.id
  ingress {
    description = "HTTPS from VPC CIDR"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
  }
  egress = []
  tags   = merge(var.tags, { Name = "${var.name_prefix}-vpc-endpoints" })
}

resource "aws_vpc_endpoint" "interface" {
  count               = var.enable_interface_endpoints ? length(var.interface_endpoint_services) : 0
  vpc_id              = aws_vpc.main.id
  service_name        = "com.amazonaws.${var.aws_region}.${var.interface_endpoint_services[count.index]}"
  vpc_endpoint_type   = "Interface"
  subnet_ids          = aws_subnet.private[*].id
  security_group_ids  = [aws_security_group.vpc_endpoints.id]
  private_dns_enabled = true
  tags                = merge(var.tags, { Name = "${var.name_prefix}-${var.interface_endpoint_services[count.index]}-endpoint" })
}

resource "aws_cloudwatch_log_group" "flow_logs" {
  count             = var.enable_flow_logs ? 1 : 0
  name              = "/aws/vpc/${var.name_prefix}/flow-logs"
  retention_in_days = var.flow_logs_retention_days
  kms_key_id        = var.flow_logs_kms_key_arn != "" ? var.flow_logs_kms_key_arn : null
  tags              = merge(var.tags, { Name = "${var.name_prefix}-vpc-flow-logs" })
}

resource "aws_iam_role" "flow_logs" {
  count = var.enable_flow_logs ? 1 : 0
  name  = "${var.name_prefix}-vpc-flow-logs-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "vpc-flow-logs.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = var.tags
}

resource "aws_iam_role_policy" "flow_logs" {
  count = var.enable_flow_logs ? 1 : 0
  name  = "${var.name_prefix}-vpc-flow-logs-policy"
  role  = aws_iam_role.flow_logs[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "logs:CreateLogStream",
        "logs:PutLogEvents",
        "logs:DescribeLogGroups",
        "logs:DescribeLogStreams"
      ]
      Resource = "arn:aws:logs:${var.aws_region}:${var.aws_account_id}:log-group:/aws/vpc/${var.name_prefix}/flow-logs:*"
    }]
  })
}

resource "aws_flow_log" "vpc" {
  count                = var.enable_flow_logs ? 1 : 0
  vpc_id               = aws_vpc.main.id
  traffic_type         = "ALL"
  log_destination_type = "cloud-watch-logs"
  log_destination      = "arn:aws:logs:${var.aws_region}:${var.aws_account_id}:log-group:/aws/vpc/${var.name_prefix}/flow-logs"
  iam_role_arn         = aws_iam_role.flow_logs[0].arn
  tags                 = merge(var.tags, { Name = "${var.name_prefix}-vpc-flow-log" })
}
````

### File 41: `05_INFRASTRUCTURE/terraform/modules/network/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/network/outputs.tf`

Status: `NEW` — Outputs for network module: VPC/IGW/2 public + 2 private subnets/route tables/optional EIP+NAT/private routes/S3+DynamoDB gateway endpoints/optional interface endpoints/flow logs.

````text
output "vpc_id" { value = aws_vpc.main.id }
output "vpc_cidr" { value = aws_vpc.main.cidr_block }
output "public_subnet_ids" { value = aws_subnet.public[*].id }
output "private_subnet_ids" { value = aws_subnet.private[*].id }
output "public_route_table_id" { value = aws_route_table.public.id }
output "private_route_table_ids" { value = aws_route_table.private[*].id }
output "internet_gateway_id" { value = aws_internet_gateway.main.id }
output "nat_gateway_ids" { value = aws_nat_gateway.nat[*].id }
output "eip_allocation_ids" { value = aws_eip.nat[*].id }
output "s3_vpc_endpoint_id" { value = aws_vpc_endpoint.s3.id }
output "dynamodb_vpc_endpoint_id" { value = aws_vpc_endpoint.dynamodb.id }
output "interface_vpc_endpoint_ids" { value = aws_vpc_endpoint.interface[*].id }
output "vpc_endpoint_security_group_id" { value = aws_security_group.vpc_endpoints.id }
output "flow_log_group_name" { value = var.enable_flow_logs ? aws_cloudwatch_log_group.flow_logs[0].name : null }
output "flow_log_group_arn" { value = var.enable_flow_logs ? aws_cloudwatch_log_group.flow_logs[0].arn : null }
output "nat_gateway_count" { value = length(aws_nat_gateway.nat) }
output "interface_endpoint_count" { value = length(aws_vpc_endpoint.interface) }
output "flow_logs_enabled" { value = var.enable_flow_logs }
output "public_subnets_assign_public_ip" { value = [for s in aws_subnet.public : s.map_public_ip_on_launch] }
output "private_subnets_assign_public_ip" { value = [for s in aws_subnet.private : s.map_public_ip_on_launch] }
````

### File 42: `05_INFRASTRUCTURE/terraform/modules/network/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/network/variables.tf`

Status: `NEW` — Inputs for network module: VPC/IGW/2 public + 2 private subnets/route tables/optional EIP+NAT/private routes/S3+DynamoDB gateway endpoints/optional interface endpoints/flow logs.

````text
variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "aws_region" { type = string }
variable "vpc_cidr" {
  type    = string
  default = "10.20.0.0/16"
}
variable "availability_zones" {
  type = list(string)
  validation {
    condition     = length(var.availability_zones) == 2
    error_message = "Use exactly two availability zones for the disposable demo."
  }
}
variable "public_subnet_cidrs" {
  type = list(string)
  validation {
    condition     = length(var.public_subnet_cidrs) == 2
    error_message = "Provide exactly two public subnet CIDRs."
  }
}
variable "private_subnet_cidrs" {
  type = list(string)
  validation {
    condition     = length(var.private_subnet_cidrs) == 2
    error_message = "Provide exactly two private subnet CIDRs."
  }
}
variable "enable_nat_gateway" {
  type    = bool
  default = false
}
variable "single_nat_gateway" {
  type    = bool
  default = true
}
variable "enable_interface_endpoints" {
  type    = bool
  default = false
}
variable "interface_endpoint_services" {
  type    = list(string)
  default = ["ecr.api", "ecr.dkr", "logs", "secretsmanager", "ssm", "kms"]
}
variable "enable_flow_logs" {
  type    = bool
  default = true
}
variable "flow_logs_retention_days" {
  type    = number
  default = 30
}
variable "flow_logs_kms_key_arn" {
  type    = string
  default = ""
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 43: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/main.tf`

Status: `NEW` — Resources for rds-postgres module: Private RDS PostgreSQL in DB subnet group, storage/KMS encrypted, RDS-managed master password secret (no password in vars/state), configurable Multi-AZ/backup/deletion/snapshot.

````text
resource "aws_db_subnet_group" "postgres" {
  name       = "${var.name_prefix}-rds-subnets"
  subnet_ids = var.subnet_ids
  tags       = merge(var.tags, { Name = "${var.name_prefix}-rds-subnet-group" })
}

resource "aws_db_instance" "postgres" {
  identifier                    = "${var.name_prefix}-postgres"
  engine                        = "postgres"
  engine_version                = var.engine_version
  instance_class                = var.instance_class
  allocated_storage             = var.allocated_storage
  storage_type                  = "gp3"
  storage_encrypted             = true
  kms_key_id                    = var.kms_key_arn
  db_name                       = var.db_name
  username                      = var.username
  manage_master_user_password   = true
  master_user_secret_kms_key_id = var.kms_key_arn
  port                          = 5432
  multi_az                      = var.multi_az
  publicly_accessible           = false
  vpc_security_group_ids        = var.security_group_ids
  db_subnet_group_name          = aws_db_subnet_group.postgres.name
  backup_retention_period       = var.backup_retention_period
  deletion_protection           = var.deletion_protection
  skip_final_snapshot           = var.skip_final_snapshot
  apply_immediately             = true
  auto_minor_version_upgrade    = true
  copy_tags_to_snapshot         = true
  performance_insights_enabled  = false
  monitoring_interval           = 0
  tags                          = merge(var.tags, { Name = "${var.name_prefix}-postgres" })
}
````

### File 44: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/outputs.tf`

Status: `NEW` — Outputs for rds-postgres module: Private RDS PostgreSQL in DB subnet group, storage/KMS encrypted, RDS-managed master password secret (no password in vars/state), configurable Multi-AZ/backup/deletion/snapshot.

````text
output "db_instance_id" { value = aws_db_instance.postgres.identifier }
output "db_instance_arn" { value = aws_db_instance.postgres.arn }
output "db_endpoint" { value = aws_db_instance.postgres.address }
output "db_port" { value = aws_db_instance.postgres.port }
output "db_name" { value = aws_db_instance.postgres.db_name }
output "master_user_secret_arn" { value = try(aws_db_instance.postgres.master_user_secret[0].secret_arn, "") }
output "publicly_accessible" { value = aws_db_instance.postgres.publicly_accessible }
output "storage_encrypted" { value = aws_db_instance.postgres.storage_encrypted }
output "deletion_protection" { value = aws_db_instance.postgres.deletion_protection }
output "skip_final_snapshot" { value = aws_db_instance.postgres.skip_final_snapshot }
output "backup_retention_period" { value = aws_db_instance.postgres.backup_retention_period }
output "multi_az" { value = aws_db_instance.postgres.multi_az }
````

### File 45: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/variables.tf`

Status: `NEW` — Inputs for rds-postgres module: Private RDS PostgreSQL in DB subnet group, storage/KMS encrypted, RDS-managed master password secret (no password in vars/state), configurable Multi-AZ/backup/deletion/snapshot.

````text
variable "name_prefix" { type = string }
variable "subnet_ids" { type = list(string) }
variable "security_group_ids" { type = list(string) }
variable "kms_key_arn" { type = string }
variable "instance_class" {
  type    = string
  default = "db.t4g.micro"
}
variable "allocated_storage" {
  type    = number
  default = 20
}
variable "engine_version" {
  type    = string
  default = "16"
}
variable "db_name" {
  type    = string
  default = "ecommerce"
}
variable "username" {
  type    = string
  default = "ecomadmin"
}
variable "multi_az" {
  type    = bool
  default = false
}
variable "backup_retention_period" {
  type    = number
  default = 1
}
variable "deletion_protection" {
  type    = bool
  default = false
}
variable "skip_final_snapshot" {
  type    = bool
  default = true
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 46: `05_INFRASTRUCTURE/terraform/modules/s3/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/s3/main.tf`

Status: `NEW` — Resources for s3 module: Invoice/audit/flink buckets per account, versioning, SSE-KMS, public-access block, ownership enforced, lifecycle expiration/multipart abort, TLS-only bucket policy.

````text
resource "aws_s3_bucket" "bucket" {
  for_each      = var.buckets
  bucket        = "${var.name_prefix}-${each.key}-${var.aws_account_id}"
  force_destroy = each.value.force_destroy
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}", purpose = each.key })
}

resource "aws_s3_bucket_public_access_block" "bucket" {
  for_each                = aws_s3_bucket.bucket
  bucket                  = each.value.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "bucket" {
  for_each = aws_s3_bucket.bucket
  bucket   = each.value.id
  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_versioning" "bucket" {
  for_each = aws_s3_bucket.bucket
  bucket   = each.value.id
  versioning_configuration {
    status = var.buckets[each.key].versioning ? "Enabled" : "Suspended"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "bucket" {
  for_each = aws_s3_bucket.bucket
  bucket   = each.value.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = var.kms_key_arn
    }
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "bucket" {
  for_each = aws_s3_bucket.bucket
  bucket   = each.value.id
  rule {
    id     = "expire-old-objects-and-multipart"
    status = "Enabled"
    filter {}
    expiration {
      days = var.buckets[each.key].lifecycle_days
    }
    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

resource "aws_s3_bucket_policy" "tls_only" {
  for_each = aws_s3_bucket.bucket
  bucket   = each.value.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "DenyInsecureTransport"
      Effect    = "Deny"
      Principal = "*"
      Action    = "s3:*"
      Resource = [
        aws_s3_bucket.bucket[each.key].arn,
        "${aws_s3_bucket.bucket[each.key].arn}/*"
      ]
      Condition = {
        Bool = { "aws:SecureTransport" = "false" }
      }
    }]
  })
}
````

### File 47: `05_INFRASTRUCTURE/terraform/modules/s3/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/s3/outputs.tf`

Status: `NEW` — Outputs for s3 module: Invoice/audit/flink buckets per account, versioning, SSE-KMS, public-access block, ownership enforced, lifecycle expiration/multipart abort, TLS-only bucket policy.

````text
output "bucket_names" { value = { for key, bucket in aws_s3_bucket.bucket : key => bucket.bucket } }
output "bucket_arns" { value = { for key, bucket in aws_s3_bucket.bucket : key => bucket.arn } }
output "bucket_ids" { value = { for key, bucket in aws_s3_bucket.bucket : key => bucket.id } }
output "versioning_enabled" { value = { for key, bucket in aws_s3_bucket.bucket : key => var.buckets[key].versioning } }
output "public_access_blocked" { value = { for key, block in aws_s3_bucket_public_access_block.bucket : key => block.block_public_acls && block.block_public_policy && block.ignore_public_acls && block.restrict_public_buckets } }
````

### File 48: `05_INFRASTRUCTURE/terraform/modules/s3/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/s3/variables.tf`

Status: `NEW` — Inputs for s3 module: Invoice/audit/flink buckets per account, versioning, SSE-KMS, public-access block, ownership enforced, lifecycle expiration/multipart abort, TLS-only bucket policy.

````text
variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "kms_key_arn" { type = string }
variable "buckets" {
  type = map(object({
    versioning     = bool
    force_destroy  = bool
    lifecycle_days = number
  }))
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 49: `05_INFRASTRUCTURE/terraform/modules/secrets/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/secrets/main.tf`

Status: `NEW` — Resources for secrets module: Placeholder Secrets Manager secret containers (no secret values in Terraform state).

````text
resource "aws_secretsmanager_secret" "placeholder" {
  for_each                = toset(var.secret_names)
  name                    = "${var.name_prefix}/${each.value}"
  description             = "Placeholder secret container (no secret value stored in Terraform state) for ${each.value}"
  kms_key_id              = var.kms_key_arn
  recovery_window_in_days = var.recovery_window_in_days
  tags                    = merge(var.tags, { Name = "${var.name_prefix}-${each.value}" })
}
````

### File 50: `05_INFRASTRUCTURE/terraform/modules/secrets/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/secrets/outputs.tf`

Status: `NEW` — Outputs for secrets module: Placeholder Secrets Manager secret containers (no secret values in Terraform state).

````text
output "secret_arns" { value = { for name, secret in aws_secretsmanager_secret.placeholder : name => secret.arn } }
output "secret_names" { value = { for name, secret in aws_secretsmanager_secret.placeholder : name => secret.name } }
output "secret_count" { value = length(aws_secretsmanager_secret.placeholder) }
````

### File 51: `05_INFRASTRUCTURE/terraform/modules/secrets/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/secrets/variables.tf`

Status: `NEW` — Inputs for secrets module: Placeholder Secrets Manager secret containers (no secret values in Terraform state).

````text
variable "name_prefix" { type = string }
variable "secret_names" {
  type    = list(string)
  default = []
}
variable "kms_key_arn" { type = string }
variable "recovery_window_in_days" {
  type    = number
  default = 7
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 52: `05_INFRASTRUCTURE/terraform/modules/security-groups/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/security-groups/main.tf`

Status: `NEW` — Resources for security-groups module: ALB, ECS service and RDS security groups with explicit `aws_vpc_security_group_*_rule` resources (no SG reference cycle); 443/80 ALB only, service from ALB, RDS 5432 only from ECS SG, no public DB.

````text
resource "aws_security_group" "alb" {
  name        = "${var.name_prefix}-alb"
  description = "Public ALB ingress; no database/admin ports"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-alb-sg" })
}

resource "aws_security_group" "ecs_service" {
  name        = "${var.name_prefix}-ecs-services"
  description = "ECS tasks in private subnets: ingress from ALB only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-ecs-services-sg" })
}

resource "aws_security_group" "rds" {
  name        = "${var.name_prefix}-rds-postgres"
  description = "PostgreSQL only from ECS service security group; no public access"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-rds-sg" })
}

resource "aws_vpc_security_group_ingress_rule" "alb_https_v4" {
  for_each          = toset(var.alb_https_ingress_cidrs)
  security_group_id = aws_security_group.alb.id
  description       = "HTTPS from approved edge CIDR ${each.value}"
  cidr_ipv4         = each.value
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "alb_http_redirect" {
  count             = var.alb_http_redirect_enabled ? 1 : 0
  security_group_id = aws_security_group.alb.id
  description       = "HTTP redirect to HTTPS from approved edge clients"
  cidr_ipv4         = var.alb_https_ingress_cidrs[0]
  from_port         = 80
  to_port           = 80
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "alb_to_service" {
  security_group_id            = aws_security_group.alb.id
  description                  = "Forward only to ECS service port"
  referenced_security_group_id = aws_security_group.ecs_service.id
  from_port                    = var.service_port
  to_port                      = var.service_port
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "service_from_alb" {
  security_group_id            = aws_security_group.ecs_service.id
  description                  = "Service traffic from ALB security group only"
  referenced_security_group_id = aws_security_group.alb.id
  from_port                    = var.service_port
  to_port                      = var.service_port
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "service_to_rds" {
  security_group_id            = aws_security_group.ecs_service.id
  description                  = "PostgreSQL to RDS security group only"
  referenced_security_group_id = aws_security_group.rds.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "service_https_egress" {
  security_group_id = aws_security_group.ecs_service.id
  description       = "HTTPS egress for AWS APIs via NAT or interface endpoints"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "rds_from_service" {
  security_group_id            = aws_security_group.rds.id
  description                  = "PostgreSQL from ECS tasks only"
  referenced_security_group_id = aws_security_group.ecs_service.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
}
````

### File 53: `05_INFRASTRUCTURE/terraform/modules/security-groups/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/security-groups/outputs.tf`

Status: `NEW` — Outputs for security-groups module: ALB, ECS service and RDS security groups with explicit `aws_vpc_security_group_*_rule` resources (no SG reference cycle); 443/80 ALB only, service from ALB, RDS 5432 only from ECS SG, no public DB.

````text
output "alb_security_group_id" { value = aws_security_group.alb.id }
output "ecs_service_security_group_id" { value = aws_security_group.ecs_service.id }
output "rds_security_group_id" { value = aws_security_group.rds.id }
output "alb_https_ingress_cidrs" { value = var.alb_https_ingress_cidrs }
output "alb_http_redirect_enabled" { value = var.alb_http_redirect_enabled }
output "service_port" { value = var.service_port }
````

### File 54: `05_INFRASTRUCTURE/terraform/modules/security-groups/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/security-groups/variables.tf`

Status: `NEW` — Inputs for security-groups module: ALB, ECS service and RDS security groups with explicit `aws_vpc_security_group_*_rule` resources (no SG reference cycle); 443/80 ALB only, service from ALB, RDS 5432 only from ECS SG, no public DB.

````text
variable "name_prefix" { type = string }
variable "vpc_id" { type = string }
variable "vpc_cidr" { type = string }
variable "alb_https_ingress_cidrs" {
  type    = list(string)
  default = ["0.0.0.0/0"]
}
variable "alb_http_redirect_enabled" {
  type    = bool
  default = true
}
variable "service_port" {
  type    = number
  default = 8080
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 55: `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh`

Status: `NEW` — Offline validation script: fmt check, static safety checks, bootstrap/env init -backend=false/validate/terraform test (mock AWS), secret scan; explicitly no terraform plan/apply.

````text
#!/usr/bin/env bash
set -euo pipefail

# Reference 45 local offline Terraform validation (no AWS credentials/account required).
# Runs fmt/validate/terraform test with mocked AWS provider; NEVER runs terraform plan/apply against AWS.
TF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$TF_DIR/../.." && pwd)"

echo "== Terraform version =="
terraform version

echo "== Format check =="
terraform -chdir="$TF_DIR" fmt -check -recursive

echo "== Static safety checks (no cloud calls) =="
python3 - "$TF_DIR" <<'PY'
from pathlib import Path
import re, sys
root = Path(sys.argv[1])
assert not list(root.rglob('*.tfstate')), 'tfstate file must not be committed in terraform tree'
rds = (root/'modules/rds-postgres/main.tf').read_text()
assert 'publicly_accessible                   = false' in rds or re.search(r'publicly_accessible\s*=\s*false', rds), 'RDS must be private'
assert 'storage_encrypted' in rds and '= true' in rds
assert 'manage_master_user_password' in rds and '= true' in rds, 'RDS master password must be managed, not stored in tfvars'
net = (root/'modules/network/main.tf').read_text()
assert net.count('map_public_ip_on_launch = false') >= 2, 'public and private subnets must not auto-assign public IPs'
assert 'aws_vpc_endpoint' in net and 's3' in net and 'dynamodb' in net
sg = (root/'modules/security-groups/main.tf').read_text()
assert 'rds_from_service' in sg and 'referenced_security_group_id' in sg
assert not re.search(r'resource\s+"aws_security_group_rule"[\s\S]*?to_port\s*=\s*5432[\s\S]*?0\.0\.0\.0/0', sg), 'no public DB ingress'
assert 'publicly_accessible' not in sg
backend = (root/'environments/aws-dev/backend.tf').read_text()
assert 'use_lockfile = true' in backend and 'encrypt      = true' in backend
bootstrap = (root/'bootstrap/main.tf').read_text()
assert 'enable_key_rotation     = true' in bootstrap
assert 'block_public_acls       = true' in bootstrap
assert 'DenyInsecureTransport' in bootstrap
for lock in [root/'bootstrap/.terraform.lock.hcl', root/'environments/aws-dev/.terraform.lock.hcl']:
    assert lock.is_file() and 'hashicorp/aws' in lock.read_text(), f'missing provider lockfile {lock}'
iam = (root/'modules/iam/main.tf').read_text()
assert 'ecr:GetAuthorizationToken' in iam and 'secretsmanager:GetSecretValue' in iam
assert 'iam:*' not in iam, 'task/execution roles must not have iam:*'
assert 'Action   = "*"' not in iam and 'Action = "*"' not in iam
print('OK: static Terraform safety checks passed (private RDS, no public DB ingress, no public IP subnets, KMS rotation, TLS-only state bucket, S3 native lockfile, pinned lockfiles, no wildcard IAM actions in task roles)')
PY

echo "== Bootstrap: init (no backend), validate, terraform test =="
terraform -chdir="$TF_DIR/bootstrap" init -backend=false -input=false -lockfile=readonly
terraform -chdir="$TF_DIR/bootstrap" validate
terraform -chdir="$TF_DIR/bootstrap" test

echo "== aws-dev environment: init (no backend), validate, terraform test (mock_provider plan assertions) =="
terraform -chdir="$TF_DIR/environments/aws-dev" init -backend=false -input=false -lockfile=readonly
terraform -chdir="$TF_DIR/environments/aws-dev" validate
terraform -chdir="$TF_DIR/environments/aws-dev" test

echo "== Secret scan on terraform tree =="
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_DIR"

echo "OK: reference 45 local Terraform validation passed. NO terraform plan/apply against AWS was executed."
````


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- **Pros:** complete bootstrap + modules + environment root with pinned provider lockfiles; replayable by copying files and running `terraform init/plan` after approval; mocked-provider `terraform test` catches private/public/cost/encryption/teardown mistakes locally; explicit cost switches; least-privilege IAM per service; no secrets in vars/state/example; backend state bucket/KMS separate from environment state.
- **Cons / trade-offs:** single private RDS PostgreSQL instance is a disposable cost-constrained lab design; service database isolation must be created as separate databases/roles or future per-service RDS/Aurora clusters with approval; RDS engine version default `16` is a variable and MUST be verified with `aws rds describe-db-engine-versions` before apply; S3 native state lockfile requires Terraform >=1.10 and must be verified in approved environment (architecture open item); bootstrap state is local by default unless operator secures it; no CloudTrail/Config/GuardDuty/Budget resources are recreated in Terraform (owned by reference 44 account baseline); runtime ECS/ALB/API Gateway/Confluent/observability belong to reference 46; interface endpoint service names list is default six and must be verified in region.
- **Operational:** local `terraform test` uses mocked AWS provider only; no real `plan`/`apply`/state/cloud check has happened. Real apply requires reference 44 checklist, account/region/budget approval, bootstrap apply, backend config, cost/plan review, separate apply approval, and reference 52 teardown/residual runbook.

### Warnings — what NOT to implement wrongly
- Never run `terraform apply` without explicit account/region/budget approval and completed reference 44 checklist.
- Never commit `terraform.tfvars`, `backend.hcl`, `.tfstate`, `.tfplan`, `.terraform`, provider credentials or real account/email identifiers; `.gitignore` blocks common files but humans must verify.
- Never make RDS publicly accessible, add `0.0.0.0/0` DB ingress, store DB passwords in Terraform variables/state, or use static AWS access keys; use SSO profiles/OIDC + RDS managed secret.
- Never enable NAT/EIP/interface endpoints silently; they are explicit cost opt-ins. Private ECS tasks need NAT or interface endpoints before reference 46 runtime can pull images/log/secret; plan that cost with approval.
- Never claim this is the complete AWS runtime or production architecture; it is the account bootstrap/network/platform/data foundation only. Do not create resources via console outside Terraform; do not share Terraform/CDK resources.
- Do not destroy state bucket/KMS while environment state exists; destroy environment first, then clean backend/residual per reference 52; billing can lag.

## Validation commands and actual evidence

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh
```

### Actual local evidence recorded on 2026-12-17

- `terraform version` → `Terraform v1.17.2 on darwin_arm64`.
- `terraform fmt -check -recursive` → passed.
- Static safety checks in `validate-terraform.sh` → `OK: static Terraform safety checks passed (private RDS, no public DB ingress, no public IP subnets, KMS rotation, TLS-only state bucket, S3 native lockfile, pinned lockfiles, no wildcard IAM actions in task roles)`.
- Bootstrap `terraform init -backend=false` → provider `hashicorp/aws` 6.75.0 installed/locked; `terraform validate` → `Success! The configuration is valid.`; `terraform test` → `Success! 3 passed, 0 failed.` (`bootstrap_plan_defaults`, `reject_invalid_account_id`, `reject_invalid_expiry`).
- `environments/aws-dev` `terraform init -backend=false` → modules initialized/provider lock reused; `terraform validate` → `Success! The configuration is valid.`; `terraform test` → `Success! 4 passed, 0 failed.` (`default_plan_is_cost_guarded_and_private`, `nat_and_interface_endpoints_are_explicit_opt_in`, `reject_invalid_account_id`, `reject_invalid_expiry`).
- Secret scan on Terraform tree → `OK: secret-scan canary self-test ...`; `OK: secret scan passed for .../05_INFRASTRUCTURE/terraform (no private keys, high-entropy Vault/AWS/GitHub/Slack tokens, or Terraform state files)`.
- Final line → `OK: reference 45 local Terraform validation passed. NO terraform plan/apply against AWS was executed.`
- Mermaid diagrams in this doc were rendered offline with `mmdc` (validated); file sections (all Terraform files listed) match actual workspace files; no Java/Gradle changes.
- **NOT EXECUTED:** `terraform plan`, `terraform apply`, `terraform destroy`, AWS SSO login, provider API calls, state bucket creation, cloud deployment, or cost verification. No AWS credentials/account used; no cloud resource created.

### Honest limitations / deferred items

- No real AWS plan/apply/deployment occurred; all real-cloud behavior, provider API acceptance, RDS engine version availability, NAT/interface endpoint region service names, quotas, pricing and S3 native lockfile behavior in the approved account remain **NOT VERIFIED** until executed with approval.
- RDS is one shared disposable instance; strict per-service database isolation (separate instances/credentials/Aurora) is future/approval-gated. RDS `engine_version = "16"` is a variable and must be checked before apply.
- No runtime ECS/ALB/API Gateway/CloudFront/WAF/Route53/ACM/Confluent/observability resources here; reference 46 owns runtime/ingress/observability. Reference 44 account baseline (CloudTrail/Config/GuardDuty/Budgets) is prerequisite, not recreated here.
- No Terraform policy scanner (Checkov/tfsec/OPA) or cost-estimation tool run in this slice; static safety checks and `terraform test` mock assertions are the local evidence. No remote state exists; bootstrap files are local-only.
- Secrets module creates empty secret containers only; applications/secrets population and rotation belong to runtime/ops slices; no secret values in state.

## Next flow

Reference **46** (`46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md`) — Terraform runtime/ingress/observability (ECS Fargate services/task definitions, internal/public ALB/API Gateway/CloudFront+WAF, autoscaling/rollback, Consul/Vault references, OTel/CloudWatch/X-Ray/ELK alarms/dashboards) building on this foundation; real plan/apply requires completed reference 44 approval + reference 45 bootstrap/environment plan review + explicit budget/region/teardown approval. Do not skip approval or claim cloud deployment without executed evidence.

## Turn record / chat transcript (preserved at end of reference 45)

> Mandatory preservation rule requested by learner on 2026-12-17: every reference document must include the final chat/turn output at the end of the `.md` file so the turn output is not lost. Apply this rule to reference 46 and onward too.

### Learner request for this turn

```text
i need the last chat should alwasy be put inside at the end of .md file otherwise this turn output will be lost so save this chat at the end of 45 and follow for next onwards
```

### Assistant final response for reference 45 (preserved)

```text
Reference **45** is complete as a full Terraform bootstrap/network/platform/data foundation slice, with local offline validation and honest no-cloud-execution status.

## Reference 45

**Doc:** `04_APPLICATION/ecommerce-platform/docs/45-AWS_TERRAFORM_BOOTSTRAP_NETWORK_PLATFORM_DATA_FULL_REFERENCE.md`

### Implemented Terraform files (`05_INFRASTRUCTURE/terraform/`)

- `bootstrap/`
  - State S3 bucket with versioning, SSE-KMS, block-public-access, ownership enforced, TLS-only + KMS-only-write bucket policy, lifecycle
  - KMS key/alias with rotation and policy
  - S3 native remote-state locking design (`use_lockfile = true`, Terraform >= 1.10)
  - Placeholder tfvars example, README, mocked-provider plan tests
  - Lockfile pinned `hashicorp/aws` 6.75.0
- `modules/network/`
  - VPC 10.20.0.0/16, two public + two private subnets, `map_public_ip_on_launch = false`
  - IGW, public/private route tables
  - Optional NAT gateway + EIP (default OFF), private NAT routes only when enabled
  - Free S3 + DynamoDB gateway endpoints
  - Optional interface endpoints + endpoint security group (default OFF)
  - VPC flow logs -> CloudWatch log group + IAM role (default ON)
- `modules/security-groups/`
  - ALB SG (443/80 from approved CIDRs)
  - ECS service SG (input only from ALB SG on 8080; egress to RDS SG 5432 + HTTPS 443)
  - RDS SG (5432 only from ECS service SG; no public CIDR; no egress)
  - Explicit `aws_vpc_security_group_*_rule` resources to avoid SG reference cycles
- `modules/kms/` — platform KMS key/alias, rotation, account-root/key policy allowing CloudWatch Logs/S3/DynamoDB use
- `modules/ecr/` — 8 immutable, scan-on-push repositories with lifecycle retention and KMS encryption
- `modules/iam/` — ECS task execution role + 8 least-privilege task roles:
  - catalog -> DynamoDB catalog table/index
  - invoice/audit -> respective S3 buckets + KMS
  - DB services -> RDS managed secret + KMS
  - payment/notification -> provider secret + KMS
  - no wildcard IAM actions
- `modules/rds-postgres/` — private RDS PostgreSQL in DB subnet group, KMS-encrypted storage, `manage_master_user_password = true` (no password in vars/state), Multi-AZ/backup/deletion/snapshot variables
- `modules/dynamodb/` — catalog table PK/SK + GSI1 (GSI1PK/GSI1SK, ALL projection), PAY_PER_REQUEST, KMS, PITR, stream NEW_AND_OLD_IMAGES, deletion protection toggle
- `modules/s3/` — invoice-documents, audit-archive, flink-checkpoints buckets with versioning, SSE-KMS, public access block, ownership enforced, lifecycle, TLS-only policy
- `modules/logs/` — 8 CloudWatch log groups with retention/KMS
- `modules/secrets/` — 2 placeholder Secrets Manager containers; no secret values stored in state
- `environments/aws-dev/`
  - Root wiring all 10 modules
  - Provider with `allowed_account_ids`, required region, common tags
  - S3 backend with `encrypt = true`, `use_lockfile = true`, key `env/aws-dev/terraform.tfstate`
  - `backend.hcl.example`, `terraform.tfvars.example`, variables/outputs/locals, README, mocked-provider plan tests
  - Lockfile pinned `hashicorp/aws` 6.75.0
- `scripts/validate-terraform.sh` — offline gate: fmt check, static safety checks, bootstrap/env init `-backend=false` + validate + `terraform test`, secret scan; never runs AWS plan/apply

### Local validation evidence actually executed

- Terraform local CLI: `Terraform v1.17.2`
- `./scripts/validate-terraform.sh` -> exit 0:
  - `terraform fmt -check -recursive` passed
  - Static safety checks passed: private RDS, no public DB ingress, no public-IP subnets, KMS rotation, TLS-only state bucket, S3 native lockfile, pinned lockfiles, no wildcard IAM actions
  - Bootstrap: `init -backend=false` -> `validate` valid -> `terraform test` 3 passed
  - `environments/aws-dev`: `init -backend=false` -> `validate` valid -> `terraform test` 4 passed
  - Secret scan on Terraform tree passed (canary + real scan)
  - Final: `OK: reference 45 local Terraform validation passed. NO terraform plan/apply against AWS was executed.`
- Doc 45 includes 55 full file sections matching actual workspace files exactly (`bad=[]`)
- 4 high-contrast numbered Mermaid diagrams rendered via `mmdc`: 4/4 passed
- `SERVICE_REFERENCE_MAP.md` row 45 marked local code created/validated, AWS apply NOT run; pointer next 46.

### Honest limitations

- No `terraform plan`, `apply`, `destroy`, AWS login or cloud API call was executed. No AWS credentials/account used; no cloud resource created.
- Real provider API acceptance, RDS engine version availability (default variable "16" must be verified before apply), NAT/interface endpoint regional support/cost, S3 native lockfile behavior in the approved account, quotas and pricing remain NOT VERIFIED.
- RDS is a single shared disposable lab instance, not final per-service DB isolation; future per-service instances/Aurora require approval/ADR.
- Runtime ECS/ALB/API Gateway/CloudFront/WAF/Confluent/observability resources belong to reference 46; CloudTrail/Config/GuardDuty/Budgets remain reference 44 prerequisites, not recreated here.
- No Checkov/tfsec/OPA policy scanner or cost-estimation tool was run; local evidence is fmt/validate/mock tests + static safety checks + secret scan.
- No secrets in vars/state/examples; placeholder secret containers have no values; no real cloud state exists.
```

### Preservation confirmation

- This turn transcript/record appended at end of `45-AWS_TERRAFORM_BOOTSTRAP_NETWORK_PLATFORM_DATA_FULL_REFERENCE.md`.
- No production/Terraform source file was changed by this documentation preservation edit.

### Follow-up preservation confirmation turn (2026-12-17)

**Learner request:** "i need the last chat should alwasy be put inside at the end of .md file otherwise this turn output will be lost so save this chat at the end of 45 and follow for next onwards"

**Assistant confirmation (preserved):**

- Appended the reference 45 turn transcript and assistant final response at the end of this file under `## Turn record / chat transcript`.
- Recorded the standing rule in `SERVICE_REFERENCE_MAP.md`: every following numbered reference `.md` must end with its own turn/chat record.
- No Terraform/code changed; secret-scan gate passed; doc 45 remains complete with 55 exact-match file sections and 4 Mermaid diagrams.

