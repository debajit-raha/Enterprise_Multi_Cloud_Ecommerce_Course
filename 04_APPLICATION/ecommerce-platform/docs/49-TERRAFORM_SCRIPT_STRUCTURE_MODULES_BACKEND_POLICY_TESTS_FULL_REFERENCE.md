# 49 — Terraform Script Structure, Modules, Backend, Policy Tests and Engineering Verification Full Reference

> **Reference order:** 49 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/49-TERRAFORM_SCRIPT_STRUCTURE_MODULES_BACKEND_POLICY_TESTS_FULL_REFERENCE.md`
> **Service/scope:** Terraform engineering quality — complete module/root contract (`main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`), pinned providers/lockfiles, encrypted/locked S3 backend, common tags, variable validation, dependency order, mock-provider tests, OPA/Conftest policies, TFLint, state/secret hygiene, plan review/drift/upgrade/destroy procedures.
> **Slice:** Reference 49 Terraform structure/policy/scanner hardening building on references 45/46 (Terraform roots/modules/runtime) and 47 (cloud Console/CLI verification guide).
> **Document status:** LOCAL TERRAFORM STRUCTURE + POLICY + SCANNER CODE VALIDATED OFFLINE — **NO AWS `terraform plan`/`apply`/`destroy`/import, cloud credentials or resource change executed**
> **Applied in actual repository:** LOCAL TERRAFORM CODE/POLICY/SCRIPTS YES; AWS APPLY/DRIFT CHECK NOT EXECUTED / NOT VERIFIED
> **Predecessor reference:** `48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `50-TERRAFORM_CERTIFICATION_HANDSON_PATH_ASSOCIATE_OPERATIONS_FULL_REFERENCE.md`

## Clear classification

- **IMPLEMENTED AND LOCALLY EXECUTED IN THIS SLICE:**
  - **Module contract on all 14 modules** (`network`, `security-groups`, `kms`, `ecr`, `iam`, `rds-postgres`, `dynamodb`, `s3`, `logs`, `secrets`, `ingress`, `ecs-runtime`, `edge`, `observability`): added `versions.tf` (Terraform >= 1.10.0, AWS provider ~> 6.0) and `README.md` (purpose, requirements, inputs, outputs, security/cost notes, usage), alongside existing `main.tf`, `variables.tf`, `outputs.tf`.
  - **OPA/Conftest Rego v1 policy suite** (`policies/ecommerce.rego`): 18 deny rules across RDS private/encrypted/managed password, S3 public-access-block/ACL/KMS encryption, KMS rotation, DynamoDB on-demand/PITR/encryption, world-open DB/admin SG ingress ports (5432/3306/22/3389), inline SG blocks, unauthenticated API Gateway routes except `GET /health`, WAF custom response 429, CloudFront HTTPS-only viewer/origin, S3 backend encryption/native lockfile. Positive run: **1242 tests, 1242 passed, 0 failures**; negative fixture run: insecure fixture correctly fails with expected RDS/S3/KMS/SG/API/WAF/backend findings.
  - **TFLint built-in ruleset** `.tflint.hcl` pinned image `ghcr.io/terraform-linters/tflint@sha256:65b994...` → **0 warnings/errors** after fixing real unused declarations/inline SG block.
  - **Real structural fixes found by scanners:** network `vpc_endpoints` SG now uses explicit `aws_vpc_security_group_ingress_rule.vpc_endpoints_https` instead of inline ingress; removed unused `aws_account_id`/`aws_region` variables from edge, unused `aws_region` from ingress, unused `local.s3_services` from IAM, unused module args in env root; `purpose` tag now uses `var.project` (fixes unused `project` variable, value remains `ecommerce-aws-dev-lab` by default).
  - **Offline structure validator** `scripts/verify_terraform_structure.py` and full gate `scripts/validate-terraform-policy.sh`: checks required root/module files, README/versions contract, pinned lockfiles `hashicorp/aws 6.75.0` with hashes, encrypted/locked S3 backend, bootstrap state bucket/KMS safeguards, 7 common tags, account/expiry validation blocks, 14-module order/tags, 9 env + 3 bootstrap test runs, absence of state/plan/real tfvars/backend.hcl/secret patterns, and pinned policy images.
- **DOCUMENTATION-ONLY OPERATIONAL PROCEDURES:** plan review/approval, drift detection (`terraform plan -detailed-exitcode` only after approved backend), provider/module upgrade procedure, state migration/`moved`/`import` steps, destroy-plan review. **Not executed against cloud.**
- **OPTIONAL / NOT SELECTED IN AUTOMATED RUN:** Checkov/Trivy/tfsec/OPA standalone binary; TFLint AWS ruleset plugin (template commented in `.tflint.hcl`; selected built-in TFLint + Conftest/Rego + Python structure validator instead). External remote backend init/plan/drift/apply/destroy (requires reference 44 approval + bootstrap + credentials).
- **NOT IN THIS SLICE:** Cloud deployment/verification (references 46/47), Terraform certification labs (reference 50), isolated CDK (51), lifecycle/teardown execution (52), multicloud ports (53/54), performance (55), release gate (56), other labs (57–65).
- **NOT PRODUCTION PATH / DO NOT DO:** Committing `terraform.tfvars`, `backend.hcl`, state/plans, provider credentials or secret values; running `terraform apply` from policy script (it never does); applying policy exemptions or ignoring TFLint warnings silently; editing resources in Console outside Terraform; copying the insecure policy fixtures into real configs; treating offline policy tests as cloud deployment evidence.
- **Removed files:** None (only code cleanup inside existing files).

## Start here — real-life analogy, why it matters, and numbered visual map (reference 49)

**Story in plain words (the city building-code office):** References 45/46 designed the campus and shops; reference 49 is the **building-code inspection of the blueprint set itself**. Every room module now has a standard cover sheet (`README.md`), a required code edition (`versions.tf`), walls/doors/windows (`main.tf`/`variables.tf`/`outputs.tf`), and a locked tool kit (provider lockfile `6.75.0`). The master plan cabinet uses an encrypted, versioned, locked remote drawer (S3 backend + KMS + `use_lockfile=true`), and every blueprint carries the same seven colored labels (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`). Before any construction crew touches the site, three inspectors check the plan: the **structure inspector** (`verify_terraform_structure.py`) checks every required sheet, lockfile hash, tag, validation rule, module order, test count and that no secret/state/plan was left on the table; the **rule inspector** (OPA/Conftest) reads 18 safety rules and rejects bad RDS/S3/KMS/SG/API/WAF/CloudFront/backend designs — and is tested with a deliberately bad fixture to prove it actually shouts; the **lint inspector** (TFLint) catches unused declarations and untidy leftovers. Only after all three pass does the existing mock-provider test lab run (9 environment + 3 bootstrap tests). The **construction permit** (plan/approval/drift/upgrade/destroy) is still a human-approved, read-only-first procedure; the inspectors never pour concrete themselves.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Standard cover sheet per room | `README.md` per module | Documents purpose, requirements, inputs, outputs, security/cost notes, usage. | Hidden assumptions; modules become copied mystery files. |
| Required code edition | `versions.tf` per module + root versions | Pins Terraform >=1.10 and AWS provider ~>6.0 consistently. | Modules drift onto incompatible provider syntax/features. |
| Locked tool kit box | `.terraform.lock.hcl` in bootstrap and env root | Pins hashicorp/aws 6.75.0 with cryptographic hashes. | Silent provider upgrades/replacements/breakage. |
| Fireproof locked master plan drawer | S3 remote backend + KMS + `encrypt=true` + `use_lockfile=true` | Encrypted/versioned/locked state with native S3 lock. | Lost/corrupt state, concurrent applies, plaintext state. |
| Seven colored labels | Common tags map in locals + provider default_tags + module tags | Consistent ownership/expiry/data-class/cost-center visibility. | Untraceable cost/resources, missed teardown expiry. |
| Validation slip checks | `aws_account_id` 12-digit and `expiry` date validation blocks | Rejects wrong account/date before any plan. | Wrong account or undeclared expiry could reach plan. |
| Three inspectors | Structure validator + Conftest/Rego + TFLint | Checks files/lockfile/backend/tags/tests/secrets; enforces 18 security rules; catches code smells. | Broken/unsafe/unpinned Terraform reaches deployment. |
| Drama rehearsal with bad blueprint | Negative Conftest fixtures | Proves policies actually fail insecure RDS/S3/KMS/SG/API/WAF/CloudFront/backend. | Policy suite silently passes everything (false assurance). |
| Mock construction lab | `terraform test` with `mock_provider "aws"` | 9 env + 3 bootstrap plan assertions without cloud credentials/cost. | Regressions in private/cost/edge/alerts hit real plan. |
| Construction permit workflow | Read-only plan, human cost/security review, separate apply approval | Prevents surprise replacements/cost/public exposure. | Blind apply/destroy; accidental cloud spend. |
| Building inspector revisit | Drift detection plan (`-detailed-exitcode`) | Finds Console-side drift and forces code corrections/imports. | Reality diverges from Terraform; next apply surprises. |
| Renovation permit | Provider/module upgrade + `moved`/`import` procedure | Controlled lockfile/provider upgrades and safe refactors. | Forced resource replacement/data loss. |
| Demolition permit | Destroy-plan review/teardown reference 52 | Confirms exact removable resources and residual/cost checks. | Accidental destroy of state/shared resources or leftover billables. |

### Detailed baby-step verification guide — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Read references 45/46 (Terraform roots/modules/runtime) and 47 (Console/CLI verification). Do not add AWS credentials for local structure/policy checks. | Keeps engineering checks offline and separates them from approved cloud execution. | You understand bootstrap vs environment root, lockfiles, tags, cost flags, policy script. |
| 2 | Run the complete offline gate from `05_INFRASTRUCTURE/terraform`: `./scripts/validate-terraform-policy.sh`. | Executes structure validator + `terraform fmt -check -recursive` + Conftest positive + negative fixtures + TFLint + existing fmt/validate/mock-test/runtime-contract/secret-scan gate. | Exit 0; outputs include structure OK, `1242 tests, 1242 passed`, negative fixture OK, TFLint 0 warnings, bootstrap 3 tests, env 9 tests, runtime contract/local 429 harness OK, secret scan OK, final reference 49 no-cloud line. |
| 3 | Inspect module contract: for each of the 14 directories under `modules/`, confirm `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`. | Ensures every module is self-describing/reusable and no module is an unverified special case. | `for d in modules/*; do ls "$d"/{main,variables,outputs,versions}.tf "$d"/README.md; done` shows all 5 files per module. |
| 4 | Inspect root/backend/versions/tags/validation: `environments/aws-dev/{versions.tf,providers.tf,backend.tf,variables.tf,locals.tf,main.tf,outputs.tf}` + `bootstrap/` + both `.terraform.lock.hcl`; verify no `terraform.tfvars`, `backend.hcl`, `*.tfstate`, `*.tfplan` exists (examples are suffixed `.example`). | Confirms backend encryption/locking, account guard, common tags, validation, pinned provider hashes and no secret/state residue. | Structure validator prints OK; `grep -n "hashicorp/aws\|version     = \"6.75.0\"\|zh:" ...lock.hcl` shows pins/hashes; `find . -name '*.tfstate' -o -name '*.tfplan'` returns none. |
| 5 | Review 14-module composition order in `environments/aws-dev/main.tf`: KMS → network → security_groups → ECR → DynamoDB → RDS → S3 → logs → secrets → IAM → ingress → ecs_runtime → edge → observability; all modules receive `tags`. | Ensures dependencies (e.g., KMS/network/SG before RDS; IAM after logs/ECR; runtime after ingress/IAM) stay explicit. | Structure validator asserts order/tags; `grep -n '^module "' environments/aws-dev/main.tf` matches order. |
| 6 | Review policy rules `policies/ecommerce.rego` and run Conftest manually if desired: `docker run --rm -v "$PWD:/workspace" -w /workspace openpolicyagent/conftest@sha256:0e77cdf7c1fcde035f3c579e4aaa6664ee2a8be5777eaa9af9f520cdd02280c0 test --parser hcl2 --policy policies --all-namespaces $(find . -name '*.tf' -not -path './.terraform/*' -not -path '*/.terraform/*' -not -path './policies/testdata/*' | sort)`. | Shows each deny rule passes on real config and fails on the negative fixture. | Positive 1242/1242 passed; negative fixture fails with RDS/S3/KMS/SG/route/WAF/backend findings. |
| 7 | Run TFLint pinned image: `docker run --rm -v "$PWD:/workspace" -w /workspace ghcr.io/terraform-linters/tflint@sha256:65b9944a9274c4989492c1d79998c2801664bf8a55fddb4bd3a9e6d73a006ddc --recursive`. | Catches unused variables/locals, missing version constraints, and other module hygiene issues. | Exit 0, no warnings/errors. |
| 8 | After reference 44 approval and bootstrap plan review/apply: copy `environments/aws-dev/backend.hcl.example` → `backend.hcl` (ignored), `terraform.tfvars.example` → `terraform.tfvars` (ignored), run `terraform init -backend-config=backend.hcl` from `environments/aws-dev` (only when approved). | Connects to real encrypted/locked remote state; local `init -backend=false` cannot test remote backend. | Init succeeds using approved bucket/KMS/region; no state/plan committed. **Not executed in this slice.** |
| 9 | Run read-only plan: `terraform plan -out=runtime.tfplan` (not committed) and review: account/region, resource changes, private/public exposure, cost flags (NAT/interface/ALB/edge/CloudFront), IAM/secret references, no unexpected destroy/replace. Add cost estimate. | Human plan review is the permit before any construction. | Plan saved locally, reviewed and approved by owner; separate explicit apply approval recorded. **Not executed in this slice.** |
| 10 | Apply only after separate approval: `terraform apply runtime.tfplan`; then verify outputs and reference 47 Console/CLI evidence. Delete local plan after use; never commit it. | Ensures only reviewed plan is applied and evidence is captured. | Apply output/evidence recorded; reference 47 checklist completed; teardown owner/date set. **Not executed here.** |
| 11 | Drift detection (after deployment): run `terraform plan -detailed-exitcode` read-only with approved backend/profile. Exit 0 = no drift; exit 2 = drift shown; exit 1 = error. Do not auto-apply drift; correct code or use approved import/moved block; rerun policy/tests/plan. | Detects Console/out-of-band drift and restores Terraform ownership discipline. | Drift plan reviewed; any change goes through code/approval; evidence stored. **Not executed here.** |
| 12 | Provider/module upgrade: change version/lockfile in a branch, run `terraform init -upgrade` only with approval, then structure/policy/TFLint/tests/validate/plan review, check for replacements; rollback by reverting code+lockfile. | Prevents silent provider upgrades and forced resource replacement. | Lockfile changes reviewed; plan shows no unexpected replacement/data loss; tests/policies pass. **Not executed here.** |
| 13 | Refactor/state migration: move module addresses using `moved` blocks or `terraform state mv`/`import` only after backup/approval; never edit state JSON manually; verify plan shows move/import/no destroy. | Preserves existing resources when module layout changes. | Plan shows move/import only; policy/tests pass; state backup secured. **Not executed here.** |
| 14 | Destroy plan (reference 52): `terraform plan -destroy -out=destroy.tfplan` read-only first; review exact resources, state bucket/KMS preservation, RDS snapshot/deletion protection, S3 force_destroy implications, CloudFront/WAF/Secrets/KMS deletion windows; apply destroy only with typed approval; then residual/cost check. | Prevents accidental destruction/loss and surprises cost. | Destroy plan reviewed/approved; only then apply; residual check and billing lag noted. **Not executed here.** |

### Verification and validation checklist (actually executed for reference 49)

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform-policy.sh
```

**Honest status:** executed offline only (no AWS credentials/cloud calls): structure validator, `terraform fmt -check -recursive`, Conftest positive 1242/1242 + negative fixture, TFLint 0 warnings, bootstrap/env `terraform init -backend=false`/`validate`/`terraform test` (3 + 9 tests), runtime contract/local 429 harness, secret scan. **No `terraform plan`/`apply`/`destroy`/import against AWS, no backend init against S3, no drift/upgrade/state-migration execution.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 49.1 — Terraform engineering contract map

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
T1["1. Root versions.tf pins Terraform >= 1.10 and AWS ~> 6.0"]:::security
    T2["2. environments/aws-dev lockfile pins hashicorp/aws 6.75.0 hashes"]:::security
    T3["3. backend.tf S3 remote state with encrypt true and use_lockfile true"]:::data
    T4["4. providers.tf allowed_account_ids plus default common tags"]:::security
    T5["5. 14 modules each main variables outputs versions README"]:::step
    T6["6. Root composes modules in dependency order with common tags"]:::step
    T7["7. Mock-provider terraform tests prove 9 env plus 3 bootstrap assertions"]:::verify
    T1 --> T2 --> T3 --> T4 --> T5 --> T6 --> T7
```

### Diagram 49.2 — Policy and scanner validation flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
P1["1. verify_terraform_structure.py checks files lockfiles backend tags validations tests secrets"]:::verify
    P2["2. terraform fmt -check -recursive"]:::verify
    P3["3. Conftest positive HCL policies 1242 assertions pass"]:::security
    P4["4. Conftest negative fixture must fail with expected findings"]:::warn
    P5["5. TFLint built-in rules zero warnings"]:::verify
    P6["6. Existing validate-terraform.sh runs init validate test runtime contracts secret scan"]:::step
    P7["7. Evidence recorded; no terraform plan/apply against AWS"]:::data
    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7
```

### Diagram 49.3 — Plan review and approval gate

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
M1["1. bootstrap state bucket KMS key plan approved and applied once"]:::security
    M2["2. environments/aws-dev init with backend-config backend.hcl"]:::step
    M3["3. terraform plan -out runtime.tfplan reviewed read-only"]:::data
    M4["4. Human checks cost, private network, flags, no replacement/destroy surprise"]:::security
    M5["5. Separate explicit apply approval then apply saved plan only"]:::step
    M6["6. Inspect outputs and reference 47 Console/CLI evidence"]:::verify
    M1 --> M2 --> M3 --> M4 --> M5 --> M6
```

### Diagram 49.4 — Drift detection and correction flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
D1["1. Scheduled or manual read-only terraform plan -detailed-exitcode"]:::data
    D2["2. Exit 0 no drift; exit 2 drift detected; exit 1 error"]:::verify
    D3["3. Review plan diff and tag ownership; no auto-apply on drift"]:::security
    D4["4. Fix via code or approved import/moved block; never console patching"]:::warn
    D5["5. Re-run plan validate test policy gates"]:::step
    D6["6. Record drift evidence; reference 47 verifies live resources"]:::verify
    D1 --> D2 --> D3 --> D4 --> D5 --> D6
```

### Diagram 49.5 — Provider/module upgrade and state migration flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
U1["1. Read provider release notes and pin new version in lockfile"]:::step
    U2["2. Update required constraints only if needed and commit lockfile"]:::security
    U3["3. Run fmt validate policy tests and mock-provider plan tests"]:::verify
    U4["4. Review plan for replacement or state migration"]:::security
    U5["5. Use moved/import blocks for refactors with approval"]:::data
    U6["6. Rollback plan: previous lockfile and code commit; no blind apply"]:::warn
    U1 --> U2 --> U3 --> U4 --> U5 --> U6
```

### Diagram 49.6 — Local validation/evidence sequence (no cloud call this turn)

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#E3F2FD","actorTextColor":"#0D47A1","actorBorder":"#1565C0","signalColor":"#37474F","signalTextColor":"#1B5E20","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","noteBkgColor":"#E8F5E9","noteTextColor":"#1B5E20","noteBorderColor":"#2E7D32"}} }%%
sequenceDiagram
    autonumber
    participant Dev as Learner
    participant Struct as Structure and policy scripts
    participant TF as Terraform local CLI
    participant Con as Conftest and TFLint
    participant AWS as Approved AWS account later
    Dev->>Struct: ./scripts/validate-terraform-policy.sh
    Struct->>TF: fmt check init backend=false validate test
    Struct->>Con: Conftest positive and negative plus TFLint
    Con-->>Dev: 1242 policy tests pass negative violations caught tflint clean
    Note over Dev,AWS: No terraform plan apply destroy executed by this reference
    Dev->>TF: future approved backend init and plan save
    TF-->>Dev: plan diff reviewed before any apply
    Dev->>AWS: apply only after separate explicit approval
```

## Structure tree (reference 49 status-marked)

```text
05_INFRASTRUCTURE/terraform/
├── README.md                                      UPDATED (policy/module docs/commands)
├── .gitignore
├── .tflint.hcl                                    NEW
├── bootstrap/                                     (45) versions/providers/variables/locals/main/outputs/README/tfvars.example/lockfile/tests
├── policies/
│   ├── README.md                                  NEW
│   ├── ecommerce.rego                             NEW (18 Rego v1 deny rules)
│   └── testdata/
│       ├── insecure.tf.fixture                    NEW (negative policy fixture)
│       └── backend_insecure.tf.fixture            NEW (negative backend fixture)
├── modules/
│   ├── network/{main.tf, variables.tf, outputs.tf, versions.tf NEW, README.md NEW}
│   ├── security-groups/{... versions.tf NEW, README.md NEW}
│   ├── kms/{... versions.tf NEW, README.md NEW}
│   ├── ecr/{... versions.tf NEW, README.md NEW}
│   ├── iam/{main.tf UPDATED, variables.tf, outputs.tf, versions.tf NEW, README.md NEW}
│   ├── rds-postgres/{... versions.tf NEW, README.md NEW}
│   ├── dynamodb/{... versions.tf NEW, README.md NEW}
│   ├── s3/{... versions.tf NEW, README.md NEW}
│   ├── logs/{... versions.tf NEW, README.md NEW}
│   ├── secrets/{... versions.tf NEW, README.md NEW}
│   ├── ingress/{variables.tf UPDATED, main.tf, outputs.tf, versions.tf NEW, README.md NEW}
│   ├── ecs-runtime/{... versions.tf NEW, README.md NEW}
│   ├── edge/{variables.tf UPDATED, main.tf, outputs.tf, versions.tf NEW, README.md NEW}
│   └── observability/{... versions.tf NEW, README.md NEW}
├── environments/aws-dev/{main.tf UPDATED, locals.tf UPDATED, rest (45/46), lockfile, tests}
└── scripts/
    ├── validate-terraform.sh                      (45/46)
    ├── validate-terraform-policy.sh               NEW
    ├── verify_terraform_structure.py              NEW
    ├── verify_runtime_contracts.py                (45/46)
    └── bootstrap-service-databases.sql            (45/46)
```

## Complete file-purpose table (reference 49 changed/new files)

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `05_INFRASTRUCTURE/terraform/modules/network/versions.tf` | NEW | network module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/network/README.md` | NEW | network module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/security-groups/versions.tf` | NEW | security-groups module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/security-groups/README.md` | NEW | security-groups module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/kms/versions.tf` | NEW | kms module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/kms/README.md` | NEW | kms module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/ecr/versions.tf` | NEW | ecr module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/ecr/README.md` | NEW | ecr module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/iam/versions.tf` | NEW | iam module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/iam/README.md` | NEW | iam module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/rds-postgres/versions.tf` | NEW | rds-postgres module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/rds-postgres/README.md` | NEW | rds-postgres module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/dynamodb/versions.tf` | NEW | dynamodb module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/dynamodb/README.md` | NEW | dynamodb module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/s3/versions.tf` | NEW | s3 module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/s3/README.md` | NEW | s3 module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/logs/versions.tf` | NEW | logs module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/logs/README.md` | NEW | logs module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/secrets/versions.tf` | NEW | secrets module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/secrets/README.md` | NEW | secrets module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/ingress/versions.tf` | NEW | ingress module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/ingress/README.md` | NEW | ingress module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/versions.tf` | NEW | ecs-runtime module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/README.md` | NEW | ecs-runtime module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/edge/versions.tf` | NEW | edge module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/edge/README.md` | NEW | edge module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/observability/versions.tf` | NEW | observability module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing. |
| `05_INFRASTRUCTURE/terraform/modules/observability/README.md` | NEW | observability module README: purpose, requirements, inputs, outputs, security/cost notes and usage. |
| `05_INFRASTRUCTURE/terraform/modules/network/main.tf` | UPDATED | Replaced inline ingress in vpc_endpoints SG with explicit aws_vpc_security_group_ingress_rule.vpc_endpoints_https (policy suite prohibits inline SG blocks). |
| `05_INFRASTRUCTURE/terraform/modules/edge/variables.tf` | UPDATED | Removed unused aws_account_id and aws_region variables flagged by TFLint. |
| `05_INFRASTRUCTURE/terraform/modules/ingress/variables.tf` | UPDATED | Removed unused aws_region variable flagged by TFLint. |
| `05_INFRASTRUCTURE/terraform/modules/iam/main.tf` | UPDATED | Removed unused local.s3_services flagged by TFLint. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf` | UPDATED | Removed unused edge/ingress module args; keeps 14-module order, tags and runtime_required_inputs check. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf` | UPDATED | purpose tag now uses var.project ("${var.project}-aws-dev-lab") eliminating unused project variable warning. |
| `05_INFRASTRUCTURE/terraform/.tflint.hcl` | NEW | TFLint config: compact format, local module calls, no external plugins (AWS plugin template commented for pinned CI use). |
| `05_INFRASTRUCTURE/terraform/policies/ecommerce.rego` | NEW | OPA/Conftest Rego v1 policy suite: RDS private/encrypted/managed password, S3 public block/ACL/KMS, KMS rotation, DynamoDB on-demand/PITR/encryption, SG world-open admin/DB ports and inline SG denial, API route JWT except /health, WAF 429 response, CloudFront HTTPS-only, S3 backend encrypt+lockfile. |
| `05_INFRASTRUCTURE/terraform/policies/README.md` | NEW | Policy suite explanation, pinned Conftest command, TFLint/AWS plugin note and structure validator coverage. |
| `05_INFRASTRUCTURE/terraform/policies/testdata/insecure.tf.fixture` | NEW | Negative policy fixture (insecure RDS/S3/KMS/SG/API/WAF/CloudFront) proving policy failures are detected; never deploy. |
| `05_INFRASTRUCTURE/terraform/policies/testdata/backend_insecure.tf.fixture` | NEW | Negative backend fixture (S3 encrypt=false/use_lockfile=false) proving backend policy failures are detected; never deploy. |
| `05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py` | NEW | Offline structure validator: required files, 14 module contracts/READMEs, versions, lockfile pin 6.75.0/hashes, backend hardening, bootstrap state safeguards, 7 common tags, validation blocks, module order, 9+3 tests, no state/plan/tfvars/secrets, policy script pinned images. |
| `05_INFRASTRUCTURE/terraform/scripts/validate-terraform-policy.sh` | NEW | Full offline gate: structure validator + fmt + Conftest positive/negative fixtures + TFLint + existing validate-terraform.sh; no cloud plan/apply. |
| `05_INFRASTRUCTURE/terraform/README.md` | UPDATED | Documents reference 49 layout (policies/.tflint/scripts) and policy validation command. |
| `04_APPLICATION/ecommerce-platform/docs/49-TERRAFORM_SCRIPT_STRUCTURE_MODULES_BACKEND_POLICY_TESTS_FULL_REFERENCE.md` | NEW | This full reference doc with story analogy, structure/policy/scanner guide, plan/drift/upgrade/destroy procedures, 6 Mermaid diagrams, full file contents, validation evidence and turn record. |
| `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | UPDATED | Row 49 status, queue/log/pointer 50 and turn record. |

## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact location/content |
|---|---|---|
| `modules/<14>/versions.tf` | NEW | Each file: Terraform `required_version = ">= 1.10.0"` + `required_providers.aws` source `hashicorp/aws`, version `~> 6.0` (14 files). |
| `modules/<14>/README.md` | NEW | Each README: `## Purpose`, `## Requirements`, `## Inputs (summary)`, `## Outputs (summary)`, `## Security and cost notes`, `## Usage`; no secrets/real values. |
| `modules/network/main.tf` | UPDATED | `aws_security_group.vpc_endpoints` no longer uses inline `ingress`/`egress`; new `aws_vpc_security_group_ingress_rule.vpc_endpoints_https` (443 from `var.vpc_cidr`). |
| `modules/edge/variables.tf` | UPDATED | Removed unused `aws_account_id`/`aws_region` variables; env `module "edge"` args removed accordingly. |
| `modules/ingress/variables.tf` | UPDATED | Removed unused `aws_region` variable; env `module "ingress"` arg removed accordingly. |
| `modules/iam/main.tf` | UPDATED | Removed unused `s3_services` local. |
| `environments/aws-dev/main.tf` | UPDATED | Removed unused module inputs in ingress/edge calls; 14-module order/tags/check unchanged. |
| `environments/aws-dev/locals.tf` | UPDATED | `purpose = "${var.project}-aws-dev-lab"` (default value unchanged, uses project variable). |
| `.tflint.hcl` | NEW | `config { format="compact"; call_module_type="local"; force=false }`; optional AWS plugin template commented/pinned. |
| `policies/ecommerce.rego` | NEW | 18 Rego v1 deny rules (lines 1–256) covering RDS/S3/KMS/DynamoDB/SG/API/WAF/CloudFront/backend. |
| `policies/testdata/*.tf.fixture` | NEW | Negative fixtures with deliberate violations (never deploy; excluded from production scan/TFLint because extension `.fixture`). |
| `scripts/verify_terraform_structure.py` | NEW | Structure/static validator (files, 14 modules/READMEs/versions, lockfiles/pins/hashes, backend/bootstrap hardening, tags/validations/order/tests/no state/plan/tfvars/secrets/policy pin). |
| `scripts/validate-terraform-policy.sh` | NEW | Runs structure validator → fmt → Conftest positive → negative fixture → TFLint → existing validate-terraform.sh; pins images by digest; never plan/apply. |
| `05_INFRASTRUCTURE/terraform/README.md` | UPDATED | Adds policies/.tflint/scripts layout and policy validation command. |

### Dependencies and configurations

- Terraform CLI `v1.17.2`; provider lockfiles pin `hashicorp/aws 6.75.0` with hashes; existing `bootstrap/.terraform.lock.hcl` and `environments/aws-dev/.terraform.lock.hcl` unchanged.
- New pinned policy/scanner images (local Docker only, not Terraform providers): Conftest `openpolicyagent/conftest@sha256:0e77cdf7c1fcde035f3c579e4aaa6664ee2a8be5777eaa9af9f520cdd02280c0`; TFLint `ghcr.io/terraform-linters/tflint@sha256:65b9944a9274c4989492c1d79998c2801664bf8a55fddb4bd3a9e6d73a006ddc`.
- No Java/Gradle/service/observability changes in reference 49. Cleanup changes (network SG, unused vars/locals/project tag use) preserve 9/9 env + 3/3 bootstrap mock tests and runtime contracts.
- Common tags remain `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`; backend remains S3 `encrypt=true`, `use_lockfile=true`, key `env/aws-dev/terraform.tfstate`.

## Complete file contents (copy-paste full current files for reference 49)

### File 1: `05_INFRASTRUCTURE/terraform/modules/network/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/network/versions.tf`

Status: `NEW` — network module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 2: `05_INFRASTRUCTURE/terraform/modules/network/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/network/README.md`

Status: `NEW` — network module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# network Terraform module (reference 49 documentation)

## Purpose
Private-by-default VPC with two public and two private subnets, IGW, optional NAT/EIP, private route tables, S3/DynamoDB gateway endpoints, optional interface endpoints and VPC flow logs.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, aws_region, vpc_cidr, availability_zones, public/private subnet CIDRs, enable_nat_gateway (default false), single_nat_gateway, enable_interface_endpoints (default false), interface_endpoint_services, enable_flow_logs, flow_logs_retention_days, flow_logs_kms_key_arn, tags.

## Outputs (summary)
vpc_id, vpc_cidr, public/private subnet IDs, route table IDs, IGW/NAT/EIP IDs, S3/DynamoDB/interface endpoint IDs, vpc endpoint SG ID, flow log group name/ARN, NAT/interface counts, public/private map_public_ip_on_launch flags.

## Security and cost notes
Both public and private subnets set map_public_ip_on_launch=false; private subnets route to NAT only when explicitly enabled; S3/DynamoDB gateway endpoints are always created; flow logs default ON with KMS; interface endpoint SG allows 443 only from VPC CIDR and egress none.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/network"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 3: `05_INFRASTRUCTURE/terraform/modules/security-groups/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/security-groups/versions.tf`

Status: `NEW` — security-groups module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 4: `05_INFRASTRUCTURE/terraform/modules/security-groups/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/security-groups/README.md`

Status: `NEW` — security-groups module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# security-groups Terraform module (reference 49 documentation)

## Purpose
Security groups and explicit rule resources for public ALB, private internal ALB, ECS service tasks and RDS PostgreSQL without cyclic SG references.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, vpc_id, vpc_cidr, alb_https_ingress_cidrs, alb_http_redirect_enabled, service_port, tags.

## Outputs (summary)
alb_security_group_id, internal_alb_security_group_id, ecs_service_security_group_id, rds_security_group_id, alb_https_ingress_cidrs, alb_http_redirect_enabled, service_port.

## Security and cost notes
ALB 443/80 only from approved edge CIDRs; internal ALB HTTP 80 only from VPC CIDR; ECS 8080 only from ALB SGs; ECS egress 5432 to RDS SG and 443; RDS 5432 only from ECS SG, no public CIDR/egress.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/security-groups"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 5: `05_INFRASTRUCTURE/terraform/modules/kms/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/kms/versions.tf`

Status: `NEW` — kms module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 6: `05_INFRASTRUCTURE/terraform/modules/kms/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/kms/README.md`

Status: `NEW` — kms module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# kms Terraform module (reference 49 documentation)

## Purpose
Platform KMS key and alias with rotation enabled and key policy for account root plus CloudWatch Logs, S3 and DynamoDB service use.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, aws_region, description, deletion_window_in_days, additional_admin_principals, tags.

## Outputs (summary)
key_arn, key_id, alias_name.

## Security and cost notes
Rotation enabled; deletion window default configurable; CloudWatch Logs use constrained by encryption context ARN pattern; additional admins explicit only.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/kms"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 7: `05_INFRASTRUCTURE/terraform/modules/ecr/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecr/versions.tf`

Status: `NEW` — ecr module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 8: `05_INFRASTRUCTURE/terraform/modules/ecr/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecr/README.md`

Status: `NEW` — ecr module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# ecr Terraform module (reference 49 documentation)

## Purpose
One immutable, scan-on-push, KMS-encrypted ECR repository per business service with lifecycle retention.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, service_names (8 defaults), image_tag_mutability (default IMMUTABLE), scan_on_push (true), kms_key_arn, max_image_count (10), tags.

## Outputs (summary)
repository_names map, repository_arns map, repository_urls map, repository_count.

## Security and cost notes
IMMUTABLE tags, scan on push, KMS encryption when key ARN supplied, force_delete=false, lifecycle keeps last N images.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/ecr"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 9: `05_INFRASTRUCTURE/terraform/modules/iam/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/iam/versions.tf`

Status: `NEW` — iam module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 10: `05_INFRASTRUCTURE/terraform/modules/iam/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/iam/README.md`

Status: `NEW` — iam module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# iam Terraform module (reference 49 documentation)

## Purpose
ECS task execution role plus 8 least-privilege per-service task roles with inline JSON policies (mock-provider testable, no data sources).

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, service_names, ecr_repository_arns, log_group_arns, kms_key_arn, dynamodb_table_arn, db_secret_arn, invoice_bucket_arn, audit_bucket_arn, payment_webhook_secret_arn, notification_receipt_secret_arn, tags.

## Outputs (summary)
execution_role_arn, execution_role_name, task_role_arns map, task_role_names map.

## Security and cost notes
Execution role can ECR auth/pull, write service logs and inject runtime secrets only for listed secret ARNs; task roles only service-specific DynamoDB/S3/secrets/KMS actions; no iam:* or wildcard Action in task policies.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/iam"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 11: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/versions.tf`

Status: `NEW` — rds-postgres module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 12: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/rds-postgres/README.md`

Status: `NEW` — rds-postgres module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# rds-postgres Terraform module (reference 49 documentation)

## Purpose
Private RDS PostgreSQL instance in a DB subnet group with KMS encryption, RDS-managed master password and configurable lab teardown/Multi-AZ/backup settings.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, subnet_ids, security_group_ids, kms_key_arn, instance_class, allocated_storage, engine_version, db_name, username, multi_az, backup_retention_period, deletion_protection, skip_final_snapshot, tags.

## Outputs (summary)
db_instance_id, db_instance_arn, db_endpoint, db_port, db_name, master_user_secret_arn, publicly_accessible, storage_encrypted, deletion_protection, skip_final_snapshot, backup_retention_period, multi_az.

## Security and cost notes
publicly_accessible=false, storage_encrypted=true, KMS key required, manage_master_user_password=true so no DB password is stored in variables/state; disposable lab defaults skip_final_snapshot=true/deletion_protection=false.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/rds-postgres"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 13: `05_INFRASTRUCTURE/terraform/modules/dynamodb/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/dynamodb/versions.tf`

Status: `NEW` — dynamodb module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 14: `05_INFRASTRUCTURE/terraform/modules/dynamodb/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/dynamodb/README.md`

Status: `NEW` — dynamodb module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# dynamodb Terraform module (reference 49 documentation)

## Purpose
Catalog single-table DynamoDB table with PK/SK, GSI1 (GSI1PK/GSI1SK, ALL projection), on-demand billing, KMS encryption, PITR, stream NEW_AND_OLD_IMAGES and optional deletion protection.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, table_suffix, kms_key_arn, point_in_time_recovery_enabled, deletion_protection_enabled, stream_enabled, tags.

## Outputs (summary)
table_name, table_arn, table_id, stream_enabled, stream_arn.

## Security and cost notes
PAY_PER_REQUEST, SSE-KMS, PITR default true, stream default NEW_AND_OLD_IMAGES, deletion protection variable false for disposable lab default.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/dynamodb"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 15: `05_INFRASTRUCTURE/terraform/modules/s3/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/s3/versions.tf`

Status: `NEW` — s3 module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 16: `05_INFRASTRUCTURE/terraform/modules/s3/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/s3/README.md`

Status: `NEW` — s3 module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# s3 Terraform module (reference 49 documentation)

## Purpose
Per-account invoice-documents, audit-archive and flink-checkpoints buckets with SSE-KMS, versioning, public-access block, ownership enforced, lifecycle expiry and TLS-only policy.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, kms_key_arn, buckets map(object versioning/force_destroy/lifecycle_days), tags.

## Outputs (summary)
bucket_names map, bucket_arns map, bucket_ids map, versioning_enabled map, public_access_blocked map.

## Security and cost notes
Block all public access/ACLs/policy, BucketOwnerEnforced, SSE-KMS with bucket key, DenyInsecureTransport policy, lifecycle expiry and multipart abort; force_destroy=true only for disposable lab buckets.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/s3"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 17: `05_INFRASTRUCTURE/terraform/modules/logs/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/logs/versions.tf`

Status: `NEW` — logs module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 18: `05_INFRASTRUCTURE/terraform/modules/logs/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/logs/README.md`

Status: `NEW` — logs module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# logs Terraform module (reference 49 documentation)

## Purpose
One KMS-encrypted CloudWatch log group per service under /aws/ecs/<name_prefix>/<service> with retention.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, log_group_names, retention_days, kms_key_arn, tags.

## Outputs (summary)
log_group_names map, log_group_arns map, log_group_count.

## Security and cost notes
KMS encryption when key ARN provided; retention explicit; service tags applied; log group names match ECS awslogs config.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/logs"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 19: `05_INFRASTRUCTURE/terraform/modules/secrets/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/secrets/versions.tf`

Status: `NEW` — secrets module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 20: `05_INFRASTRUCTURE/terraform/modules/secrets/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/secrets/README.md`

Status: `NEW` — secrets module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# secrets Terraform module (reference 49 documentation)

## Purpose
Placeholder Secrets Manager secret containers only (no values in Terraform state) for payment-webhook-secret and notification-receipt-secret.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, secret_names, kms_key_arn, recovery_window_in_days, tags.

## Outputs (summary)
secret_arns map, secret_names map, secret_count.

## Security and cost notes
Only secret containers are managed; no aws_secretsmanager_secret_version or secret values in code/state/tfvars; values populated outside Terraform after approval.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/secrets"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 21: `05_INFRASTRUCTURE/terraform/modules/ingress/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ingress/versions.tf`

Status: `NEW` — ingress module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 22: `05_INFRASTRUCTURE/terraform/modules/ingress/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ingress/README.md`

Status: `NEW` — ingress module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# ingress Terraform module (reference 49 documentation)

## Purpose
Eight target groups with /health/live checks, private internal ALB, optional public ALB TLS13 minimal profile, routing by real controller prefixes and encrypted ALB access logs.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, aws_region, vpc_id, public/private subnet IDs, alb/internal ALB SG IDs, kms_key_arn, service_names, service_port, health_check_path, service_path_prefixes, enable_internal_alb=false, enable_public_alb=false, public_certificate_arn, public_tls_policy, enable_alb_access_logs=true, enable_deletion_protection=false, access_logs_retention_days, tags.

## Outputs (summary)
target_group_arns/suffixes, target_group_count, internal/public ALB ARN/suffix/DNS/listener/scheme/TLS policy, alb_access_logs_bucket/enabled, load_balancer_attachments_enabled, service_path_prefixes, listener rule counts.

## Security and cost notes
Internal ALB uses private subnets and scheme internal; public ALB requires approved ACM cert + TLS13 policy + HTTP->HTTPS redirect + drop invalid headers; access log bucket public access blocked, SSE-KMS, TLS-only; path rules match service controller prefixes (/v1/products*.../v1/analytics*) without path rewrite.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/ingress"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 23: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/versions.tf`

Status: `NEW` — ecs-runtime module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 24: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/README.md`

Status: `NEW` — ecs-runtime module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# ecs-runtime Terraform module (reference 49 documentation)

## Purpose
ECS Fargate cluster, Cloud Map services, task definitions with logs/secrets/internal URLs, private ECS services with circuit breaker, CPU target tracking and ALB request step scaling.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_region, vpc_id, private_subnet_ids, ecs_service_security_group_id, service_names, service_port, repository_urls, default_image_tag, image_tags, image_overrides, execution_role_arn, task_role_arns, log_group_names, target_group_arns/suffixes, attach_load_balancer, alb_arn_suffix, service_discovery_namespace, container_insights, enable_execute_command, desired counts, task CPU/memory, autoscaling min/max/targets, kafka_bootstrap_servers, oauth_issuer_uri, RDS/DynamoDB/S3/secret ARNs, OTel/Vault/Consul references, extra env/secrets maps, tags.

## Outputs (summary)
cluster/namespace/service/task definition/service discovery ARNs/names, service count, desired counts, assign_public_ip=false, circuit breaker rollback=true, autoscaling/policy/alarm counts, service_internal_urls, keycloak_token_uri.

## Security and cost notes
ECS tasks in private subnets with assign_public_ip=false; image tags/overrides explicit; secrets injected via ECS secrets; internal service URLs use Cloud Map ecom.internal; circuit breaker rollback enabled; no static credentials; precondition requires Kafka/OAuth inputs.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/ecs-runtime"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 25: `05_INFRASTRUCTURE/terraform/modules/edge/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/edge/versions.tf`

Status: `NEW` — edge module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 26: `05_INFRASTRUCTURE/terraform/modules/edge/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/edge/README.md`

Status: `NEW` — edge module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# edge Terraform module (reference 49 documentation)

## Purpose
Optional full edge: HTTP API + VPC link v2 to internal ALB, Keycloak JWT authorizer, stage throttles/logs, WAF global and critical-route 429 rules, optional CloudFront CachingDisabled front door.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, aws_region, vpc_id, vpc_cidr, private_subnet_ids, kms_key_arn, internal_alb_listener_arn, enable_edge=false, enable_cloudfront=true, keycloak_issuer_uri, keycloak_audience, edge_required_scopes, API throttle rate/burst, WAF global/critical rate limits and window, critical_route_prefix (/v1/payments), enable_managed_common_rules, access_log_retention_days, tags.

## Outputs (summary)
edge_enabled, API id/endpoint/invoke URL, stage ARN, VPC link id, JWT authorizer id/type, route key/authorization type, health route auth, throttle limits, WAF ACL ARN/rate/response code/custom body key, critical route prefix/limit, CloudFront enabled/distribution id/domain.

## Security and cost notes
API route ANY /v1/{proxy+} requires JWT; /health NONE; VPC link private subnets; WAF rate rules return HTTP 429 JSON rate_limited for global and critical payment path; CloudFront HTTPS-only origin/viewers with CachingDisabled; no public ALB required.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/edge"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 27: `05_INFRASTRUCTURE/terraform/modules/observability/versions.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/observability/versions.tf`

Status: `NEW` — observability module Terraform >=1.10/AWS ~>6.0 version contract; keeps module self-describing.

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

### File 28: `05_INFRASTRUCTURE/terraform/modules/observability/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/observability/README.md`

Status: `NEW` — observability module README: purpose, requirements, inputs, outputs, security/cost notes and usage.

````text
# observability Terraform module (reference 49 documentation)

## Purpose
CloudWatch observability module: SNS alarms topic, optional email subscription, per-service ERROR log metric filters, 43/27 alarms and runtime dashboard for ECS/ALB/RDS/DynamoDB/logs.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_region, kms_key_arn, service_names, log_group_names, ecs_cluster_name, alb_arn_suffix, enable_alb_alarms, target_group_arn_suffixes, rds_instance_id, dynamodb_table_name, alarm_email, enable_alarms/dashboard/log filters, thresholds, tags.

## Outputs (summary)
sns_topic_arn, alarm_count, alarm_breakdown, alarm_names, log_metric_filter_count, dashboard_name, dashboard_arn, otel_trace_env_hint.

## Security and cost notes
SNS topic KMS-encrypted; email subscription only when alarm_email supplied; alarms use service/ALB/RDS/DynamoDB dimensions; no secrets/PII in alarm names/annotations; X-Ray/ELK requires separate approved collector/backend.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/observability"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
````

### File 29: `05_INFRASTRUCTURE/terraform/modules/network/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/network/main.tf`

Status: `UPDATED` — Replaced inline ingress in vpc_endpoints SG with explicit aws_vpc_security_group_ingress_rule.vpc_endpoints_https (policy suite prohibits inline SG blocks).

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
  tags        = merge(var.tags, { Name = "${var.name_prefix}-vpc-endpoints" })
}

resource "aws_vpc_security_group_ingress_rule" "vpc_endpoints_https" {
  security_group_id = aws_security_group.vpc_endpoints.id
  description       = "HTTPS from VPC CIDR"
  cidr_ipv4         = var.vpc_cidr
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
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

### File 30: `05_INFRASTRUCTURE/terraform/modules/edge/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/edge/variables.tf`

Status: `UPDATED` — Removed unused aws_account_id and aws_region variables flagged by TFLint.

````text
variable "name_prefix" { type = string }
variable "vpc_id" { type = string }
variable "vpc_cidr" { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "kms_key_arn" { type = string }
variable "internal_alb_listener_arn" { type = string }
variable "enable_edge" {
  type    = bool
  default = false
}
variable "enable_cloudfront" {
  type    = bool
  default = true
}
variable "keycloak_issuer_uri" {
  type    = string
  default = ""
}
variable "keycloak_audience" {
  type    = string
  default = "ecommerce-api"
}
variable "edge_required_scopes" {
  type    = list(string)
  default = []
}
variable "api_throttle_rate_limit" {
  type    = number
  default = 50
}
variable "api_throttle_burst_limit" {
  type    = number
  default = 100
}
variable "waf_rate_limit" {
  type    = number
  default = 2000
}
variable "waf_evaluation_window_sec" {
  type    = number
  default = 300
}
variable "critical_route_prefix" {
  type    = string
  default = "/v1/payments"
}
variable "critical_waf_rate_limit" {
  type    = number
  default = 200
}
variable "enable_managed_common_rules" {
  type    = bool
  default = true
}
variable "access_log_retention_days" {
  type    = number
  default = 30
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 31: `05_INFRASTRUCTURE/terraform/modules/ingress/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ingress/variables.tf`

Status: `UPDATED` — Removed unused aws_region variable flagged by TFLint.

````text
variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "vpc_id" { type = string }
variable "public_subnet_ids" { type = list(string) }
variable "private_subnet_ids" { type = list(string) }
variable "alb_security_group_id" { type = string }
variable "internal_alb_security_group_id" { type = string }
variable "kms_key_arn" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "service_port" {
  type    = number
  default = 8080
}
variable "health_check_path" {
  type    = string
  default = "/health/live"
}
variable "service_path_prefixes" {
  type = map(string)
  default = {
    catalog      = "/v1/products"
    order        = "/v1/orders"
    inventory    = "/v1/inventory"
    payment      = "/v1/payments"
    invoice      = "/v1/invoices"
    audit        = "/v1/audit/records"
    notification = "/v1/notifications"
    analytics    = "/v1/analytics"
  }
}
variable "enable_internal_alb" {
  type    = bool
  default = false
}
variable "enable_public_alb" {
  type    = bool
  default = false
}
variable "public_certificate_arn" {
  type    = string
  default = ""
}
variable "public_tls_policy" {
  type    = string
  default = "ELBSecurityPolicy-TLS13-1-2-2021-06"
}
variable "enable_alb_access_logs" {
  type    = bool
  default = true
}
variable "enable_deletion_protection" {
  type    = bool
  default = false
}
variable "access_logs_retention_days" {
  type    = number
  default = 30
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

### File 32: `05_INFRASTRUCTURE/terraform/modules/iam/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/iam/main.tf`

Status: `UPDATED` — Removed unused local.s3_services flagged by TFLint.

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

### File 33: `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf`

Status: `UPDATED` — Removed unused edge/ingress module args; keeps 14-module order, tags and runtime_required_inputs check.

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

# ---------------------------------------------------------------------------
# Reference 46: runtime / ingress / edge / observability (all opt-in)
# ---------------------------------------------------------------------------
module "ingress" {
  count = var.enable_runtime ? 1 : 0

  source                         = "../../modules/ingress"
  name_prefix                    = local.name_prefix
  aws_account_id                 = var.aws_account_id
  vpc_id                         = module.network.vpc_id
  public_subnet_ids              = module.network.public_subnet_ids
  private_subnet_ids             = module.network.private_subnet_ids
  alb_security_group_id          = module.security_groups.alb_security_group_id
  internal_alb_security_group_id = module.security_groups.internal_alb_security_group_id
  kms_key_arn                    = module.kms.key_arn
  service_names                  = var.service_names
  service_port                   = var.service_port
  enable_internal_alb            = var.enable_internal_alb
  enable_public_alb              = var.enable_public_alb
  public_certificate_arn         = var.public_alb_certificate_arn
  enable_alb_access_logs         = true
  enable_deletion_protection     = false
  tags                           = local.common_tags
}

module "ecs_runtime" {
  count = var.enable_runtime ? 1 : 0

  source                             = "../../modules/ecs-runtime"
  name_prefix                        = local.name_prefix
  aws_region                         = var.aws_region
  vpc_id                             = module.network.vpc_id
  private_subnet_ids                 = module.network.private_subnet_ids
  ecs_service_security_group_id      = module.security_groups.ecs_service_security_group_id
  service_names                      = var.service_names
  service_port                       = var.service_port
  repository_urls                    = module.ecr.repository_urls
  default_image_tag                  = var.runtime_default_image_tag
  image_tags                         = var.runtime_image_tags
  image_overrides                    = var.runtime_image_overrides
  execution_role_arn                 = module.iam.execution_role_arn
  task_role_arns                     = module.iam.task_role_arns
  log_group_names                    = module.logs.log_group_names
  target_group_arns                  = try(one(module.ingress[*].target_group_arns), {})
  target_group_arn_suffixes          = try(one(module.ingress[*].target_group_arn_suffixes), {})
  attach_load_balancer               = local.runtime_attach_load_balancer
  alb_arn_suffix                     = local.runtime_alb_arn_suffix
  default_desired_count              = var.runtime_default_desired_count
  desired_counts                     = var.runtime_desired_counts
  task_cpu                           = var.runtime_task_cpu
  task_memory                        = var.runtime_task_memory
  enable_autoscaling                 = var.runtime_enable_autoscaling
  min_capacity                       = var.runtime_min_capacity
  max_capacity                       = var.runtime_max_capacity
  cpu_target_value                   = var.runtime_cpu_target_value
  alb_request_step_threshold         = var.runtime_alb_request_step_threshold
  kafka_bootstrap_servers            = var.kafka_bootstrap_servers
  oauth_issuer_uri                   = var.oauth_issuer_uri
  rds_endpoint                       = module.rds.db_endpoint
  rds_port                           = module.rds.db_port
  rds_db_name                        = var.rds_db_name
  service_database_names             = var.service_database_names
  rds_master_secret_arn              = module.rds.master_user_secret_arn
  dynamodb_table_name                = module.dynamodb.table_name
  invoice_bucket_name                = module.s3.bucket_names["invoice-documents"]
  audit_bucket_name                  = module.s3.bucket_names["audit-archive"]
  payment_webhook_secret_arn         = module.secrets.secret_arns["payment-webhook-secret"]
  notification_receipt_secret_arn    = module.secrets.secret_arns["notification-receipt-secret"]
  otel_exporter_otlp_traces_endpoint = var.otel_exporter_otlp_traces_endpoint
  vault_addr                         = var.vault_addr
  consul_http_addr                   = var.consul_http_addr
  extra_service_environment          = var.runtime_extra_service_environment
  extra_service_secrets              = var.runtime_extra_service_secrets
  tags                               = local.common_tags
}

module "edge" {
  count = var.enable_runtime && var.enable_edge_full_profile ? 1 : 0

  source                      = "../../modules/edge"
  name_prefix                 = local.name_prefix
  vpc_id                      = module.network.vpc_id
  vpc_cidr                    = module.network.vpc_cidr
  private_subnet_ids          = module.network.private_subnet_ids
  kms_key_arn                 = module.kms.key_arn
  internal_alb_listener_arn   = try(one(module.ingress[*].internal_alb_listener_arn), "")
  enable_edge                 = true
  enable_cloudfront           = var.enable_cloudfront
  keycloak_issuer_uri         = var.keycloak_issuer_uri
  keycloak_audience           = var.keycloak_audience
  edge_required_scopes        = var.edge_required_scopes
  api_throttle_rate_limit     = var.api_throttle_rate_limit
  api_throttle_burst_limit    = var.api_throttle_burst_limit
  waf_rate_limit              = var.waf_rate_limit
  waf_evaluation_window_sec   = var.waf_evaluation_window_sec
  critical_route_prefix       = var.critical_route_prefix
  critical_waf_rate_limit     = var.critical_waf_rate_limit
  enable_managed_common_rules = var.enable_waf_managed_rules
  tags                        = local.common_tags
}

module "observability" {
  count = var.enable_runtime ? 1 : 0

  source                    = "../../modules/observability"
  name_prefix               = local.name_prefix
  aws_region                = var.aws_region
  kms_key_arn               = module.kms.key_arn
  service_names             = var.service_names
  log_group_names           = module.logs.log_group_names
  ecs_cluster_name          = try(one(module.ecs_runtime[*].cluster_name), "")
  alb_arn_suffix            = local.runtime_alb_arn_suffix
  enable_alb_alarms         = local.runtime_any_alb_enabled
  target_group_arn_suffixes = try(one(module.ingress[*].target_group_arn_suffixes), {})
  rds_instance_id           = module.rds.db_instance_id
  dynamodb_table_name       = module.dynamodb.table_name
  alarm_email               = var.alarm_email
  enable_alarms             = var.enable_observability_alarms
  enable_dashboard          = var.enable_observability_dashboard
  tags                      = local.common_tags
}

check "runtime_required_inputs" {
  assert {
    condition     = !var.enable_runtime || (var.kafka_bootstrap_servers != "" && var.oauth_issuer_uri != "")
    error_message = "enable_runtime=true requires kafka_bootstrap_servers and oauth_issuer_uri (no localhost placeholder in ECS)."
  }
  assert {
    condition     = !var.enable_edge_full_profile || (var.enable_runtime && var.enable_internal_alb && var.keycloak_issuer_uri != "")
    error_message = "enable_edge_full_profile requires enable_runtime=true, enable_internal_alb=true and keycloak_issuer_uri."
  }
}
````

### File 34: `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf`

Status: `UPDATED` — purpose tag now uses var.project ("${var.project}-aws-dev-lab") eliminating unused project variable warning.

````text
locals {
  name_prefix = "tf-${var.environment}"
  common_tags = {
    env         = var.environment
    owner       = var.owner
    purpose     = "${var.project}-aws-dev-lab"
    expiry      = var.expiry
    iac-owner   = "terraform"
    data-class  = var.data_class
    cost-center = var.cost_center
  }
}

locals {
  runtime_any_alb_enabled = var.enable_runtime && (var.enable_internal_alb || var.enable_public_alb)
  runtime_alb_arn_suffix = !local.runtime_any_alb_enabled ? "" : (
    var.enable_internal_alb
    ? try(one(module.ingress[*].internal_alb_arn_suffix), "")
    : try(one(module.ingress[*].public_alb_arn_suffix), "")
  )
  runtime_attach_load_balancer = local.runtime_any_alb_enabled
}
````

### File 35: `05_INFRASTRUCTURE/terraform/.tflint.hcl`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/.tflint.hcl`

Status: `NEW` — TFLint config: compact format, local module calls, no external plugins (AWS plugin template commented for pinned CI use).

````text
config {
  format           = "compact"
  call_module_type = "local"
  force            = false
}

# Reference 49 selected policy split:
# - Conftest/Rego policies in policies/ecommerce.rego enforce security controls.
# - TFLint built-in rules run without external plugins for deterministic offline CI.
# Enable the AWS ruleset plugin only after pinning and caching it in your CI image:
# plugin "aws" {
#   enabled = true
#   version = "0.42.0"
#   source  = "github.com/terraform-linters/tflint-ruleset-aws"
# }
````

### File 36: `05_INFRASTRUCTURE/terraform/policies/ecommerce.rego`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/policies/ecommerce.rego`

Status: `NEW` — OPA/Conftest Rego v1 policy suite: RDS private/encrypted/managed password, S3 public block/ACL/KMS, KMS rotation, DynamoDB on-demand/PITR/encryption, SG world-open admin/DB ports and inline SG denial, API route JWT except /health, WAF 429 response, CloudFront HTTPS-only, S3 backend encrypt+lockfile.

````text
package main

import rego.v1

# Reference 49 OPA/Conftest policy suite for Terraform HCL inputs (Rego v1 syntax).
# Run: conftest test --parser hcl2 --policy policies --all-namespaces <tf files>

deny contains msg if {
  some name, instances in input.resource.aws_db_instance
  some r in instances
  r.publicly_accessible != false
  msg := sprintf("RDS %s must set publicly_accessible = false", [name])
}

deny contains msg if {
  some name, instances in input.resource.aws_db_instance
  some r in instances
  r.storage_encrypted != true
  msg := sprintf("RDS %s must set storage_encrypted = true", [name])
}

deny contains msg if {
  some name, instances in input.resource.aws_db_instance
  some r in instances
  r.manage_master_user_password != true
  msg := sprintf("RDS %s must use manage_master_user_password = true (no password in state)", [name])
}

deny contains msg if {
  some name, blocks in input.resource.aws_s3_bucket_public_access_block
  some b in blocks
  not all_public_access_blocked(b)
  msg := sprintf("S3 public access block %s must set all four block flags true", [name])
}

all_public_access_blocked(b) if {
  b.block_public_acls == true
  b.block_public_policy == true
  b.ignore_public_acls == true
  b.restrict_public_buckets == true
}

deny contains msg if {
  some name, buckets in input.resource.aws_s3_bucket
  some b in buckets
  public_acl(b.acl)
  msg := sprintf("S3 bucket %s must not use a public ACL", [name])
}

public_acl(acl) if {
  acl == "public-read"
}

public_acl(acl) if {
  acl == "public-read-write"
}

public_acl(acl) if {
  acl == "authenticated-read"
}

deny contains msg if {
  some name, blocks in input.resource.aws_s3_bucket_server_side_encryption_configuration
  some b in blocks
  not kms_encrypted(b)
  msg := sprintf("S3 bucket encryption %s must use aws:kms", [name])
}

kms_encrypted(b) if {
  some rule in b.rule
  some d in rule.apply_server_side_encryption_by_default
  contains(d.sse_algorithm, "aws:kms")
}

deny contains msg if {
  some name, keys in input.resource.aws_kms_key
  some k in keys
  k.enable_key_rotation != true
  msg := sprintf("KMS key %s must enable_key_rotation = true", [name])
}

deny contains msg if {
  some name, tables in input.resource.aws_dynamodb_table
  some t in tables
  t.billing_mode != "PAY_PER_REQUEST"
  msg := sprintf("DynamoDB table %s must use PAY_PER_REQUEST for cost-guarded lab", [name])
}

deny contains msg if {
  some name, tables in input.resource.aws_dynamodb_table
  some t in tables
  some p in t.point_in_time_recovery
  not pitr_enabled(p.enabled)
  msg := sprintf("DynamoDB table %s must enable point-in-time recovery", [name])
}

pitr_enabled(value) if {
  value == true
}

pitr_enabled(value) if {
  is_string(value)
  contains(value, "point_in_time_recovery_enabled")
}

deny contains msg if {
  some name, tables in input.resource.aws_dynamodb_table
  some t in tables
  some s in t.server_side_encryption
  s.enabled != true
  msg := sprintf("DynamoDB table %s must enable server-side encryption", [name])
}

deny contains msg if {
  some name, rules in input.resource.aws_vpc_security_group_ingress_rule
  some r in rules
  sensitive_port_open_to_world(r)
  msg := sprintf("Security group ingress rule %s must not expose databases/admin ports to 0.0.0.0/0", [name])
}

sensitive_port_open_to_world(r) if {
  r.cidr_ipv4 == "0.0.0.0/0"
  port_overlaps(r, 5432)
}

sensitive_port_open_to_world(r) if {
  r.cidr_ipv4 == "0.0.0.0/0"
  port_overlaps(r, 3306)
}

sensitive_port_open_to_world(r) if {
  r.cidr_ipv4 == "0.0.0.0/0"
  port_overlaps(r, 22)
}

sensitive_port_open_to_world(r) if {
  r.cidr_ipv4 == "0.0.0.0/0"
  port_overlaps(r, 3389)
}

port_overlaps(r, port) if {
  to_number(r.from_port) <= port
  to_number(r.to_port) >= port
}

deny contains msg if {
  some name, sgs in input.resource.aws_security_group
  some sg in sgs
  count(sg.ingress) > 0
  msg := sprintf("Security group %s must not use inline ingress/egress blocks; use explicit rule resources", [name])
}

deny contains msg if {
  some name, routes in input.resource.aws_apigatewayv2_route
  some r in routes
  r.authorization_type == "NONE"
  r.route_key != "GET /health"
  msg := sprintf("API Gateway route %s must require JWT except GET /health", [name])
}

deny contains msg if {
  some name, acls in input.resource.aws_wafv2_web_acl
  some a in acls
  some rule in a.rule
  some action in rule.action
  some block in action.block
  some response in block.custom_response
  response.response_code != 429
  msg := sprintf("WAF %s block custom_response must return HTTP 429", [name])
}

deny contains msg if {
  some name, dists in input.resource.aws_cloudfront_distribution
  some d in dists
  some behavior in d.default_cache_behavior
  behavior.viewer_protocol_policy == "allow-all"
  msg := sprintf("CloudFront %s must redirect HTTP to HTTPS (no allow-all viewers)", [name])
}

deny contains msg if {
  some name, dists in input.resource.aws_cloudfront_distribution
  some d in dists
  some origin in d.origin
  some cfg in origin.custom_origin_config
  cfg.origin_protocol_policy != "https-only"
  msg := sprintf("CloudFront %s origin must use https-only", [name])
}

deny contains msg if {
  some tf in input.terraform
  some s3 in tf.backend.s3
  s3.encrypt != true
  msg := "S3 Terraform backend must set encrypt = true"
}

deny contains msg if {
  some tf in input.terraform
  some s3 in tf.backend.s3
  s3.use_lockfile != true
  msg := "S3 Terraform backend must set use_lockfile = true"
}
````

### File 37: `05_INFRASTRUCTURE/terraform/policies/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/policies/README.md`

Status: `NEW` — Policy suite explanation, pinned Conftest command, TFLint/AWS plugin note and structure validator coverage.

````text
# Reference 49 Terraform policy suite

- `ecommerce.rego` is an OPA/Conftest policy for Terraform HCL2 inputs. It denies public/encrypted-password
  RDS settings, public S3 buckets/ACL/unencrypted buckets, disabled KMS rotation, DynamoDB non-on-demand
  billing/PITR/encryption regressions, world-open DB/admin SG ingress, inline SG ingress/egress blocks,
  unauthenticated API Gateway routes other than `GET /health`, WAF custom responses not 429, insecure
  CloudFront viewer/origin protocols, and S3 backends without encryption/native lockfile.
- Run from `05_INFRASTRUCTURE/terraform` with pinned Conftest:
  `docker run --rm -v "$PWD:/workspace" -w /workspace openpolicyagent/conftest@sha256:0e77cdf7c1fcde035f3c579e4aaa6664ee2a8be5777eaa9af9f520cdd02280c0 test --parser hcl2 --policy policies --all-namespaces --ignore .terraform .`
- `.tflint.hcl` runs built-in TFLint rules without external plugins for deterministic offline validation;
  AWS plugin can be pinned/cached later by CI (commented template).
- The Python `scripts/verify_terraform_structure.py` covers structural/static properties Conftest HCL
  parsing cannot express (lockfile hashes, README/versions presence, common tags, secret patterns,
  validation blocks, no state/plan/tfvars committed).
````

### File 38: `05_INFRASTRUCTURE/terraform/policies/testdata/insecure.tf.fixture`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/policies/testdata/insecure.tf.fixture`

Status: `NEW` — Negative policy fixture (insecure RDS/S3/KMS/SG/API/WAF/CloudFront) proving policy failures are detected; never deploy.

````text
# Negative test fixture for reference 49 policy suite. NEVER deploy this file.
resource "aws_db_instance" "bad" {
  identifier                  = "bad-public-rds"
  publicly_accessible         = true
  storage_encrypted           = false
  manage_master_user_password = false
}

resource "aws_s3_bucket_public_access_block" "bad" {
  bucket                  = "bad-bucket"
  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

resource "aws_kms_key" "bad" {
  enable_key_rotation = false
}

resource "aws_vpc_security_group_ingress_rule" "bad" {
  security_group_id = "sg-bad"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 5432
  to_port           = 5432
  ip_protocol       = "tcp"
}

resource "aws_security_group" "bad" {
  name = "bad-inline-sg"
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_apigatewayv2_route" "bad" {
  api_id             = "api-bad"
  route_key          = "GET /v1/admin"
  authorization_type = "NONE"
}

resource "aws_wafv2_web_acl" "bad" {
  name  = "bad-waf"
  scope = "REGIONAL"
  rule {
    name     = "bad-rate"
    priority = 1
    action {
      block {
        custom_response {
          response_code = 403
        }
      }
    }
  }
}

resource "aws_cloudfront_distribution" "bad" {
  enabled = true
  default_cache_behavior {
    viewer_protocol_policy = "allow-all"
  }
  origin {
    custom_origin_config {
      origin_protocol_policy = "http-only"
    }
  }
}
````

### File 39: `05_INFRASTRUCTURE/terraform/policies/testdata/backend_insecure.tf.fixture`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/policies/testdata/backend_insecure.tf.fixture`

Status: `NEW` — Negative backend fixture (S3 encrypt=false/use_lockfile=false) proving backend policy failures are detected; never deploy.

````text
# Negative test fixture for reference 49 policy suite. NEVER deploy this file.
terraform {
  backend "s3" {
    bucket       = "bad-state"
    key          = "bad.tfstate"
    region       = "us-east-1"
    encrypt      = false
    use_lockfile = false
  }
}
````

### File 40: `05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py`

Status: `NEW` — Offline structure validator: required files, 14 module contracts/READMEs, versions, lockfile pin 6.75.0/hashes, backend hardening, bootstrap state safeguards, 7 common tags, validation blocks, module order, 9+3 tests, no state/plan/tfvars/secrets, policy script pinned images.

````text
#!/usr/bin/env python3
"""Reference 49 offline Terraform structure/engineering validator.

Checks module/root structure, versions, READMEs, pinned lockfiles, backend hardening,
common tags, input validation, dependency order, tests, and secret/state hygiene.
Never calls AWS and never runs terraform plan/apply."""
from pathlib import Path
import re
import sys

TF = Path(__file__).resolve().parents[1]
MODULES = [
    "network", "security-groups", "kms", "ecr", "iam", "rds-postgres", "dynamodb",
    "s3", "logs", "secrets", "ingress", "ecs-runtime", "edge", "observability",
]
MODULE_ORDER = [
    "kms", "network", "security_groups", "ecr", "dynamodb", "rds", "s3", "logs",
    "secrets", "iam", "ingress", "ecs_runtime", "edge", "observability",
]
COMMON_TAGS = ["env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"]


def text(rel: str) -> str:
    return (TF / rel).read_text()


def main() -> None:
    required = [
        "README.md", ".gitignore", ".tflint.hcl", "policies/README.md", "policies/ecommerce.rego",
        "policies/testdata/insecure.tf.fixture", "policies/testdata/backend_insecure.tf.fixture",
        "bootstrap/versions.tf", "bootstrap/providers.tf", "bootstrap/variables.tf", "bootstrap/locals.tf",
        "bootstrap/main.tf", "bootstrap/outputs.tf", "bootstrap/terraform.tfvars.example", "bootstrap/README.md",
        "bootstrap/.terraform.lock.hcl", "bootstrap/tests/bootstrap_plan.tftest.hcl",
        "environments/aws-dev/versions.tf", "environments/aws-dev/providers.tf",
        "environments/aws-dev/backend.tf", "environments/aws-dev/variables.tf",
        "environments/aws-dev/locals.tf", "environments/aws-dev/main.tf",
        "environments/aws-dev/outputs.tf", "environments/aws-dev/terraform.tfvars.example",
        "environments/aws-dev/backend.hcl.example", "environments/aws-dev/README.md",
        "environments/aws-dev/.terraform.lock.hcl", "environments/aws-dev/tests/plan.tftest.hcl",
        "scripts/validate-terraform.sh", "scripts/validate-terraform-policy.sh",
        "scripts/verify_runtime_contracts.py", "scripts/verify_terraform_structure.py",
        "scripts/bootstrap-service-databases.sql",
    ]
    missing = [rel for rel in required if not (TF / rel).is_file()]
    assert not missing, f"missing required Terraform files: {missing}"

    # Module contract: main/variables/outputs/versions/README each.
    for module in MODULES:
        for fname in ["main.tf", "variables.tf", "outputs.tf", "versions.tf", "README.md"]:
            p = TF / "modules" / module / fname
            assert p.is_file(), f"missing module contract file {p}"
        versions = (TF / "modules" / module / "versions.tf").read_text()
        assert 'required_version = ">= 1.10.0"' in versions, f"{module} versions.tf required_version"
        assert 'source  = "hashicorp/aws"' in versions and 'version = "~> 6.0"' in versions, f"{module} versions.tf aws constraint"
        readme = (TF / "modules" / module / "README.md").read_text()
        for heading in ["## Purpose", "## Requirements", "## Inputs", "## Outputs", "## Security and cost notes", "## Usage"]:
            assert heading in readme, f"{module} README missing {heading}"
        assert len(readme.splitlines()) >= 15, f"{module} README too thin"

    # Root versions/provider/backend/locals/validation/tags.
    for root in ["bootstrap/versions.tf", "environments/aws-dev/versions.tf"]:
        v = text(root)
        assert 'required_version = ">= 1.10.0"' in v and 'source  = "hashicorp/aws"' in v and 'version = "~> 6.0"' in v, root
    assert 'allowed_account_ids = [var.aws_account_id]' in text("environments/aws-dev/providers.tf")
    assert "default_tags" in text("environments/aws-dev/providers.tf") and "local.common_tags" in text("environments/aws-dev/providers.tf")
    backend = text("environments/aws-dev/backend.tf")
    assert 'backend "s3"' in backend and "encrypt      = true" in backend and "use_lockfile = true" in backend
    assert 'key          = "env/aws-dev/terraform.tfstate"' in backend
    for tfvars in ["environments/aws-dev/variables.tf", "bootstrap/variables.tf"]:
        vt = text(tfvars)
        assert re.search(r'variable "aws_account_id"[\s\S]*?can\(regex\("\^\[0-9\]\{12\}\$"', vt), f"{tfvars} account validation"
    env_vars = text("environments/aws-dev/variables.tf")
    assert re.search(r'variable "expiry"[\s\S]*?can\(regex\("\^\[0-9\]\{4\}-\[0-9\]\{2\}-\[0-9\]\{2\}\$"', env_vars), "env expiry validation must require YYYY-MM-DD"
    boot_vars = text("bootstrap/variables.tf")
    assert re.search(r'variable "expiry"[\s\S]*?persistent\|\[0-9\]\{4\}-\[0-9\]\{2\}-\[0-9\]\{2\}', boot_vars), "bootstrap expiry validation must allow persistent or YYYY-MM-DD"
    locals_text = text("environments/aws-dev/locals.tf")
    for key in COMMON_TAGS:
        assert re.search(rf'^\s*{re.escape(key)}\s*=', locals_text, re.M), f"common tag {key} missing"
    assert '"${var.project}-aws-dev-lab"' in locals_text, "project variable should be used in purpose tag"

    # Lockfiles pin hashicorp/aws 6.75.0 with hashes.
    for lock in ["bootstrap/.terraform.lock.hcl", "environments/aws-dev/.terraform.lock.hcl"]:
        lt = text(lock)
        assert 'registry.terraform.io/hashicorp/aws' in lt and 'version     = "6.75.0"' in lt, f"{lock} pin"
        assert lt.count("h1:") >= 1 and "zh:" in lt, f"{lock} provider hashes"

    # Bootstrap state hardening.
    boot = text("bootstrap/main.tf")
    for token in ["enable_key_rotation     = true", "block_public_acls       = true",
                  "ignore_public_acls      = true", "block_public_policy     = true",
                  "restrict_public_buckets = true", "DenyInsecureTransport", "versioning_configuration",
                  "aws:kms", "BucketOwnerEnforced"]:
        assert token in boot, f"bootstrap hardening missing {token}"

    # Module composition order + tags passed to every module.
    main = text("environments/aws-dev/main.tf")
    positions = []
    for name in MODULE_ORDER:
        match = re.search(rf'^module "{name}" \{{', main, re.M)
        assert match, f"module {name} missing from env main.tf"
        positions.append(match.start())
        block = main[match.start():]
        next_mod = re.search(r'\nmodule "|\ncheck "', block[1:])
        body = block[: next_mod.start() + 1] if next_mod else block
        assert "tags" in body, f"module {name} missing tags input"
    assert positions == sorted(positions), "module dependency order changed unexpectedly"
    assert 'check "runtime_required_inputs"' in main
    assert not re.search(r'data\s+"aws_iam_policy_document"', (TF / "modules/iam/main.tf").read_text())

    # Tests exist and include expected runs.
    env_tests = text("environments/aws-dev/tests/plan.tftest.hcl")
    runs = re.findall(r'^run "([^"]+)"', env_tests, re.M)
    assert len(runs) == 9 and len(set(runs)) == 9, runs
    for expected in ["default_plan_is_cost_guarded_and_private", "runtime_cost_surfaces_default_off",
                     "runtime_private_internal_alb_with_alarms", "runtime_edge_full_profile_jwt_throttle_waf_429_cloudfront"]:
        assert expected in runs, expected
    boot_tests = text("bootstrap/tests/bootstrap_plan.tftest.hcl")
    assert len(re.findall(r'^run "', boot_tests, re.M)) == 3

    # Forbidden local-only files committed/left in tree (ignored .terraform cache excluded).
    forbidden = []
    for p in TF.rglob("*"):
        if not p.is_file() or ".terraform" in p.parts:
            continue
        rel = p.relative_to(TF)
        name = p.name
        if name.endswith((".tfstate", ".tfstate.backup", ".tfplan")) or name in {"terraform.tfvars", "backend.hcl", "crash.log"}:
            forbidden.append(str(rel))
        if rel.as_posix().startswith("policies/testdata/"):
            continue  # fixtures intentionally contain insecure HCL and are excluded from production scans
    assert not forbidden, f"state/plan/secret tfvars/backend files must not exist in tree: {forbidden}"

    # Secret patterns in Terraform source/examples/READMEs (not fixtures/scripts).
    secret_patterns = [r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"aws_secret_access_key\s*="]
    for p in TF.rglob("*"):
        if not p.is_file() or ".terraform" in p.parts or "policies/testdata" in p.parts:
            continue
        if p.suffix not in {".tf", ".md", ".example", ".sql", ".py", ".sh"}:
            continue
        content = p.read_text(errors="ignore")
        for pat in secret_patterns:
            assert not re.search(pat, content), f"secret-like pattern {pat} found in {p.relative_to(TF)}"

    # CI / script markers.
    policy_script = text("scripts/validate-terraform-policy.sh")
    for token in ["conftest@sha256:0e77cdf7c1fcde035f3c579e4aaa6664ee2a8be5777eaa9af9f520cdd02280c0",
                  "tflint@sha256:65b9944a9274c4989492c1d79998c2801664bf8a55fddb4bd3a9e6d73a006ddc",
                  "policies/testdata/insecure.tf.fixture", "validate-terraform.sh"]:
        assert token in policy_script, f"policy script missing {token}"

    print(f"OK: reference 49 Terraform structure validated: {len(MODULES)} modules with versions/README contract, "
          "pinned aws 6.75.0 lockfiles, encrypted/locked S3 backend, 7 common tags, validation blocks, 14-module order, "
          "9 env + 3 bootstrap tests, no state/plan/tfvars/secret files")


if __name__ == "__main__":
    main()
````

### File 41: `05_INFRASTRUCTURE/terraform/scripts/validate-terraform-policy.sh`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/scripts/validate-terraform-policy.sh`

Status: `NEW` — Full offline gate: structure validator + fmt + Conftest positive/negative fixtures + TFLint + existing validate-terraform.sh; no cloud plan/apply.

````text
#!/usr/bin/env bash
# Reference 49 offline Terraform engineering/policy/scanner validation.
# Runs fmt check, structure validator, OPA/Conftest positive + negative fixtures,
# TFLint built-in rules, then the existing local fmt/validate/mock-test/secret gate.
# NEVER runs terraform plan/apply/import against AWS; no cloud credentials needed.
set -euo pipefail

TF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$TF_DIR"

CONFTEST_IMAGE="openpolicyagent/conftest@sha256:0e77cdf7c1fcde035f3c579e4aaa6664ee2a8be5777eaa9af9f520cdd02280c0"
TFLINT_IMAGE="ghcr.io/terraform-linters/tflint@sha256:65b9944a9274c4989492c1d79998c2801664bf8a55fddb4bd3a9e6d73a006ddc"

echo "== Reference 49: Terraform engineering structure validator =="
python3 "$TF_DIR/scripts/verify_terraform_structure.py"

echo "== Reference 49: terraform fmt -check -recursive =="
terraform fmt -check -recursive

echo "== Reference 49: OPA/Conftest policies on Terraform HCL (positive; must pass) =="
mapfile -t TF_FILES < <(find . -name '*.tf' -not -path './.terraform/*' -not -path '*/.terraform/*' -not -path './policies/testdata/*' | sort)
if [[ "${#TF_FILES[@]}" -eq 0 ]]; then
  echo "No Terraform files found" >&2
  exit 1
fi
docker run --rm -v "$TF_DIR:/workspace" -w /workspace "$CONFTEST_IMAGE" \
  test --parser hcl2 --policy policies --all-namespaces "${TF_FILES[@]}"

echo "== Reference 49: Conftest negative fixture (must fail and report expected violations) =="
NEG_OUT="$(mktemp)"
if docker run --rm -v "$TF_DIR:/workspace" -w /workspace "$CONFTEST_IMAGE" \
  test --parser hcl2 --policy policies --all-namespaces \
  policies/testdata/insecure.tf.fixture policies/testdata/backend_insecure.tf.fixture >"$NEG_OUT" 2>&1; then
  echo "ERROR: insecure policy fixture unexpectedly passed" >&2
  cat "$NEG_OUT" >&2
  rm -f "$NEG_OUT"
  exit 1
fi
for expected in \
  "RDS bad must set publicly_accessible = false" \
  "S3 public access block bad must set all four block flags true" \
  "KMS key bad must enable_key_rotation = true" \
  "Security group ingress rule bad must not expose databases/admin ports to 0.0.0.0/0" \
  "API Gateway route bad must require JWT except GET /health" \
  "WAF bad block custom_response must return HTTP 429" \
  "S3 Terraform backend must set use_lockfile = true"; do
  if ! grep -qF "$expected" "$NEG_OUT"; then
    echo "ERROR: negative fixture missed expected finding: $expected" >&2
    cat "$NEG_OUT" >&2
    rm -f "$NEG_OUT"
    exit 1
  fi
done
rm -f "$NEG_OUT"
echo "OK: Conftest negative fixture correctly rejected insecure RDS/S3/KMS/SG/route/WAF/backend config"

echo "== Reference 49: TFLint built-in rules (pinned image; no external plugins) =="
docker run --rm -v "$TF_DIR:/workspace" -w /workspace "$TFLINT_IMAGE" --recursive
echo "OK: TFLint reported 0 warnings/errors"

echo "== Reference 45+46+49: existing local fmt/init(-backend=false)/validate/mock-test/secret gate =="
"$TF_DIR/scripts/validate-terraform.sh"

echo "OK: reference 49 Terraform structure, policy and scanner validation passed (NO terraform plan/apply against AWS executed)"
````

### File 42: `05_INFRASTRUCTURE/terraform/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/README.md`

Status: `UPDATED` — Documents reference 49 layout (policies/.tflint/scripts) and policy validation command.

````text
# Terraform track (references 45 + 46 + 49)

Terraform is the single owner of AWS platform infrastructure. The isolated `05_INFRASTRUCTURE/aws-cdk/`
track is a later comparison lab and must never own/share Terraform resources. No cloud resource is
created by references 45/46; local validation uses `terraform fmt`, `validate` and `terraform test` with
`mock_provider "aws"` only, plus an offline runtime contract/429 harness.

## Layout

```text
05_INFRASTRUCTURE/terraform/
├── bootstrap/                         # one-time state bucket + KMS encryption + TLS/KMS policy
│   ├── versions.tf, providers.tf, variables.tf, locals.tf, main.tf, outputs.tf
│   ├── terraform.tfvars.example, README.md
│   └── tests/bootstrap_plan.tftest.hcl
├── modules/
│   ├── network/                       # VPC, public/private subnets, IGW, optional NAT/EIP/interface endpoints,
│   │                                  # S3/DynamoDB gateway endpoints, flow logs
│   ├── security-groups/               # public ALB, internal ALB, ECS service, RDS SGs with explicit SG rule resources
│   ├── kms/                           # platform KMS key/alias, rotation, service-use policy
│   ├── ecr/                           # 8 immutable-scan repos with lifecycle policy
│   ├── iam/                           # ECS execution role + 8 least-privilege task roles
│   ├── rds-postgres/                  # private RDS PostgreSQL, KMS encryption, manage_master_user_password
│   ├── dynamodb/                      # catalog PK/SK + GSI1, PITR, KMS, stream
│   ├── s3/                            # invoice-documents/audit-archive/flink-checkpoints, KMS/TLS/public-blocked
│   ├── logs/                          # 8 KMS-encrypted CloudWatch log groups
│   ├── secrets/                       # 2 placeholder Secrets Manager containers only (no values)
│   ├── ingress/ (46)                  # 8 target groups, internal ALB private, optional public ALB TLS13+access logs
│   ├── ecs-runtime/ (46)              # ECS Fargate cluster/services/task defs, Cloud Map, circuit breaker,
│   │                                  # CPU target tracking + ALB request step scaling
│   ├── edge/ (46)                     # API Gateway HTTP API + VPC link v2 + JWT authorizer + throttles +
│   │                                  # WAF global + critical-route rate rules returning 429 JSON + optional CloudFront (CachingDisabled)
│   └── observability/ (46)            # SNS topic, log metric filters, CloudWatch alarms, runtime dashboard
├── environments/aws-dev/              # root wiring all modules, S3 backend example, pinned aws 6.75.0 lockfile
│   ├── versions.tf, providers.tf, backend.tf, variables.tf, locals.tf, main.tf, outputs.tf
│   ├── terraform.tfvars.example, backend.hcl.example, README.md
│   ├── .terraform.lock.hcl
│   └── tests/plan.tftest.hcl          # 9 mock_provider plan runs (45 defaults + 46 runtime/edge/observability)
├── policies/ (49)                     # OPA/Conftest Rego policy suite + negative fixtures + README
├── .tflint.hcl (49)                   # TFLint built-in ruleset config (AWS plugin optional/pinned)
├── scripts/
│   ├── validate-terraform.sh          # fmt/static/validate/test + runtime contracts + secret scan
│   ├── validate-terraform-policy.sh   # 49: structure + Conftest + TFLint + existing validation
│   ├── verify_terraform_structure.py  # 49: module contract/lockfile/backend/tags/validation/secret checks
│   ├── verify_runtime_contracts.py    # offline runtime/edge safety checks + local 429 response harness
│   └── bootstrap-service-databases.sql# manual RDS PostgreSQL per-service database init (never auto-run)
└── .gitignore
```

## Local-only validation (executed for references 45 + 46 + 49)

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform-policy.sh   # structure + Conftest policies + TFLint + full validation
./scripts/validate-terraform.sh          # fmt/static/runtime contracts/mock tests/secret scan only
```

Executed result: `terraform fmt -check -recursive` passed; bootstrap 3 tests passed; `environments/aws-dev`
9 tests passed (private/no-NAT defaults, runtime cost surfaces OFF by default, private ECS tasks, internal
ALB + access logs + 43 observability/request alarms, public ALB TLS13 minimal profile, edge full profile
JWT + throttles + WAF 429 + CloudFront, invalid account/expiry rejection); runtime contract static checks +
local 429 harness passed; secret scan passed. **No `terraform plan`/`apply` ran against AWS.**

## Runtime profiles (all opt-in, cost-bearing)

- Default `enable_runtime=false`: no ECS/ALB/edge/observability resources.
- Minimal runtime: `enable_runtime=true`, `kafka_bootstrap_servers`, `oauth_issuer_uri`, then ECS services
  (private subnets, no public IPs), Cloud Map, CPU target tracking + step scaling; no ALB unless enabled.
- Internal-only profile: `enable_internal_alb=true` → private ALB, access logs bucket, 8 path rules
  `/api/<service>/*`, `/health` fixed 200, ALB request alarms.
- Public ALB minimal profile: `enable_internal_alb=true` + `enable_public_alb=true` + approved ACM
  `public_alb_certificate_arn` → HTTPS 443 TLS13 listener, HTTP 80→443 redirect, same 8 target groups.
- Full edge profile: `enable_internal_alb=true` + `enable_edge_full_profile=true` + `keycloak_issuer_uri`
  (and `keycloak_audience`) → API Gateway HTTP API `/v1/{proxy+}` with Keycloak JWT authorizer, VPC link v2
  to the internal ALB listener, stage throttles, WAF global + tighter critical-route rate rules with custom 429 JSON, optional CloudFront.

## Required gates before any real cloud run

1. Reference 44 complete: approval checklist signed, root MFA/org/OUs/Identity Center/CLI SSO/budget/
   CloudTrail/Config/GuardDuty/tags/SCP review/read-only preflight done.
2. Human approval of account ID, region, monthly budget, expiry/teardown owner; attach plan output and cost
   estimate. Never commit `terraform.tfvars`, `backend.hcl`, state, plans or image/secret credentials.
3. Bootstrap root approved plan/apply creates state bucket/KMS; configure `backend.hcl`.
4. Build and push the 8 service images to their ECR repos with unique immutable tags/digests; set
   `runtime_image_tags` or `runtime_image_overrides`; create Keycloak issuer/audience and Kafka bootstrap
   endpoint (Confluent lab 62 or approved Confluent Cloud cluster); populate placeholder secret values
   outside Terraform state; enable NAT or the paid interface endpoints so private tasks can reach ECR/Logs/
   Secrets/DynamoDB/S3/Keycloak/Kafka; run `bootstrap-service-databases.sql` as RDS master user.
5. Environment root: `terraform init -backend-config=backend.hcl`, `terraform plan -out=tfplan` (not
   committed), human review, separate explicit apply approval. Enable cost-bearing flags in stages.
6. Teardown/residual: reference 52 lifecycle runbook. RDS/S3/S3-log buckets/SNS/KMS/CloudFront/API/WAF
   teardown and deletion windows must be planned; billing lags; never claim zero cost.
````


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- **Pros:** uniform module contracts (14 × versions/README + main/variables/outputs); provider pin/lockfile/hash enforcement; encrypted/locked backend; 7 tags; validation blocks; real policy suite with positive+negative proof; TFLint clean; structure validator catches missing docs/locks/secrets/state; no cloud credentials needed; preserves all 9+3 tests.
- **Cons / trade-offs:** many READMEs duplicate common security notes and must be updated when module inputs/outputs change; Conftest HCL parser cannot see Terraform variable defaults/evaluated expressions, so some checks are structural (`pitr_enabled` accepts variable ref, KMS conditional contains `aws:kms`) and evaluated behavior is covered by mock tests/Python checks; TFLint uses built-in rules only (AWS plugin optional/not selected); Checkov/Trivy/tfsec not run in this slice; remote backend/drift/upgrade/state-move/destroy are document-only here and must be executed with approval; `.tf.fixture` files intentionally contain insecure HCL and must never be renamed `.tf`.
- **Operational:** run `./scripts/validate-terraform-policy.sh` before any Terraform PR/plan/apply; after real deploy run drift plan/destroy review with reference 47/52; update module READMEs when variables/outputs change; pin any new scanner/AWS plugin by version+digest.

### Warnings — what NOT to do
- Never rename `policies/testdata/*.fixture` to `.tf` inside live directories or run TFLint/Conftest production scans over fixtures without excluding them.
- Never weaken policy or add broad exemptions to make a failing plan pass; fix the Terraform or record approved exception in a new numbered decision doc.
- Never commit `terraform.tfvars`, `backend.hcl`, `.tfstate`, `.tfplan`, `crash.log`, provider credentials, real account emails/tokens or raw state; structure validator enforces common cases but humans must verify.
- Never run `terraform apply`/`destroy` from CI/script without reference 44 approval, reviewed plan, cost estimate, separate explicit approval and teardown/residual owner; scripts here never call plan/apply.
- Never edit Terraform state JSON manually or use Console changes outside Terraform; use `moved`/`import` + backup + plan review for refactors.
- Never trust only Conftest HCL checks for defaults; combine with `verify_terraform_structure.py`, `terraform test`, plan review and reference 47 live verification.
- Never claim AWS plan/apply/drift/upgrade/destroy was executed in this slice; only offline structure/policy/scanner/test evidence exists.

## Runbook — policy/scanner findings

| Finding | Meaning | Fix |
|---|---|---|
| RDS publicly_accessible/storage_encrypted/manage_master_user_password | Private RDS contract violated | Set false/true/true in `modules/rds-postgres`; never weaken policy |
| S3 public access block/encryption/ACL | Bucket could be public/unencrypted | Set all four block flags true, SSE-KMS, no public ACL |
| KMS rotation / DynamoDB PITR/SSE/billing | Encryption/recovery/cost contract violation | Enable rotation, PITR, SSE, PAY_PER_REQUEST |
| SG world-open admin/DB port or inline SG block | Network boundary risk / cyclic SG style | Use explicit `aws_vpc_security_group_*_rule` with referenced SG IDs, never public DB/admin CIDR |
| API Gateway route NONE (not `/health`) | Unauthenticated edge route | Require JWT authorizer; only `GET /health` is NONE |
| WAF custom response not 429 / CloudFront insecure protocol | Edge response/transport safety | Set response_code=429, viewer redirect-to-https, origin https-only |
| Backend encrypt/use_lockfile | Remote state unprotected/unlocked | Set both true and use approved backend.hcl |
| TFLint unused declarations/required versions/providers | Dead vars/locals or missing constraints | Remove unused declarations or use them; add versions.tf/required_providers |
| Structure validator missing README/versions/lockfile/tags/validation/test/secret | Engineering contract/hygiene gap | Restore file/pin/tag/validation/test; remove state/plan/tfvars/secret file |

## Validation commands and actual evidence

### Executed local evidence on 2026-12-17
```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform-policy.sh
```
- Structure validator → `OK: reference 49 Terraform structure validated: 14 modules with versions/README contract, pinned aws 6.75.0 lockfiles, encrypted/locked S3 backend, 7 common tags, validation blocks, 14-module order, 9 env + 3 bootstrap tests, no state/plan/tfvars/secret files`.
- `terraform fmt -check -recursive` → passed.
- Conftest positive (pinned image, HCL2) → `1242 tests, 1242 passed, 0 warnings, 0 failures, 0 exceptions`.
- Conftest negative fixture → correctly failed and matched expected RDS/S3/KMS/SG/API/WAF/backend violations; script printed `OK: Conftest negative fixture correctly rejected insecure RDS/S3/KMS/SG/route/WAF/backend config`.
- TFLint pinned image built-in rules → exit 0, `OK: TFLint reported 0 warnings/errors`.
- Existing gate → static safety checks OK; runtime contract static checks OK; local 429 harness `[200, 200, 429, ...]`; bootstrap validate + 3 tests; env validate + 9 tests; secret scan OK.
- Final line → `OK: reference 49 Terraform structure, policy and scanner validation passed (NO terraform plan/apply against AWS executed)`.
- Doc 49: full-file sections exact-match actual workspace files (count reported by generator; 42 files), Mermaid diagrams rendered with `mmdc` (6/6 after validation), secret scan passed.
- **NOT EXECUTED:** `terraform plan`, `apply`, `destroy`, `import`, `state mv`, backend `init -backend-config=backend.hcl`, provider `init -upgrade`, drift `plan -detailed-exitcode`, AWS CLI/Console, Checkov/Trivy/tfsec/OPA standalone, TFLint AWS plugin. No AWS credentials/account used; no cloud resource changed.

### Honest limitations / deferred items
- Offline-only validation: remote S3 backend/locking, provider upgrade plans, drift detection, state moves/imports and destroy plans remain unexecuted pending reference 44 approval and real deployment.
- Conftest HCL parser doesn't evaluate Terraform expressions/defaults; policy allows documented variable references for DynamoDB PITR and KMS conditional; structure validator + mock tests + plan review cover defaults.
- TFLint runs built-in rules without AWS ruleset plugin; Checkov/Trivy/tfsec not selected/run. Could be added later with pinned images and recorded evidence.
- Docs 45/46 contain historical snapshot full-file sections; files subsequently changed by references 46–49 are listed in this doc and current workspace files are authoritative; no source functionality was removed by 49 cleanup.
- `docs/SERVICE_REFERENCE_MAP.md` is source of truth for status; reference 50 onward not created yet.

## Next flow

Reference **50** (`50-TERRAFORM_CERTIFICATION_HANDSON_PATH_ASSOCIATE_OPERATIONS_FULL_REFERENCE.md`) — Terraform certification-oriented hands-on path mapped to Terraform Associate/Operations concepts using this repo: IaC workflow, providers/constraints/lockfile, variables/locals/outputs, modules/composition/refactoring (`moved`), state/remote backend/encryption/locking/workspaces vs directory isolation, import/taint/replace/depends_on/lifecycle/preconditions/provisioners/checks, `terraform test` + policy tests, drift/refresh/upgrade/provider pinning, secrets exclusion, CLI/console verification, sample exam-style troubleshooting drills; no paid apply without approval. Created next in strict order.

## Turn record / chat transcript (preserved at end of reference 49)

> Mandatory preservation rule requested by learner on 2026-12-17: every reference document must include the final chat/turn output at the end of the `.md` file so the turn output is not lost. Applied to reference 49 here and required for references 50 onward too.

### Learner request for this turn

```text
then complete 49   one after another in all details without narrow down any . every parts and code and configuration would be complete
```

### Assistant final response for reference 49 (preserved)

```text
Reference **49** is complete as a locally validated Terraform engineering-structure, OPA/Conftest policy and scanner-hardening slice. No AWS plan/apply/destroy was executed.

**Doc:** `04_APPLICATION/ecommerce-platform/docs/49-TERRAFORM_SCRIPT_STRUCTURE_MODULES_BACKEND_POLICY_TESTS_FULL_REFERENCE.md`

### What reference 49 adds
- **Module contract for all 14 modules** (`network`, `security-groups`, `kms`, `ecr`, `iam`, `rds-postgres`, `dynamodb`, `s3`, `logs`, `secrets`, `ingress`, `ecs-runtime`, `edge`, `observability`):
  - `versions.tf` with Terraform `>= 1.10.0` and AWS provider `~> 6.0`.
  - `README.md` with purpose, requirements, inputs, outputs, security/cost notes and usage.
- **Real scanner/policy fixes**
  - `network`: `vpc_endpoints` SG now uses explicit `aws_vpc_security_group_ingress_rule.vpc_endpoints_https` instead of inline ingress.
  - Removed unused variables/locals flagged by TFLint in `edge`, `ingress`, `iam` and env module calls.
  - Env `purpose` tag now uses `var.project` (default value remains `ecommerce-aws-dev-lab`).
- **OPA/Conftest Rego v1 policy suite** `policies/ecommerce.rego` (18 deny rules):
  - RDS private/encrypted/managed password
  - S3 public-access block/ACL/SSE-KMS
  - KMS rotation
  - DynamoDB on-demand/PITR/encryption
  - world-open DB/admin SG ports and inline SG blocks
  - API Gateway JWT except `GET /health`
  - WAF custom 429 response
  - CloudFront HTTPS-only viewer/origin
  - S3 backend encryption/use_lockfile
- **Negative policy fixtures** `policies/testdata/*.tf.fixture` proving policies correctly reject insecure configs.
- **TFLint config** `.tflint.hcl`; built-in ruleset clean with no external plugins.
- **Offline structure validator** `scripts/verify_terraform_structure.py` and full gate `scripts/validate-terraform-policy.sh`; checks module/README/versions contracts, pinned `hashicorp/aws 6.75.0` lockfiles/hashes, backend encryption/locking, bootstrap state safeguards, 7 common tags, validation blocks, 14-module order, 9 env + 3 bootstrap tests, no state/plan/tfvars/backend.hcl/secrets.
- **Operational runbooks in doc 49:** plan review/approval, drift detection (`-detailed-exitcode`), provider/module upgrade, `moved`/import/state migration and destroy-plan review; clearly marked not executed.
- Updated `SERVICE_REFERENCE_MAP.md`: row 49 local validated, 50–65 not created yet, next numbered move **50**.

### Actual local validation executed
`./scripts/validate-terraform-policy.sh` exit 0:
- Structure validator: `OK: reference 49 Terraform structure validated: 14 modules with versions/README contract, pinned aws 6.75.0 lockfiles, encrypted/locked S3 backend, 7 common tags, validation blocks, 14-module order, 9 env + 3 bootstrap tests, no state/plan/tfvars/secret files`
- `terraform fmt -check -recursive`: passed
- Conftest positive: `1242 tests, 1242 passed, 0 warnings, 0 failures, 0 exceptions`
- Conftest negative fixture: correctly failed with expected RDS/S3/KMS/SG/API/WAF/backend findings
- TFLint pinned image: exit 0, **0 warnings/errors**
- Existing gate: bootstrap 3/3 tests, env 9/9 tests, validate OK, runtime contract/local 429 harness OK, secret scan OK
- Doc 49: **42 full-file sections** match actual workspace files exactly; **6/6** Mermaid diagrams rendered with `mmdc`; secret scan passed.

### Honest limitations
- **No `terraform plan`/`apply`/`destroy`/`import`/`state mv`, remote S3 backend init, provider `init -upgrade`, drift plan, AWS CLI/Console call or cloud resource change occurred.** No AWS credentials used.
- Conftest HCL parser does not evaluate Terraform expressions/defaults; some policy checks allow documented variable references, with defaults covered by structure validator + mock tests + plan-review procedure.
- TFLint used built-in rules only; Checkov/Trivy/tfsec/OPA standalone/TFLint AWS plugin were not run/selected.
- Docs 45/46 retain historical snapshot file sections; current workspace files are authoritative for files changed later by references 46–49.

### Next move
Reference **50**: `04_APPLICATION/ecommerce-platform/docs/50-TERRAFORM_CERTIFICATION_HANDSON_PATH_ASSOCIATE_OPERATIONS_FULL_REFERENCE.md` next in strict order.
```

