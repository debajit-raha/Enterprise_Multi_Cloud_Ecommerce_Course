# 52 — Environment Lifecycle: Check, Plan, Up, Status, Logs, Test, Down and Residual-Check Full Reference

> **Reference order:** numbered reference `52` in strict canonical order after reference `51` and optional non-numbered extension reference `51A`.
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md`
> **Service/scope:** Cross-platform environment lifecycle controller under `06_OPERATIONS/environment-lifecycle/` implementing the design contract in `06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md`.
> **Commands:** `env check`, `env plan`, `env up`, `env status`, `env logs`, `env test`, `env down`, `env residual-check`.
> **Environments:** allowlisted `local-demo` (loopback-only synthetic probe, executable locally) and `aws-dev` (disposable documented Terraform runtime root, fail-closed cloud guards; **NOT EXECUTED** against AWS).
> **Document status:** **IMPLEMENTED AND VALIDATED LOCALLY/OFFLINE ON 2026-12-18.** Local `local-demo` lifecycle and guard/refusal paths were executed in a temporary state root; cloud `aws-dev` paths were validated only through guards, no-tool fail-closed tests and mocked unit tests. Real AWS actions are **NOT EXECUTED**.
> **Applied in actual repository:** **LOCAL CONTROLLER/WRAPPERS/POLICY/PROBE/TESTS/SCRIPTS/README/DOC CREATED AND LOCALLY VALIDATED; NO AWS ACCOUNT, CREDENTIALS OR AWS CLI V2 USED; NO CLOUD RESOURCE CREATED OR DESTROYED.**
> **Predecessor references:** `51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md` (ADR-0010) and optional `51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md` (ADR-0011).
> **Canonical successor in numbered queue:** `53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md` (reference `53`).
> **Design contract:** `06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md` (command interface, `down` safety, persistence profiles, recreate).

## Clear classification

- **IMPLEMENTED AND EXECUTED LOCALLY IN THIS SLICE:**
  - Cross-platform Python 3.10+ lifecycle core `06_OPERATIONS/environment-lifecycle/lifecycle.py` with every contract command: `check`, `plan`, `up`, `status`, `logs`, `test`, `down`, `residual-check`.
  - Thin platform wrappers around the same core: macOS/Linux `bin/env`, Windows CMD `bin/env.cmd`, PowerShell `bin/env.ps1`.
  - Declarative policy `lifecycle_policy.json`: only `local-demo` and `aws-dev` are allowlisted; refused names `prod`, `production`, `shared`, `platform`, `default`, `unknown` and fragments `prod`/`shared`; persistence profiles `ephemeral-demo` and local-only `retain-demo-data` allowed, `production` disallowed; cloud profile allowlist only `ephemeral-demo`; 5 local residual rows and 18 cloud residual categories with 30 allowlisted read-only AWS commands.
  - Loopback-only synthetic HTTP probe `probe_server.py` (binds `127.0.0.1`; `/health/live`, `/health/ready`, `/api/info`, `/api/synthetic`, JSON `404`, writes return `405`) used to prove real process start/stop, health checks, logs, evidence, persistence and recreate without Docker or any cloud API.
  - Local `local-demo` process lifecycle: plan preview, typed environment confirmation `--confirm local-demo`, probe start with per-instance ownership token, health/smoke checks, JSON log tail, test suites (`smoke`, `unit`, `contract`, `integration`, `all`), residual report, owned-PID/token verification before signaling, disposable runtime removal for `ephemeral-demo`, snapshot move to `retained-data/<timestamp>/` for `retain-demo-data`, evidence/state-ledger preservation, and up-again/recreate from committed files.
  - State-root safety guards (protected source/IaC/policy/evidence paths, workspace root and home refused, atomic JSON writes with `0600`) and corrupt/stale-state fail-closed behavior; an unverified live PID is never signaled.
  - Cloud `aws-dev` implementation behind fail-closed guards: `ALLOW_CLOUD_READ=1` or `--cloud-read` for read paths, `ALLOW_CLOUD_LIFECYCLE=1` for writes, expected 12-digit non-root AWS account via `LIFECYCLE_EXPECTED_ACCOUNT_ID`/`--expected-account`, future `LIFECYCLE_EXPIRY`/`--expiry`, approved `AWS_PROFILE`, `backend.hcl` validation for `env/aws-dev/terraform.tfstate`, reviewed saved Terraform plan (`init`/`plan`/`show` then typed confirmation then `apply` of that saved plan), output/SHA-256 evidence, read-only status/logs/residual discovery, and destruction of only that environment's state while preserving source, IaC, evidence and remote state backend.
  - 28 offline tests in `tests/test_lifecycle.py` covering full local lifecycle/recreate, `retain-demo-data`, corrupt/stale state, unverified PID protection, refusals, cloud guards/no-tool fail-closed, pure helper functions, mocked cloud `plan`/`up`/`down`/`smoke`/`residual`/`status`/`logs`, wrappers, syntax and secret/marker scan.
  - Offline guards: `scripts/scan_project.py`, `scripts/verify_reference_52.py`, `scripts/run-local-validation.sh` (temporary state root only, no AWS/Terraform cloud calls), `README.md`, and this full reference with exact full-file sections and 10 numbered high-contrast Mermaid diagrams.
- **DOCUMENTED PROCEDURES — NOT EXECUTED AGAINST AWS (cloud-only, require separate explicit approval):**
  - Any `aws-dev` live command (`check` requiring STS caller identity, `plan`, `up`, `status`, `logs`, `test --suite smoke` against cloud endpoints, cloud `down`, and cloud `residual-check`) is **NOT EXECUTED** in this turn.
  - No AWS CLI v2, `AWS_PROFILE`, credentials, account ID or Terraform cloud `init`/`plan`/`apply`/`destroy` was used. The local environment does not have the `aws` CLI installed; fail-closed tests confirmed the controller exits before any AWS call.
  - Therefore no claim is made about cloud deployment, managed data retention/restore, live JWT/429/WAF behavior, alarms, CloudWatch log retrieval, tagged inventory completeness, ECR image state or billing settlement.
- **BRUTAL HONESTY — WHAT THIS SLICE DOES NOT PROVE:**
  - `local-demo` is a synthetic loopback process and local files only. It proves lifecycle control/safety mechanics, not the ecommerce application runtime or any AWS architecture.
  - `aws-dev` cloud code paths are implemented and importable/tested with mocks; mocked tests are not cloud proof. Real cloud actions remain blocked behind explicit account/region/budget/profile/expiry approval and a reviewed Terraform plan.
  - Residual checks are a teaching guardrail, **not proof of zero cost**. AWS billing/usage reports can lag (policy states `24` hours); provider charges can persist until every residual is removed. No command claims zero cost.
  - `aws kms list-keys --region {region} --output json` in policy is intentionally account-wide and read-only; it can list unrelated/AWS-managed keys and is not an ownership filter. `confluent-cloud`, `ci-caches` and `saas-trials` have no AWS discovery command and are always reported `MANUAL_REVIEW`.
  - Windows `env.cmd` and `pwsh` (`env.ps1`) wrappers were inspected but not executed because `pwsh` is unavailable on this macOS host; `bash -n` validated the POSIX wrapper and shell runner.
  - `production` persistence profile and production/shared/unknown environments are always refused; this workflow is not a production operations tool.
- **Removed files:** None.

## Start here

**Story in plain words (the school theatre stage and the borrowed lab bay):** Imagine a school with two bookable spaces. The first is a **small stage in the classroom** (`local-demo`): the stage manager can open the curtain (`up`), check that the lights and fake props respond (`smoke`), read the stage log (`logs`), check the room (`status`), sweep up after class (`down`), and set the stage again from the same script (`up` again). Nothing leaves the classroom; the fake props are clearly labelled synthetic.

The second space is a **borrowed industrial lab bay across town** (`aws-dev`). The school has written a complete opening checklist, keycard rules and a closing checklist, but **has not actually travelled there yet** (`NOT EXECUTED`). Before entering, three adult signatures are checked: the bay number must match an approved 12-digit account, a future clean-up date must be written down, and an approved keycard (`AWS_PROFILE`) plus the locked state cupboard key (`backend.hcl` matching `env/aws-dev/terraform.tfstate`) must be present. Reading the clipboard requires `ALLOW_CLOUD_READ=1`; actually turning on or shutting down equipment requires `ALLOW_CLOUD_LIFECYCLE=1`. If any guard is missing, the door stays locked.

The **stage manager's most dangerous moment** is closing the stage (`down`). The controller first prints the exact stop/destroy plan, showing which props are owned and which things must remain untouched (the source code, IaC, lifecycle policy, evidence recordings, and the remote Terraform state backend). It asks the human to type the environment name (`--confirm local-demo` or `--confirm aws-dev`). For the local stage, it verifies that a recorded process ID really belongs to this probe instance (its command line contains `probe_server.py`, `--instance-token`, and the stored token) before stopping anything. Then it either deletes disposable runtime logs/data (`ephemeral-demo`) or moves synthetic data into a timestamped `retained-data/` shelf (`retain-demo-data`) for a deliberate later restore. Finally it writes a residual report naming the owner, expected billing impact and manual action.

**The receipt is not a certificate of zero spend.** After the borrowed lab is closed, the controller runs read-only discovery over 18 categories (ECS, load balancers, NAT/EIPs, RDS/Aurora/snapshots/backups, DynamoDB/PITR/backups, S3/versions, ECR, CloudWatch logs/metrics/alarms/dashboards/budgets, KMS keys/aliases, Secrets Manager, Route 53/ACM, API Gateway/VPC Links, ENIs/SGs/VPC endpoints, Confluent Cloud manual review, Flink, HashiCorp/EKS/OpenShift/EC2 labs, CI caches manual review, SaaS trials manual review). Billing lag (`24` hours in policy) means a clean-looking report never proves zero cost. Deletion windows, snapshots, archived object versions, retained logs, images and external SaaS subscriptions can continue to bill.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Explicitly named rooms only | `-e/--environment` allowlist `local-demo` or `aws-dev` | Prevents accidental control of an unintended environment. | A typo or implicit default could touch the wrong stack. |
| "Closed for renovation" signs | Refused names `prod`, `production`, `shared`, `platform`, `default`, `unknown` and fragments `prod`/`shared` | Fails closed before any action (exit `3`). | Production or shared infrastructure could be destroyed. |
| Classroom stage with fake props | `local-demo` loopback synthetic probe on `127.0.0.1` | Exercises real process/log/health/down/recreate mechanics with no cloud account. | Visual-only tooling that never starts/stops anything real. |
| Borrowed lab bay behind three signatures | `aws-dev` guards: account ID, expiry date, approved profile, `backend.hcl` | Guarantees a human approved account/region/budget/cleanup date before cloud calls. | Surprise spend, wrong-account blast radius, stale credentials. |
| "Read clipboard" vs "turn on equipment" badges | `ALLOW_CLOUD_READ=1` and `ALLOW_CLOUD_LIFECYCLE=1` | Separates read-only checks from mutating `up`/`down`. | Read-only inspection accidentally mutates infrastructure. |
| Stage manager checks actor badge before stopping | PID command-line + instance token ownership check | Never signals an unrelated live PID from corrupt/stale state. | Killing an unrelated process on the host. |
| Clean-up plan and typed signature | Preview + `--confirm <environment>` typed confirmation | Forces review immediately before mutation; wrong confirmation exits `6`. | Blind destroy of resources or data. |
| Two storage policies | `ephemeral-demo` delete vs `retain-demo-data` snapshot; `production` refused | Makes data disposal explicit and supports deliberate recreate. | Accidental data loss or leaking retained data unknowingly. |
| Keep the script and the recording | Preserve source, IaC, policy, `evidence/`, state ledger and remote state backend | Allows repeatable recreate/audit while still deleting disposable resources. | Losing the ability to rebuild or prove what happened. |
| Sweep the bay, then read the meter later | Read-only residual report + billing lag disclosure | Lists leftover owner/billing/manual action and never claims zero cost. | Residual snapshots/logs/IPs continue billing silently. |
| Local rehearsal, not the real show | Local lifecycle executed; cloud actions NOT EXECUTED | Records exact truth and keeps cloud behind approval. | Fake cloud evidence and unsafe real-world claims. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Read `06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md`, `06_OPERATIONS/environment-lifecycle/README.md`, `lifecycle_policy.json` and this document. Confirm only `local-demo` and `aws-dev` are allowlisted. | Establishes safety contract, refusals, persistence and evidence rules before running anything. | Policy lists exactly two allowed environments, `production` profile `allowed=false`, `billing_lag_hours=24`, 18 cloud residual categories, 5 local rows. |
| 2 | `cd 06_OPERATIONS/environment-lifecycle && ./scripts/run-local-validation.sh` (or follow the individual commands below). | One reproducible offline run proves syntax, scan, tests, local lifecycle, refusals, guards and doc validation. | Exit 0; every numbered step prints pass; temp state root removed; no probe running; **no AWS/Terraform cloud call**. |
| 3 | `./bin/env check -e local-demo` with `ECOMMERCE_LIFECYCLE_STATE_ROOT=<temp-dir>` optional. | Read-only tool/policy/state-root/port/boundary check. | Python >= 3.10, probe script present, state root writable, local port free, cloud boundary statement; exit 0. |
| 4 | `./bin/env plan -e local-demo --port <free-port>` then `./bin/env up -e local-demo --confirm local-demo --port <free-port>`. | Shows exact loopback plan, asks typed confirmation, starts probe, runs smoke and saves evidence. | Plan printed; probe listening only on `127.0.0.1`; `/health/live`, `/health/ready`, `/api/info`, `/api/synthetic`, JSON `404` pass; `up-<stamp>.json` written. |
| 5 | `./bin/env status -e local-demo`, `./bin/env logs -e local-demo --lines 10`, `./bin/env test -e local-demo --suite integration` and `./bin/env residual-check -e local-demo`. | Verifies ledger/health, log tail, contract+smoke suite and residual row shape while up. | Status shows owned probe alive; logs are JSON lines; `integration` runs `contract` + `smoke`; residual rows show owner/billing/manual action and "zero provider cost is NOT claimed". |
| 6 | `./bin/env down -e local-demo --confirm local-demo` then `status`, `residual-check --no-save`. | Demonstrates preview, typed confirmation, safe owned-process stop, disposable runtime deletion and evidence preservation. | `runtime/` absent; evidence and `lifecycle-state.json` retained; downs evidence saved; probe process gone; residual shows evidence `FOUND`, other rows `CLEAN`. |
| 7 | `./bin/env up -e local-demo --confirm local-demo --port <free-port>` and `down` again. | Proves repeatable recreate from committed files with a fresh runtime. | New PID/evidence files; smoke passes again; clean stop; no `.lifecycle` residue in project when using temp state root. |
| 8 | `./bin/env up -e local-demo --persistence retain-demo-data --confirm local-demo --port <free-port>`, write a synthetic file under `runtime/data/`, then `./bin/env down -e local-demo --persistence retain-demo-data --confirm local-demo`. | Proves explicit retention path and fresh runtime on later `up`. | `runtime/` absent after down; `retained-data/<timestamp>/` contains synthetic file; residual reports retained snapshot `FOUND`; next `up` starts fresh. |
| 9 | Try `./bin/env plan -e production` and `env -u ALLOW_CLOUD_READ -u ALLOW_CLOUD_LIFECYCLE -u LIFECYCLE_EXPECTED_ACCOUNT_ID -u LIFECYCLE_EXPIRY ./bin/env plan -e aws-dev`. | Proves refusal and fail-closed cloud guard before any AWS call. | Production exits `3` with explicit refusal; unguarded cloud plan exits `4` with read-guard message; no cloud state or AWS call. |
| 10 | `python3 -m unittest discover -s tests -p 'test_*.py'`, `python3 scripts/scan_project.py .`, `python3 scripts/verify_reference_52.py`. | Reproduces full offline test, secret scan and exact doc/map validation. | 28 tests OK; scanner clean; validator confirms exact sections, diagrams, policy invariants, map row `52`, pointer `53`, table widths 0 errors. |
| 11 | Render the 10 Mermaid diagrams with `/opt/homebrew/bin/mmdc` to a temp dir. | Proves every diagram is valid, high-contrast Mermaid. | 10/10 rendered without parse errors; temp output removed. |
| 12 | **Cloud-only, NOT EXECUTED:** obtain recorded approval for account, region, budget, profile and future expiry; run guarded read paths, then guarded `up`/`down` per the cloud procedure section. | Preserves explicit human approval and reviewed Terraform plans before any real cloud mutation. | Only after real output exists may cloud-applied claims be recorded; otherwise leave **NOT EXECUTED**. |
| 13 | Preserve this doc's final turn record and map row `52`; continue strict order at reference `53`. | Prevents lost evidence, pointer drift and out-of-order references. | Map canonical pointer `53`; row `52` present; prior rows `51`/`51A` preserved. |

### Verification and validation checklist (actually executed for reference 52)

```bash
cd 06_OPERATIONS/environment-lifecycle
python3 -m py_compile lifecycle.py probe_server.py tests/test_lifecycle.py \
  scripts/scan_project.py scripts/verify_reference_52.py
bash -n bin/env scripts/run-local-validation.sh
python3 scripts/scan_project.py .
python3 -m unittest discover -s tests -p 'test_*.py'
./scripts/run-local-validation.sh
python3 scripts/verify_reference_52.py
```

**Honest status:** all steps above were executed locally with Python 3.12.12, GNU bash 5.3.3 and Terraform 1.17.2 present (Terraform was **not** invoked against any cloud backend). The `aws` CLI and `pwsh` are absent on this host. **NO AWS credentials, account, `AWS_PROFILE` or cloud CLI calls were used; NO cloud Terraform `plan`/`apply`/`destroy`, live cloud smoke/logs/inventory/residual-check or image/DB/Kafka operations were executed; no cloud resource or cost was created.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 52.1 — Full lifecycle command map from check to recreate

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    L1["1. env check -e local-demo<br/>read-only tools, state root, port, boundary"]:::step
    L2["2. env plan -e local-demo<br/>show loopback probe plan and persistence"]:::step
    L3["3. env up -e local-demo --confirm local-demo<br/>typed confirm, start probe, smoke, save evidence"]:::security
    L4["4. env status and logs<br/>ledger, owned probe, health, JSON log tail"]:::step
    L5["5. env test --suite smoke or contract or integration<br/>contract plus smoke, evidence saved"]:::verify
    L6["6. env residual-check<br/>probe-process, runtime-data, retained-data, evidence, temp-files"]:::data
    L7["7. env down -e local-demo --confirm local-demo<br/>show stop plan, typed confirm, stop owned probe"]:::security
    L8["8. ephemeral-demo deletes runtime<br/>retain-demo-data moves data to retained-data timestamp"]:::data
    L9["9. Keep evidence and lifecycle ledger<br/>source, IaC and policy never touched"]:::verify
    L10["10. env up again from committed files<br/>fresh runtime and new PID; local only"]:::warn
    L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7 --> L8 --> L9 --> L10
```

### Diagram 52.2 — Environment allowlist, refusals and cloud guard gate

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    G1["1. Explicit -e or --environment required<br/>no implicit default environment"]:::step
    G2["2. Refused names and fragments<br/>prod, production, shared, platform, default, unknown"]:::warn
    G3["3. Refusal exit 3 before any action<br/>no state or cloud call created"]:::warn
    G4["4. local-demo allowed<br/>loopback probe only, no cloud API"]:::data
    G5["5. aws-dev allowed<br/>cloud target, fail-closed preflight"]:::security
    G6["6. Read guard ALLOW_CLOUD_READ=1 or --cloud-read<br/>Write guard ALLOW_CLOUD_LIFECYCLE=1"]:::security
    G7["7. Expected 12-digit non-root account via<br/>LIFECYCLE_EXPECTED_ACCOUNT_ID and live STS match"]:::security
    G8["8. Future LIFECYCLE_EXPIRY, approved AWS_PROFILE,<br/>tools present, backend.hcl key env/aws-dev/terraform.tfstate"]:::verify
    G9["9. Guard failure exit 4 before AWS call<br/>no cloud state directory created"]:::warn
    G10["10. Guarded cloud flow is documented and mocked only<br/>NOT EXECUTED against real AWS"]:::warn
    G1 --> G2
    G2 --> G3
    G1 --> G4
    G1 --> G5
    G5 --> G6 --> G7 --> G8 --> G10
    G6 --> G9
    G7 --> G9
    G8 --> G9
```

### Diagram 52.3 — Persistence profiles and recreate decision path

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    P1["1. env down asks which persistence profile applies"]:::step
    P2["2. production profile is always refused"]:::warn
    P3["3. ephemeral-demo allowed for local-demo and aws-dev"]:::data
    P4["4. retain-demo-data is local_only true"]:::security
    P5["5. Cloud request with retain-demo-data is refused exit 3"]:::warn
    P6["6. Local ephemeral-demo removes runtime directory"]:::data
    P7["7. Local retain-demo-data moves runtime into retained-data timestamp"]:::data
    P8["8. Evidence, ledger, source and IaC are always preserved"]:::verify
    P9["9. Next env up starts fresh runtime and new ownership token"]:::step
    P10["10. Restoring retained data is an explicit manual operation"]:::security
    P1 --> P2
    P1 --> P3
    P1 --> P4
    P4 --> P5
    P3 --> P6
    P4 --> P7
    P6 --> P8
    P7 --> P8
    P8 --> P9 --> P10
```

### Diagram 52.4 — Local typed down sequence and owned-process verification

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    D1["1. env down -e local-demo previews the stop and cleanup plan"]:::step
    D2["2. require_typed_confirmation expects local-demo"]:::security
    D3["3. Wrong or missing confirmation exits 6 before mutation"]:::warn
    D4["4. Read lifecycle-state.json and validate schema and ownership token"]:::security
    D5["5. probe_is_owned checks cmdline contains probe_server.py"]:::security
    D6["6. probe_is_owned checks --instance-token and stored token match"]:::security
    D7["7. Unverified live PID is never signalled, exit 5"]:::warn
    D8["8. Owned probe receives stop signal and exits cleanly"]:::data
    D9["9. Apply ephemeral delete or retain snapshot cleanup"]:::data
    D10["10. Save down evidence, residual report and preserved ledger"]:::verify
    D1 --> D2 --> D3
    D2 --> D4 --> D5 --> D6
    D6 --> D7
    D6 --> D8 --> D9 --> D10
```

### Diagram 52.5 — Cloud aws-dev guard layers fail closed before AWS calls

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    Q1["1. Cloud command resolves allowlisted aws-dev only"]:::step
    Q2["2. Read needs ALLOW_CLOUD_READ=1 or --cloud-read"]:::security
    Q3["3. Mutation needs ALLOW_CLOUD_LIFECYCLE=1"]:::security
    Q4["4. Missing guard exits 4 before any AWS call"]:::warn
    Q5["5. Validate LIFECYCLE_EXPECTED_ACCOUNT_ID as 12 digits"]:::security
    Q6["6. Validate future LIFECYCLE_EXPIRY date"]:::security
    Q7["7. Validate approved AWS_PROFILE is not root or disallowed"]:::security
    Q8["8. Validate backend.hcl state key env/aws-dev/terraform.tfstate"]:::verify
    Q9["9. Live STS caller identity must match account and non-root ARN"]:::security
    Q10["10. All cloud branches remain NOT EXECUTED in this turn"]:::warn
    Q1 --> Q2 --> Q3 --> Q4
    Q3 --> Q5 --> Q6 --> Q7 --> Q8 --> Q9 --> Q10
```

### Diagram 52.6 — Guarded cloud up reviewed-plan sequence

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    U1["1. env up -e aws-dev starts behind read and lifecycle guards"]:::security
    U2["2. Preflight verifies tools, account, expiry, profile and backend"]:::verify
    U3["3. terraform init and terraform plan write a saved plan file mode 0600"]:::data
    U4["4. terraform show summarizes the saved plan for human review"]:::step
    U5["5. Typed confirmation aws-dev is required after review"]:::security
    U6["6. Wrong confirmation exits 6 and leaves plan unapplied"]:::warn
    U7["7. terraform apply targets only the reviewed saved plan path"]:::security
    U8["8. Plan file is removed and apply output plus SHA-256 saved as evidence"]:::verify
    U9["9. Terraform outputs and HTTP smoke checks are captured when approved"]:::data
    U10["10. NOT EXECUTED: no cloud up, smoke or resource creation happened"]:::warn
    U1 --> U2 --> U3 --> U4 --> U5 --> U6
    U5 --> U7 --> U8 --> U9 --> U10
```

### Diagram 52.7 — Guarded cloud down preservation and residual path

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    C1["1. env down -e aws-dev runs both cloud guards"]:::security
    C2["2. terraform plan -destroy produces scoped destroy preview"]:::step
    C3["3. Typed confirmation aws-dev follows preview"]:::security
    C4["4. Apply only the saved destroy plan for this environment"]:::security
    C5["5. Delete saved plan file and record output digest"]:::data
    C6["6. Preserve source, IaC, policy and evidence untouched"]:::verify
    C7["7. Preserve remote state backend env/aws-dev/terraform.tfstate"]:::verify
    C8["8. Run read-only residual inventory of 18 policy categories"]:::data
    C9["9. Report owner, billing impact and manual action per leftover"]:::step
    C10["10. NOT EXECUTED: cloud destroy and residual inventory did not run"]:::warn
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8 --> C9 --> C10
```

### Diagram 52.8 — Residual categories, manual review and billing-lag honesty

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    R1["1. residual-check gathers local rows or 18 cloud categories"]:::step
    R2["2. AWS discovery uses 30 allowlisted read-only commands"]:::data
    R3["3. Tagged discovery filters resources for aws-dev ownership"]:::verify
    R4["4. kms list-keys is intentionally account-wide and unfiltered"]:::warn
    R5["5. confluent-cloud, ci-caches and saas-trials are MANUAL_REVIEW"]:::warn
    R6["6. Each row reports owner, billing impact and manual action"]:::step
    R7["7. Billing lag of 24 hours means no zero cost claim"]:::warn
    R8["8. Snapshots, versions, keys and SaaS can keep billing"]:::security
    R9["9. Save residual evidence unless --no-save is passed"]:::data
    R10["10. Human cleans leftovers and rechecks provider billing"]:::verify
    R1 --> R2 --> R3 --> R4
    R1 --> R5
    R4 --> R6
    R5 --> R6 --> R7 --> R8 --> R9 --> R10
```

### Diagram 52.9 — Evidence, ledger and protected state map

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    E1["1. State root resolves to temp dir or ignored .lifecycle path"]:::step
    E2["2. Source, IaC, policy, workspace and home are refused state roots"]:::warn
    E3["3. Injectable ECOMMERCE_LIFECYCLE_STATE_ROOT isolates validation runs"]:::data
    E4["4. lifecycle-state.json records environment and ownership token atomically"]:::security
    E5["5. runtime directory holds disposable synthetic probe files and logs"]:::data
    E6["6. retained-data timestamp stores snapshots only under retain profile"]:::data
    E7["7. evidence directory holds up, down, test and residual JSON with digests"]:::verify
    E8["8. down preserves evidence, ledger, source, IaC and remote backend"]:::verify
    E9["9. Scanner and validator reject runtime and tfplan residue in project"]:::security
    E10["10. Cloud plan files use mode 0600 and are removed after apply"]:::security
    E1 --> E2
    E1 --> E3 --> E4 --> E5 --> E6 --> E7 --> E8 --> E9 --> E10
```

### Diagram 52.10 — Offline validation pipeline and exact documentation checks

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    T1["1. py_compile and bash -n validate Python and shell syntax"]:::step
    T2["2. scan_project.py rejects secrets, markers and suppressions"]:::security
    T3["3. unittest discover runs 28 local and mocked cloud tests"]:::verify
    T4["4. Temp state root runs local check, plan, up, status, logs and test"]:::data
    T5["5. Local down, status, residual, up-again and down-again run"]:::data
    T6["6. retain-demo-data run verifies snapshot move and runtime deletion"]:::verify
    T7["7. production refusal exits 3 and aws-dev guard exits 4 with no state"]:::warn
    T8["8. verify_reference_52.py checks exact 13 file sections and 10 diagrams"]:::verify
    T9["9. Map checks confirm row 52, rows 51 and 51A, pointer 53 and widths"]:::step
    T10["10. mmdc renders 10 of 10 diagrams and no cloud call occurs"]:::warn
    T1 --> T2 --> T3 --> T4 --> T5 --> T6 --> T7 --> T8 --> T9 --> T10
```


## Component-by-component comparison

### Command comparison — local loopback vs guarded cloud

| Command | `local-demo` (executed locally) | `aws-dev` (implemented; NOT EXECUTED) | Safety/evidence notes |
|---|---|---|---|
| `env check` | Checks Python version, probe script, writable state root, ledger presence, local port and cloud boundary. | Preflight tools/profile/`backend.hcl`/expected account/expiry plus live STS caller identity via read-only AWS call. | Read-only; requires `ALLOW_CLOUD_READ=1` or `--cloud-read` for live identity. |
| `env plan` | Prints loopback probe start/keep plan and persistence behavior; no process started. | Runs `terraform init` and read-only `terraform plan`; saves preview output/evidence; no apply. | Cloud write not permitted; reviewed plan output feeds `up`. |
| `env up` | Shows plan, requires typed confirmation, starts synthetic probe, runs smoke, saves evidence. | Preflight, `terraform init`, saved plan, `terraform show` review, typed confirmation, `terraform apply` of reviewed plan only, outputs, HTTP smoke, evidence. | Requires `ALLOW_CLOUD_READ=1` + `ALLOW_CLOUD_LIFECYCLE=1`, 12-digit non-root account, future expiry, approved profile, valid backend. |
| `env status` | Reads ledger, verifies owned probe, calls health/readiness, counts runtime/retained/evidence. | Shows account/region/workspace/state key/tags/Terraform outputs/tagged inventory/ECS service health. | Cloud read-only; tags/inventory filtered by policy. |
| `env logs` | Tails local JSON-lines probe log (`--lines 1-500`). | Reads CloudWatch Logs for allowlisted eight service log groups (`catalog`, `order`, `inventory`, `payment`, `invoice`, `audit`, `notification`, `analytics`). | Read-only; cloud log output may lag. |
| `env test` | Suites `smoke`, `unit`, `contract`, `integration` (`contract`+`smoke`), `all` (`unit`+`contract`+`smoke`). | Same selection: `unit` runs offline tests, `contract` policy/contracts, `smoke` guarded cloud HTTP checks. | `integration` = `contract` + `smoke`; every run saves evidence (unless no-save path not applicable to `test`). |
| `env down` | Shows stop/destroy plan, requires typed confirmation, verifies and stops owned probe, deletes runtime or moves to `retained-data`, residual report, evidence. | Shows `terraform plan -destroy`, requires typed confirmation, applies reviewed destroy plan only, removes plan file, collects read-only residual inventory/report, evidence; never destroys source/IaC/evidence/remote state backend. | Cloud write guard required; typed `aws-dev`; exit 0 is not proof of clean residual or zero cost. |
| `env residual-check` | Reports `probe-process`, `runtime-data`, `retained-data`, `evidence`, `temp-files` with owner/billing/manual action; optional `--no-save`. | Runs policy allowlisted read-only AWS discovery for 15 AWS categories plus `confluent-cloud`, `ci-caches`, `saas-trials` manual-review rows and protected-source/state-backend rows. | Read-only; never claims zero cost; billing lag `24` hours disclosed. |

### Component comparison — contract requirements vs implementation

| Contract requirement | Implemented artifact | Local execution status | Cloud execution status |
|---|---|---|---|
| Cross-platform command interface | Python core `lifecycle.py`; `bin/env`, `bin/env.cmd`, `bin/env.ps1` | POSIX wrapper executed; `py_compile`/`bash -n` passed | Wrapper scripts share core; Windows CMD/PowerShell inspected only |
| `check` read-only | `cmd_check`, tool/state/port/boundary checks, cloud preflight | Executed with temp state root | Guard/refusal path tested; live STS NOT EXECUTED |
| `plan` preview | `cmd_plan`, `local_plan_lines`, Terraform plan preview | Executed | Mocked test only; real plan NOT EXECUTED |
| `up` validate/plan/confirm/deploy/smoke/evidence | `cmd_up`, `start_local_probe`, `smoke_local`, `cloud_smoke`, `save_evidence` | Executed incl. recreate and `retain-demo-data` | Guarded mocked test only; NOT EXECUTED |
| `status` resources/health/account context | `cmd_status`, `print_environment`, `cloud_ecs_status` | Executed | Mocked test only; NOT EXECUTED |
| `logs` service/infrastructure logs | `cmd_logs`, `tail_file`, `run_aws logs` branch | Executed | Mocked test only; NOT EXECUTED |
| `test` suites | `cmd_test`, `run_unit_tests`, `run_contract_checks`, local smoke | Executed `contract`, `integration`, `smoke` via runner/tests | Cloud contract-only and mocked smoke test |
| `down` exact plan/typed confirm/preserve backend/residual | `cmd_down`, `require_typed_confirmation`, `stop_local_probe`, `run_local_cleanup`, `collect_cloud_residual` | Executed incl. corrupt/stale/unowned PID tests | Guarded mocked test only; NOT EXECUTED |
| `residual-check` inventory/billable leftovers/owner/action | `local_residual_rows`, `collect_cloud_residual`, `print_residual_report` | Executed | Mocked response test only; NOT EXECUTED |
| `up` again recreate | Fresh local runtime after `down`; retained snapshots in `retained-data` | Executed twice; retained snapshot verified | Tiered by committed IaC + protected backend; NOT EXECUTED |
| Refuse production/shared/unknown | `resolve_environment_name`, policy refused lists | Unit + CLI refusal exit 3 | Same preflight refuses before cloud branch |
| Persistence profiles | Policy profiles and `run_local_cleanup` | `ephemeral-demo`, `retain-demo-data` executed; `production` refused | Cloud only `ephemeral-demo` allowlisted; `retain-demo-data` local-only |
| Protect source/IaC/evidence/state backend | `PROTECTED_PATHS`, state-root checks, evidence retention | Tested via state-root guards and evidence checks | Cloud destroy preserves backend by design; NOT EXECUTED |

### Persistence profile decision table

| Profile | Allowed environments | What `down` does to runtime data | What is always preserved | Continue billing/data notes |
|---|---|---|---|---|
| `ephemeral-demo` | local and cloud | Deletes disposable runtime logs/data (local `runtime/` removed; cloud destroy applies to disposable Terraform resources). | Source, IaC, policy, evidence, state ledger, remote state backend; local retained snapshots from earlier runs. | Cloud residuals can still bill; recreate starts clean. |
| `retain-demo-data` | local only | Moves `runtime/` into `retained-data/<timestamp>/` instead of deleting it; current runtime removed. | Everything above plus retained snapshot(s) on local disk. | Silly to expect automatic remote restore; next `up` starts fresh runtime, snapshot restore is explicit/manual. |
| `production` | never | Refused before any action. | Not applicable. | Course cleanup workflow is never a production tool. |

### Teardown, restart and recreate runbook (per-hour billable services and residuals)

| Resource family | Why it can bill after apparent teardown | Local proof executed | Cloud guard/check implemented (NOT EXECUTED) | Manual action after residual report |
|---|---|---|---|---|
| ECS services/tasks/clusters | Fargate task hours and desired counts | `down` stops owned loopback probe only | Policy commands: tagged inventory + `ecs list-clusters`; status checks ECS service health | Confirm desired=0/services deleted; stop stray tasks in approved cluster. |
| Public/internal ALB and NLB | Load balancer hours and LCU capacity | No cloud LB exists locally | `elbv2 describe-load-balancers` filtered by `tf-aws-dev` | Confirm target groups/listeners deleted with LB; check ENIs. |
| NAT gateways and EIPs | NAT hours/data and idle public IPv4 address charges | No cloud network exists locally | `ec2 describe-nat-gateways` and `describe-addresses` filtered by `env=aws-dev` | Release unassociated EIPs after VPC/NAT removal. |
| RDS/Aurora instances, snapshots, automated backups | Instance hours, storage, retained snapshots/backups | No RDS exists locally | `rds describe-db-instances`, `describe-db-snapshots`, `describe-db-instance-automated-backups` | Delete approved retained snapshots/backups; check deletion protection and recovery windows. |
| DynamoDB tables, PITR, backups | Table storage/requests and backup storage | No DynamoDB exists locally | `dynamodb list-tables`, `list-backups` filtered by `tf-aws-dev` | Delete approved retained backups; confirm table deletion. |
| S3 buckets, versions, delete markers, lifecycle | Stored bytes and noncurrent versions | `retained-demo-data` shows local snapshot persistence only | `s3api list-buckets` filtered by `tf-aws-dev`; report flags version/lifecycle inspection | Inspect object versions/delete markers/lifecycle remnants, export needed evidence, then delete. |
| ECR repositories/images | Stored image layers | No ECR locally | `ecr describe-repositories` filtered by `tf-aws-dev` | Delete images and repository if leftover. |
| CloudWatch logs/metrics/alarms/dashboards/budgets | Log ingestion/storage, metrics, alarms, dashboards; budget is notification not cap | Local probe logs deleted or retained per profile; evidence preserved | `logs describe-log-groups`, `cloudwatch describe-alarms`, `list-dashboards`, `budgets describe-budgets` | Export needed logs/alarms; delete retained log groups/dashboard/budget objects manually. |
| KMS keys/aliases | Monthly customer-managed key charge during pending deletion | No KMS locally | `kms list-aliases` filtered + `kms list-keys` **account-wide unfiltered read-only** | Inspect aliases/keys manually; do not delete unrelated keys; wait deletion window. |
| Secrets Manager | Secret monthly charge and recovery-window retention | No secrets in local probe state | `secretsmanager list-secrets --include-planned-deletion` filtered by `tf-aws-dev` | Force-delete only disposable lab placeholders after approval, otherwise wait recovery window. |
| Route 53 / ACM | Hosted zones and certificate validation resources | No DNS/TLS locally | `route53 list-hosted-zones`, `acm list-certificates` filtered by `tf-aws-dev` | Remove lab records/zones/certs; inspect validation records. |
| API Gateway stages/domains/API keys/VPC Links | Request charges and hourly VPC Link cost | No API Gateway locally | `apigateway get-rest-apis`, `apigatewayv2 get-apis`, `get-vpc-links` filtered by `tf-aws-dev` | Confirm domains/API keys/usage plans/VPC Links deleted. |
| ENIs, security groups, VPC endpoints, VPCs | Interface endpoint hours and leftover network resources | Local probe socket closed by `down` | Four `ec2 describe-*` commands filtered `env=aws-dev` | Delete stray ENIs after owning service gone; preserve shared/control-plane networks. |
| Confluent Cloud clusters/topics/connectors/service accounts/API keys | Confluent Cloud cluster, connector, storage and network hours | Not applicable locally | No AWS discovery command; always `MANUAL_REVIEW` | Inspect Confluent Cloud console/CLI; delete approved topics/connectors/ACLs/service accounts/API keys/clusters in order. |
| Flink/analytics and lab-specific compute | Managed Flink KPU hours, EKS/OpenShift/EC2/EBS/AMI hours | Not applicable locally | `kinesisanalyticsv2 list-applications`; `ec2 describe-instances` filtered by tag `env=aws-dev` | Check each provider console for approved lab footprint; delete separately from default root. |
| CI caches/artifacts and SaaS trials | GitHub Actions/artifact/cache storage; provider-specific subscriptions/usage | Not applicable locally | No AWS discovery command; always `MANUAL_REVIEW` | Review retention policy and provider billing/trials manually. |

### Exit codes and evidence contract

| Exit code | Meaning | Example executed locally |
|---:|---|---|
| `0` | Command succeeded; cloud `down` success still does not prove zero residual/cost. | `check`, `plan`, `up`, `status`, `logs`, `test`, `residual-check`, `down` in temp state root. |
| `2` | Usage/argument error. | Missing required `-e/--environment` or invalid port/options. |
| `3` | Refusal (production/shared/unknown, disallowed profile, unsafe state root, protected path). | `./bin/env plan -e production` -> `RefusalError` exit `3`. |
| `4` | Cloud guard/preflight missing or failed before AWS call. | Unguarded `./bin/env plan -e aws-dev` -> `GuardError` exit `4`. |
| `5` | Execution/health/preflight/runtime failure. | Corrupt/stale state, owned process mismatch, failed smoke. |
| `6` | Typed confirmation missing or mismatched. | `down --confirm wrong-name` exits `6`. |

Every successful local mutation or check writes timestamped JSON evidence under `<state-root>/local/local-demo/evidence/` (`up-<stamp>.json`, `down-<stamp>.json`, `test-<stamp>.json`, `residual-<stamp>.json`) unless `--no-save` is used for residual-check. Evidence and the state ledger are preserved by `down`. Cloud evidence (when eventually approved/executed) adds plan/apply/destroy outputs, SHA-256 digests and residual report; plan files are `0600` and removed after apply/destroy.

### Security and state-root guard matrix

| Threat / mistake | Guard in code/policy | Verified by | Result |
|---|---|---|---|
| Implicit environment default | `-e/--environment` required in argparse | Wrapper/help test, CLI usage | Exit `2`; no action. |
| Production/shared/unknown environment | Refused names and fragments in policy | `RefusalAndGuardTestCase` + CLI `production` | Exit `3`; no state created. |
| Production persistence profile | Policy `production.allowed=false` | Policy validation/unit test | Exit `3`. |
| `retain-demo-data` used on cloud | Policy `retain-demo-data.local_only=true` | Unit/refusal test | Refused before cloud branch. |
| State root points at source/workspace/home/protected tree | `resolve_state_root`, `PROTECTED_PATHS`, `safe_state_path`, `remove_tree_safe` | `test_state_root_resolution_guards` | Refused unless inside protected tree at allowed ignored `.lifecycle` path. |
| Cloud action without approval | Guards `ALLOW_CLOUD_READ`, `ALLOW_CLOUD_LIFECYCLE` | `test_cloud_commands_fail_closed_without_guards` + CLI guard | Exit `4`; no AWS call, no cloud state created. |
| Wrong AWS account or root identity | 12-digit regex + live STS match + root ARN refusal | Mocked preflight tests; real AWS NOT EXECUTED | Exit `4`/`5`; no mutation. |
| Expired or missing teardown date | `LIFECYCLE_EXPIRY` valid future ISO date | Unit tests for date validation | Refused. |
| Wrong/stale RSA/backend state key | `parse_backend_hcl` checks state key `env/aws-dev/terraform.tfstate` and ignores placeholder values | Unit/contract tests | Preflight fails. |
| Unrelated PID in corrupt/stale ledger | `probe_is_owned` checks cmdline, `probe_server.py`, `--instance-token`, stored token | `test_unverified_live_pid_is_never_signalled_by_down` | Exit `5`; live PID untouched. |
| Blind destroy without confirmation | `require_typed_confirmation` immediately after preview | Local tests + mocked cloud tests | Exit `6`. |
| Plan swapped between review and apply | Saved plan file is shown then applied by path; plan file `0600` and removed | Mocked cloud orchestration test | Only reviewed saved plan applied. |
| Accidental secret/log leakage | Redaction of not-needed config; scanner checks many secret patterns | `scan_project.py` + test | Clean (no hardcoded secrets/markers). |

### Verification coverage map

| Suite/command | What it proves | What it explicitly does not prove |
|---|---|---|
| `env test --suite contract` | Policy schema, allowlist/refusals, protected paths, tags in Terraform `locals.tf`, contract doc, 18 residual categories, 30 read-only commands, backend state key, Terraform output presence, billing lag, local residual IDs. | Any cloud resource exists or is reachable. |
| `env test --suite smoke` (local) | Real loopback process health/readiness/info/synthetic/404 behavior. | Application business endpoints, JWT/WAF/429, Kafka/DB/S3 runtime. |
| `env test --suite integration` | `contract` + `smoke` together while local environment is up. | Cloud integration. |
| `env test --suite unit` | Runs offline Python unittest suite (`tests/test_lifecycle.py`) including mock-cloud paths. | Real AWS subprocess/network calls (mocks patch them). |
| `env test --suite all` | `unit` + `contract` + `smoke`. | Cloud execution. |
| `scripts/verify_reference_52.py` | Exact 13/13 file sections, required headings/disclosures, 10 numbered Mermaid diagrams, policy invariants, no runtime/plan residue, map row `52`, preserved rows `51`/`51A`, pointer `53`, table widths 0 errors. | That cloud actions ran. |
| `scripts/run-local-validation.sh` | One repeatable offline runner combining syntax, scan, tests, local lifecycle, retain snapshot, refusal/guard checks and doc validation in temp state root. | Cloud or Windows execution. |

## Complete file contents

All files created in this reference live under `06_OPERATIONS/environment-lifecycle/`, plus the updated index `06_OPERATIONS/README.md`. Runtime state, evidence, retained snapshots and Python caches are git-ignored and are not committed. Full file tree for reference `52` (status: `NEW` except updated operations README):

```text
06_OPERATIONS/
├── README.md                                                   UPDATED (operations index)
└── environment-lifecycle/                                      NEW project root
    ├── .gitignore                                              NEW
    ├── README.md                                               NEW
    ├── lifecycle_policy.json                                   NEW
    ├── lifecycle.py                                            NEW
    ├── probe_server.py                                         NEW
    ├── bin/
    │   ├── env                                                 NEW (POSIX wrapper)
    │   ├── env.cmd                                             NEW (Windows CMD wrapper)
    │   └── env.ps1                                             NEW (PowerShell wrapper)
    ├── tests/
    │   └── test_lifecycle.py                                   NEW (28 offline tests)
    └── scripts/
        ├── scan_project.py                                     NEW
        ├── verify_reference_52.py                              NEW
        └── run-local-validation.sh                             NEW
```

### Complete file-purpose table

| # | Status | Workspace-relative path | Purpose |
|---:|---|---|---|
| 1 | NEW | `06_OPERATIONS/environment-lifecycle/.gitignore` | Ignore `.lifecycle/` runtime state/evidence and Python cache files. |
| 2 | NEW | `06_OPERATIONS/environment-lifecycle/README.md` | Operator guide: commands, quick start, persistence/recreate, platform wrappers, cloud gates, offline validation, honest limitations. |
| 3 | NEW | `06_OPERATIONS/environment-lifecycle/lifecycle_policy.json` | Declarative policy: allowlist, refused names/fragments, persistence profiles, guards, protected paths, local rows and 18 cloud residual categories with read-only command allowlist. |
| 4 | NEW | `06_OPERATIONS/environment-lifecycle/lifecycle.py` | Cross-platform Python CLI/core for all eight commands, state-root safety, local probe orchestration, contract checks, guards, Terraform/AWS wrappers and residual reporting. |
| 5 | NEW | `06_OPERATIONS/environment-lifecycle/probe_server.py` | Loopback-only synthetic HTTP probe for health/readiness/info/synthetic marker, JSON logs, 404/405 behavior and signal shutdown. |
| 6 | NEW | `06_OPERATIONS/environment-lifecycle/bin/env` | macOS/Linux POSIX wrapper delegating to `PYTHON` or `python3` and `lifecycle.py`. |
| 7 | NEW | `06_OPERATIONS/environment-lifecycle/bin/env.cmd` | Windows CMD wrapper delegating to `%PYTHON%` or `python` and `lifecycle.py`. |
| 8 | NEW | `06_OPERATIONS/environment-lifecycle/bin/env.ps1` | PowerShell wrapper for Windows/macOS/Linux delegating to `$env:PYTHON`, `python3` or `python` and `lifecycle.py`. |
| 9 | NEW | `06_OPERATIONS/environment-lifecycle/tests/test_lifecycle.py` | 28 offline unit/local/mock-cloud tests: full lifecycle, recreate, persistence, corrupt/stale state, unverified PID, refusals, guards, pure helpers, wrappers and scan. |
| 10 | NEW | `06_OPERATIONS/environment-lifecycle/scripts/scan_project.py` | Offline secret/marker/suppression scan of project text files. |
| 11 | NEW | `06_OPERATIONS/environment-lifecycle/scripts/verify_reference_52.py` | Offline validator for exact full-file sections, headings, disclosures, 10 Mermaid diagrams, policy invariants, no state/plan residue, map row 52/pointer 53 and table widths. |
| 12 | NEW | `06_OPERATIONS/environment-lifecycle/scripts/run-local-validation.sh` | Repeatable offline validation runner using temporary state root; no AWS/Terraform cloud operations. |
| 13 | UPDATED | `06_OPERATIONS/README.md` | Operations folder index updated to describe reference 52 lifecycle tooling, contract and NOT EXECUTED cloud status. |

### File 1 — `06_OPERATIONS/environment-lifecycle/.gitignore` — NEW (file 1 of 13 for reference 52)

Purpose: Ignore local `.lifecycle/` runtime state/evidence and Python cache files in the project.

````text
# Runtime lifecycle state, evidence and Python caches stay local.
.lifecycle/
__pycache__/
*.pyc
*.pyo
````


### File 2 — `06_OPERATIONS/environment-lifecycle/README.md` — NEW (file 2 of 13 for reference 52)

Purpose: Operator guide for command safety, quick start, persistence/recreate, wrappers, cloud guards, offline validation and honest limitations.

````text
# Environment Lifecycle Controller (Reference 52)

Repeatable lifecycle commands for one loopback-only local demo environment and one
explicitly guarded disposable AWS environment. The Python core is cross-platform;
small POSIX, CMD and PowerShell wrappers delegate to it.

**Cloud execution status:** the cloud paths (`aws-dev`) are implemented and tested
offline with guards/refusals and mocked unit tests only. Real AWS commands are
**NOT EXECUTED** in this course turn: no AWS credentials, account or AWS CLI v2
were used. Do not run cloud commands without recorded account, region, budget,
profile and expiry approval plus a reviewed Terraform plan.

## Commands

Run from this directory (or call the scripts by path from the workspace root):

| Command | Local (`local-demo`) | Cloud (`aws-dev`, guarded, NOT EXECUTED) |
|---|---|---|
| `./bin/env check -e local-demo` | Read-only Python/probe/port/state check. | Read-only tool/profile/account/expiry preflight plus STS caller identity; requires `ALLOW_CLOUD_READ`. |
| `./bin/env plan -e local-demo` | Shows loopback probe start/keep plan and persistence behavior. | `terraform init` + `terraform plan` preview; requires `ALLOW_CLOUD_READ`; no apply. |
| `./bin/env up -e local-demo --confirm local-demo` | Shows plan, requires typed confirmation, starts synthetic loopback probe, runs smoke checks, writes evidence. | Shows Terraform plan, requires typed environment confirmation, applies reviewed plan, reads outputs, runs HTTP smoke, writes evidence; requires `ALLOW_CLOUD_READ` and `ALLOW_CLOUD_LIFECYCLE=1`. |
| `./bin/env status -e local-demo` | Shows ledger, owned process check, health and evidence counts. | Shows account/region/workspace/state key, Terraform outputs, tagged inventory, ECS service health; read-only. |
| `./bin/env logs -e local-demo --lines 20` | Tails the local JSON-lines probe log. | Reads CloudWatch Logs for the eight service log groups; read-only. |
| `./bin/env test -e local-demo --suite smoke` | Suites: `smoke`, `unit`, `contract`, `integration` (`contract`+`smoke`), `all` (`unit`+`contract`+`smoke`). | Same selection; `unit` runs offline tests, `contract` checks policy/contracts, `smoke` calls guarded cloud HTTP checks. |
| `./bin/env down -e local-demo --confirm local-demo` | Shows destroy/stop plan, requires typed confirmation, verifies and stops only its owned probe, handles runtime/retained data, reports residuals and saves evidence. | Shows `terraform plan -destroy`, requires typed confirmation, applies reviewed destroy plan, collects residual inventory/report and saves evidence; requires write guard. Never destroys source, IaC, evidence or the remote state backend. |
| `./bin/env residual-check -e local-demo` | Reports loopback/disk residuals (`probe-process`, `runtime-data`, `retained-data`, `evidence`, `temp-files`) with owner/billing/manual action. | Runs allowlisted read-only AWS discovery for 15 categories plus protected-source and state-backend rows; three external categories (`confluent-cloud`, `ci-caches`, `saas-trials`) are `MANUAL_REVIEW`. |

Every command requires `-e/--environment`; there is no implicit default. Exit codes:
`0` success, `2` usage, `3` refusal, `4` cloud guard missing, `5` execution/preflight/
health failure, `6` typed confirmation failure. For cloud `down`, exit `0` means the
destroy plan applied, **not** that residual inventory or billing is clean.

## Local quick start (executed locally, no cloud)

```bash
cd 06_OPERATIONS/environment-lifecycle
./bin/env check -e local-demo
./bin/env plan -e local-demo --port 18080
./bin/env up -e local-demo --confirm local-demo --port 18080
./bin/env status -e local-demo
./bin/env logs -e local-demo --lines 10
./bin/env test -e local-demo --suite integration
./bin/env residual-check -e local-demo
./bin/env down -e local-demo --confirm local-demo
./bin/env status -e local-demo
./bin/env up -e local-demo --confirm local-demo --port 18080
./bin/env down -e local-demo --confirm local-demo
```

State, evidence and retained data default under the git-ignored `.lifecycle/` directory.
Use `--state-root <temp-dir>` or `ECOMMERCE_LIFECYCLE_STATE_ROOT=<temp-dir>` to isolate
validation runs. The optional HTTP probe binds only to `127.0.0.1` and exposes
`/health/live`, `/health/ready`, `/api/info`, `/api/synthetic` and a JSON `404`; writes
over HTTP return `405`.

### Persistence profiles and recreate

- `ephemeral-demo` (default, local and cloud): `down` removes disposable runtime logs
  and data but preserves `evidence/` and the lifecycle state ledger.
- `retain-demo-data` (local only): `down` moves synthetic runtime data to
  `retained-data/<timestamp>/`; the next `up` starts a fresh runtime data directory and
  retains earlier snapshots. The third-party/remote data-restore path is not automated
  by this local probe.
- `production`: always refused.

`up` can be repeated from committed IaC/policy with a clean runtime after `down`.
Corrupt state fails closed. A recorded PID is never signalled unless its command line
matches `probe_server.py`, `--instance-token` and the stored per-instance token. Stale
state pointing to a dead or unrelated process requires review and `down` cleanup before
a fresh `up`.

## Platform equivalents

The core is `lifecycle.py` (Python 3.10+). Wrappers:

- macOS/Linux: `./bin/env <command> ...` (uses `PYTHON` or `python3`).
- Windows CMD: `bin\env.cmd <command> ...` (uses `%PYTHON%` or `python`).
- PowerShell (Windows/macOS/Linux): `./bin/env.ps1 <command> ...` (uses `$env:PYTHON`,
  `python3`, or `python`).

Local validation was executed on macOS with Python 3.12.12, Terraform 1.17.2 and Bash.
`aws` CLI v2 is absent here and `pwsh` is not installed, so Windows wrappers and CMD/PowerShell
syntax were inspected but not executed.

## Cloud safety gates (implemented; real cloud NOT EXECUTED)

Cloud commands for `aws-dev` fail closed unless all preflight checks pass:

- `ALLOW_CLOUD_READ=1` (or `--cloud-read`) for read commands; `ALLOW_CLOUD_LIFECYCLE=1`
  for mutating `up`/`down` (write also allows read preflight).
- `LIFECYCLE_EXPECTED_ACCOUNT_ID` or `--expected-account` is exactly 12 digits and must
  match live STS identity; root-account ARNs (`:root`) are refused.
- `LIFECYCLE_EXPIRY` or `--expiry` is a valid future `YYYY-MM-DD`; `up`, `plan`, `check`
  require a future date. Cloud profile allowlist is only `ephemeral-demo`.
- `AWS_PROFILE` or `--aws-profile` names an approved profile; AWS CLI v2 and Terraform
  must be on `PATH`; `backend.hcl` must exist, match state key
  `env/aws-dev/terraform.tfstate`, and contain no placeholder values.
- `up`/`down` review `terraform show` of the saved plan, require `--confirm aws-dev`
  (or interactive typed environment name), apply only that saved plan, delete the plan
  file, capture apply/destroy output plus SHA-256 and residual output in evidence.
- The controller never destroys the source repository, IaC, course evidence or remote
  Terraform state backend; bootstrap state backend stacks are separate.

Cloud `up`/`plan`/`status`/`logs`/`smoke` functions and the cloud test paths were exercised
locally only through mocked unit tests (no real subprocess AWS calls) and no-guard or
preflight-refusal tests using an empty `PATH` and missing tools. The raw cloud flow
(including Terraform state/backend operations and AWS API reads) is **NOT EXECUTED**.

## Offline validation and scans

```bash
cd 06_OPERATIONS/environment-lifecycle
./scripts/run-local-validation.sh
python3 scripts/verify_reference_52.py
python3 scripts/scan_project.py .
```

`run-local-validation.sh` uses a temporary state root, exercises local lifecycle commands
including recreation and `retain-demo-data`, checks refusal/guard failures, runs Python
unit tests, scans the project and validates the reference document sections. It never
invokes AWS or Terraform cloud operations.

## Honest limitations

- Residual checks are a teaching guardrail, not proof of zero cost. AWS billing and usage
  reports can lag (this policy states `24` hours); provider charges can persist until all
  residuals are removed, and external SaaS/Confluent resources require manual review.
- The policy command `aws kms list-keys --region {region} --output json` is intentionally
  account-wide and read-only; it can report unrelated/AWS-managed keys and must be
  manually interpreted. It is not an ownership filter.
- `confluent-cloud`, `ci-caches` and `saas-trials` have no AWS discovery command and are
  always reported `MANUAL_REVIEW`.
- Local mode proves loopback process/persistence/safety mechanics only. It does not prove
  cloud deployment, managed data retention/restore, live JWT/429/WAF behavior, alarms,
  billing settlement, Windows wrapper execution or production suitability.
- `billing_lag_hours=24`, the JSON policy, state ledger and evidence files are local
  course artifacts and do not replace official provider billing statements or budgets.
````


### File 3 — `06_OPERATIONS/environment-lifecycle/lifecycle_policy.json` — NEW (file 3 of 13 for reference 52)

Purpose: Declarative safety policy: allowlist, refusals, persistence profiles, cloud guards, protected paths, local residual rows and 18 cloud residual categories.

````text
{
  "schema_version": 1,
  "project": "environment-lifecycle",
  "allowed_environments": {
    "local-demo": {
      "target": "local",
      "workspace": "local-sandbox",
      "state_key": "local/local-demo/lifecycle-state.json",
      "ledger_key": "local/local-demo/lifecycle-state.json",
      "default_profile": "ephemeral-demo",
      "tags": {
        "env": "local-demo",
        "owner": "course-platform",
        "purpose": "environment-lifecycle-local-lab",
        "expiry": "disposable",
        "iac-owner": "lifecycle",
        "data-class": "synthetic",
        "cost-center": "local-zero",
        "track": "lifecycle"
      }
    },
    "aws-dev": {
      "target": "cloud",
      "workspace": "aws-dev",
      "state_key": "env/aws-dev/terraform.tfstate",
      "ledger_key": "aws-dev/lifecycle-ledger.json",
      "terraform_dir": "05_INFRASTRUCTURE/terraform/environments/aws-dev",
      "backend_example": "backend.hcl.example",
      "backend_config": "backend.hcl",
      "default_profile": "ephemeral-demo",
      "tags": {
        "env": "aws-dev",
        "owner": "course-platform",
        "purpose": "ecommerce-aws-dev-lab",
        "expiry": "<approved-teardown-date>",
        "iac-owner": "terraform",
        "data-class": "synthetic",
        "cost-center": "ecom-course",
        "track": "lifecycle"
      }
    }
  },
  "refused_environment_names": ["prod", "production", "shared", "platform", "default", "unknown"],
  "refused_name_fragments": ["prod", "shared"],
  "persistence_profiles": {
    "ephemeral-demo": {
      "allowed": true,
      "description": "All disposable application data is deleted during down; evidence and IaC remain."
    },
    "retain-demo-data": {
      "allowed": true,
      "local_only": true,
      "description": "Down stops the process and preserves synthetic data in retained-data for an explicit recreate path."
    },
    "production": {
      "allowed": false,
      "description": "Production is never controlled by this course cleanup workflow."
    }
  },
  "local": {
    "host": "127.0.0.1",
    "default_port": 18080,
    "startup_timeout_seconds": 10,
    "request_timeout_seconds": 5,
    "log_tail_lines": 60,
    "state_dir_name": ".lifecycle"
  },
  "cloud": {
    "allowed_profiles": ["ephemeral-demo"],
    "default_region": "us-east-1",
    "billing_lag_hours": 24,
    "settlement_note": "Billing and usage reports can lag; provider charges can persist until residual resources are removed.",
    "guard_environment_variable": "ALLOW_CLOUD_LIFECYCLE",
    "read_guard_environment_variable": "ALLOW_CLOUD_READ",
    "expected_account_environment_variable": "LIFECYCLE_EXPECTED_ACCOUNT_ID",
    "expiry_environment_variable": "LIFECYCLE_EXPIRY",
    "service_names": ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"],
    "log_group_prefix": "/aws/ecs/tf-aws-dev",
    "account_guard_note": "Use only an approved 12-digit AWS account ID, approved region, approved AWS CLI v2 profile and a future teardown expiry. Root credentials are refused. Live cloud reads require ALLOW_CLOUD_READ=1; mutating up/down require ALLOW_CLOUD_LIFECYCLE=1 plus typed confirmation after the reviewed plan. Never run against production or shared accounts."
  },
  "protected_paths": [
    "04_APPLICATION/ecommerce-platform",
    "05_INFRASTRUCTURE/terraform",
    "06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md",
    "06_OPERATIONS/environment-lifecycle"
  ],
  "local_residual": [
    {
      "id": "probe-process",
      "title": "Local probe process/socket",
      "owner": "local operator",
      "billing": "none (localhost only)",
      "action": "Run down; verify no matching probe process remains."
    },
    {
      "id": "runtime-data",
      "title": "Ephemeral runtime data and logs",
      "owner": "local operator",
      "billing": "none (local disk)",
      "action": "Down removes current runtime data for ephemeral-demo."
    },
    {
      "id": "retained-data",
      "title": "Retained synthetic demo data",
      "owner": "local operator",
      "billing": "none (local disk)",
      "action": "Only retained-demo-data keeps retained-data; delete manually if no longer needed."
    },
    {
      "id": "evidence",
      "title": "Saved lifecycle evidence",
      "owner": "course learner",
      "billing": "none (local disk; retained by design)",
      "action": "Keep as course evidence or archive outside the runtime state directory."
    },
    {
      "id": "temp-files",
      "title": "Partial temporary files",
      "owner": "local operator",
      "billing": "none (local disk)",
      "action": "Residual check reports any leftover temporary files."
    }
  ],
  "residual_categories": [
    {
      "id": "ecs",
      "title": "ECS services, tasks and clusters",
      "owner": "course-platform",
      "billing": "Fargate task hours and service capacity",
      "commands": [
        "aws resourcegroupstaggingapi get-resources --region {region} --tag-filters Key=env,Values=aws-dev --output json --query \"ResourceTagMappingList[].ResourceARN\"",
        "aws ecs list-clusters --region {region} --output json --query \"clusterArns[?contains(@, 'tf-aws-dev')]\""
      ],
      "manual_action": "List ECS services/tasks per tagged cluster and confirm desired counts are zero before/during destroy."
    },
    {
      "id": "load-balancers",
      "title": "Public/internal ALB and NLB",
      "owner": "course-platform",
      "billing": "ALB/NLB hours and LCU usage",
      "commands": [
        "aws elbv2 describe-load-balancers --region {region} --output json --query \"LoadBalancers[?starts_with(LoadBalancerName, 'tf-aws-dev')].LoadBalancerName\""
      ],
      "manual_action": "Confirm target groups/listeners are deleted with the load balancer."
    },
    {
      "id": "nat-eips",
      "title": "NAT gateways and Elastic IPs",
      "owner": "course-platform",
      "billing": "NAT gateway hours/data processing and idle public IPv4 addresses",
      "commands": [
        "aws ec2 describe-nat-gateways --region {region} --filters Name=tag:env,Values=aws-dev --output json --query \"NatGateways[].NatGatewayId\"",
        "aws ec2 describe-addresses --region {region} --filters Name=tag:env,Values=aws-dev --output json --query \"Addresses[].AllocationId\""
      ],
      "manual_action": "Release any EIPs reported after NAT/VPC deletion; EIPs can bill while unassociated."
    },
    {
      "id": "rds-aurora",
      "title": "RDS/Aurora instances, snapshots and automated backups",
      "owner": "course-platform",
      "billing": "DB instance hours, storage, snapshots and retained backups",
      "commands": [
        "aws rds describe-db-instances --region {region} --output json --query \"DBInstances[?starts_with(DBInstanceIdentifier, 'tf-aws-dev')].DBInstanceIdentifier\"",
        "aws rds describe-db-snapshots --region {region} --snapshot-type manual --output json --query \"DBSnapshots[?starts_with(DBSnapshotIdentifier, 'tf-aws-dev')].DBSnapshotIdentifier\"",
        "aws rds describe-db-instance-automated-backups --region {region} --output json --query \"DBInstanceAutomatedBackups[?starts_with(DBInstanceIdentifier, 'tf-aws-dev')].DBInstanceArn\""
      ],
      "manual_action": "Review deletion protection, skip-final-snapshot settings, retained snapshots and automated backups; delete approved retained snapshots manually."
    },
    {
      "id": "dynamodb",
      "title": "DynamoDB tables, backups and PITR",
      "owner": "course-platform",
      "billing": "Table storage/requests, backup storage and PITR",
      "commands": [
        "aws dynamodb list-tables --region {region} --output json --query \"TableNames[?starts_with(@, 'tf-aws-dev')]\"",
        "aws dynamodb list-backups --region {region} --output json --query \"BackupSummaries[?starts_with(TableName, 'tf-aws-dev')].BackupArn\""
      ],
      "manual_action": "Confirm tables are gone and delete any retained backups; PITR ends with table deletion but backup copies may remain."
    },
    {
      "id": "s3",
      "title": "S3 buckets, object versions, delete markers and lifecycle remnants",
      "owner": "course-platform",
      "billing": "Stored bytes/versions and requests",
      "commands": [
        "aws s3api list-buckets --region {region} --output json --query \"Buckets[?starts_with(Name, 'tf-aws-dev')].Name\""
      ],
      "manual_action": "For every reported bucket inspect object versions, delete markers and lifecycle remnants before manual deletion."
    },
    {
      "id": "ecr",
      "title": "ECR repositories and images",
      "owner": "course-platform",
      "billing": "Stored image layers",
      "commands": [
        "aws ecr describe-repositories --region {region} --output json --query \"repositories[?starts_with(repositoryName, 'tf-aws-dev')].repositoryName\""
      ],
      "manual_action": "If a repository remains, list/delete images and the repository; empty repositories still bill for retained layers."
    },
    {
      "id": "cloudwatch-budgets",
      "title": "CloudWatch logs, metrics, alarms, dashboards and budgets",
      "owner": "course-platform",
      "billing": "Log storage/ingestion, custom metrics, dashboards and alarms",
      "commands": [
        "aws logs describe-log-groups --region {region} --output json --query \"logGroups[?contains(logGroupName, 'tf-aws-dev')].logGroupName\"",
        "aws cloudwatch describe-alarms --region {region} --output json --query \"MetricAlarms[?starts_with(AlarmName, 'tf-aws-dev')].AlarmName\"",
        "aws cloudwatch list-dashboards --region {region} --output json --query \"DashboardEntries[?starts_with(DashboardName, 'tf-aws-dev')].DashboardName\"",
        "aws budgets describe-budgets --region {region} --account-id {account} --output json --query \"Budgets[?starts_with(BudgetName, 'tf-aws-dev')].BudgetName\""
      ],
      "manual_action": "Delete retained log groups/budgets only after evidence is exported; budget objects are notifications, not spending caps."
    },
    {
      "id": "kms",
      "title": "KMS keys/aliases and deletion windows",
      "owner": "course-platform",
      "billing": "Customer-managed key monthly charges during pending deletion",
      "commands": [
        "aws kms list-aliases --region {region} --output json --query \"Aliases[?starts_with(AliasName, 'alias/tf-aws-dev')].AliasName\"",
        "aws kms list-keys --region {region} --output json"
      ],
      "manual_action": "Check pending-deletion windows and schedule deletion only after dependent data is removed; AWS-managed keys are not billable CMKs."
    },
    {
      "id": "secrets-manager",
      "title": "Secrets Manager placeholders and recovery window",
      "owner": "course-platform",
      "billing": "Secret monthly charge and recovery-window retention",
      "commands": [
        "aws secretsmanager list-secrets --region {region} --include-planned-deletion --output json --query \"SecretList[?starts_with(Name, 'tf-aws-dev')].[Name,DeletedDate]\""
      ],
      "manual_action": "Use force-delete only for disposable lab placeholders after approval; otherwise wait out the recovery window."
    },
    {
      "id": "dns-acm",
      "title": "Route 53 records/zones and ACM certificates",
      "owner": "course-platform",
      "billing": "Hosted zones and certificate validation resources",
      "commands": [
        "aws route53 list-hosted-zones --region {region} --output json --query \"HostedZones[?contains(Name, 'tf-aws-dev')].Id\"",
        "aws acm list-certificates --region {region} --output json --query \"CertificateSummaryList[?contains(DomainName, 'tf-aws-dev')].CertificateArn\""
      ],
      "manual_action": "Remove approved lab records/certificates; hosted zones can bill while present."
    },
    {
      "id": "api-gateway",
      "title": "API Gateway stages, domains, API keys and VPC Links",
      "owner": "course-platform",
      "billing": "API requests and VPC Link hours",
      "commands": [
        "aws apigateway get-rest-apis --region {region} --output json --query \"items[?contains(name, 'tf-aws-dev')].name\"",
        "aws apigatewayv2 get-apis --region {region} --output json --query \"Items[?contains(Name, 'tf-aws-dev')].ApiId\"",
        "aws apigatewayv2 get-vpc-links --region {region} --output json --query \"Items[?contains(Name, 'tf-aws-dev')].VpcLinkId\""
      ],
      "manual_action": "Confirm custom domains, API keys and usage plans are removed; VPC Links can bill hourly."
    },
    {
      "id": "network-interfaces",
      "title": "ENIs, security groups, VPC endpoints and flow-log groups",
      "owner": "course-platform",
      "billing": "Interface endpoint hours and leftover network resources",
      "commands": [
        "aws ec2 describe-network-interfaces --region {region} --filters Name=tag:env,Values=aws-dev --output json --query \"NetworkInterfaces[].NetworkInterfaceId\"",
        "aws ec2 describe-security-groups --region {region} --filters Name=tag:env,Values=aws-dev --output json --query \"SecurityGroups[].GroupId\"",
        "aws ec2 describe-vpc-endpoints --region {region} --filters Name=tag:env,Values=aws-dev --output json --query \"VpcEndpoints[].VpcEndpointId\"",
        "aws ec2 describe-vpcs --region {region} --filters Name=tag:env,Values=aws-dev --output json --query \"Vpcs[].VpcId\""
      ],
      "manual_action": "Delete stray ENIs only after their owning service is gone; retain nothing from shared Terraform/control-plane networks."
    },
    {
      "id": "confluent-cloud",
      "title": "Confluent Cloud clusters, topics, connectors, service accounts and API keys",
      "owner": "course learner / Confluent Cloud owner",
      "billing": "Confluent Cloud cluster, connector, storage and network hours",
      "commands": [],
      "manual_action": "Not discoverable with AWS CLI; inspect the Confluent Cloud console/CLI and delete approved topics, connectors, ACLs, service accounts, API keys and clusters in dependency order."
    },
    {
      "id": "flink-analytics",
      "title": "Managed Flink, analytics jobs and CloudWatch log remnants",
      "owner": "course-platform",
      "billing": "Managed Flink KPU hours and retained logs",
      "commands": [
        "aws kinesisanalyticsv2 list-applications --region {region} --output json --query \"ApplicationSummaries[?contains(ApplicationName, 'tf-aws-dev')].ApplicationName\""
      ],
      "manual_action": "Check managed Flink applications and any lab-specific Kinesis/Flink state outside the default root."
    },
    {
      "id": "hashicorp-runtime-labs",
      "title": "HashiCorp, EKS, OpenShift and EC2 labs",
      "owner": "course learner",
      "billing": "EC2 instances, EBS volumes, load balancers, control planes and AMI storage",
      "commands": [
        "aws ec2 describe-instances --region {region} --filters Name=instance-state-name,Values=pending,running,stopping,stopped --output json --query \"Reservations[].Instances[?tags[?Key=='env' && Value=='aws-dev']].InstanceId[]\""
      ],
      "manual_action": "Separate labs are not created by the default aws-dev root; inspect provider consoles/EC2/EKS/OpenShift for any approved lab footprint."
    },
    {
      "id": "ci-caches",
      "title": "CI caches, workflow artifacts and image build caches",
      "owner": "repository maintainers",
      "billing": "GitHub Actions storage/artifact retention and registry cache storage",
      "commands": [],
      "manual_action": "Not an AWS runtime resource; review CI artifact storage and registry caches manually under retention policy."
    },
    {
      "id": "saas-trials",
      "title": "Third-party SaaS trials and external providers",
      "owner": "course learner",
      "billing": "Provider-specific trials, seats, usage and overage",
      "commands": [],
      "manual_action": "Inspect provider billing/trials manually; AWS CLI cannot enumerate external SaaS subscriptions. Billing can lag beyond the AWS billing window."
    }
  ]
}
````


### File 4 — `06_OPERATIONS/environment-lifecycle/lifecycle.py` — NEW (file 4 of 13 for reference 52)

Purpose: Cross-platform Python CLI/core implementing all eight lifecycle commands, state-root safety, local probe control, guards, Terraform/AWS wrappers and residual reporting.

````text
#!/usr/bin/env python3
"""Environment lifecycle controller for local-demo and guarded disposable AWS.

Commands: check, plan, up, status, logs, test, down, residual-check.

Safety model:
- local-demo runs only a loopback synthetic HTTP probe (no cloud calls);
- cloud commands fail closed behind ALLOW_CLOUD_READ / ALLOW_CLOUD_LIFECYCLE,
  an approved 12-digit account ID, AWS CLI v2 profile, valid expiry and a
  reviewed Terraform plan before any mutation;
- production/shared/unknown environments and profiles are refused;
- source, IaC, evidence and the remote Terraform state backend are preserved;
- residual-check reports leftovers with owner, billing impact and manual action
  and never claims zero cost.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
PROJECT_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[1]
POLICY_PATH = PROJECT_ROOT / "lifecycle_policy.json"
PROBE_SCRIPT = PROJECT_ROOT / "probe_server.py"
STATE_ROOT_ENV = "ECOMMERCE_LIFECYCLE_STATE_ROOT"
DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
ACCOUNT_PATTERN = re.compile(r"^[0-9]{12}$")
NAME_PATTERN = re.compile(r"^[a-z][a-z0-9-]{0,31}$")

ALLOWED_AWS_VERBS = {
    ("resourcegroupstaggingapi", "get-resources"),
    ("ecs", "list-clusters"),
    ("elbv2", "describe-load-balancers"),
    ("ec2", "describe-nat-gateways"),
    ("ec2", "describe-addresses"),
    ("rds", "describe-db-instances"),
    ("rds", "describe-db-snapshots"),
    ("rds", "describe-db-instance-automated-backups"),
    ("dynamodb", "list-tables"),
    ("dynamodb", "list-backups"),
    ("s3api", "list-buckets"),
    ("ecr", "describe-repositories"),
    ("logs", "describe-log-groups"),
    ("cloudwatch", "describe-alarms"),
    ("cloudwatch", "list-dashboards"),
    ("budgets", "describe-budgets"),
    ("kms", "list-aliases"),
    ("kms", "list-keys"),
    ("secretsmanager", "list-secrets"),
    ("route53", "list-hosted-zones"),
    ("acm", "list-certificates"),
    ("apigateway", "get-rest-apis"),
    ("apigatewayv2", "get-apis"),
    ("apigatewayv2", "get-vpc-links"),
    ("ec2", "describe-network-interfaces"),
    ("ec2", "describe-security-groups"),
    ("ec2", "describe-vpc-endpoints"),
    ("ec2", "describe-vpcs"),
    ("kinesisanalyticsv2", "list-applications"),
    ("ec2", "describe-instances"),
}

REQUIRED_RESIDUAL_IDS = {
    "ecs", "load-balancers", "nat-eips", "rds-aurora", "dynamodb", "s3",
    "ecr", "cloudwatch-budgets", "kms", "secrets-manager", "dns-acm",
    "api-gateway", "network-interfaces", "confluent-cloud", "flink-analytics",
    "hashicorp-runtime-labs", "ci-caches", "saas-trials",
}


class LifecycleError(Exception):
    """Base error with a process exit code."""

    exit_code = 1


class UsageError(LifecycleError):
    exit_code = 2


class RefusalError(LifecycleError):
    exit_code = 3


class GuardError(LifecycleError):
    exit_code = 4


class ExecutionError(LifecycleError):
    exit_code = 5


class ConfirmationError(LifecycleError):
    exit_code = 6


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def write_json_atomic(path: Path, payload: dict[str, Any], mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temp.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.chmod(temp, mode)
    os.replace(temp, path)


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def tail_file(path: Path, lines: int = 20) -> str:
    try:
        content = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    return "\n".join(content[-max(0, lines):])


def validate_policy(policy: dict[str, Any]) -> None:
    if policy.get("schema_version") != 1:
        raise RefusalError("lifecycle_policy.json schema_version must be 1")
    for key in ("allowed_environments", "refused_environment_names",
                "refused_name_fragments", "persistence_profiles", "local",
                "cloud", "protected_paths", "local_residual",
                "residual_categories"):
        if key not in policy:
            raise RefusalError(f"lifecycle_policy.json missing key: {key}")
    for name, env in policy["allowed_environments"].items():
        if env.get("target") not in {"local", "cloud"}:
            raise RefusalError(f"environment {name} has unsupported target")
        for key in ("workspace", "state_key", "ledger_key", "default_profile", "tags"):
            if not env.get(key):
                raise RefusalError(f"environment {name} missing {key}")
        for key_name in ("state_key", "ledger_key"):
            raw = env[key_name]
            pure = Path(raw)
            if pure.is_absolute() or ".." in pure.parts or not raw.strip():
                raise RefusalError(f"environment {name} has unsafe {key_name}")
    for profile_name, profile in policy["persistence_profiles"].items():
        if "allowed" not in profile:
            raise RefusalError(f"persistence profile {profile_name} missing allowed")
    seen: set[str] = set()
    for category in policy["residual_categories"]:
        for key in ("id", "title", "owner", "billing", "manual_action", "commands"):
            if key not in category:
                raise RefusalError(f"residual category missing {key}: {category}")
        if category["id"] in seen:
            raise RefusalError(f"duplicate residual category id: {category['id']}")
        seen.add(category["id"])
        if not isinstance(category["commands"], list):
            raise RefusalError(f"residual category {category['id']} commands must be a list")
    missing = REQUIRED_RESIDUAL_IDS - seen
    if missing:
        raise RefusalError(f"policy missing residual categories: {sorted(missing)}")


def load_policy() -> dict[str, Any]:
    try:
        policy = read_json(POLICY_PATH)
    except (OSError, json.JSONDecodeError) as error:
        raise RefusalError(f"cannot read lifecycle policy: {error}") from error
    if not isinstance(policy, dict):
        raise RefusalError("lifecycle policy must be a JSON object")
    validate_policy(policy)
    return policy


def resolve_state_root(override: str | None, policy: dict[str, Any]) -> Path:
    raw = override or os.environ.get(STATE_ROOT_ENV) or str(PROJECT_ROOT / ".lifecycle")
    state_root = Path(raw).expanduser().resolve()
    if state_root == Path(state_root.anchor) or state_root == Path.home().resolve():
        raise RefusalError(f"refusing unsafe lifecycle state root: {state_root}")
    protected = [(WORKSPACE_ROOT / rel).resolve() for rel in policy["protected_paths"]]
    default_root = (PROJECT_ROOT / ".lifecycle").resolve()
    for path in protected:
        if state_root == path or state_root in path.parents:
            raise RefusalError(
                f"state root {state_root} must not be a protected source/IaC path (overlaps {path})"
            )
        if state_root in path.parents or path in state_root.parents:
            # The only allowed state location inside a protected project tree is the ignored .lifecycle/ directory.
            if default_root in state_root.parents or state_root == default_root:
                continue
            raise RefusalError(
                f"state root {state_root} overlaps protected source/IaC path {path}; use a temp dir or {default_root}"
            )
    if state_root == WORKSPACE_ROOT.resolve():
        raise RefusalError("state root must not be the workspace root")
    return state_root


def safe_state_path(state_root: Path, relative_key: str) -> Path:
    pure = Path(relative_key)
    if pure.is_absolute() or ".." in pure.parts or not relative_key.strip():
        raise RefusalError(f"unsafe lifecycle state key: {relative_key}")
    resolved = (state_root / pure).resolve()
    root = state_root.resolve()
    if resolved != root and root not in resolved.parents:
        raise RefusalError(f"state key escapes state root: {relative_key}")
    return resolved


def remove_tree_safe(path: Path, state_root: Path) -> None:
    if not path.exists() and not path.is_symlink():
        return
    if path.is_symlink():
        path.unlink()
        return
    resolved = path.resolve()
    root = state_root.resolve()
    if root not in resolved.parents:
        raise RefusalError(f"refusing to delete path outside state root: {resolved}")
    shutil.rmtree(resolved)


def nearest_writable(path: Path) -> bool:
    probe = path
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    return probe.exists() and probe.is_dir() and os.access(probe, os.W_OK)


@dataclass
class EnvContext:
    policy: dict[str, Any]
    name: str
    cfg: dict[str, Any]
    target: str
    workspace: str
    region: str
    persistence: str
    profile_cfg: dict[str, Any]
    tags: dict[str, str]
    aws_profile: str | None
    state_key: str
    ledger_key: str
    state_root: Path
    env_root: Path
    state_file: Path
    runtime_dir: Path
    logs_dir: Path
    data_dir: Path
    log_file: Path
    evidence_dir: Path
    retained_dir: Path
    plans_dir: Path
    terraform_dir: Path | None
    backend_hcl: Path | None
    backend_example: Path | None
    protected_paths: list[Path]

    @property
    def is_cloud(self) -> bool:
        return self.target == "cloud"


def resolve_environment_name(policy: dict[str, Any], raw_name: str) -> str:
    name = raw_name.strip()
    if not name or not NAME_PATTERN.match(name):
        raise RefusalError(f"invalid environment name: {raw_name!r}")
    if name in policy["refused_environment_names"]:
        raise RefusalError(f"environment {name!r} is explicitly refused")
    for fragment in policy["refused_name_fragments"]:
        if fragment in name:
            raise RefusalError(f"environment {name!r} contains refused fragment {fragment!r}")
    if name not in policy["allowed_environments"]:
        raise RefusalError(f"unknown environment {name!r}; allowed: {sorted(policy['allowed_environments'])}")
    return name


def validate_iso_date(raw: str) -> date:
    if not DATE_PATTERN.match(raw):
        raise UsageError(f"expiry must be YYYY-MM-DD: {raw!r}")
    try:
        return date.fromisoformat(raw)
    except ValueError as error:
        raise UsageError(f"invalid expiry date {raw!r}: {error}") from error


def build_context(policy: dict[str, Any], state_root: Path, args: argparse.Namespace) -> EnvContext:
    name = resolve_environment_name(policy, args.environment)
    cfg = policy["allowed_environments"][name]
    persistence = getattr(args, "persistence", None) or cfg["default_profile"]
    profile_cfg = policy["persistence_profiles"].get(persistence)
    if not profile_cfg or not profile_cfg.get("allowed"):
        raise RefusalError(f"persistence profile {persistence!r} is not allowed")
    if cfg["target"] == "cloud" and persistence not in policy["cloud"]["allowed_profiles"]:
        raise RefusalError(f"cloud environment {name} allows only: {policy['cloud']['allowed_profiles']}")

    if cfg["target"] == "cloud":
        region = getattr(args, "region", None) or os.environ.get("AWS_REGION") or policy["cloud"]["default_region"]
        if not re.match(r"^[a-z]{2}(-[a-z]+)+-[0-9]$", region):
            raise UsageError(f"invalid AWS region: {region!r}")
    else:
        region = "local"
    aws_profile = None
    if cfg["target"] == "cloud":
        raw_profile = getattr(args, "aws_profile", None) or os.environ.get("AWS_PROFILE")
        aws_profile = raw_profile.strip() if raw_profile else None

    tags = {str(k): str(v) for k, v in cfg["tags"].items()}
    if cfg["target"] == "cloud":
        supplied_expiry = getattr(args, "expiry", None) or os.environ.get(
            policy["cloud"]["expiry_environment_variable"]
        )
        if supplied_expiry:
            validate_iso_date(supplied_expiry)
            tags["expiry"] = supplied_expiry

    state_key = cfg["state_key"]
    ledger_key = cfg["ledger_key"]
    state_file = safe_state_path(state_root, ledger_key)
    env_root = state_file.parent
    runtime_dir = env_root / "runtime"
    logs_dir = runtime_dir / "logs"
    data_dir = runtime_dir / "data"
    terraform_dir = backend_hcl = backend_example = None
    if cfg["target"] == "cloud":
        if "terraform_dir" not in cfg:
            raise RefusalError(f"cloud environment {name} missing terraform_dir")
        terraform_dir = (WORKSPACE_ROOT / cfg["terraform_dir"]).resolve()
        backend_hcl = terraform_dir / cfg.get("backend_config", "backend.hcl")
        backend_example = terraform_dir / cfg.get("backend_example", "backend.hcl.example")

    return EnvContext(
        policy=policy,
        name=name,
        cfg=cfg,
        target=cfg["target"],
        workspace=cfg["workspace"],
        region=region,
        persistence=persistence,
        profile_cfg=profile_cfg,
        tags=tags,
        aws_profile=aws_profile,
        state_key=state_key,
        ledger_key=ledger_key,
        state_root=state_root,
        env_root=env_root,
        state_file=state_file,
        runtime_dir=runtime_dir,
        logs_dir=logs_dir,
        data_dir=data_dir,
        log_file=logs_dir / "probe.log",
        evidence_dir=env_root / "evidence",
        retained_dir=env_root / "retained-data",
        plans_dir=env_root / "plans",
        terraform_dir=terraform_dir,
        backend_hcl=backend_hcl,
        backend_example=backend_example,
        protected_paths=[(WORKSPACE_ROOT / rel).resolve() for rel in policy["protected_paths"]],
    )


def print_environment(ctx: EnvContext, expected_account: str | None = None,
                      verified_account: str | None = None) -> None:
    print(f"Environment: {ctx.name} (target={ctx.target}, workspace={ctx.workspace}, region={ctx.region})")
    print(f"Project: {ctx.policy.get('project', 'environment-lifecycle')} (region={ctx.region}, workspace={ctx.workspace})")
    print(f"Persistence profile: {ctx.persistence} — {ctx.profile_cfg.get('description', '')}")
    print(f"State key (display/remote): {ctx.state_key}")
    print(f"Local lifecycle ledger: {ctx.state_file}")
    print(f"Tags: {', '.join(f'{k}={v}' for k, v in sorted(ctx.tags.items()))}")
    if ctx.is_cloud:
        print(f"Account/tenant: expected guard={expected_account or '<missing>'}; verified={verified_account or '<not verified>'}")
        print(f"AWS profile guard: {ctx.aws_profile or '<missing AWS_PROFILE/--aws-profile>'}")
        print(f"Terraform directory: {ctx.terraform_dir}")
        print(f"Backend config (ignored by git): {ctx.backend_hcl}")
    else:
        print("Account/tenant: local only — no cloud account, credentials or billing")
    print("Cost note: no command claims zero provider cost; cloud billing can lag.")


def require_typed_confirmation(ctx: EnvContext, provided: str | None, action: str) -> None:
    token = provided
    if token is None:
        if sys.stdin.isatty():
            try:
                token = input(f"Type the environment name '{ctx.name}' to confirm {action}: ").strip()
            except EOFError as error:
                raise ConfirmationError(f"{action} cancelled: no confirmation input") from error
        else:
            raise ConfirmationError(
                f"{action} requires typed confirmation: pass --confirm {ctx.name} or run interactively"
            )
    if token != ctx.name:
        raise ConfirmationError(f"{action} refused: typed confirmation did not match '{ctx.name}'")


# ---------------------------------------------------------------------------
# Shared HTTP, evidence and local process helpers
# ---------------------------------------------------------------------------

_HTTP_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def http_get(url: str, timeout: float = 5.0) -> dict[str, Any]:
    request = urllib.request.Request(
        url, headers={"Accept": "application/json", "User-Agent": f"env-lifecycle/{VERSION}"}, method="GET"
    )
    try:
        with _HTTP_OPENER.open(request, timeout=timeout) as response:
            status = response.status
            raw = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as error:
        status = error.code
        raw = error.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        return {"ok": False, "status": None, "json": None, "text": "", "error": str(error)}
    parsed = None
    try:
        parsed = json.loads(raw) if raw.strip() else None
    except json.JSONDecodeError:
        parsed = None
    return {
        "ok": 200 <= status < 300,
        "status": status,
        "json": parsed,
        "text": raw[:600],
        "error": None,
    }


def save_evidence(ctx: EnvContext, prefix: str, payload: dict[str, Any]) -> Path:
    ctx.evidence_dir.mkdir(parents=True, exist_ok=True)
    path = ctx.evidence_dir / f"{prefix}-{utc_stamp()}.json"
    record = {
        "schema_version": 1,
        "tool_version": VERSION,
        "generated_at": utc_now(),
        "environment": ctx.name,
        "target": ctx.target,
        "workspace": ctx.workspace,
        "region": ctx.region,
        "persistence_profile": ctx.persistence,
        "tags": ctx.tags,
        "zero_cost_claimed": False,
    }
    record.update(payload)
    write_json_atomic(path, record)
    return path


def read_local_state(ctx: EnvContext) -> dict[str, Any] | None:
    if not ctx.state_file.is_file():
        return None
    try:
        state = read_json(ctx.state_file)
    except (OSError, json.JSONDecodeError) as error:
        raise ExecutionError(f"state file unreadable or corrupt: {ctx.state_file}: {error}") from error
    if not isinstance(state, dict):
        raise ExecutionError(f"state file is not a JSON object: {ctx.state_file}")
    return state


def port_open(host: str, port: int, timeout: float = 0.3) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def process_command_line(pid: int) -> str | None:
    try:
        if os.name == "nt":
            command = [
                "powershell", "-NoProfile", "-Command",
                f"(Get-CimInstance Win32_Process -Filter \"ProcessId={pid}\").CommandLine",
            ]
        else:
            command = ["ps", "-p", str(pid), "-o", "command="]
        completed = subprocess.run(command, capture_output=True, text=True, timeout=8, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if completed.returncode != 0:
        return None
    return completed.stdout.strip()


def probe_is_owned(state: dict[str, Any] | None) -> bool:
    if not state:
        return False
    try:
        pid = int(state.get("pid", 0))
    except (TypeError, ValueError):
        return False
    if not pid_alive(pid):
        return False
    command = process_command_line(pid)
    token = str(state.get("instance_token", ""))
    if not command or not token:
        return False
    return "probe_server.py" in command and "--instance-token" in command and token in command


def print_checks(title: str, items: list[dict[str, Any]]) -> None:
    print(title)
    for item in items:
        if item.get("passed") is None:
            label = "SKIP"
        elif item.get("passed"):
            label = "PASS"
        else:
            label = "FAIL"
        print(f"  [{label}] {item['name']}: {item.get('detail', '')}")


def checks_ok(items: list[dict[str, Any]]) -> bool:
    return all(item.get("passed") is not False for item in items)


def local_check_items(ctx: EnvContext) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    py_ok = sys.version_info >= (3, 10)
    items.append({
        "name": "python",
        "passed": py_ok,
        "detail": f"Python {sys.version.split()[0]} (need >= 3.10)",
    })
    items.append({
        "name": "probe-script",
        "passed": PROBE_SCRIPT.is_file(),
        "detail": str(PROBE_SCRIPT),
    })
    writable = nearest_writable(ctx.state_root)
    items.append({
        "name": "state-root-writable",
        "passed": writable,
        "detail": f"{ctx.state_root} (nearest existing parent writable={writable})",
    })
    # Read-only daemon/port check: never start or modify anything here.
    state = None
    state_error = ""
    try:
        state = read_local_state(ctx)
    except ExecutionError as error:
        state_error = str(error)
    items.append({
        "name": "state-ledger",
        "passed": not state_error,
        "detail": state_error or (f"present, status={state.get('status')}" if state else "not created yet"),
    })
    host = ctx.policy["local"]["host"]
    port = int(state.get("port")) if state and state.get("port") else int(ctx.policy["local"]["default_port"])
    if state and state.get("status") == "running":
        owned = probe_is_owned(state)
        items.append({
            "name": "local-probe",
            "passed": owned,
            "detail": f"state pid={state.get('pid')} owned={owned}; use env status/logs",
        })
        response = http_get(f"http://{host}:{port}/health/ready", timeout=2.0)
        items.append({
            "name": "local-probe-health",
            "passed": response["status"] == 200,
            "detail": f"GET http://{host}:{port}/health/ready -> {response['status']}",
        })
    else:
        occupied = port_open(host, port)
        items.append({
            "name": "local-port",
            "passed": not occupied,
            "detail": f"{host}:{port} {'occupied by unknown process' if occupied else 'free'}",
        })
    items.append({
        "name": "cloud-boundary",
        "passed": True,
        "detail": "local target uses loopback only; no AWS credentials/account/API touched",
    })
    return items


def local_plan_lines(ctx: EnvContext, state: dict[str, Any] | None, port: int) -> list[str]:
    lines = [f"Plan for {ctx.name} (local-demo, profile={ctx.persistence}):"]
    if probe_is_owned(state):
        lines.append(f"  - Probe already running: pid={state.get('pid')}, http://{ctx.policy['local']['host']}:{state.get('port')}")
        lines.append("  - Up will verify health/smoke, run smoke tests and add evidence (no duplicate process).")
    elif state and state.get("status") == "running":
        lines.append("  - State says running, but the recorded process is not verified as this probe (will not kill it).")
        lines.append("  - Start is blocked until the stale state/port is reviewed.")
    else:
        lines.append(f"  - Start 1 loopback-only synthetic probe on {ctx.policy['local']['host']}:{port}")
        lines.append(f"  - Create runtime log and synthetic marker under {ctx.runtime_dir}")
    lines.append("  - Preserve source, IaC, lifecycle policy and existing evidence files.")
    if ctx.persistence == "retain-demo-data":
        lines.append("  - Down will preserve synthetic data under retained-data/ (local disk only).")
    else:
        lines.append("  - Down will delete disposable runtime data for ephemeral-demo.")
    lines.append("  - Run HTTP smoke tests (/health/live, /health/ready, /api/info, /api/synthetic, 404 negative).")
    lines.append("  - Save JSON evidence under evidence/.")
    lines.append("Cost: USD 0 and no cloud resource; loopback process and local disk only.")
    return lines


def smoke_local(ctx: EnvContext, state: dict[str, Any]) -> list[dict[str, Any]]:
    host = str(state.get("host") or ctx.policy["local"]["host"])
    port = int(state["port"])
    base = f"http://{host}:{port}"
    results: list[dict[str, Any]] = []

    live = http_get(f"{base}/health/live", timeout=3.0)
    live_json = live.get("json") or {}
    results.append({
        "name": "health-live",
        "url": f"{base}/health/live",
        "status": live["status"],
        "passed": live["status"] == 200 and live_json.get("status") == "UP"
        and live_json.get("environment") == ctx.name and live_json.get("profile") == ctx.persistence,
        "detail": json.dumps(live_json, sort_keys=True) if live_json else str(live.get("error")),
    })

    ready = http_get(f"{base}/health/ready", timeout=3.0)
    ready_json = ready.get("json") or {}
    results.append({
        "name": "health-ready",
        "url": f"{base}/health/ready",
        "status": ready["status"],
        "passed": ready["status"] == 200 and ready_json.get("status") == "READY",
        "detail": json.dumps(ready_json, sort_keys=True) if ready_json else str(ready.get("error")),
    })

    info = http_get(f"{base}/api/info", timeout=3.0)
    info_json = info.get("json") or {}
    results.append({
        "name": "api-info",
        "url": f"{base}/api/info",
        "status": info["status"],
        "passed": info["status"] == 200 and info_json.get("environment") == ctx.name
        and info_json.get("profile") == ctx.persistence and info_json.get("synthetic_only") is True
        and info_json.get("pid") == state.get("pid"),
        "detail": "synthetic_only=true, environment/profile/pid match state"
        if info_json else str(info.get("error")),
    })

    synthetic = http_get(f"{base}/api/synthetic", timeout=3.0)
    synthetic_json = ((synthetic.get("json") or {}).get("data") or {})
    results.append({
        "name": "synthetic-data",
        "url": f"{base}/api/synthetic",
        "status": synthetic["status"],
        "passed": synthetic["status"] == 200 and synthetic_json.get("synthetic") is True
        and synthetic_json.get("environment") == ctx.name,
        "detail": "local synthetic marker readable",
    })

    missing = http_get(f"{base}/api/not-found", timeout=3.0)
    results.append({
        "name": "negative-404",
        "url": f"{base}/api/not-found",
        "status": missing["status"],
        "passed": missing["status"] == 404,
        "detail": "unknown path rejected with JSON 404",
    })
    return results


def terminate_child_process(proc: subprocess.Popen[Any]) -> None:
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass


def start_local_probe(ctx: EnvContext, port: int) -> dict[str, Any]:
    host = ctx.policy["local"]["host"]
    if port < 1 or port > 65535:
        raise UsageError(f"invalid port: {port}")
    if port_open(host, port):
        raise ExecutionError(f"cannot start probe: {host}:{port} is already in use")
    ctx.logs_dir.mkdir(parents=True, exist_ok=True)
    ctx.data_dir.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(16)
    command = [
        sys.executable, str(PROBE_SCRIPT), "--host", host, "--port", str(port),
        "--environment", ctx.name, "--profile", ctx.persistence,
        "--instance-token", token, "--data-dir", str(ctx.data_dir),
    ]
    creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) if os.name == "nt" else 0
    with ctx.log_file.open("ab") as log_handle:
        proc = subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            start_new_session=(os.name != "nt"),
            creationflags=creationflags,
        )
    timeout = float(ctx.policy["local"]["startup_timeout_seconds"])
    deadline = time.monotonic() + timeout
    ready = False
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            break
        response = http_get(f"http://{host}:{port}/health/ready", timeout=1.0)
        if response["status"] == 200:
            ready = True
            break
        time.sleep(0.15)
    if not ready:
        terminate_child_process(proc)
        raise ExecutionError(
            f"local probe failed to become ready within {timeout}s; log tail:\n{tail_file(ctx.log_file, 15)}"
        )
    state = {
        "schema_version": 1,
        "environment": ctx.name,
        "target": "local",
        "workspace": ctx.workspace,
        "region": "local",
        "account": "local-only-no-cloud",
        "persistence_profile": ctx.persistence,
        "tags": ctx.tags,
        "state_key": ctx.state_key,
        "status": "running",
        "pid": proc.pid,
        "port": port,
        "host": host,
        "instance_token": token,
        "started_at": utc_now(),
        "stopped_at": None,
        "runtime_dir": str(ctx.runtime_dir),
        "log_file": str(ctx.log_file),
        "data_dir": str(ctx.data_dir),
        "evidence_dir": str(ctx.evidence_dir),
        "tool_version": VERSION,
    }
    write_json_atomic(ctx.state_file, state)
    return state


def stop_local_probe(ctx: EnvContext, state: dict[str, Any] | None) -> dict[str, Any]:
    if not state or not state.get("pid"):
        return {"was_running": False, "detail": "no recorded local process"}
    try:
        pid = int(state["pid"])
    except (TypeError, ValueError):
        return {"was_running": False, "detail": "recorded pid is invalid"}
    if not pid_alive(pid):
        return {"was_running": False, "detail": f"pid {pid} is not running"}
    if not probe_is_owned(state):
        raise ExecutionError(
            f"refusing to signal pid {pid}: command line does not match this environment's probe instance token"
        )
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError as error:
        raise ExecutionError(f"could not send SIGTERM to pid {pid}: {error}") from error
    deadline = time.monotonic() + 5.0
    while time.monotonic() < deadline and pid_alive(pid):
        time.sleep(0.1)
    forced = False
    if pid_alive(pid):
        forced = True
        try:
            os.kill(pid, getattr(signal, "SIGKILL", signal.SIGTERM))
        except OSError as error:
            raise ExecutionError(f"could not force-stop pid {pid}: {error}") from error
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline and pid_alive(pid):
            time.sleep(0.1)
    if pid_alive(pid):
        raise ExecutionError(f"probe pid {pid} is still alive after stop attempt")
    return {
        "was_running": True,
        "pid": pid,
        "forced_kill": forced,
        "detail": f"pid {pid} stopped; verified not alive",
    }

# ---------------------------------------------------------------------------
# Local residuals and offline contract checks
# ---------------------------------------------------------------------------

def local_residual_rows(ctx: EnvContext, state: dict[str, Any] | None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    policy_rows = {row["id"]: row for row in ctx.policy["local_residual"]}

    if state and state.get("pid"):
        pid = int(state["pid"])
        if probe_is_owned(state):
            rows.append({
                "id": "probe-process",
                "title": policy_rows["probe-process"]["title"],
                "owner": policy_rows["probe-process"]["owner"],
                "billing": policy_rows["probe-process"]["billing"],
                "status": "FOUND",
                "expected": True,
                "detail": f"local probe pid={pid} is active (environment is up)",
                "manual_action": policy_rows["probe-process"]["action"],
            })
        elif pid_alive(pid):
            rows.append({
                "id": "probe-process",
                "title": policy_rows["probe-process"]["title"],
                "owner": policy_rows["probe-process"]["owner"],
                "billing": policy_rows["probe-process"]["billing"],
                "status": "UNKNOWN",
                "expected": False,
                "detail": f"pid {pid} is alive but its command line/token is not verified as this probe",
                "manual_action": "Inspect pid manually; do not kill unrelated processes; recreate state after review.",
            })
        else:
            rows.append({
                "id": "probe-process",
                "title": policy_rows["probe-process"]["title"],
                "owner": policy_rows["probe-process"]["owner"],
                "billing": policy_rows["probe-process"]["billing"],
                "status": "CLEAN",
                "expected": True,
                "detail": f"recorded pid {pid} is not running",
                "manual_action": policy_rows["probe-process"]["action"],
            })
    else:
        rows.append({
            "id": "probe-process",
            "title": policy_rows["probe-process"]["title"],
            "owner": policy_rows["probe-process"]["owner"],
            "billing": policy_rows["probe-process"]["billing"],
            "status": "CLEAN",
            "expected": True,
            "detail": "no recorded probe pid",
            "manual_action": policy_rows["probe-process"]["action"],
        })

    runtime_exists = ctx.runtime_dir.exists()
    running_expected = bool(state and state.get("status") == "running" and probe_is_owned(state))
    rows.append({
        "id": "runtime-data",
        "title": policy_rows["runtime-data"]["title"],
        "owner": policy_rows["runtime-data"]["owner"],
        "billing": policy_rows["runtime-data"]["billing"],
        "status": "FOUND" if runtime_exists else "CLEAN",
        "expected": (not runtime_exists) or running_expected,
        "detail": f"runtime directory exists: {ctx.runtime_dir}" if runtime_exists else "runtime directory absent",
        "manual_action": policy_rows["runtime-data"]["action"],
    })

    retained_entries = sorted(ctx.retained_dir.iterdir()) if ctx.retained_dir.is_dir() else []
    rows.append({
        "id": "retained-data",
        "title": policy_rows["retained-data"]["title"],
        "owner": policy_rows["retained-data"]["owner"],
        "billing": policy_rows["retained-data"]["billing"],
        "status": "FOUND" if retained_entries else "CLEAN",
        "expected": ctx.persistence == "retain-demo-data" or not retained_entries,
        "detail": f"{len(retained_entries)} retained snapshot(s) under {ctx.retained_dir}"
        if retained_entries else "no retained snapshots",
        "manual_action": policy_rows["retained-data"]["action"],
    })

    evidence_files = sorted(ctx.evidence_dir.glob("*.json")) if ctx.evidence_dir.is_dir() else []
    rows.append({
        "id": "evidence",
        "title": policy_rows["evidence"]["title"],
        "owner": policy_rows["evidence"]["owner"],
        "billing": policy_rows["evidence"]["billing"],
        "status": "FOUND" if evidence_files else "CLEAN",
        "expected": True,
        "detail": f"{len(evidence_files)} evidence file(s) retained under {ctx.evidence_dir}",
        "manual_action": policy_rows["evidence"]["action"],
    })

    temp_files: list[str] = []
    if ctx.env_root.is_dir():
        for candidate in ctx.env_root.rglob("*"):
            if candidate.is_file() and (
                candidate.name.endswith((".tmp", ".part", ".tfplan"))
                or candidate.name.startswith(".") and candidate.suffix == ".tmp"
            ):
                temp_files.append(str(candidate.relative_to(ctx.env_root)))
    rows.append({
        "id": "temp-files",
        "title": policy_rows["temp-files"]["title"],
        "owner": policy_rows["temp-files"]["owner"],
        "billing": policy_rows["temp-files"]["billing"],
        "status": "FOUND" if temp_files else "CLEAN",
        "expected": not temp_files,
        "detail": f"leftover temp/plan files: {', '.join(temp_files[:10])}" if temp_files else "none",
        "manual_action": policy_rows["temp-files"]["action"],
    })

    if state is None:
        rows.append({
            "id": "state-ledger",
            "title": "Local lifecycle state ledger",
            "owner": "course learner",
            "billing": "none (local disk)",
            "status": "CLEAN",
            "expected": True,
            "detail": "not created yet",
            "manual_action": "No action; env up creates it.",
        })
    return rows


def local_residual_report(ctx: EnvContext, state: dict[str, Any] | None) -> dict[str, Any]:
    rows = local_residual_rows(ctx, state)
    return {
        "generated_at": utc_now(),
        "environment": ctx.name,
        "target": "local",
        "cloud_executed": False,
        "rows": rows,
        "summary": summarize_rows(rows),
        "billing_lag_hours": ctx.policy["cloud"]["billing_lag_hours"],
        "settlement_note": ctx.policy["cloud"]["settlement_note"],
        "zero_cost_claimed": False,
        "note": "Local loopback/disk check only. No AWS account, API, cloud resource or provider billing was inspected; local checks cannot prove cloud zero cost.",
    }


def summarize_rows(rows: list[dict[str, Any]]) -> dict[str, int]:
    summary = {"found": 0, "clean": 0, "unknown": 0, "manual_review": 0, "unexpected": 0}
    for row in rows:
        status = str(row.get("status", "")).lower()
        if status in summary:
            summary[status] += 1
        if status in {"found", "unknown"} and not row.get("expected", False):
            summary["unexpected"] += 1
    return summary


def run_local_cleanup(ctx: EnvContext, state: dict[str, Any] | None) -> dict[str, Any]:
    actions: list[dict[str, Any]] = []
    stopped = stop_local_probe(ctx, state)
    actions.append({"action": "stop-probe", **stopped})
    retained_path: str | None = None
    if ctx.runtime_dir.exists():
        if ctx.persistence == "retain-demo-data" and ctx.data_dir.is_dir():
            stamp = utc_stamp()
            dest = ctx.retained_dir / stamp
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(ctx.data_dir), str(dest))
            retained_path = str(dest)
            actions.append({"action": "retain-data", "path": retained_path,
                            "detail": "synthetic local data retained for explicit recreate path"})
        remove_tree_safe(ctx.runtime_dir, ctx.state_root)
        actions.append({"action": "remove-runtime", "path": str(ctx.runtime_dir)})
    return {"actions": actions, "retained_path": retained_path}


def run_contract_checks(ctx: EnvContext) -> list[dict[str, Any]]:
    policy = ctx.policy
    items: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        items.append({"name": name, "passed": passed, "detail": detail})

    add("schema", policy.get("schema_version") == 1, f"schema_version={policy.get('schema_version')}")
    add("allowlist", set(policy["allowed_environments"]) == {"local-demo", "aws-dev"},
        f"allowed={sorted(policy['allowed_environments'])}")
    add("refuse-names", {"prod", "production", "shared", "unknown"} <= set(policy["refused_environment_names"]),
        f"refused names={policy['refused_environment_names']}")
    add("production-profile-disabled", not policy["persistence_profiles"].get("production", {}).get("allowed", False),
        "production persistence profile allowed=false")
    add("cloud-profile-allowlist", policy["cloud"]["allowed_profiles"] == ["ephemeral-demo"],
        f"cloud allowed profiles={policy['cloud']['allowed_profiles']}")
    add("cloud-guards", bool(policy["cloud"].get("guard_environment_variable"))
        and bool(policy["cloud"].get("read_guard_environment_variable")),
        f"write={policy['cloud'].get('guard_environment_variable')}, read={policy['cloud'].get('read_guard_environment_variable')}")
    missing_paths = [str(path) for path in ctx.protected_paths if not path.exists()]
    add("protected-paths-exist", not missing_paths, f"missing={missing_paths}" if missing_paths else f"{len(ctx.protected_paths)} protected paths present")
    terraform_dir = WORKSPACE_ROOT / "05_INFRASTRUCTURE/terraform/environments/aws-dev"
    locals_text = (terraform_dir / "locals.tf").read_text(encoding="utf-8") if (terraform_dir / "locals.tf").is_file() else ""
    add("terraform-tags", all(token in locals_text for token in ("iac-owner", "data-class", "cost-center")),
        "aws-dev locals define iac-owner/data-class/cost-center tags")
    contract_text = (WORKSPACE_ROOT / "06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md").read_text(encoding="utf-8") if (WORKSPACE_ROOT / "06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md").is_file() else ""
    add("lifecycle-contract", "ephemeral-demo" in contract_text and "residual-check" in contract_text,
        "06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md present with persistence/residual contract")
    category_ids = {row["id"] for row in policy["residual_categories"]}
    add("residual-categories", REQUIRED_RESIDUAL_IDS <= category_ids,
        f"categories={len(category_ids)} required={len(REQUIRED_RESIDUAL_IDS)}")
    command_violations: list[str] = []
    command_total = 0
    for category in policy["residual_categories"]:
        for command_text in category["commands"]:
            command_total += 1
            try:
                tokens = shlex.split(command_text)
            except ValueError as error:
                command_violations.append(f"{category['id']}: unparsable command: {error}")
                continue
            reason = forbidden_policy_command(tokens)
            if reason:
                command_violations.append(f"{category['id']}: {reason}")
            if "--output" not in tokens or "--region" not in tokens:
                command_violations.append(f"{category['id']}: command missing --region/--output")
    add("residual-commands-readonly", not command_violations,
        f"{command_total} policy commands allowlisted read-only" if not command_violations
        else "; ".join(command_violations[:5]))
    manual_only = [row["id"] for row in policy["residual_categories"] if not row["commands"]]
    add("manual-review-categories", bool(manual_only),
        f"non-AWS/external categories reported MANUAL_REVIEW: {manual_only}")
    example_text = (terraform_dir / "backend.hcl.example").read_text(encoding="utf-8") if (terraform_dir / "backend.hcl.example").is_file() else ""
    example_key_match = re.search(r'^\s*key\s*=\s*"([^"]+)"', example_text, re.MULTILINE)
    expected_state_key = str(policy["allowed_environments"]["aws-dev"]["state_key"])
    add("backend-example-key", bool(example_key_match and example_key_match.group(1) == expected_state_key),
        f"backend.hcl.example key={example_key_match.group(1) if example_key_match else '<missing>'} expected={expected_state_key}")
    outputs_text = (terraform_dir / "outputs.tf").read_text(encoding="utf-8") if (terraform_dir / "outputs.tf").is_file() else ""
    required_outputs = (
        "edge_enabled", "edge_api_invoke_url", "runtime_cluster_name",
        "runtime_service_count", "observability_alarm_count", "log_group_names",
    )
    missing_outputs = [name for name in required_outputs if f'output "{name}"' not in outputs_text]
    add("terraform-status-smoke-outputs", not missing_outputs,
        "required runtime/edge/observability outputs present" if not missing_outputs
        else f"missing outputs: {missing_outputs}")
    add("billing-lag-disclosed", "lag" in policy["cloud"]["settlement_note"].lower()
        and policy["cloud"]["billing_lag_hours"] > 0,
        f"billing_lag_hours={policy['cloud']['billing_lag_hours']}")
    local_ids = {row["id"] for row in policy["local_residual"]}
    add("local-residual-categories", {"probe-process", "runtime-data", "retained-data", "evidence", "temp-files"} <= local_ids,
        f"local residual ids={sorted(local_ids)}")
    for name in ("production", "shared", "unknown"):
        refused = False
        try:
            resolve_environment_name(policy, name)
        except RefusalError:
            refused = True
        add(f"refuse-{name}", refused, f"environment {name!r} refused={refused}")
    add("task-policy-prod", ctx.name != "production" and ctx.persistence != "production",
        f"selected environment={ctx.name}, persistence={ctx.persistence}")
    return items


def forbidden_policy_command(tokens: list[str]) -> str | None:
    if len(tokens) < 3 or tokens[0] != "aws":
        return "command must start with 'aws <service> <read-verb>'"
    service, verb = tokens[1], tokens[2]
    if (service, verb) not in ALLOWED_AWS_VERBS:
        return f"AWS operation is not allowlisted as read-only: {service} {verb}"
    return None

# ---------------------------------------------------------------------------
# Cloud guardrails, preflight, Terraform and read-only AWS helpers
# ---------------------------------------------------------------------------

def require_cloud_read(ctx: EnvContext, args: argparse.Namespace, write_implies_read: bool = False) -> None:
    cloud = ctx.policy["cloud"]
    allow = bool(getattr(args, "cloud_read", False)) or os.environ.get(cloud["read_guard_environment_variable"]) == "1"
    if write_implies_read and os.environ.get(cloud["guard_environment_variable"]) == "1":
        allow = True
    if not allow:
        raise GuardError(
            "live AWS read blocked before any AWS call: set "
            f"{cloud['read_guard_environment_variable']}=1 (or pass --cloud-read) only after account, region, profile and budget approval"
        )


def require_cloud_write(ctx: EnvContext) -> None:
    guard = ctx.policy["cloud"]["guard_environment_variable"]
    if os.environ.get(guard) != "1":
        raise GuardError(
            f"cloud mutation blocked before any AWS call: set {guard}=1 only after explicit approval of account, region, budget, expiry and reviewed plan"
        )


def run_command(command: list[str], cwd: Path | None = None, env: dict[str, str] | None = None,
                timeout: int = 120, check: bool = True) -> subprocess.CompletedProcess[str]:
    try:
        completed = subprocess.run(
            command, cwd=str(cwd) if cwd else None, env=env, capture_output=True,
            text=True, timeout=timeout, check=False,
        )
    except FileNotFoundError as error:
        raise ExecutionError(f"command not found: {command[0]}") from error
    except subprocess.TimeoutExpired as error:
        raise ExecutionError(f"command timed out after {timeout}s: {command[0]} {command[1] if len(command) > 1 else ''}") from error
    if check and completed.returncode != 0:
        stderr = (completed.stderr or completed.stdout or "").strip()
        raise ExecutionError(
            f"command failed (exit {completed.returncode}): {' '.join(command[:4])}... {stderr[-1200:]}"
        )
    return completed


def tool_version(name: str) -> tuple[str | None, str]:
    path = shutil.which(name)
    if not path:
        return None, "not found on PATH"
    try:
        completed = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        return path, f"version check failed: {error}"
    text = (completed.stdout or completed.stderr or "").strip().splitlines()
    return path, text[0] if text else f"exit {completed.returncode}"


def parse_backend_hcl(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("//") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip('"')
        values[key.strip()] = value
    return values


def cloud_expected_account(ctx: EnvContext, args: argparse.Namespace) -> str | None:
    value = getattr(args, "expected_account", None) or os.environ.get(
        ctx.policy["cloud"]["expected_account_environment_variable"]
    )
    return value.strip() if value else None


def cloud_aws_profile(args: argparse.Namespace) -> str | None:
    value = getattr(args, "aws_profile", None) or os.environ.get("AWS_PROFILE")
    return value.strip() if value else None


def cloud_expiry(ctx: EnvContext, args: argparse.Namespace) -> str | None:
    value = getattr(args, "expiry", None) or os.environ.get(
        ctx.policy["cloud"]["expiry_environment_variable"]
    ) or ctx.tags.get("expiry")
    if value and "<" not in value and "REPLACE" not in value.upper():
        return value.strip()
    return None


def cloud_check_items(ctx: EnvContext, args: argparse.Namespace, require_future_expiry: bool = True) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    """Run static checks and then (only) the read-only STS caller identity call.

    Callers must enforce require_cloud_read() first. No file is written here.
    """
    items: list[dict[str, Any]] = []
    live: dict[str, Any] | None = None

    def add(name: str, passed: bool, detail: str) -> None:
        items.append({"name": name, "passed": passed, "detail": detail})

    expected_account = cloud_expected_account(ctx, args)
    profile = cloud_aws_profile(args)
    expiry = cloud_expiry(ctx, args)
    add("environment-allowlisted", ctx.name in ctx.policy["allowed_environments"], ctx.name)
    add("cloud-persistence", ctx.persistence in ctx.policy["cloud"]["allowed_profiles"],
        f"profile={ctx.persistence}; allowed={ctx.policy['cloud']['allowed_profiles']}")
    account_ok = bool(expected_account and ACCOUNT_PATTERN.match(expected_account))
    add("expected-account", account_ok,
        f"expected 12-digit account via {ctx.policy['cloud']['expected_account_environment_variable']} or --expected-account: {expected_account or 'missing'}")
    expiry_ok = False
    expiry_detail = "missing expiry"
    if expiry:
        try:
            expiry_date = validate_iso_date(expiry)
            past = expiry_date < date.today()
            expiry_ok = (not past) if require_future_expiry else True
            expiry_detail = f"expiry={expiry}; today={date.today().isoformat()}; past={past}; future_required={require_future_expiry}"
        except UsageError as error:
            expiry_detail = str(error)
    add("expiry-tag", expiry_ok, expiry_detail)

    terraform_path, terraform_version = tool_version("terraform")
    add("terraform-cli", bool(terraform_path), f"{terraform_path or 'missing'} ({terraform_version})")
    aws_path, aws_version = tool_version("aws")
    aws_v2 = bool(aws_path) and (aws_version.startswith("aws-cli/2") or (aws_path or "").endswith("aws") and "aws-cli/2" in aws_version)
    add("aws-cli-v2", aws_v2, f"{aws_path or 'missing'} ({aws_version}); v2 required")
    add("aws-profile", bool(profile), f"AWS_PROFILE/--aws-profile={profile or 'missing'}")
    add("terraform-dir", bool(ctx.terraform_dir and ctx.terraform_dir.is_dir()), str(ctx.terraform_dir))
    backend_ok = bool(ctx.backend_hcl and ctx.backend_hcl.is_file())
    add("backend-hcl", backend_ok,
        f"{ctx.backend_hcl} exists={backend_ok}; create ignored copy from {ctx.backend_example} after approved bootstrap")
    if backend_ok and ctx.backend_hcl is not None:
        try:
            backend = parse_backend_hcl(ctx.backend_hcl)
            key_ok = backend.get("key") == ctx.state_key
            placeholder = any("<" in value or "REPLACE" in value.upper() for value in backend.values())
            add("backend-state-key", key_ok, f"backend key={backend.get('key', '<missing>')} expected={ctx.state_key}")
            add("backend-placeholders", not placeholder, "no <...>/REPLACE placeholders in backend.hcl" if not placeholder else "backend.hcl still has placeholders")
        except OSError as error:
            add("backend-state-key", False, f"cannot read backend.hcl: {error}")
    else:
        add("backend-state-key", False, "backend.hcl missing")
        add("backend-placeholders", False, "backend.hcl missing")

    static_ready = account_ok and bool(profile) and aws_v2
    if static_ready and aws_path:
        env = os.environ.copy()
        env.update({"AWS_PROFILE": profile or "", "AWS_REGION": ctx.region, "AWS_DEFAULT_REGION": ctx.region,
                    "AWS_PAGER": "", "AWS_EC2_METADATA_DISABLED": "true"})
        try:
            completed = run_command(
                [aws_path, "sts", "get-caller-identity", "--profile", profile or "", "--region", ctx.region, "--output", "json"],
                env=env, timeout=30, check=False,
            )
            if completed.returncode != 0:
                add("sts-identity", False, f"aws sts get-caller-identity failed: {(completed.stderr or completed.stdout).strip()[-400:]}")
            else:
                identity = json.loads(completed.stdout)
                account = str(identity.get("Account", ""))
                arn = str(identity.get("Arn", ""))
                if account != expected_account:
                    add("sts-identity", False, f"account mismatch: actual={account}, expected={expected_account}")
                elif arn.endswith(":root"):
                    add("sts-identity", False, f"root identity is refused: {arn}")
                else:
                    add("sts-identity", True, f"account={account}; arn={arn}")
                    live = {"account": account, "arn": arn, "user_id": str(identity.get("UserId", "")),
                            "profile": profile, "region": ctx.region}
        except (json.JSONDecodeError, ExecutionError) as error:
            add("sts-identity", False, f"could not verify account: {error}")
    else:
        add("sts-identity", False, "skipped: need approved account guard, AWS profile and AWS CLI v2")
    return items, live


def ensure_cloud_preflight(ctx: EnvContext, args: argparse.Namespace, allow_write: bool,
                           require_future_expiry: bool = True) -> dict[str, Any]:
    if allow_write:
        require_cloud_write(ctx)
    require_cloud_read(ctx, args, write_implies_read=allow_write)
    items, live = cloud_check_items(ctx, args, require_future_expiry=require_future_expiry)
    failures = [item for item in items if not item.get("passed")]
    if failures or live is None:
        details = "; ".join(f"{item['name']}: {item['detail']}" for item in failures)
        raise ExecutionError(f"cloud preflight failed (no mutation): {details or 'live identity unavailable'}")
    return live


def cloud_account_last4(live: dict[str, Any]) -> str:
    return str(live.get("account", ""))[-4:]


def terraform_env(ctx: EnvContext) -> dict[str, str]:
    env = os.environ.copy()
    env.update({
        "TF_IN_AUTOMATION": "1", "TF_INPUT": "0", "CHECKPOINT_DISABLE": "1",
        "AWS_REGION": ctx.region, "AWS_DEFAULT_REGION": ctx.region,
        "AWS_PAGER": "", "AWS_EC2_METADATA_DISABLED": "true",
    })
    if ctx.aws_profile:
        env["AWS_PROFILE"] = ctx.aws_profile
    return env


def run_terraform(ctx: EnvContext, tf_args: list[str], timeout: int = 900, check: bool = True) -> subprocess.CompletedProcess[str]:
    if not ctx.terraform_dir:
        raise ExecutionError("terraform directory is not configured for this environment")
    terraform_path, _ = tool_version("terraform")
    if not terraform_path:
        raise ExecutionError("terraform CLI not found on PATH")
    return run_command([terraform_path, f"-chdir={ctx.terraform_dir}", *tf_args],
                       env=terraform_env(ctx), timeout=timeout, check=check)


def terraform_init(ctx: EnvContext) -> None:
    if not ctx.backend_hcl or not ctx.backend_hcl.is_file():
        raise ExecutionError(f"missing backend config: {ctx.backend_hcl}")
    run_terraform(ctx, ["init", "-input=false", f"-backend-config={ctx.backend_hcl}", "-no-color"], timeout=300)


def terraform_plan(ctx: EnvContext, destroy: bool = False, out_file: Path | None = None) -> subprocess.CompletedProcess[str]:
    tf_args = ["plan", "-input=false", "-lock-timeout=60s", "-no-color"]
    if destroy:
        tf_args.append("-destroy")
    if out_file is not None:
        tf_args.extend(["-out", str(out_file)])
    return run_terraform(ctx, tf_args, timeout=900)


def terraform_show_plan(ctx: EnvContext, plan_file: Path) -> str:
    completed = run_terraform(ctx, ["show", "-no-color", str(plan_file)], timeout=120)
    return completed.stdout or ""


def terraform_apply_plan(ctx: EnvContext, plan_file: Path) -> subprocess.CompletedProcess[str]:
    return run_terraform(ctx, ["apply", "-input=false", "-lock-timeout=60s", "-no-color", str(plan_file)], timeout=1800)


def terraform_outputs(ctx: EnvContext) -> dict[str, Any]:
    completed = run_terraform(ctx, ["output", "-json", "-no-color"], timeout=120)
    try:
        raw = json.loads(completed.stdout or "{}")
    except json.JSONDecodeError as error:
        raise ExecutionError(f"terraform output -json is invalid JSON: {error}") from error
    return {key: value.get("value") for key, value in raw.items() if isinstance(value, dict)}


def new_plan_file(ctx: EnvContext, action: str) -> Path:
    ctx.plans_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(ctx.plans_dir, 0o700)
    path = ctx.plans_dir / f"{action}-{utc_stamp()}.tfplan"
    return path


def safe_remove_plan(ctx: EnvContext, plan_file: Path | None) -> None:
    if plan_file and plan_file.exists():
        try:
            plan_file.unlink()
        except OSError:
            pass


def plan_summary(plan_text: str) -> dict[str, Any]:
    lines = plan_text.splitlines()
    return {
        "sha256": hashlib.sha256(plan_text.encode("utf-8")).hexdigest(),
        "line_count": len(lines),
        "resource_actions": sum(1 for line in lines if line.startswith("  # ") and " will be " in line),
        "plan_tail": lines[-12:],
    }


def aws_cli_path() -> str:
    path, version = tool_version("aws")
    if not path or "aws-cli/2" not in version:
        raise ExecutionError("AWS CLI v2 is required but not found on PATH")
    return path


def aws_env(ctx: EnvContext, profile: str) -> dict[str, str]:
    env = os.environ.copy()
    env.update({
        "AWS_PROFILE": profile,
        "AWS_REGION": ctx.region,
        "AWS_DEFAULT_REGION": ctx.region,
        "AWS_PAGER": "",
        "AWS_EC2_METADATA_DISABLED": "true",
    })
    return env


def run_aws(ctx: EnvContext, profile: str, service_args: list[str], timeout: int = 45,
            check: bool = True) -> subprocess.CompletedProcess[str]:
    command = [aws_cli_path(), *service_args, "--profile", profile, "--region", ctx.region, "--output", "json"]
    return run_command(command, env=aws_env(ctx, profile), timeout=timeout, check=check)


def run_policy_aws_command(ctx: EnvContext, profile: str, command_text: str, account: str,
                           timeout: int = 45) -> subprocess.CompletedProcess[str]:
    substituted = command_text.replace("{region}", ctx.region).replace("{account}", account)
    tokens = shlex.split(substituted)
    reason = forbidden_policy_command(tokens)
    if reason:
        raise ExecutionError(f"refused policy command: {reason}")
    # Normalize away embedded --region/--output pairs; keep --query and service args.
    normalized: list[str] = []
    skip_next = False
    for token in tokens[1:]:
        if skip_next:
            skip_next = False
            continue
        if token in {"--region", "--output"}:
            skip_next = True
            continue
        normalized.append(token)
    command = [aws_cli_path(), *normalized, "--profile", profile, "--region", ctx.region, "--output", "json"]
    return run_command(command, env=aws_env(ctx, profile), timeout=timeout, check=False)


def result_count(data: Any) -> int:
    if data is None:
        return 0
    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        if not data:
            return 0
        preferred = (
            "ResourceTagMappingList", "Keys", "Aliases", "SecretList", "items", "repositories",
            "TableNames", "Backups", "BackupSummaries", "DBInstances", "DBSnapshots",
            "DBInstanceAutomatedBackups", "LoadBalancers", "NatGateways", "Addresses",
            "SecurityGroups", "VpcEndpoints", "Vpcs", "NetworkInterfaces", "logGroups",
            "MetricAlarms", "DashboardEntries", "Budgets", "HostedZones",
            "CertificateSummaryList", "ApplicationSummaries", "Reservations",
        )
        for key in preferred:
            if key in data and isinstance(data[key], list):
                return len(data[key])
        return sum(len(value) for value in data.values() if isinstance(value, list))
    return 1


def cloud_smoke(ctx: EnvContext, profile: str, outputs: dict[str, Any]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    edge_url = outputs.get("edge_api_invoke_url")
    if outputs.get("edge_enabled") and edge_url:
        base = str(edge_url).rstrip("/")
        health = http_get(f"{base}/health", timeout=15.0)
        results.append({
            "name": "edge-health",
            "url": f"{base}/health",
            "status": health["status"],
            "passed": health["status"] == 200,
            "detail": "GET /health should return 200 from internal ALB route" if health["status"] == 200
            else f"unexpected status/error: {health.get('error') or health.get('text')}",
        })
        protected = http_get(f"{base}/v1/products", timeout=15.0)
        results.append({
            "name": "edge-jwt-missing-token",
            "url": f"{base}/v1/products",
            "status": protected["status"],
            "passed": protected["status"] in {401, 403},
            "detail": "protected route must reject a missing token with 401/403; no token or secret is used or printed",
        })
    else:
        results.append({
            "name": "edge-smoke",
            "url": None,
            "status": None,
            "passed": None,
            "detail": "edge_enabled is false/null; edge HTTP smoke skipped (not a pass). Live 429/rate-limit proof is reference 47 only.",
        })
    return results

# ---------------------------------------------------------------------------
# Residual inventory (local and live AWS read-only)
# ---------------------------------------------------------------------------

def collect_cloud_residual(ctx: EnvContext, profile: str, live: dict[str, Any]) -> dict[str, Any]:
    account = str(live["account"])
    rows: list[dict[str, Any]] = []
    unknown_errors: list[str] = []

    for category in ctx.policy["residual_categories"]:
        owner = category["owner"]
        billing = category["billing"]
        if not category["commands"]:
            rows.append({
                "id": category["id"],
                "title": category["title"],
                "owner": owner,
                "billing": billing,
                "status": "MANUAL_REVIEW",
                "expected": False,
                "detail": "No AWS API discovery command exists for this external/SaaS category.",
                "manual_action": category["manual_action"],
            })
            continue
        found_count = 0
        unknown = False
        details: list[str] = []
        for command_text in category["commands"]:
            command_tokens = shlex.split(command_text)
            operation = "aws " + " ".join(command_tokens[1:3]) if len(command_tokens) >= 3 else "invalid-command"
            try:
                completed = run_policy_aws_command(ctx, profile, command_text, account)
            except Exception as error:
                unknown = True
                details.append(f"{operation}: error {error}")
                continue
            if completed.returncode != 0:
                unknown = True
                error_tail = (completed.stderr or completed.stdout or "").strip()[-260:]
                details.append(f"{operation}: exit {completed.returncode} {error_tail}")
                continue
            stdout = (completed.stdout or "").strip()
            try:
                data = json.loads(stdout) if stdout else None
            except json.JSONDecodeError:
                unknown = True
                details.append(f"{operation}: non-JSON output (len={len(stdout)})")
                continue
            count = result_count(data)
            found_count += count
            details.append(f"{operation}: {count} item(s)")
        if found_count > 0:
            status = "FOUND"
        elif unknown:
            status = "UNKNOWN"
        else:
            status = "CLEAN"
        rows.append({
            "id": category["id"],
            "title": category["title"],
            "owner": owner,
            "billing": billing,
            "status": status,
            "expected": False,
            "detail": "; ".join(details),
            "manual_action": category["manual_action"],
        })

    missing_protected = [str(path) for path in ctx.protected_paths if not path.exists()]
    rows.append({
        "id": "protected-source",
        "title": "Source, IaC and course evidence preserved",
        "owner": "course learner / repository maintainer",
        "billing": "repository storage only; never destroyed by env down",
        "status": "CLEAN" if not missing_protected else "UNKNOWN",
        "expected": True,
        "detail": f"{len(ctx.protected_paths)} protected paths present" if not missing_protected
        else f"missing protected paths: {missing_protected}",
        "manual_action": "Never remove source/IaC/evidence; only manage disposable cloud resources.",
    })

    backend_key = None
    backend_bucket_last4 = None
    if ctx.backend_hcl and ctx.backend_hcl.is_file():
        try:
            backend = parse_backend_hcl(ctx.backend_hcl)
            backend_key = backend.get("key")
            bucket = backend.get("bucket", "")
            backend_bucket_last4 = bucket[-4:] if bucket else None
        except OSError:
            pass
    rows.append({
        "id": "state-backend",
        "title": "Remote Terraform state backend (retained by design)",
        "owner": "course-platform",
        "billing": "S3 storage/requests + KMS key (small ongoing cost; intentional retention)",
        "status": "FOUND",
        "expected": True,
        "detail": f"state key={backend_key or ctx.state_key}; bucket ending {backend_bucket_last4 or 'unknown'}; preserved by env down",
        "manual_action": "Keep while the environment or its history is needed; delete bootstrap state bucket/KMS only with separate approval after all environments are gone.",
    })

    return {
        "generated_at": utc_now(),
        "environment": ctx.name,
        "target": "cloud",
        "workspace": ctx.workspace,
        "region": ctx.region,
        "account_last4": account[-4:],
        "profile_last4": str(live.get("arn", ""))[-4:],
        "cloud_executed": True,
        "rows": rows,
        "summary": summarize_rows(rows),
        "billing_lag_hours": ctx.policy["cloud"]["billing_lag_hours"],
        "settlement_note": ctx.policy["cloud"]["settlement_note"],
        "zero_cost_claimed": False,
        "note": "AWS read-only discovery and MANUAL_REVIEW items are not proof of zero residual; third-party SaaS, Confluent and delayed billing require human follow-up.",
    }


def print_residual_report(report: dict[str, Any]) -> None:
    print(f"Residual report for {report['environment']} (target={report['target']}, region={report.get('region', 'local')})")
    if report["target"] == "cloud":
        print(f"Account guard verified (last4={report.get('account_last4')}); billing lag mentioned: {report.get('billing_lag_hours')}h")
    print("ID | Status | Expected | What exists / detail | Owner | Billing impact | Manual action")
    for row in report["rows"]:
        expected = "yes" if row.get("expected") else "no"
        detail = str(row.get("detail", "")).replace("\n", " ")[:220]
        print(f"{row['id']} | {row['status']} | {expected} | {detail} | {row['owner']} | {row['billing']} | {row['manual_action']}")
    summary = report["summary"]
    print(
        f"Summary: FOUND={summary['found']} CLEAN={summary['clean']} UNKNOWN={summary['unknown']} "
        f"MANUAL_REVIEW={summary['manual_review']} unexpected={summary['unexpected']}"
    )
    print(report["settlement_note"])
    print("IMPORTANT: zero provider cost is NOT claimed. Cleanup can still leave billing/usage lag and external SaaS charges.")


def cloud_ecs_status(ctx: EnvContext, profile: str, cluster: str) -> dict[str, Any]:
    listed = run_aws(ctx, profile, ["ecs", "list-services", "--cluster", cluster])
    arns = json.loads(listed.stdout or "{}").get("serviceArns", [])
    if not arns:
        return {"cluster": cluster, "services": []}
    services: list[dict[str, Any]] = []
    for offset in range(0, len(arns), 10):
        chunk = arns[offset:offset + 10]
        described = run_aws(ctx, profile, ["ecs", "describe-services", "--cluster", cluster, "--services", *chunk])
        for service in json.loads(described.stdout or "{}").get("services", []):
            services.append({
                "name": service.get("serviceName"),
                "status": service.get("status"),
                "desired": service.get("desiredCount"),
                "running": service.get("runningCount"),
                "pending": service.get("pendingCount"),
            })
    return {"cluster": cluster, "services": services}

# ---------------------------------------------------------------------------
# Command handlers: check, plan, up
# ---------------------------------------------------------------------------

def cmd_check(ctx: EnvContext, args: argparse.Namespace) -> int:
    print_environment(ctx, cloud_expected_account(ctx, args) if ctx.is_cloud else None)
    if not ctx.is_cloud:
        items = local_check_items(ctx)
        print_checks("Local lifecycle checks (read-only, no cloud):", items)
        print("env check: " + ("PASS" if all(item.get("passed") for item in items) else "FAIL"))
        return 0 if all(item.get("passed") for item in items) else 5
    require_cloud_read(ctx, args)
    items, live = cloud_check_items(ctx, args, require_future_expiry=True)
    print_checks("Cloud lifecycle checks (read-only; ALLOW_CLOUD_READ guard enabled):", items)
    if live:
        print(f"Verified live identity: account={live['account']} arn={live['arn']} region={live['region']}")
    passed = all(item.get("passed") for item in items) and live is not None
    print("env check: " + ("PASS" if passed else "FAIL"))
    return 0 if passed else 5


def cmd_plan(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        state = None
        state_error = None
        try:
            state = read_local_state(ctx)
        except ExecutionError as error:
            state_error = str(error)
        port = int(getattr(args, "port", None) or (state.get("port") if state else 0) or ctx.policy["local"]["default_port"])
        print_environment(ctx)
        if state_error:
            print(f"WARNING: {state_error}")
        for line in local_plan_lines(ctx, state, port):
            print(line)
        return 0

    live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=True)
    print_environment(ctx, live["account"], live["account"])
    print("Plan preview (read-only): terraform init + terraform plan against the approved backend; no apply/destroy.")
    print("Cost: Terraform has no native cost estimate here; Infracost is not invoked. Use the approved AWS budget/Pricing Calculator and review the plan.")
    terraform_init(ctx)
    completed = terraform_plan(ctx, destroy=False, out_file=None)
    plan_text = completed.stdout or ""
    print(plan_text)
    summary = plan_summary(plan_text)
    evidence = save_evidence(ctx, "plan", {
        "action": "plan-preview",
        "cloud_read_executed": True,
        "cloud_mutation_executed": False,
        "account_last4": cloud_account_last4(live),
        "plan": summary,
        "cost_estimate": "not available from Terraform CLI; no cost tool invoked",
        "note": "Read-only Terraform plan against the approved backend; nothing applied.",
    })
    print(f"Plan evidence saved: {evidence}")
    return 0


def cmd_up(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        state = None
        state_error = None
        try:
            state = read_local_state(ctx)
        except ExecutionError as error:
            state_error = str(error)
        port = int(getattr(args, "port", None) or (state.get("port") if state else 0) or ctx.policy["local"]["default_port"])
        print_environment(ctx)
        if state_error:
            raise ExecutionError(state_error)
        for line in local_plan_lines(ctx, state, port):
            print(line)
        require_typed_confirmation(ctx, getattr(args, "confirm", None), "up")
        if state and state.get("status") == "running":
            if not probe_is_owned(state):
                raise ExecutionError(
                    f"state says running but pid {state.get('pid')} is not verified as this environment's probe; refusing to start or signal"
                )
            smoke = smoke_local(ctx, state)
            print_checks("Local smoke tests:", smoke)
            passed = all(item.get("passed") for item in smoke)
            evidence = save_evidence(ctx, "up", {
                "action": "already-running",
                "cloud_executed": False,
                "state_file": str(ctx.state_file),
                "pid": state.get("pid"),
                "port": state.get("port"),
                "smoke": smoke,
                "status": "healthy" if passed else "smoke-failed",
            })
            print(f"Evidence saved: {evidence}")
            return 0 if passed else 5
        # A stale/mismatched live pid is never killed automatically.
        if probe_is_owned(state):
            raise ExecutionError("probe unexpectedly running; rerun status")
        if ctx.runtime_dir.exists():
            remove_tree_safe(ctx.runtime_dir, ctx.state_root)
        new_state = start_local_probe(ctx, port)
        smoke = smoke_local(ctx, new_state)
        print_checks("Local smoke tests:", smoke)
        passed = all(item.get("passed") for item in smoke)
        evidence = save_evidence(ctx, "up", {
            "action": "started",
            "cloud_executed": False,
            "state_file": str(ctx.state_file),
            "pid": new_state["pid"],
            "port": new_state["port"],
            "smoke": smoke,
            "status": "healthy" if passed else "smoke-failed",
        })
        print(f"Environment {ctx.name} is up: pid={new_state['pid']} url=http://{new_state['host']}:{new_state['port']}")
        print(f"Evidence saved: {evidence}")
        return 0 if passed else 5

    live = ensure_cloud_preflight(ctx, args, allow_write=True, require_future_expiry=True)
    print_environment(ctx, live["account"], live["account"])
    print("Cloud up: Terraform init -> plan -> show plan -> typed confirmation -> apply reviewed plan -> smoke -> evidence.")
    print("Cost: no Terraform-native cost estimate; billing can lag and residual resources may keep billing.")
    terraform_init(ctx)
    plan_file = new_plan_file(ctx, "up")
    plan_text = ""
    try:
        terraform_plan(ctx, destroy=False, out_file=plan_file)
        if plan_file.exists():
            os.chmod(plan_file, 0o600)
        plan_text = terraform_show_plan(ctx, plan_file)
        print(plan_text)
        summary = plan_summary(plan_text)
        require_typed_confirmation(ctx, getattr(args, "confirm", None), "apply")
        try:
            apply_result = terraform_apply_plan(ctx, plan_file)
        except ExecutionError as error:
            save_evidence(ctx, "up", {
                "action": "apply-failed",
                "cloud_read_executed": True,
                "cloud_mutation_attempted": True,
                "account_last4": cloud_account_last4(live),
                "plan": summary,
                "error": str(error)[-800:],
            })
            raise
    finally:
        safe_remove_plan(ctx, plan_file)

    apply_output = apply_result.stdout or ""
    apply_tail = apply_output[-800:]
    try:
        outputs = terraform_outputs(ctx)
        smoke = cloud_smoke(ctx, live["profile"], outputs)
    except ExecutionError as error:
        save_evidence(ctx, "up", {
            "action": "apply-succeeded-smoke-error",
            "cloud_mutation_attempted": True,
            "account_last4": cloud_account_last4(live),
            "plan": summary,
            "apply_tail": apply_tail,
            "apply_output_sha256": hashlib.sha256(apply_output.encode("utf-8")).hexdigest(),
            "error": str(error)[-800:],
        })
        raise
    print_checks("Cloud smoke tests:", smoke)
    passed = checks_ok(smoke)
    evidence = save_evidence(ctx, "up", {
        "action": "apply-succeeded",
        "cloud_read_executed": True,
        "cloud_mutation_attempted": True,
        "account_last4": cloud_account_last4(live),
        "plan": summary,
        "apply_tail": apply_tail,
        "apply_output": apply_output,
        "apply_output_sha256": hashlib.sha256(apply_output.encode("utf-8")).hexdigest(),
        "selected_outputs": {
            key: outputs.get(key) for key in (
                "runtime_enabled", "runtime_service_count", "target_group_count",
                "internal_alb_enabled", "public_alb_enabled", "edge_enabled",
                "observability_alarm_count", "observability_dashboard_name",
            )
        },
        "smoke": smoke,
        "status": "applied-smoke-passed" if passed else "applied-smoke-failed",
    })
    print(f"Applied plan; evidence saved: {evidence}")
    return 0 if passed else 5

# ---------------------------------------------------------------------------
# Command handlers: status, logs, test
# ---------------------------------------------------------------------------

def cmd_status(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        print_environment(ctx)
        try:
            state = read_local_state(ctx)
        except ExecutionError as error:
            print(f"Status: CORRUPT — {error}")
            return 5
        if state is None:
            print("Status: NOT_CREATED (no state ledger yet; run env plan/up)")
            print(f"Evidence directory: {ctx.evidence_dir} (exists={ctx.evidence_dir.is_dir()})")
            return 0
        owned = probe_is_owned(state)
        print(f"Ledger status: {state.get('status')} (recorded pid={state.get('pid')}, owned_probe_alive={owned})")
        print(f"Started: {state.get('started_at')}  Stopped: {state.get('stopped_at')}")
        print(f"Endpoint: http://{state.get('host', ctx.policy['local']['host'])}:{state.get('port')} (loopback only)")
        if owned:
            base = f"http://{state.get('host', ctx.policy['local']['host'])}:{state.get('port')}"
            for path in ("/health/live", "/health/ready"):
                response = http_get(base + path, timeout=2.0)
                print(f"Health {path}: HTTP {response['status']} body={json.dumps(response.get('json'), sort_keys=True)}")
        elif state.get("status") == "running":
            print("Health: DEGRADED — state says running but process ownership could not be verified")
        else:
            print("Health: DOWN (environment stopped; evidence retained)")
        evidence_count = len(list(ctx.evidence_dir.glob("*.json"))) if ctx.evidence_dir.is_dir() else 0
        runtime_exists = ctx.runtime_dir.exists()
        retained_count = len(list(ctx.retained_dir.iterdir())) if ctx.retained_dir.is_dir() else 0
        print(f"Runtime directory: exists={runtime_exists} path={ctx.runtime_dir}")
        print(f"Retained synthetic data snapshots: {retained_count} under {ctx.retained_dir}")
        print(f"Evidence files: {evidence_count} under {ctx.evidence_dir}")
        print("Account/region/project: local/local-sandbox/environment-lifecycle (no cloud account queried)")
        return 0

    live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=False)
    print_environment(ctx, live["account"], live["account"])
    terraform_init(ctx)
    outputs = terraform_outputs(ctx)
    print("Current account/region/workspace/state key:")
    print(f"  account={live['account']} region={ctx.region} workspace={ctx.workspace} state_key={ctx.state_key}")
    print("Selected Terraform outputs:")
    keys = (
        "environment", "aws_region", "aws_account_id", "vpc_id", "runtime_enabled",
        "runtime_service_count", "runtime_desired_counts", "runtime_assign_public_ip",
        "target_group_count", "internal_alb_enabled", "internal_alb_scheme",
        "public_alb_enabled", "public_alb_scheme", "edge_enabled", "edge_api_invoke_url",
        "edge_waf_rate_limit", "edge_critical_waf_rate_limit", "observability_alarm_count",
        "observability_dashboard_name", "observability_sns_topic_arn", "bucket_count",
        "rds_publicly_accessible", "dynamodb_table_name", "runtime_cluster_name",
    )
    for key in keys:
        if key in outputs:
            value = outputs.get(key)
            print(f"  {key}={value}")
    inventory = run_aws(ctx, live["profile"], [
        "resourcegroupstaggingapi", "get-resources", "--tag-filters", "Key=env,Values=aws-dev",
    ], timeout=60)
    tag_data = json.loads(inventory.stdout or "{}")
    resources = tag_data.get("ResourceTagMappingList", [])
    print(f"Tagged resource inventory (env=aws-dev): {len(resources)} resource(s) returned by Resource Groups Tagging API")
    cluster = outputs.get("runtime_cluster_name")
    if cluster:
        ecs = cloud_ecs_status(ctx, live["profile"], str(cluster))
        print(f"ECS service health in {cluster}:")
        for service in ecs["services"]:
            print(f"  {service['name']}: status={service['status']} desired={service['desired']} running={service['running']} pending={service['pending']}")
    else:
        print("ECS service health: runtime_cluster_name is null/false (runtime not enabled in this state).")
    print(f"Local lifecycle ledger: {ctx.state_file} (exists={ctx.state_file.is_file()})")
    return 0


def cmd_logs(ctx: EnvContext, args: argparse.Namespace) -> int:
    lines = int(getattr(args, "lines", None) or ctx.policy["local"]["log_tail_lines"])
    if not (1 <= lines <= 500):
        raise UsageError("--lines must be between 1 and 500")
    if not ctx.is_cloud:
        if not ctx.log_file.is_file():
            raise ExecutionError(f"no local probe log yet: {ctx.log_file} (run env up first)")
        text = tail_file(ctx.log_file, lines)
        print(f"Local probe log ({ctx.log_file}), last {lines} line(s):")
        print(text if text else "<empty>")
        return 0

    live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=False)
    since_minutes = int(getattr(args, "since_minutes", 15) or 15)
    if not (1 <= since_minutes <= 24 * 60):
        raise UsageError("--since-minutes must be between 1 and 1440")
    service = str(getattr(args, "service", "all") or "all")
    services = list(ctx.policy["cloud"]["service_names"])
    if service != "all" and service not in services:
        raise UsageError(f"unknown --service {service!r}; choose one of {services} or all")
    selected = services if service == "all" else [service]
    terraform_init(ctx)
    outputs = terraform_outputs(ctx)
    shown_log_groups = outputs.get("log_group_names")
    groups: dict[str, str] = {}
    if isinstance(shown_log_groups, dict):
        for name in services:
            value = shown_log_groups.get(name)
            if isinstance(value, str) and value:
                groups[name] = value
    for name in services:
        groups.setdefault(name, f"{ctx.policy['cloud']['log_group_prefix']}/{name}")
    start_ms = int(time.time() * 1000) - since_minutes * 60 * 1000
    had_error = False
    print(f"CloudWatch logs for {ctx.name} (account last4={cloud_account_last4(live)}, region={ctx.region}, since={since_minutes}m):")
    for name in selected:
        group = groups[name]
        print(f"--- {name}: {group} ---")
        completed = run_aws(ctx, live["profile"], [
            "logs", "filter-log-events", "--log-group-name", group,
            "--start-time", str(start_ms), "--limit", str(lines),
        ], timeout=60, check=False)
        if completed.returncode != 0:
            had_error = True
            print(f"  [ERROR] {(completed.stderr or completed.stdout or '').strip()[-500:]}")
            continue
        try:
            events = json.loads(completed.stdout or "{}").get("events", [])
        except json.JSONDecodeError:
            had_error = True
            print("  [ERROR] non-JSON logs response")
            continue
        events = sorted(events, key=lambda event: event.get("timestamp", 0))[-lines:]
        if not events:
            print("  (no events in window)")
        for event in events:
            stamp = datetime.fromtimestamp(int(event.get("timestamp", 0)) / 1000, tz=timezone.utc).isoformat()
            message = str(event.get("message", "")).replace("\n", " ")[:800]
            print(f"  {stamp} {message}")
    return 0 if not had_error else 5


def run_unit_tests() -> dict[str, Any]:
    tests_dir = PROJECT_ROOT / "tests"
    if not tests_dir.is_dir():
        return {"name": "unit-tests", "passed": False, "detail": f"tests directory missing: {tests_dir}"}
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(tests_dir), "-p", "test_*.py"],
        cwd=str(PROJECT_ROOT), capture_output=True, text=True, timeout=300, check=False,
    )
    combined = ((completed.stdout or "") + "\n" + (completed.stderr or "")).strip()
    tail = combined[-700:]
    summary_line = next((line for line in reversed(combined.splitlines()) if line.startswith("Ran ")), "")
    return {
        "name": "unit-tests",
        "passed": completed.returncode == 0,
        "detail": f"exit={completed.returncode}; {summary_line}" if completed.returncode == 0
        else f"exit={completed.returncode}; {tail}",
    }


def cmd_test(ctx: EnvContext, args: argparse.Namespace) -> int:
    suite = str(getattr(args, "suite", "smoke") or "smoke")
    if suite == "all":
        selected = ["unit", "contract", "smoke"]
    elif suite == "integration":
        selected = ["contract", "smoke"]
    else:
        selected = [suite]
    results: list[dict[str, Any]] = []
    cloud_read_executed = False
    cloud_mutation_executed = False

    if "unit" in selected:
        results.append(run_unit_tests())
    if "contract" in selected:
        contract_items = run_contract_checks(ctx)
        for item in contract_items:
            results.append({"name": f"contract/{item['name']}", "passed": item["passed"], "detail": item["detail"]})

    if "smoke" in selected:
        if not ctx.is_cloud:
            try:
                state = read_local_state(ctx)
            except ExecutionError as error:
                results.append({"name": "smoke/preconditions", "passed": False, "detail": str(error)})
                state = None
            if state is None:
                results.append({
                    "name": "smoke/preconditions",
                    "passed": False,
                    "detail": "environment is not running (run env up first; smoke does not start it)",
                })
            elif not probe_is_owned(state):
                results.append({
                    "name": "smoke/preconditions",
                    "passed": False,
                    "detail": "state says running but probe ownership is not verified",
                })
            else:
                results.extend(smoke_local(ctx, state))
        else:
            live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=False)
            cloud_read_executed = True
            terraform_init(ctx)
            outputs = terraform_outputs(ctx)
            results.extend(cloud_smoke(ctx, live["profile"], outputs))

    print_environment(ctx, cloud_expected_account(ctx, args) if ctx.is_cloud else None)
    print("Suite selection: unit=unit tests; contract=policy/tag/contract checks; smoke=live health checks; integration=contract+smoke; all=unit+contract+smoke.")
    print_checks(f"Selected tests for {ctx.name} (suite={suite}, selected={','.join(selected)}):", results)
    passed = all(item.get("passed") is not False for item in results)
    evidence = save_evidence(ctx, "test", {
        "action": "test",
        "suite": suite,
        "cloud_read_executed": cloud_read_executed,
        "cloud_mutation_executed": cloud_mutation_executed,
        "results": results,
        "status": "passed" if passed else "failed",
        "note": "Live 429/rate-limit and valid-token JWT smoke are not run here; see reference 47.",
    })
    print(f"Test evidence saved: {evidence}")
    return 0 if passed else 5

# ---------------------------------------------------------------------------
# Command handlers: down, residual-check
# ---------------------------------------------------------------------------

def cmd_down(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        print_environment(ctx)
        state = read_local_state(ctx)
        print(f"Destroy plan for {ctx.name} (local-demo):")
        print(f"  - Recorded state: {(state or {}).get('status', 'not created')}, pid={(state or {}).get('pid')}")
        print("  - Stop only this environment's owned loopback probe after verifying its instance token.")
        if ctx.persistence == "retain-demo-data":
            print(f"  - Preserve synthetic data by moving it to {ctx.retained_dir}/<timestamp> (local disk only).")
        else:
            print("  - Delete disposable runtime logs/data for ephemeral-demo.")
        print(f"  - Preserve source, IaC, lifecycle policy, evidence ({ctx.evidence_dir}) and retained-data/ from earlier runs.")
        print(f"  - Runtime directory targeted for removal: {ctx.runtime_dir}")
        print("  - Run residual check and report leftovers; local check makes no cloud/zero-cost claim.")
        require_typed_confirmation(ctx, getattr(args, "confirm", None), "down")
        had_state = state is not None
        cleanup = run_local_cleanup(ctx, state)
        updated = dict(state or {})
        updated.update({
            "schema_version": 1,
            "environment": ctx.name,
            "target": "local",
            "workspace": ctx.workspace,
            "region": "local",
            "account": "local-only-no-cloud",
            "persistence_profile": ctx.persistence,
            "tags": ctx.tags,
            "state_key": ctx.state_key,
            "status": "down",
            "pid": None,
            "port": updated.get("port"),
            "host": updated.get("host", ctx.policy["local"]["host"]),
            "stopped_at": utc_now(),
            "runtime_dir": str(ctx.runtime_dir),
            "log_file": str(ctx.log_file),
            "data_dir": str(ctx.data_dir),
            "evidence_dir": str(ctx.evidence_dir),
            "last_retained_path": cleanup["retained_path"],
            "tool_version": VERSION,
        })
        if had_state or cleanup["retained_path"]:
            write_json_atomic(ctx.state_file, updated)
        report = local_residual_report(ctx, updated if ctx.state_file.is_file() else None)
        print_residual_report(report)
        evidence = save_evidence(ctx, "down", {
            "action": "down",
            "cloud_executed": False,
            "actions": cleanup["actions"],
            "retained_path": cleanup["retained_path"],
            "residual": report,
            "status": "down" if report["summary"]["unexpected"] == 0 else "down-residual-found",
            "note": "Local loopback/disk only; source/IaC/evidence/state ledger preserved; no cloud resource touched.",
        })
        print(f"Down evidence saved: {evidence}")
        return 0 if report["summary"]["unexpected"] == 0 else 5

    live = ensure_cloud_preflight(ctx, args, allow_write=True, require_future_expiry=False)
    print_environment(ctx, live["account"], live["account"])
    print("Destroy plan (Terraform plan -destroy over only this environment's state; nothing outside state is targeted):")
    print("  - Disposable cloud resources created by this Terraform environment are destroy targets.")
    print("  - Preserve source, IaC, lifecycle policy, remote state backend and local evidence.")
    print("  - Report retained resources, billing lag and manual follow-up; zero cost is never claimed.")
    terraform_init(ctx)
    plan_file = new_plan_file(ctx, "destroy")
    summary: dict[str, Any] = {}
    try:
        terraform_plan(ctx, destroy=True, out_file=plan_file)
        if plan_file.exists():
            os.chmod(plan_file, 0o600)
        plan_text = terraform_show_plan(ctx, plan_file)
        print(plan_text)
        summary = plan_summary(plan_text)
        require_typed_confirmation(ctx, getattr(args, "confirm", None), "destroy")
        try:
            apply_result = terraform_apply_plan(ctx, plan_file)
        except ExecutionError as error:
            save_evidence(ctx, "down", {
                "action": "destroy-failed",
                "cloud_read_executed": True,
                "cloud_mutation_attempted": True,
                "account_last4": cloud_account_last4(live),
                "plan": summary,
                "error": str(error)[-800:],
                "state_backend_preserved": True,
            })
            raise
    finally:
        safe_remove_plan(ctx, plan_file)

    destroy_output = apply_result.stdout or ""
    destroy_tail = destroy_output[-800:]
    report = collect_cloud_residual(ctx, live["profile"], live)
    evidence = save_evidence(ctx, "down", {
        "action": "destroy-plan-applied",
        "cloud_read_executed": True,
        "cloud_mutation_attempted": True,
        "account_last4": cloud_account_last4(live),
        "plan": summary,
        "destroy_tail": destroy_tail,
        "destroy_output": destroy_output,
        "destroy_output_sha256": hashlib.sha256(destroy_output.encode("utf-8")).hexdigest(),
        "delete_disposable_data": ctx.persistence == "ephemeral-demo",
        "state_backend_preserved": True,
        "residual": report,
        "status": "destroy-applied-residual-review-required",
    })
    print_residual_report(report)
    print(f"Down evidence saved: {evidence}")
    print("Destroy plan applied. This is NOT proof of zero residual or zero cost; review the residual report and billing lag.")
    return 0


def cmd_residual_check(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        state: dict[str, Any] | None = None
        corrupt_error: str | None = None
        try:
            state = read_local_state(ctx)
        except ExecutionError as error:
            corrupt_error = str(error)
        report = local_residual_report(ctx, state)
        if corrupt_error:
            report["rows"] = [row for row in report["rows"] if row["id"] != "state-ledger"]
            report["rows"].insert(0, {
                "id": "state-ledger",
                "title": "Local lifecycle state ledger",
                "owner": "local operator",
                "billing": "none (local disk)",
                "status": "UNKNOWN",
                "expected": False,
                "detail": corrupt_error,
                "manual_action": "Inspect/fix state file manually before running down; no process was signalled.",
            })
            report["summary"] = summarize_rows(report["rows"])
        print_environment(ctx)
        print_residual_report(report)
        if not getattr(args, "no_save", False):
            evidence = save_evidence(ctx, "residual", {
                "action": "residual-check",
                "cloud_executed": False,
                "residual": report,
                "status": "reported",
            })
            print(f"Residual evidence saved: {evidence}")
        return 0

    live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=False)
    print_environment(ctx, live["account"], live["account"])
    report = collect_cloud_residual(ctx, live["profile"], live)
    print_residual_report(report)
    if not getattr(args, "no_save", False):
        evidence = save_evidence(ctx, "residual", {
            "action": "residual-check",
            "cloud_read_executed": True,
            "cloud_mutation_executed": False,
            "account_last4": cloud_account_last4(live),
            "residual": report,
            "status": "reported",
        })
        print(f"Residual evidence saved: {evidence}")
    return 0

# ---------------------------------------------------------------------------
# CLI parser and entrypoint
# ---------------------------------------------------------------------------

def add_common_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("-e", "--environment", required=True,
                        help="Explicit allowlisted environment name (local-demo or aws-dev); never defaults.")
    parser.add_argument("--persistence", default=None,
                        help="Persistence profile (local: ephemeral-demo or retain-demo-data; cloud: ephemeral-demo only).")
    parser.add_argument("--region", default=None, help="Cloud region override (cloud only).")
    parser.add_argument("--aws-profile", default=None, help="AWS CLI v2 profile override (cloud only).")
    parser.add_argument("--expected-account", default=None,
                        help="Expected 12-digit AWS account ID (cloud guard; or LIFECYCLE_EXPECTED_ACCOUNT_ID).")
    parser.add_argument("--expiry", default=None, help="Future teardown date YYYY-MM-DD (cloud; or LIFECYCLE_EXPIRY).")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="env",
        description="Named-environment lifecycle: check/plan/up/status/logs/test/down/residual-check. "
                    "Local runs are loopback-only; cloud actions fail closed behind explicit guards.",
    )
    parser.add_argument("--version", action="version", version=f"env-lifecycle {VERSION}")
    parser.add_argument("--state-root", default=None,
                        help="Override lifecycle state root (default: 06_OPERATIONS/environment-lifecycle/.lifecycle or ECOMMERCE_LIFECYCLE_STATE_ROOT).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Read-only environment/tool/identity check.")
    add_common_args(p_check)
    p_check.add_argument("--cloud-read", action="store_true", help="Explicit read-only cloud guard flag (or ALLOW_CLOUD_READ=1).")
    p_check.set_defaults(handler=cmd_check)

    p_plan = sub.add_parser("plan", help="Show exact local plan or read-only Terraform plan preview.")
    add_common_args(p_plan)
    p_plan.add_argument("--cloud-read", action="store_true")
    p_plan.add_argument("--port", type=int, default=None, help="Local probe port override.")
    p_plan.set_defaults(handler=cmd_plan)

    p_up = sub.add_parser("up", help="Validate, show plan, ask typed confirmation, deploy, smoke-test and save evidence.")
    add_common_args(p_up)
    p_up.add_argument("--confirm", default=None, help="Typed environment-name confirmation (interactive prompt otherwise).")
    p_up.add_argument("--port", type=int, default=None, help="Local probe port override.")
    p_up.set_defaults(handler=cmd_up)

    p_status = sub.add_parser("status", help="Show resources, health and account/region/project.")
    add_common_args(p_status)
    p_status.add_argument("--cloud-read", action="store_true")
    p_status.set_defaults(handler=cmd_status)

    p_logs = sub.add_parser("logs", help="Retrieve local probe logs or read-only CloudWatch logs.")
    add_common_args(p_logs)
    p_logs.add_argument("--cloud-read", action="store_true")
    p_logs.add_argument("--lines", type=int, default=None, help="Lines to show (1-500).")
    p_logs.add_argument("--service", default="all", help="Cloud service name or all.")
    p_logs.add_argument("--since-minutes", type=int, default=15, help="Cloud lookback window in minutes.")
    p_logs.set_defaults(handler=cmd_logs)

    p_test = sub.add_parser("test", help="Run selected unit/contract/smoke tests.")
    add_common_args(p_test)
    p_test.add_argument("--suite", choices=("smoke", "unit", "contract", "integration", "all"), default="smoke")
    p_test.add_argument("--cloud-read", action="store_true")
    p_test.set_defaults(handler=cmd_test)

    p_down = sub.add_parser("down", help="Show destroy plan, require typed confirmation, destroy only owned resources, verify residuals.")
    add_common_args(p_down)
    p_down.add_argument("--confirm", default=None, help="Typed environment-name confirmation after plan (interactive prompt otherwise).")
    p_down.set_defaults(handler=cmd_down)

    p_res = sub.add_parser("residual-check", help="Inspect local or AWS retained/billable leftovers with owner/cost/action.")
    add_common_args(p_res)
    p_res.add_argument("--cloud-read", action="store_true")
    p_res.add_argument("--no-save", action="store_true", help="Do not write a local residual evidence file.")
    p_res.set_defaults(handler=cmd_residual_check)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        policy = load_policy()
        state_root = resolve_state_root(args.state_root, policy)
        ctx = build_context(policy, state_root, args)
        return int(args.handler(ctx, args))
    except LifecycleError as error:
        print(f"ERROR [{error.__class__.__name__}] (exit {error.exit_code}): {error}", file=sys.stderr)
        return error.exit_code
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())








````


### File 5 — `06_OPERATIONS/environment-lifecycle/probe_server.py` — NEW (file 5 of 13 for reference 52)

Purpose: Loopback-only synthetic HTTP probe for health/readiness/info/synthetic checks, JSON logs, JSON 404, 405 writes and clean signal shutdown.

````text
#!/usr/bin/env python3
"""Local-only synthetic HTTP probe used by the environment lifecycle CLI.

The probe binds to loopback only and never calls a cloud API. It exists so the
local-demo environment can exercise real process start/stop, health checks,
logs, evidence capture and residual checks without needing Docker or AWS.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

VERSION = "1.0.0"
ALLOWED_HOSTS = {"127.0.0.1", "localhost", "::1"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_json_atomic(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temp.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.chmod(temp, 0o600)
    os.replace(temp, path)


class ProbeState:
    def __init__(self, environment: str, profile: str, data_dir: Path, instance_token: str) -> None:
        self.environment = environment
        self.profile = profile
        self.data_dir = data_dir
        self.instance_token = instance_token
        self.started_at = utc_now()
        self.pid = os.getpid()
        self.instance_id = hashlib.sha256(instance_token.encode("utf-8")).hexdigest()[:12]
        self.marker_path = data_dir / "probe-state.json"


class ProbeHandler(BaseHTTPRequestHandler):
    server_version = f"EnvironmentLifecycleProbe/{VERSION}"
    protocol_version = "HTTP/1.1"

    @property
    def probe(self) -> ProbeState:
        return self.server.probe

    def log_message(self, fmt: str, *args: object) -> None:
        self._emit("INFO", fmt % args)

    def _emit(self, level: str, message: str) -> None:
        line = json.dumps(
            {
                "timestamp": utc_now(),
                "level": level,
                "component": "environment-lifecycle-probe",
                "environment": self.probe.environment,
                "profile": self.probe.profile,
                "pid": self.probe.pid,
                "message": message,
            },
            sort_keys=True,
        )
        print(line, flush=True)

    def _send(self, status: int, payload: dict) -> None:
        body = (json.dumps(payload, sort_keys=True) + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _not_found(self) -> None:
        self._send(
            404,
            {
                "status": "NOT_FOUND",
                "path": self.path,
                "detail": "Local synthetic probe only exposes health and /api/info,/api/synthetic.",
            },
        )

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/health/live":
            self._send(
                200,
                {
                    "status": "UP",
                    "service": "environment-lifecycle-probe",
                    "environment": self.probe.environment,
                    "profile": self.probe.profile,
                    "pid": self.probe.pid,
                    "version": VERSION,
                },
            )
        elif path == "/health/ready":
            ready = self.probe.marker_path.is_file() and os.access(self.probe.data_dir, os.W_OK)
            self._send(
                200 if ready else 503,
                {
                    "status": "READY" if ready else "NOT_READY",
                    "environment": self.probe.environment,
                    "profile": self.probe.profile,
                    "data_dir": str(self.probe.data_dir),
                    "marker_present": self.probe.marker_path.is_file(),
                },
            )
        elif path == "/api/info":
            self._send(
                200,
                {
                    "status": "OK",
                    "service": "environment-lifecycle-probe",
                    "environment": self.probe.environment,
                    "profile": self.probe.profile,
                    "instance_id": self.probe.instance_id,
                    "pid": self.probe.pid,
                    "started_at": self.probe.started_at,
                    "billing": "none (localhost only; no cloud resource)",
                    "synthetic_only": True,
                    "version": VERSION,
                },
            )
        elif path == "/api/synthetic":
            try:
                marker = json.loads(self.probe.marker_path.read_text(encoding="utf-8"))
                self._send(200, {"status": "OK", "data": marker})
            except (OSError, json.JSONDecodeError) as error:
                self._send(503, {"status": "NOT_READY", "detail": f"synthetic marker unavailable: {error}"})
        else:
            self._not_found()

    def do_POST(self) -> None:
        self._send(
            405,
            {
                "status": "METHOD_NOT_ALLOWED",
                "detail": "The local lifecycle probe is read-only; no state is mutated over HTTP.",
            },
        )

    def do_PUT(self) -> None:
        self.do_POST()

    def do_DELETE(self) -> None:
        self.do_POST()


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Loopback-only synthetic lifecycle probe.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--instance-token", required=True)
    parser.add_argument("--data-dir", required=True)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    if args.host not in ALLOWED_HOSTS:
        print(f"refusing non-loopback host for local probe: {args.host}", file=sys.stderr)
        return 2
    if not (1 <= args.port <= 65535):
        print(f"invalid port: {args.port}", file=sys.stderr)
        return 2

    data_dir = Path(args.data_dir).resolve()
    data_dir.mkdir(parents=True, exist_ok=True)
    state = ProbeState(args.environment, args.profile, data_dir, args.instance_token)
    write_json_atomic(
        state.marker_path,
        {
            "synthetic": True,
            "environment": state.environment,
            "profile": state.profile,
            "instance_id": state.instance_id,
            "pid": state.pid,
            "started_at": state.started_at,
            "billing": "none (localhost only)",
            "note": "Synthetic marker for lifecycle persistence and residual teaching only.",
        },
    )

    server = ThreadingHTTPServer((args.host, args.port), ProbeHandler)
    server.daemon_threads = True
    server.probe = state

    def request_shutdown(signum: int, _frame: object) -> None:
        state_emit = json.dumps(
            {
                "timestamp": utc_now(),
                "level": "INFO",
                "component": "environment-lifecycle-probe",
                "environment": state.environment,
                "pid": state.pid,
                "message": f"received signal {signum}; shutting down",
            },
            sort_keys=True,
        )
        print(state_emit, flush=True)
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, request_shutdown)
    signal.signal(signal.SIGINT, request_shutdown)

    startup = json.dumps(
        {
            "timestamp": utc_now(),
            "level": "INFO",
            "component": "environment-lifecycle-probe",
            "environment": state.environment,
            "profile": state.profile,
            "pid": state.pid,
            "message": f"listening on http://{args.host}:{args.port} (loopback only, no cloud)",
        },
        sort_keys=True,
    )
    print(startup, flush=True)
    try:
        server.serve_forever(poll_interval=0.2)
    finally:
        server.server_close()
        print(
            json.dumps(
                {
                    "timestamp": utc_now(),
                    "level": "INFO",
                    "component": "environment-lifecycle-probe",
                    "environment": state.environment,
                    "pid": state.pid,
                    "message": "stopped cleanly",
                },
                sort_keys=True,
            ),
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````


### File 6 — `06_OPERATIONS/environment-lifecycle/bin/env` — NEW (file 6 of 13 for reference 52)

Purpose: macOS/Linux POSIX wrapper delegating to `PYTHON` or `python3` and the lifecycle core.

````text
#!/usr/bin/env bash
# Cross-platform lifecycle core is Python; this POSIX wrapper only locates it.
set -euo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec "${PYTHON:-python3}" "$PROJECT_DIR/lifecycle.py" "$@"
````


### File 7 — `06_OPERATIONS/environment-lifecycle/bin/env.cmd` — NEW (file 7 of 13 for reference 52)

Purpose: Windows CMD wrapper delegating to `%PYTHON%` or `python` and the lifecycle core.

````text
@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
if defined PYTHON (
  "%PYTHON%" "%SCRIPT_DIR%..\lifecycle.py" %*
) else (
  python "%SCRIPT_DIR%..\lifecycle.py" %*
)
exit /b %ERRORLEVEL%
````


### File 8 — `06_OPERATIONS/environment-lifecycle/bin/env.ps1` — NEW (file 8 of 13 for reference 52)

Purpose: PowerShell wrapper delegating to `$env:PYTHON`, `python3` or `python` and the lifecycle core.

````text
#!/usr/bin/env pwsh
# PowerShell wrapper for Windows/macOS/Linux; delegates to the Python lifecycle core.
$ProjectDir = Split-Path -Parent $PSScriptRoot
if ($env:PYTHON) {
    $Python = $env:PYTHON
} elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
    $Python = "python3"
} else {
    $Python = "python"
}
& $Python (Join-Path $ProjectDir "lifecycle.py") @args
exit $LASTEXITCODE
````


### File 9 — `06_OPERATIONS/environment-lifecycle/tests/test_lifecycle.py` — NEW (file 9 of 13 for reference 52)

Purpose: 28 offline tests covering local lifecycle/recreate, persistence, corrupt/stale state, unverified PID safety, refusals, cloud fail-closed guards, helpers, wrappers and scanning.

````text
#!/usr/bin/env python3
"""Offline tests for the environment lifecycle controller.

These tests never call AWS, Terraform cloud operations, Docker, Confluent or any
other paid provider. Local lifecycle tests start only the loopback synthetic probe
on an ephemeral port and stop it during teardown. Cloud tests use either guard
refusals (no executable on PATH) or unittest mocks instead of real AWS calls.
"""

from __future__ import annotations

import argparse
import copy
import io
import json
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import lifecycle as lc

LIFECYCLE_PY = PROJECT_ROOT / "lifecycle.py"
ENV_WRAPPER = PROJECT_ROOT / "bin" / "env"
GITIGNORE = PROJECT_ROOT / ".gitignore"


def free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def clean_env(state_root: Path, extra: dict[str, str] | None = None, keep_path: bool = True) -> dict[str, str]:
    env = os.environ.copy()
    for key in (
        "ALLOW_CLOUD_LIFECYCLE",
        "ALLOW_CLOUD_READ",
        "LIFECYCLE_EXPECTED_ACCOUNT_ID",
        "LIFECYCLE_EXPIRY",
        "AWS_PROFILE",
        "AWS_REGION",
        "AWS_DEFAULT_REGION",
        "ECOMMERCE_LIFECYCLE_STATE_ROOT",
    ):
        env.pop(key, None)
    env["ECOMMERCE_LIFECYCLE_STATE_ROOT"] = str(state_root)
    if not keep_path:
        env["PATH"] = str(state_root.parent / "empty-bin")
    if extra:
        env.update(extra)
    return env


def run_cli(args: list[str], env: dict[str, str], timeout: int = 40) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(LIFECYCLE_PY), *args],
        cwd=str(PROJECT_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def read_state(state_root: Path) -> dict:
    path = state_root / "local" / "local-demo" / "lifecycle-state.json"
    return json.loads(path.read_text(encoding="utf-8"))


class LocalLifecycleTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="env-lifecycle-test-"))
        self.state_root = self.tmp / "state"
        self.env = clean_env(self.state_root)
        self.port = free_loopback_port()
        self.addCleanup(self._cleanup)

    def _cleanup(self) -> None:
        state_file = self.state_root / "local" / "local-demo" / "lifecycle-state.json"
        if state_file.is_file():
            try:
                state = json.loads(state_file.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                state = {}
            pid = state.get("pid")
            if isinstance(pid, int) and state.get("status") == "running":
                # Best-effort graceful teardown of the test-owned probe only.
                run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env, timeout=20)
                if lc.pid_alive(pid) and lc.probe_is_owned(state):
                    try:
                        os.kill(pid, 15)
                    except OSError:
                        pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _evidence_files(self) -> list[Path]:
        directory = self.state_root / "local" / "local-demo" / "evidence"
        return sorted(directory.glob("*.json")) if directory.is_dir() else []

    def test_ephemeral_full_lifecycle_and_recreate(self) -> None:
        plan = run_cli(["plan", "-e", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertIn("Start 1 loopback-only synthetic probe", plan.stdout)
        self.assertIn("Project: environment-lifecycle", plan.stdout)
        self.assertIn("Account/tenant: local only", plan.stdout)
        self.assertFalse((self.state_root / "local" / "local-demo" / "lifecycle-state.json").exists())

        status0 = run_cli(["status", "-e", "local-demo"], self.env)
        self.assertEqual(status0.returncode, 0, status0.stderr)
        self.assertIn("Status: NOT_CREATED", status0.stdout)

        bad_up = run_cli(["up", "-e", "local-demo", "--confirm", "wrong", "--port", str(self.port)], self.env)
        self.assertEqual(bad_up.returncode, 6, bad_up.stderr)
        self.assertIn("ConfirmationError", bad_up.stderr)
        self.assertFalse((self.state_root / "local" / "local-demo" / "lifecycle-state.json").exists())

        up = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(up.returncode, 0, up.stderr)
        self.assertIn("Environment local-demo is up", up.stdout)
        for check in ("health-live", "health-ready", "api-info", "synthetic-data", "negative-404"):
            self.assertIn(f"[PASS] {check}", up.stdout)
        state = read_state(self.state_root)
        first_pid = state["pid"]
        self.assertEqual(state["status"], "running")
        self.assertEqual(state["environment"], "local-demo")
        self.assertEqual(state["persistence_profile"], "ephemeral-demo")
        self.assertTrue(lc.pid_alive(first_pid))
        self.assertTrue(state["instance_token"])

        evidence_file = self._evidence_files()[-1]
        evidence = json.loads(evidence_file.read_text(encoding="utf-8"))
        self.assertFalse(evidence["zero_cost_claimed"])
        self.assertFalse(evidence["cloud_executed"])
        self.assertEqual(evidence["action"], "started")
        self.assertEqual(evidence["status"], "healthy")
        self.assertEqual(evidence["persistence_profile"], "ephemeral-demo")
        self.assertEqual(evidence["state_file"], str((self.state_root / "local" / "local-demo" / "lifecycle-state.json").resolve()))
        self.assertEqual(len(evidence["smoke"]), 5)

        check = run_cli(["check", "-e", "local-demo"], self.env)
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("env check: PASS", check.stdout)
        self.assertIn("[PASS] local-probe", check.stdout)

        status = run_cli(["status", "-e", "local-demo"], self.env)
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertIn("Ledger status: running", status.stdout)
        self.assertIn("owned_probe_alive=True", status.stdout)
        self.assertIn("Health /health/live: HTTP 200", status.stdout)
        self.assertIn("Health /health/ready: HTTP 200", status.stdout)
        self.assertIn(f"recorded pid={first_pid}", status.stdout)

        logs = run_cli(["logs", "-e", "local-demo", "--lines", "5"], self.env)
        self.assertEqual(logs.returncode, 0, logs.stderr)
        self.assertIn("Local probe log", logs.stdout)
        self.assertIn('"component": "environment-lifecycle-probe"', logs.stdout)

        smoke = run_cli(["test", "-e", "local-demo", "--suite", "smoke"], self.env)
        self.assertEqual(smoke.returncode, 0, smoke.stderr)
        self.assertIn("[PASS] health-live", smoke.stdout)
        self.assertIn("[PASS] negative-404", smoke.stdout)

        integration = run_cli(["test", "-e", "local-demo", "--suite", "integration"], self.env)
        self.assertEqual(integration.returncode, 0, integration.stderr)
        self.assertIn("selected=contract,smoke", integration.stdout)
        self.assertIn("[PASS] contract/refuse-production", integration.stdout)
        self.assertIn("[PASS] health-ready", integration.stdout)

        res_up = run_cli(["residual-check", "-e", "local-demo"], self.env)
        self.assertEqual(res_up.returncode, 0, res_up.stderr)
        self.assertIn("probe-process | FOUND | yes", res_up.stdout)
        self.assertIn("runtime-data | FOUND | yes", res_up.stdout)
        self.assertIn("evidence | FOUND | yes", res_up.stdout)
        self.assertIn("unexpected=0", res_up.stdout)
        self.assertIn("zero provider cost is NOT claimed", res_up.stdout)

        bad_down = run_cli(["down", "-e", "local-demo", "--confirm", "nope"], self.env)
        self.assertEqual(bad_down.returncode, 6, bad_down.stderr)
        self.assertEqual(read_state(self.state_root)["status"], "running")
        self.assertTrue(lc.pid_alive(first_pid))

        evidence_before_down = set(self._evidence_files())
        down = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down.returncode, 0, down.stderr)
        self.assertIn("Destroy plan for local-demo", down.stdout)
        self.assertIn("Delete disposable runtime logs/data for ephemeral-demo", down.stdout)
        self.assertIn("probe-process | CLEAN | yes", down.stdout)
        self.assertIn("runtime-data | CLEAN | yes", down.stdout)
        self.assertIn("unexpected=0", down.stdout)
        state_down = read_state(self.state_root)
        self.assertEqual(state_down["status"], "down")
        self.assertIsNone(state_down["pid"])
        self.assertIsNone(state_down["last_retained_path"])
        self.assertFalse(lc.pid_alive(first_pid))
        self.assertFalse((self.state_root / "local" / "local-demo" / "runtime").exists())
        self.assertTrue((self.state_root / "local" / "local-demo" / "lifecycle-state.json").is_file())
        evidence_after_down = set(self._evidence_files())
        self.assertTrue(evidence_before_down <= evidence_after_down)
        new_evidence = sorted(evidence_after_down - evidence_before_down)
        self.assertEqual(len(new_evidence), 1)
        down_record = json.loads(new_evidence[0].read_text(encoding="utf-8"))
        self.assertEqual(down_record["action"], "down")
        self.assertFalse(down_record["cloud_executed"])
        self.assertFalse(down_record["zero_cost_claimed"])
        self.assertIsNone(down_record["retained_path"])
        self.assertEqual(down_record["residual"]["summary"]["unexpected"], 0)

        status_down = run_cli(["status", "-e", "local-demo"], self.env)
        self.assertEqual(status_down.returncode, 0, status_down.stderr)
        self.assertIn("Ledger status: down", status_down.stdout)
        self.assertIn("Health: DOWN", status_down.stdout)
        self.assertIn("Runtime directory: exists=False", status_down.stdout)

        res_down = run_cli(["residual-check", "-e", "local-demo"], self.env)
        self.assertEqual(res_down.returncode, 0, res_down.stderr)
        self.assertIn("probe-process | CLEAN | yes", res_down.stdout)
        self.assertIn("runtime-data | CLEAN | yes", res_down.stdout)
        self.assertIn("unexpected=0", res_down.stdout)

        # Recreate from the committed IaC/policy with all prior evidence preserved.
        up_again = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(up_again.returncode, 0, up_again.stderr)
        state2 = read_state(self.state_root)
        self.assertEqual(state2["status"], "running")
        self.assertNotEqual(state2["pid"], first_pid)
        self.assertTrue(lc.pid_alive(state2["pid"]))
        self.assertTrue(evidence_before_down <= set(self._evidence_files()))

        noop_up = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(noop_up.returncode, 0, noop_up.stderr)
        self.assertIn("Probe already running", noop_up.stdout)
        self.assertEqual(read_state(self.state_root)["pid"], state2["pid"])
        last_up = json.loads(self._evidence_files()[-1].read_text(encoding="utf-8"))
        self.assertEqual(last_up["action"], "already-running")

        down2 = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down2.returncode, 0, down2.stderr)
        self.assertFalse(lc.pid_alive(state2["pid"]))
        self.assertEqual(read_state(self.state_root)["status"], "down")
        self.assertGreaterEqual(len(self._evidence_files()), 9)

    def test_retain_demo_data_persistence_and_second_recreate(self) -> None:
        port = self.port
        up = run_cli(
            ["up", "-e", "local-demo", "--persistence", "retain-demo-data",
             "--confirm", "local-demo", "--port", str(port)],
            self.env,
        )
        self.assertEqual(up.returncode, 0, up.stderr)
        self.assertIn("Persistence profile: retain-demo-data", up.stdout)
        state = read_state(self.state_root)
        data_dir = Path(state["data_dir"])
        self.assertTrue((data_dir / "probe-state.json").is_file())
        (data_dir / "synthetic-note.txt").write_text("retained run one\n", encoding="utf-8")

        down = run_cli(
            ["down", "-e", "local-demo", "--persistence", "retain-demo-data",
             "--confirm", "local-demo"],
            self.env,
        )
        self.assertEqual(down.returncode, 0, down.stderr)
        self.assertIn("Preserve synthetic data by moving it", down.stdout)
        self.assertIn("retained-data | FOUND | yes", down.stdout)
        state_down = read_state(self.state_root)
        self.assertEqual(state_down["status"], "down")
        retained_root = self.state_root / "local" / "local-demo" / "retained-data"
        snapshots = sorted(retained_root.iterdir())
        self.assertEqual(len(snapshots), 1)
        self.assertEqual((snapshots[0] / "synthetic-note.txt").read_text(encoding="utf-8"), "retained run one\n")
        self.assertTrue((snapshots[0] / "probe-state.json").is_file())
        self.assertFalse((self.state_root / "local" / "local-demo" / "runtime").exists())
        self.assertEqual(Path(state_down["last_retained_path"]).resolve(), snapshots[0].resolve())

        res = run_cli(["residual-check", "-e", "local-demo", "--persistence", "retain-demo-data"], self.env)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("retained-data | FOUND | yes", res.stdout)
        self.assertIn("unexpected=0", res.stdout)

        up2 = run_cli(
            ["up", "-e", "local-demo", "--persistence", "retain-demo-data",
             "--confirm", "local-demo", "--port", str(port)],
            self.env,
        )
        self.assertEqual(up2.returncode, 0, up2.stderr)
        state2 = read_state(self.state_root)
        data_dir2 = Path(state2["data_dir"])
        self.assertTrue((data_dir2 / "probe-state.json").is_file())
        self.assertFalse((data_dir2 / "synthetic-note.txt").exists())
        (data_dir2 / "synthetic-note.txt").write_text("retained run two\n", encoding="utf-8")

        down2 = run_cli(
            ["down", "-e", "local-demo", "--persistence", "retain-demo-data",
             "--confirm", "local-demo"],
            self.env,
        )
        self.assertEqual(down2.returncode, 0, down2.stderr)
        snapshots2 = sorted(retained_root.iterdir())
        self.assertEqual(len(snapshots2), 2)
        notes = sorted((path / "synthetic-note.txt").read_text(encoding="utf-8") for path in snapshots2)
        self.assertEqual(notes, ["retained run one\n", "retained run two\n"])
        state_down2 = read_state(self.state_root)
        self.assertEqual(state_down2["status"], "down")

    def test_corrupt_state_fails_closed_and_residual_reports_unknown(self) -> None:
        ledger_dir = self.state_root / "local" / "local-demo"
        ledger_dir.mkdir(parents=True, exist_ok=True)
        (ledger_dir / "lifecycle-state.json").write_text("{not-json", encoding="utf-8")
        for command in (["status", "-e", "local-demo"], ["down", "-e", "local-demo", "--confirm", "local-demo"]):
            result = run_cli(command, self.env)
            self.assertEqual(result.returncode, 5, result.stderr)
        still_corrupt = (ledger_dir / "lifecycle-state.json").read_text(encoding="utf-8")
        self.assertEqual(still_corrupt, "{not-json")

        res = run_cli(["residual-check", "-e", "local-demo"], self.env)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("state-ledger | UNKNOWN | no", res.stdout)
        self.assertIn("unexpected=1", res.stdout)

    def test_unverified_live_pid_is_never_signalled_by_down(self) -> None:
        ledger_dir = self.state_root / "local" / "local-demo"
        ledger_dir.mkdir(parents=True, exist_ok=True)
        decoy = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(60)"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(lambda: decoy.poll() is None and decoy.kill())
        stale = {
            "schema_version": 1,
            "environment": "local-demo",
            "status": "running",
            "pid": decoy.pid,
            "port": self.port,
            "host": "127.0.0.1",
            "instance_token": "not-this-process-token",
            "persistence_profile": "ephemeral-demo",
        }
        (ledger_dir / "lifecycle-state.json").write_text(json.dumps(stale), encoding="utf-8")
        down = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down.returncode, 5, down.stderr)
        self.assertIn("refusing to signal", down.stderr)
        self.assertIsNone(decoy.poll(), "unrelated live pid must remain alive")
        self.assertEqual(json.loads((ledger_dir / "lifecycle-state.json").read_text(encoding="utf-8"))["pid"], decoy.pid)

    def test_stale_running_state_requires_down_before_up(self) -> None:
        ledger_dir = self.state_root / "local" / "local-demo"
        ledger_dir.mkdir(parents=True, exist_ok=True)
        stale = {
            "schema_version": 1,
            "environment": "local-demo",
            "status": "running",
            "pid": 999999,
            "port": self.port,
            "host": "127.0.0.1",
            "instance_token": "deadbeef",
            "persistence_profile": "ephemeral-demo",
        }
        (ledger_dir / "lifecycle-state.json").write_text(json.dumps(stale), encoding="utf-8")
        check = run_cli(["check", "-e", "local-demo"], self.env)
        self.assertEqual(check.returncode, 5, check.stderr)
        up = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(up.returncode, 5, up.stderr)
        self.assertIn("not verified", up.stderr)
        down = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down.returncode, 0, down.stderr)
        up2 = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(up2.returncode, 0, up2.stderr)
        down2 = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down2.returncode, 0, down2.stderr)


class RefusalAndGuardTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="env-lifecycle-guard-"))
        self.state_root = self.tmp / "state"
        self.env = clean_env(self.state_root)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_refused_environment_names(self) -> None:
        for name in ("prod", "production", "shared", "platform", "default", "unknown", "dev", "team-prod-demo", "shared-lab"):
            result = run_cli(["plan", "-e", name], self.env)
            self.assertEqual(result.returncode, 3, f"{name}: {result.stderr}")
            self.assertIn("RefusalError", result.stderr)
        self.assertFalse(self.state_root.exists())

    def test_refused_profiles_regions_expiry_and_unsafe_state_roots(self) -> None:
        prod = run_cli(["plan", "-e", "aws-dev", "--persistence", "production"], self.env)
        self.assertEqual(prod.returncode, 3, prod.stderr)
        retain_cloud = run_cli(["plan", "-e", "aws-dev", "--persistence", "retain-demo-data"], self.env)
        self.assertEqual(retain_cloud.returncode, 3, retain_cloud.stderr)
        bad_region = run_cli(["plan", "-e", "aws-dev", "--cloud-read", "--region", "not-a-region"], self.env)
        self.assertEqual(bad_region.returncode, 2, bad_region.stderr)
        bad_expiry = run_cli(["plan", "-e", "aws-dev", "--cloud-read", "--expiry", "2099/01/01"], self.env)
        self.assertEqual(bad_expiry.returncode, 2, bad_expiry.stderr)
        workspace_root = PROJECT_ROOT.parent.parent
        sneaky = [
            str(workspace_root / "05_INFRASTRUCTURE" / "terraform" / "evil-state"),
            str(workspace_root / "04_APPLICATION" / "ecommerce-platform" / "state"),
            str(workspace_root / "06_OPERATIONS" / "ENVIRONMENT_LIFECYCLE.md" / "state"),
            str(workspace_root),
        ]
        for root in sneaky:
            result = run_cli(["--state-root", root, "plan", "-e", "local-demo"], self.env)
            self.assertEqual(result.returncode, 3, f"{root}: {result.stderr}")
            self.assertIn("RefusalError", result.stderr)
            self.assertFalse(Path(root).exists() and root.endswith("evil-state"))

    def test_cloud_commands_fail_closed_without_guards(self) -> None:
        commands = [
            ["check", "-e", "aws-dev"],
            ["plan", "-e", "aws-dev"],
            ["up", "-e", "aws-dev", "--confirm", "aws-dev"],
            ["status", "-e", "aws-dev"],
            ["logs", "-e", "aws-dev"],
            ["test", "-e", "aws-dev", "--suite", "smoke"],
            ["down", "-e", "aws-dev", "--confirm", "aws-dev"],
            ["residual-check", "-e", "aws-dev"],
        ]
        for args in commands:
            result = run_cli(args, self.env)
            self.assertEqual(result.returncode, 4, f"{args}: {result.stderr}")
            self.assertIn("GuardError", result.stderr)
            self.assertIn("blocked before any AWS call", result.stderr + result.stdout)
        self.assertFalse(self.state_root.exists())

    def test_cloud_preflight_fails_without_tools_and_never_creates_state(self) -> None:
        future = (date.today() + timedelta(days=30)).isoformat()
        empty_env = clean_env(
            self.state_root,
            extra={
                "ALLOW_CLOUD_READ": "1",
                "ALLOW_CLOUD_LIFECYCLE": "1",
                "LIFECYCLE_EXPECTED_ACCOUNT_ID": "123456789012",
                "LIFECYCLE_EXPIRY": future,
                "AWS_PROFILE": "approved-lab-profile",
            },
            keep_path=False,
        )
        commands = [
            ["check", "-e", "aws-dev"],
            ["plan", "-e", "aws-dev"],
            ["up", "-e", "aws-dev", "--confirm", "aws-dev"],
            ["status", "-e", "aws-dev"],
            ["logs", "-e", "aws-dev"],
            ["test", "-e", "aws-dev", "--suite", "smoke"],
            ["down", "-e", "aws-dev", "--confirm", "aws-dev"],
            ["residual-check", "-e", "aws-dev"],
        ]
        for args in commands:
            result = run_cli(args, empty_env)
            self.assertEqual(result.returncode, 5, f"{args}: {result.stdout}\n{result.stderr}")
            combined = result.stdout + result.stderr
            if args[0] == "check":
                self.assertIn("env check: FAIL", result.stdout)
                self.assertIn("[FAIL] aws-cli-v2", result.stdout)
                self.assertIn("[FAIL] terraform-cli", result.stdout)
                self.assertIn("skipped: need approved", result.stdout)
            else:
                self.assertIn("preflight failed", combined)
                self.assertIn("no mutation", combined)
        self.assertFalse(self.state_root.exists())

    def test_cloud_contract_suite_is_local_evidence_only(self) -> None:
        result = run_cli(["test", "-e", "aws-dev", "--suite", "contract"], self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[PASS] contract/residual-commands-readonly", result.stdout)
        self.assertIn("[PASS] contract/cloud-profile-allowlist", result.stdout)
        evidence_dir = self.state_root / "aws-dev" / "evidence"
        files = sorted(evidence_dir.glob("test-*.json"))
        self.assertEqual(len(files), 1)
        record = json.loads(files[0].read_text(encoding="utf-8"))
        self.assertFalse(record["cloud_read_executed"])
        self.assertFalse(record["cloud_mutation_executed"])
        self.assertFalse(record["zero_cost_claimed"])
        self.assertEqual(record["environment"], "aws-dev")

    def test_help_and_wrappers(self) -> None:
        empty_env = clean_env(self.state_root, keep_path=False)
        result = run_cli(["--help"], empty_env)
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ("check", "plan", "up", "status", "logs", "test", "down", "residual-check"):
            self.assertIn(command, result.stdout)
        version = run_cli(["--version"], empty_env)
        self.assertEqual(version.returncode, 0)
        self.assertIn("env-lifecycle 1.0.0", version.stdout)
        self.assertTrue(ENV_WRAPPER.is_file())
        wrapper_mode = ENV_WRAPPER.stat().st_mode
        self.assertTrue(bool(wrapper_mode & stat.S_IXUSR))
        self.assertIn("lifecycle.py", ENV_WRAPPER.read_text(encoding="utf-8"))
        self.assertIn("lifecycle.py", (PROJECT_ROOT / "bin" / "env.cmd").read_text(encoding="utf-8"))
        self.assertIn("lifecycle.py", (PROJECT_ROOT / "bin" / "env.ps1").read_text(encoding="utf-8"))
        gitignore = GITIGNORE.read_text(encoding="utf-8")
        self.assertIn(".lifecycle/", gitignore)


class PureFunctionTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = lc.load_policy()
        self.tmp = Path(tempfile.mkdtemp(prefix="env-lifecycle-pure-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_policy_shape_and_validation_errors(self) -> None:
        self.assertEqual(self.policy["schema_version"], 1)
        self.assertEqual(set(self.policy["allowed_environments"]), {"local-demo", "aws-dev"})
        self.assertEqual(self.policy["cloud"]["allowed_profiles"], ["ephemeral-demo"])
        self.assertFalse(self.policy["persistence_profiles"]["production"]["allowed"])
        self.assertTrue(self.policy["persistence_profiles"]["retain-demo-data"].get("local_only"))
        self.assertEqual(len(self.policy["residual_categories"]), 18)
        self.assertEqual(self.policy["cloud"]["billing_lag_hours"], 24)
        self.assertFalse(self.policy["local"]["host"] != "127.0.0.1")
        broken = copy.deepcopy(self.policy)
        del broken["cloud"]
        with self.assertRaises(lc.RefusalError):
            lc.validate_policy(broken)
        broken = copy.deepcopy(self.policy)
        broken["residual_categories"].append(dict(broken["residual_categories"][0]))
        with self.assertRaises(lc.RefusalError):
            lc.validate_policy(broken)
        broken = copy.deepcopy(self.policy)
        broken["residual_categories"][0]["commands"] = "aws ec2 run-instances"
        with self.assertRaises(lc.RefusalError):
            lc.validate_policy(broken)

    def test_environment_and_date_validation(self) -> None:
        self.assertEqual(lc.resolve_environment_name(self.policy, "local-demo"), "local-demo")
        self.assertEqual(lc.resolve_environment_name(self.policy, " aws-dev "), "aws-dev")
        for raw in ("prod", "production", "shared", "platform", "default", "unknown", "x-prod", "shared-a", "", "Bad_Name", "../x", "a" * 40):
            with self.assertRaises(lc.RefusalError, msg=raw):
                lc.resolve_environment_name(self.policy, raw)
        self.assertEqual(lc.validate_iso_date("2099-12-31"), date(2099, 12, 31))
        self.assertEqual(lc.validate_iso_date("2028-02-29"), date(2028, 2, 29))
        for raw in ("2027-02-29", "2099/01/01", "99-01-01", "2099-1-1"):
            with self.assertRaises(lc.UsageError, msg=raw):
                lc.validate_iso_date(raw)

    def test_state_root_resolution_guards(self) -> None:
        default_root = (PROJECT_ROOT / ".lifecycle").resolve()
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(lc.resolve_state_root(None, self.policy), default_root)
        self.assertEqual(
            lc.resolve_state_root(str(PROJECT_ROOT / ".lifecycle" / "nested"), self.policy),
            (PROJECT_ROOT / ".lifecycle" / "nested").resolve(),
        )
        workspace_root = lc.WORKSPACE_ROOT.resolve()
        for bad in (
            workspace_root,
            lc.WORKSPACE_ROOT / "04_APPLICATION" / "ecommerce-platform",
            lc.WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform" / "x",
            lc.WORKSPACE_ROOT / "06_OPERATIONS" / "ENVIRONMENT_LIFECYCLE.md" / "x",
            Path.home().resolve(),
        ):
            with self.assertRaises(lc.RefusalError, msg=str(bad)):
                lc.resolve_state_root(str(bad), self.policy)

    def test_state_paths_and_safe_removal(self) -> None:
        root = self.tmp / "state"
        self.assertEqual(lc.safe_state_path(root, "local/demo/ledger.json"), (root / "local/demo/ledger.json").resolve())
        for bad in ("../escape", "/abs/path", "", "a/../../b"):
            with self.assertRaises(lc.RefusalError, msg=bad):
                lc.safe_state_path(root, bad)
        inside = root / "inside" / "dir"
        inside.mkdir(parents=True)
        outside = self.tmp / "outside.txt"
        outside.write_text("keep", encoding="utf-8")
        with self.assertRaises(lc.RefusalError):
            lc.remove_tree_safe(outside, root)
        with self.assertRaises(lc.RefusalError):
            lc.remove_tree_safe(root, root)
        self.assertTrue(outside.is_file())
        lc.remove_tree_safe(inside, root)
        self.assertFalse(inside.exists())
        self.assertTrue(root.exists())
        link = root / "link"
        link.symlink_to(outside)
        lc.remove_tree_safe(link, root)
        self.assertFalse(link.exists())
        self.assertTrue(outside.is_file())

    def test_build_context_local_and_cloud(self) -> None:
        local_args = argparse.Namespace(
            environment="local-demo", persistence=None, region="eu-west-1",
            aws_profile="ignored", expiry="1999-01-01", expected_account=None,
        )
        local_ctx = lc.build_context(self.policy, self.tmp / "s1", local_args)
        self.assertEqual(local_ctx.target, "local")
        self.assertEqual(local_ctx.region, "local")
        self.assertEqual(local_ctx.persistence, "ephemeral-demo")
        self.assertEqual(local_ctx.state_key, "local/local-demo/lifecycle-state.json")
        self.assertEqual(local_ctx.ledger_key, "local/local-demo/lifecycle-state.json")
        self.assertEqual(local_ctx.tags["env"], "local-demo")
        self.assertEqual(local_ctx.tags["expiry"], "disposable")
        self.assertIsNone(local_ctx.terraform_dir)
        self.assertEqual(len(local_ctx.protected_paths), 4)

        cloud_args = argparse.Namespace(
            environment="aws-dev", persistence=None, region="us-west-2",
            aws_profile="approved-lab", expiry="2099-06-30", expected_account="123456789012",
        )
        cloud_ctx = lc.build_context(self.policy, self.tmp / "s2", cloud_args)
        self.assertEqual(cloud_ctx.target, "cloud")
        self.assertEqual(cloud_ctx.region, "us-west-2")
        self.assertEqual(cloud_ctx.workspace, "aws-dev")
        self.assertEqual(cloud_ctx.tags["expiry"], "2099-06-30")
        self.assertEqual(cloud_ctx.aws_profile, "approved-lab")
        self.assertTrue(str(cloud_ctx.terraform_dir).endswith("05_INFRASTRUCTURE/terraform/environments/aws-dev"))
        self.assertTrue(str(cloud_ctx.backend_hcl).endswith("backend.hcl"))
        self.assertTrue(str(cloud_ctx.backend_example).endswith("backend.hcl.example"))
        self.assertEqual(cloud_ctx.state_key, "env/aws-dev/terraform.tfstate")

        bad_region = argparse.Namespace(environment="aws-dev", persistence=None, region="bad", aws_profile="p", expiry="2099-01-01")
        with self.assertRaises(lc.UsageError):
            lc.build_context(self.policy, self.tmp / "s3", bad_region)
        bad_expiry = argparse.Namespace(environment="aws-dev", persistence=None, region="us-east-1", aws_profile="p", expiry="3000-99-99")
        with self.assertRaises(lc.UsageError):
            lc.build_context(self.policy, self.tmp / "s3", bad_expiry)
        prod = argparse.Namespace(environment="aws-dev", persistence="production", region="us-east-1", aws_profile="p", expiry="2099-01-01")
        with self.assertRaises(lc.RefusalError):
            lc.build_context(self.policy, self.tmp / "s3", prod)
        retain = argparse.Namespace(environment="aws-dev", persistence="retain-demo-data", region="us-east-1", aws_profile="p", expiry="2099-01-01")
        with self.assertRaises(lc.RefusalError):
            lc.build_context(self.policy, self.tmp / "s3", retain)

    def test_terraform_env_propagates_profile_and_region(self) -> None:
        cloud_args = argparse.Namespace(
            environment="aws-dev", persistence=None, region="us-east-2",
            aws_profile="approved-lab", expiry="2099-06-30",
        )
        ctx = lc.build_context(self.policy, self.tmp / "s", cloud_args)
        with mock.patch.dict(os.environ, {"AWS_PROFILE": "wrong", "AWS_REGION": "wrong"}, clear=False):
            env = lc.terraform_env(ctx)
        self.assertEqual(env["AWS_PROFILE"], "approved-lab")
        self.assertEqual(env["AWS_REGION"], "us-east-2")
        self.assertEqual(env["AWS_DEFAULT_REGION"], "us-east-2")
        self.assertEqual(env["TF_INPUT"], "0")
        self.assertEqual(env["AWS_EC2_METADATA_DISABLED"], "true")

    def test_typed_confirmation(self) -> None:
        args = argparse.Namespace(environment="local-demo", persistence=None)
        ctx = lc.build_context(self.policy, self.tmp / "s", args)
        with self.assertRaises(lc.ConfirmationError):
            lc.require_typed_confirmation(ctx, "wrong", "down")
        lc.require_typed_confirmation(ctx, "local-demo", "down")
        with mock.patch.object(sys, "stdin", io.StringIO()):
            with self.assertRaises(lc.ConfirmationError):
                lc.require_typed_confirmation(ctx, None, "down")
        with mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)):
            with mock.patch("builtins.input", return_value="local-demo"):
                lc.require_typed_confirmation(ctx, None, "down")
        with mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)):
            with mock.patch("builtins.input", return_value="nope"):
                with self.assertRaises(lc.ConfirmationError):
                    lc.require_typed_confirmation(ctx, None, "down")

    def test_cloud_guards(self) -> None:
        args = argparse.Namespace(
            environment="aws-dev", persistence=None, region="us-east-1",
            aws_profile="approved-lab", expiry="2099-06-30",
        )
        ctx = lc.build_context(self.policy, self.tmp / "s", args)
        bare = argparse.Namespace(cloud_read=False)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ALLOW_CLOUD_READ", None)
            os.environ.pop("ALLOW_CLOUD_LIFECYCLE", None)
            with self.assertRaises(lc.GuardError):
                lc.require_cloud_write(ctx)
            with self.assertRaises(lc.GuardError):
                lc.require_cloud_read(ctx, bare)
            lc.require_cloud_read(ctx, argparse.Namespace(cloud_read=True))
            os.environ["ALLOW_CLOUD_READ"] = "1"
            lc.require_cloud_read(ctx, bare)
            with self.assertRaises(lc.GuardError):
                lc.require_cloud_write(ctx)
            os.environ["ALLOW_CLOUD_LIFECYCLE"] = "1"
            lc.require_cloud_write(ctx)
            lc.require_cloud_read(ctx, bare, write_implies_read=True)

    def test_policy_commands_are_read_only(self) -> None:
        total = 0
        for category in self.policy["residual_categories"]:
            for command in category["commands"]:
                total += 1
                tokens = lc.shlex.split(command)
                self.assertIsNone(lc.forbidden_policy_command(tokens), command)
                self.assertIn("--region", tokens)
                self.assertIn("--output", tokens)
        self.assertEqual(total, 30)
        bad_commands = [
            [],
            ["aws"],
            ["terraform", "apply"],
            ["aws", "ec2", "terminate-instances"],
            ["aws", "ec2", "run-instances"],
            ["aws", "iam", "create-access-key"],
            ["aws", "s3", "rm", "s3://bucket/key", "--recursive"],
            ["aws", "s3api", "delete-bucket"],
            ["aws", "ecs", "update-service"],
            ["aws", "rds", "delete-db-instance"],
            ["aws", "dynamodb", "delete-item"],
            ["aws", "kms", "schedule-key-deletion"],
            ["aws", "secretsmanager", "delete-secret"],
            ["aws", "apigatewayv2", "delete-api"],
            ["aws", "logs", "delete-log-group"],
        ]
        for tokens in bad_commands:
            self.assertIsNotNone(lc.forbidden_policy_command(tokens), tokens)

    def test_parse_backend_result_count_plan_and_summary_helpers(self) -> None:
        example = PROJECT_ROOT.parent.parent / "05_INFRASTRUCTURE" / "terraform" / "environments" / "aws-dev" / "backend.hcl.example"
        parsed = lc.parse_backend_hcl(example)
        self.assertEqual(parsed["key"], "env/aws-dev/terraform.tfstate")
        self.assertEqual(parsed["region"], "us-east-1")
        self.assertEqual(parsed["use_lockfile"], "true")
        self.assertEqual(lc.result_count(None), 0)
        self.assertEqual(lc.result_count([]), 0)
        self.assertEqual(lc.result_count({}), 0)
        self.assertEqual(lc.result_count([1, 2, 3]), 3)
        self.assertEqual(lc.result_count({"ResourceTagMappingList": [{}, {}]}), 2)
        self.assertEqual(lc.result_count({"Aliases": [1]}), 1)
        self.assertEqual(lc.result_count({"unknown": [1, 2, 3, 4]}), 4)
        self.assertEqual(lc.result_count({"a": "scalar"}), 0)
        self.assertEqual(lc.result_count(5), 1)
        plan_text = "\n".join([
            "Terraform will perform the following actions:",
            "  # module.a.aws_ecs_service.x will be destroyed",
            '  - resource "aws_ecs_service" "x" {}',
            "  # module.b.aws_s3_bucket.y will be created",
            "  # module.c.aws_iam_role.z will be updated in-place",
            "Plan: 1 to add, 1 to change, 1 to destroy.",
        ])
        summary = lc.plan_summary(plan_text)
        self.assertEqual(summary["line_count"], 6)
        self.assertEqual(summary["resource_actions"], 3)
        self.assertEqual(len(summary["plan_tail"]), 6)
        self.assertEqual(len(summary["sha256"]), 64)
        rows = [
            {"status": "FOUND", "expected": False},
            {"status": "FOUND", "expected": True},
            {"status": "CLEAN", "expected": True},
            {"status": "UNKNOWN", "expected": False},
            {"status": "MANUAL_REVIEW", "expected": False},
        ]
        stats = lc.summarize_rows(rows)
        self.assertEqual(stats, {"found": 2, "clean": 1, "unknown": 1, "manual_review": 1, "unexpected": 2})
        self.assertTrue(lc.checks_ok([{"passed": True}, {"passed": None}]))
        self.assertFalse(lc.checks_ok([{"passed": True}, {"passed": False}]))


class CloudOrchestrationMockedTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="env-lifecycle-cloud-mock-"))
        self.policy = lc.load_policy()
        self.cloud_args = argparse.Namespace(
            environment="aws-dev", persistence=None, region="us-east-1",
            aws_profile="approved-lab", expiry="2099-06-30", expected_account="123456789012",
            confirm=None, cloud_read=True, no_save=False, suite="smoke",
            lines=10, service="all", since_minutes=15, port=None,
        )
        self.ctx = lc.build_context(self.policy, self.tmp / "state", self.cloud_args)
        self.live = {
            "account": "123456789012", "arn": "arn:aws:iam::123456789012:role/course-lab-role",
            "user_id": "AIDAEXAMPLE", "profile": "approved-lab", "region": "us-east-1",
        }
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_cloud_up_requires_confirmation_after_plan_then_saves_full_evidence(self) -> None:
        calls: list[str] = []
        show_text = (
            "Terraform will perform the following actions:\n"
            "  # module.runtime.aws_ecs_service.catalog will be created\n"
            "  # module.edge.aws_apigatewayv2_api.main will be created\n"
            "Plan: 2 to add, 0 to change, 0 to destroy.\n"
        )

        def fake_plan(ctx: lc.EnvContext, destroy: bool = False, out_file: Path | None = None) -> subprocess.CompletedProcess[str]:
            calls.append(f"plan:destroy={destroy}")
            if out_file is None:
                return subprocess.CompletedProcess([], 0, show_text, "")
            out_file.write_bytes(b"fake-plan-binary")
            return subprocess.CompletedProcess([], 0, "", "")

        def fake_show(ctx: lc.EnvContext, plan_file: Path) -> str:
            calls.append("show")
            return show_text

        def fake_apply(ctx: lc.EnvContext, plan_file: Path) -> subprocess.CompletedProcess[str]:
            calls.append("apply")
            return subprocess.CompletedProcess([], 0, "Apply complete! Resources: 2 added.\n", "")

        def fake_outputs(ctx: lc.EnvContext) -> dict:
            calls.append("outputs")
            return {
                "runtime_enabled": True, "runtime_service_count": 8, "target_group_count": 9,
                "internal_alb_enabled": True, "public_alb_enabled": True, "edge_enabled": True,
                "observability_alarm_count": 12, "observability_dashboard_name": "tf-aws-dev",
                "edge_api_invoke_url": "https://example.invalid",
            }

        def fake_smoke(ctx: lc.EnvContext, profile: str, outputs: dict) -> list[dict]:
            calls.append("smoke")
            return [{"name": "edge-health", "url": "https://example.invalid/health", "status": 200,
                     "passed": True, "detail": "mocked 200"}]

        with mock.patch.object(lc, "ensure_cloud_preflight", return_value=self.live), \
                mock.patch.object(lc, "terraform_init", side_effect=lambda ctx: calls.append("init")), \
                mock.patch.object(lc, "terraform_plan", side_effect=fake_plan), \
                mock.patch.object(lc, "terraform_show_plan", side_effect=fake_show), \
                mock.patch.object(lc, "terraform_apply_plan", side_effect=fake_apply), \
                mock.patch.object(lc, "terraform_outputs", side_effect=fake_outputs), \
                mock.patch.object(lc, "cloud_smoke", side_effect=fake_smoke), \
                mock.patch.object(sys, "stdin", io.StringIO()):
            with self.assertRaises(lc.ConfirmationError):
                lc.cmd_up(self.ctx, self.cloud_args)
            self.assertEqual(calls, ["init", "plan:destroy=False", "show"])
            self.assertFalse(list(self.ctx.evidence_dir.glob("up-*.json")) if self.ctx.evidence_dir.is_dir() else [])
            self.assertFalse(list(self.ctx.plans_dir.glob("*.tfplan")) if self.ctx.plans_dir.is_dir() else [])

            calls.clear()
            self.cloud_args.confirm = "aws-dev"
            rc = lc.cmd_up(self.ctx, self.cloud_args)
            self.assertEqual(rc, 0)
            self.assertEqual(calls, ["init", "plan:destroy=False", "show", "apply", "outputs", "smoke"])
            self.assertFalse(list(self.ctx.plans_dir.glob("*.tfplan")))
            files = sorted(self.ctx.evidence_dir.glob("up-*.json"))
            self.assertEqual(len(files), 1)
            record = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertEqual(record["action"], "apply-succeeded")
            self.assertTrue(record["cloud_mutation_attempted"])
            self.assertFalse(record["zero_cost_claimed"])
            self.assertEqual(record["status"], "applied-smoke-passed")
            self.assertEqual(record["account_last4"], "9012")
            self.assertEqual(record["apply_output"], "Apply complete! Resources: 2 added.\n")
            self.assertEqual(len(record["apply_output_sha256"]), 64)
            self.assertEqual(record["plan"]["resource_actions"], 2)
            self.assertEqual(record["selected_outputs"]["edge_enabled"], True)

    def test_cloud_plan_preview_is_read_only(self) -> None:
        plan_text = "Terraform will perform the following actions:\n  # aws_s3_bucket.x will be created\nPlan: 1 to add, 0 to change, 0 to destroy.\n"
        with mock.patch.object(lc, "ensure_cloud_preflight", return_value=self.live), \
                mock.patch.object(lc, "terraform_init") as init_mock, \
                mock.patch.object(lc, "terraform_plan", return_value=subprocess.CompletedProcess([], 0, plan_text, "")) as plan_mock, \
                mock.patch.object(lc, "terraform_apply_plan") as apply_mock:
            rc = lc.cmd_plan(self.ctx, self.cloud_args)
            self.assertEqual(rc, 0)
            init_mock.assert_called_once()
            plan_mock.assert_called_once()
            apply_mock.assert_not_called()
            self.assertIsNone(plan_mock.call_args.kwargs["out_file"])
            files = sorted(self.ctx.evidence_dir.glob("plan-*.json"))
            self.assertEqual(len(files), 1)
            record = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertEqual(record["action"], "plan-preview")
            self.assertTrue(record["cloud_read_executed"])
            self.assertFalse(record["cloud_mutation_executed"])
            self.assertFalse(record["zero_cost_claimed"])
            self.assertIn("not available", record["cost_estimate"])

    def test_cloud_down_requires_confirmation_then_captures_output_and_inventory(self) -> None:
        calls: list[str] = []
        show_text = (
            "Terraform will perform the following actions:\n"
            "  # module.ecs.aws_ecs_service.catalog will be destroyed\n"
            "Plan: 0 to add, 0 to change, 1 to destroy.\n"
        )
        residual = {
            "rows": [
                {"id": "ecs", "status": "CLEAN", "expected": False, "detail": "0", "owner": "course-platform",
                 "billing": "Fargate hours", "manual_action": "confirm"},
                {"id": "s3", "status": "FOUND", "expected": False, "detail": "1 bucket", "owner": "course-platform",
                 "billing": "stored bytes", "manual_action": "review versions and delete"},
                {"id": "confluent-cloud", "status": "MANUAL_REVIEW", "expected": False, "detail": "manual", "owner": "learner",
                 "billing": "cluster hours", "manual_action": "console check"},
                {"id": "state-backend", "status": "FOUND", "expected": True, "detail": "preserved", "owner": "platform",
                 "billing": "small ongoing state storage", "manual_action": "keep"},
                {"id": "protected-source", "status": "CLEAN", "expected": True, "detail": "present", "owner": "maintainer",
                 "billing": "none", "manual_action": "keep"},
            ],
        }
        residual["summary"] = lc.summarize_rows(residual["rows"])
        residual.update({
            "environment": "aws-dev", "target": "cloud", "region": "us-east-1",
            "account_last4": "9012", "profile_last4": "role", "cloud_executed": True,
            "billing_lag_hours": 24,
            "settlement_note": self.policy["cloud"]["settlement_note"],
            "zero_cost_claimed": False,
        })

        def fake_plan(ctx: lc.EnvContext, destroy: bool = False, out_file: Path | None = None) -> subprocess.CompletedProcess[str]:
            calls.append(f"plan:destroy={destroy}")
            assert out_file is not None
            out_file.write_bytes(b"fake-destroy-plan")
            return subprocess.CompletedProcess([], 0, "", "")

        def fake_apply(ctx: lc.EnvContext, plan_file: Path) -> subprocess.CompletedProcess[str]:
            calls.append("apply")
            return subprocess.CompletedProcess([], 0, "Destroy complete! Resources: 1 destroyed.\n", "")

        def fake_residual(ctx: lc.EnvContext, profile: str, live: dict) -> dict:
            calls.append("residual")
            return residual

        with mock.patch.object(lc, "ensure_cloud_preflight", return_value=self.live), \
                mock.patch.object(lc, "terraform_init", side_effect=lambda ctx: calls.append("init")), \
                mock.patch.object(lc, "terraform_plan", side_effect=fake_plan), \
                mock.patch.object(lc, "terraform_show_plan", side_effect=lambda ctx, plan: (calls.append("show"), show_text)[1]), \
                mock.patch.object(lc, "terraform_apply_plan", side_effect=fake_apply), \
                mock.patch.object(lc, "collect_cloud_residual", side_effect=fake_residual), \
                mock.patch.object(sys, "stdin", io.StringIO()):
            with self.assertRaises(lc.ConfirmationError):
                lc.cmd_down(self.ctx, self.cloud_args)
            self.assertEqual(calls, ["init", "plan:destroy=True", "show"])
            self.assertFalse(list(self.ctx.plans_dir.glob("*.tfplan")))

            calls.clear()
            self.cloud_args.confirm = "aws-dev"
            rc = lc.cmd_down(self.ctx, self.cloud_args)
            self.assertEqual(rc, 0)
            self.assertEqual(calls, ["init", "plan:destroy=True", "show", "apply", "residual"])
            files = sorted(self.ctx.evidence_dir.glob("down-*.json"))
            self.assertEqual(len(files), 1)
            record = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertEqual(record["action"], "destroy-plan-applied")
            self.assertEqual(record["destroy_output"], "Destroy complete! Resources: 1 destroyed.\n")
            self.assertEqual(len(record["destroy_output_sha256"]), 64)
            self.assertTrue(record["state_backend_preserved"])
            self.assertTrue(record["delete_disposable_data"])
            self.assertFalse(record["zero_cost_claimed"])
            self.assertEqual(record["status"], "destroy-applied-residual-review-required")
            self.assertEqual(record["residual"]["summary"]["unexpected"], 1)
            self.assertEqual(record["residual"]["summary"]["manual_review"], 1)

    def test_cloud_smoke_skips_safely_and_checks_health_with_mocks(self) -> None:
        skipped = lc.cloud_smoke(self.ctx, "approved-lab", {"edge_enabled": False, "edge_api_invoke_url": None})
        self.assertEqual(len(skipped), 1)
        self.assertIsNone(skipped[0]["passed"])
        self.assertIn("skipped (not a pass)", skipped[0]["detail"])

        def fake_http(url: str, timeout: float = 5.0) -> dict:
            if url.endswith("/health"):
                return {"ok": True, "status": 200, "json": {"status": "UP"}, "text": "", "error": None}
            if url.endswith("/v1/products"):
                return {"ok": False, "status": 401, "json": None, "text": "", "error": None}
            raise AssertionError(url)

        with mock.patch.object(lc, "http_get", side_effect=fake_http):
            results = lc.cloud_smoke(self.ctx, "approved-lab", {
                "edge_enabled": True, "edge_api_invoke_url": "https://edge.example.invalid/",
            })
        self.assertEqual([row["name"] for row in results], ["edge-health", "edge-jwt-missing-token"])
        self.assertTrue(all(row["passed"] for row in results))

        with mock.patch.object(lc, "http_get", return_value={"ok": False, "status": 500, "json": None, "text": "err", "error": None}):
            failed = lc.cloud_smoke(self.ctx, "approved-lab", {
                "edge_enabled": True, "edge_api_invoke_url": "https://edge.example.invalid",
            })
        self.assertFalse(failed[0]["passed"])

    def test_collect_cloud_residual_with_mocked_aws_responses(self) -> None:
        invoked: list[str] = []

        def fake_aws(ctx: lc.EnvContext, profile: str, command_text: str, account: str, timeout: int = 45) -> subprocess.CompletedProcess[str]:
            invoked.append(command_text)
            if "s3api list-buckets" in command_text:
                return subprocess.CompletedProcess([], 0, json.dumps({"Buckets": [{"Name": "tf-aws-dev-logs"}]}), "")
            if "kms list-aliases" in command_text:
                return subprocess.CompletedProcess([], 0, json.dumps({"Aliases": []}), "")
            if "route53 list-hosted-zones" in command_text:
                return subprocess.CompletedProcess([], 255, "", "AccessDenied: mocked")
            if "ec2 describe-instances" in command_text:
                return subprocess.CompletedProcess([], 0, "not-json", "")
            return subprocess.CompletedProcess([], 0, json.dumps({"Items": []}), "")

        with mock.patch.object(lc, "run_policy_aws_command", side_effect=fake_aws):
            report = lc.collect_cloud_residual(self.ctx, "approved-lab", self.live)
        rows = {row["id"]: row for row in report["rows"]}
        self.assertEqual(len(rows), 20)  # 18 policy categories + protected-source + state-backend
        self.assertEqual(rows["s3"]["status"], "FOUND")
        self.assertIn("aws s3api list-buckets: 1 item(s)", rows["s3"]["detail"])
        self.assertIn("inspect object versions", rows["s3"]["manual_action"])
        self.assertEqual(rows["ecs"]["status"], "CLEAN")
        self.assertEqual(rows["dns-acm"]["status"], "UNKNOWN")
        self.assertEqual(rows["hashicorp-runtime-labs"]["status"], "UNKNOWN")
        self.assertEqual(rows["confluent-cloud"]["status"], "MANUAL_REVIEW")
        self.assertEqual(rows["ci-caches"]["status"], "MANUAL_REVIEW")
        self.assertEqual(rows["saas-trials"]["status"], "MANUAL_REVIEW")
        self.assertEqual(rows["protected-source"]["status"], "CLEAN")
        self.assertEqual(rows["state-backend"]["status"], "FOUND")
        self.assertTrue(rows["state-backend"]["expected"])
        self.assertFalse(report["zero_cost_claimed"])
        self.assertTrue(report["cloud_executed"])
        self.assertEqual(report["billing_lag_hours"], 24)
        self.assertEqual(report["summary"]["manual_review"], 3)
        self.assertEqual(report["summary"]["found"], 2)
        self.assertEqual(report["summary"]["unknown"], 2)
        self.assertEqual(report["summary"]["unexpected"], 3)  # s3 FOUND + dns UNKNOWN + hashicorp UNKNOWN
        self.assertEqual(len(invoked), 30)
        for command_text in invoked:
            tokens = lc.shlex.split(command_text)
            self.assertIsNone(lc.forbidden_policy_command(tokens))
        self.assertTrue(all("--profile" not in command and "delete-" not in command for command in invoked))

    def test_cloud_status_and_logs_use_read_only_calls_when_mocked(self) -> None:
        statuses = {
            "environment": "aws-dev", "aws_region": "us-east-1", "aws_account_id": "123456789012",
            "runtime_enabled": True, "runtime_service_count": 8, "runtime_cluster_name": "tf-aws-dev-cluster",
            "edge_enabled": True, "edge_api_invoke_url": "https://edge.invalid",
            "observability_alarm_count": 12, "bucket_count": 4,
        }
        aws_calls: list[list[str]] = []

        def fake_aws(ctx: lc.EnvContext, profile: str, service_args: list[str], timeout: int = 45,
                     check: bool = True) -> subprocess.CompletedProcess[str]:
            aws_calls.append(service_args)
            if service_args[0] == "resourcegroupstaggingapi":
                return subprocess.CompletedProcess([], 0, json.dumps({"ResourceTagMappingList": [{"ResourceARN": "arn:x"}]}), "")
            if service_args[:2] == ["ecs", "list-services"]:
                return subprocess.CompletedProcess([], 0, json.dumps({"serviceArns": ["arn:service/catalog"]}), "")
            if service_args[:2] == ["ecs", "describe-services"]:
                return subprocess.CompletedProcess([], 0, json.dumps({"services": [{
                    "serviceName": "catalog", "status": "ACTIVE", "desiredCount": 1,
                    "runningCount": 1, "pendingCount": 0,
                }]}), "")
            if service_args[:2] == ["logs", "filter-log-events"]:
                return subprocess.CompletedProcess([], 0, json.dumps({"events": [{
                    "timestamp": 1766000000000, "message": "mocked log line",
                }]}), "")
            raise AssertionError(service_args)

        args = argparse.Namespace(**vars(self.cloud_args))
        with mock.patch.object(lc, "ensure_cloud_preflight", return_value=self.live), \
                mock.patch.object(lc, "terraform_init"), \
                mock.patch.object(lc, "terraform_outputs", return_value=statuses), \
                mock.patch.object(lc, "run_aws", side_effect=fake_aws):
            rc_status = lc.cmd_status(self.ctx, args)
            self.assertEqual(rc_status, 0)
            self.assertEqual(aws_calls[0][:2], ["resourcegroupstaggingapi", "get-resources"])
            self.assertEqual(aws_calls[1][:2], ["ecs", "list-services"])
            self.assertEqual(aws_calls[2][:2], ["ecs", "describe-services"])

            aws_calls.clear()
            rc_logs = lc.cmd_logs(self.ctx, args)
            self.assertEqual(rc_logs, 0)
            self.assertEqual(len(aws_calls), 8)
            self.assertTrue(all(call[:2] == ["logs", "filter-log-events"] for call in aws_calls))
            for call in aws_calls:
                self.assertTrue(call[2].startswith("--log-group-name"))
        # No AWS mutation verbs occur.
        joined = " ".join(" ".join(call) for call in aws_calls)
        self.assertNotIn("delete", joined)
        self.assertNotIn("terminate", joined)


class WrapperAndScanTestCase(unittest.TestCase):
    def test_scripts_compile_and_no_secrets_in_project(self) -> None:
        for path in (LIFECYCLE_PY, PROJECT_ROOT / "probe_server.py"):
            completed = subprocess.run([sys.executable, "-m", "py_compile", str(path)], capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
        env_wrapper = ENV_WRAPPER.read_text(encoding="utf-8")
        self.assertTrue(env_wrapper.startswith("#!/usr/bin/env bash"))
        syntax = subprocess.run(["bash", "-n", str(ENV_WRAPPER)], capture_output=True, text=True)
        self.assertEqual(syntax.returncode, 0, syntax.stderr)
        secret_patterns = ("AKIA" + "IOSFODNN7EXAMPLE", "BEGIN RSA PRIVATE KEY", "aws_secret_access_key" + " =")
        for path in list(PROJECT_ROOT.glob("*.py")) + list(PROJECT_ROOT.glob("*.json")) + list(PROJECT_ROOT.glob("bin/*")):
            text = path.read_text(encoding="utf-8", errors="replace")
            for pattern in secret_patterns:
                self.assertNotIn(pattern, text, f"unexpected secret marker in {path}")
        for path in (PROJECT_ROOT / "lifecycle.py", PROJECT_ROOT / "probe_server.py"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("TO" + "DO", text)
            self.assertNotIn("FIX" + "ME", text)
            self.assertNotIn("HA" + "CK", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
````


### File 10 — `06_OPERATIONS/environment-lifecycle/scripts/scan_project.py` — NEW (file 10 of 13 for reference 52)

Purpose: Offline scanner rejecting hardcoded secret patterns, TODO/FIXME/HACK markers and source suppressions.

````text
#!/usr/bin/env python3
"""Local secret/marker/suppression scan for the environment lifecycle project.

This is a teaching guardrail, not a replacement for a dedicated secret scanner.
It skips runtime state, Python caches, the project scanner itself and binary
files. It never calls AWS or Terraform.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP_DIRS = {".lifecycle", "__pycache__", ".git", ".pytest_cache"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".sqlite", ".db"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".ps1", ".cmd", ".txt", ".yml", ".yaml",
    ".toml", ".cfg", ".ini", "", ".gitignore",
}
MAX_FILE_BYTES = 1_000_000

# Build sensitive literals from fragments so this scanner does not flag itself.
FORBIDDEN_PATTERNS = [
    ("TODO/FIXME/HACK marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    ("lint/type suppression", re.compile("@ts-" + "ignore|@ts-" + "expect-error|# type: " + "ignore")),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("AWS secret access key assignment", re.compile(
        r"aws_secret_access_key\s*[:=]\s*['\"][A-Za-z0-9/+=]{20,}['\"]", re.IGNORECASE)),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("hardcoded password assignment", re.compile(
        r"(?i)\b(password|passwd|secret)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]")),
]


def main() -> int:
    project_root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    if not project_root.is_dir():
        print(f"project root not found: {project_root}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    for path in sorted(project_root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(project_root).parts):
            continue
        if not path.is_file():
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        if path.suffix in SKIP_SUFFIXES:
            continue
        if path.name != ".gitignore" and path.suffix not in TEXT_SUFFIXES:
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        scanned += 1
        relative = path.relative_to(project_root)
        for line_number, line in enumerate(text.splitlines(), start=1):
            for label, pattern in FORBIDDEN_PATTERNS:
                if pattern.search(line):
                    findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"PROJECT SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"PROJECT SCAN PASSED: scanned {scanned} text files; "
        "no hardcoded secrets, TODO/FIXME/HACK markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````


### File 11 — `06_OPERATIONS/environment-lifecycle/scripts/verify_reference_52.py` — NEW (file 11 of 13 for reference 52)

Purpose: Offline validator checking required headings/disclosures, exact full-file sections in order, 10 numbered Mermaid diagrams, policy invariants, residue, map row 52, preserved rows 51/51A, pointer 53 and table widths.

````text
#!/usr/bin/env python3
"""Offline validator for reference 52 documentation and project sections.

Checks that every documented full-file section matches the actual file exactly,
that required explanatory sections and 10 numbered high-contrast Mermaid
diagrams exist, that the turn record is final, that policy invariants hold,
that no local runtime state/plan residue exists in the project, and that the
service map has row 52, preserves rows 51/51A, points to reference 53 and has
zero pipe-table width mismatches. It never calls AWS or Terraform.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[1]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
POLICY_PATH = PROJECT_ROOT / "lifecycle_policy.json"

EXPECTED_FILES = [
    "06_OPERATIONS/environment-lifecycle/.gitignore",
    "06_OPERATIONS/environment-lifecycle/README.md",
    "06_OPERATIONS/environment-lifecycle/lifecycle_policy.json",
    "06_OPERATIONS/environment-lifecycle/lifecycle.py",
    "06_OPERATIONS/environment-lifecycle/probe_server.py",
    "06_OPERATIONS/environment-lifecycle/bin/env",
    "06_OPERATIONS/environment-lifecycle/bin/env.cmd",
    "06_OPERATIONS/environment-lifecycle/bin/env.ps1",
    "06_OPERATIONS/environment-lifecycle/tests/test_lifecycle.py",
    "06_OPERATIONS/environment-lifecycle/scripts/scan_project.py",
    "06_OPERATIONS/environment-lifecycle/scripts/verify_reference_52.py",
    "06_OPERATIONS/environment-lifecycle/scripts/run-local-validation.sh",
    "06_OPERATIONS/README.md",
]
REQUIRED_HEADINGS = [
    "# 52 — Environment Lifecycle: Check, Plan, Up, Status, Logs, Test, Down and Residual-Check Full Reference",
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
    "local-demo",
    "aws-dev",
    "ephemeral-demo",
    "retain-demo-data",
    "production",
    "ALLOW_CLOUD_LIFECYCLE",
    "ALLOW_CLOUD_READ",
    "LIFECYCLE_EXPECTED_ACCOUNT_ID",
    "LIFECYCLE_EXPIRY",
    "AWS_PROFILE",
    "backend.hcl",
    "env/aws-dev/terraform.tfstate",
    "state backend",
    "typed",
    "residual",
    "billing lag",
    "24",
    "zero cost",
    "Terraform",
    "KMS",
    "kms list-keys",
    "Confluent Cloud",
    "Windows",
    "pwsh",
    "no AWS credentials",
    "reference 51A",
    "53",
]


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 52 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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


def main() -> int:
    errors: list[str] = []
    if not DOC_PATH.is_file():
        print(f"reference doc missing: {DOC_PATH}", file=sys.stderr)
        return 2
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
    diagram_headings = re.findall(r"^### Diagram 52\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, {len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != 10:
        errors.append(f"expected 10 Mermaid diagrams, found {len(mermaid_blocks)}")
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

    try:
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"policy cannot be loaded: {error}")
        policy = {}
    if policy:
        if policy.get("schema_version") != 1:
            errors.append("policy schema_version must be 1")
        if set(policy.get("allowed_environments", {})) != {"local-demo", "aws-dev"}:
            errors.append("policy allowed environments must be exactly local-demo and aws-dev")
        if policy.get("cloud", {}).get("allowed_profiles") != ["ephemeral-demo"]:
            errors.append("cloud allowed profiles must be exactly ephemeral-demo")
        if policy.get("persistence_profiles", {}).get("production", {}).get("allowed") is not False:
            errors.append("production persistence profile must be disallowed")
        if not policy.get("persistence_profiles", {}).get("retain-demo-data", {}).get("local_only"):
            errors.append("retain-demo-data must be local_only")
        if policy.get("cloud", {}).get("billing_lag_hours") != 24:
            errors.append("policy billing_lag_hours must be 24")
        if len(policy.get("residual_categories", [])) != 18:
            errors.append("policy must contain 18 residual categories")
        if len(policy.get("local_residual", [])) != 5:
            errors.append("policy must contain 5 local residual rows")
        refused = {"prod", "production", "shared", "platform", "default", "unknown"}
        if not refused <= set(policy.get("refused_environment_names", [])):
            errors.append("policy refused_environment_names missing required entries")

    if (PROJECT_ROOT / ".lifecycle").exists():
        errors.append("runtime .lifecycle residue exists in project; validation must use a temp state root")
    plan_residue = [
        str(path.relative_to(WORKSPACE_ROOT))
        for path in PROJECT_ROOT.rglob("*.tfplan")
        if "__pycache__" not in path.parts
    ]
    if plan_residue:
        errors.append(f"Terraform plan residue exists in project: {plan_residue}")

    errors.extend(table_width_errors(doc, "doc 52"))

    if not MAP_PATH.is_file():
        errors.append(f"service reference map missing: {MAP_PATH}")
    else:
        map_text = MAP_PATH.read_text(encoding="utf-8")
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
            errors.append("service map row 52 registry entry is missing")
        if row_52 and ("PLANNED" in row_52 or "NOT CREATED" in row_52):
            errors.append("service map registry row 52 still marks reference 52 as planned/not created")
        if "| 51 |" not in map_text or "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md" not in map_text:
            errors.append("service map row 51 was modified or removed")
        if "| 51A |" not in map_text or "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md" not in map_text:
            errors.append("service map row 51A was modified or removed")
        if "reference **`53`**" not in map_text and "reference `53`" not in map_text:
            errors.append("service map does not point the next numbered move at reference 53")
        map_width_errors = table_width_errors(map_text, "SERVICE_REFERENCE_MAP.md")
        if map_width_errors:
            errors.extend(map_width_errors[:10])
        else:
            print("Service map table-width check: 0 errors.")

    if errors:
        return fail(errors)
    print(
        "REFERENCE 52 VALIDATION PASSED: "
        f"{len(sections)}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{len(mermaid_blocks)} numbered Mermaid diagrams, policy invariants, no runtime/plan residue, "
        "turn record at end, map row 52 preserved rows 51/51A and canonical pointer 53."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````


### File 12 — `06_OPERATIONS/environment-lifecycle/scripts/run-local-validation.sh` — NEW (file 12 of 13 for reference 52)

Purpose: Repeatable offline validation runner using a temporary state root and no AWS/Terraform cloud calls.

````text
#!/usr/bin/env bash
# Offline, no-cloud local validation for the environment lifecycle controller.
# It uses only a temporary state root and loopback synthetic probe; it never
# invokes AWS, Terraform cloud operations or Docker.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "[1/8] Compiling Python and checking shell wrapper syntax..."
python3 -m py_compile lifecycle.py probe_server.py tests/test_lifecycle.py \
  scripts/scan_project.py scripts/verify_reference_52.py
bash -n bin/env scripts/run-local-validation.sh

echo "[2/8] Scanning project files for secrets, markers and suppressions..."
python3 scripts/scan_project.py "$PROJECT_DIR"

echo "[3/8] Running offline unit/integration tests..."
python3 -m unittest discover -s tests -p 'test_*.py'

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/env-lifecycle-validation.XXXXXX")"
export ECOMMERCE_LIFECYCLE_STATE_ROOT="$TMP_ROOT/state"
cleanup() {
  if [[ -f "$TMP_ROOT/state/local/local-demo/lifecycle-state.json" ]]; then
    ./bin/env down -e local-demo --confirm local-demo >/dev/null 2>&1 || true
  fi
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

PORT="$(python3 - <<'PY'
import socket
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.bind(("127.0.0.1", 0))
    print(sock.getsockname()[1])
PY
)"

echo "[4/8] Local lifecycle check, plan, up, status, logs and test suites..."
./bin/env check -e local-demo
./bin/env plan -e local-demo --port "$PORT"
./bin/env up -e local-demo --confirm local-demo --port "$PORT"
./bin/env status -e local-demo
./bin/env logs -e local-demo --lines 4
./bin/env test -e local-demo --suite contract
./bin/env test -e local-demo --suite integration

echo "[5/8] residual-check, typed down, evidence preservation and recreate..."
./bin/env residual-check -e local-demo
./bin/env down -e local-demo --confirm local-demo
./bin/env status -e local-demo
./bin/env residual-check -e local-demo
./bin/env up -e local-demo --confirm local-demo --port "$PORT"
./bin/env status -e local-demo
./bin/env down -e local-demo --confirm local-demo

echo "[6/8] retain-demo-data persistence snapshot and restart..."
./bin/env up -e local-demo --persistence retain-demo-data --confirm local-demo --port "$PORT"
STATE_DIR="$TMP_ROOT/state/local/local-demo"
printf 'synthetic retained note\n' > "$STATE_DIR/runtime/data/retained-note.txt"
./bin/env down -e local-demo --persistence retain-demo-data --confirm local-demo
python3 - "$STATE_DIR" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1]) / "retained-data"
if not any(root.rglob("retained-note.txt")):
    raise SystemExit("retained-demo-data snapshot missing")
if (Path(sys.argv[1]) / "runtime").exists():
    raise SystemExit("runtime directory should be removed after retain down")
PY
./bin/env residual-check -e local-demo --persistence retain-demo-data --no-save

echo "[7/8] Refusals and fail-closed cloud guards (no AWS calls)..."
if ./bin/env plan -e production >/dev/null 2>&1; then
  echo "production environment was not refused" >&2
  exit 1
fi
if env -u ALLOW_CLOUD_READ -u ALLOW_CLOUD_LIFECYCLE -u LIFECYCLE_EXPECTED_ACCOUNT_ID \
    -u LIFECYCLE_EXPIRY \
    ./bin/env plan -e aws-dev >/dev/null 2>&1; then
  echo "aws-dev cloud plan was not blocked by missing guard" >&2
  exit 1
fi
if [[ -e "$TMP_ROOT/state/aws-dev" ]]; then
  echo "cloud guard failure created cloud state unexpectedly" >&2
  exit 1
fi
echo "Refusal/guard checks passed: production refused, aws-dev failed closed before any AWS call."

echo "[8/8] Validating reference 52 exact file sections, diagrams, map and pointer..."
python3 scripts/verify_reference_52.py

echo "LOCAL VALIDATION PASSED: py_compile/bash syntax, project scan, unit tests, local check/plan/up/status/logs/test/residual/down/recreate, retain-demo-data snapshot, production refusal, cloud guard fail-closed and reference 52 validation succeeded (no cloud calls)."
````


### File 13 — `06_OPERATIONS/README.md` — UPDATED (operations index) (file 13 of 13 for reference 52)

Purpose: Operations index updated to point to the reference 52 lifecycle tooling and note cloud paths are implemented behind guards but NOT EXECUTED.

````text
# Operations

This folder contains the environment lifecycle contract and its tested local/cloud-guarded tooling.

- `ENVIRONMENT_LIFECYCLE.md` is the required command/safety/persistence/recreate contract.
- `environment-lifecycle/` implements reference `52`: `check`, `plan`, `up`, `status`, `logs`, `test`, `down`, `residual-check` with macOS/Linux (`bin/env`) and Windows (`bin/env.cmd`, `bin/env.ps1`) wrappers around the Python core. Local `local-demo` runs only a loopback synthetic probe; cloud `aws-dev` paths are implemented but guarded and **NOT EXECUTED** against AWS (no AWS credentials/account/CLI v2 used). See `environment-lifecycle/README.md` and reference `52` for commands, evidence, guard approvals and honest limitations.
````

## Local validation evidence

All evidence below was produced locally on macOS with Python 3.12.12, Terraform 1.17.2 present (unused for cloud), GNU bash 5.3.3 and `/opt/homebrew/bin/mmdc`; `aws` CLI v2 and `pwsh` are absent. Temporary state roots were under the OS temp directory, not inside the project.

| Check | Command actually executed | Actual result |
|---|---|---|
| Python compile | `python3 -m py_compile lifecycle.py probe_server.py tests/test_lifecycle.py scripts/scan_project.py scripts/verify_reference_52.py` | Exit 0, no syntax errors. |
| Shell syntax | `bash -n bin/env scripts/run-local-validation.sh` | Exit 0. |
| Project scan | `python3 scripts/scan_project.py .` | `PROJECT SCAN PASSED: scanned 11 text files; no hardcoded secrets, TODO/FIXME/HACK markers or suppressions found.` |
| Offline test suite | `python3 -m unittest discover -s tests -p 'test_*.py'` | `Ran 28 tests ... OK`; no probe process left running. |
| Local lifecycle full run | Temp `ECOMMERCE_LIFECYCLE_STATE_ROOT=<tmp>/state`; `check`, `plan`, `up --confirm local-demo`, `status`, `logs --lines 4`, `test --suite contract`, `test --suite integration`, `residual-check`, `down --confirm local-demo`, `status`, `residual-check --no-save`, `up` again, `down` again. | All exit 0; smoke checks `/health/live`, `/health/ready`, `/api/info`, `/api/synthetic`, 404 passed twice with new PIDs; down removed `runtime/` while preserving evidence/ledger; residual after down showed evidence `FOUND` and other rows `CLEAN`; probe stopped. |
| Retention run | Temp state root; `up --persistence retain-demo-data`, created synthetic `runtime/data/retained-note.txt`, `down --persistence retain-demo-data --confirm local-demo`. | Exit 0; `runtime/` removed; `retained-data/<timestamp>/retained-note.txt` and `probe-state.json` present; residual reported retained snapshot `FOUND`; evidence files retained. |
| Production refusal | `./bin/env plan -e production` | Exit 3: `ERROR [RefusalError] (exit 3): environment 'production' is explicitly refused`. |
| Cloud guard fail-closed | `env -u ALLOW_CLOUD_READ -u ALLOW_CLOUD_LIFECYCLE -u LIFECYCLE_EXPECTED_ACCOUNT_ID -u LIFECYCLE_EXPIRY ./bin/env plan -e aws-dev` | Exit 4: `ERROR [GuardError] (exit 4): live AWS read blocked before any AWS call: set ALLOW_CLOUD_READ=1 (or pass --cloud-read) only after account, region, profile and budget approval`. No cloud state created. |
| Exact file sections | `python3 scripts/verify_reference_52.py` | Exact 13/13 full-file sections match actual workspace files; 10 numbered Mermaid diagrams; policy invariants; no `.lifecycle`/`.tfplan` residue; map row 52 and rows 51/51A preserved; pointer 53. |
| Map table widths | Included in `verify_reference_52.py` | `Service map table-width check: 0 errors.` |
| Mermaid rendering | `/opt/homebrew/bin/mmdc` for all 10 diagram blocks to temp files | 10/10 rendered without parse error. |
| Offline runner | `./scripts/run-local-validation.sh` | Exit 0; all 8 steps passed in temp state root; production refusal and `aws-dev` guard fail-closed confirmed; no AWS/Terraform cloud call. |

**Evidence honesty:** the local loopback probe and all temp state roots were stopped/removed after validation. No `.lifecycle/`, `evidence/`, `retained-data/`, `*.tfplan`, `__pycache__/` residue is committed. **No cloud command, AWS API call, AWS CLI v2 invocation, Terraform cloud plan/apply/destroy, image push, database operation or cloud residual check was executed.**

## Warnings, limitations and honest gap register

| Warning / gap | What is actually true | Impact / what not to claim | Required action / mitigation |
|---|---|---|---|
| Cloud lifecycle NOT EXECUTED | Cloud paths exist in code and are guard/mock tested only; `aws` CLI and cloud credentials were not used. | Do not claim AWS deployment, cloud status/logs/smoke, cloud destroy or cloud residual discovery happened. | Obtain explicit recorded account/region/budget/profile/expiry approval and reviewed plan before running cloud commands; then capture real evidence. |
| Billing/usage reporting lag | Policy states `24` hours; provider charges can persist until residuals are removed. | A clean destroy plan or empty-looking residual list is **not** proof of zero cost; never claim zero cost. | Recheck Cost Explorer/Budgets/provider consoles after lag window; follow manual actions for retained resources. |
| `kms list-keys` is account-wide | Policy command `aws kms list-keys --region {region} --output json` has no name/tag filter and is read-only. | It can report unrelated or AWS-managed keys; do not treat it as ownership proof or delete keys blindly. | Manually inspect aliases/keys/pending-deletion windows; only act on approved lab keys. |
| Three categories have no AWS discovery | `confluent-cloud`, `ci-caches`, `saas-trials` have zero commands and are always `MANUAL_REVIEW`. | AWS residual-check cannot prove these are absent or unbilled. | Inspect Confluent Cloud/CI/SaaS consoles and billing manually; delete in dependency order. |
| Local probe is synthetic only | Local mode runs a Python HTTP probe on `127.0.0.1`, not the nine Gradle services or databases/Kafka/Keycloak. | It does not prove business APIs, JWT/429/WAF, observability, persistence restore or production readiness. | Use references `44`–`51A` and approved Terraform/CDK labs for real stack behavior under separate approval. |
| `retain-demo-data` restore is manual | Down moves synthetic data to timestamped `retained-data/`; next `up` starts a fresh runtime directory. | No automatic database/object storage restore is implemented or proven. | Treat restore as explicit manual copy/import after approval; verify checksums/ownership outside this tool. |
| Windows wrappers not executed | `pwsh` is not installed here; `env.cmd`/`env.ps1` were inspected and the core is Python. | Do not claim Windows runtime verification. | Run on a Windows host with Python 3.10+ and `pwsh` before claiming Windows support verified. |
| Cloud-only reference `47` verification still pending | Azure/GCP/console verification and full runtime dependencies remain future work/blocked. | Do not infer deployed architecture health from local lifecycle success. | Continue strict order at reference `53`; keep cloud actions behind approval gates. |
| State is local runtime data | `lifecycle-state.json`, evidence and retained data live under `.lifecycle/` or `--state-root`; not a shared lock/audit service. | Concurrent runs or host loss can cause stale state; controller fails closed on corrupt/stale state. | Use one state root per environment; review and clean stale state with `down`; keep evidence archived. |
| Mock tests are not live proof | Mocked cloud tests patch preflight, Terraform and AWS calls to assert sequencing/evidence only. | They prove code logic, not AWS API/Terraform provider behavior, IAM permissions or account guard accuracy. | Real approved cloud validation must be recorded before any applied/cloud-verified claim. |

## Cloud-only procedure (documented only, NOT EXECUTED)

> **STOP:** everything in this section is **NOT EXECUTED** in this turn. No AWS credentials, account, `AWS_PROFILE`, AWS CLI v2 or Terraform cloud backend was used, and no cloud resource or cost was created. Run only after a human records approval for the target 12-digit non-root AWS account, region, budget/alarms, AWS CLI v2 profile, Terraform backend state key `env/aws-dev/terraform.tfstate`, and future teardown expiry date. Keep real secrets out of shell history/commits.

### Cloud preconditions and approval gate (human-owned)

| Gate | Required state before any cloud command | Fail-closed behavior if missing |
|---|---|---|
| Account approval | Approved non-root 12-digit account ID; root ARNs refused; live STS identity must match. | Guard/preflight failure, no mutations. |
| Region/budget/profile | Approved region (default policy `us-east-1`), budget/alarm expectations, approved `AWS_PROFILE`. | Failure before AWS call or preflight. |
| Expiry | Future `LIFECYCLE_EXPIRY` or `--expiry YYYY-MM-DD`. | Refused. |
| Backend config | `05_INFRASTRUCTURE/terraform/environments/aws-dev/backend.hcl` exists, matches required state key, no placeholder values. | Preflight failure. |
| Read/write badges | `ALLOW_CLOUD_READ=1` for reads; `ALLOW_CLOUD_LIFECYCLE=1` for `up`/`down` (plus read). | Exit `4` before AWS call. |
| Tools | AWS CLI v2 and Terraform present on `PATH`; Python >= 3.10. | Exit `5`/preflight failure; no mutation. |
| Reviewed plan | `up`/`down` print/review plan and require typed `--confirm aws-dev` (or interactive typed environment name). | Exit `6`; no apply. |
| Preservation | Never destroy source, IaC, policy, course evidence or remote state backend; bootstrap state backend is separate. | Controller targets only saved Terraform plan for this environment's state. |
| Residual/cost | Residual report lists owner/billing/manual action; billing lag can exceed policy `24` hours; never claim zero cost. | Review/act manually; no false clean bill. |

### Documented commands (do not run without approval)

```bash
cd 06_OPERATIONS/environment-lifecycle
# Export approved values only in the approved shell session, never commit them:
export ALLOW_CLOUD_READ=1
export LIFECYCLE_EXPECTED_ACCOUNT_ID='<APPROVED_12_DIGIT_ACCOUNT_ID>'
export LIFECYCLE_EXPIRY='<FUTURE_YYYY_MM_DD>'
export AWS_PROFILE='<APPROVED_AWS_CLI_V2_PROFILE>'
# Read-only cloud checks:
./bin/env check -e aws-dev --region <APPROVED_REGION>
./bin/env plan -e aws-dev --region <APPROVED_REGION>
./bin/env status -e aws-dev --region <APPROVED_REGION>
./bin/env logs -e aws-dev --region <APPROVED_REGION> --lines 50
./bin/env test -e aws-dev --suite contract
./bin/env residual-check -e aws-dev --region <APPROVED_REGION>
# Mutating cloud lifecycle only after explicit approval and reviewed plan:
export ALLOW_CLOUD_LIFECYCLE=1
./bin/env up -e aws-dev --confirm aws-dev --region <APPROVED_REGION>
# Later teardown after reviewing plan and typed confirmation:
./bin/env down -e aws-dev --confirm aws-dev --region <APPROVED_REGION>
./bin/env residual-check -e aws-dev --region <APPROVED_REGION>
```

> These commands are documented only and are **NOT EXECUTED** in this turn. Run them only after explicit recorded approval; never run an undocumented subcommand or commit real account IDs, profile names or secrets.

### Exact cloud command sequence (documented only; NOT EXECUTED)

| Step | Command (guarded cloud path) | Requires | Expected evidence when eventually approved/executed |
|---:|---|---|---|
| 1 | `./bin/env check -e aws-dev --region <APPROVED_REGION>` | `ALLOW_CLOUD_READ=1`, `LIFECYCLE_EXPECTED_ACCOUNT_ID`, `LIFECYCLE_EXPIRY`, `AWS_PROFILE`, `aws` v2 + `terraform`, valid `backend.hcl` | Tool versions, profile, account last4 match, expiry, read-only pass. |
| 2 | `./bin/env plan -e aws-dev --region <APPROVED_REGION>` | Above read guard/preflight | `terraform init` + read-only `terraform plan` preview; `plan-<stamp>.json` with output/SHA-256; no apply. |
| 3 | `./bin/env up -e aws-dev --confirm aws-dev --region <APPROVED_REGION>` | `ALLOW_CLOUD_READ=1`, `ALLOW_CLOUD_LIFECYCLE=1`, typed confirmation after reviewed saved plan | Reviewed `terraform show` summary, apply output/SHA-256, Terraform outputs, HTTP smoke results, `up-<stamp>.json`; saved plan removed. |
| 4 | `./bin/env status -e aws-dev --region <APPROVED_REGION>` | Read guard/preflight | Account/region/workspace/state key/tags, outputs, tagged inventory, ECS services health. |
| 5 | `./bin/env logs -e aws-dev --region <APPROVED_REGION> --lines 50` and `./bin/env test -e aws-dev --suite integration` | Read guard/preflight | CloudWatch log excerpts for eight allowlisted service groups and contract+guarded smoke results. |
| 6 | `./bin/env down -e aws-dev --confirm aws-dev --region <APPROVED_REGION>` | Both guards, typed confirmation after destroy plan preview | `terraform plan -destroy` reviewed, apply of that saved plan, delete plan file, destroy output/SHA-256, read-only residual report, `down-<stamp>.json`, `state_backend_preserved=true`. |
| 7 | `./bin/env residual-check -e aws-dev --region <APPROVED_REGION>` | Read guard/preflight | Fresh 18-category inventory/report with owner/billing/manual action, protected-source and state-backend rows, `residual-<stamp>.json`; billing lag caveat, no zero-cost claim. |

**Cloud warning:** even if step 6 applies the destroy plan successfully, exit `0` means only that the reviewed destroy plan applied. Residual snapshots, backups, S3 versions, ECR images, log groups, KMS pending deletion, Secrets Manager recovery windows, VPC Links/ENIs/EIPs, Confluent Cloud resources, CI caches and SaaS trials may remain billable. AWS billing/usage reports can lag (`24` hours in policy). No cloud evidence table exists yet because these steps are **NOT EXECUTED**.

## Turn record / chat transcript

### Learner request / task

```text
Continue strict numbered course order at reference 52: implement and validate the environment lifecycle controller for `local-demo` and disposable guarded `aws-dev` with `check`, `plan`, `up`, `status`, `logs`, `test`, `down`, `residual-check`, typed confirmation, refusal of production/shared/unknown environments, persistence and recreate, state/backend/evidence protection, residual reporting with billing-lag honesty, platform wrappers and complete reference documentation. Execute local validation only; implement cloud paths with fail-closed guards but do NOT execute any AWS/cloud commands (no AWS credentials, account or AWS CLI v2).
```

### Assistant final response (preserved)

- Created `06_OPERATIONS/environment-lifecycle/` with cross-platform Python core `lifecycle.py`, declarative `lifecycle_policy.json`, loopback synthetic HTTP probe `probe_server.py`, macOS/Linux + Windows CMD + PowerShell wrappers `bin/env`, `bin/env.cmd`, `bin/env.ps1`, `.gitignore`, 28-test `tests/test_lifecycle.py`, `scripts/scan_project.py`, `scripts/verify_reference_52.py`, `scripts/run-local-validation.sh`, `README.md`, and updated `06_OPERATIONS/README.md`.
- Implemented all eight commands and safety rules: explicit `-e/--environment`, refusal of `prod`/`production`/`shared`/`platform`/`default`/`unknown` and `prod`/`shared` fragments, persistence profiles `ephemeral-demo`/`retain-demo-data` with `production` refused, typed confirmations for local and cloud mutation, state-root/protected-path guards, owned-PID/token verification before process stop, evidence/state-backend/source preservation, recreate/up-again, and residual reports with owner/billing/manual action and billing-lag disclosure.
- Implemented guarded cloud `aws-dev` paths: read guard `ALLOW_CLOUD_READ=1`/`--cloud-read`, write guard `ALLOW_CLOUD_LIFECYCLE=1`, 12-digit account expectation via `LIFECYCLE_EXPECTED_ACCOUNT_ID` + live STS identity, future `LIFECYCLE_EXPIRY`, approved `AWS_PROFILE`, `backend.hcl` state-key check `env/aws-dev/terraform.tfstate`, reviewed saved Terraform plan for `up`/`down`, `0600` plan files removed after apply, output/SHA-256 evidence, read-only status/logs/residual discovery with 30 allowlisted commands, and 3 manual-review categories (`confluent-cloud`, `ci-caches`, `saas-trials`). **No cloud path was executed.**
- Executed locally: `python3 -m py_compile ...` and `bash -n ...` passed; `python3 scripts/scan_project.py .` scanned 11 text files clean; `python3 -m unittest discover -s tests -p 'test_*.py'` ran 28 tests OK; temp-state-root loopback lifecycle `check/plan/up/status/logs/test(contract+integration)/residual-check/down/status/residual-check/up-again/down-again` passed twice with new PIDs and owned probe cleanup; `retain-demo-data` verification preserved synthetic `retained-note.txt` under `retained-data/<timestamp>/` while removing current `runtime/`; `production` refusal exited 3; unguarded `aws-dev` plan exited 4 before any AWS call; `/opt/homebrew/bin/mmdc` rendered 10/10 diagrams; `verify_reference_52.py` passed 13/13 exact full-file sections, required headings/disclosures, policy invariants, no `.lifecycle`/`.tfplan` residue, map row 52 + rows 51/51A preserved + pointer 53 + table widths 0 errors.
- Honest limitations preserved: local mode is loopback synthetic only; `aws-dev` cloud lifecycle is **NOT EXECUTED** because no AWS credentials/account/CLI v2 were used; no Terraform cloud plan/apply/destroy, live smoke/logs/inventory or residual check ran; `kms list-keys` is intentionally unfiltered account-wide read-only and must be manually interpreted; `confluent-cloud`/`ci-caches`/`saas-trials` require manual review; billing lag (`24` hours) means no command ever claims zero cost; `pwsh`/Windows wrappers were inspected but not executed.
- Updated `SERVICE_REFERENCE_MAP.md`: row `52` marked locally created/validated with cloud NOT EXECUTED; update/maintenance logs, ordered queue, status/progress, validation evidence and pointer advanced to canonical next reference **`53`** (`53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md`). Prior references `01`–`51` and optional `51A` were preserved.
