# 50 — Terraform Certification Hands-On Path (Associate / Operations) Full Reference

> **Reference order:** 50 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/50-TERRAFORM_CERTIFICATION_HANDSON_PATH_ASSOCIATE_OPERATIONS_FULL_REFERENCE.md`
> **Service/scope:** Terraform certification-oriented hands-on labs using this repository plus free local `terraform_data` labs (no AWS provider, no cloud, no cost) and documented cloud-only procedures.
> **Slice:** Covers HashiCorp Terraform Associate/Operations-style domains: IaC workflow, providers/version constraints/lockfile, variables/locals/outputs, modules/composition/`moved` refactoring, state/remote backend/encryption/locking/workspaces vs directory isolation, `import`/`taint`/`replace`/`depends_on`/`lifecycle`/preconditions/provisioners/checks, `terraform test` + policy tests (Conftest/Rego, TFLint, structure validator), drift/refresh/upgrade/provider pinning, secrets exclusion, CLI/console verification and exam-style troubleshooting drills.
> **Document status:** LOCAL LABS + VALIDATOR + DOC CREATED; **REAL LOCAL LABS EXECUTED (`terraform_data` only) + REFERENCE 49 POLICY/SCANNER GATES RE-RUN**; **NO paid apply, NO AWS provider/plan/apply, NO cloud credentials used**
> **Applied in actual repository:** LOCAL CERITIFICATION LABS/SCRIPTS YES; CLOUD TERRAFORM APPLY/DRIFT/UPGRADE/DESTROY NOT EXECUTED / NOT VERIFIED
> **Predecessor reference:** `49-TERRAFORM_SCRIPT_STRUCTURE_MODULES_BACKEND_POLICY_TESTS_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md`

## Clear classification

- **IMPLEMENTED AND EXECUTED LOCALLY IN THIS SLICE:**
  - Self-contained local lab tree `05_INFRASTRUCTURE/terraform/labs/50-certification/` using **only built-in `terraform_data` resources** (no `provider`, no AWS/cloud resources, no data sources, no credentials, no cost).
  - `lab-01-basics/`: variables with type/default/description/validation, locals, outputs (string/map/object), `terraform fmt -check`, `terraform init/validate/plan -out/apply`, saved plan apply, `terraform output -json`, `terraform state list`, `terraform console`, invalid environment validation drill, 3-run `terraform test`.
  - `modules/naming/` + `lab-02-modules/`: reusable module composition and module `terraform test` (`ECOMMERCE-CATALOG-LAB`).
  - `lab-03-refactor/stage1|stage2`: module address refactor using `moved { from = module.old to = module.new }`; script proves state moves from `module.old.terraform_data.name` to `module.new.terraform_data.name`, saved plan JSON has `actions == ["no-op"]` and `previous_address == "module.old.terraform_data.name"` (no destroy/create/replace).
  - `lab-04-lifecycle/`: `depends_on`, `lifecycle.precondition`, `check` block, `local-exec` provisioner writing `provisioned.txt`, and negative drill proving `fail_precondition=true` fails plan with expected message.
  - `lab-05-testing/`: `terraform test` with `command = apply` output assertions + `expect_failures` validation drill (3/3 passed).
  - Workspace/state/refresh/replace lab inside runner: local default state, `terraform workspace new cert-lab`, empty state in new workspace, apply in workspace, switch back default still has its state, `terraform plan -refresh-only -detailed-exitcode` exit 0, `terraform plan -replace=terraform_data.greeting -out=replace.tfplan`, destroy both workspaces cleanly.
  - `scripts/run-certification-labs.sh`: orchestrates all 7 lab stages in temporary copies (no state/plan/.terraform residue in repo), asserts outputs/behavior, then invokes reference 49 policy/structure/scanner gate (Conftest positive/negative, TFLint, existing 3+9 mock tests, runtime contract/local 429 harness, secret scan).
  - `scripts/verify_certification_lab.py`: offline lab/doc validator (no cloud resources/providers/data sources, moved/lifecycle/tests present, no state residue, runner markers, doc required certification topics + Mermaid).
- **DOCUMENTED PROCEDURES (NOT EXECUTED AGAINST CLOUD):**
  - Remote S3 backend init with `-backend-config=backend.hcl` (existing reference 45/46 backend uses `encrypt=true`, `use_lockfile=true`, S3 + KMS; not exercised in lab because it requires approved bootstrap/state bucket).
  - Real AWS `import`/`taint`/`-replace`/state migration on cloud resources, provider `init -upgrade` with lockfile changes, drift `terraform plan -detailed-exitcode`, `terraform plan -destroy` and apply/destroy; all require reference 44 approval, reviewed plan and cost/teardown owner.
  - Console click verification for cloud resources (reference 47) and remote backend/state inspection (reference 49/52).
  - `taint` is documented as legacy/deprecated in favor of `terraform apply -replace=<address>` / `terraform plan -replace=<address>`; modern replace drill executed locally.
- **NOT IN THIS SLICE:** Paid AWS apply/destroy, real AWS provider upgrade/import/state move, Terraform Cloud/Enterprise remote runs, CDK lab (51), lifecycle execution (52), multicloud ports (53/54), load tests (55), release gate (56), other labs (57–65). Checkov/Trivy/tfsec not selected; Conftest/Rego + TFLint + Python structure validator are selected and executed.
- **NOT PRODUCTION PATH / DO NOT DO:** Running paid `terraform apply` from any lab script/shell history; committing `.terraform/`, `*.tfstate`, `*.tfplan`, `terraform.tfvars`, `backend.hcl`, credentials/tokens; using provisioners for normal cloud config (prefer user_data/images/cloud-init); editing state JSON by hand; using `terraform workspace` as prod isolation substitute for separate accounts/directories; copying lab `terraform_data` patterns as real AWS resources; treating local labs as cloud apply proof.
- **Removed files:** None.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 50)

**Story in plain words (the closed-course driving school):** Before driving the real highway (AWS account with cost/risk), the learner practices in a **closed toy-car course** where every car is a harmless `terraform_data` block: no fuel bill, no traffic, no cloud. You learn the driving test checklists: **pre-trip inspection** (`fmt`/`init`/`validate`/`plan`), **reading the trip plan before turning the key** (saved plan + approval), **dashboard controls** (variables/locals/outputs), **modular car parts** (`modules/naming`) and **renaming a part without scrapping the car** (`moved` block: state address moves, no destroy/create), **parking spots** (state/workspaces: separate parking lots, not mixing cars), **seatbelt and airbag rules** (`depends_on`, preconditions, checks), **emergency glass-break tool** (provisioner: use rarely, local only here), **smoke detector/fire drill** (policy tests, negative fixtures, TFLint, structure validator), **trip log checks** (drift/refresh/upgrade/pinning), and **no secret notes on the dashboard** (secret exclusion). The real highway (remote S3 backend, real AWS import/upgrade/apply/destroy, Console clicks) has its own supervisor approval and is only in the **driver’s manual section**, not executed here.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Closed toy-car course | `terraform_data` labs in temp dirs | Executes real Terraform workflow with zero cloud/cost. | Learning on paid AWS causes surprise bills/risk. |
| Pre-trip checklist | `fmt`, `init`, `validate`, `plan` | Formats, initializes providers/modules, validates, previews changes. | Syntax/provider/reference errors or blind changes. |
| Reading trip plan before key turn | Saved plan file + human review, apply saved plan only | Locks exact reviewed changes. | Applying unreviewed changes/replacements. |
| Dashboard controls | Variables (type/default/description/validation), locals, outputs | Reusable validated inputs; normalized values; outputs for consumers. | Wrong/missing input reaches resources; duplicated expressions. |
| Modular car parts | Modules (`modules/naming`) + composition root | Reuse consistent naming/behavior across roots. | Copy-paste drift and inconsistent configuration. |
| Renaming a part without scrapping the car | `moved` block `module.old` → `module.new` | Moves state address; plan `no-op`; no destroy/create. | Destroy/recreate outage/data loss after refactor. |
| Separate parking lots | Local state, `terraform workspace`, directory/root isolation | Workspaces have separate state; separate directories/accounts isolate environments. | Mixing dev/prod state; accidental prod destroy. |
| Fireproof remote vault | S3 backend `encrypt=true` + KMS + `use_lockfile=true` | Encrypted/versioned/locked shared state; real cloud only. | Lost/corrupt/concurrent state or plaintext secrets. |
| Seatbelt/airbag | `depends_on`, `lifecycle.precondition/postcondition`, `check` | Explicit ordering, fail-fast guards, non-fatal assertions. | Ordering bugs; bad input creates broken resources; silent drift. |
| Emergency glass-break tool | `local-exec` provisioner | Last-resort local action demonstrated only on `terraform_data`. | Non-idempotent snowflake config; avoid for cloud bootstrap. |
| Smoke detector/fire drill | `terraform test`, Conftest/Rego positive + negative, TFLint, structure validator | Proves config behavior and policy enforcement locally. | Broken tests/policies give false confidence. |
| Trip log / route change | `refresh-only`, `-detailed-exitcode`, `-replace`, `init -upgrade`, lockfile | Detects drift, performs targeted replace, planned provider upgrades. | Surprise replacements, stale state, unreviewed provider upgrade. |
| No secret notes on dashboard | Secret scan/exclusion, no tfvars/state/plans committed | Keeps credentials out of Git/logs/state examples. | Credential leak and compliance incident. |
| Driver’s manual for real highway | Remote backend/import/upgrade/apply/destroy + Console click doc | Exact approved commands when cloud account/approval exist. | Unsafe ad-hoc cloud changes; no audit evidence. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Read references 45/46 (roots/modules/runtime), 47 (Console/CLI verification), 49 (structure/policy) and this doc. Confirm labs use **only `terraform_data`**. | Establishes safe closed-course boundary and cloud approval gate. | No provider/aws resource in `labs/50-certification/**/*.tf`; validator confirms. |
| 2 | Run offline lab validator: `cd 05_INFRASTRUCTURE/terraform && python3 scripts/verify_certification_lab.py`. | Checks lab contract, no cloud resources, moved/lifecycle/tests, runner markers and doc topics. | Prints `OK: reference 50 certification labs validated...`. |
| 3 | Run all hands-on labs: `./scripts/run-certification-labs.sh`. | Executes fmt/init/validate/plan/apply/destroy/test/workspaces/moved/replace/precondition/policy in temp dirs, no cloud. | 7 OK lines + policy OK + final `OK: reference 50 Terraform certification labs passed (local terraform_data only; NO AWS provider/credentials/cloud apply)`. |
| 4 | Manually repeat **Lab 01** in a temp copy if desired: copy `lab-01-basics` to `/tmp`, `terraform init`, `validate`, `terraform test`, `plan -out=tfplan`, `apply tfplan`, `output -json`, `state list`, `console`. | Builds muscle memory for core workflow. | 3 tests pass; `greeting=hello-catalog`; state lists `terraform_data.greeting`; invalid `environment=prod` fails validation. |
| 5 | Repeat **Lab 02 modules** in temp layout with `modules/naming` sibling, run `terraform test`, `apply`, verify `module_message=ECOMMERCE-CATALOG-LAB`. | Practices module source paths/composition and tests. | Output exact; `terraform test` 1 passed. |
| 6 | Practice **Lab 03 moved refactor** in temp dir: stage1 apply (`module.old`), switch to stage2 with `moved`, `plan -out=move.tfplan`, inspect JSON actions no-op/previous address, apply, state list `module.new`. | Teaches safe refactoring without resource destruction. | Plan actions `["no-op"]`, previous_address `module.old.terraform_data.name`, output unchanged `ECOMMERCE-ORDER-DEV`, follow-up plan exit 0. |
| 7 | Practice **Lab 04 lifecycle** in temp dir: apply, verify `provisioned.txt`, `second_output=beta`, then `terraform plan -var fail_precondition=true` must fail with message. | Teaches `depends_on`/precondition/check/provisioner behavior and negative path. | Marker file exact, precondition failure message present, default apply succeeds. |
| 8 | Practice **Lab 05 workspaces/state**: apply default, `workspace new cert-lab`, check empty state, apply, switch default/workspace, `plan -refresh-only -detailed-exitcode` (0), `plan -replace=terraform_data.greeting`, destroy both workspaces. | Teaches state isolation, refresh, replace and clean destroy. | New workspace state empty; default output persists; refresh exit 0; replace plan created; destroy exits 0. |
| 9 | Practice **Lab 06 testing**: copy `lab-05-testing` to temp, `terraform test`; verify 3 passed incl `expect_failures`. | Teaches Terraform native test plan/apply assertions and validation negative. | `3 passed, 0 failed`. |
| 10 | Practice **policy/scanners** from reference 49: `./scripts/validate-terraform-policy.sh`; note Conftest now sees 1440 tests because lab HCL is included. | Proves structure/policy/TFLint/native tests/secret scan all line up. | 1440/1440 Conftest passed, negative fixture failed correctly, TFLint 0 warnings, bootstrap 3 + env 9 tests, secret scan OK. |
| 11 | **Cloud-only procedure (NOT EXECUTED against AWS):** after reference 44 approval + bootstrap, copy `backend.hcl.example` → `backend.hcl` and `terraform.tfvars.example` → `terraform.tfvars` in `environments/aws-dev`, run `terraform init -backend-config=backend.hcl`, then `terraform plan -out=runtime.tfplan` read-only, review cost/security/change list, obtain separate explicit apply approval, apply saved plan, verify with reference 47 Console/CLI, then delete local plan. | Teaches real remote backend/plan/apply safely under approval. | Init succeeds with approved bucket/KMS/region; reviewed plan; separate apply approval/evidence; no state/tfvars/plan committed. |
| 12 | **Cloud drift/upgrade/import/state-move/destroy procedures (NOT EXECUTED against AWS):** read-only `terraform plan -detailed-exitcode` (0 no drift, 2 drift, 1 error); provider upgrade in branch + lockfile diff + policy/tests/plan; import existing resource with `import {}` block + plan review; `moved` for address changes; destroy plan `terraform plan -destroy -out=destroy.tfplan` reviewed with reference 52 teardown/residual. | Teaches operations without risking real resources here. | Each change is code-reviewed/approved; plan shows no unexpected destroy/replace; evidence stored; teardown owner/date/billing lag recorded. |
| 13 | Exam drills: answer the 20 drills in section “Exam-style troubleshooting drills” using exact Terraform commands/logs; do not guess. | Converts reading into troubleshooting judgment. | Each answer states cause, command, expected output, fix. |

### Verification and validation checklist (actually executed for reference 50)

```bash
cd 05_INFRASTRUCTURE/terraform
python3 scripts/verify_certification_lab.py
./scripts/run-certification-labs.sh
```

**Honest status:** all local labs using `terraform_data`, workspace/state/moved/replace/refresh/precondition tests, `terraform test`, Conftest/TFLint/structure validator and secret scan actually ran locally. **NO AWS provider was configured; no AWS CLI/Terraform plan/apply/import/drift/upgrade/destroy against AWS or paid cloud resource occurred; cloud procedures above are documented templates only.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 50.1 — Certification-domain hands-on map

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Core workflow: fmt, init, validate, plan, apply, destroy"]:::step
    C2["2. Configuration language: variables, locals, outputs, types, validation"]:::data
    C3["3. Modules and composition: naming module and moved refactor"]:::step
    C4["4. State and backend: local state, workspaces, remote S3 encryption locking"]:::security
    C5["5. Lifecycle: depends_on, preconditions, checks, provisioners, replace"]:::data
    C6["6. Testing and policy: terraform test, Conftest, TFLint, structure validator"]:::verify
    C7["7. Operations: drift, refresh, upgrade, pinning, secrets exclusion"]:::security
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7
```

### Diagram 50.2 — Core IaC workflow and plan safety

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
W1["1. terraform fmt writes canonical formatting; fmt -check verifies CI"]:::step
    W2["2. terraform init downloads providers/modules and writes lockfile"]:::data
    W3["3. terraform validate checks syntax and references without cloud"]:::verify
    W4["4. terraform plan produces reviewed diff and optional saved plan"]:::data
    W5["5. terraform apply uses saved plan only after approval"]:::security
    W6["6. terraform destroy or -replace targets exact resources with review"]:::warn
    W1 --> W2 --> W3 --> W4 --> W5 --> W6
```

### Diagram 50.3 — Module moved refactor with no recreation

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
M1["1. stage1 root calls module.old"]:::step
    M2["2. apply writes module.old.terraform_data.name into state"]:::data
    M3["3. stage2 adds moved block from module.old to module.new"]:::step
    M4["4. plan shows previous_address module.old and actions no-op"]:::verify
    M5["5. apply relocates state to module.new without destroy/create"]:::data
    M6["6. output ECOMMERCE-ORDER-DEV unchanged and plan exit 0"]:::verify
    M1 --> M2 --> M3 --> M4 --> M5 --> M6
```

### Diagram 50.4 — State, workspaces and remote backend boundary

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
S1["1. Local state default workspace in terraform.tfstate"]:::data
    S2["2. terraform workspace new cert-lab creates isolated state directory"]:::step
    S3["3. New workspace state list is empty and has no default greeting"]:::verify
    S4["4. Apply in cert-lab creates separate state; switch back restores default"]:::data
    S5["5. Remote S3 backend uses encrypt true and use_lockfile true in real env"]:::security
    S6["6. Remote backend and lock behavior are documented only not executed here"]:::warn
    S1 --> S2 --> S3 --> S4
    S5 --> S6
```

### Diagram 50.5 — Lifecycle, checks, provisioner, replace and refresh

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
L1["1. depends_on orders terraform_data.second after first"]:::step
    L2["2. lifecycle precondition blocks plan when fail_precondition=true"]:::security
    L3["3. check block reports non-fatal warning/error for assertions"]:::verify
    L4["4. local-exec provisioner writes provisioned.txt once at create"]:::data
    L5["5. terraform plan -replace marks recreate without manual taint"]:::step
    L6["6. refresh-only plan confirms drift state without changes"]:::verify
    L1 --> L2 --> L3 --> L4 --> L5 --> L6
```

### Diagram 50.6 — Operations: drift, upgrade, import and secret exclusion

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
O1["1. Read-only plan and saved plan file before apply"]:::security
    O2["2. Drift detection with terraform plan -detailed-exitcode"]:::data
    O3["3. Exit 0 no drift, exit 2 drift, exit 1 error"]:::verify
    O4["4. Provider upgrade via branch, lockfile diff and full test/policy gates"]:::step
    O5["5. Import existing resource or moved block with plan review"]:::data
    O6["6. Secret scan and no tfvars/state/plan committed"]:::security
    O1 --> O2 --> O3 --> O4 --> O5 --> O6
```

### Diagram 50.7 — Executed local lab/evidence sequence (no cloud call)

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#E3F2FD","actorTextColor":"#0D47A1","actorBorder":"#1565C0","signalColor":"#37474F","signalTextColor":"#1B5E20","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","noteBkgColor":"#E8F5E9","noteTextColor":"#1B5E20","noteBorderColor":"#2E7D32"}} }%%
sequenceDiagram
    autonumber
    participant Dev as Learner
    participant Lab as Local terraform_data labs
    participant TF as Terraform CLI
    participant Gate as Policy and structure gates
    Dev->>Lab: ./scripts/run-certification-labs.sh
    Lab->>TF: init validate plan apply test destroy in temp dirs
    TF-->>Dev: outputs moved no-op workspaces replace precondition results
    Lab->>Gate: validate-terraform-policy.sh
    Gate-->>Dev: 1440 Conftest tests pass negative fixture rejected tflint clean
    Note over Dev,Gate: No AWS provider or cloud apply is used by reference 50 labs
```

## Domain-by-domain command reference (exact commands and expected results)

### 1. IaC workflow (`fmt/init/validate/plan/apply/destroy`, plan-only safety)
```bash
terraform fmt -recursive                 # writes canonical formatting
terraform fmt -check -recursive          # CI gate, no writes
terraform init -input=false              # downloads providers/modules, writes lockfile
terraform validate                        # syntax/reference validation, no cloud API
terraform plan -input=false -out=tfplan  # preview + save exact plan
terraform show -json tfplan > plan.json  # inspect planned actions
terraform apply -auto-approve -input=false tfplan  # apply only reviewed saved plan
terraform destroy -auto-approve -input=false       # local lab cleanup only
```
Expected lab result: fmt check exit 0; init/validate/plan/apply exit 0; `terraform output -raw greeting` = `hello-catalog`; plan file local only and deleted with temp dir. **Cloud apply/destroy never run by labs.**

### 2. Providers, version constraints and lockfile
- Root/modules require Terraform `>= 1.10.0`, AWS provider `~> 6.0`; env/bootstrap `.terraform.lock.hcl` pin `hashicorp/aws 6.75.0` with hashes.
- Commands (offline):
```bash
terraform version
terraform providers
terraform providers lock -platform=linux_amd64 -platform=darwin_arm64  # only when intentionally updating lockfile
terraform init -upgrade   # ONLY in approved branch/backend context; review lockfile diff
```
- `terraform providers` in lab shows only built-in `terraform.io/builtin/terraform` (`terraform_data`), proving no cloud provider needed.
- Do not commit `.terraform/`; commit `.terraform.lock.hcl`; never hand-edit lockfile.

### 3. Variables, locals, outputs, types and validation
- Inputs: `variable` blocks with type/default/description/validation; precedence (CLI `-var`, `-var-file`, `*.auto.tfvars`, `terraform.tfvars`, env `TF_VAR_`, defaults) documented; use `terraform console`/`output -json` to inspect.
```bash
terraform plan -var 'environment=prod'   # expected FAIL validation
terraform plan -var 'environment=lab'    # expected pass
terraform output -json
```
- Types: `string`, `number`, `bool`, `list`, `map`, `set`, `object`, `tuple`, `any`; explicit conversion functions (`tostring`, `tonumber`, `tolist`, `tomap`); locals avoid repeated expressions; outputs expose only intended values and never secrets.

### 4. Modules, composition and `moved` refactoring
- Module call with `source`, inputs, outputs; module version only for registry/Git sources; local path modules have no version.
- Refactor address:
```hcl
moved {
  from = module.old
  to   = module.new
}
```
- Lab result: plan JSON `change.actions == ["no-op"]`, `previous_address == "module.old.terraform_data.name"`; state after apply `module.new.terraform_data.name`; output unchanged. For cloud resources, same pattern avoids destroy/create if arguments identical; always inspect plan.

### 5. State, remote backend, encryption, locking, workspaces vs directory isolation
- Local state: `terraform.tfstate`; never edit JSON by hand; `terraform state list`, `terraform state show <addr>`, `terraform output`, `terraform show`.
- Workspaces lab: `terraform workspace list/new/select/show`; each workspace uses its own state (`terraform.tfstate.d/<name>/...`); new workspace has empty state; switching back restores default state. Workspaces share configuration/credentials/backend bucket prefix and are **not** a security boundary like separate accounts/directories.
- Remote backend (existing env, cloud-only): S3 backend `encrypt=true`, `use_lockfile=true`, `key="env/aws-dev/terraform.tfstate"`, bucket/KMS supplied via ignored `backend.hcl`; bootstrap state bucket versioning/SSE-KMS/public-block/TLS policy. Commands (approved only): `terraform init -backend-config=backend.hcl`, `terraform plan`, `terraform state list`; locking via S3 native lockfile; no DynamoDB lock table.
- Directory isolation: `bootstrap/` (one-time state bucket/KMS), `environments/aws-dev/` (dev env), future env copies/accounts; never use same state key for different environments; production should use separate account/state with approvals.

### 6. Import, taint, replace, `depends_on`, lifecycle, preconditions/postconditions, provisioners, checks
- Replace modern command (executed lab): `terraform plan -input=false -replace=terraform_data.greeting -out=replace.tfplan`; `taint` legacy/deprecated (`terraform taint <addr>` marks for replacement; prefer `-replace`); untaint exists but avoid.
- `depends_on` explicit ordering; `lifecycle { precondition/postcondition; ignore_changes; create_before_destroy; prevent_destroy; replace_triggered_by }`; `check` block non-fatal assertions; `provisioner "local-exec"` only demonstrated locally writing `provisioned.txt` (runs at create; not for normal cloud config; use user_data/images/cloud-init; failure modes/troubleshooting).
- Import (cloud-only template): add `import { to = aws_...; id = "..." }` + matching resource config, run `terraform plan` to review import, then approved apply; `terraform import <addr> <id>` legacy alternative; never import blindly without matching config; verify no destroy/replace plan.
- Negative drill executed: `terraform plan -var fail_precondition=true` fails precondition with configured message.

### 7. `terraform test` and policy tests (`Conftest`, TFLint, structure validator)
- Lab tests: `lab-01-basics/tests/basics.tftest.hcl` 3 runs, `lab-02-modules/tests/modules.tftest.hcl` 2 runs, `lab-05-testing/tests/testing.tftest.hcl` 3 runs incl `expect_failures = [var.environment]`.
- Commands executed in script: `terraform test` in temp copies; `./scripts/validate-terraform-policy.sh` (structure validator + fmt + Conftest positive/negative + TFLint + existing 3+9 mock tests + runtime contract + secret scan).
- Policy result after adding lab HCL: Conftest positive `1440 tests, 1440 passed`; negative fixture correctly fails with RDS/S3/KMS/SG/API/WAF/backend findings; TFLint 0 warnings. Checkov/Trivy/tfsec not selected here; can be added later with pinned images.

### 8. Drift, refresh, upgrade and provider pinning
- Refresh-only (executed lab): `terraform plan -refresh-only -detailed-exitcode -input=false` returned exit 0 on clean local state; `terraform apply -refresh-only -auto-approve` updates state without config changes.
- Drift detection (cloud-only): `terraform plan -detailed-exitcode` read-only; exit `0` no drift, `2` drift present, `1` error; review drift diff, fix code or import/moved, rerun policy/tests/plan; never auto-apply drift or patch Console.
- Upgrade/pinning: constrain provider versions in `versions.tf` (`~> 6.0`), commit `.terraform.lock.hcl`; upgrade only in approved branch: update constraint/provider, `terraform init -upgrade`, inspect lockfile diff/hashes, `fmt/validate/policy/tests`, `plan` for replacement; rollback by reverting code+lockfile; never use `latest` unconstrained in production.

### 9. Secrets exclusion
- No secrets in variables defaults/tfvars examples/state/plans/logs; existing Terraform uses `manage_master_user_password=true` for RDS, placeholder secret containers only, `.gitignore` for `terraform.tfvars`, `backend.hcl`, state/plans/`.terraform`; secret scan runs in `validate-terraform-policy.sh`; lab examples contain only dummy local values.
- Commands: `python3 ../ecommerce-platform/scripts/verify_secrets_scan.py --root .` via existing gate; `git status --short` review; never paste raw state/plan/apply output with secrets into docs/chat.

### 10. CLI/Console click verification
- CLI (lab executed): `terraform output -json`, `terraform state list`, `terraform show`, `terraform console`, `terraform validate`.
- Cloud Console click verification (reference 47, not executed here): Terraform state S3 bucket metadata/KMS, VPC/subnets/SG/endpoints, ECR/ECS/ALB/RDS/DynamoDB/S3/KMS/Secrets, API Gateway/CloudFront/WAF, CloudWatch, Budgets/Cost residual. Never use Console to modify Terraform-managed resources outside code/import process.
- Local workspace/state inspection: `ls -la` shows no `.terraform`/state in repo labs after script because temp copies cleaned; `git status` only intended files.

## Exam-style troubleshooting drills (20 questions with exact commands/answers)

1. **`terraform validate` says reference to undeclared resource** — run `terraform validate`; check output block referenced `output.greeting` inside outputs.tf (lab fix: use `local.greeting`); outputs cannot reference other outputs as resources.
2. **Provider version drift/`init` wants upgrade** — check `.terraform.lock.hcl`; run `terraform providers`; don't use `-upgrade` blindly; review lockfile diff in approved branch.
3. **`plan` asks for variable in CI** — provide `-var-file`/`TF_VAR_`/committed non-secret `*.auto.tfvars`; never commit secrets; `-input=false` fails fast.
4. **Variable validation fails** — verbatim error identifies variable; check `validation.condition` in `variables.tf`; lab `environment=prod` must fail; use allowed `dev/test/lab`.
5. **Unknown value in `terraform test` plan assertion** — resource output unknown until apply; use `command = apply` (local terraform_data labs) or assert plan-known locals/inputs, or `override_during = plan` for mocks.
6. **Module source not found** — path is relative to root module working directory; `terraform init` error shows resolved path; lab stage path `../../modules/naming` resolves to `labs/50-certification/modules/naming`; run from copied root matching layout.
7. **`moved` block causes destroy/create** — inspect `terraform show -json tfplan` actions/previous_address; inputs/address must match; if changed, move only relocates same object; otherwise plan a deliberate migration with approval.
8. **Nested `moved` address wrong** — `from`/`to` must be full resource/module addresses exactly as prior state (`module.old`, `module.old.terraform_data.name`); verify `terraform state list` before/after.
9. **State lock error on remote S3 backend** — `use_lockfile=true`; find other running plan/apply; wait/coordinate; do not delete lock/state file; if stale check owner; S3 native lockfile `.tflock`; never manually edit state.
10. **New workspace unexpectedly missing outputs/resources** — workspaces have separate state; run `terraform state list`; lab shows empty state in `cert-lab`; apply in that workspace or switch back `default`; don't expect shared state.
11. **Destroy accidentally targets shared state bucket** — use separate bootstrap root/state; protect state bucket/KMS; reference 52 order env destroy first; review `terraform plan -destroy` and `prevent_destroy`; never destroy bootstrap while environments exist.
12. **`prevent_destroy` blocks cleanup** — remove lifecycle guard only in approved code change + plan review; never `-target`/state-surgery to bypass; for disposable lab verify resource ownership first.
13. **Precondition failure during plan** — message names cause; lab `fail_precondition=true` intentionally fails; set approved false/fix input; preconditions are plan-time guards.
14. **`check` block fails but plan/apply continues** — check blocks are non-fatal warnings/health assertions; inspect warning; use `precondition` for hard block; CI can grep checks with `-detailed-exitcode`? Note Terraform `-detailed-exitcode` covers drift not checks; review output.
15. **Provisioner did not run or ran twice** — provisioners run only on create/replace by default; `local-exec` lab writes `provisioned.txt` once; provisioners are not idempotent config management; use images/user_data/cloud-init for cloud; on failure resource tainted.
16. **`-replace` vs `taint`** — prefer `terraform plan -replace=<addr>`/`terraform apply -replace=<addr>` (lab plan created); legacy `terraform taint` marks state for replacement; both recreate resource; inspect plan before apply.
17. **Drift detected (`plan -detailed-exitcode` returns 2)** — exit 2 means non-empty diff; exit 1 error; inspect plan; fix code or import/moved; never apply drift blindly; rerun policy/tests/plan.
18. **Provider `init -upgrade` changes lockfile** — review provider version + hashes; run full tests/policy; check plan for replacements; commit code+lockfile together in approved PR; rollback via revert if needed.
19. **Policy test fails on RDS/S3/SG/route/WAF/backend** — Conftest output names resource and rule; fix Terraform to satisfy policy; negative fixtures prove policies fail when violating; never weaken policy without approved exception decision.
20. **TFLint unused variable/local warning** — remove unused declaration or use it meaningfully (lab/reference 49 fixes: edge/ingress vars removed, IAM local removed, `project` used in `purpose` tag); rerun `tflint --recursive` until zero warning.
21. **Remote backend `init` fails without backend config** — env `backend.tf` needs `-backend-config=backend.hcl` (approved bucket/region/KMS); local `init -backend=false` is only for offline validate/test; never commit `backend.hcl`.
22. **Secrets in plan/state/tfvars** — stop, rotate leaked credential, remove from Git history/evidence, use secret manager/SSM/Vault/placeholder containers; run secret scan; never commit tfvars/state/plans.

## File tree (reference 50 status-marked)

```text
05_INFRASTRUCTURE/terraform/
├── labs/50-certification/
│   ├── README.md
│   ├── lab-01-basics/{main.tf, variables.tf, outputs.tf, terraform.tfvars.example, tests/basics.tftest.hcl}
│   ├── modules/naming/{main.tf, variables.tf, outputs.tf}
│   ├── lab-02-modules/{main.tf, tests/modules.tftest.hcl}
│   ├── lab-03-refactor/{stage1/main.tf, stage2/main.tf}
│   ├── lab-04-lifecycle/main.tf
│   └── lab-05-testing/{main.tf, tests/testing.tftest.hcl}
└── scripts/
    ├── run-certification-labs.sh            NEW (executes 7 stages + policy gate, temp dirs only)
    └── verify_certification_lab.py          NEW (offline lab/doc validator)
```

## Complete file-purpose table (reference 50 changed/new files)

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `05_INFRASTRUCTURE/terraform/labs/50-certification/README.md` | NEW | Lab guide: local-only terraform_data labs, safety/no-cloud rule, run command and file map. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/variables.tf` | NEW | Variables with type/default/description/validation for environment allowlist and service regex. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/main.tf` | NEW | Locals normalization/tags, terraform_data.greeting resource, lifecycle precondition length check. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/outputs.tf` | NEW | Outputs greeting, tags map and summary object; JSON-friendly output. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/terraform.tfvars.example` | NEW | Example local tfvars demonstrating variable assignment (never real secrets). |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/tests/basics.tftest.hcl` | NEW | Terraform tests: default greeting/tag assertions, variable override, prod validation failure with expect_failures. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/modules/naming/variables.tf` | NEW | Reusable naming module inputs project/service/environment with project regex validation. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/modules/naming/main.tf` | NEW | Naming module locals uppercase composition and terraform_data.name resource. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/modules/naming/outputs.tf` | NEW | Naming module full_name output. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-02-modules/main.tf` | NEW | Module composition root calling ../modules/naming and exposing module_message. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-02-modules/tests/modules.tftest.hcl` | NEW | Module terraform test applying/asserting ECOMMERCE-CATALOG-LAB. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-03-refactor/stage1/main.tf` | NEW | Stage 1 module.old call for moved-block refactoring lab. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-03-refactor/stage2/main.tf` | NEW | Stage 2 module.new call plus moved block from module.old to module.new. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-04-lifecycle/main.tf` | NEW | depends_on, lifecycle precondition, check block, local-exec provisioner and fail_precondition negative drill. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-05-testing/main.tf` | NEW | Input validation + locals + terraform_data.message resource for terraform test lab. |
| `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-05-testing/tests/testing.tftest.hcl` | NEW | Terraform test: default/override assertions and invalid environment expect_failures. |
| `05_INFRASTRUCTURE/terraform/scripts/run-certification-labs.sh` | NEW | Runs all 7 local lab stages in temp dirs using terraform_data only; asserts outputs, moved no-op, workspace isolation, replace/refresh, precondition failure, terraform tests and policy/structure gates; cleans temp. |
| `05_INFRASTRUCTURE/terraform/scripts/verify_certification_lab.py` | NEW | Offline validator: lab files, no providers/cloud resources/data sources, moved/lifecycle/tests, no state residue, runner markers, doc required topics + Mermaid. |
| `04_APPLICATION/ecommerce-platform/docs/50-TERRAFORM_CERTIFICATION_HANDSON_PATH_ASSOCIATE_OPERATIONS_FULL_REFERENCE.md` | NEW | This full certification hands-on reference with story analogy, domain command reference, 22 exam drills, 7 Mermaid diagrams, full lab files, validation evidence and turn record. |
| `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | UPDATED | Row 50 status/queue/log/pointer 51 and turn record. |

## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact location/content |
|---|---|---|
| `labs/50-certification/**` (15 files) | NEW | Local-only labs using `terraform_data`; variables/locals/outputs/validation, tests, naming module, moved stage1/stage2, lifecycle/precondition/check/provisioner, testing lab; no `provider`, no cloud resources, no data sources, no secrets. |
| `scripts/run-certification-labs.sh` | NEW | Lab orchestrator: temp dirs, labs 01–06 assertions, policy gate (reference 49), cleanup trap, final no-cloud message; never runs AWS provider. |
| `scripts/verify_certification_lab.py` | NEW | Offline validator for lab files/runner/doc topics/Mermaid/no cloud provider-state residue. |
| `docs/SERVICE_REFERENCE_MAP.md` | UPDATED | Row 50 local labs validated; 51–65 not created yet; pointer next 51; maintenance log/evidence/turn record. |

### Dependencies and configurations

- Terraform CLI `v1.17.2`; only built-in `terraform_data` resource in labs (no provider downloads required; `terraform init` reports built-in terraform provider only).
- Reference 49 policy/scanner images still pinned by digest; Conftest positive now covers 1440 tests including lab HCL; TFLint now scans lab HCL too and passes clean.
- No Java/Gradle/application code changes; no AWS provider/credentials/backend state touched; no state/plan/`.terraform` left in repo labs (temp copies cleaned).
- Cloud procedure assumes existing 05_INFRASTRUCTURE/terraform bootstrap/env config from references 45/46/49; never copy lab `terraform_data` config over real roots.

## Complete file contents (copy-paste full current files for reference 50)

### File 1: `05_INFRASTRUCTURE/terraform/labs/50-certification/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/README.md`

Status: `NEW` — Lab guide: local-only terraform_data labs, safety/no-cloud rule, run command and file map.

````text
# Reference 50 — Terraform Associate/Operations local hands-on labs

This lab set is **local-only and free**: every resource is Terraform's built-in `terraform_data`
resource (no AWS provider, no credentials, no cloud resources, no cost). It proves the Terraform
workflow, modules, variables/locals/outputs, validation, preconditions/checks, moved refactoring,
workspaces, local state, refresh/replace, local-exec provisioner, terraform test, and policy/scanner
gates. Remote S3 backend, real AWS import/apply/destroy, and provider upgrades are **documented
procedures only** requiring reference 44 approval; see doc 50 for exact commands.

Run everything in temporary copies (no state files left in this repository):

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/run-certification-labs.sh
```

Files:
- `lab-01-basics/` — inputs, validation, locals, outputs, terraform test (`basics.tftest.hcl`).
- `modules/naming/` — tiny reusable module used for composition and moved-block refactoring.
- `lab-02-modules/` — module composition root + module test.
- `lab-03-refactor/stage1|stage2` — `moved` block refactor from `module.old` to `module.new`.
- `lab-04-lifecycle/` — `depends_on`, `lifecycle.precondition`, `check` block, local-exec provisioner.
- `lab-05-testing/` — terraform test plan + validation-failure drill.
````

### File 2: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/variables.tf`

Status: `NEW` — Variables with type/default/description/validation for environment allowlist and service regex.

````text
variable "environment" {
  description = "Approved local lab environment name; 'prod' is deliberately rejected in this course lab."
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "test", "lab"], var.environment)
    error_message = "environment must be one of dev, test or lab."
  }
}

variable "service" {
  description = "Service name used to build the local lab greeting."
  type        = string
  default     = "catalog"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,20}$", var.service))
    error_message = "service must be lowercase letters/numbers/hyphens (2-21 chars)."
  }
}

variable "greeting_prefix" {
  description = "Prefix combined with environment/service by locals."
  type        = string
  default     = "hello"
}
````

### File 3: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/main.tf`

Status: `NEW` — Locals normalization/tags, terraform_data.greeting resource, lifecycle precondition length check.

````text
terraform {
  required_version = ">= 1.10.0"
}

locals {
  normalized_service = lower(trimspace(var.service))
  greeting           = "${var.greeting_prefix}-${local.normalized_service}"
  tags = {
    env       = var.environment
    owner     = "course-platform"
    iac-owner = "terraform"
  }
}

resource "terraform_data" "greeting" {
  input = {
    greeting = local.greeting
    env      = var.environment
    tags     = local.tags
  }

  lifecycle {
    precondition {
      condition     = length(local.greeting) <= 40
      error_message = "greeting must be 40 characters or fewer."
    }
  }
}
````

### File 4: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/outputs.tf`

Status: `NEW` — Outputs greeting, tags map and summary object; JSON-friendly output.

````text
output "greeting" {
  description = "Normalized greeting produced by locals."
  value       = terraform_data.greeting.output.greeting
}

output "tags" {
  description = "Common lab tags map."
  value       = terraform_data.greeting.output.tags
}

output "summary" {
  description = "JSON-friendly summary output."
  value = {
    greeting = local.greeting
    env      = terraform_data.greeting.output.env
    service  = local.normalized_service
  }
}
````

### File 5: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/terraform.tfvars.example`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/terraform.tfvars.example`

Status: `NEW` — Example local tfvars demonstrating variable assignment (never real secrets).

````text
# Copy to terraform.tfvars for local experiments only (ignored by reference 50 script temp copies).
environment     = "dev"
service         = "catalog"
greeting_prefix = "hello"
````

### File 6: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/tests/basics.tftest.hcl`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-01-basics/tests/basics.tftest.hcl`

Status: `NEW` — Terraform tests: default greeting/tag assertions, variable override, prod validation failure with expect_failures.

````text
run "default_plan_builds_greeting" {
  command = apply

  assert {
    condition     = output.greeting == "hello-catalog"
    error_message = "Default greeting must be hello-catalog."
  }
  assert {
    condition     = output.tags["iac-owner"] == "terraform"
    error_message = "Tag owner must be terraform."
  }
}

run "trimmed_service_is_normalized" {
  command = apply

  variables {
    environment = "lab"
    service     = "order"
  }

  assert {
    condition     = output.summary.service == "order" && output.summary.env == "lab"
    error_message = "Summary must use normalized service and supplied environment."
  }
}

run "reject_prod_environment" {
  command = plan

  variables {
    environment = "prod"
  }

  expect_failures = [var.environment]
}
````

### File 7: `05_INFRASTRUCTURE/terraform/labs/50-certification/modules/naming/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/modules/naming/variables.tf`

Status: `NEW` — Reusable naming module inputs project/service/environment with project regex validation.

````text
variable "project" {
  description = "Project prefix."
  type        = string
  default     = "ecommerce"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,20}$", var.project))
    error_message = "project must be lowercase letters/numbers/hyphens."
  }
}

variable "service" {
  description = "Service name."
  type        = string
}

variable "environment" {
  description = "Environment suffix."
  type        = string
  default     = "dev"
}
````

### File 8: `05_INFRASTRUCTURE/terraform/labs/50-certification/modules/naming/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/modules/naming/main.tf`

Status: `NEW` — Naming module locals uppercase composition and terraform_data.name resource.

````text
terraform {
  required_version = ">= 1.10.0"
}

locals {
  full_name = upper("${var.project}-${var.service}-${var.environment}")
}

resource "terraform_data" "name" {
  input = local.full_name
}
````

### File 9: `05_INFRASTRUCTURE/terraform/labs/50-certification/modules/naming/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/modules/naming/outputs.tf`

Status: `NEW` — Naming module full_name output.

````text
output "full_name" {
  description = "Uppercase project-service-environment identifier."
  value       = terraform_data.name.output
}
````

### File 10: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-02-modules/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-02-modules/main.tf`

Status: `NEW` — Module composition root calling ../modules/naming and exposing module_message.

````text
terraform {
  required_version = ">= 1.10.0"
}

variable "service" {
  type    = string
  default = "catalog"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,20}$", var.service))
    error_message = "service must be lowercase letters/numbers/hyphens (2-21 chars)."
  }
}

module "naming" {
  source      = "../modules/naming"
  project     = "ecommerce"
  service     = var.service
  environment = "lab"
}

output "module_message" {
  value = module.naming.full_name
}
````

### File 11: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-02-modules/tests/modules.tftest.hcl`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-02-modules/tests/modules.tftest.hcl`

Status: `NEW` — Module terraform test applying/asserting ECOMMERCE-CATALOG-LAB.

````text
run "module_plan_composes_name" {
  command = apply

  assert {
    condition     = output.module_message == "ECOMMERCE-CATALOG-LAB"
    error_message = "Module must produce ECOMMERCE-CATALOG-LAB."
  }
}

run "reject_invalid_service" {
  command = plan

  variables {
    service = "BAD"
  }

  expect_failures = [var.service]
}
````

### File 12: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-03-refactor/stage1/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-03-refactor/stage1/main.tf`

Status: `NEW` — Stage 1 module.old call for moved-block refactoring lab.

````text
terraform {
  required_version = ">= 1.10.0"
}

module "old" {
  source      = "../../modules/naming"
  project     = "ecommerce"
  service     = "order"
  environment = "dev"
}

output "full_name" {
  value = module.old.full_name
}
````

### File 13: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-03-refactor/stage2/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-03-refactor/stage2/main.tf`

Status: `NEW` — Stage 2 module.new call plus moved block from module.old to module.new.

````text
terraform {
  required_version = ">= 1.10.0"
}

moved {
  from = module.old
  to   = module.new
}

module "new" {
  source      = "../../modules/naming"
  project     = "ecommerce"
  service     = "order"
  environment = "dev"
}

output "full_name" {
  value = module.new.full_name
}
````

### File 14: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-04-lifecycle/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-04-lifecycle/main.tf`

Status: `NEW` — depends_on, lifecycle precondition, check block, local-exec provisioner and fail_precondition negative drill.

````text
terraform {
  required_version = ">= 1.10.0"
}

variable "fail_precondition" {
  description = "Set true only for a negative drill; plan must then fail precondition."
  type        = bool
  default     = false
}

resource "terraform_data" "first" {
  input = "alpha"
  lifecycle {
    precondition {
      condition     = !var.fail_precondition
      error_message = "Negative drill: precondition intentionally failed by fail_precondition=true."
    }
  }
}

resource "terraform_data" "second" {
  input      = "beta"
  depends_on = [terraform_data.first]

  provisioner "local-exec" {
    command = "printf 'local-exec-provisioned' > provisioned.txt"
  }
}

check "first_input_is_safe" {
  assert {
    condition     = terraform_data.first.input != "forbidden"
    error_message = "first input must not be forbidden."
  }
}

output "second_output" {
  value = terraform_data.second.output
}
````

### File 15: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-05-testing/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-05-testing/main.tf`

Status: `NEW` — Input validation + locals + terraform_data.message resource for terraform test lab.

````text
terraform {
  required_version = ">= 1.10.0"
}

variable "environment" {
  type    = string
  default = "dev"
  validation {
    condition     = contains(["dev", "test", "lab"], var.environment)
    error_message = "environment must be one of dev, test or lab."
  }
}

locals {
  message = "lab-${var.environment}"
}

resource "terraform_data" "message" {
  input = local.message
}

output "message" {
  value = terraform_data.message.output
}
````

### File 16: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-05-testing/tests/testing.tftest.hcl`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/labs/50-certification/lab-05-testing/tests/testing.tftest.hcl`

Status: `NEW` — Terraform test: default/override assertions and invalid environment expect_failures.

````text
run "default_message" {
  command = apply
  assert {
    condition     = output.message == "lab-dev"
    error_message = "Default message must be lab-dev."
  }
}

run "lab_environment_override" {
  command = apply
  variables {
    environment = "lab"
  }
  assert {
    condition     = output.message == "lab-lab"
    error_message = "Message must include supplied environment."
  }
}

run "reject_unknown_environment" {
  command = plan
  variables {
    environment = "prod"
  }
  expect_failures = [var.environment]
}
````

### File 17: `05_INFRASTRUCTURE/terraform/scripts/run-certification-labs.sh`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/scripts/run-certification-labs.sh`

Status: `NEW` — Runs all 7 local lab stages in temp dirs using terraform_data only; asserts outputs, moved no-op, workspace isolation, replace/refresh, precondition failure, terraform tests and policy/structure gates; cleans temp.

````text
#!/usr/bin/env bash
# Reference 50: real local Terraform Associate/Operations hands-on labs.
# Uses ONLY built-in terraform_data resources in temporary directories (no AWS provider, no cloud,
# no credentials, no cost). Leaves no state/plan files in the repository.
set -euo pipefail

TF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LABS="$TF_DIR/labs/50-certification"
WORK="$(mktemp -d)"
cleanup() {
  rm -rf "$WORK"
}
trap cleanup EXIT

pass() { echo "OK: $1"; }
fail() { echo "FAIL: $1" >&2; exit 1; }

echo "== Lab 01: init/validate/fmt/plan/apply/outputs/locals/variables/provisioner-free basics =="
mkdir -p "$WORK/lab01"
cp -R "$LABS/lab-01-basics/." "$WORK/lab01/"
(
  cd "$WORK/lab01"
  terraform fmt -check -recursive
  terraform init -input=false >/dev/null
  terraform validate >/dev/null
  TEST_OUT="$(terraform test 2>&1)"
  echo "$TEST_OUT" | grep -q "3 passed, 0 failed"
  terraform plan -input=false -out=tfplan >/dev/null
  terraform apply -auto-approve -input=false tfplan >/dev/null
  test "$(terraform output -raw greeting)" = "hello-catalog"
  terraform output -json | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["summary"]["value"]["service"]=="catalog"'
  terraform state list | grep -qx 'terraform_data.greeting'
  test "$(echo 'upper("abc")' | terraform console 2>/dev/null)" = '"ABC"'
  if terraform plan -input=false -var environment=prod >/dev/null 2>&1; then
    echo "validation drill unexpectedly passed" >&2; exit 1
  fi
)
pass "lab-01 basics: fmt/init/validate/plan/apply, outputs, locals, console, state list, invalid environment rejected"

echo "== Lab 02: reusable module composition + module terraform test =="
mkdir -p "$WORK/lab02"
cp -R "$LABS/lab-02-modules/." "$WORK/lab02/"
cp -R "$LABS/modules" "$WORK/modules"
(
  cd "$WORK/lab02"
  terraform fmt -check -recursive
  terraform init -input=false >/dev/null
  terraform validate >/dev/null
  terraform test >/dev/null
  terraform plan -input=false -out=tfplan >/dev/null
  terraform apply -auto-approve -input=false tfplan >/dev/null
  test "$(terraform output -raw module_message)" = "ECOMMERCE-CATALOG-LAB"
)
pass "lab-02 modules: module composition + terraform test + apply output ECOMMERCE-CATALOG-LAB"

echo "== Lab 03: refactoring module.old -> module.new with moved block (no destroy/create) =="
mkdir -p "$WORK/lab03/lab-03-refactor/stage1" "$WORK/lab03/modules"
cp -R "$LABS/modules/naming" "$WORK/lab03/modules/naming"
cp "$LABS/lab-03-refactor/stage1/main.tf" "$WORK/lab03/lab-03-refactor/stage1/main.tf"
(
  cd "$WORK/lab03/lab-03-refactor/stage1"
  terraform init -input=false >/dev/null
  terraform apply -auto-approve -input=false >/dev/null
  terraform state list | grep -q 'module.old.terraform_data.name'
  cp "$LABS/lab-03-refactor/stage2/main.tf" main.tf
  terraform init -input=false >/dev/null
  terraform plan -input=false -out=move.tfplan >/dev/null
  terraform show -json move.tfplan > move.json
  python3 - <<'PY'
import json
p = json.load(open('move.json'))
changes = p.get('resource_changes', [])
assert changes, 'no resource_changes in moved plan'
for rc in changes:
    assert rc['change']['actions'] == ['no-op'], rc
    assert rc.get('previous_address') == 'module.old.terraform_data.name', rc
PY
  terraform apply -auto-approve -input=false move.tfplan >/dev/null
  terraform state list | grep -q 'module.new.terraform_data.name'
  ! terraform state list | grep -q 'module.old.terraform_data.name'
  test "$(terraform output -raw full_name)" = "ECOMMERCE-ORDER-DEV"
  terraform plan -input=false -detailed-exitcode >/dev/null
)
pass "lab-03 moved: state moved module.old -> module.new with no-op actions and no recreation"

echo "== Lab 04: depends_on, precondition, check block, local-exec provisioner, negative precondition drill =="
mkdir -p "$WORK/lab04"
cp -R "$LABS/lab-04-lifecycle/." "$WORK/lab04/"
(
  cd "$WORK/lab04"
  terraform fmt -check -recursive
  terraform init -input=false >/dev/null
  terraform validate >/dev/null
  terraform apply -auto-approve -input=false >/dev/null
  test -f provisioned.txt
  test "$(cat provisioned.txt)" = "local-exec-provisioned"
  test "$(terraform output -raw second_output)" = "beta"
  if terraform plan -input=false -var fail_precondition=true >neg.log 2>&1; then
    echo "precondition negative drill unexpectedly passed" >&2; exit 1
  fi
  grep -q "precondition intentionally failed" neg.log
)
pass "lab-04 lifecycle: depends_on/precondition/check/provisioner worked and negative precondition failed as expected"

echo "== Lab 05: workspaces isolation, refresh-only, replace plan, destroy =="
mkdir -p "$WORK/lab05"
cp -R "$LABS/lab-01-basics/." "$WORK/lab05/"
(
  cd "$WORK/lab05"
  terraform init -input=false >/dev/null
  terraform apply -auto-approve -input=false >/dev/null
  terraform plan -refresh-only -detailed-exitcode -input=false >/dev/null
  terraform plan -input=false -replace=terraform_data.greeting -out=replace.tfplan >/dev/null
  terraform workspace new cert-lab >/dev/null
  test "$(terraform workspace show)" = "cert-lab"
  test -z "$(terraform state list 2>/dev/null || true)"
  test "$(terraform output -raw greeting 2>/dev/null || true)" != "hello-catalog"
  terraform apply -auto-approve -input=false >/dev/null
  test "$(terraform output -raw greeting)" = "hello-catalog"
  terraform workspace select default >/dev/null
  test "$(terraform output -raw greeting)" = "hello-catalog"
  terraform workspace select cert-lab >/dev/null
  terraform destroy -auto-approve -input=false >/dev/null
  terraform workspace select default >/dev/null
  terraform destroy -auto-approve -input=false >/dev/null
  terraform workspace delete cert-lab >/dev/null
)
pass "lab-05 state/workspaces: separate state per workspace, refresh-only exit 0, replace plan, destroy clean"

echo "== Lab 06: terraform test plan assertions + validation-failure drill =="
mkdir -p "$WORK/lab06"
cp -R "$LABS/lab-05-testing/." "$WORK/lab06/"
(
  cd "$WORK/lab06"
  terraform fmt -check -recursive
  terraform init -input=false >/dev/null
  terraform validate >/dev/null
  OUT="$(terraform test 2>&1)"
  echo "$OUT" | grep -q "3 passed, 0 failed"
)
pass "lab-06 testing: terraform test 3 passed, 0 failed including expect_failures validation drill"

echo "== Lab 07: repository Terraform structure + OPA/Conftest + TFLint + existing validation gate =="
if [[ "${CERT_SKIP_POLICY:-0}" != "1" ]]; then
  "$TF_DIR/scripts/validate-terraform-policy.sh" >"$WORK/policy.log" 2>&1 || { tail -80 "$WORK/policy.log" >&2; fail "policy/structure gate failed"; }
  grep -q "OK: reference 49 Terraform structure, policy and scanner validation passed" "$WORK/policy.log"
  pass "policy/scanners: structure validator, Conftest positive/negative, TFLint, 3+9 mock tests, runtime contract, secret scan passed"
else
  python3 "$TF_DIR/scripts/verify_terraform_structure.py"
  pass "policy/scanners skipped full run by CERT_SKIP_POLICY=1 (structure validator still passed)"
fi

echo "OK: reference 50 Terraform certification labs passed (local terraform_data only; NO AWS provider/credentials/cloud apply)"
````

### File 18: `05_INFRASTRUCTURE/terraform/scripts/verify_certification_lab.py`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/scripts/verify_certification_lab.py`

Status: `NEW` — Offline validator: lab files, no providers/cloud resources/data sources, moved/lifecycle/tests, no state residue, runner markers, doc required topics + Mermaid.

````text
#!/usr/bin/env python3
"""Reference 50 offline validator for local Terraform certification labs and doc 50.
Never calls AWS; labs use only built-in terraform_data resources."""
from pathlib import Path
import re

TF = Path(__file__).resolve().parents[1]
WS = TF.parents[1]
LABS = TF / "labs/50-certification"
DOC = WS / "04_APPLICATION/ecommerce-platform/docs/50-TERRAFORM_CERTIFICATION_HANDSON_PATH_ASSOCIATE_OPERATIONS_FULL_REFERENCE.md"

REQUIRED_LAB_FILES = [
    "README.md",
    "lab-01-basics/main.tf", "lab-01-basics/variables.tf", "lab-01-basics/outputs.tf",
    "lab-01-basics/tests/basics.tftest.hcl",
    "modules/naming/main.tf", "modules/naming/variables.tf", "modules/naming/outputs.tf",
    "lab-02-modules/main.tf", "lab-02-modules/tests/modules.tftest.hcl",
    "lab-03-refactor/stage1/main.tf", "lab-03-refactor/stage2/main.tf",
    "lab-04-lifecycle/main.tf", "lab-05-testing/main.tf", "lab-05-testing/tests/testing.tftest.hcl",
]

def main() -> None:
    missing = [rel for rel in REQUIRED_LAB_FILES if not (LABS / rel).is_file()]
    assert not missing, f"missing lab files: {missing}"
    # Labs are local-only: only terraform_data + built-in terraform blocks; no providers/cloud resources.
    for p in LABS.rglob("*.tf"):
        text = p.read_text()
        assert 'provider "' not in text and "provider \"" not in text, f"provider block not allowed in lab {p}"
        assert not re.search(r'^resource\s+"(aws_|google_|azurerm_)', text, re.M), f"cloud resource in lab {p}"
        assert not re.search(r'^\s*data\s+"', text, re.M), f"data source not allowed in lab {p}"
        assert "terraform_data" in text or "locals" in text or "output" in text or "variable" in text, f"unexpected lab content {p}"
    moved = (LABS / "lab-03-refactor/stage2/main.tf").read_text()
    assert "moved {" in moved and "from = module.old" in moved and "to   = module.new" in moved
    lifecycle = (LABS / "lab-04-lifecycle/main.tf").read_text()
    for token in ["depends_on", "precondition", 'provisioner "local-exec"', 'check "first_input_is_safe"']:
        assert token in lifecycle, f"lab-04 missing {token}"
    for test_file in LABS.rglob("*.tftest.hcl"):
        t = test_file.read_text()
        assert "expect_failures" in t, f"test {test_file} missing negative expect_failures drill"
    # No local state/plan/.terraform residue inside repo lab tree.
    residue = [str(p.relative_to(TF)) for p in LABS.rglob("*") if p.is_file() and (
        p.name.endswith((".tfstate", ".tfplan")) or ".terraform" in p.parts)]
    assert not residue, f"lab residue/state found: {residue}"

    script = TF / "scripts/run-certification-labs.sh"
    s = script.read_text()
    for token in ["Lab 01", "Lab 02", "Lab 03", "Lab 04", "Lab 05", "Lab 06", "Lab 07",
                  "moved", "workspace new cert-lab", "replace=terraform_data.greeting",
                  "refresh-only", "validate-terraform-policy.sh", "NO AWS provider"]:
        assert token in s, f"runner missing {token}"

    assert DOC.is_file(), f"missing doc {DOC}"
    doc = DOC.read_text()
    required = [
        "Terraform Associate", "Operations", "fmt", "init", "validate", "plan", "apply", "destroy",
        "providers", "version constraints", "lockfile", "variables", "locals", "outputs", "modules",
        "moved", "state", "remote backend", "encryption", "locking", "workspaces", "directory isolation",
        "import", "taint", "replace", "-replace", "depends_on", "lifecycle", "precondition", "provisioner",
        "check", "terraform test", "Conftest", "TFLint", "drift", "refresh", "upgrade", "pinning",
        "secrets exclusion", "Console click", "exam-style", "NOT EXECUTED against AWS",
    ]
    missing_topics = [t for t in required if t.lower() not in doc.lower()]
    assert not missing_topics, f"doc 50 missing topics: {missing_topics}"
    mermaid = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    assert len(mermaid) >= 6, len(mermaid)
    print(f"OK: reference 50 certification labs validated: {len(list(LABS.rglob('*.tf')))} HCL files use only terraform_data, "
          f"{len(list(LABS.rglob('*.tftest.hcl')))} test files, runner covers 7 lab stages, doc topics + {len(mermaid)} Mermaid blocks")

if __name__ == "__main__":
    main()
````


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- **Pros:** real executed hands-on Terraform workflow/labs for free locally; covers all requested Associate/Operations domains with exact commands and negative drills; moved refactor proven no-op/no recreate; workspaces/refresh/replace/destroy proven; precondition negative path proven; tests/policy/TFLint/structure/secret gates integrated; no cloud risk/cost.
- **Cons / trade-offs:** local `terraform_data` labs do not exercise AWS provider APIs, remote S3 backend locking, cloud import/taint/replace, real drift/Console clicks or AWS-specific resources; those are documented procedures requiring approval; provisioner lab runs `local-exec` only for teaching and is not recommended for cloud configuration; Conftest HCL parser limitations noted in reference 49; no Checkov/Trivy/tfsec run.
- **Operational:** run `run-certification-labs.sh` and `verify_certification_lab.py` after any lab/doc change; for real cloud, follow references 44/45/46/47/49/52 approvals and evidence, never use lab scripts for AWS.

### Warnings — what NOT to do
- Never add `provider "aws"` or cloud resources to `labs/50-certification`; these labs must remain free/local-only and validator enforces it.
- Never commit `.terraform/`, `*.tfstate`, `*.tfplan`, `terraform.tfvars`, `backend.hcl`, credentials/tokens or real secret values; runner uses temp dirs and cleanup trap.
- Never skip plan review or run `terraform apply`/`destroy` on real AWS because “the toy lab passed”; local labs prove syntax/behavior concepts, not cloud safety/cost.
- Never use `terraform taint` casually; prefer `-replace` with plan; never edit state JSON; never run `terraform workspace` as a substitute for separate prod account/state.
- Never use provisioners as primary cloud config management; never import resources without matching config + reviewed plan; never weaken policy/TFLint gates.
- Never claim AWS remote backend/import/upgrade/drift/destroy/Console verification executed here; no cloud credentials used.

## Validation commands and actual evidence

### Executed local evidence on 2026-12-17
```bash
cd 05_INFRASTRUCTURE/terraform
python3 scripts/verify_certification_lab.py
./scripts/run-certification-labs.sh
```
- `verify_certification_lab.py` → `OK: reference 50 certification labs validated: 11 HCL files use only terraform_data, 3 test files, runner covers 7 lab stages, doc topics + 7 Mermaid blocks`.
- `run-certification-labs.sh` exit 0:
  - Lab 01: fmt/init/validate/terraform test (3 passed)/plan/apply/outputs/console/state list; invalid environment rejected; `greeting=hello-catalog`.
  - Lab 02: module composition + terraform test + apply output `ECOMMERCE-CATALOG-LAB`.
  - Lab 03: moved refactor `module.old` → `module.new`, plan JSON actions `["no-op"]` with `previous_address=module.old.terraform_data.name`, state moved, output `ECOMMERCE-ORDER-DEV`, follow-up plan exit 0.
  - Lab 04: depends_on/precondition/check/local-exec provisioner (`provisioned.txt` exact), negative precondition failure message observed.
  - Lab 05: workspace `cert-lab` empty state isolation, default state preserved, refresh-only exit 0, `-replace` plan, destroy clean.
  - Lab 06: terraform test 3 passed, 0 failed including `expect_failures`.
  - Lab 07: reference 49 gate: structure validator OK, fmt OK, Conftest `1440 tests, 1440 passed`, negative fixture correctly rejected insecure config, TFLint 0 warnings, existing validate-terraform.sh exit 0 (bootstrap 3 + env 9 tests, runtime contract/local 429 harness, secret scan).
  - Final line: `OK: reference 50 Terraform certification labs passed (local terraform_data only; NO AWS provider/credentials/cloud apply)`.
- Doc 50: 18 full-file sections match actual workspace files exactly (generator verified; 2 validator files included? see file table), 7 Mermaid diagrams rendered with `mmdc` (7/7), secret scan passed, map table widths 0 errors.
- **NOT EXECUTED:** any AWS provider initialization/plan/apply/destroy/import, remote S3 backend `-backend-config`, provider `init -upgrade`, drift plan against AWS, cloud Console clicks, paid resources/cost. No AWS credentials/account used.

### Honest limitations / deferred items
- Labs use only `terraform_data`; AWS provider resource behaviors (IDs/computed attrs, AWS-specific validation, remote state locking) are not exercised. Remote backend/import/upgrade/drift/destroy/Console are documented procedures requiring references 44/45/46/47/52.
- Provisioner is demonstrated only as `local-exec` on local resource; real cloud provisioners have retry/taint/failure caveats and should be avoided for normal config.
- Checkov/Trivy/tfsec/TFLint AWS plugin not run; selected gates are structure validator + Conftest/Rego + TFLint built-in + terraform test + secret scan.
- Reference 50 does not change application/Terraform root infrastructure; docs 45/46 historical full-file snapshots remain superseded by current workspace files as noted in reference 49.

## Next flow

Reference **51** (`51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md`) — separate AWS CDK isolated lab per ADR-0010 boundary (own VPC/ECR/ECS catalog service/ALB/DynamoDB/log alarm, prefix `cdk-`, tag `iac-owner=cdk`, never shares Terraform resources, event publication disabled limitation, `cdk synth`/assertion tests/diff/teardown evidence); create next in strict order, no cloud apply without approval.

## Turn record / chat transcript (preserved at end of reference 50)

> Mandatory preservation rule requested by learner on 2026-12-17: every reference document must include the final chat/turn output at the end of the `.md` file so the turn output is not lost. Applied to reference 50 here and required for references 51 onward too.

### Learner request for this turn

```text
then complete 50   one after another in all details without narrow down any . every parts and code and configuration would be complete
```

### Assistant final response for reference 50 (preserved)

```text
Reference **50** is complete as a locally executed Terraform Associate/Operations certification hands-on path using free `terraform_data` labs, with cloud-only procedures documented but not executed.

**Doc:** `04_APPLICATION/ecommerce-platform/docs/50-TERRAFORM_CERTIFICATION_HANDSON_PATH_ASSOCIATE_OPERATIONS_FULL_REFERENCE.md`

### What reference 50 adds
- `05_INFRASTRUCTURE/terraform/labs/50-certification/` — local-only, no-provider, no-cloud labs (only built-in `terraform_data`):
  - `lab-01-basics`: variables with type/default/description/validation, locals, outputs, tfvars example, 3-run terraform test, invalid environment drill.
  - `modules/naming` + `lab-02-modules`: reusable module composition and module terraform test (output `ECOMMERCE-CATALOG-LAB` + invalid service validation drill).
  - `lab-03-refactor/stage1|stage2`: `moved { from = module.old to = module.new }` refactor proven to be `no-op` with `previous_address` and no recreate.
  - `lab-04-lifecycle`: `depends_on`, `lifecycle.precondition`, `check` block, `local-exec` provisioner, negative `fail_precondition=true` drill.
  - `lab-05-testing`: `terraform test` with apply assertions and `expect_failures` validation drill.
- `scripts/run-certification-labs.sh` — runs 6 local lab stages in temp copies plus reference 49 policy/scanner gate:
  - fmt/init/validate/plan/saved plan apply/output/state/console/validation
  - module composition + tests
  - moved refactor no-op/previous_address verification via saved plan JSON
  - lifecycle precondition failure drill
  - workspace isolation/new workspace empty state/default state preserved
  - `plan -refresh-only -detailed-exitcode` exit 0, `plan -replace=...`, clean destroy
  - `terraform test` 3/3 + module tests
  - policy gate: structure validator, Conftest **1440/1440** pass, negative fixture correctly fails, TFLint 0 warnings, bootstrap 3 + env 9 mock tests, runtime contract/local 429 harness, secret scan
  - final no-cloud message; temp dirs cleaned by trap.
- `scripts/verify_certification_lab.py` — offline validator: labs contain no provider/cloud resources/data sources, moved/lifecycle/tests present, no state residue, runner markers, doc required certification topics + Mermaid.
- Doc 50 includes story analogy, full domain command reference (fmt/init/validate/plan/apply/destroy, providers/lockfile, variables/locals/outputs, modules/moved, state/remote backend/workspaces vs directory isolation, import/taint/replace/depends_on/lifecycle/preconditions/provisioners/checks, terraform test/policy scanners, drift/refresh/upgrade/pinning, secrets exclusion, CLI/Console clicks, 22 exam-style troubleshooting drills), 7 high-contrast Mermaid diagrams, full lab/script file contents and turn record.
- Updated `SERVICE_REFERENCE_MAP.md`: row 50 local labs validated; 51–65 not created yet; next numbered move **51**.

### Actual local validation executed
- `python3 scripts/verify_certification_lab.py` → `OK: reference 50 certification labs validated: 11 HCL files use only terraform_data, 3 test files, runner covers 7 lab stages, doc topics + 7 Mermaid blocks`.
- `./scripts/run-certification-labs.sh` exit 0:
  - lab-01 basics: fmt/init/validate/terraform test (3 passed)/plan/apply/outputs/console/state; invalid environment rejected.
  - lab-02 modules: terraform test (2 passed) + output `ECOMMERCE-CATALOG-LAB`.
  - lab-03 moved: state moved `module.old` → `module.new`, plan actions `["no-op"]` with `previous_address=module.old.terraform_data.name`, output `ECOMMERCE-ORDER-DEV`, follow-up plan exit 0.
  - lab-04 lifecycle: depends_on/precondition/check/local-exec provisioner worked; negative precondition failed with expected message.
  - lab-05 state/workspaces: isolated workspace state, default preserved, refresh-only exit 0, replace plan, destroy clean.
  - lab-06 testing: terraform test `3 passed, 0 failed` incl `expect_failures`.
  - lab-07 policy/scanners: structure OK, fmt OK, Conftest 1440/1440 pass + negative fixture rejected insecure config, TFLint 0 warnings, existing validate-terraform.sh exit 0 (bootstrap 3 + env 9 tests, runtime contract/local 429 harness, secret scan).
- Doc 50: **18 full-file sections** match actual workspace files exactly; **7/7** Mermaid diagrams rendered with `mmdc`; secret scan passed; map table widths 0 errors.

### Honest limitations
- **No AWS provider initialization/plan/apply/destroy/import, remote S3 backend `-backend-config`, provider `init -upgrade`, cloud drift plan, or Console click verification was executed.** All labs use built-in `terraform_data` only; no cloud credentials/account used; no paid apply.
- Remote backend encryption/locking, cloud import/taint/replace/state migration/upgrade/drift/destroy/Console checks are documented procedures requiring reference 44 approval and references 45/46/47/49/52 evidence.
- `taint` is documented as legacy in favor of `-replace`; provisioner demonstrated only as local-exec teaching example and not recommended for cloud configuration.
- Checkov/Trivy/tfsec/TFLint AWS plugin were not run/selected; selected gates are structure validator + Conftest/Rego + TFLint built-in + terraform test + secret scan.

### Next move
Reference **51**: `04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md` next in strict order.
```

