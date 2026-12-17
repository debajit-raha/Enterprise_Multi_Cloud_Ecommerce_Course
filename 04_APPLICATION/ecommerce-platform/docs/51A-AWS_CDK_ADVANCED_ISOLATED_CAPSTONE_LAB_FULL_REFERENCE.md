# 51A — AWS CDK Advanced Isolated Capstone Lab Full Reference

> **Reference order:** Optional non-numbered extension after reference `51` (an explicitly isolated advanced lab; it is **not** part of the canonical numbered sequence and does **not** replace ADR-0010). Canonical next numbered reference remains **`52`**.
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md`
> **Service/scope:** Optional isolated six-stack AWS CDK v2 TypeScript advanced capstone lab under `05_INFRASTRUCTURE/aws-cdk-advanced/` (ADR-0011), covering broader CDK surface requested for the capstone resume: VPC/PrivateLink endpoints, ECR, DynamoDB, S3, SQS/DLQs, SNS fan-out/subscription DLQs, ECS Fargate/X-Ray/autoscaling, ALB/NLB/VPC Link/API Gateway, CloudWatch dashboard/alarms and budget.
> **Slice:** Six isolated stacks `EcomCdkAdv-aws-cdk-advanced-{Network,Ecr,Data,Compute,Edge,Observability}` with prefix `cdk-adv-aws-cdk-advanced`, environment allowlist `aws-cdk-advanced`, VPC `10.52.0.0/16`, required tags including `iac-owner=cdk` and `track=advanced-isolated`, **169 resources across 56 CloudFormation types**. It shares **no** VPC, subnet, security group, ECR repository, ALB/NLB, DynamoDB table, S3 bucket, SQS queue, SNS topic, IAM role or log group with Terraform or reference `51`.
> **Document status:** **LOCAL-SYNTH-ONLY PROJECT + TESTS + SNAPSHOT + VALIDATORS + DOC CREATED AND EXECUTED OFFLINE ON 2026-12-18.** All AWS cloud actions are documented only and **NOT EXECUTED**.
> **Applied in actual repository:** **LOCAL CDK PROJECT/SOURCE/CONFIG/SCRIPTS/SNAPSHOT/DOC YES (validated offline); AWS BOOTSTRAP/DIFF/DEPLOY/IMAGE PUSH/LIVE SMOKE/ALARM PROOF/DESTROY/RESIDUAL NOT EXECUTED / NOT VERIFIED. JAVA ADAPTERS FOR AUDIT-SERVICE AND INVOICE-SERVICE NOT IMPLEMENTED.**
> **Predecessor reference:** `51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md` (ADR-0010 minimal single-stack lab — left untouched)
> **Canonical successor in numbered queue:** `52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md` (reference `52`)
> **Architecture decision:** `02_ARCHITECTURE/adr/ADR-0011-advanced-isolated-cdk-capstone-lab.md` (accepted for local-only isolated lab; cloud deployment NOT approved)

## Clear classification

- **IMPLEMENTED AND EXECUTED LOCALLY IN THIS SLICE:**
  - Separate 20-file project under `05_INFRASTRUCTURE/aws-cdk-advanced/` with pinned versions from the offline npm cache: `aws-cdk-lib 2.279.0`, `aws-cdk 2.1150.0`, `typescript 7.0.2`; lockfile v3 `package-lock.json`; strict TypeScript `tsconfig.json`; `cdk.json` with `versionReporting: false` and `@aws-cdk/core:defaultCrossStackReferences: "strong"`.
  - Fail-closed config `stacks/advanced-config.ts`: only environment `aws-cdk-advanced`; prefix `cdk-adv-aws-cdk-advanced`; stack prefix `EcomCdkAdv-aws-cdk-advanced`; VPC CIDR `10.52.0.0/16`; validated image tag, HTTPS non-localhost OAuth issuer URI, teardown date, desired count `0–3` (default `1`), max capacity `1–10` (default `4`) and required tags (`env`, `owner`, `purpose`, `expiry`, `iac-owner=cdk`, `data-class=synthetic`, `cost-center`, `track=advanced-isolated`).
  - Six stacks in `app/main.ts` with **169 synthesized resources across 56 CloudFormation types**:
    - `NetworkStack` (39 resources): VPC `10.52.0.0/16`, 2 AZs, 4 subnets, 1 internet gateway, 1 NAT gateway, 1 EIP, 4 route tables/routes/associations, 6 VPC endpoints (DynamoDB and S3 gateway endpoints plus ECR API, ECR Docker, CloudWatch Logs and STS interface PrivateLink endpoints), VPC flow logs to a 7-day log group, narrow ALB and service security groups.
    - `EcrStack` (3 resources): three immutable, scan-on-push, lifecycle-bounded repositories (`products`, `audit`, `invoices`) with `emptyOnDelete` and destroy removal policy.
    - `DataStack` (33 resources): three DynamoDB tables (`products` on-demand + GSI1; `invoices` on-demand + GSI1/GSI2; `audit` provisioned 5/5 with 70%-target capacity autoscaling to 50), all composite-key, PITR, stream and AWS-managed encryption; one S3 invoice bucket with SSE-S3, complete public-access block, ACLs disabled, TLS-enforced bucket policy, versioning, lifecycle rules, CORS, prefix-filtered event notification to SQS and auto-delete teardown helper; three SQS main queues + three DLQs; two SNS topics with filtered SQS subscriptions, subscription DLQs, raw message delivery and AWS-managed SNS encryption.
    - `ComputeStack` (32 resources): one ECS cluster, three Fargate task definitions/services (`products`, `audit`, `invoices`), X-Ray daemon sidecars (`public.ecr.aws/xray/aws-xray-daemon:3.3.15`), scoped execution/task roles, three 7-day log groups, target-tracking CPU/memory autoscaling (min 1, max configurable, skipped when desired count is 0), circuit-breaker rollback, non-root uid `10001`, no public task IPs, and `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`.
    - `EdgeStack` (39 resources): public HTTP ALB with `/audit` and `/invoices` path rules, internal NLB with 3 listeners (8081/8082/8083), six IP target groups with `/health/ready` checks, API Gateway VPC Link, REST API with private integrations, request validator/models, API key, usage plan (1000/day, 25 rate, 50 burst), stage access logs and X-Ray tracing.
    - `ObservabilityStack` (23 resources): alarm SNS topic, CloudWatch dashboard with 6 widgets, 17 alarms routed to the alarm topic, X-Ray group + sampling rule, and a monthly USD 25 COST budget.
  - **11 Node test-runner tests** using `aws-cdk-lib/assertions`, including negative config tests, per-stack resource/security assertions, IAM wildcard allowlist, isolation/forbidden-service checks and deterministic multi-stack snapshot comparison; committed snapshot `test/__snapshots__/advanced-lab.template.snapshot.json` with all six template projections.
  - Offline Python template validator (`scripts/validate_template.py`), project secret/marker/suppression scanner (`scripts/scan_project.py`), reference doc validator (`scripts/verify_reference_51a.py`), and 7-step offline wrapper (`scripts/run-local-validation.sh`) that uses a temporary synth directory removed by a shell trap; `cdk.out/` and `cdk.context.json` are never created or committed.
  - This full reference with analogy, 10 numbered high-contrast Mermaid diagrams, component comparison, stack/resource tables, exact full-file sections for all **20** project files, local evidence, honest limitations, cloud-only **NOT EXECUTED** procedures and final turn record.
- **DOCUMENTED PROCEDURES — NOT EXECUTED AGAINST AWS (cloud-only, require separate explicit approval):**
  - `cdk bootstrap`, `cdk diff`, `cdk deploy` (two-phase desired count 0 then steady state), Docker image build/push to the three lab ECR repositories, live ALB/API Gateway smoke, API key creation/readback, usage-plan throttling and `429` observation, X-Ray/service-map checks, CloudWatch dashboard/alarm delivery proof, budget/billing checks, `cdk destroy --all --force`, independent residual inventory and cost report.
  - Local environment used **no AWS CLI v2, no AWS credentials/account and no `cdk bootstrap/diff/deploy/destroy`**; no AWS resource or cost was created. Terraform cloud actions in references `44`–`47` also remain unexecuted and are not claimed here.
- **BRUTAL HONESTY — WHAT THIS LAB DOES NOT PROVE:**
  - It is **not ADR-0010** and does not alter reference `51`. Reference `51` remains the validated minimal single-stack CDK lab; `51A` is a separate optional isolated advanced lab. Both are **local-synth-only** and neither has been cloud-deployed.
  - Synthesized task definitions/env vars describe **intended target wiring**, not working application code. Current Java `audit-service` uses **PostgreSQL**, **Kafka** and an S3 archive bucket, not DynamoDB/SQS/SNS. Current Java `invoice-service` uses **PostgreSQL**, **Kafka** and S3 (`INVOICE_STORAGE_BUCKET`), not DynamoDB/SQS/SNS. Adapters and tests would be required before any live deployment; deploying as-is would not make those services use the synthesized DynamoDB tables or SQS/SNS queues. `products` maps to `catalog-service`, which supports DynamoDB (`CATALOG_TABLE_NAME` etc.) and is the closest match.
  - This is **not an enterprise production architecture**: the public ALB is HTTP-only (no TLS/ACM/WAF), the API key is a lab placeholder generated by API Gateway (not real auth/authorization), no Keycloak/BFF/IdP is deployed, no RDS/Aurora/MSK/Confluent exists, and the CloudWatch budget is an alerting object, not a hard spending cap.
  - No shared Terraform or reference-`51` resources are ever imported or referenced. Only internal imports rooted at `EcomCdkAdv-aws-cdk-advanced-` are allowed. `cdk destroy --all` is not proof of zero **residual**; versioned S3 objects, ECR images, DynamoDB PITR/backups, log groups, budget objects, ENIs/EIPs, IAM roles and the API Gateway VPC Link need independent checks after reference `52` lifecycle discipline is applied.
  - IAM wildcard-resource statements are limited to the documented unavoidable exceptions (`ecr:GetAuthorizationToken`, X-Ray daemon actions `xray:PutTraceSegments`, `xray:PutTelemetryRecords`, `xray:GetSamplingRules`, `xray:GetSamplingTargets`, AWS-managed `AmazonAPIGatewayPushToCloudWatchLogs`, and `AWSLambdaBasicExecutionRole` for the two CDK S3 custom-resource handler roles). No `Action: "*"` and no wildcard action suffix exists.
- **Removed files:** None.

## Start here — real-life analogy, why it matters and numbered visual map (reference 51A)

**Story in plain words (the separate advanced teaching campus next door):** The main restaurant (Terraform `aws-dev` platform) still owns the shared building, water main, pantry, dining room and delivery fleet. Reference `51` already built a small **separate fenced teaching kitchen** (ADR-0010) with one stove, one pantry shelf and one order notebook. Reference `51A` does **not** remodel that kitchen and does **not** build inside the main restaurant. Instead, it draws and statically checks the blueprint for a **separate advanced teaching campus** on its own plot (`10.52.0.0/16`): six labelled buildings — a roads/utilities building (`NetworkStack` with PrivateLink service entrances), a pantry building (`EcrStack` with three locked shelves), a records-and-mail building (`DataStack` with DynamoDB notebooks, a versioned invoice vault, SQS mail trays/DLQs and SNS announcement boards), a kitchen building (`ComputeStack` with one cluster, three Fargate stoves and an X-Ray smoke detector on every stove), a reception building (`EdgeStack` with an HTTP front desk, a private inner reception NLB and a VPC Link/API Gateway doorway with a door pass and usage plan), and a control room (`ObservabilityStack` with a dashboard wall, 17 bells, an X-Ray tracer and a USD 25 monthly reminder). Every building carries the label `cdk-adv-aws-cdk-advanced` and the tag `iac-owner=cdk`; nothing is borrowed from the main restaurant or from reference `51`'s tiny kitchen.

The blueprint has been **checked on paper only** (`npm run validate:local`: strict build, 11 tests, deterministic snapshot, temp-dir synth, template/scanner/doc validators). The campus has **not** been built in AWS. More importantly, the two Java chefs assigned to the audit and invoice stoves are still trained only on the main restaurant's PostgreSQL/Kafka/S3 equipment (`audit-service`, `invoice-service`); handing them DynamoDB/SQS/SNS order slips requires retraining (application adapters). The products stove matches the existing `catalog-service` chef, who already knows DynamoDB. And the reception desk deliberately uses a practice HTTP door and a lab door pass; testing the 429 rate-limit sign by actually banging on the door is **NOT EXECUTED** until a human approves the account, region, synthetic-data budget and teardown date. Before unlocking anything, read the blueprint, review `cdk diff`, deploy in phases (empty pantry first, then stock images), and after class walk the entire plot with an independent **residual** checklist because tearing down the buildings does not automatically sweep every archived object, image and log.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Separate fenced campus next door | Six isolated stacks, VPC `10.52.0.0/16`, prefix `cdk-adv-aws-cdk-advanced`, tag `iac-owner=cdk` | Preserves reference `51`/ADR-0010 exactly; prevents ownership confusion with Terraform `10.20.0.0/16` and `tf-` resources. | Shared-resource destroy, state conflict, false claim that ADR-0010 always included this surface. |
| Roads, utilities and private service entrances | Two-AZ VPC, public/private subnets, 1 NAT, DynamoDB/S3 gateway endpoints, 4 interface PrivateLink endpoints, flow logs, narrow SGs | Keeps ECR pulls, logs and STS traffic inside the VPC and models least-privilege paths. | Over-broad network access, surprise NAT/endpoint cost, leaky security groups. |
| Three locked pantry shelves | Three immutable, scan-on-push, lifecycle-bounded ECR repos with `emptyOnDelete` | Teaches supply-chain controls and bounded image retention for products/audit/invoices. | Mutable tags, unbounded image cost, ECR residue blocking teardown. |
| Order notebooks and a versioned invoice vault | Three DynamoDB tables with GSIs/PITR/streams/capacity autoscaling; S3 SSE-S3/block/TLS/versioning/lifecycle/CORS/event notification | Shows both on-demand and provisioned autoscaling data patterns plus secure object lifecycle/events. | Data loss on teardown, public object exposure, orphan versions, missing encryption. |
| Mail trays and announcement boards | Three SQS queues + DLQs; two SNS topics with filtered SQS subscriptions and subscription DLQs | Teaches decoupled fan-out, filtering, retry/DLQ handling and raw delivery. | Lost events, poison messages, unbounded retries, noisy unfiltered fan-out. |
| Three stoves with smoke detectors | One ECS cluster, three Fargate services, X-Ray sidecars, scoped roles, CPU/memory autoscaling, circuit-breaker rollback | Models container operations and observability wiring with safe deployment rollback. | Broken rollbacks, over-privileged tasks, uninstrumented services, runaway tasks. |
| Front desk plus private reception | Public HTTP ALB, internal NLB, VPC Link, API Gateway private integration, request models/validator, API key/usage plan/access logs | Shows public and private ingress paths, schema validation and rate/quota controls. | Exposed private targets, invalid request bodies, untracked access, no API-key/usage-plan teaching. |
| Control room wall and reminder note | Dashboard, 17 alarms to SNS, X-Ray group/sampling rule, USD 25 monthly COST budget | Makes operational signals and cost guardrails visible as IaC. | Silent failures, no trace grouping, unbounded spend with no alert object. |
| Chefs needing retraining | `audit-service`/`invoice-service` use PostgreSQL/Kafka/S3; `catalog-service` supports DynamoDB | Keeps honest gap between synthesized wiring and actual Java code; prevents false deployment claims. | Deploying tasks that cannot speak to the configured tables/queues; resume/skill inflation. |
| Paper blueprint, not a built campus | Local synth/tests/validators only; cloud actions NOT EXECUTED | Records actual evidence honestly and preserves a separate cloud approval gate. | Claiming deployment/smoke/teardown/cost proof that never happened. |
| Sweep the plot after class | `cdk destroy` plus independent residual inventory under reference `52` | Prevents ongoing cost from versioned objects, images, logs, backups, budget objects and network interfaces. | Surprise bill and stale cloud resources. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Read `02_ARCHITECTURE/adr/ADR-0010-terraform-and-cdk-ownership.md`, `02_ARCHITECTURE/adr/ADR-0011-advanced-isolated-cdk-capstone-lab.md`, reference `51` doc and this document. Confirm only `aws-cdk-advanced` / `EcomCdkAdv-aws-cdk-advanced-*` is in scope. | Establishes the optional extension boundary, canonical pointer `52`, and no-sharing rule. | `51` and ADR-0010 unchanged; only 6 allowed stacks; no Terraform or `51` imports. |
| 2 | `cd 05_INFRASTRUCTURE/aws-cdk-advanced && npm ci --offline --ignore-scripts --no-audit --no-fund`. | Installs exact cache-locked packages without network or lifecycle scripts. | `added 27 packages`; `package-lock.json` unchanged. |
| 3 | `npm run build`. | Compiles strict TypeScript (`app/`, `stacks/`) with `noEmitOnError`. | Exit 0; `dist/app/main.js` and `dist/stacks/*.js` exist. |
| 4 | `node --test test/*.test.js` (or `npm test`). | Runs 11 assertion/snapshot tests including negative config, network, data, ECR, compute, edge, observability, IAM scope, isolation and snapshot. | `tests 11`, `pass 11`, `fail 0`; committed snapshot matches. |
| 5 | Synthesize offline to a temp dir with `AWS_*` unset and explicit empty `CDK_DEFAULT_ACCOUNT`/`CDK_DEFAULT_REGION` (wrapper does this). | Proves environment-agnostic no-AWS synth and no `cdk.out/` residue. | Six `EcomCdkAdv-aws-cdk-advanced-*.template.json` files; 169 resources total; no `AWS::CDK::Metadata`. |
| 6 | `python3 scripts/validate_template.py <temp-synth-dir>`. | Independently validates six stacks, names/tags, network/PrivateLink, encryption, ECR, ECS/X-Ray/scaling, ALB/NLB/VPC Link/API Gateway, alarms/dashboard/X-Ray/budget and IAM allowlist. | Prints `TEMPLATE VALIDATION PASSED ... 6 isolated stacks, 169 resources across 56 types ...`. |
| 7 | `python3 scripts/scan_project.py .`. | Scans for hardcoded secrets, markers and suppressions. | Prints `PROJECT SCAN PASSED: scanned 19 text files ...`. |
| 8 | `python3 scripts/verify_reference_51a.py`. | Proves all 20 full-file sections match project files exactly, 10 numbered Mermaid diagrams, disclosures, turn record and map row `51A` with pointer `52`. | Prints `REFERENCE 51A VALIDATION PASSED: 20/20 exact full-file sections, 10 numbered Mermaid diagrams ...`. |
| 9 | `npm run validate:local`. | One reproducible offline evidence command for reviewers. | Exit 0; final line `LOCAL VALIDATION PASSED ...`; trap removes temp synth dir; no AWS call. |
| 10 | Render the 10 Mermaid blocks with `/opt/homebrew/bin/mmdc` locally. | Proves diagrams are valid renderable Mermaid, not broken sketches. | 10/10 diagram outputs created without parse errors. |
| 11 | Inspect `stacks/observability-stack.ts`, `stacks/compute-stack.ts`, `test/advanced-lab.test.js` and the snapshot; compare with `audit-service`, `invoice-service` and `catalog-service` application config. | Understands exact resource thresholds and the real application-wiring gap. | 17 alarms; `catalog-service` supports DynamoDB; audit/invoice still PostgreSQL/Kafka/S3 and need adapters. |
| 12 | **Cloud-only (NOT EXECUTED):** obtain recorded approval for AWS account, region, synthetic budget, expiry and teardown date; export `CDK_DEFAULT_ACCOUNT`, `CDK_DEFAULT_REGION`, `AWS_PROFILE`, `CDK_ADV_ENV=aws-cdk-advanced`, image tag, OAuth issuer, expiry. Run `cdk synth`, `cdk bootstrap`, then set `CDK_ADV_DESIRED_COUNT=0` and run `cdk diff --all` / `cdk deploy --all`. | Creates only approved CDK toolkit/stack scaffolding before images exist and lets a human review the diff. | Reviewed diff shows only six isolated stacks, expected 169 resources/tags, no Terraform references; first deploy has desired count 0. |
| 13 | **Cloud-only (NOT EXECUTED):** build/push three images to ECR with immutable tags (or first implement/re-scope Java adapters), unset desired count, re-run diff/deploy; smoke ALB/API Gateway/API key, observe `429` on throttling/quota, verify X-Ray, dashboard, alarms, budget; then `cdk destroy --all --force` and run independent residual checks. | Full cloud proof would require application compatibility, live evidence and explicit teardown/residual ownership under reference `52`. | Only after real outputs exist may cloud-applied claims be recorded; otherwise leave NOT EXECUTED. |
| 14 | Preserve this doc's final turn record and map row `51A`; keep canonical next numbered move `52`. | Prevents loss of evidence, pointer drift or false claims about `51A` being canonical. | `verify_reference_51a.py` pass; map row `51A` present; pointer `52`. |

### Verification and validation checklist (actually executed for reference 51A)

```bash
cd 05_INFRASTRUCTURE/aws-cdk-advanced
npm run validate:local
```

**Honest status:** offline install, strict build, 11 tests, deterministic snapshot, temp-dir no-AWS six-stack synth, template validator, project scanner, doc validator, Mermaid renders (10/10) and map table-width check were executed locally. **NO AWS credentials/account/CLI v2, NO `cdk bootstrap/diff/deploy/destroy`, NO image push, NO live HTTP/API-key/JWT/`429` smoke, NO alarm delivery or residual check against AWS occurred. No cloud resource or cost was created.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 51A.1 — Six-stack isolated advanced architecture and ownership
```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    A1["1. Local-only synth and tests<br/>no AWS credentials, no deploy"]:::warn
    A2["2. CDK app main.ts + advanced-config.ts<br/>env allowlist aws-cdk-advanced"]:::security
    A3["3. NetworkStack 39 resources<br/>VPC 10.52.0.0/16, 2 AZs, NAT, 6 endpoints, flow logs, SGs"]:::step
    A4["4. EcrStack 3 resources<br/>products, audit, invoices immutable scanned repos"]:::step
    A5["5. DataStack 33 resources<br/>DynamoDB x3, S3 vault, SQS x6, SNS x2"]:::data
    A6["6. ComputeStack 32 resources<br/>ECS cluster + 3 Fargate services + X-Ray + scaling"]:::step
    A7["7. EdgeStack 39 resources<br/>ALB + internal NLB + VPC Link + API Gateway"]:::security
    A8["8. ObservabilityStack 23 resources<br/>dashboard, 17 alarms, X-Ray group, USD 25 budget"]:::verify
    A9["9. Total 169 resources across 56 types<br/>never shares Terraform or reference 51 resources"]:::warn
    A1 --> A2
    A2 --> A3
    A2 --> A4
    A2 --> A5
    A4 --> A6
    A5 --> A6
    A3 --> A6
    A6 --> A7
    A6 --> A8
    A7 --> A8
    A2 --> A9
```
### Diagram 51A.2 — Optional extension boundary: Terraform, reference 51 and reference 51A

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    B1["1. Terraform shared platform<br/>ADR-0010 owner of shared resources"]:::step
    B2["2. Reference 51 minimal single-stack CDK lab<br/>ADR-0010 validated, left untouched"]:::verify
    B3["3. Reference 51A optional advanced isolated lab<br/>ADR-0011, separate project and doc"]:::data
    B4["4. Canonical numbered next pointer<br/>reference 52 environment lifecycle"]:::security
    B5["5. Forbidden: sharing VPC, ECR, ALB, NLB, DynamoDB, S3, SQS, SNS, IAM or logs"]:::warn
    B6["6. Cloud deploy of 51 or 51A<br/>NOT EXECUTED without approval"]:::warn
    B1 -.->|"no shared state"| B2
    B1 -.->|"no shared state"| B3
    B2 -.->|"no shared resources"| B3
    B3 --> B5
    B3 --> B6
    B4 --> B3
```
### Diagram 51A.3 — Offline local validation pipeline (executed, no AWS calls)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    C1["1. Pinned package.json and package-lock.json<br/>aws-cdk-lib 2.279.0, aws-cdk 2.1150.0, TS 7.0.2"]:::step
    C2["2. npm ci --offline --ignore-scripts<br/>27 packages from cache"]:::security
    C3["3. npm run build<br/>strict TypeScript to dist/"]:::step
    C4["4. node --test<br/>11 assertion and snapshot tests"]:::verify
    C5["5. Temp-dir cdk synth with AWS env unset<br/>6 stacks, 169 resources, no cdk.out"]:::data
    C6["6. validate_template.py<br/>6 templates and guardrails"]:::verify
    C7["7. scan_project.py<br/>19 files, no secrets/markers/suppressions"]:::security
    C8["8. verify_reference_51a.py<br/>20 exact files, 10 diagrams, map 51A, pointer 52"]:::verify
    C9["9. mmdc renders 10/10 diagrams<br/>cloud actions still NOT EXECUTED"]:::warn
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8 --> C9
```
### Diagram 51A.4 — Network, gateway endpoints and PrivateLink interface endpoints

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    N1["1. VPC 10.52.0.0/16, 2 AZs, DNS enabled<br/>4 subnets /24 public + private"]:::step
    N2["2. Public subnets: internet-facing ALB only<br/>Fargate tasks have no public IP"]:::security
    N3["3. Private subnets: Fargate services<br/>NAT gateway for remaining HTTPS egress"]:::step
    N4["4. Gateway endpoints: DynamoDB and S3"]:::data
    N5["5. Interface PrivateLink endpoints: ECR API, ECR Docker, CloudWatch Logs, STS"]:::security
    N6["6. VPC flow logs ALL to 7-day CloudWatch log group"]:::verify
    N7["7. ALB SG ingress TCP 80 from 0.0.0.0/0<br/>ALB SG egress only TCP 8080 to service SG"]:::security
    N8["8. Service SG ingress TCP 8080 from ALB SG and VPC CIDR<br/>egress 443 and DNS 53 only"]:::security
    N1 --> N2
    N1 --> N3
    N3 --> N4
    N3 --> N5
    N1 --> N6
    N2 --> N7
    N7 --> N8
    N8 --> N3
```
### Diagram 51A.5 — Data and messaging: DynamoDB, S3 events, SQS/DLQs and SNS fan-out

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    D1["1. DynamoDB products<br/>on-demand, PK/SK, GSI1, PITR, stream, SSE"]:::data
    D2["2. DynamoDB invoices<br/>on-demand, PK/SK, GSI1/GSI2, PITR, stream, SSE"]:::data
    D3["3. DynamoDB audit<br/>provisioned 5/5, autoscale 70 percent to 50, PITR, stream"]:::data
    D4["4. S3 invoice vault<br/>SSE-S3, block all public, TLS policy, versioning, lifecycle, CORS"]:::security
    D5["5. S3 event notification prefix invoices/<br/>to invoice events SQS queue"]:::step
    D6["6. Three SQS main queues + three DLQs<br/>SQS-managed SSE, long poll 20s, redrive after 3"]:::data
    D7["7. Two SNS topics with filtered SQS subscriptions<br/>filter policy, raw delivery, subscription DLQs"]:::step
    D8["8. CDK S3 custom resources<br/>auto-delete helper and bucket notifications handler"]:::verify
    D9["9. Kafka disabled in task env<br/>event relay scheduling false"]:::warn
    D4 --> D5 --> D6
    D1 --> D7
    D2 --> D7
    D3 --> D6
    D7 --> D6
    D4 --> D8
    D6 --> D9
```
### Diagram 51A.6 — Compute, X-Ray sidecars, autoscaling and circuit breaker

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    M1["1. One ECS cluster cdk-adv-aws-cdk-advanced-cluster"]:::step
    M2["2. Three Fargate task definitions and services<br/>products, audit, invoices: 512 CPU, 1024 MiB"]:::step
    M3["3. App container uid 10001, port 8080<br/>execution role pulls immutable ECR image and logs"]:::security
    M4["4. X-Ray daemon sidecar 3.3.15<br/>AWS_XRAY_DAEMON_ADDRESS 127.0.0.1:2000"]:::verify
    M5["5. Task roles scoped to DynamoDB/SQS/SNS and X-Ray<br/>no wildcard actions"]:::security
    M6["6. Target-tracking CPU 60 percent and memory 70 percent<br/>min 1, max 4 default; skipped when desired 0"]:::data
    M7["7. Deployment circuit breaker with rollback<br/>min healthy 0 percent, max 100 percent"]:::verify
    M8["8. No public task IP; private subnets<br/>three 7-day service log groups"]:::security
    M9["9. Intended wiring only: audit and invoice need Java adapters"]:::warn
    M1 --> M2
    M2 --> M3
    M2 --> M4
    M2 --> M5
    M2 --> M6
    M2 --> M7
    M2 --> M8
    M3 --> M9
```
### Diagram 51A.7 — Edge paths: public ALB and API Gateway VPC Link to internal NLB

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    E1["1. Internet client<br/>synthetic smoke only"]:::step
    E2["2. Public HTTP ALB port 80<br/>no TLS or WAF in lab"]:::security
    E3["3. ALB path rules /audit and /invoices<br/>health check /health/ready"]:::verify
    E4["4. API Gateway REST API<br/>API key, usage plan 1000/day, 25 rate, 50 burst"]:::security
    E5["5. Request models and body validator<br/>POST methods validated; GET and POST require API key"]:::verify
    E6["6. VPC Link private integrations<br/>HTTP_PROXY to internal NLB"]:::data
    E7["7. Internal NLB listeners 8081, 8082, 8083<br/>six IP target groups"]:::step
    E8["8. ECS services on port 8080<br/>products, audit, invoices"]:::step
    E9["9. Throttle or quota breach returns 429<br/>NOT EXECUTED against AWS"]:::warn
    E1 --> E2 --> E3 --> E7
    E1 --> E4 --> E5 --> E6 --> E7
    E7 --> E8
    E4 -.-> E9
```
### Diagram 51A.8 — Observability: dashboard, 17 alarms, X-Ray and budget

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    O1["1. Dashboard cdk-adv-aws-cdk-advanced-operations<br/>6 widgets"]:::step
    O2["2. ALB 5xx alarm and API Gateway 5xx alarm<br/>2 alarms"]:::verify
    O3["3. ECS CPU 80 percent and memory 85 percent<br/>3 services x 2 = 6 alarms"]:::verify
    O4["4. DynamoDB throttled requests per table<br/>products, invoices, audit = 3 alarms"]:::data
    O5["5. SQS oldest message age 300 seconds<br/>3 main queues = 3 alarms"]:::data
    O6["6. DLQ not empty threshold 1<br/>3 DLQs = 3 alarms"]:::data
    O7["7. 17 alarms route to alarm SNS topic<br/>AWS-managed encryption and SSL enforcement"]:::security
    O8["8. X-Ray group prefix-svc and sampling rule 0.05<br/>Insights enabled"]:::verify
    O9["9. Monthly COST budget USD 25<br/>alert object, not hard cap; NOT EXECUTED"]:::warn
    O1 --> O2
    O1 --> O3
    O1 --> O4
    O1 --> O5
    O1 --> O6
    O2 --> O7
    O3 --> O7
    O4 --> O7
    O5 --> O7
    O6 --> O7
    O8 --> O1
    O9 --> O1
```
### Diagram 51A.9 — IAM roles, scoped policies and wildcard-resource allowlist

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    I1["1. Three ECS execution roles<br/>ECR pull plus log write only"]:::step
    I2["2. Three ECS task roles<br/>DynamoDB, SQS, SNS and X-Ray grants scoped to lab ARNs"]:::data
    I3["3. Two CDK S3 custom-resource Lambda roles<br/>AWSLambdaBasicExecutionRole managed policy"]:::security
    I4["4. API Gateway CloudWatch account role<br/>AmazonAPIGatewayPushToCloudWatchLogs managed policy"]:::security
    I5["5. Wildcard resource exception<br/>ecr:GetAuthorizationToken only"]:::warn
    I6["6. X-Ray daemon wildcard resources<br/>PutTraceSegments, PutTelemetryRecords, GetSamplingRules, GetSamplingTargets"]:::warn
    I7["7. Forbidden: Action star and wildcard action suffixes<br/>validated in tests and template validator"]:::verify
    I1 --> I5
    I2 --> I6
    I3 --> I7
    I4 --> I7
```
### Diagram 51A.10 — Synthesized target wiring versus actual Java service capabilities

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    J1["1. Synthesized products task<br/>DynamoDB products table, SNS topics, X-Ray"]:::step
    J2["2. Actual catalog-service<br/>supports DynamoDB CATALOG_TABLE_NAME and GSIs"]:::data
    J3["3. Synthesized audit task<br/>DynamoDB audit table, SQS product queues, SNS/DLQ wiring"]:::step
    J4["4. Actual audit-service<br/>PostgreSQL datasource, Kafka, S3 archive bucket"]:::warn
    J5["5. Synthesized invoices task<br/>DynamoDB invoices table, SQS invoice queue/DLQ, S3 vault"]:::step
    J6["6. Actual invoice-service<br/>PostgreSQL datasource, Kafka, S3 INVOICE_STORAGE_BUCKET"]:::warn
    J7["7. Required before cloud deploy<br/>adapters and tests or explicit task re-scope"]:::security
    J8["8. Local synth only<br/>no live deployment or 429 smoke NOT EXECUTED"]:::warn
    J1 --> J2
    J3 --> J4
    J5 --> J6
    J4 --> J7
    J6 --> J7
    J2 --> J8
    J7 --> J8
```

## Component-by-component comparison

### Reference 51 (ADR-0010) versus reference 51A (ADR-0011) versus Terraform platform

| Capability surface | Terraform shared platform (references 45/46/49/50) | Reference 51 minimal CDK lab (ADR-0010, unchanged) | Reference 51A optional advanced CDK lab (ADR-0011) | Honest status and boundary |
|---|---|---|---|---|
| IaC stack model | Modular Terraform, S3 backend | One CDK stack `EcomCdkLab-aws-cdk-lab` | Six CDK stacks `EcomCdkAdv-aws-cdk-advanced-*` | 51 and 51A local-synth-only; Terraform cloud runs pending. |
| Environment/name boundary | `aws-dev`, `tf-` names, VPC `10.20.0.0/16` | `aws-cdk-lab`, VPC `10.42.0.0/16`, `iac-owner=cdk` | `aws-cdk-advanced`, VPC `10.52.0.0/16`, `iac-owner=cdk`, `track=advanced-isolated` | Strict isolation; no imports or shared resources. |
| Network | Shared platform VPC design | VPC, 2 AZs, public/private subnets, 1 NAT, 2 gateway endpoints, 2 SGs | VPC, 2 AZs, 1 NAT, 2 gateway endpoints + 4 interface PrivateLink endpoints, flow logs, narrow SGs | 51A exposes PrivateLink teaching but no cloud proof. |
| Container registry | Shared platform ECR design | One immutable scanned repo, lifecycle-bounded | Three immutable scanned lifecycle-bounded repos (`products`, `audit`, `invoices`), `emptyOnDelete` | No images built/pushed. |
| Compute | Shared platform ECS design | One Fargate catalogue service + ALB, no autoscaling/X-Ray | One ECS cluster + three Fargate services, X-Ray sidecars, CPU/memory autoscaling, circuit-breaker rollback | Advanced target wiring only; Java gaps documented. |
| Primary data | Shared platform data design | One DynamoDB catalogue table with GSI1/PITR/stream | Three DynamoDB tables with composite keys, 1–2 GSIs, PITR, streams, on-demand + provisioned autoscaling | Actual audit/invoice Java services are PostgreSQL/Kafka, not DynamoDB. |
| Object storage | Shared platform S3 design | None in the minimal lab | One S3 invoice bucket with SSE-S3, block-all-public, TLS policy, versioning, lifecycle, CORS, event notification, auto-delete helper | CDK custom-resource Lambdas appear in Data stack by design. |
| Messaging | Shared platform Kafka/SQS/SNS design | None; outbox delivery disabled via real switch | 3 SQS main queues + 3 DLQs; 2 SNS topics with filtered SQS subscriptions and subscription DLQs | Current Java audit/invoice use Kafka; adapters needed for SQS/SNS. |
| Ingress/edge | Shared platform ingress design | Public HTTP ALB only | Public HTTP ALB + internal NLB + six target groups + VPC Link + API Gateway models/validator/API key/usage plan/access logs/tracing | No TLS/WAF/real auth; `429` not smoke-tested. |
| Observability/cost | Shared platform observability design | 7-day log group, ERROR metric filter, one alarm | Dashboard, 17 alarms routed to SNS, X-Ray group/sampling, USD 25 monthly COST budget | Alarms/budget/sampling are synthesized only; budget not hard cap. |
| Cloud execution | Pending approval | NOT EXECUTED | NOT EXECUTED | No AWS credentials/account/CLI v2 used. |

### Six-stack resource inventory (derived from committed six-stack snapshot)

| Stack (FQN `EcomCdkAdv-aws-cdk-advanced-<name>`) | Resources | Key resource types (counts) | Purpose and notable guardrails |
|---|---:|---|---|
| `Network` | 39 | VPC 1, Subnet 4, IGW 1, NAT 1, EIP 1, RouteTable 4, Route 4, Association 4, VPCEndpoint 6, FlowLog 1, LogGroup 1, SG 6, SGIngress 1, SGEgress 1, VPCGatewayAttachment 1, IAM Role 1, IAM Policy 1 | Isolated multi-AZ VPC, 2 gateway + 4 interface endpoints, flow logs, narrow SG paths, log-delivery IAM role/policy. |
| `Ecr` | 3 | ECR Repository 3 | `products`, `audit`, `invoices`: immutable tags, scan-on-push, 2 lifecycle rules each, `emptyOnDelete`, destroy policy. |
| `Data` | 33 | DynamoDB Table 3, S3 Bucket 1, BucketPolicy 1, SQS Queue 6, QueuePolicy 5, SNS Topic 2, Subscription 2, TopicPolicy 2, ScalableTarget 2, ScalingPolicy 2, IAM Role 2, IAM Policy 1, Lambda 2, `Custom::S3AutoDeleteObjects` 1, `Custom::S3BucketNotifications` 1 | Data/messaging surface + encryption/public-block/TLS/versioning/lifecycle and teardown-safe auto-delete/event custom resources. |
| `Compute` | 32 | ECS Cluster 1, ClusterCapacityProviderAssociations 1, TaskDefinition 3, Service 3, ScalableTarget 3, ScalingPolicy 6, IAM Role 6, IAM Policy 6, LogGroup 3 | One cluster, three Fargate services, app + X-Ray sidecar, execution/task roles, 3 log groups, CPU/memory autoscaling. |
| `Edge` | 39 | RestApi 1, Resource 3, Method 9, Deployment 1, Stage 1, RequestValidator 1, Model 2, UsagePlan 1, UsagePlanKey 1, ApiKey 1, VpcLink 1, LoadBalancer 2, Listener 4, ListenerRule 2, TargetGroup 6, Account 1, Role 1, LogGroup 1 | Public ALB + internal NLB + VPC Link/API Gateway private integrations + validation/key/usage plan/access logs/tracing. |
| `Observability` | 23 | CloudWatch Dashboard 1, Alarm 17, Budget 1, SNS Topic 1, TopicPolicy 1, X-Ray Group 1, SamplingRule 1 | Dashboard, 17 alarm routing paths, X-Ray group/sampling and USD 25 monthly COST budget. |
| **Total** | **169** | **56 CloudFormation types** | All six stacks tagged and isolated; no `AWS::CDK::Metadata`; no forbidden RDS/KMS/MSK/CloudFront/Secrets Manager etc. |

### Alarm inventory (17 alarms, all route to alarm SNS topic)

| Alarm group | Count | Metric/threshold | Evaluation/notes |
|---|---:|---|---|
| ALB 5xx | 1 | ALB `HTTPCode_ELB_5XX_Count` sum >= 5 in 5 min | 2 periods, missing data not breaching |
| API Gateway 5xx | 1 | REST API `5XXError` sum >= 5 in 5 min | 2 periods, missing data not breaching |
| ECS CPU | 3 | CPU utilization >= 80% for one service each | 3 services, 2 periods |
| ECS memory | 3 | Memory utilization >= 85% for one service each | 3 services, 2 periods |
| DynamoDB throttles | 3 | Sum of throttled `GetItem` + `PutItem` + `Query` + `Scan` >= 1 per table in 5 min | 3 tables, MathExpression |
| SQS oldest message age | 3 | Approx. age of oldest message >= 300 seconds | 3 main queues |
| DLQ not empty | 3 | Approx. visible messages >= 1 | 3 DLQs (`invoice`, `product-events`, `product-failure`) |
| **Total** | **17** | Alarm names prefixed `EcomCdkAdv-aws-cdk-advanced-Observability-` | Alarm actions reference alarm SNS topic via `Ref` |

### Key implementation details worth inspecting in the source files

- **`app/main.ts`:** explicit `env` is passed only when both `CDK_DEFAULT_ACCOUNT` and `CDK_DEFAULT_REGION` are non-empty; otherwise stack env is `undefined` so local synth stays environment-agnostic. Internal cross-stack references are wired directly from construct objects (`network.vpc`, `ecr.repositories`, `data.*`, `compute.services`, `edge.*`).
- **`stacks/advanced-config.ts`:** `resolveAdvancedConfig` fails closed on environment, image tag, HTTPS non-localhost OAuth issuer, expiry date format, desired count bounds `0–3`, max capacity bounds `1–10` and `maxCapacity >= desiredCount`. Prefix and stack prefix are derived from the single allowlisted env name. Tags include teardown/expiry and ownership metadata.
- **`stacks/network-stack.ts`:** VPC `10.52.0.0/16`, max 2 AZs, 1 NAT, public/private subnets with cidr mask 24, DNS hostnames/support enabled, public subnets do not auto-assign public IPs. Gateway endpoints for DynamoDB/S3; interface PrivateLink endpoints for ECR API, ECR Docker, CloudWatch Logs and STS with private DNS. Flow logs `ALL` to 7-day log group with `DESTROY`. SG rules are explicit and `allowAllOutbound: false` on both SGs; service SG ingress allows 8080 from ALB SG and VPC CIDR; egress only 443 and DNS 53.
- **`stacks/ecr-stack.ts`:** each repository has immutable tag mutability, scan-on-push, removal policy destroy, `emptyOnDelete: true`, and two lifecycle rules (temporary/untagged cleanup plus bounded image count) — no shared repo names.
- **`stacks/data-stack.ts`:** DynamoDB `products`/`invoices` on-demand, `audit` provisioned 5/5 with 70% utilization autoscaling max 50; all PITR, streams and AWS-managed SSE, composite `PK`/`SK`, removal policy destroy. S3 bucket SSE-S3, `BLOCK_ALL`, `enforceSSL`, versioned, `autoDeleteObjects` (teardown helper), CORS, lifecycle rules and S3 event notification filtered to `invoices/`. SQS main queues visibility 60s, retention 4 days, long poll 20s, redrive max receive count 3 to 14-day DLQs; SQS-managed encryption. SNS topics use AWS-managed `alias/aws/sns` encryption and enforce SSL; subscriptions use eventType string filters, raw delivery and DLQs. The two Lambda functions + two custom resources and IAM roles/policies are CDK S3 bucket notification/auto-delete machinery, not application code.
- **`stacks/compute-stack.ts`:** one cluster; three task definitions with app image from ECR immutable tag, uid `10001`, port 8080, X-Ray daemon sidecar 3.3.15, tracing name, sidecar log routing, app env including blank secret placeholders and `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`. Services run in private subnets with no public IP, circuit breaker rollback, 0/100 deployment percentages, desired count configurable; autoscaling only added when `desiredCount > 0`, min 1 max configured, CPU 60% and memory 70% target tracking. Roles are scoped grants: products gets products table + topic publish + X-Ray; audit gets audit table + product queues/DLQs + X-Ray; invoices gets invoices table + invoice queue/DLQ + X-Ray; execution roles pull image and write logs.
- **`stacks/edge-stack.ts`:** public HTTP ALB, internal NLB with 3 listeners, 6 IP target groups health-checking `/health/ready` on 8080, two ALB path rules (`/audit`, `/invoices`), VPC Link to NLB, REST API with `cloudWatchRole: true`, stage access logs (1-week log group), metrics and X-Ray tracing; request validator + Product/Invoice models; 6 real methods + 3 OPTIONS for CORS (9 total), all non-OPTIONS require API key; POSTs use models + validator; API key, usage plan 1000/day, 25 rate, 50 burst; API Gateway private integration is `HTTP_PROXY` with `VPC_LINK` and timeout 29s to NLB DNS/port.
- **`stacks/observability-stack.ts`:** dashboard 6 widgets; 17 alarms with `alarmName` based on stack name + construct id; all attach SNS action; X-Ray group name `${config.prefix}-svc` (fits 32-char limit) with service filter for all 3 tracing names, insights enabled, notifications disabled; sampling rule default priority 100 fixed 0.05 reservoir 1; budget COST monthly USD 25.
- **`test/advanced-lab.test.js`:** 11 tests named for config, overrides, network, data, ECR, compute, edge, observability, IAM scope, isolation and snapshot; uses `Template.fromStack(...).toJSON()` and a deterministic comparison with committed projection.
- **IAM allowlist details:** validator/tests allow wildcard resource only for `ecr:GetAuthorizationToken`, X-Ray daemon 4 actions, and AWS-managed policies on API Gateway CloudWatch role and the two CDK S3 custom-resource Lambda roles. Scoped wildcard ARN suffixes such as bucket `/*` and table `/index/*` are allowed; no `Action:"*"` and no action string wildcard suffix.

## Complete file contents

Every tracked file of the optional advanced project is reproduced below in the same order as `scripts/verify_reference_51a.py` (`EXPECTED_FILES`). The snapshot is intentionally embedded exactly; the doc validator compares the fenced block contents byte-for-byte (minus the final newline) with the workspace files.

### File 1 — `05_INFRASTRUCTURE/aws-cdk-advanced/.gitignore` — NEW (file 1 of 20 for optional reference 51A)

Purpose: Ignore local install, build, synth residue and OS files; keeps `cdk.out/`, `cdk.context.json`, `node_modules/` and `dist/` out of commits.

````text
node_modules/
dist/
cdk.out/
cdk.context.json
*.tsbuildinfo
.DS_Store
````

### File 2 — `05_INFRASTRUCTURE/aws-cdk-advanced/package.json` — NEW (file 2 of 20 for optional reference 51A)

Purpose: Pinned project manifest: `aws-cdk-lib 2.279.0`, `aws-cdk 2.1150.0`, `typescript 7.0.2`; local build/test/snapshot/validate scripts.

````json
{
  "name": "enterprise-ecommerce-cdk-advanced-lab",
  "private": true,
  "version": "1.0.0",
  "description": "Isolated advanced AWS CDK v2 capstone lab for reference 51A (multi-stack, local synth only)",
  "scripts": {
    "build": "tsc --project tsconfig.json",
    "synth": "npm run build && cdk synth --no-notices",
    "test": "npm run build && node --test test/*.test.js",
    "snapshot:update": "npm run build && UPDATE_SNAPSHOT=1 node --test test/*.test.js",
    "validate:local": "bash scripts/run-local-validation.sh"
  },
  "dependencies": {
    "aws-cdk-lib": "2.279.0"
  },
  "devDependencies": {
    "aws-cdk": "2.1150.0",
    "typescript": "7.0.2"
  }
}
````

### File 3 — `05_INFRASTRUCTURE/aws-cdk-advanced/package-lock.json` — NEW (file 3 of 20 for optional reference 51A)

Purpose: Lockfile v3 for the offline npm cache install (root package `enterprise-ecommerce-cdk-advanced-lab`).

````json
{
  "name": "enterprise-ecommerce-cdk-advanced-lab",
  "version": "1.0.0",
  "lockfileVersion": 3,
  "requires": true,
  "packages": {
    "": {
      "name": "enterprise-ecommerce-cdk-advanced-lab",
      "version": "1.0.0",
      "dependencies": {
        "aws-cdk-lib": "2.279.0"
      },
      "devDependencies": {
        "aws-cdk": "2.1150.0",
        "typescript": "7.0.2"
      }
    },
    "node_modules/@aws-cdk/asset-awscli-v1": {
      "version": "2.2.298",
      "resolved": "https://registry.npmjs.org/@aws-cdk/asset-awscli-v1/-/asset-awscli-v1-2.2.298.tgz",
      "integrity": "sha512-RdZtjdGvEU2LXxjtXWKpWgaacFELzUzr/dLv+a7CdlfVqEtieDPDJi29XhxRlNkLk0pKt3N23dBFLE1ELZkbLA==",
      "license": "Apache-2.0"
    },
    "node_modules/@aws-cdk/asset-node-proxy-agent-v6": {
      "version": "2.1.3",
      "resolved": "https://registry.npmjs.org/@aws-cdk/asset-node-proxy-agent-v6/-/asset-node-proxy-agent-v6-2.1.3.tgz",
      "integrity": "sha512-98We1QWfin9vtuuQtNFhIIAEWb8CreyYTAP0Vn8HqSBoNiFJM9nZgifJeQawT9Wq0NX1HCNFlxCyTccIrK1PSA==",
      "license": "Apache-2.0"
    },
    "node_modules/@aws-cdk/cloud-assembly-schema": {
      "version": "55.7.0",
      "resolved": "https://registry.npmjs.org/@aws-cdk/cloud-assembly-schema/-/cloud-assembly-schema-55.7.0.tgz",
      "integrity": "sha512-sgGkFDggs9mKQgUrpnMgCDq/suZ6mVpT1925rpemR1M8wempVtVtbT6WeEWsS15jZoxKY9a9xqSQbyG+BdT5aA==",
      "bundleDependencies": [
        "jsonschema",
        "semver"
      ],
      "license": "Apache-2.0",
      "dependencies": {
        "jsonschema": "^1.5.0",
        "semver": "^7.8.6"
      },
      "engines": {
        "node": ">= 18.0.0"
      }
    },
    "node_modules/@aws-cdk/cloud-assembly-schema/node_modules/jsonschema": {
      "version": "1.5.0",
      "inBundle": true,
      "license": "MIT",
      "engines": {
        "node": "*"
      }
    },
    "node_modules/@aws-cdk/cloud-assembly-schema/node_modules/semver": {
      "version": "7.8.6",
      "inBundle": true,
      "license": "ISC",
      "bin": {
        "semver": "bin/semver.js"
      },
      "engines": {
        "node": ">=10"
      }
    },
    "node_modules/@typescript/typescript-aix-ppc64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-aix-ppc64/-/typescript-aix-ppc64-7.0.2.tgz",
      "integrity": "sha512-MTKKkWB7p/0E9xi1d1tHtZ5PiLkGEMIq88pK2CubZjOsLtYTLqhgIgi6zepFa+9GHZ6h05NMCkQxGKiPXMxXtQ==",
      "cpu": [
        "ppc64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "aix"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-darwin-arm64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-darwin-arm64/-/typescript-darwin-arm64-7.0.2.tgz",
      "integrity": "sha512-gowzar9MwS/aRWp6f3a4KUqzRjAZjOsmGNCM6LcTgXum+dBfgsBVMN+AgvOCCbguXyick6LJhpBszxMebJ8syA==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "darwin"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-darwin-x64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-darwin-x64/-/typescript-darwin-x64-7.0.2.tgz",
      "integrity": "sha512-SZ9xZInqApNlNGc9s0W1VSsktYSOe9cFqNOIqmN1Gs8SmkjKZYFt017G4VwPxASInODuAdbTW7sXiFUf893RgA==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "darwin"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-freebsd-arm64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-freebsd-arm64/-/typescript-freebsd-arm64-7.0.2.tgz",
      "integrity": "sha512-W5NH4y/J0plIIS5b2xvTEkU7JFxyqdMAOgf+Ilhl0vHQXKO5dZoxd+C/jEtq56c4F3wk71RB4BMRQ2XdI+bwYQ==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "freebsd"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-freebsd-x64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-freebsd-x64/-/typescript-freebsd-x64-7.0.2.tgz",
      "integrity": "sha512-UMGDx5sTpzNw3WiPebH7l90IWfJggEd+egHt/q6p7/Cm3zqoV7VxkGXt+3DxPIw8CcmvAB0j3sVVfbhX+M4Tpw==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "freebsd"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-linux-arm": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-linux-arm/-/typescript-linux-arm-7.0.2.tgz",
      "integrity": "sha512-gffT3xPz9sR7j/YJExkyPntrI0P2EP9XbOyWzth2/Gs0RstK+90RBcO0ncXoXy/beYll1SXw846Nf2zdnEz0QQ==",
      "cpu": [
        "arm"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-linux-arm64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-linux-arm64/-/typescript-linux-arm64-7.0.2.tgz",
      "integrity": "sha512-Qh4eU4/y3yDjnfjjyPYihMj5/ODIlmt+Bzu17OI+fiSRDW57QmU5SiN63exPRNJPKUzcc1INa1NXdrJ+MqHjUQ==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-linux-loong64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-linux-loong64/-/typescript-linux-loong64-7.0.2.tgz",
      "integrity": "sha512-uEHck9i8hoAzXPiYRib1O7miOnz23SxIeVl6F4LXox+qov1K35jHcEW6VHKvZI+pyvl7fZEP4MCU5LYvIq1GuQ==",
      "cpu": [
        "loong64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-linux-mips64el": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-linux-mips64el/-/typescript-linux-mips64el-7.0.2.tgz",
      "integrity": "sha512-R4KvAMnE43W5Qeqb0Ly56O3mWMWIAgsMyz36DCaycd5nbg/9kzm0liw3JocfRqyJY0KPmzFjbswozXyW0DnIYA==",
      "cpu": [
        "mips64el"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-linux-ppc64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-linux-ppc64/-/typescript-linux-ppc64-7.0.2.tgz",
      "integrity": "sha512-DORx5b3sd/4S7eayxm4FQv+A7CrkUIGRaHiwI8oiHTAI1fAPWhF4J0vAlkC8biAlHSVVwxMQ3tjZ2/DVbnQiiA==",
      "cpu": [
        "ppc64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-linux-riscv64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-linux-riscv64/-/typescript-linux-riscv64-7.0.2.tgz",
      "integrity": "sha512-wf0jqEDOjrPRnKwYRyyJDRo11KMbvMFrU+q4zqKyChODBzvlkbhNQfKvLxQCcwTpdDaXSHZTVuh0JoCrKCUMHQ==",
      "cpu": [
        "riscv64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-linux-s390x": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-linux-s390x/-/typescript-linux-s390x-7.0.2.tgz",
      "integrity": "sha512-IkwJc3L7yhytWd/ewjyxNDfOmswCm9GWMJT/ue/dU4aZNbwZeYAetq42VyLmsmSjvoX7z74X6ZaYCtzAr0EuGw==",
      "cpu": [
        "s390x"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-linux-x64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-linux-x64/-/typescript-linux-x64-7.0.2.tgz",
      "integrity": "sha512-EYdf2cNg7rgCWJnxCdJ+F3V39O8ihb37eHAu1LK8oAFizgTQbPOK7zHHXbPt8rX24COqODXeI3sIf0fCXG7H/A==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-netbsd-arm64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-netbsd-arm64/-/typescript-netbsd-arm64-7.0.2.tgz",
      "integrity": "sha512-+polYF4MF04aPpO5FTkHran9yUQDSXqy5GiSDKpsll5jy3l3+g9QLhpf39T+ePtefhXLOGrLl0QIjkQP6VnelA==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "netbsd"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-netbsd-x64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-netbsd-x64/-/typescript-netbsd-x64-7.0.2.tgz",
      "integrity": "sha512-8YIT0EHM/3dq10ZOVF/A7pc/YSMtbcecct4rWtexrnSCHOPcpC2KTLXfTCR6vDpnSiY12heNb1GiN/wu+T/FyA==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "netbsd"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-openbsd-arm64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-openbsd-arm64/-/typescript-openbsd-arm64-7.0.2.tgz",
      "integrity": "sha512-APT8+ClYnuYm1u9+kgGXoMj2VzWzcymwh2gNSQVySHfkRDGOTVkoWLjCmOQSaO+PoqQ57B0flRp9SA+7GnnkzQ==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "openbsd"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-openbsd-x64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-openbsd-x64/-/typescript-openbsd-x64-7.0.2.tgz",
      "integrity": "sha512-yX7s+Q0Dln0Dt9tEzZsAjXXR/+ytBM7AlglaqyeMPxQszJ1JhlJdZ6jLA+IzldHtflX81em7lDao1xXu+aRRkg==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "openbsd"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-sunos-x64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-sunos-x64/-/typescript-sunos-x64-7.0.2.tgz",
      "integrity": "sha512-dLJDGaLZ1D4HPQn62u1n8mBDkJREwMsAkCdkwd4Ieqw+x3TUyTsqY0YiBCtE6H6OzzgGk3iuZ3vFWRS+E8/d1g==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "sunos"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-win32-arm64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-win32-arm64/-/typescript-win32-arm64-7.0.2.tgz",
      "integrity": "sha512-Gyl1Vy6OsWesLzmq+EP0Fb7b4Nid5232AvcA2SFcdYreldpNtYFFofPjnt62y9hQy7VTaZp65ICJjuAQRaVcIQ==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "win32"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/@typescript/typescript-win32-x64": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/@typescript/typescript-win32-x64/-/typescript-win32-x64-7.0.2.tgz",
      "integrity": "sha512-0BQ3HkAHHlKLSp1qRvf3SUhGpGsDuhB/jgFw75guyqbxJqEaS0Cw/VFO8i2nHglJUzQCRtMMR/IBAKE3ETMC4g==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "Apache-2.0",
      "optional": true,
      "os": [
        "win32"
      ],
      "engines": {
        "node": ">=16.20.0"
      }
    },
    "node_modules/aws-cdk": {
      "version": "2.1150.0",
      "resolved": "https://registry.npmjs.org/aws-cdk/-/aws-cdk-2.1150.0.tgz",
      "integrity": "sha512-As5zs8aeIaBmrX3vFroo1C+oKVAPL0fAmupF9A1uc3oBiRPArQbkdTEEnc6ojcpHx0f7J4U/xKO9nqgV1+l6fQ==",
      "dev": true,
      "license": "Apache-2.0",
      "bin": {
        "cdk": "bin/cdk"
      },
      "engines": {
        "node": ">= 22.0.0"
      }
    },
    "node_modules/aws-cdk-lib": {
      "version": "2.279.0",
      "resolved": "https://registry.npmjs.org/aws-cdk-lib/-/aws-cdk-lib-2.279.0.tgz",
      "integrity": "sha512-beYzen9rzw7GAtLypYJAC3jEGlH9jLtI0bx/dHt2EP74nZhvd3dJGSsUGSfxYRPzMo1ZngxMQKQEd/7/opUDNg==",
      "bundleDependencies": [
        "@aws/cloudformation-validate",
        "@balena/dockerignore",
        "@aws-cdk/cloud-assembly-api",
        "case",
        "fs-extra",
        "ignore",
        "jsonschema",
        "minimatch",
        "punycode",
        "semver",
        "yaml",
        "mime-types"
      ],
      "license": "Apache-2.0",
      "dependencies": {
        "@aws-cdk/asset-awscli-v1": "2.2.298",
        "@aws-cdk/asset-node-proxy-agent-v6": "^2.1.3",
        "@aws-cdk/cloud-assembly-api": "^2.5.0",
        "@aws-cdk/cloud-assembly-schema": "^55.7.0",
        "@aws/cloudformation-validate": "~1.17.1",
        "@balena/dockerignore": "^1.0.2",
        "case": "1.6.3",
        "fs-extra": "^11.4.1",
        "ignore": "^5.3.2",
        "jsonschema": "^1.5.0",
        "mime-types": "^2.1.35",
        "minimatch": "^11.0.12",
        "punycode": "^2.3.1",
        "semver": "^7.8.6",
        "yaml": "1.10.3"
      },
      "engines": {
        "node": ">= 20.0.0"
      },
      "peerDependencies": {
        "constructs": "^10.5.0"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/@aws-cdk/cloud-assembly-api": {
      "version": "2.5.0",
      "inBundle": true,
      "license": "Apache-2.0",
      "dependencies": {
        "json-source-map": "^0.6.1",
        "jsonschema": "^1.5.0",
        "semver": "^7.8.5"
      },
      "engines": {
        "node": ">= 18.0.0"
      },
      "peerDependencies": {
        "@aws-cdk/cloud-assembly-schema": ">=55.0.0"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/@aws/cloudformation-validate": {
      "version": "1.17.1",
      "inBundle": true,
      "license": "Apache-2.0",
      "engines": {
        "node": ">=20.0.0"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/@balena/dockerignore": {
      "version": "1.0.2",
      "inBundle": true,
      "license": "Apache-2.0"
    },
    "node_modules/aws-cdk-lib/node_modules/@isaacs/nonrecursive-glob-match": {
      "version": "1.1.0",
      "inBundle": true,
      "license": "BlueOak-1.0.0"
    },
    "node_modules/aws-cdk-lib/node_modules/balanced-match": {
      "version": "4.0.4",
      "inBundle": true,
      "license": "MIT",
      "engines": {
        "node": "18 || 20 || >=22"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/brace-expansion": {
      "version": "5.1.4",
      "inBundle": true,
      "license": "MIT",
      "dependencies": {
        "balanced-match": "^4.0.2"
      },
      "engines": {
        "node": "20 || >=22"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/case": {
      "version": "1.6.3",
      "inBundle": true,
      "license": "(MIT OR GPL-3.0-or-later)",
      "engines": {
        "node": ">= 0.8.0"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/fs-extra": {
      "version": "11.4.1",
      "inBundle": true,
      "license": "MIT",
      "dependencies": {
        "graceful-fs": "^4.2.0",
        "jsonfile": "^6.0.1",
        "universalify": "^2.0.0"
      },
      "engines": {
        "node": ">=14.14"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/graceful-fs": {
      "version": "4.2.12",
      "inBundle": true,
      "license": "BlueOak-1.0.0"
    },
    "node_modules/aws-cdk-lib/node_modules/ignore": {
      "version": "5.3.2",
      "inBundle": true,
      "license": "MIT",
      "engines": {
        "node": ">= 4"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/json-source-map": {
      "version": "0.6.1",
      "inBundle": true,
      "license": "MIT"
    },
    "node_modules/aws-cdk-lib/node_modules/jsonfile": {
      "version": "6.2.1",
      "inBundle": true,
      "license": "MIT",
      "dependencies": {
        "universalify": "^2.0.0"
      },
      "optionalDependencies": {
        "graceful-fs": "^4.1.6"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/jsonschema": {
      "version": "1.5.0",
      "inBundle": true,
      "license": "MIT",
      "engines": {
        "node": "*"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/mime-db": {
      "version": "1.52.0",
      "inBundle": true,
      "license": "MIT",
      "engines": {
        "node": ">= 0.6"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/mime-types": {
      "version": "2.1.35",
      "inBundle": true,
      "license": "MIT",
      "dependencies": {
        "mime-db": "1.52.0"
      },
      "engines": {
        "node": ">= 0.6"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/minimatch": {
      "version": "11.0.12",
      "inBundle": true,
      "license": "BlueOak-1.0.0",
      "dependencies": {
        "@isaacs/nonrecursive-glob-match": "^1.1.0",
        "brace-expansion": "^5.0.12"
      },
      "engines": {
        "node": "20 || >=22"
      },
      "funding": {
        "url": "https://github.com/sponsors/isaacs"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/punycode": {
      "version": "2.3.1",
      "inBundle": true,
      "license": "MIT",
      "engines": {
        "node": ">=6"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/semver": {
      "version": "7.8.6",
      "inBundle": true,
      "license": "ISC",
      "bin": {
        "semver": "bin/semver.js"
      },
      "engines": {
        "node": ">=10"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/universalify": {
      "version": "2.0.1",
      "inBundle": true,
      "license": "MIT",
      "engines": {
        "node": ">= 10.0.0"
      }
    },
    "node_modules/aws-cdk-lib/node_modules/yaml": {
      "version": "1.10.3",
      "inBundle": true,
      "license": "ISC",
      "engines": {
        "node": ">= 6"
      }
    },
    "node_modules/constructs": {
      "version": "10.8.1",
      "resolved": "https://registry.npmjs.org/constructs/-/constructs-10.8.1.tgz",
      "integrity": "sha512-98yGXYyhePqPYh3cYu8nzBERmAhC0DONe3UD03okK0nehZ7hYP4wgZuf02a04+uOWxnTJ5Rpp5m0GRNpwyLGGA==",
      "license": "Apache-2.0",
      "peer": true
    },
    "node_modules/typescript": {
      "version": "7.0.2",
      "resolved": "https://registry.npmjs.org/typescript/-/typescript-7.0.2.tgz",
      "integrity": "sha512-8FYau96o3NKOhbjKi/qNvG/W5jhzxkbdm5sj9AbZ/5T5sWqn3hJgLfGx27sRKZWTvyzCP8dLRBTf5tBTSRVUNA==",
      "dev": true,
      "license": "Apache-2.0",
      "bin": {
        "tsc": "bin/tsc"
      },
      "engines": {
        "node": ">=16.20.0"
      },
      "optionalDependencies": {
        "@typescript/typescript-aix-ppc64": "7.0.2",
        "@typescript/typescript-darwin-arm64": "7.0.2",
        "@typescript/typescript-darwin-x64": "7.0.2",
        "@typescript/typescript-freebsd-arm64": "7.0.2",
        "@typescript/typescript-freebsd-x64": "7.0.2",
        "@typescript/typescript-linux-arm": "7.0.2",
        "@typescript/typescript-linux-arm64": "7.0.2",
        "@typescript/typescript-linux-loong64": "7.0.2",
        "@typescript/typescript-linux-mips64el": "7.0.2",
        "@typescript/typescript-linux-ppc64": "7.0.2",
        "@typescript/typescript-linux-riscv64": "7.0.2",
        "@typescript/typescript-linux-s390x": "7.0.2",
        "@typescript/typescript-linux-x64": "7.0.2",
        "@typescript/typescript-netbsd-arm64": "7.0.2",
        "@typescript/typescript-netbsd-x64": "7.0.2",
        "@typescript/typescript-openbsd-arm64": "7.0.2",
        "@typescript/typescript-openbsd-x64": "7.0.2",
        "@typescript/typescript-sunos-x64": "7.0.2",
        "@typescript/typescript-win32-arm64": "7.0.2",
        "@typescript/typescript-win32-x64": "7.0.2"
      }
    }
  }
}
````

### File 4 — `05_INFRASTRUCTURE/aws-cdk-advanced/tsconfig.json` — NEW (file 4 of 20 for optional reference 51A)

Purpose: Strict TypeScript compilation of `app/**/*.ts` and `stacks/**/*.ts` to `dist/` with `noEmitOnError`.

````json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "commonjs",
    "strict": true,
    "outDir": "dist",
    "rootDir": ".",
    "skipLibCheck": true,
    "esModuleInterop": true,
    "noEmitOnError": true
  },
  "include": ["app/**/*.ts", "stacks/**/*.ts"]
}
````

### File 5 — `05_INFRASTRUCTURE/aws-cdk-advanced/cdk.json` — NEW (file 5 of 20 for optional reference 51A)

Purpose: CDK app entrypoint (`node dist/app/main.js`), `versionReporting: false`, strong cross-stack references feature flag.

````json
{
  "app": "node dist/app/main.js",
  "versionReporting": false,
  "context": {
    "@aws-cdk/core:defaultCrossStackReferences": "strong"
  }
}
````

### File 6 — `05_INFRASTRUCTURE/aws-cdk-advanced/README.md` — NEW (file 6 of 20 for optional reference 51A)

Purpose: Project overview, six-stack table, layout, local-only quick start, IAM wildcard exceptions and documented cloud-only NOT EXECUTED procedure.

````markdown
# AWS CDK Advanced Isolated Lab (reference 51A)

This is an **optional, isolated, local-synth-only advanced CDK v2 lab** layered
next to the reference 51 ADR-0010 minimal single-stack lab. It is **not**
ADR-0010, it is **not** an enterprise production architecture, and it **never**
shares a VPC, subnet, security group, ECR repository, ALB/NLB, DynamoDB table,
IAM role, S3 bucket, SQS queue, SNS topic or log group with Terraform or with
reference 51. See
[`ADR-0011`](../../02_ARCHITECTURE/adr/ADR-0011-advanced-isolated-cdk-capstone-lab.md)
and the full reference
[`51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md`](../../04_APPLICATION/ecommerce-platform/docs/51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md).

**Brutal honesty:** this project has only been validated with local static
synth/tests/validators. Nothing has been deployed to AWS or executed against an
AWS account. The current Java `audit-service` and `invoice-service` actually
use PostgreSQL/Kafka/S3 in their application configuration; pointing the
synthesized task definitions at DynamoDB/SQS/SNS describes intended wiring only
and would require application adapters. `products` maps to the existing
`catalog-service`, which does support DynamoDB. See the reference doc for the
full component-to-code gap table.

## Six isolated stacks

| Stack | Owns |
|---|---|
| `EcomCdkAdv-aws-cdk-advanced-Network` | VPC `10.52.0.0/16`, 2 AZs, public/private subnets, 1 NAT, DynamoDB/S3 gateway endpoints, ECR API/Docker, CloudWatch Logs and STS interface endpoints, VPC flow logs, ALB and service security groups |
| `EcomCdkAdv-aws-cdk-advanced-Ecr` | Three immutable scan-on-push lifecycle-bounded repositories (`products`, `audit`, `invoices`) |
| `EcomCdkAdv-aws-cdk-advanced-Data` | Three DynamoDB tables, invoice S3 bucket with SSE-S3/public-access block/TLS/versioning/lifecycle/CORS/event notification, three SQS queues + three DLQs, two SNS topics with filtered subscriptions and subscription DLQs |
| `EcomCdkAdv-aws-cdk-advanced-Compute` | One ECS cluster, three Fargate task definitions/services with X-Ray daemon sidecars, scoped execution/task roles, service log groups, target-tracking CPU/memory autoscaling, circuit-breaker rollback |
| `EcomCdkAdv-aws-cdk-advanced-Edge` | Public HTTP ALB, internal NLB, six target groups, VPC Link, API Gateway REST API with private integrations, request validator/models, API key/usage plan, access logs, X-Ray tracing |
| `EcomCdkAdv-aws-cdk-advanced-Observability` | Alarm SNS topic, CloudWatch dashboard, 17 alarms, X-Ray group/sampling rule, monthly USD 25 cost budget |

All stacks carry tags `env=aws-cdk-advanced`, `owner=course-platform`,
`purpose=ecommerce-platform-aws-cdk-advanced-lab`, `expiry=2026-12-31`,
`iac-owner=cdk`, `data-class=synthetic`, `cost-center=ecom-course`,
`track=advanced-isolated`.

## Layout

- `app/main.ts`: composes `Network -> Ecr/Data -> Compute -> Edge -> Observability`;
  environment-agnostic unless both `CDK_DEFAULT_ACCOUNT` and
  `CDK_DEFAULT_REGION` are explicitly non-empty.
- `stacks/advanced-config.ts`: allowlisted environment `aws-cdk-advanced`,
  prefix `cdk-adv-aws-cdk-advanced`, stack prefix
  `EcomCdkAdv-aws-cdk-advanced`, fail-closed validation and required tags.
- `stacks/*.ts`: one file per stack.
- `test/advanced-lab.test.js`: 11 Node test-runner tests using
  `aws-cdk-lib/assertions`, including negative config tests, per-stack resource
  and security assertions, IAM wildcard allowlist, isolation checks and a
  deterministic multi-stack snapshot.
- `test/__snapshots__/advanced-lab.template.snapshot.json`: committed
  deterministic projection of all six synthesized templates.
- `scripts/run-local-validation.sh`: 7-step offline validation wrapper; temp
  synth directory is removed by a shell trap, so `cdk.out/` is never created.
- `scripts/validate_template.py`: validates all six synthesized templates
  (ownership, names/tags, network/PrivateLink, data/messaging/encryption, ECR,
  ECS/X-Ray/autoscaling, ALB/NLB/VPC Link/API Gateway, observability/budget,
  IAM scope, references, teardown-safe settings).
- `scripts/scan_project.py`: local secret, marker and suppression scan.
- `scripts/verify_reference_51a.py`: offline check that reference 51A embeds
  every tracked project file exactly, keeps 10 numbered Mermaid diagrams,
  discloses the honest limits and keeps the service map pointer at reference 52.

## Local-only quick start

Prerequisites: Node.js 24.x, npm, Python 3. Dependencies pinned in
`package.json` / `package-lock.json`: `aws-cdk-lib 2.279.0`,
`aws-cdk 2.1150.0`, `typescript 7.0.2`.

```bash
cd 05_INFRASTRUCTURE/aws-cdk-advanced
npm ci --offline --ignore-scripts --no-audit --no-fund
npm run validate:local
```

Individual local commands:

```bash
npm run build
npm test
./node_modules/.bin/cdk synth --no-notices --output /tmp/ecom-cdk-advanced-synth
python3 scripts/validate_template.py /tmp/ecom-cdk-advanced-synth
python3 scripts/scan_project.py .
```

Do not commit `node_modules/`, `dist/`, `cdk.out/` or `cdk.context.json`.

## IAM wildcard exceptions

The validator permits only these wildcard-resource statements:

- `ecr:GetAuthorizationToken` on `*` (unavoidable AWS ECR authentication call).
- X-Ray daemon actions on `*`: `xray:PutTraceSegments`,
  `xray:PutTelemetryRecords`, `xray:GetSamplingRules`,
  `xray:GetSamplingTargets` (these APIs do not support resource-level ARNs).
- The AWS-managed `AmazonAPIGatewayPushToCloudWatchLogs` policy on the API
  Gateway CloudWatch account role and `AWSLambdaBasicExecutionRole` on the two
  CDK S3 custom-resource handler roles.

No `Action: "*"` exists and no action string contains a wildcard suffix.
Scoped wildcard resources are limited to bucket/index ARN suffixes such as
`/*` and `/index/*`.

## Cloud-only procedure (documented only, NOT EXECUTED)

Nothing in this section has been run. Never run it without a separate explicit
approval covering an AWS account, region, synthetic data-only budget and
teardown date, and never deploy while the Java services still lack adapters
for the DynamoDB/SQS/SNS wiring.

```bash
export CDK_DEFAULT_ACCOUNT=<approved-account-id>
export CDK_DEFAULT_REGION=<approved-region>
export AWS_PROFILE=<approved-profile>
export CDK_ADV_ENV=aws-cdk-advanced
export CDK_ADV_IMAGE_TAG=latest
export CDK_ADV_OAUTH_ISSUER_URI=https://<approved-issuer>/realms/ecommerce
export CDK_ADV_EXPIRY=YYYY-MM-DD

./node_modules/.bin/cdk synth --no-notices
./node_modules/.bin/cdk bootstrap aws://$CDK_DEFAULT_ACCOUNT/$CDK_DEFAULT_REGION
export CDK_ADV_DESIRED_COUNT=0
./node_modules/.bin/cdk diff --all
./node_modules/.bin/cdk deploy --all --require-approval never
# Build and push three images to the ECR repository URIs using immutable tags.
unset CDK_ADV_DESIRED_COUNT
./node_modules/.bin/cdk diff --all
./node_modules/.bin/cdk deploy --all --require-approval never
```

Cloud smoke, alarm verification, teardown, and independent residual checks are
documented in the reference doc and ADR-0011. They are **NOT EXECUTED**.
`cdk destroy --all --force` is not proof of zero residual ECR images, S3 object
versions, DynamoDB PITR/backups, log groups, ENIs/EIPs, budget objects or cost;
teardown requires an independent residual inventory after reference 52's
lifecycle discipline is applied.
````

### File 7 — `05_INFRASTRUCTURE/aws-cdk-advanced/app/main.ts` — NEW (file 7 of 20 for optional reference 51A)

Purpose: CDK app composition of the six isolated stacks; explicit env only when both account and region are present; internal cross-stack wiring.

````ts
import * as cdk from 'aws-cdk-lib';
import { ComputeStack } from '../stacks/compute-stack';
import { DataStack } from '../stacks/data-stack';
import { EcrStack } from '../stacks/ecr-stack';
import { EdgeStack } from '../stacks/edge-stack';
import { NetworkStack } from '../stacks/network-stack';
import { ObservabilityStack } from '../stacks/observability-stack';
import { loadAdvancedConfig } from '../stacks/advanced-config';

declare const process: { env: Record<string, string | undefined> };

const app = new cdk.App();
const config = loadAdvancedConfig();

const account = (process.env.CDK_DEFAULT_ACCOUNT ?? '').trim();
const region = (process.env.CDK_DEFAULT_REGION ?? '').trim();
// Keep local synth environment-agnostic. Only pass an explicit environment when both
// account and region are present (the CDK CLI may inject a region alone).
const env = account && region ? { account, region } : undefined;

const network = new NetworkStack(app, `${config.stackPrefix}-Network`, { env, config });
const ecr = new EcrStack(app, `${config.stackPrefix}-Ecr`, { env, config });
const data = new DataStack(app, `${config.stackPrefix}-Data`, { env, config });
const compute = new ComputeStack(app, `${config.stackPrefix}-Compute`, {
  env,
  config,
  vpc: network.vpc,
  serviceSecurityGroup: network.serviceSecurityGroup,
  repositories: ecr.repositories,
  productsTable: data.productsTable,
  invoicesTable: data.invoicesTable,
  auditTable: data.auditTable,
  invoiceBucket: data.invoiceBucket,
  invoiceQueue: data.invoiceQueue,
  invoiceDlq: data.invoiceDlq,
  productEventsQueue: data.productEventsQueue,
  productEventsDlq: data.productEventsDlq,
  productFailureQueue: data.productFailureQueue,
  productFailureDlq: data.productFailureDlq,
  productEventsTopic: data.productEventsTopic,
  productFailureTopic: data.productFailureTopic,
});
const edge = new EdgeStack(app, `${config.stackPrefix}-Edge`, {
  env,
  config,
  vpc: network.vpc,
  albSecurityGroup: network.albSecurityGroup,
  serviceSecurityGroup: network.serviceSecurityGroup,
  services: compute.services,
});
new ObservabilityStack(app, `${config.stackPrefix}-Observability`, {
  env,
  config,
  services: compute.services,
  logGroups: compute.logGroups,
  tables: {
    products: data.productsTable,
    invoices: data.invoicesTable,
    audit: data.auditTable,
  },
  queues: {
    invoice: data.invoiceQueue,
    productEvents: data.productEventsQueue,
    productFailure: data.productFailureQueue,
  },
  dlqs: {
    invoice: data.invoiceDlq,
    productEvents: data.productEventsDlq,
    productFailure: data.productFailureDlq,
  },
  restApi: edge.restApi,
  alb: edge.alb,
});

app.synth();
````

### File 8 — `05_INFRASTRUCTURE/aws-cdk-advanced/stacks/advanced-config.ts` — NEW (file 8 of 20 for optional reference 51A)

Purpose: Fail-closed environment/config resolution, defaults, bounds, prefix derivation and required tags.

````ts
declare const process: { env: Record<string, string | undefined> };

export const ALLOWED_ENVIRONMENTS = ['aws-cdk-advanced'] as const;
export const DEFAULT_IMAGE_TAG = 'latest';
export const DEFAULT_OAUTH_ISSUER_URI = 'https://issuer.invalid/realms/ecommerce';
export const DEFAULT_EXPIRY = '2026-12-31';
export const ADVANCED_VPC_CIDR = '10.52.0.0/16';
export const DEFAULT_MAX_CAPACITY = 4;

export interface AdvancedConfig {
  readonly envName: string;
  readonly prefix: string;
  readonly stackPrefix: string;
  readonly imageTag: string;
  readonly oauthIssuerUri: string;
  readonly desiredCount: number;
  readonly maxCapacity: number;
  readonly tags: Record<string, string>;
}

function positiveInteger(raw: string, name: string, min: number, max: number): number {
  if (!/^\d+$/.test(raw)) {
    throw new Error(`${name} must be an integer between ${min} and ${max}`);
  }
  const value = Number(raw);
  if (value < min || value > max) {
    throw new Error(`${name} must be between ${min} and ${max}`);
  }
  return value;
}

export function resolveAdvancedConfig(env: Record<string, string | undefined>): AdvancedConfig {
  const envName = (env.CDK_ADV_ENV ?? 'aws-cdk-advanced').trim();
  if (!(ALLOWED_ENVIRONMENTS as readonly string[]).includes(envName)) {
    throw new Error(
      `CDK_ADV_ENV must be one of [${ALLOWED_ENVIRONMENTS.join(', ')}]; refusing to overlap Terraform or the reference 51 environment`,
    );
  }

  const imageTag = (env.CDK_ADV_IMAGE_TAG ?? DEFAULT_IMAGE_TAG).trim();
  if (!/^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$/.test(imageTag)) {
    throw new Error('CDK_ADV_IMAGE_TAG must be a valid ECR tag (letters, digits, dot, underscore, hyphen; 1-128 chars)');
  }

  const oauthIssuerUri = (env.CDK_ADV_OAUTH_ISSUER_URI ?? DEFAULT_OAUTH_ISSUER_URI).trim();
  if (
    !/^https:\/\/[A-Za-z0-9.-]+(?::\d+)?(?:\/.*)?$/.test(oauthIssuerUri)
    || /\/\/(localhost|127\.0\.0\.1)(?::\d+)?(?:\/|$)/.test(oauthIssuerUri)
  ) {
    throw new Error('CDK_ADV_OAUTH_ISSUER_URI must be an https:// URL and must not point at localhost or 127.0.0.1');
  }

  const expiry = (env.CDK_ADV_EXPIRY ?? DEFAULT_EXPIRY).trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(expiry)) {
    throw new Error('CDK_ADV_EXPIRY must be the approved teardown date YYYY-MM-DD');
  }

  const desiredCount = positiveInteger(
    (env.CDK_ADV_DESIRED_COUNT ?? '1').trim(),
    'CDK_ADV_DESIRED_COUNT',
    0,
    3,
  );
  const maxCapacity = positiveInteger(
    (env.CDK_ADV_MAX_CAPACITY ?? String(DEFAULT_MAX_CAPACITY)).trim(),
    'CDK_ADV_MAX_CAPACITY',
    1,
    10,
  );
  if (maxCapacity < desiredCount) {
    throw new Error('CDK_ADV_MAX_CAPACITY must be greater than or equal to CDK_ADV_DESIRED_COUNT');
  }

  return {
    envName,
    prefix: `cdk-adv-${envName}`,
    stackPrefix: `EcomCdkAdv-${envName}`,
    imageTag,
    oauthIssuerUri,
    desiredCount,
    maxCapacity,
    tags: {
      env: envName,
      owner: 'course-platform',
      purpose: 'ecommerce-platform-aws-cdk-advanced-lab',
      expiry,
      'iac-owner': 'cdk',
      'data-class': 'synthetic',
      'cost-center': 'ecom-course',
      track: 'advanced-isolated',
    },
  };
}

export function loadAdvancedConfig(): AdvancedConfig {
  return resolveAdvancedConfig(process.env);
}
````

### File 9 — `05_INFRASTRUCTURE/aws-cdk-advanced/stacks/network-stack.ts` — NEW (file 9 of 20 for optional reference 51A)

Purpose: NetworkStack: isolated two-AZ VPC `10.52.0.0/16`, 1 NAT, 2 gateway + 4 interface PrivateLink endpoints, flow logs and narrow security groups.

````ts
import * as cdk from 'aws-cdk-lib';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';
import { ADVANCED_VPC_CIDR, AdvancedConfig } from './advanced-config';

export interface NetworkStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
}

/**
 * Advanced isolated network foundation: its own multi-AZ VPC, public/private
 * subnets, NAT, gateway/interface endpoints, flow logs and least-privilege
 * security groups. It shares nothing with Terraform or the reference 51 lab.
 */
export class NetworkStack extends cdk.Stack {
  public readonly vpc: ec2.Vpc;
  public readonly albSecurityGroup: ec2.SecurityGroup;
  public readonly serviceSecurityGroup: ec2.SecurityGroup;
  public readonly flowLogGroup: logs.LogGroup;

  constructor(scope: Construct, id: string, props: NetworkStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.vpc = new ec2.Vpc(this, 'AdvancedVpc', {
      vpcName: `${config.prefix}-vpc`,
      ipAddresses: ec2.IpAddresses.cidr(ADVANCED_VPC_CIDR),
      maxAzs: 2,
      natGateways: 1,
      enableDnsHostnames: true,
      enableDnsSupport: true,
      subnetConfiguration: [
        {
          name: `${config.prefix}-public`,
          subnetType: ec2.SubnetType.PUBLIC,
          cidrMask: 24,
          mapPublicIpOnLaunch: false,
        },
        {
          name: `${config.prefix}-private`,
          subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS,
          cidrMask: 24,
        },
      ],
    });

    this.vpc.addGatewayEndpoint('DynamoDbGatewayEndpoint', {
      service: ec2.GatewayVpcEndpointAwsService.DYNAMODB,
      subnets: [{ subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS }],
    });
    this.vpc.addGatewayEndpoint('S3GatewayEndpoint', {
      service: ec2.GatewayVpcEndpointAwsService.S3,
      subnets: [{ subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS }],
    });

    // PrivateLink endpoints keep ECR pulls, CloudWatch Logs and STS traffic
    // inside the VPC. SQS/SNS/S3/DynamoDB use gateway endpoints or NAT.
    this.vpc.addInterfaceEndpoint('EcrApiEndpoint', {
      service: ec2.InterfaceVpcEndpointAwsService.ECR,
      subnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      privateDnsEnabled: true,
    });
    this.vpc.addInterfaceEndpoint('EcrDockerEndpoint', {
      service: ec2.InterfaceVpcEndpointAwsService.ECR_DOCKER,
      subnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      privateDnsEnabled: true,
    });
    this.vpc.addInterfaceEndpoint('CloudWatchLogsEndpoint', {
      service: ec2.InterfaceVpcEndpointAwsService.CLOUDWATCH_LOGS,
      subnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      privateDnsEnabled: true,
    });
    this.vpc.addInterfaceEndpoint('StsEndpoint', {
      service: ec2.InterfaceVpcEndpointAwsService.STS,
      subnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      privateDnsEnabled: true,
    });

    this.flowLogGroup = new logs.LogGroup(this, 'VpcFlowLogGroup', {
      logGroupName: `/aws/vpc/${config.prefix}/flow-logs`,
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    new ec2.FlowLog(this, 'VpcFlowLog', {
      resourceType: ec2.FlowLogResourceType.fromVpc(this.vpc),
      destination: ec2.FlowLogDestination.toCloudWatchLogs(this.flowLogGroup),
      trafficType: ec2.FlowLogTrafficType.ALL,
    });

    this.albSecurityGroup = new ec2.SecurityGroup(this, 'AlbSecurityGroup', {
      vpc: this.vpc,
      securityGroupName: `${config.prefix}-alb-sg`,
      description: 'Advanced lab public ALB: HTTP 80 ingress only; egress only to service port 8080',
      allowAllOutbound: false,
    });
    this.albSecurityGroup.addIngressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(80),
      'Lab HTTP listener on port 80 (synthetic lab only; TLS/WAF are separate optional extensions)',
    );

    this.serviceSecurityGroup = new ec2.SecurityGroup(this, 'ServiceSecurityGroup', {
      vpc: this.vpc,
      securityGroupName: `${config.prefix}-service-sg`,
      description: 'Advanced lab services: ingress only from the ALB and VPC-local NLB/API Gateway paths; HTTPS and DNS egress',
      allowAllOutbound: false,
    });
    this.serviceSecurityGroup.addIngressRule(
      this.albSecurityGroup,
      ec2.Port.tcp(8080),
      'Application traffic from the public ALB only',
    );
    this.serviceSecurityGroup.addIngressRule(
      ec2.Peer.ipv4(ADVANCED_VPC_CIDR),
      ec2.Port.tcp(8080),
      'VPC-local traffic from the internal NLB/API Gateway path and target health checks',
    );
    this.albSecurityGroup.addEgressRule(
      this.serviceSecurityGroup,
      ec2.Port.tcp(8080),
      'ALB to service targets only',
    );
    this.serviceSecurityGroup.addEgressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(443),
      'HTTPS to AWS APIs through the NAT gateway or interface endpoints',
    );
    this.serviceSecurityGroup.addEgressRule(
      ec2.Peer.ipv4(ADVANCED_VPC_CIDR),
      ec2.Port.udp(53),
      'DNS UDP to the VPC resolver',
    );
    this.serviceSecurityGroup.addEgressRule(
      ec2.Peer.ipv4(ADVANCED_VPC_CIDR),
      ec2.Port.tcp(53),
      'DNS TCP to the VPC resolver',
    );
  }
}
````

### File 10 — `05_INFRASTRUCTURE/aws-cdk-advanced/stacks/ecr-stack.ts` — NEW (file 10 of 20 for optional reference 51A)

Purpose: EcrStack: three immutable scan-on-push lifecycle-bounded repositories with `emptyOnDelete`.

````ts
import * as cdk from 'aws-cdk-lib';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface EcrStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
}

export interface LabRepositories {
  readonly products: ecr.Repository;
  readonly audit: ecr.Repository;
  readonly invoices: ecr.Repository;
}

/**
 * Isolated immutable, scan-on-push, lifecycle-bounded repositories for the
 * three advanced lab services. No Terraform repository is imported or shared.
 */
export class EcrStack extends cdk.Stack {
  public readonly repositories: LabRepositories;

  constructor(scope: Construct, id: string, props: EcrStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.repositories = {
      products: this.repository('ProductsRepository', `${config.prefix}-products`),
      audit: this.repository('AuditRepository', `${config.prefix}-audit`),
      invoices: this.repository('InvoicesRepository', `${config.prefix}-invoices`),
    };
  }

  private repository(id: string, repositoryName: string): ecr.Repository {
    return new ecr.Repository(this, id, {
      repositoryName,
      imageScanOnPush: true,
      imageTagMutability: ecr.TagMutability.IMMUTABLE,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      emptyOnDelete: true,
      lifecycleRules: [
        {
          rulePriority: 1,
          description: 'Expire untagged images after seven days',
          tagStatus: ecr.TagStatus.UNTAGGED,
          maxImageAge: cdk.Duration.days(7),
        },
        {
          rulePriority: 2,
          description: 'Retain only the five most recent tagged images',
          tagStatus: ecr.TagStatus.ANY,
          maxImageCount: 5,
        },
      ],
    });
  }
}
````

### File 11 — `05_INFRASTRUCTURE/aws-cdk-advanced/stacks/data-stack.ts` — NEW (file 11 of 20 for optional reference 51A)

Purpose: DataStack: DynamoDB tables/GSIs/PITR/streams/autoscaling, S3 vault with lifecycle/CORS/events, SQS queues/DLQs and SNS filtered fan-out with subscription DLQs.

````ts
import * as cdk from 'aws-cdk-lib';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as kms from 'aws-cdk-lib/aws-kms';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as s3n from 'aws-cdk-lib/aws-s3-notifications';
import * as sns from 'aws-cdk-lib/aws-sns';
import * as subs from 'aws-cdk-lib/aws-sns-subscriptions';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface DataStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
}

/**
 * Advanced isolated data/messaging stack: DynamoDB tables with composite keys,
 * GSIs, streams, PITR, on-demand and provisioned/autoscaling capacity, an S3
 * invoice bucket with lifecycle and event notification, SQS queues/DLQs and
 * SNS topics with filtered SQS fan-out and subscription DLQs.
 */
export class DataStack extends cdk.Stack {
  public readonly productsTable: dynamodb.Table;
  public readonly invoicesTable: dynamodb.Table;
  public readonly auditTable: dynamodb.Table;
  public readonly invoiceBucket: s3.Bucket;
  public readonly invoiceQueue: sqs.Queue;
  public readonly invoiceDlq: sqs.Queue;
  public readonly productEventsQueue: sqs.Queue;
  public readonly productEventsDlq: sqs.Queue;
  public readonly productFailureQueue: sqs.Queue;
  public readonly productFailureDlq: sqs.Queue;
  public readonly productEventsTopic: sns.Topic;
  public readonly productFailureTopic: sns.Topic;

  constructor(scope: Construct, id: string, props: DataStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.productsTable = new dynamodb.Table(this, 'ProductsTable', {
      tableName: `${config.prefix}-products`,
      partitionKey: { name: 'PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'SK', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      encryption: dynamodb.TableEncryption.AWS_MANAGED,
      pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
      stream: dynamodb.StreamViewType.NEW_AND_OLD_IMAGES,
      deletionProtection: false,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.productsTable.addGlobalSecondaryIndex({
      indexName: 'GSI1',
      partitionKey: { name: 'GSI1PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'GSI1SK', type: dynamodb.AttributeType.STRING },
      projectionType: dynamodb.ProjectionType.ALL,
    });

    this.invoicesTable = new dynamodb.Table(this, 'InvoicesTable', {
      tableName: `${config.prefix}-invoices`,
      partitionKey: { name: 'PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'SK', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      encryption: dynamodb.TableEncryption.AWS_MANAGED,
      pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
      stream: dynamodb.StreamViewType.NEW_AND_OLD_IMAGES,
      deletionProtection: false,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.invoicesTable.addGlobalSecondaryIndex({
      indexName: 'GSI1',
      partitionKey: { name: 'GSI1PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'GSI1SK', type: dynamodb.AttributeType.STRING },
      projectionType: dynamodb.ProjectionType.ALL,
    });
    this.invoicesTable.addGlobalSecondaryIndex({
      indexName: 'GSI2',
      partitionKey: { name: 'GSI2PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'GSI2SK', type: dynamodb.AttributeType.STRING },
      projectionType: dynamodb.ProjectionType.KEYS_ONLY,
    });

    this.auditTable = new dynamodb.Table(this, 'AuditTable', {
      tableName: `${config.prefix}-audit`,
      partitionKey: { name: 'PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'SK', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PROVISIONED,
      readCapacity: 5,
      writeCapacity: 5,
      encryption: dynamodb.TableEncryption.AWS_MANAGED,
      pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
      stream: dynamodb.StreamViewType.NEW_IMAGE,
      deletionProtection: false,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.auditTable.autoScaleReadCapacity({ minCapacity: 5, maxCapacity: 50 })
      .scaleOnUtilization({ targetUtilizationPercent: 70 });
    this.auditTable.autoScaleWriteCapacity({ minCapacity: 5, maxCapacity: 50 })
      .scaleOnUtilization({ targetUtilizationPercent: 70 });

    this.invoiceDlq = new sqs.Queue(this, 'InvoiceEventsDlq', {
      queueName: `${config.prefix}-invoice-events-dlq`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      retentionPeriod: cdk.Duration.days(14),
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.invoiceQueue = new sqs.Queue(this, 'InvoiceEventsQueue', {
      queueName: `${config.prefix}-invoice-events`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      visibilityTimeout: cdk.Duration.seconds(60),
      retentionPeriod: cdk.Duration.days(4),
      receiveMessageWaitTime: cdk.Duration.seconds(20),
      deadLetterQueue: { queue: this.invoiceDlq, maxReceiveCount: 3 },
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    this.productEventsDlq = new sqs.Queue(this, 'ProductEventsDlq', {
      queueName: `${config.prefix}-product-events-dlq`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      retentionPeriod: cdk.Duration.days(14),
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.productEventsQueue = new sqs.Queue(this, 'ProductEventsQueue', {
      queueName: `${config.prefix}-product-events`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      visibilityTimeout: cdk.Duration.seconds(60),
      retentionPeriod: cdk.Duration.days(4),
      receiveMessageWaitTime: cdk.Duration.seconds(20),
      deadLetterQueue: { queue: this.productEventsDlq, maxReceiveCount: 3 },
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    this.productFailureDlq = new sqs.Queue(this, 'ProductFailureDlq', {
      queueName: `${config.prefix}-product-failure-dlq`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      retentionPeriod: cdk.Duration.days(14),
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.productFailureQueue = new sqs.Queue(this, 'ProductFailureQueue', {
      queueName: `${config.prefix}-product-failure`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      visibilityTimeout: cdk.Duration.seconds(60),
      retentionPeriod: cdk.Duration.days(4),
      receiveMessageWaitTime: cdk.Duration.seconds(20),
      deadLetterQueue: { queue: this.productFailureDlq, maxReceiveCount: 3 },
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    const snsKey = kms.Alias.fromAliasName(this, 'SnsManagedKey', 'alias/aws/sns');
    this.productEventsTopic = new sns.Topic(this, 'ProductEventsTopic', {
      topicName: `${config.prefix}-product-events`,
      displayName: 'Advanced lab product events',
      masterKey: snsKey,
      enforceSSL: true,
    });
    this.productFailureTopic = new sns.Topic(this, 'ProductFailureTopic', {
      topicName: `${config.prefix}-product-failure`,
      displayName: 'Advanced lab product failure events',
      masterKey: snsKey,
      enforceSSL: true,
    });

    this.allowSnsToQueue(this.productEventsTopic, this.productEventsQueue);
    this.allowSnsToQueue(this.productFailureTopic, this.productFailureQueue);

    this.productEventsTopic.addSubscription(new subs.SqsSubscription(this.productEventsQueue, {
      rawMessageDelivery: true,
      filterPolicy: {
        eventType: sns.SubscriptionFilter.stringFilter({
          allowlist: ['ProductCreated', 'ProductUpdated', 'ProductDeleted'],
        }),
      },
      deadLetterQueue: this.productEventsDlq,
    }));

    this.productFailureTopic.addSubscription(new subs.SqsSubscription(this.productFailureQueue, {
      rawMessageDelivery: true,
      filterPolicy: {
        eventType: sns.SubscriptionFilter.stringFilter({
          allowlist: ['ProductPublishFailed', 'ProductValidationFailed'],
        }),
      },
      deadLetterQueue: this.productFailureDlq,
    }));

    this.invoiceBucket = new s3.Bucket(this, 'InvoiceBucket', {
      encryption: s3.BucketEncryption.S3_MANAGED,
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      objectOwnership: s3.ObjectOwnership.BUCKET_OWNER_ENFORCED,
      enforceSSL: true,
      versioned: true,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
      cors: [
        {
          allowedMethods: [s3.HttpMethods.GET, s3.HttpMethods.PUT],
          allowedOrigins: ['https://lab.invalid'],
          allowedHeaders: ['*'],
          exposedHeaders: ['ETag'],
          maxAge: 3000,
        },
      ],
      lifecycleRules: [
        {
          id: 'abort-incomplete-multipart',
          enabled: true,
          abortIncompleteMultipartUploadAfter: cdk.Duration.days(1),
        },
        {
          id: 'expire-noncurrent-versions',
          enabled: true,
          noncurrentVersionExpiration: cdk.Duration.days(30),
        },
        {
          id: 'archive-to-infrequent-access',
          enabled: true,
          transitions: [
            {
              storageClass: s3.StorageClass.INFREQUENT_ACCESS,
              transitionAfter: cdk.Duration.days(30),
            },
          ],
        },
      ],
    });

    this.invoiceBucket.addEventNotification(
      s3.EventType.OBJECT_CREATED,
      new s3n.SqsDestination(this.invoiceQueue),
      { prefix: 'invoices/' },
    );
  }

  private allowSnsToQueue(topic: sns.Topic, queue: sqs.Queue): void {
    queue.addToResourcePolicy(
      new iam.PolicyStatement({
        sid: 'AllowSnsDelivery',
        effect: iam.Effect.ALLOW,
        principals: [new iam.ServicePrincipal('sns.amazonaws.com')],
        actions: ['sqs:SendMessage'],
        resources: [queue.queueArn],
        conditions: {
          ArnEquals: { 'aws:SourceArn': topic.topicArn },
        },
      }),
    );
  }
}
````

### File 12 — `05_INFRASTRUCTURE/aws-cdk-advanced/stacks/compute-stack.ts` — NEW (file 12 of 20 for optional reference 51A)

Purpose: ComputeStack: one ECS cluster, three Fargate task definitions/services, X-Ray sidecars, scoped roles, log groups, autoscaling and circuit-breaker rollback.

````ts
import * as cdk from 'aws-cdk-lib';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as logs from 'aws-cdk-lib/aws-logs';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as sns from 'aws-cdk-lib/aws-sns';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface ComputeStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
  readonly vpc: ec2.Vpc;
  readonly serviceSecurityGroup: ec2.SecurityGroup;
  readonly repositories: {
    readonly products: ecr.Repository;
    readonly audit: ecr.Repository;
    readonly invoices: ecr.Repository;
  };
  readonly productsTable: dynamodb.Table;
  readonly invoicesTable: dynamodb.Table;
  readonly auditTable: dynamodb.Table;
  readonly invoiceBucket: s3.Bucket;
  readonly invoiceQueue: sqs.Queue;
  readonly invoiceDlq: sqs.Queue;
  readonly productEventsQueue: sqs.Queue;
  readonly productEventsDlq: sqs.Queue;
  readonly productFailureQueue: sqs.Queue;
  readonly productFailureDlq: sqs.Queue;
  readonly productEventsTopic: sns.Topic;
  readonly productFailureTopic: sns.Topic;
}

export interface LabServices {
  readonly products: ecs.FargateService;
  readonly audit: ecs.FargateService;
  readonly invoices: ecs.FargateService;
}

export interface LabLogGroups {
  readonly products: logs.LogGroup;
  readonly audit: logs.LogGroup;
  readonly invoices: logs.LogGroup;
}

/**
 * Isolated ECS Fargate compute stack: one cluster, three services, three task
 * definitions with X-Ray sidecars, scoped task roles, CloudWatch logs and
 * target-tracking auto scaling.
 */
export class ComputeStack extends cdk.Stack {
  public readonly cluster: ecs.Cluster;
  public readonly services: LabServices;
  public readonly logGroups: LabLogGroups;

  constructor(scope: Construct, id: string, props: ComputeStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.cluster = new ecs.Cluster(this, 'AdvancedCluster', {
      clusterName: `${config.prefix}-cluster`,
      vpc: props.vpc,
      containerInsightsV2: ecs.ContainerInsights.ENABLED,
      enableFargateCapacityProviders: true,
    });

    const productsLogs = this.logGroup('ProductsLogGroup', `${config.prefix}-products-service`);
    const auditLogs = this.logGroup('AuditLogGroup', `${config.prefix}-audit-service`);
    const invoicesLogs = this.logGroup('InvoicesLogGroup', `${config.prefix}-invoices-service`);
    this.logGroups = { products: productsLogs, audit: auditLogs, invoices: invoicesLogs };

    const productsRole = this.taskRole('ProductsTaskRole', `${config.prefix}-products-task-role`, 'Products');
    props.productsTable.grantReadWriteData(productsRole);
    props.productEventsTopic.grantPublish(productsRole);
    props.productFailureTopic.grantPublish(productsRole);
    this.grantXRay(productsRole);

    const auditRole = this.taskRole('AuditTaskRole', `${config.prefix}-audit-task-role`, 'Audit');
    props.auditTable.grantReadWriteData(auditRole);
    props.productEventsQueue.grantConsumeMessages(auditRole);
    props.productEventsDlq.grantSendMessages(auditRole);
    props.productFailureQueue.grantConsumeMessages(auditRole);
    props.productFailureDlq.grantSendMessages(auditRole);
    this.grantXRay(auditRole);

    const invoicesRole = this.taskRole('InvoicesTaskRole', `${config.prefix}-invoices-task-role`, 'Invoices');
    props.invoicesTable.grantReadWriteData(invoicesRole);
    props.invoiceQueue.grantConsumeMessages(invoicesRole);
    props.invoiceDlq.grantSendMessages(invoicesRole);
    invoicesRole.addToPolicy(
      new iam.PolicyStatement({
        sid: 'InvoiceBucketObjects',
        actions: [
          's3:GetObject',
          's3:PutObject',
          's3:DeleteObject',
          's3:AbortMultipartUpload',
          's3:ListBucket',
          's3:GetBucketLocation',
        ],
        resources: [props.invoiceBucket.bucketArn, `${props.invoiceBucket.bucketArn}/*`],
      }),
    );
    this.grantXRay(invoicesRole);

    const products = this.createService({
      id: 'ProductsService',
      serviceName: 'products',
      repository: props.repositories.products,
      taskRole: productsRole,
      logGroup: productsLogs,
      securityGroup: props.serviceSecurityGroup,
      config,
      environment: {
        CATALOG_TABLE_NAME: props.productsTable.tableName,
        CATALOG_DYNAMODB_ENDPOINT: ' ',
        CATALOG_DYNAMODB_REGION: cdk.Aws.REGION,
        CATALOG_DYNAMODB_ACCESS_KEY: ' ',
        CATALOG_DYNAMODB_SECRET_KEY: ' ',
        CATALOG_AUTO_CREATE_TABLE: 'false',
        PRODUCTS_TABLE_NAME: props.productsTable.tableName,
        INVOICE_BUCKET_NAME: props.invoiceBucket.bucketName,
        PRODUCT_EVENTS_TOPIC_ARN: props.productEventsTopic.topicArn,
        PRODUCT_FAILURE_TOPIC_ARN: props.productFailureTopic.topicArn,
        ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED: 'false',
        KAFKA_BOOTSTRAP_SERVERS: '127.0.0.1:19092',
        OAUTH_ISSUER_URI: config.oauthIssuerUri,
        OAUTH_AUDIENCE: 'catalog-service',
      },
    });

    const audit = this.createService({
      id: 'AuditService',
      serviceName: 'audit',
      repository: props.repositories.audit,
      taskRole: auditRole,
      logGroup: auditLogs,
      securityGroup: props.serviceSecurityGroup,
      config,
      environment: {
        AUDIT_TABLE_NAME: props.auditTable.tableName,
        PRODUCT_EVENTS_QUEUE_URL: props.productEventsQueue.queueUrl,
        PRODUCT_EVENTS_DLQ_URL: props.productEventsDlq.queueUrl,
        PRODUCT_FAILURE_QUEUE_URL: props.productFailureQueue.queueUrl,
        PRODUCT_FAILURE_DLQ_URL: props.productFailureDlq.queueUrl,
        ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED: 'false',
        KAFKA_BOOTSTRAP_SERVERS: '127.0.0.1:19092',
        OAUTH_ISSUER_URI: config.oauthIssuerUri,
        OAUTH_AUDIENCE: 'audit-service',
      },
    });

    const invoices = this.createService({
      id: 'InvoicesService',
      serviceName: 'invoices',
      repository: props.repositories.invoices,
      taskRole: invoicesRole,
      logGroup: invoicesLogs,
      securityGroup: props.serviceSecurityGroup,
      config,
      environment: {
        INVOICES_TABLE_NAME: props.invoicesTable.tableName,
        INVOICE_QUEUE_URL: props.invoiceQueue.queueUrl,
        INVOICE_DLQ_URL: props.invoiceDlq.queueUrl,
        INVOICE_BUCKET_NAME: props.invoiceBucket.bucketName,
        INVOICE_STORAGE_BUCKET: props.invoiceBucket.bucketName,
        ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED: 'false',
        KAFKA_BOOTSTRAP_SERVERS: '127.0.0.1:19092',
        OAUTH_ISSUER_URI: config.oauthIssuerUri,
        OAUTH_AUDIENCE: 'invoice-service',
      },
    });

    this.services = { products, audit, invoices };

    new cdk.CfnOutput(this, 'ClusterName', { value: this.cluster.clusterName });
    new cdk.CfnOutput(this, 'ProductsServiceName', { value: products.serviceName });
    new cdk.CfnOutput(this, 'AuditServiceName', { value: audit.serviceName });
    new cdk.CfnOutput(this, 'InvoicesServiceName', { value: invoices.serviceName });
  }

  private logGroup(id: string, serviceName: string): logs.LogGroup {
    return new logs.LogGroup(this, id, {
      logGroupName: `/aws/ecs/${serviceName}`,
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
  }

  private taskRole(id: string, roleName: string, label: string): iam.Role {
    return new iam.Role(this, id, {
      roleName,
      assumedBy: new iam.ServicePrincipal('ecs-tasks.amazonaws.com'),
      description: `Advanced lab ${label} task role: scoped data/messaging grants and X-Ray trace write`,
    });
  }

  private grantXRay(role: iam.Role): void {
    // X-Ray daemon actions are account-level APIs and cannot be narrowed to a
    // single resource ARN. This is the only wildcard resource besides the
    // unavoidable ECR auth-token call emitted by ContainerImage.fromEcrRepository.
    role.addToPolicy(
      new iam.PolicyStatement({
        sid: 'XRayTraceWrite',
        actions: [
          'xray:PutTraceSegments',
          'xray:PutTelemetryRecords',
          'xray:GetSamplingRules',
          'xray:GetSamplingTargets',
        ],
        resources: ['*'],
      }),
    );
  }

  private createService(args: {
    id: string;
    serviceName: string;
    repository: ecr.Repository;
    taskRole: iam.Role;
    logGroup: logs.LogGroup;
    securityGroup: ec2.SecurityGroup;
    config: AdvancedConfig;
    environment: Record<string, string>;
  }): ecs.FargateService {
    const { config } = args;
    const executionRole = new iam.Role(this, `${args.id}ExecutionRole`, {
      roleName: `${config.prefix}-${args.serviceName}-execution-role`,
      assumedBy: new iam.ServicePrincipal('ecs-tasks.amazonaws.com'),
      description: `Advanced lab ${args.serviceName} execution role: pull image and write logs only`,
    });

    const taskDefinition = new ecs.FargateTaskDefinition(this, `${args.id}TaskDefinition`, {
      family: `${config.prefix}-${args.serviceName}`,
      cpu: 512,
      memoryLimitMiB: 1024,
      runtimePlatform: {
        cpuArchitecture: ecs.CpuArchitecture.X86_64,
        operatingSystemFamily: ecs.OperatingSystemFamily.LINUX,
      },
      executionRole,
      taskRole: args.taskRole,
    });

    taskDefinition.addContainer('app', {
      containerName: `${args.serviceName}-service`,
      image: ecs.ContainerImage.fromEcrRepository(args.repository, config.imageTag),
      essential: true,
      user: '10001',
      stopTimeout: cdk.Duration.seconds(30),
      portMappings: [{ containerPort: 8080, protocol: ecs.Protocol.TCP }],
      environment: {
        ...args.environment,
        AWS_REGION: cdk.Aws.REGION,
        AWS_XRAY_DAEMON_ADDRESS: '127.0.0.1:2000',
        AWS_XRAY_CONTEXT_MISSING: 'LOG_ERROR',
        AWS_XRAY_TRACING_NAME: `${config.prefix}-${args.serviceName}`,
      },
      logging: ecs.LogDrivers.awsLogs({
        logGroup: args.logGroup,
        streamPrefix: args.serviceName,
      }),
    });

    taskDefinition.addContainer('xray-daemon', {
      containerName: 'xray-daemon',
      image: ecs.ContainerImage.fromRegistry('public.ecr.aws/xray/aws-xray-daemon:3.3.15'),
      essential: false,
      memoryReservationMiB: 64,
      environment: { AWS_REGION: cdk.Aws.REGION },
      logging: ecs.LogDrivers.awsLogs({
        logGroup: args.logGroup,
        streamPrefix: 'xray',
      }),
    });

    const service = new ecs.FargateService(this, `${args.id}`, {
      serviceName: `${config.prefix}-${args.serviceName}`,
      cluster: this.cluster,
      taskDefinition,
      desiredCount: config.desiredCount,
      assignPublicIp: false,
      securityGroups: [args.securityGroup],
      minHealthyPercent: 0,
      maxHealthyPercent: 100,
      circuitBreaker: { rollback: true },
      enableExecuteCommand: false,
    });

    if (config.desiredCount > 0) {
      const scaling = service.autoScaleTaskCount({
        minCapacity: 1,
        maxCapacity: config.maxCapacity,
      });
      scaling.scaleOnCpuUtilization(`${args.id}CpuTarget`, {
        targetUtilizationPercent: 70,
        scaleInCooldown: cdk.Duration.minutes(5),
        scaleOutCooldown: cdk.Duration.minutes(1),
      });
      scaling.scaleOnMemoryUtilization(`${args.id}MemoryTarget`, {
        targetUtilizationPercent: 80,
        scaleInCooldown: cdk.Duration.minutes(5),
        scaleOutCooldown: cdk.Duration.minutes(1),
      });
    }

    return service;
  }
}
````

### File 13 — `05_INFRASTRUCTURE/aws-cdk-advanced/stacks/edge-stack.ts` — NEW (file 13 of 20 for optional reference 51A)

Purpose: EdgeStack: public HTTP ALB, internal NLB, six target groups, VPC Link, API Gateway private integrations/validation/API key/usage plan/access logs/tracing.

````ts
import * as cdk from 'aws-cdk-lib';
import * as apigw from 'aws-cdk-lib/aws-apigateway';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as elbv2 from 'aws-cdk-lib/aws-elasticloadbalancingv2';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface EdgeStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
  readonly vpc: ec2.Vpc;
  readonly albSecurityGroup: ec2.SecurityGroup;
  readonly serviceSecurityGroup: ec2.SecurityGroup;
  readonly services: {
    readonly products: ecs.FargateService;
    readonly audit: ecs.FargateService;
    readonly invoices: ecs.FargateService;
  };
}

/**
 * Isolated edge stack: public ALB for lab smoke tests, internal NLB for private
 * service access, API Gateway VPC Link private integration with request
 * validation, usage plans/API keys and access logging.
 */
export class EdgeStack extends cdk.Stack {
  private readonly vpc: ec2.Vpc;
  public readonly alb: elbv2.ApplicationLoadBalancer;
  public readonly nlb: elbv2.NetworkLoadBalancer;
  public readonly restApi: apigw.RestApi;
  public readonly apiKey: apigw.IApiKey;
  public readonly apiLogGroup: logs.LogGroup;

  constructor(scope: Construct, id: string, props: EdgeStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);
    this.vpc = props.vpc;

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.alb = new elbv2.ApplicationLoadBalancer(this, 'PublicAlb', {
      loadBalancerName: `${config.prefix}-alb`,
      vpc: props.vpc,
      internetFacing: true,
      vpcSubnets: { subnetType: ec2.SubnetType.PUBLIC },
      securityGroup: props.albSecurityGroup,
      dropInvalidHeaderFields: true,
      http2Enabled: true,
      idleTimeout: cdk.Duration.seconds(60),
    });

    this.nlb = new elbv2.NetworkLoadBalancer(this, 'InternalNlb', {
      loadBalancerName: `${config.prefix}-nlb`,
      vpc: props.vpc,
      internetFacing: false,
      vpcSubnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      crossZoneEnabled: true,
    });

    const nlbProducts = this.networkTargetGroup('NlbProductsTargetGroup', 'cdk-adv-nlb-products', props.services.products);
    const nlbAudit = this.networkTargetGroup('NlbAuditTargetGroup', 'cdk-adv-nlb-audit', props.services.audit);
    const nlbInvoices = this.networkTargetGroup('NlbInvoicesTargetGroup', 'cdk-adv-nlb-invoices', props.services.invoices);

    new elbv2.NetworkListener(this, 'ProductsListener', {
      loadBalancer: this.nlb,
      port: 8081,
      protocol: elbv2.Protocol.TCP,
      defaultTargetGroups: [nlbProducts],
    });
    new elbv2.NetworkListener(this, 'AuditListener', {
      loadBalancer: this.nlb,
      port: 8082,
      protocol: elbv2.Protocol.TCP,
      defaultTargetGroups: [nlbAudit],
    });
    new elbv2.NetworkListener(this, 'InvoicesListener', {
      loadBalancer: this.nlb,
      port: 8083,
      protocol: elbv2.Protocol.TCP,
      defaultTargetGroups: [nlbInvoices],
    });

    const vpcLink = new apigw.VpcLink(this, 'NlbVpcLink', {
      vpcLinkName: `${config.prefix}-vpclink`,
      description: 'Advanced lab API Gateway private integration to the internal NLB',
      targets: [this.nlb],
    });

    this.apiLogGroup = new logs.LogGroup(this, 'ApiAccessLogGroup', {
      logGroupName: `/aws/apigateway/${config.prefix}/access`,
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    this.restApi = new apigw.RestApi(this, 'LabRestApi', {
      restApiName: `${config.prefix}-api`,
      description: 'Advanced isolated lab API Gateway with VPC Link private integration',
      endpointTypes: [apigw.EndpointType.REGIONAL],
      cloudWatchRole: true,
      deployOptions: {
        stageName: 'lab',
        loggingLevel: apigw.MethodLoggingLevel.INFO,
        dataTraceEnabled: false,
        metricsEnabled: true,
        tracingEnabled: true,
        throttlingBurstLimit: 50,
        throttlingRateLimit: 25,
        accessLogDestination: new apigw.LogGroupLogDestination(this.apiLogGroup),
        accessLogFormat: apigw.AccessLogFormat.jsonWithStandardFields(),
      },
      defaultCorsPreflightOptions: {
        allowOrigins: ['https://lab.invalid'],
        allowMethods: apigw.Cors.ALL_METHODS,
        allowHeaders: ['Content-Type', 'Authorization', 'X-Amz-Date', 'X-Api-Key'],
      },
    });

    const validator = this.restApi.addRequestValidator('BodyValidator', {
      requestValidatorName: 'body-and-params',
      validateRequestBody: true,
      validateRequestParameters: true,
    });

    const productModel = this.restApi.addModel('ProductModel', {
      contentType: 'application/json',
      modelName: 'ProductRequest',
      schema: {
        type: apigw.JsonSchemaType.OBJECT,
        required: ['name', 'price'],
        properties: {
          name: { type: apigw.JsonSchemaType.STRING },
          price: { type: apigw.JsonSchemaType.NUMBER },
          description: { type: apigw.JsonSchemaType.STRING },
        },
      },
    });

    const invoiceModel = this.restApi.addModel('InvoiceModel', {
      contentType: 'application/json',
      modelName: 'InvoiceRequest',
      schema: {
        type: apigw.JsonSchemaType.OBJECT,
        required: ['orderId', 'amount'],
        properties: {
          orderId: { type: apigw.JsonSchemaType.STRING },
          amount: { type: apigw.JsonSchemaType.NUMBER },
          currency: { type: apigw.JsonSchemaType.STRING },
        },
      },
    });

    const products = this.restApi.root.addResource('products');
    products.addMethod('GET', this.vpcIntegration(this.nlb, vpcLink, 8081), {
      apiKeyRequired: true,
      requestValidator: validator,
    });
    products.addMethod('POST', this.vpcIntegration(this.nlb, vpcLink, 8081), {
      apiKeyRequired: true,
      requestValidator: validator,
      requestModels: { 'application/json': productModel },
    });

    const audit = this.restApi.root.addResource('audit');
    audit.addMethod('GET', this.vpcIntegration(this.nlb, vpcLink, 8082), {
      apiKeyRequired: true,
      requestValidator: validator,
    });

    const invoices = this.restApi.root.addResource('invoices');
    invoices.addMethod('GET', this.vpcIntegration(this.nlb, vpcLink, 8083), {
      apiKeyRequired: true,
      requestValidator: validator,
    });
    invoices.addMethod('POST', this.vpcIntegration(this.nlb, vpcLink, 8083), {
      apiKeyRequired: true,
      requestValidator: validator,
      requestModels: { 'application/json': invoiceModel },
    });

    this.apiKey = this.restApi.addApiKey('LabApiKey', {
      apiKeyName: `${config.prefix}-api-key`,
      description: 'Advanced lab API key; value is generated by API Gateway and never committed',
    });
    const usagePlan = this.restApi.addUsagePlan('LabUsagePlan', {
      name: `${config.prefix}-usage-plan`,
      description: 'Advanced lab usage plan: daily quota and burst/rate throttles',
      throttle: { rateLimit: 25, burstLimit: 50 },
      quota: { limit: 1000, period: apigw.Period.DAY },
    });
    usagePlan.addApiKey(this.apiKey);
    usagePlan.addApiStage({ stage: this.restApi.deploymentStage });

    const albProducts = this.applicationTargetGroup('AlbProductsTargetGroup', 'cdk-adv-alb-products', props.services.products);
    const albAudit = this.applicationTargetGroup('AlbAuditTargetGroup', 'cdk-adv-alb-audit', props.services.audit);
    const albInvoices = this.applicationTargetGroup('AlbInvoicesTargetGroup', 'cdk-adv-alb-invoices', props.services.invoices);

    const listener = this.alb.addListener('HttpListener', {
      port: 80,
      protocol: elbv2.ApplicationProtocol.HTTP,
      defaultTargetGroups: [albProducts],
    });
    listener.addTargetGroups('AuditRule', {
      priority: 10,
      conditions: [elbv2.ListenerCondition.pathPatterns(['/audit', '/audit/*'])],
      targetGroups: [albAudit],
    });
    listener.addTargetGroups('InvoicesRule', {
      priority: 20,
      conditions: [elbv2.ListenerCondition.pathPatterns(['/invoices', '/invoices/*'])],
      targetGroups: [albInvoices],
    });

    new cdk.CfnOutput(this, 'ApiUrl', { value: this.restApi.url });
    new cdk.CfnOutput(this, 'ApiKeyId', { value: this.apiKey.keyId });
    new cdk.CfnOutput(this, 'AlbDnsName', { value: this.alb.loadBalancerDnsName });
    new cdk.CfnOutput(this, 'NlbDnsName', { value: this.nlb.loadBalancerDnsName });
    new cdk.CfnOutput(this, 'VpcLinkId', { value: vpcLink.vpcLinkId });
  }

  private vpcIntegration(
    nlb: elbv2.NetworkLoadBalancer,
    vpcLink: apigw.VpcLink,
    port: number,
  ): apigw.Integration {
    return new apigw.Integration({
      type: apigw.IntegrationType.HTTP_PROXY,
      integrationHttpMethod: 'ANY',
      uri: `http://${nlb.loadBalancerDnsName}:${port}`,
      options: {
        connectionType: apigw.ConnectionType.VPC_LINK,
        vpcLink,
        timeout: cdk.Duration.seconds(29),
      },
    });
  }

  private networkTargetGroup(
    id: string,
    targetGroupName: string,
    service: ecs.FargateService,
  ): elbv2.NetworkTargetGroup {
    const group = new elbv2.NetworkTargetGroup(this, id, {
      targetGroupName,
      vpc: this.vpc,
      port: 8080,
      protocol: elbv2.Protocol.TCP,
      targetType: elbv2.TargetType.IP,
      deregistrationDelay: cdk.Duration.seconds(30),
      healthCheck: {
        protocol: elbv2.Protocol.HTTP,
        path: '/health/ready',
        healthyThresholdCount: 2,
        unhealthyThresholdCount: 3,
        interval: cdk.Duration.seconds(30),
        timeout: cdk.Duration.seconds(5),
      },
    });
    group.addTarget(service);
    return group;
  }

  private applicationTargetGroup(
    id: string,
    targetGroupName: string,
    service: ecs.FargateService,
  ): elbv2.ApplicationTargetGroup {
    const group = new elbv2.ApplicationTargetGroup(this, id, {
      targetGroupName,
      vpc: this.vpc,
      port: 8080,
      protocol: elbv2.ApplicationProtocol.HTTP,
      targetType: elbv2.TargetType.IP,
      deregistrationDelay: cdk.Duration.seconds(30),
      healthCheck: {
        path: '/health/ready',
        protocol: elbv2.Protocol.HTTP,
        healthyThresholdCount: 2,
        unhealthyThresholdCount: 3,
        interval: cdk.Duration.seconds(30),
        timeout: cdk.Duration.seconds(5),
        healthyHttpCodes: '200',
      },
    });
    group.addTarget(service);
    return group;
  }
}
````

### File 14 — `05_INFRASTRUCTURE/aws-cdk-advanced/stacks/observability-stack.ts` — NEW (file 14 of 20 for optional reference 51A)

Purpose: ObservabilityStack: alarm SNS topic, dashboard, 17 alarms, X-Ray group/sampling rule and USD 25 monthly COST budget.

````ts
import * as cdk from 'aws-cdk-lib';
import * as budgets from 'aws-cdk-lib/aws-budgets';
import * as cloudwatch from 'aws-cdk-lib/aws-cloudwatch';
import * as actions from 'aws-cdk-lib/aws-cloudwatch-actions';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as elbv2 from 'aws-cdk-lib/aws-elasticloadbalancingv2';
import * as logs from 'aws-cdk-lib/aws-logs';
import * as sns from 'aws-cdk-lib/aws-sns';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import * as xray from 'aws-cdk-lib/aws-xray';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface ObservabilityStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
  readonly services: {
    readonly products: ecs.FargateService;
    readonly audit: ecs.FargateService;
    readonly invoices: ecs.FargateService;
  };
  readonly logGroups: {
    readonly products: logs.LogGroup;
    readonly audit: logs.LogGroup;
    readonly invoices: logs.LogGroup;
  };
  readonly tables: {
    readonly products: dynamodb.Table;
    readonly invoices: dynamodb.Table;
    readonly audit: dynamodb.Table;
  };
  readonly queues: {
    readonly invoice: sqs.Queue;
    readonly productEvents: sqs.Queue;
    readonly productFailure: sqs.Queue;
  };
  readonly dlqs: {
    readonly invoice: sqs.Queue;
    readonly productEvents: sqs.Queue;
    readonly productFailure: sqs.Queue;
  };
  readonly restApi: import('aws-cdk-lib/aws-apigateway').RestApi;
  readonly alb: elbv2.ApplicationLoadBalancer;
}

/**
 * Operational visibility stack: CloudWatch dashboard, alarms routed to an SNS
 * topic, X-Ray group/sampling rule and a monthly cost budget.
 */
export class ObservabilityStack extends cdk.Stack {
  public readonly dashboard: cloudwatch.Dashboard;
  public readonly alarmTopic: sns.Topic;
  public readonly alarms: cloudwatch.Alarm[];

  constructor(scope: Construct, id: string, props: ObservabilityStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.alarmTopic = new sns.Topic(this, 'AlarmTopic', {
      topicName: `${config.prefix}-alarms`,
      displayName: 'Advanced lab operational alarms',
      enforceSSL: true,
    });
    const alarmAction = new actions.SnsAction(this.alarmTopic);

    this.dashboard = new cloudwatch.Dashboard(this, 'LabDashboard', {
      dashboardName: `${config.prefix}-operations`,
    });

    this.dashboard.addWidgets(
      new cloudwatch.GraphWidget({
        title: 'ECS CPU utilization by service',
        left: [
          props.services.products.metricCpuUtilization(),
          props.services.audit.metricCpuUtilization(),
          props.services.invoices.metricCpuUtilization(),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'ECS memory utilization by service',
        left: [
          props.services.products.metricMemoryUtilization(),
          props.services.audit.metricMemoryUtilization(),
          props.services.invoices.metricMemoryUtilization(),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'Public ALB requests and 5xx',
        left: [
          props.alb.metrics.requestCount({ statistic: 'Sum' }),
          props.alb.metrics.httpCodeElb(elbv2.HttpCodeElb.ELB_5XX_COUNT, { statistic: 'Sum' }),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'API Gateway requests, 5xx and latency',
        left: [
          props.restApi.metricCount({ statistic: 'Sum' }),
          props.restApi.metricServerError({ statistic: 'Sum' }),
          props.restApi.metricLatency({ statistic: 'p95' }),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'DynamoDB consumed read capacity',
        left: [
          props.tables.products.metricConsumedReadCapacityUnits(),
          props.tables.invoices.metricConsumedReadCapacityUnits(),
          props.tables.audit.metricConsumedReadCapacityUnits(),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'SQS oldest message age',
        left: [
          props.queues.invoice.metricApproximateAgeOfOldestMessage({ statistic: 'Maximum' }),
          props.queues.productEvents.metricApproximateAgeOfOldestMessage({ statistic: 'Maximum' }),
          props.queues.productFailure.metricApproximateAgeOfOldestMessage({ statistic: 'Maximum' }),
        ],
        width: 12,
      }),
    );

    const alarmList: cloudwatch.Alarm[] = [];

    alarmList.push(
      this.createAlarm('Alb5xxAlarm', 'Public ALB 5xx responses', props.alb.metrics.httpCodeElb(
        elbv2.HttpCodeElb.ELB_5XX_COUNT,
        { statistic: 'Sum', period: cdk.Duration.minutes(5) },
      ), 5, cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD, 'ALB returned 5 or more 5xx responses in 5 minutes'),
    );
    alarmList.push(
      this.createAlarm('Api5xxAlarm', 'API Gateway 5xx responses', props.restApi.metricServerError(
        { statistic: 'Sum', period: cdk.Duration.minutes(5) },
      ), 5, cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD, 'API Gateway returned 5 or more 5xx responses in 5 minutes'),
    );

    const services: Array<[string, ecs.FargateService]> = [
      ['Products', props.services.products],
      ['Audit', props.services.audit],
      ['Invoices', props.services.invoices],
    ];
    for (const [label, service] of services) {
      alarmList.push(
        this.createAlarm(
          `${label}CpuAlarm`,
          `${label} ECS CPU high`,
          service.metricCpuUtilization({ period: cdk.Duration.minutes(5) }),
          80,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} service CPU utilization is at or above 80% for 2 periods`,
        ),
      );
      alarmList.push(
        this.createAlarm(
          `${label}MemoryAlarm`,
          `${label} ECS memory high`,
          service.metricMemoryUtilization({ period: cdk.Duration.minutes(5) }),
          85,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} service memory utilization is at or above 85% for 2 periods`,
        ),
      );
    }

    const tables: Array<[string, dynamodb.Table]> = [
      ['Products', props.tables.products],
      ['Invoices', props.tables.invoices],
      ['Audit', props.tables.audit],
    ];
    for (const [label, table] of tables) {
      const metrics = ['GetItem', 'PutItem', 'Query', 'Scan'].map((operation) =>
        table.metricThrottledRequestsForOperation(operation, {
          statistic: 'Sum',
          period: cdk.Duration.minutes(5),
          label: `${label} ${operation} throttles`,
        }),
      );
      const expression = new cloudwatch.MathExpression({
        expression: metrics.map((_, index) => `m${index}`).join(' + '),
        usingMetrics: Object.fromEntries(metrics.map((metric, index) => [`m${index}`, metric])),
        period: cdk.Duration.minutes(5),
        label: `${label} table throttled requests`,
      });
      alarmList.push(
        this.createAlarm(
          `${label}ThrottleAlarm`,
          `${label} DynamoDB throttles`,
          expression,
          1,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} DynamoDB table reported one or more throttled requests in 5 minutes`,
        ),
      );
    }

    const queues: Array<[string, sqs.Queue]> = [
      ['Invoice', props.queues.invoice],
      ['ProductEvents', props.queues.productEvents],
      ['ProductFailure', props.queues.productFailure],
    ];
    for (const [label, queue] of queues) {
      alarmList.push(
        this.createAlarm(
          `${label}AgeAlarm`,
          `${label} SQS oldest message age`,
          queue.metricApproximateAgeOfOldestMessage({ statistic: 'Maximum', period: cdk.Duration.minutes(5) }),
          300,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} queue oldest message is at or above 300 seconds`,
        ),
      );
    }

    const dlqs: Array<[string, sqs.Queue]> = [
      ['Invoice', props.dlqs.invoice],
      ['ProductEvents', props.dlqs.productEvents],
      ['ProductFailure', props.dlqs.productFailure],
    ];
    for (const [label, queue] of dlqs) {
      alarmList.push(
        this.createAlarm(
          `${label}DlqAlarm`,
          `${label} DLQ not empty`,
          queue.metricApproximateNumberOfMessagesVisible({ statistic: 'Maximum', period: cdk.Duration.minutes(5) }),
          1,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} dead-letter queue has one or more visible messages`,
        ),
      );
    }

    for (const alarm of alarmList) {
      alarm.addAlarmAction(alarmAction);
    }
    this.alarms = alarmList;

    new xray.CfnGroup(this, 'LabXRayGroup', {
      groupName: `${config.prefix}-svc`,
      filterExpression: `service("${config.prefix}-products-service") OR service("${config.prefix}-audit-service") OR service("${config.prefix}-invoices-service")`,
      insightsConfiguration: {
        insightsEnabled: true,
        notificationsEnabled: false,
      },
    });

    new xray.CfnSamplingRule(this, 'LabSamplingRule', {
      samplingRule: {
        ruleName: `${config.prefix}-default`,
        priority: 100,
        fixedRate: 0.05,
        reservoirSize: 1,
        host: '*',
        httpMethod: '*',
        urlPath: '*',
        serviceName: '*',
        serviceType: '*',
        resourceArn: '*',
        version: 1,
      },
    });

    new budgets.CfnBudget(this, 'LabMonthlyBudget', {
      budget: {
        budgetType: 'COST',
        timeUnit: 'MONTHLY',
        budgetLimit: {
          amount: 25,
          unit: 'USD',
        },
      },
    });
  }

  private createAlarm(
    id: string,
    alarmName: string,
    metric: cloudwatch.IMetric,
    threshold: number,
    comparison: cloudwatch.ComparisonOperator,
    description: string,
  ): cloudwatch.Alarm {
    const alarm = new cloudwatch.Alarm(this, id, {
      alarmName: `${this.stackName}-${id}`,
      alarmDescription: description,
      metric,
      threshold,
      evaluationPeriods: 2,
      comparisonOperator: comparison,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });
    return alarm;
  }
}
````

### File 15 — `05_INFRASTRUCTURE/aws-cdk-advanced/test/advanced-lab.test.js` — NEW (file 15 of 20 for optional reference 51A)

Purpose: 11 Node test-runner tests covering config, overrides, each stack, IAM wildcard allowlist, isolation/forbidden services and deterministic snapshot.

````js
'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const cdk = require('aws-cdk-lib');
const { Template } = require('aws-cdk-lib/assertions');
const { resolveAdvancedConfig } = require('../dist/stacks/advanced-config');
const { NetworkStack } = require('../dist/stacks/network-stack');
const { EcrStack } = require('../dist/stacks/ecr-stack');
const { DataStack } = require('../dist/stacks/data-stack');
const { ComputeStack } = require('../dist/stacks/compute-stack');
const { EdgeStack } = require('../dist/stacks/edge-stack');
const { ObservabilityStack } = require('../dist/stacks/observability-stack');

const SNAPSHOT_PATH = path.join(__dirname, '__snapshots__', 'advanced-lab.template.snapshot.json');

function buildStacks(envOverrides = {}) {
  const app = new cdk.App();
  const config = resolveAdvancedConfig({ CDK_ADV_ENV: 'aws-cdk-advanced', ...envOverrides });
  const network = new NetworkStack(app, `${config.stackPrefix}-Network`, { config });
  const ecr = new EcrStack(app, `${config.stackPrefix}-Ecr`, { config });
  const data = new DataStack(app, `${config.stackPrefix}-Data`, { config });
  const compute = new ComputeStack(app, `${config.stackPrefix}-Compute`, {
    config,
    vpc: network.vpc,
    serviceSecurityGroup: network.serviceSecurityGroup,
    repositories: ecr.repositories,
    productsTable: data.productsTable,
    invoicesTable: data.invoicesTable,
    auditTable: data.auditTable,
    invoiceBucket: data.invoiceBucket,
    invoiceQueue: data.invoiceQueue,
    invoiceDlq: data.invoiceDlq,
    productEventsQueue: data.productEventsQueue,
    productEventsDlq: data.productEventsDlq,
    productFailureQueue: data.productFailureQueue,
    productFailureDlq: data.productFailureDlq,
    productEventsTopic: data.productEventsTopic,
    productFailureTopic: data.productFailureTopic,
  });
  const edge = new EdgeStack(app, `${config.stackPrefix}-Edge`, {
    config,
    vpc: network.vpc,
    albSecurityGroup: network.albSecurityGroup,
    serviceSecurityGroup: network.serviceSecurityGroup,
    services: compute.services,
  });
  const observability = new ObservabilityStack(app, `${config.stackPrefix}-Observability`, {
    config,
    services: compute.services,
    logGroups: compute.logGroups,
    tables: {
      products: data.productsTable,
      invoices: data.invoicesTable,
      audit: data.auditTable,
    },
    queues: {
      invoice: data.invoiceQueue,
      productEvents: data.productEventsQueue,
      productFailure: data.productFailureQueue,
    },
    dlqs: {
      invoice: data.invoiceDlq,
      productEvents: data.productEventsDlq,
      productFailure: data.productFailureDlq,
    },
    restApi: edge.restApi,
    alb: edge.alb,
  });

  const stacks = { network, ecr, data, compute, edge, observability };
  const templates = {};
  for (const [name, stack] of Object.entries(stacks)) {
    templates[name] = Template.fromStack(stack).toJSON();
  }
  return { app, config, stacks, templates };
}

function resourcesByType(template, type) {
  return Object.entries(template.Resources)
    .filter(([, resource]) => resource.Type === type)
    .map(([logicalId, resource]) => ({ logicalId, ...resource }));
}

function onlyResource(template, type, predicate = () => true) {
  const matches = resourcesByType(template, type).filter(predicate);
  assert.equal(matches.length, 1, `expected exactly one ${type}, found ${matches.length}`);
  return matches[0];
}

function allResources(templates) {
  return Object.values(templates).flatMap((template) => Object.values(template.Resources));
}

function statements(templates) {
  const result = [];
  for (const template of Object.values(templates)) {
    for (const resource of Object.values(template.Resources)) {
      if (resource.Type === 'AWS::IAM::Policy') {
        for (const statement of resource.Properties.PolicyDocument.Statement) {
          result.push({ logicalId: resource.Properties.PolicyName, statement });
        }
      }
      if (resource.Type === 'AWS::IAM::Role') {
        for (const policy of resource.Properties.Policies || []) {
          for (const statement of policy.PolicyDocument.Statement) {
            result.push({ logicalId: `${resource.Properties.RoleName || 'role'} inline`, statement });
          }
        }
      }
    }
  }
  return result;
}

function asList(value) {
  if (value === undefined) return [];
  return Array.isArray(value) ? value : [value];
}

test('advanced config defaults, tags and fail-closed validation', () => {
  const config = resolveAdvancedConfig({});
  assert.equal(config.envName, 'aws-cdk-advanced');
  assert.equal(config.prefix, 'cdk-adv-aws-cdk-advanced');
  assert.equal(config.stackPrefix, 'EcomCdkAdv-aws-cdk-advanced');
  assert.equal(config.desiredCount, 1);
  assert.equal(config.maxCapacity, 4);
  assert.equal(config.tags['iac-owner'], 'cdk');
  assert.equal(config.tags.track, 'advanced-isolated');

  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_ENV: 'aws-cdk-lab' }), /CDK_ADV_ENV/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_ENV: 'prod' }), /CDK_ADV_ENV/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_IMAGE_TAG: 'bad tag!' }), /CDK_ADV_IMAGE_TAG/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_OAUTH_ISSUER_URI: 'http://localhost:8080' }), /CDK_ADV_OAUTH_ISSUER_URI/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_EXPIRY: '31-12-2026' }), /CDK_ADV_EXPIRY/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_DESIRED_COUNT: '4' }), /CDK_ADV_DESIRED_COUNT/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_DESIRED_COUNT: '3', CDK_ADV_MAX_CAPACITY: '2' }), /CDK_ADV_MAX_CAPACITY/);
});

test('overrides flow into image tag, issuer, tags and desired count without changing ownership', () => {
  const { templates, config } = buildStacks({
    CDK_ADV_IMAGE_TAG: 'sha-1234abcd',
    CDK_ADV_OAUTH_ISSUER_URI: 'https://auth.example.com/realms/ecommerce',
    CDK_ADV_EXPIRY: '2027-01-15',
    CDK_ADV_DESIRED_COUNT: '0',
    CDK_ADV_MAX_CAPACITY: '2',
  });
  assert.equal(config.imageTag, 'sha-1234abcd');
  assert.equal(config.desiredCount, 0);
  const services = resourcesByType(templates.compute, 'AWS::ECS::Service');
  assert.equal(services.length, 3);
  for (const service of services) {
    assert.equal(service.Properties.DesiredCount, 0);
  }
  assert.equal(resourcesByType(templates.compute, 'AWS::ApplicationAutoScaling::ScalableTarget').length, 0);
  const serialized = JSON.stringify(templates);
  assert.match(serialized, /sha-1234abcd/);
  assert.match(serialized, /https:\/\/auth\.example\.com\/realms\/ecommerce/);
  assert.match(serialized, /2027-01-15/);
  assert.match(serialized, /iac-owner/);
});

test('network stack is an isolated two-AZ VPC with PrivateLink, endpoints and narrow security groups', () => {
  const { templates } = buildStacks();
  const template = templates.network;

  const vpc = onlyResource(template, 'AWS::EC2::VPC');
  assert.equal(vpc.Properties.CidrBlock, '10.52.0.0/16');
  assert.equal(vpc.Properties.EnableDnsHostnames, true);
  assert.equal(vpc.Properties.EnableDnsSupport, true);

  assert.equal(resourcesByType(template, 'AWS::EC2::Subnet').length, 4);
  assert.equal(resourcesByType(template, 'AWS::EC2::NatGateway').length, 1);
  assert.equal(resourcesByType(template, 'AWS::EC2::InternetGateway').length, 1);
  assert.equal(resourcesByType(template, 'AWS::EC2::VPCEndpoint').length, 6);
  assert.equal(resourcesByType(template, 'AWS::EC2::FlowLog').length, 1);
  assert.equal(resourcesByType(template, 'AWS::EC2::SecurityGroup').length, 6);

  const endpoints = resourcesByType(template, 'AWS::EC2::VPCEndpoint');
  const gatewayEndpoints = endpoints.filter((endpoint) => endpoint.Properties.VpcEndpointType === 'Gateway');
  assert.equal(gatewayEndpoints.length, 2);
  const gatewayText = JSON.stringify(gatewayEndpoints.map((endpoint) => endpoint.Properties.ServiceName));
  assert.match(gatewayText, /dynamodb/);
  assert.match(gatewayText, /s3/);
  const interfaceEndpoints = endpoints.filter((endpoint) => endpoint.Properties.VpcEndpointType === 'Interface');
  assert.equal(interfaceEndpoints.length, 4);
  for (const endpoint of endpoints) {
    assert.ok(endpoint.Properties.VpcId);
  }

  const ingress = resourcesByType(template, 'AWS::EC2::SecurityGroupIngress');
  assert.equal(ingress.length, 1);
  const albSg = onlyResource(template, 'AWS::EC2::SecurityGroup', (resource) => resource.Properties.GroupName === 'cdk-adv-aws-cdk-advanced-alb-sg');
  assert.equal(albSg.Properties.SecurityGroupIngress[0].FromPort, 80);
  assert.equal(albSg.Properties.SecurityGroupIngress[0].CidrIp, '0.0.0.0/0');
  const serviceSg = onlyResource(template, 'AWS::EC2::SecurityGroup', (resource) => resource.Properties.GroupName === 'cdk-adv-aws-cdk-advanced-service-sg');
  const serviceIngress = serviceSg.Properties.SecurityGroupIngress;
  assert.ok(serviceIngress.some((rule) => rule.FromPort === 8080 && rule.CidrIp === '10.52.0.0/16'));
  assert.ok(serviceSg.Properties.SecurityGroupEgress.some((rule) => rule.FromPort === 443));
});

test('data stack provides DynamoDB patterns, S3 invoice events, SNS fan-out, filtered SQS and DLQs', () => {
  const { templates } = buildStacks();
  const template = templates.data;

  const tables = resourcesByType(template, 'AWS::DynamoDB::Table');
  assert.equal(tables.length, 3);
  const byName = Object.fromEntries(tables.map((table) => [table.Properties.TableName, table]));
  const products = byName['cdk-adv-aws-cdk-advanced-products'];
  const invoices = byName['cdk-adv-aws-cdk-advanced-invoices'];
  const audit = byName['cdk-adv-aws-cdk-advanced-audit'];

  assert.equal(products.Properties.BillingMode, 'PAY_PER_REQUEST');
  assert.equal(products.Properties.KeySchema.length, 2);
  assert.equal(products.Properties.GlobalSecondaryIndexes.length, 1);
  assert.equal(invoices.Properties.GlobalSecondaryIndexes.length, 2);
  assert.ok(audit.Properties.BillingMode === undefined || audit.Properties.BillingMode === 'PROVISIONED');
  assert.equal(audit.Properties.ProvisionedThroughput.ReadCapacityUnits, 5);
  assert.equal(audit.Properties.ProvisionedThroughput.WriteCapacityUnits, 5);
  for (const table of tables) {
    assert.equal(table.Properties.PointInTimeRecoverySpecification.PointInTimeRecoveryEnabled, true);
    assert.ok(table.Properties.StreamSpecification.StreamViewType);
    assert.equal(table.Properties.SSESpecification.SSEEnabled, true);
  }
  assert.equal(resourcesByType(template, 'AWS::ApplicationAutoScaling::ScalableTarget').length, 2);
  assert.equal(resourcesByType(template, 'AWS::ApplicationAutoScaling::ScalingPolicy').length, 2);

  const bucket = onlyResource(template, 'AWS::S3::Bucket');
  assert.equal(bucket.Properties.PublicAccessBlockConfiguration.BlockPublicAcls, true);
  assert.equal(bucket.Properties.PublicAccessBlockConfiguration.BlockPublicPolicy, true);
  assert.equal(bucket.Properties.PublicAccessBlockConfiguration.IgnorePublicAcls, true);
  assert.equal(bucket.Properties.PublicAccessBlockConfiguration.RestrictPublicBuckets, true);
  assert.equal(bucket.Properties.BucketEncryption.ServerSideEncryptionConfiguration[0].ServerSideEncryptionByDefault.SSEAlgorithm, 'AES256');
  assert.equal(bucket.Properties.VersioningConfiguration.Status, 'Enabled');
  assert.ok(bucket.Properties.LifecycleConfiguration.Rules.length >= 3);
  const notifications = resourcesByType(template, 'Custom::S3BucketNotifications');
  assert.equal(notifications.length, 1);
  assert.ok(notifications[0].Properties.NotificationConfiguration.QueueConfigurations.length >= 1);
  assert.equal(resourcesByType(template, 'Custom::S3AutoDeleteObjects').length, 1);
  assert.ok(bucket.Properties.CorsConfiguration.CorsRules.length >= 1);
  assert.equal(bucket.Properties.AccessControl, undefined);

  const queues = resourcesByType(template, 'AWS::SQS::Queue');
  assert.equal(queues.length, 6);
  for (const queue of queues) {
    assert.ok(String(queue.Properties.QueueName).startsWith('cdk-adv-aws-cdk-advanced-'));
    assert.equal(queue.Properties.SqsManagedSseEnabled, true);
  }
  const mainQueues = queues.filter((queue) => !String(queue.Properties.QueueName).endsWith('-dlq'));
  assert.equal(mainQueues.length, 3);
  for (const queue of mainQueues) {
    assert.ok(queue.Properties.RedrivePolicy);
  }

  const topics = resourcesByType(template, 'AWS::SNS::Topic');
  assert.equal(topics.length, 2);
  for (const topic of topics) {
    assert.ok(String(topic.Properties.TopicName).startsWith('cdk-adv-aws-cdk-advanced-'));
    assert.match(JSON.stringify(topic.Properties.KmsMasterKeyId), /alias\/aws\/sns/);
  }
  const subscriptions = resourcesByType(template, 'AWS::SNS::Subscription');
  assert.equal(subscriptions.length, 2);
  for (const subscription of subscriptions) {
    assert.ok(subscription.Properties.FilterPolicy);
    assert.ok(subscription.Properties.RedrivePolicy);
    assert.equal(subscription.Properties.RawMessageDelivery, true);
  }
  assert.equal(resourcesByType(template, 'AWS::SQS::QueuePolicy').length, 5);
});

test('ECR stack has three immutable scanned lifecycle-bounded repositories', () => {
  const { templates } = buildStacks();
  const repos = resourcesByType(templates.ecr, 'AWS::ECR::Repository');
  assert.equal(repos.length, 3);
  for (const repo of repos) {
    assert.ok(String(repo.Properties.RepositoryName).startsWith('cdk-adv-aws-cdk-advanced-'));
    assert.equal(repo.Properties.ImageTagMutability, 'IMMUTABLE');
    assert.equal(repo.Properties.ImageScanningConfiguration.ScanOnPush, true);
    assert.equal(repo.Properties.EmptyOnDelete, true);
    const lifecycle = typeof repo.Properties.LifecyclePolicy.LifecyclePolicyText === 'string'
      ? JSON.parse(repo.Properties.LifecyclePolicy.LifecyclePolicyText)
      : repo.Properties.LifecyclePolicy.LifecyclePolicyText;
    assert.equal(lifecycle.rules.length, 2);
  }
});

test('compute stack has one cluster, three Fargate services, X-Ray sidecars and scoped scaling', () => {
  const { templates } = buildStacks();
  const template = templates.compute;

  assert.equal(resourcesByType(template, 'AWS::ECS::Cluster').length, 1);
  const taskDefinitions = resourcesByType(template, 'AWS::ECS::TaskDefinition');
  assert.equal(taskDefinitions.length, 3);
  for (const taskDefinition of taskDefinitions) {
    const containers = taskDefinition.Properties.ContainerDefinitions;
    assert.equal(containers.length, 2);
    const app = containers.find((container) => container.Name !== 'xray-daemon');
    const xray = containers.find((container) => container.Name === 'xray-daemon');
    assert.ok(app);
    assert.ok(xray);
    assert.match(JSON.stringify(xray.Image), /xray\/aws-xray-daemon/);
    assert.ok(app.Environment.some((entry) => entry.Name === 'AWS_XRAY_DAEMON_ADDRESS' && entry.Value === '127.0.0.1:2000'));
    assert.ok(app.Environment.some((entry) => entry.Name === 'ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED' && entry.Value === 'false'));
    assert.equal(app.PortMappings[0].ContainerPort, 8080);
    assert.equal(app.User, '10001');
  }
  const productsTask = taskDefinitions.find((taskDefinition) => String(taskDefinition.Properties.Family).endsWith('-products'));
  const productsEnv = Object.fromEntries(productsTask.Properties.ContainerDefinitions
    .find((container) => container.Name !== 'xray-daemon').Environment.map((entry) => [entry.Name, entry.Value]));
  assert.equal(productsEnv.CATALOG_TABLE_NAME.Ref !== undefined || productsEnv.CATALOG_TABLE_NAME['Fn::ImportValue'] !== undefined, true);
  assert.equal(productsEnv.CATALOG_AUTO_CREATE_TABLE, 'false');
  assert.match(JSON.stringify(productsEnv.PRODUCT_EVENTS_TOPIC_ARN), /ImportValue/);

  const services = resourcesByType(template, 'AWS::ECS::Service');
  assert.equal(services.length, 3);
  for (const service of services) {
    assert.equal(service.Properties.DesiredCount, 1);
    assert.equal(service.Properties.DeploymentConfiguration.MinimumHealthyPercent, 0);
    assert.equal(service.Properties.DeploymentConfiguration.MaximumPercent, 100);
    assert.equal(service.Properties.DeploymentConfiguration.DeploymentCircuitBreaker.Rollback, true);
    assert.equal(service.Properties.NetworkConfiguration.AwsvpcConfiguration.AssignPublicIp, 'DISABLED');
  }
  assert.equal(resourcesByType(template, 'AWS::ApplicationAutoScaling::ScalableTarget').length, 3);
  assert.equal(resourcesByType(template, 'AWS::ApplicationAutoScaling::ScalingPolicy').length, 6);
  assert.equal(resourcesByType(template, 'AWS::IAM::Role').length, 6);
  assert.equal(resourcesByType(template, 'AWS::Logs::LogGroup').length, 3);
});

test('edge stack provides public ALB, internal NLB, VPC Link, API Gateway validation, plans and access logs', () => {
  const { templates } = buildStacks();
  const template = templates.edge;

  assert.equal(resourcesByType(template, 'AWS::ElasticLoadBalancingV2::LoadBalancer').length, 2);
  const loadBalancers = resourcesByType(template, 'AWS::ElasticLoadBalancingV2::LoadBalancer');
  const alb = loadBalancers.find((lb) => lb.Properties.Type === 'application');
  const nlb = loadBalancers.find((lb) => lb.Properties.Type === 'network');
  assert.equal(alb.Properties.Scheme, 'internet-facing');
  assert.equal(nlb.Properties.Scheme, 'internal');
  assert.equal(alb.Properties.Name, 'cdk-adv-aws-cdk-advanced-alb');
  assert.equal(nlb.Properties.Name, 'cdk-adv-aws-cdk-advanced-nlb');
  assert.equal(resourcesByType(template, 'AWS::ElasticLoadBalancingV2::TargetGroup').length, 6);
  assert.equal(resourcesByType(template, 'AWS::ElasticLoadBalancingV2::Listener').length, 4);
  assert.equal(resourcesByType(template, 'AWS::ElasticLoadBalancingV2::ListenerRule').length, 2);
  for (const targetGroup of resourcesByType(template, 'AWS::ElasticLoadBalancingV2::TargetGroup')) {
    assert.equal(targetGroup.Properties.HealthCheckPath, '/health/ready');
    assert.equal(targetGroup.Properties.TargetType, 'ip');
  }

  const api = onlyResource(template, 'AWS::ApiGateway::RestApi');
  assert.equal(api.Properties.Name, 'cdk-adv-aws-cdk-advanced-api');
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::VpcLink').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::RequestValidator').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::Model').length, 2);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan')[0].Properties.UsagePlanName, 'cdk-adv-aws-cdk-advanced-usage-plan');
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan')[0].Properties.Quota.Limit, 1000);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan')[0].Properties.Throttle.RateLimit, 25);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan')[0].Properties.Throttle.BurstLimit, 50);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::ApiKey').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::ApiKey')[0].Properties.Name, 'cdk-adv-aws-cdk-advanced-api-key');
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::VpcLink')[0].Properties.Name, 'cdk-adv-aws-cdk-advanced-vpclink');
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlanKey').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::Account').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::Stage').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::Method').length, 9);
  assert.equal(resourcesByType(template, 'AWS::Logs::LogGroup').length, 1);

  const methods = resourcesByType(template, 'AWS::ApiGateway::Method');
  const postMethods = methods.filter((method) => method.Properties.HttpMethod === 'POST');
  assert.equal(postMethods.length, 2);
  for (const method of postMethods) {
    assert.ok(method.Properties.RequestModels);
    assert.ok(method.Properties.RequestValidatorId);
  }
  for (const method of methods.filter((entry) => entry.Properties.HttpMethod !== 'OPTIONS')) {
    assert.equal(method.Properties.ApiKeyRequired, true);
    const integration = method.Properties.Integration;
    assert.equal(integration.Type, 'HTTP_PROXY');
    assert.equal(integration.ConnectionType, 'VPC_LINK');
    assert.ok((typeof integration.Uri === 'string' && integration.Uri.includes('.elb.amazonaws.com')) || integration.Uri['Fn::Join']);
  }
  const stage = onlyResource(template, 'AWS::ApiGateway::Stage');
  assert.ok(stage.Properties.AccessLogSetting);
  assert.equal(stage.Properties.TracingEnabled, true);
  assert.equal(stage.Properties.MethodSettings[0].MetricsEnabled, true);
});

test('observability stack has dashboard, alarms, SNS routing, X-Ray and budget', () => {
  const { templates } = buildStacks();
  const template = templates.observability;

  assert.equal(resourcesByType(template, 'AWS::CloudWatch::Dashboard').length, 1);
  const alarms = resourcesByType(template, 'AWS::CloudWatch::Alarm');
  assert.equal(alarms.length, 17);
  for (const alarm of alarms) {
    assert.ok(alarm.Properties.AlarmActions.length >= 1);
    assert.equal(alarm.Properties.EvaluationPeriods, 2);
    assert.match(alarm.Properties.AlarmName, /^EcomCdkAdv-aws-cdk-advanced-Observability-/);
  }
  const topic = onlyResource(template, 'AWS::SNS::Topic');
  assert.equal(topic.Properties.TopicName, 'cdk-adv-aws-cdk-advanced-alarms');
  assert.equal(resourcesByType(template, 'AWS::XRay::Group').length, 1);
  assert.equal(resourcesByType(template, 'AWS::XRay::Group')[0].Properties.GroupName, 'cdk-adv-aws-cdk-advanced-svc');
  assert.equal(resourcesByType(template, 'AWS::XRay::SamplingRule').length, 1);
  assert.equal(resourcesByType(template, 'AWS::Budgets::Budget').length, 1);
  const budget = resourcesByType(template, 'AWS::Budgets::Budget')[0];
  assert.equal(budget.Properties.Budget.BudgetType, 'COST');
  assert.equal(budget.Properties.Budget.BudgetLimit.Amount, 25);
});

test('IAM uses explicit scoped actions; only documented AWS APIs use wildcard resources', () => {
  const { templates } = buildStacks();
  const allowedWildcardActions = new Set([
    'ecr:GetAuthorizationToken',
    'xray:PutTraceSegments',
    'xray:PutTelemetryRecords',
    'xray:GetSamplingRules',
    'xray:GetSamplingTargets',
  ]);
  const found = new Set();
  for (const { logicalId, statement } of statements(templates)) {
    const actions = asList(statement.Action);
    const resources = asList(statement.Resource);
    assert.ok(!actions.includes('*'), `statement ${logicalId} must not use Action "*"`);
    if (resources.includes('*')) {
      for (const action of actions) {
        assert.ok(allowedWildcardActions.has(action), `unexpected wildcard resource for ${action} in ${logicalId}`);
        found.add(action);
      }
    }
    for (const resource of resources) {
      if (typeof resource === 'string' && resource !== '*' && resource.includes('*')) {
        assert.ok(
          resource.endsWith('/*') || resource.endsWith('/index/*'),
          `wildcard resource must be a scoped ARN suffix in ${logicalId}: ${resource}`,
        );
      }
    }
  }
  assert.ok(found.has('ecr:GetAuthorizationToken'));
  assert.ok(found.has('xray:PutTraceSegments'));

  const managed = [];
  for (const template of Object.values(templates)) {
    for (const resource of resourcesByType(template, 'AWS::IAM::Role')) {
      for (const arn of resource.Properties.ManagedPolicyArns || []) {
        managed.push(JSON.stringify(arn));
      }
    }
  }
  assert.equal(managed.length, 3);
  assert.ok(managed.some((arn) => arn.includes('AmazonAPIGatewayPushToCloudWatchLogs')));
  assert.ok(managed.filter((arn) => arn.includes('AWSLambdaBasicExecutionRole')).length === 2);
});

test('all resources stay isolated: required tags, prefix, no Terraform/cross-track or forbidden services', () => {
  const { templates } = buildStacks();
  const serialized = JSON.stringify(templates);
  assert.doesNotMatch(serialized, /terraform/i);
  assert.doesNotMatch(serialized, /cdk-aws-cdk-lab/);
  assert.doesNotMatch(serialized, /EcomCdkLab-/);
  assert.doesNotMatch(serialized, /(^|[^a-z])tf-/);

  const forbiddenTypes = new Set([
    'AWS::CloudFormation::Stack',
    'AWS::CloudFront::Distribution',
    'AWS::ElastiCache::CacheCluster',
    'AWS::KMS::Key',
    'AWS::MSK::Cluster',
    'AWS::OpenSearchService::Domain',
    'AWS::RDS::DBInstance',
    'AWS::SecretsManager::Secret',
  ]);
  for (const resource of allResources(templates)) {
    assert.ok(!forbiddenTypes.has(resource.Type), `forbidden resource type ${resource.Type}`);
    if (resource.Properties && resource.Properties.Tags) {
      const tags = Object.fromEntries(resource.Properties.Tags.map((tag) => [tag.Key, tag.Value]));
      assert.equal(tags['iac-owner'], 'cdk', `missing iac-owner tag on ${resource.Type}`);
      assert.equal(tags['env'], 'aws-cdk-advanced');
      assert.equal(tags.track, 'advanced-isolated');
      assert.ok(!String(tags.expiry || '').startsWith('tf-'));
    }
  }
  for (const template of Object.values(templates)) {
    const imports = JSON.stringify(template).match(/"Fn::ImportValue":"([^"]+)"/g) || [];
    for (const entry of imports) {
      assert.match(entry, /EcomCdkAdv-aws-cdk-advanced-/);
    }
  }
});

test('snapshot matches committed multi-stack CloudFormation template projection', () => {
  const { templates } = buildStacks();
  const serialized = JSON.stringify(templates, null, 2) + '\n';
  if (process.env.UPDATE_SNAPSHOT === '1') {
    fs.writeFileSync(SNAPSHOT_PATH, serialized, 'utf8');
  }
  assert.ok(fs.existsSync(SNAPSHOT_PATH), 'snapshot file must exist; run npm run snapshot:update');
  const expected = fs.readFileSync(SNAPSHOT_PATH, 'utf8');
  assert.equal(serialized, expected, 'synthesized multi-stack template snapshot changed');
});
````

### File 16 — `05_INFRASTRUCTURE/aws-cdk-advanced/test/__snapshots__/advanced-lab.template.snapshot.json` — NEW (file 16 of 20 for optional reference 51A)

Purpose: Committed deterministic projection of all six synthesized CloudFormation templates (169 resources across 56 types; 10,436 lines, embedded exactly as required).

````json
{
  "network": {
    "Resources": {
      "AdvancedVpc7A5DD947": {
        "Type": "AWS::EC2::VPC",
        "Properties": {
          "CidrBlock": "10.52.0.0/16",
          "EnableDnsHostnames": true,
          "EnableDnsSupport": true,
          "InstanceTenancy": "default",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet1Subnet2DF0EDEB": {
        "Type": "AWS::EC2::Subnet",
        "Properties": {
          "AvailabilityZone": {
            "Fn::Select": [
              0,
              {
                "Fn::GetAZs": ""
              }
            ]
          },
          "CidrBlock": "10.52.0.0/24",
          "MapPublicIpOnLaunch": false,
          "Tags": [
            {
              "Key": "aws-cdk:subnet-name",
              "Value": "cdk-adv-aws-cdk-advanced-public"
            },
            {
              "Key": "aws-cdk:subnet-type",
              "Value": "Public"
            },
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-publicSubnet1"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet1RouteTable1DCF94CE": {
        "Type": "AWS::EC2::RouteTable",
        "Properties": {
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-publicSubnet1"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet1RouteTableAssociation5F1A41EB": {
        "Type": "AWS::EC2::SubnetRouteTableAssociation",
        "Properties": {
          "RouteTableId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet1RouteTable1DCF94CE"
          },
          "SubnetId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet1Subnet2DF0EDEB"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet1DefaultRouteF745742A": {
        "Type": "AWS::EC2::Route",
        "Properties": {
          "DestinationCidrBlock": "0.0.0.0/0",
          "GatewayId": {
            "Ref": "AdvancedVpcIGWB9C60A18"
          },
          "RouteTableId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet1RouteTable1DCF94CE"
          }
        },
        "DependsOn": [
          "AdvancedVpcVPCGWF374C88A"
        ]
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet1EIP7BD5857D": {
        "Type": "AWS::EC2::EIP",
        "Properties": {
          "Domain": "vpc",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-publicSubnet1"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet1NATGateway9D6E2E9C": {
        "Type": "AWS::EC2::NatGateway",
        "Properties": {
          "AllocationId": {
            "Fn::GetAtt": [
              "AdvancedVpccdkadvawscdkadvancedpublicSubnet1EIP7BD5857D",
              "AllocationId"
            ]
          },
          "SubnetId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet1Subnet2DF0EDEB"
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-publicSubnet1"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "DependsOn": [
          "AdvancedVpccdkadvawscdkadvancedpublicSubnet1DefaultRouteF745742A",
          "AdvancedVpccdkadvawscdkadvancedpublicSubnet1RouteTableAssociation5F1A41EB"
        ]
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet2Subnet7A3ACF30": {
        "Type": "AWS::EC2::Subnet",
        "Properties": {
          "AvailabilityZone": {
            "Fn::Select": [
              1,
              {
                "Fn::GetAZs": ""
              }
            ]
          },
          "CidrBlock": "10.52.1.0/24",
          "MapPublicIpOnLaunch": false,
          "Tags": [
            {
              "Key": "aws-cdk:subnet-name",
              "Value": "cdk-adv-aws-cdk-advanced-public"
            },
            {
              "Key": "aws-cdk:subnet-type",
              "Value": "Public"
            },
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-publicSubnet2"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet2RouteTable22769041": {
        "Type": "AWS::EC2::RouteTable",
        "Properties": {
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-publicSubnet2"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet2RouteTableAssociation9AC2EAB5": {
        "Type": "AWS::EC2::SubnetRouteTableAssociation",
        "Properties": {
          "RouteTableId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet2RouteTable22769041"
          },
          "SubnetId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet2Subnet7A3ACF30"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedpublicSubnet2DefaultRoute9829F319": {
        "Type": "AWS::EC2::Route",
        "Properties": {
          "DestinationCidrBlock": "0.0.0.0/0",
          "GatewayId": {
            "Ref": "AdvancedVpcIGWB9C60A18"
          },
          "RouteTableId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet2RouteTable22769041"
          }
        },
        "DependsOn": [
          "AdvancedVpcVPCGWF374C88A"
        ]
      },
      "AdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925": {
        "Type": "AWS::EC2::Subnet",
        "Properties": {
          "AvailabilityZone": {
            "Fn::Select": [
              0,
              {
                "Fn::GetAZs": ""
              }
            ]
          },
          "CidrBlock": "10.52.2.0/24",
          "MapPublicIpOnLaunch": false,
          "Tags": [
            {
              "Key": "aws-cdk:subnet-name",
              "Value": "cdk-adv-aws-cdk-advanced-private"
            },
            {
              "Key": "aws-cdk:subnet-type",
              "Value": "Private"
            },
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-privateSubnet1"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedprivateSubnet1RouteTableA36701FD": {
        "Type": "AWS::EC2::RouteTable",
        "Properties": {
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-privateSubnet1"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedprivateSubnet1RouteTableAssociation1AAC7474": {
        "Type": "AWS::EC2::SubnetRouteTableAssociation",
        "Properties": {
          "RouteTableId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1RouteTableA36701FD"
          },
          "SubnetId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedprivateSubnet1DefaultRoute481F8ACA": {
        "Type": "AWS::EC2::Route",
        "Properties": {
          "DestinationCidrBlock": "0.0.0.0/0",
          "NatGatewayId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet1NATGateway9D6E2E9C"
          },
          "RouteTableId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1RouteTableA36701FD"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB": {
        "Type": "AWS::EC2::Subnet",
        "Properties": {
          "AvailabilityZone": {
            "Fn::Select": [
              1,
              {
                "Fn::GetAZs": ""
              }
            ]
          },
          "CidrBlock": "10.52.3.0/24",
          "MapPublicIpOnLaunch": false,
          "Tags": [
            {
              "Key": "aws-cdk:subnet-name",
              "Value": "cdk-adv-aws-cdk-advanced-private"
            },
            {
              "Key": "aws-cdk:subnet-type",
              "Value": "Private"
            },
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-privateSubnet2"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedprivateSubnet2RouteTable9CE42733": {
        "Type": "AWS::EC2::RouteTable",
        "Properties": {
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/cdk-adv-aws-cdk-advanced-privateSubnet2"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedprivateSubnet2RouteTableAssociation5067611A": {
        "Type": "AWS::EC2::SubnetRouteTableAssociation",
        "Properties": {
          "RouteTableId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2RouteTable9CE42733"
          },
          "SubnetId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB"
          }
        }
      },
      "AdvancedVpccdkadvawscdkadvancedprivateSubnet2DefaultRouteFF9FA81D": {
        "Type": "AWS::EC2::Route",
        "Properties": {
          "DestinationCidrBlock": "0.0.0.0/0",
          "NatGatewayId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet1NATGateway9D6E2E9C"
          },
          "RouteTableId": {
            "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2RouteTable9CE42733"
          }
        }
      },
      "AdvancedVpcIGWB9C60A18": {
        "Type": "AWS::EC2::InternetGateway",
        "Properties": {
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "AdvancedVpcVPCGWF374C88A": {
        "Type": "AWS::EC2::VPCGatewayAttachment",
        "Properties": {
          "InternetGatewayId": {
            "Ref": "AdvancedVpcIGWB9C60A18"
          },
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcDynamoDbGatewayEndpoint02AC90A2": {
        "Type": "AWS::EC2::VPCEndpoint",
        "Properties": {
          "RouteTableIds": [
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1RouteTableA36701FD"
            },
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2RouteTable9CE42733"
            }
          ],
          "ServiceName": {
            "Fn::Join": [
              "",
              [
                "com.amazonaws.",
                {
                  "Ref": "AWS::Region"
                },
                ".dynamodb"
              ]
            ]
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcEndpointType": "Gateway",
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcS3GatewayEndpoint844AD0E8": {
        "Type": "AWS::EC2::VPCEndpoint",
        "Properties": {
          "RouteTableIds": [
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1RouteTableA36701FD"
            },
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2RouteTable9CE42733"
            }
          ],
          "ServiceName": {
            "Fn::Join": [
              "",
              [
                "com.amazonaws.",
                {
                  "Ref": "AWS::Region"
                },
                ".s3"
              ]
            ]
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcEndpointType": "Gateway",
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcEcrApiEndpointSecurityGroupBB40DE74": {
        "Type": "AWS::EC2::SecurityGroup",
        "Properties": {
          "GroupDescription": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/EcrApiEndpoint/SecurityGroup",
          "SecurityGroupEgress": [
            {
              "CidrIp": "0.0.0.0/0",
              "Description": "Allow all outbound traffic by default",
              "IpProtocol": "-1"
            }
          ],
          "SecurityGroupIngress": [
            {
              "CidrIp": {
                "Fn::GetAtt": [
                  "AdvancedVpc7A5DD947",
                  "CidrBlock"
                ]
              },
              "Description": {
                "Fn::Join": [
                  "",
                  [
                    "from ",
                    {
                      "Fn::GetAtt": [
                        "AdvancedVpc7A5DD947",
                        "CidrBlock"
                      ]
                    },
                    ":443"
                  ]
                ]
              },
              "FromPort": 443,
              "IpProtocol": "tcp",
              "ToPort": 443
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcEcrApiEndpoint7BC2266F": {
        "Type": "AWS::EC2::VPCEndpoint",
        "Properties": {
          "PrivateDnsEnabled": true,
          "SecurityGroupIds": [
            {
              "Fn::GetAtt": [
                "AdvancedVpcEcrApiEndpointSecurityGroupBB40DE74",
                "GroupId"
              ]
            }
          ],
          "ServiceName": {
            "Fn::Join": [
              "",
              [
                "com.amazonaws.",
                {
                  "Ref": "AWS::Region"
                },
                ".ecr.api"
              ]
            ]
          },
          "SubnetIds": [
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925"
            },
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB"
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcEndpointType": "Interface",
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcEcrDockerEndpointSecurityGroup5EBE64D9": {
        "Type": "AWS::EC2::SecurityGroup",
        "Properties": {
          "GroupDescription": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/EcrDockerEndpoint/SecurityGroup",
          "SecurityGroupEgress": [
            {
              "CidrIp": "0.0.0.0/0",
              "Description": "Allow all outbound traffic by default",
              "IpProtocol": "-1"
            }
          ],
          "SecurityGroupIngress": [
            {
              "CidrIp": {
                "Fn::GetAtt": [
                  "AdvancedVpc7A5DD947",
                  "CidrBlock"
                ]
              },
              "Description": {
                "Fn::Join": [
                  "",
                  [
                    "from ",
                    {
                      "Fn::GetAtt": [
                        "AdvancedVpc7A5DD947",
                        "CidrBlock"
                      ]
                    },
                    ":443"
                  ]
                ]
              },
              "FromPort": 443,
              "IpProtocol": "tcp",
              "ToPort": 443
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcEcrDockerEndpoint95A7A834": {
        "Type": "AWS::EC2::VPCEndpoint",
        "Properties": {
          "PrivateDnsEnabled": true,
          "SecurityGroupIds": [
            {
              "Fn::GetAtt": [
                "AdvancedVpcEcrDockerEndpointSecurityGroup5EBE64D9",
                "GroupId"
              ]
            }
          ],
          "ServiceName": {
            "Fn::Join": [
              "",
              [
                "com.amazonaws.",
                {
                  "Ref": "AWS::Region"
                },
                ".ecr.dkr"
              ]
            ]
          },
          "SubnetIds": [
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925"
            },
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB"
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcEndpointType": "Interface",
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcCloudWatchLogsEndpointSecurityGroupD6B70F2F": {
        "Type": "AWS::EC2::SecurityGroup",
        "Properties": {
          "GroupDescription": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/CloudWatchLogsEndpoint/SecurityGroup",
          "SecurityGroupEgress": [
            {
              "CidrIp": "0.0.0.0/0",
              "Description": "Allow all outbound traffic by default",
              "IpProtocol": "-1"
            }
          ],
          "SecurityGroupIngress": [
            {
              "CidrIp": {
                "Fn::GetAtt": [
                  "AdvancedVpc7A5DD947",
                  "CidrBlock"
                ]
              },
              "Description": {
                "Fn::Join": [
                  "",
                  [
                    "from ",
                    {
                      "Fn::GetAtt": [
                        "AdvancedVpc7A5DD947",
                        "CidrBlock"
                      ]
                    },
                    ":443"
                  ]
                ]
              },
              "FromPort": 443,
              "IpProtocol": "tcp",
              "ToPort": 443
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcCloudWatchLogsEndpoint42382E04": {
        "Type": "AWS::EC2::VPCEndpoint",
        "Properties": {
          "PrivateDnsEnabled": true,
          "SecurityGroupIds": [
            {
              "Fn::GetAtt": [
                "AdvancedVpcCloudWatchLogsEndpointSecurityGroupD6B70F2F",
                "GroupId"
              ]
            }
          ],
          "ServiceName": {
            "Fn::Join": [
              "",
              [
                "com.amazonaws.",
                {
                  "Ref": "AWS::Region"
                },
                ".logs"
              ]
            ]
          },
          "SubnetIds": [
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925"
            },
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB"
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcEndpointType": "Interface",
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcStsEndpointSecurityGroup1A80678A": {
        "Type": "AWS::EC2::SecurityGroup",
        "Properties": {
          "GroupDescription": "EcomCdkAdv-aws-cdk-advanced-Network/AdvancedVpc/StsEndpoint/SecurityGroup",
          "SecurityGroupEgress": [
            {
              "CidrIp": "0.0.0.0/0",
              "Description": "Allow all outbound traffic by default",
              "IpProtocol": "-1"
            }
          ],
          "SecurityGroupIngress": [
            {
              "CidrIp": {
                "Fn::GetAtt": [
                  "AdvancedVpc7A5DD947",
                  "CidrBlock"
                ]
              },
              "Description": {
                "Fn::Join": [
                  "",
                  [
                    "from ",
                    {
                      "Fn::GetAtt": [
                        "AdvancedVpc7A5DD947",
                        "CidrBlock"
                      ]
                    },
                    ":443"
                  ]
                ]
              },
              "FromPort": 443,
              "IpProtocol": "tcp",
              "ToPort": 443
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AdvancedVpcStsEndpoint91BD0102": {
        "Type": "AWS::EC2::VPCEndpoint",
        "Properties": {
          "PrivateDnsEnabled": true,
          "SecurityGroupIds": [
            {
              "Fn::GetAtt": [
                "AdvancedVpcStsEndpointSecurityGroup1A80678A",
                "GroupId"
              ]
            }
          ],
          "ServiceName": {
            "Fn::Join": [
              "",
              [
                "com.amazonaws.",
                {
                  "Ref": "AWS::Region"
                },
                ".sts"
              ]
            ]
          },
          "SubnetIds": [
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925"
            },
            {
              "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB"
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "cdk-adv-aws-cdk-advanced-vpc"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcEndpointType": "Interface",
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "VpcFlowLogGroup86559C69": {
        "Type": "AWS::Logs::LogGroup",
        "Properties": {
          "LogGroupName": "/aws/vpc/cdk-adv-aws-cdk-advanced/flow-logs",
          "RetentionInDays": 7,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "VpcFlowLogIAMRoleB4DCB624": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "vpc-flow-logs.amazonaws.com"
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/VpcFlowLog"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "VpcFlowLogIAMRoleDefaultPolicy7533133B": {
        "Type": "AWS::IAM::Policy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": [
                  "logs:CreateLogStream",
                  "logs:PutLogEvents",
                  "logs:DescribeLogStreams"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::GetAtt": [
                    "VpcFlowLogGroup86559C69",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "PolicyName": "VpcFlowLogIAMRoleDefaultPolicy7533133B",
          "Roles": [
            {
              "Ref": "VpcFlowLogIAMRoleB4DCB624"
            }
          ]
        }
      },
      "VpcFlowLogF72230C7": {
        "Type": "AWS::EC2::FlowLog",
        "Properties": {
          "DeliverLogsPermissionArn": {
            "Fn::GetAtt": [
              "VpcFlowLogIAMRoleB4DCB624",
              "Arn"
            ]
          },
          "LogDestinationType": "cloud-watch-logs",
          "LogGroupName": {
            "Ref": "VpcFlowLogGroup86559C69"
          },
          "ResourceId": {
            "Ref": "AdvancedVpc7A5DD947"
          },
          "ResourceType": "VPC",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "Name",
              "Value": "EcomCdkAdv-aws-cdk-advanced-Network/VpcFlowLog"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TrafficType": "ALL"
        }
      },
      "AlbSecurityGroup86A59E99": {
        "Type": "AWS::EC2::SecurityGroup",
        "Properties": {
          "GroupDescription": "Advanced lab public ALB: HTTP 80 ingress only; egress only to service port 8080",
          "GroupName": "cdk-adv-aws-cdk-advanced-alb-sg",
          "SecurityGroupIngress": [
            {
              "CidrIp": "0.0.0.0/0",
              "Description": "Lab HTTP listener on port 80 (synthetic lab only; TLS/WAF are separate optional extensions)",
              "FromPort": 80,
              "IpProtocol": "tcp",
              "ToPort": 80
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "AlbSecurityGrouptoEcomCdkAdvawscdkadvancedNetworkServiceSecurityGroup1C6965C380807FA75A03": {
        "Type": "AWS::EC2::SecurityGroupEgress",
        "Properties": {
          "Description": "ALB to service targets only",
          "DestinationSecurityGroupId": {
            "Fn::GetAtt": [
              "ServiceSecurityGroup61DE1A49",
              "GroupId"
            ]
          },
          "FromPort": 8080,
          "GroupId": {
            "Fn::GetAtt": [
              "AlbSecurityGroup86A59E99",
              "GroupId"
            ]
          },
          "IpProtocol": "tcp",
          "ToPort": 8080
        }
      },
      "ServiceSecurityGroup61DE1A49": {
        "Type": "AWS::EC2::SecurityGroup",
        "Properties": {
          "GroupDescription": "Advanced lab services: ingress only from the ALB and VPC-local NLB/API Gateway paths; HTTPS and DNS egress",
          "GroupName": "cdk-adv-aws-cdk-advanced-service-sg",
          "SecurityGroupEgress": [
            {
              "CidrIp": "0.0.0.0/0",
              "Description": "HTTPS to AWS APIs through the NAT gateway or interface endpoints",
              "FromPort": 443,
              "IpProtocol": "tcp",
              "ToPort": 443
            },
            {
              "CidrIp": "10.52.0.0/16",
              "Description": "DNS UDP to the VPC resolver",
              "FromPort": 53,
              "IpProtocol": "udp",
              "ToPort": 53
            },
            {
              "CidrIp": "10.52.0.0/16",
              "Description": "DNS TCP to the VPC resolver",
              "FromPort": 53,
              "IpProtocol": "tcp",
              "ToPort": 53
            }
          ],
          "SecurityGroupIngress": [
            {
              "CidrIp": "10.52.0.0/16",
              "Description": "VPC-local traffic from the internal NLB/API Gateway path and target health checks",
              "FromPort": 8080,
              "IpProtocol": "tcp",
              "ToPort": 8080
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VpcId": {
            "Ref": "AdvancedVpc7A5DD947"
          }
        }
      },
      "ServiceSecurityGroupfromEcomCdkAdvawscdkadvancedNetworkAlbSecurityGroup404AFC37808039875A54": {
        "Type": "AWS::EC2::SecurityGroupIngress",
        "Properties": {
          "Description": "Application traffic from the public ALB only",
          "FromPort": 8080,
          "GroupId": {
            "Fn::GetAtt": [
              "ServiceSecurityGroup61DE1A49",
              "GroupId"
            ]
          },
          "IpProtocol": "tcp",
          "SourceSecurityGroupId": {
            "Fn::GetAtt": [
              "AlbSecurityGroup86A59E99",
              "GroupId"
            ]
          },
          "ToPort": 8080
        }
      }
    },
    "Outputs": {
      "ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925973BB943": {
        "Value": {
          "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925973BB943"
        }
      },
      "ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB8B90EDD7": {
        "Value": {
          "Ref": "AdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB8B90EDD7"
        }
      },
      "ExportsOutputFnGetAttServiceSecurityGroup61DE1A49GroupIdF955CEC9": {
        "Value": {
          "Fn::GetAtt": [
            "ServiceSecurityGroup61DE1A49",
            "GroupId"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputFnGetAttServiceSecurityGroup61DE1A49GroupIdF955CEC9"
        }
      },
      "ExportsOutputFnGetAttAlbSecurityGroup86A59E99GroupIdE3A37BC7": {
        "Value": {
          "Fn::GetAtt": [
            "AlbSecurityGroup86A59E99",
            "GroupId"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputFnGetAttAlbSecurityGroup86A59E99GroupIdE3A37BC7"
        }
      },
      "ExportsOutputRefAdvancedVpccdkadvawscdkadvancedpublicSubnet1Subnet2DF0EDEB1089A332": {
        "Value": {
          "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet1Subnet2DF0EDEB"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedpublicSubnet1Subnet2DF0EDEB1089A332"
        }
      },
      "ExportsOutputRefAdvancedVpccdkadvawscdkadvancedpublicSubnet2Subnet7A3ACF3059616FC1": {
        "Value": {
          "Ref": "AdvancedVpccdkadvawscdkadvancedpublicSubnet2Subnet7A3ACF30"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedpublicSubnet2Subnet7A3ACF3059616FC1"
        }
      },
      "ExportsOutputRefAdvancedVpc7A5DD947A0ABF24D": {
        "Value": {
          "Ref": "AdvancedVpc7A5DD947"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpc7A5DD947A0ABF24D"
        }
      }
    },
    "Parameters": {
      "BootstrapVersion": {
        "Type": "AWS::SSM::Parameter::Value<String>",
        "Default": "/cdk-bootstrap/hnb659fds/version",
        "Description": "Version of the CDK Bootstrap resources in this environment, automatically retrieved from SSM Parameter Store. [cdk:skip]"
      }
    },
    "Rules": {
      "CheckBootstrapVersion": {
        "Assertions": [
          {
            "Assert": {
              "Fn::Not": [
                {
                  "Fn::Contains": [
                    [
                      "1",
                      "2",
                      "3",
                      "4",
                      "5"
                    ],
                    {
                      "Ref": "BootstrapVersion"
                    }
                  ]
                }
              ]
            },
            "AssertDescription": "CDK bootstrap stack version 6 required. Please run 'cdk bootstrap' with a recent version of the CDK CLI."
          }
        ]
      }
    }
  },
  "ecr": {
    "Resources": {
      "ProductsRepository3AD13E61": {
        "Type": "AWS::ECR::Repository",
        "Properties": {
          "EmptyOnDelete": true,
          "ImageScanningConfiguration": {
            "ScanOnPush": true
          },
          "ImageTagMutability": "IMMUTABLE",
          "LifecyclePolicy": {
            "LifecyclePolicyText": "{\"rules\":[{\"rulePriority\":1,\"description\":\"Expire untagged images after seven days\",\"selection\":{\"tagStatus\":\"untagged\",\"countType\":\"sinceImagePushed\",\"countNumber\":7,\"countUnit\":\"days\"},\"action\":{\"type\":\"expire\"}},{\"rulePriority\":2,\"description\":\"Retain only the five most recent tagged images\",\"selection\":{\"tagStatus\":\"any\",\"countType\":\"imageCountMoreThan\",\"countNumber\":5},\"action\":{\"type\":\"expire\"}}]}"
          },
          "RepositoryName": "cdk-adv-aws-cdk-advanced-products",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "AuditRepositoryF07AB735": {
        "Type": "AWS::ECR::Repository",
        "Properties": {
          "EmptyOnDelete": true,
          "ImageScanningConfiguration": {
            "ScanOnPush": true
          },
          "ImageTagMutability": "IMMUTABLE",
          "LifecyclePolicy": {
            "LifecyclePolicyText": "{\"rules\":[{\"rulePriority\":1,\"description\":\"Expire untagged images after seven days\",\"selection\":{\"tagStatus\":\"untagged\",\"countType\":\"sinceImagePushed\",\"countNumber\":7,\"countUnit\":\"days\"},\"action\":{\"type\":\"expire\"}},{\"rulePriority\":2,\"description\":\"Retain only the five most recent tagged images\",\"selection\":{\"tagStatus\":\"any\",\"countType\":\"imageCountMoreThan\",\"countNumber\":5},\"action\":{\"type\":\"expire\"}}]}"
          },
          "RepositoryName": "cdk-adv-aws-cdk-advanced-audit",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "InvoicesRepositoryDC7EAF9C": {
        "Type": "AWS::ECR::Repository",
        "Properties": {
          "EmptyOnDelete": true,
          "ImageScanningConfiguration": {
            "ScanOnPush": true
          },
          "ImageTagMutability": "IMMUTABLE",
          "LifecyclePolicy": {
            "LifecyclePolicyText": "{\"rules\":[{\"rulePriority\":1,\"description\":\"Expire untagged images after seven days\",\"selection\":{\"tagStatus\":\"untagged\",\"countType\":\"sinceImagePushed\",\"countNumber\":7,\"countUnit\":\"days\"},\"action\":{\"type\":\"expire\"}},{\"rulePriority\":2,\"description\":\"Retain only the five most recent tagged images\",\"selection\":{\"tagStatus\":\"any\",\"countType\":\"imageCountMoreThan\",\"countNumber\":5},\"action\":{\"type\":\"expire\"}}]}"
          },
          "RepositoryName": "cdk-adv-aws-cdk-advanced-invoices",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      }
    },
    "Outputs": {
      "ExportsOutputFnGetAttProductsRepository3AD13E61Arn3143CFA9": {
        "Value": {
          "Fn::GetAtt": [
            "ProductsRepository3AD13E61",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttProductsRepository3AD13E61Arn3143CFA9"
        }
      },
      "ExportsOutputRefProductsRepository3AD13E6130EC4C9C": {
        "Value": {
          "Ref": "ProductsRepository3AD13E61"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputRefProductsRepository3AD13E6130EC4C9C"
        }
      },
      "ExportsOutputFnGetAttAuditRepositoryF07AB735Arn0C071220": {
        "Value": {
          "Fn::GetAtt": [
            "AuditRepositoryF07AB735",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttAuditRepositoryF07AB735Arn0C071220"
        }
      },
      "ExportsOutputRefAuditRepositoryF07AB735003AFFA8": {
        "Value": {
          "Ref": "AuditRepositoryF07AB735"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputRefAuditRepositoryF07AB735003AFFA8"
        }
      },
      "ExportsOutputFnGetAttInvoicesRepositoryDC7EAF9CArn508B2269": {
        "Value": {
          "Fn::GetAtt": [
            "InvoicesRepositoryDC7EAF9C",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttInvoicesRepositoryDC7EAF9CArn508B2269"
        }
      },
      "ExportsOutputRefInvoicesRepositoryDC7EAF9CF855598C": {
        "Value": {
          "Ref": "InvoicesRepositoryDC7EAF9C"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputRefInvoicesRepositoryDC7EAF9CF855598C"
        }
      }
    },
    "Parameters": {
      "BootstrapVersion": {
        "Type": "AWS::SSM::Parameter::Value<String>",
        "Default": "/cdk-bootstrap/hnb659fds/version",
        "Description": "Version of the CDK Bootstrap resources in this environment, automatically retrieved from SSM Parameter Store. [cdk:skip]"
      }
    },
    "Rules": {
      "CheckBootstrapVersion": {
        "Assertions": [
          {
            "Assert": {
              "Fn::Not": [
                {
                  "Fn::Contains": [
                    [
                      "1",
                      "2",
                      "3",
                      "4",
                      "5"
                    ],
                    {
                      "Ref": "BootstrapVersion"
                    }
                  ]
                }
              ]
            },
            "AssertDescription": "CDK bootstrap stack version 6 required. Please run 'cdk bootstrap' with a recent version of the CDK CLI."
          }
        ]
      }
    }
  },
  "data": {
    "Resources": {
      "ProductsTable241ADBFF": {
        "Type": "AWS::DynamoDB::Table",
        "Properties": {
          "AttributeDefinitions": [
            {
              "AttributeName": "PK",
              "AttributeType": "S"
            },
            {
              "AttributeName": "SK",
              "AttributeType": "S"
            },
            {
              "AttributeName": "GSI1PK",
              "AttributeType": "S"
            },
            {
              "AttributeName": "GSI1SK",
              "AttributeType": "S"
            }
          ],
          "BillingMode": "PAY_PER_REQUEST",
          "DeletionProtectionEnabled": false,
          "GlobalSecondaryIndexes": [
            {
              "IndexName": "GSI1",
              "KeySchema": [
                {
                  "AttributeName": "GSI1PK",
                  "KeyType": "HASH"
                },
                {
                  "AttributeName": "GSI1SK",
                  "KeyType": "RANGE"
                }
              ],
              "Projection": {
                "ProjectionType": "ALL"
              }
            }
          ],
          "KeySchema": [
            {
              "AttributeName": "PK",
              "KeyType": "HASH"
            },
            {
              "AttributeName": "SK",
              "KeyType": "RANGE"
            }
          ],
          "PointInTimeRecoverySpecification": {
            "PointInTimeRecoveryEnabled": true
          },
          "SSESpecification": {
            "SSEEnabled": true
          },
          "StreamSpecification": {
            "StreamViewType": "NEW_AND_OLD_IMAGES"
          },
          "TableName": "cdk-adv-aws-cdk-advanced-products",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "InvoicesTable011644E3": {
        "Type": "AWS::DynamoDB::Table",
        "Properties": {
          "AttributeDefinitions": [
            {
              "AttributeName": "PK",
              "AttributeType": "S"
            },
            {
              "AttributeName": "SK",
              "AttributeType": "S"
            },
            {
              "AttributeName": "GSI1PK",
              "AttributeType": "S"
            },
            {
              "AttributeName": "GSI1SK",
              "AttributeType": "S"
            },
            {
              "AttributeName": "GSI2PK",
              "AttributeType": "S"
            },
            {
              "AttributeName": "GSI2SK",
              "AttributeType": "S"
            }
          ],
          "BillingMode": "PAY_PER_REQUEST",
          "DeletionProtectionEnabled": false,
          "GlobalSecondaryIndexes": [
            {
              "IndexName": "GSI1",
              "KeySchema": [
                {
                  "AttributeName": "GSI1PK",
                  "KeyType": "HASH"
                },
                {
                  "AttributeName": "GSI1SK",
                  "KeyType": "RANGE"
                }
              ],
              "Projection": {
                "ProjectionType": "ALL"
              }
            },
            {
              "IndexName": "GSI2",
              "KeySchema": [
                {
                  "AttributeName": "GSI2PK",
                  "KeyType": "HASH"
                },
                {
                  "AttributeName": "GSI2SK",
                  "KeyType": "RANGE"
                }
              ],
              "Projection": {
                "ProjectionType": "KEYS_ONLY"
              }
            }
          ],
          "KeySchema": [
            {
              "AttributeName": "PK",
              "KeyType": "HASH"
            },
            {
              "AttributeName": "SK",
              "KeyType": "RANGE"
            }
          ],
          "PointInTimeRecoverySpecification": {
            "PointInTimeRecoveryEnabled": true
          },
          "SSESpecification": {
            "SSEEnabled": true
          },
          "StreamSpecification": {
            "StreamViewType": "NEW_AND_OLD_IMAGES"
          },
          "TableName": "cdk-adv-aws-cdk-advanced-invoices",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "AuditTableB07F8EEB": {
        "Type": "AWS::DynamoDB::Table",
        "Properties": {
          "AttributeDefinitions": [
            {
              "AttributeName": "PK",
              "AttributeType": "S"
            },
            {
              "AttributeName": "SK",
              "AttributeType": "S"
            }
          ],
          "DeletionProtectionEnabled": false,
          "KeySchema": [
            {
              "AttributeName": "PK",
              "KeyType": "HASH"
            },
            {
              "AttributeName": "SK",
              "KeyType": "RANGE"
            }
          ],
          "PointInTimeRecoverySpecification": {
            "PointInTimeRecoveryEnabled": true
          },
          "ProvisionedThroughput": {
            "ReadCapacityUnits": 5,
            "WriteCapacityUnits": 5
          },
          "SSESpecification": {
            "SSEEnabled": true
          },
          "StreamSpecification": {
            "StreamViewType": "NEW_IMAGE"
          },
          "TableName": "cdk-adv-aws-cdk-advanced-audit",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "AuditTableReadScalingTarget57BE391E": {
        "Type": "AWS::ApplicationAutoScaling::ScalableTarget",
        "Properties": {
          "MaxCapacity": 50,
          "MinCapacity": 5,
          "ResourceId": {
            "Fn::Join": [
              "",
              [
                "table/",
                {
                  "Ref": "AuditTableB07F8EEB"
                }
              ]
            ]
          },
          "RoleARN": {
            "Fn::Join": [
              "",
              [
                "arn:",
                {
                  "Ref": "AWS::Partition"
                },
                ":iam::",
                {
                  "Ref": "AWS::AccountId"
                },
                ":role/aws-service-role/dynamodb.application-autoscaling.amazonaws.com/AWSServiceRoleForApplicationAutoScaling_DynamoDBTable"
              ]
            ]
          },
          "ScalableDimension": "dynamodb:table:ReadCapacityUnits",
          "ServiceNamespace": "dynamodb",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "AuditTableReadScalingTargetTrackingDC6D9AD7": {
        "Type": "AWS::ApplicationAutoScaling::ScalingPolicy",
        "Properties": {
          "PolicyName": "EcomCdkAdvawscdkadvancedDataAuditTableReadScalingTargetTracking8D48EE84",
          "PolicyType": "TargetTrackingScaling",
          "ScalingTargetId": {
            "Ref": "AuditTableReadScalingTarget57BE391E"
          },
          "TargetTrackingScalingPolicyConfiguration": {
            "PredefinedMetricSpecification": {
              "PredefinedMetricType": "DynamoDBReadCapacityUtilization"
            },
            "TargetValue": 70
          }
        }
      },
      "AuditTableWriteScalingTargetF0BD3C9D": {
        "Type": "AWS::ApplicationAutoScaling::ScalableTarget",
        "Properties": {
          "MaxCapacity": 50,
          "MinCapacity": 5,
          "ResourceId": {
            "Fn::Join": [
              "",
              [
                "table/",
                {
                  "Ref": "AuditTableB07F8EEB"
                }
              ]
            ]
          },
          "RoleARN": {
            "Fn::Join": [
              "",
              [
                "arn:",
                {
                  "Ref": "AWS::Partition"
                },
                ":iam::",
                {
                  "Ref": "AWS::AccountId"
                },
                ":role/aws-service-role/dynamodb.application-autoscaling.amazonaws.com/AWSServiceRoleForApplicationAutoScaling_DynamoDBTable"
              ]
            ]
          },
          "ScalableDimension": "dynamodb:table:WriteCapacityUnits",
          "ServiceNamespace": "dynamodb",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "AuditTableWriteScalingTargetTracking76C67EDC": {
        "Type": "AWS::ApplicationAutoScaling::ScalingPolicy",
        "Properties": {
          "PolicyName": "EcomCdkAdvawscdkadvancedDataAuditTableWriteScalingTargetTracking8D574FD1",
          "PolicyType": "TargetTrackingScaling",
          "ScalingTargetId": {
            "Ref": "AuditTableWriteScalingTargetF0BD3C9D"
          },
          "TargetTrackingScalingPolicyConfiguration": {
            "PredefinedMetricSpecification": {
              "PredefinedMetricType": "DynamoDBWriteCapacityUtilization"
            },
            "TargetValue": 70
          }
        }
      },
      "InvoiceEventsDlqBDF8BC46": {
        "Type": "AWS::SQS::Queue",
        "Properties": {
          "MessageRetentionPeriod": 1209600,
          "QueueName": "cdk-adv-aws-cdk-advanced-invoice-events-dlq",
          "SqsManagedSseEnabled": true,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "InvoiceEventsQueue17FA2460": {
        "Type": "AWS::SQS::Queue",
        "Properties": {
          "MessageRetentionPeriod": 345600,
          "QueueName": "cdk-adv-aws-cdk-advanced-invoice-events",
          "ReceiveMessageWaitTimeSeconds": 20,
          "RedrivePolicy": {
            "deadLetterTargetArn": {
              "Fn::GetAtt": [
                "InvoiceEventsDlqBDF8BC46",
                "Arn"
              ]
            },
            "maxReceiveCount": 3
          },
          "SqsManagedSseEnabled": true,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VisibilityTimeout": 60
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "InvoiceEventsQueuePolicy5110A229": {
        "Type": "AWS::SQS::QueuePolicy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": [
                  "sqs:SendMessage",
                  "sqs:GetQueueAttributes",
                  "sqs:GetQueueUrl"
                ],
                "Condition": {
                  "ArnLike": {
                    "aws:SourceArn": {
                      "Fn::GetAtt": [
                        "InvoiceBucket0B5E66FA",
                        "Arn"
                      ]
                    }
                  }
                },
                "Effect": "Allow",
                "Principal": {
                  "Service": "s3.amazonaws.com"
                },
                "Resource": {
                  "Fn::GetAtt": [
                    "InvoiceEventsQueue17FA2460",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Queues": [
            {
              "Ref": "InvoiceEventsQueue17FA2460"
            }
          ]
        }
      },
      "ProductEventsDlq89DE295F": {
        "Type": "AWS::SQS::Queue",
        "Properties": {
          "MessageRetentionPeriod": 1209600,
          "QueueName": "cdk-adv-aws-cdk-advanced-product-events-dlq",
          "SqsManagedSseEnabled": true,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "ProductEventsDlqPolicy85CA342A": {
        "Type": "AWS::SQS::QueuePolicy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": "sqs:SendMessage",
                "Condition": {
                  "ArnEquals": {
                    "aws:SourceArn": {
                      "Ref": "ProductEventsTopic2164919A"
                    }
                  }
                },
                "Effect": "Allow",
                "Principal": {
                  "Service": "sns.amazonaws.com"
                },
                "Resource": {
                  "Fn::GetAtt": [
                    "ProductEventsDlq89DE295F",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Queues": [
            {
              "Ref": "ProductEventsDlq89DE295F"
            }
          ]
        }
      },
      "ProductEventsQueue3C4340E5": {
        "Type": "AWS::SQS::Queue",
        "Properties": {
          "MessageRetentionPeriod": 345600,
          "QueueName": "cdk-adv-aws-cdk-advanced-product-events",
          "ReceiveMessageWaitTimeSeconds": 20,
          "RedrivePolicy": {
            "deadLetterTargetArn": {
              "Fn::GetAtt": [
                "ProductEventsDlq89DE295F",
                "Arn"
              ]
            },
            "maxReceiveCount": 3
          },
          "SqsManagedSseEnabled": true,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VisibilityTimeout": 60
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "ProductEventsQueuePolicy09F4EDBD": {
        "Type": "AWS::SQS::QueuePolicy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": "sqs:SendMessage",
                "Condition": {
                  "ArnEquals": {
                    "aws:SourceArn": {
                      "Ref": "ProductEventsTopic2164919A"
                    }
                  }
                },
                "Effect": "Allow",
                "Principal": {
                  "Service": "sns.amazonaws.com"
                },
                "Resource": {
                  "Fn::GetAtt": [
                    "ProductEventsQueue3C4340E5",
                    "Arn"
                  ]
                },
                "Sid": "AllowSnsDelivery"
              },
              {
                "Action": "sqs:SendMessage",
                "Condition": {
                  "ArnEquals": {
                    "aws:SourceArn": {
                      "Ref": "ProductEventsTopic2164919A"
                    }
                  }
                },
                "Effect": "Allow",
                "Principal": {
                  "Service": "sns.amazonaws.com"
                },
                "Resource": {
                  "Fn::GetAtt": [
                    "ProductEventsQueue3C4340E5",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Queues": [
            {
              "Ref": "ProductEventsQueue3C4340E5"
            }
          ]
        }
      },
      "ProductEventsQueueEcomCdkAdvawscdkadvancedDataProductEventsTopic0F397ABABC1C1FC9": {
        "Type": "AWS::SNS::Subscription",
        "Properties": {
          "Endpoint": {
            "Fn::GetAtt": [
              "ProductEventsQueue3C4340E5",
              "Arn"
            ]
          },
          "FilterPolicy": {
            "eventType": [
              "ProductCreated",
              "ProductUpdated",
              "ProductDeleted"
            ]
          },
          "Protocol": "sqs",
          "RawMessageDelivery": true,
          "RedrivePolicy": {
            "deadLetterTargetArn": {
              "Fn::GetAtt": [
                "ProductEventsDlq89DE295F",
                "Arn"
              ]
            }
          },
          "TopicArn": {
            "Ref": "ProductEventsTopic2164919A"
          }
        },
        "DependsOn": [
          "ProductEventsQueuePolicy09F4EDBD"
        ]
      },
      "ProductFailureDlq76CE05E2": {
        "Type": "AWS::SQS::Queue",
        "Properties": {
          "MessageRetentionPeriod": 1209600,
          "QueueName": "cdk-adv-aws-cdk-advanced-product-failure-dlq",
          "SqsManagedSseEnabled": true,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "ProductFailureDlqPolicy0C71508A": {
        "Type": "AWS::SQS::QueuePolicy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": "sqs:SendMessage",
                "Condition": {
                  "ArnEquals": {
                    "aws:SourceArn": {
                      "Ref": "ProductFailureTopicFADB62BF"
                    }
                  }
                },
                "Effect": "Allow",
                "Principal": {
                  "Service": "sns.amazonaws.com"
                },
                "Resource": {
                  "Fn::GetAtt": [
                    "ProductFailureDlq76CE05E2",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Queues": [
            {
              "Ref": "ProductFailureDlq76CE05E2"
            }
          ]
        }
      },
      "ProductFailureQueueC30A2250": {
        "Type": "AWS::SQS::Queue",
        "Properties": {
          "MessageRetentionPeriod": 345600,
          "QueueName": "cdk-adv-aws-cdk-advanced-product-failure",
          "ReceiveMessageWaitTimeSeconds": 20,
          "RedrivePolicy": {
            "deadLetterTargetArn": {
              "Fn::GetAtt": [
                "ProductFailureDlq76CE05E2",
                "Arn"
              ]
            },
            "maxReceiveCount": 3
          },
          "SqsManagedSseEnabled": true,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VisibilityTimeout": 60
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "ProductFailureQueuePolicyF6155E8C": {
        "Type": "AWS::SQS::QueuePolicy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": "sqs:SendMessage",
                "Condition": {
                  "ArnEquals": {
                    "aws:SourceArn": {
                      "Ref": "ProductFailureTopicFADB62BF"
                    }
                  }
                },
                "Effect": "Allow",
                "Principal": {
                  "Service": "sns.amazonaws.com"
                },
                "Resource": {
                  "Fn::GetAtt": [
                    "ProductFailureQueueC30A2250",
                    "Arn"
                  ]
                },
                "Sid": "AllowSnsDelivery"
              },
              {
                "Action": "sqs:SendMessage",
                "Condition": {
                  "ArnEquals": {
                    "aws:SourceArn": {
                      "Ref": "ProductFailureTopicFADB62BF"
                    }
                  }
                },
                "Effect": "Allow",
                "Principal": {
                  "Service": "sns.amazonaws.com"
                },
                "Resource": {
                  "Fn::GetAtt": [
                    "ProductFailureQueueC30A2250",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Queues": [
            {
              "Ref": "ProductFailureQueueC30A2250"
            }
          ]
        }
      },
      "ProductFailureQueueEcomCdkAdvawscdkadvancedDataProductFailureTopicE333057D25475AA0": {
        "Type": "AWS::SNS::Subscription",
        "Properties": {
          "Endpoint": {
            "Fn::GetAtt": [
              "ProductFailureQueueC30A2250",
              "Arn"
            ]
          },
          "FilterPolicy": {
            "eventType": [
              "ProductPublishFailed",
              "ProductValidationFailed"
            ]
          },
          "Protocol": "sqs",
          "RawMessageDelivery": true,
          "RedrivePolicy": {
            "deadLetterTargetArn": {
              "Fn::GetAtt": [
                "ProductFailureDlq76CE05E2",
                "Arn"
              ]
            }
          },
          "TopicArn": {
            "Ref": "ProductFailureTopicFADB62BF"
          }
        },
        "DependsOn": [
          "ProductFailureQueuePolicyF6155E8C"
        ]
      },
      "ProductEventsTopic2164919A": {
        "Type": "AWS::SNS::Topic",
        "Properties": {
          "DisplayName": "Advanced lab product events",
          "KmsMasterKeyId": {
            "Fn::Join": [
              "",
              [
                "arn:",
                {
                  "Ref": "AWS::Partition"
                },
                ":kms:",
                {
                  "Ref": "AWS::Region"
                },
                ":",
                {
                  "Ref": "AWS::AccountId"
                },
                ":alias/aws/sns"
              ]
            ]
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TopicName": "cdk-adv-aws-cdk-advanced-product-events"
        }
      },
      "ProductEventsTopicPolicy36DA1BA2": {
        "Type": "AWS::SNS::TopicPolicy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": "sns:Publish",
                "Condition": {
                  "Bool": {
                    "aws:SecureTransport": "false"
                  }
                },
                "Effect": "Deny",
                "Principal": "*",
                "Resource": {
                  "Ref": "ProductEventsTopic2164919A"
                },
                "Sid": "AllowPublishThroughSSLOnly"
              }
            ],
            "Version": "2012-10-17"
          },
          "Topics": [
            {
              "Ref": "ProductEventsTopic2164919A"
            }
          ]
        }
      },
      "ProductFailureTopicFADB62BF": {
        "Type": "AWS::SNS::Topic",
        "Properties": {
          "DisplayName": "Advanced lab product failure events",
          "KmsMasterKeyId": {
            "Fn::Join": [
              "",
              [
                "arn:",
                {
                  "Ref": "AWS::Partition"
                },
                ":kms:",
                {
                  "Ref": "AWS::Region"
                },
                ":",
                {
                  "Ref": "AWS::AccountId"
                },
                ":alias/aws/sns"
              ]
            ]
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TopicName": "cdk-adv-aws-cdk-advanced-product-failure"
        }
      },
      "ProductFailureTopicPolicy3EA347F5": {
        "Type": "AWS::SNS::TopicPolicy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": "sns:Publish",
                "Condition": {
                  "Bool": {
                    "aws:SecureTransport": "false"
                  }
                },
                "Effect": "Deny",
                "Principal": "*",
                "Resource": {
                  "Ref": "ProductFailureTopicFADB62BF"
                },
                "Sid": "AllowPublishThroughSSLOnly"
              }
            ],
            "Version": "2012-10-17"
          },
          "Topics": [
            {
              "Ref": "ProductFailureTopicFADB62BF"
            }
          ]
        }
      },
      "InvoiceBucket0B5E66FA": {
        "Type": "AWS::S3::Bucket",
        "Properties": {
          "BucketEncryption": {
            "ServerSideEncryptionConfiguration": [
              {
                "ServerSideEncryptionByDefault": {
                  "SSEAlgorithm": "AES256"
                }
              }
            ]
          },
          "CorsConfiguration": {
            "CorsRules": [
              {
                "AllowedHeaders": [
                  "*"
                ],
                "AllowedMethods": [
                  "GET",
                  "PUT"
                ],
                "AllowedOrigins": [
                  "https://lab.invalid"
                ],
                "ExposedHeaders": [
                  "ETag"
                ],
                "MaxAge": 3000
              }
            ]
          },
          "LifecycleConfiguration": {
            "Rules": [
              {
                "AbortIncompleteMultipartUpload": {
                  "DaysAfterInitiation": 1
                },
                "Id": "abort-incomplete-multipart",
                "Status": "Enabled"
              },
              {
                "Id": "expire-noncurrent-versions",
                "NoncurrentVersionExpiration": {
                  "NoncurrentDays": 30
                },
                "Status": "Enabled"
              },
              {
                "Id": "archive-to-infrequent-access",
                "Status": "Enabled",
                "Transitions": [
                  {
                    "StorageClass": "STANDARD_IA",
                    "TransitionInDays": 30
                  }
                ]
              }
            ]
          },
          "OwnershipControls": {
            "Rules": [
              {
                "ObjectOwnership": "BucketOwnerEnforced"
              }
            ]
          },
          "PublicAccessBlockConfiguration": {
            "BlockPublicAcls": true,
            "BlockPublicPolicy": true,
            "IgnorePublicAcls": true,
            "RestrictPublicBuckets": true
          },
          "Tags": [
            {
              "Key": "aws-cdk:auto-delete-objects",
              "Value": "true"
            },
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "VersioningConfiguration": {
            "Status": "Enabled"
          }
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "InvoiceBucketPolicyC1EA1CCF": {
        "Type": "AWS::S3::BucketPolicy",
        "Properties": {
          "Bucket": {
            "Ref": "InvoiceBucket0B5E66FA"
          },
          "PolicyDocument": {
            "Statement": [
              {
                "Action": "s3:*",
                "Condition": {
                  "Bool": {
                    "aws:SecureTransport": "false"
                  }
                },
                "Effect": "Deny",
                "Principal": {
                  "AWS": "*"
                },
                "Resource": [
                  {
                    "Fn::GetAtt": [
                      "InvoiceBucket0B5E66FA",
                      "Arn"
                    ]
                  },
                  {
                    "Fn::Join": [
                      "",
                      [
                        {
                          "Fn::GetAtt": [
                            "InvoiceBucket0B5E66FA",
                            "Arn"
                          ]
                        },
                        "/*"
                      ]
                    ]
                  }
                ]
              },
              {
                "Action": [
                  "s3:PutBucketPolicy",
                  "s3:GetBucket*",
                  "s3:List*",
                  "s3:DeleteObject*"
                ],
                "Effect": "Allow",
                "Principal": {
                  "AWS": {
                    "Fn::GetAtt": [
                      "CustomS3AutoDeleteObjectsCustomResourceProviderRole3B1BD092",
                      "Arn"
                    ]
                  }
                },
                "Resource": [
                  {
                    "Fn::GetAtt": [
                      "InvoiceBucket0B5E66FA",
                      "Arn"
                    ]
                  },
                  {
                    "Fn::Join": [
                      "",
                      [
                        {
                          "Fn::GetAtt": [
                            "InvoiceBucket0B5E66FA",
                            "Arn"
                          ]
                        },
                        "/*"
                      ]
                    ]
                  }
                ]
              }
            ],
            "Version": "2012-10-17"
          }
        }
      },
      "InvoiceBucketAutoDeleteObjectsCustomResource1874903B": {
        "Type": "Custom::S3AutoDeleteObjects",
        "Properties": {
          "ServiceToken": {
            "Fn::GetAtt": [
              "CustomS3AutoDeleteObjectsCustomResourceProviderHandler9D90184F",
              "Arn"
            ]
          },
          "BucketName": {
            "Ref": "InvoiceBucket0B5E66FA"
          }
        },
        "DependsOn": [
          "InvoiceBucketPolicyC1EA1CCF"
        ],
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "InvoiceBucketNotificationsHandlerPolicy6C3FB072": {
        "Type": "AWS::IAM::Policy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": "s3:PutBucketNotification",
                "Effect": "Allow",
                "Resource": {
                  "Fn::GetAtt": [
                    "InvoiceBucket0B5E66FA",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "PolicyName": "InvoiceBucketNotificationsHandlerPolicy6C3FB072",
          "Roles": [
            {
              "Ref": "BucketNotificationsHandler050a0587b7544547bf325f094a3db834RoleB6FB88EC"
            }
          ]
        }
      },
      "InvoiceBucketNotifications9EA6388E": {
        "Type": "Custom::S3BucketNotifications",
        "Properties": {
          "ServiceToken": {
            "Fn::GetAtt": [
              "BucketNotificationsHandler050a0587b7544547bf325f094a3db8347ECC3691",
              "Arn"
            ]
          },
          "BucketName": {
            "Ref": "InvoiceBucket0B5E66FA"
          },
          "NotificationConfiguration": {
            "QueueConfigurations": [
              {
                "Events": [
                  "s3:ObjectCreated:*"
                ],
                "Filter": {
                  "Key": {
                    "FilterRules": [
                      {
                        "Name": "prefix",
                        "Value": "invoices/"
                      }
                    ]
                  }
                },
                "QueueArn": {
                  "Fn::GetAtt": [
                    "InvoiceEventsQueue17FA2460",
                    "Arn"
                  ]
                }
              }
            ]
          },
          "Managed": true,
          "SkipDestinationValidation": false
        },
        "DependsOn": [
          "InvoiceBucketNotificationsHandlerPolicy6C3FB072",
          "InvoiceBucketPolicyC1EA1CCF",
          "InvoiceEventsQueuePolicy5110A229",
          "InvoiceEventsQueue17FA2460"
        ]
      },
      "CustomS3AutoDeleteObjectsCustomResourceProviderRole3B1BD092": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Version": "2012-10-17",
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "lambda.amazonaws.com"
                }
              }
            ]
          },
          "ManagedPolicyArns": [
            {
              "Fn::Sub": "arn:${AWS::Partition}:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
            }
          ]
        }
      },
      "CustomS3AutoDeleteObjectsCustomResourceProviderHandler9D90184F": {
        "Type": "AWS::Lambda::Function",
        "Properties": {
          "Code": {
            "S3Bucket": {
              "Fn::Sub": "cdk-hnb659fds-assets-${AWS::AccountId}-${AWS::Region}"
            },
            "S3Key": "6dba3da2af96b69a187d689b326e5272b9abc8671c0427845a8bed243e02877d.zip"
          },
          "Timeout": 900,
          "MemorySize": 128,
          "Handler": "index.handler",
          "Role": {
            "Fn::GetAtt": [
              "CustomS3AutoDeleteObjectsCustomResourceProviderRole3B1BD092",
              "Arn"
            ]
          },
          "Runtime": "nodejs24.x",
          "Description": {
            "Fn::Join": [
              "",
              [
                "Lambda function for auto-deleting objects in ",
                {
                  "Ref": "InvoiceBucket0B5E66FA"
                },
                " S3 bucket."
              ]
            ]
          }
        },
        "DependsOn": [
          "CustomS3AutoDeleteObjectsCustomResourceProviderRole3B1BD092"
        ]
      },
      "BucketNotificationsHandler050a0587b7544547bf325f094a3db834RoleB6FB88EC": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "lambda.amazonaws.com"
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "ManagedPolicyArns": [
            {
              "Fn::Join": [
                "",
                [
                  "arn:",
                  {
                    "Ref": "AWS::Partition"
                  },
                  ":iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
                ]
              ]
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "BucketNotificationsHandler050a0587b7544547bf325f094a3db8347ECC3691": {
        "Type": "AWS::Lambda::Function",
        "Properties": {
          "Description": "AWS CloudFormation handler for \"Custom::S3BucketNotifications\" resources (@aws-cdk/aws-s3)",
          "Code": {
            "ZipFile": "import boto3  # type: ignore\nimport json\nimport logging\nimport urllib.request\n\ns3 = boto3.client(\"s3\")\n\nEVENTBRIDGE_CONFIGURATION = 'EventBridgeConfiguration'\nCONFIGURATION_TYPES = [\"TopicConfigurations\", \"QueueConfigurations\", \"LambdaFunctionConfigurations\"]\n\ndef handler(event: dict, context):\n  response_status = \"SUCCESS\"\n  error_message = \"\"\n  try:\n    props = event[\"ResourceProperties\"]\n    notification_configuration = props[\"NotificationConfiguration\"]\n    managed = props.get('Managed', 'true').lower() == 'true'\n    skipDestinationValidation = props.get('SkipDestinationValidation', 'false').lower() == 'true'\n    stack_id = event['StackId']\n    old = event.get(\"OldResourceProperties\", {}).get(\"NotificationConfiguration\", {})\n    if managed:\n      config = handle_managed(event[\"RequestType\"], notification_configuration)\n    else:\n      config = handle_unmanaged(props[\"BucketName\"], stack_id, event[\"RequestType\"], notification_configuration, old)\n    s3.put_bucket_notification_configuration(Bucket=props[\"BucketName\"], NotificationConfiguration=config, SkipDestinationValidation=skipDestinationValidation)\n  except Exception as e:\n    logging.exception(\"Failed to put bucket notification configuration\")\n    response_status = \"FAILED\"\n    error_message = f\"Error: {str(e)}. \"\n  finally:\n    submit_response(event, context, response_status, error_message)\n\ndef handle_managed(request_type, notification_configuration):\n  if request_type == 'Delete':\n    return {}\n  return notification_configuration\n\ndef handle_unmanaged(bucket, stack_id, request_type, notification_configuration, old):\n  def get_id(n):\n    n['Id'] = ''\n    sorted_notifications = sort_filter_rules(n)\n    strToHash=json.dumps(sorted_notifications, sort_keys=True).replace('\"Name\": \"prefix\"', '\"Name\": \"Prefix\"').replace('\"Name\": \"suffix\"', '\"Name\": \"Suffix\"')\n    return f\"{stack_id}-{hash(strToHash)}\"\n  def with_id(n):\n    n['Id'] = get_id(n)\n    return n\n\n  external_notifications = {}\n  existing_notifications = s3.get_bucket_notification_configuration(Bucket=bucket)\n  for t in CONFIGURATION_TYPES:\n    if request_type == 'Update':\n        old_incoming_ids = [get_id(n) for n in old.get(t, [])]\n        external_notifications[t] = [n for n in existing_notifications.get(t, []) if not get_id(n) in old_incoming_ids]      \n    elif request_type == 'Delete':\n        external_notifications[t] = [n for n in existing_notifications.get(t, []) if not n['Id'].startswith(f\"{stack_id}-\")]\n    elif request_type == 'Create':\n        external_notifications[t] = [n for n in existing_notifications.get(t, [])]\n  if EVENTBRIDGE_CONFIGURATION in existing_notifications:\n    external_notifications[EVENTBRIDGE_CONFIGURATION] = existing_notifications[EVENTBRIDGE_CONFIGURATION]\n\n  if request_type == 'Delete':\n    return external_notifications\n\n  notifications = {}\n  for t in CONFIGURATION_TYPES:\n    external = external_notifications.get(t, [])\n    incoming = [with_id(n) for n in notification_configuration.get(t, [])]\n    notifications[t] = external + incoming\n\n  if EVENTBRIDGE_CONFIGURATION in notification_configuration:\n    notifications[EVENTBRIDGE_CONFIGURATION] = notification_configuration[EVENTBRIDGE_CONFIGURATION]\n  elif EVENTBRIDGE_CONFIGURATION in external_notifications:\n    notifications[EVENTBRIDGE_CONFIGURATION] = external_notifications[EVENTBRIDGE_CONFIGURATION]\n\n  return notifications\n\ndef submit_response(event: dict, context, response_status: str, error_message: str):\n  response_body = json.dumps(\n    {\n      \"Status\": response_status,\n      \"Reason\": f\"{error_message}See the details in CloudWatch Log Stream: {context.log_stream_name}\",\n      \"PhysicalResourceId\": event.get(\"PhysicalResourceId\") or event[\"LogicalResourceId\"],\n      \"StackId\": event[\"StackId\"],\n      \"RequestId\": event[\"RequestId\"],\n      \"LogicalResourceId\": event[\"LogicalResourceId\"],\n      \"NoEcho\": False,\n    }\n  ).encode(\"utf-8\")\n  headers = {\"content-type\": \"\", \"content-length\": str(len(response_body))}\n  try:\n    req = urllib.request.Request(url=event[\"ResponseURL\"], headers=headers, data=response_body, method=\"PUT\")\n    with urllib.request.urlopen(req) as response:\n      print(response.read().decode(\"utf-8\"))\n    print(\"Status code: \" + response.reason)\n  except Exception as e:\n      print(\"send(..) failed executing request.urlopen(..): \" + str(e))\n\ndef sort_filter_rules(json_obj):\n  if not isinstance(json_obj, dict):\n      return json_obj\n  for key, value in json_obj.items():\n      if isinstance(value, dict):\n          json_obj[key] = sort_filter_rules(value)\n      elif isinstance(value, list):\n          json_obj[key] = [sort_filter_rules(item) for item in value]\n  if \"Filter\" in json_obj and \"Key\" in json_obj[\"Filter\"] and \"FilterRules\" in json_obj[\"Filter\"][\"Key\"]:\n      filter_rules = json_obj[\"Filter\"][\"Key\"][\"FilterRules\"]\n      sorted_filter_rules = sorted(filter_rules, key=lambda x: x[\"Name\"])\n      json_obj[\"Filter\"][\"Key\"][\"FilterRules\"] = sorted_filter_rules\n  return json_obj"
          },
          "Handler": "index.handler",
          "Role": {
            "Fn::GetAtt": [
              "BucketNotificationsHandler050a0587b7544547bf325f094a3db834RoleB6FB88EC",
              "Arn"
            ]
          },
          "Runtime": "python3.13",
          "Timeout": 300,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "DependsOn": [
          "BucketNotificationsHandler050a0587b7544547bf325f094a3db834RoleB6FB88EC"
        ]
      }
    },
    "Outputs": {
      "ExportsOutputFnGetAttProductsTable241ADBFFArn55D06E2D": {
        "Value": {
          "Fn::GetAtt": [
            "ProductsTable241ADBFF",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductsTable241ADBFFArn55D06E2D"
        }
      },
      "ExportsOutputRefProductEventsTopic2164919A1EE23678": {
        "Value": {
          "Ref": "ProductEventsTopic2164919A"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductEventsTopic2164919A1EE23678"
        }
      },
      "ExportsOutputRefProductFailureTopicFADB62BFAFD4E8E4": {
        "Value": {
          "Ref": "ProductFailureTopicFADB62BF"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductFailureTopicFADB62BFAFD4E8E4"
        }
      },
      "ExportsOutputFnGetAttAuditTableB07F8EEBArn953CD61D": {
        "Value": {
          "Fn::GetAtt": [
            "AuditTableB07F8EEB",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttAuditTableB07F8EEBArn953CD61D"
        }
      },
      "ExportsOutputFnGetAttProductEventsQueue3C4340E5Arn9C888075": {
        "Value": {
          "Fn::GetAtt": [
            "ProductEventsQueue3C4340E5",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductEventsQueue3C4340E5Arn9C888075"
        }
      },
      "ExportsOutputFnGetAttProductEventsDlq89DE295FArn44F5E304": {
        "Value": {
          "Fn::GetAtt": [
            "ProductEventsDlq89DE295F",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductEventsDlq89DE295FArn44F5E304"
        }
      },
      "ExportsOutputFnGetAttProductFailureQueueC30A2250ArnBAA7A146": {
        "Value": {
          "Fn::GetAtt": [
            "ProductFailureQueueC30A2250",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductFailureQueueC30A2250ArnBAA7A146"
        }
      },
      "ExportsOutputFnGetAttProductFailureDlq76CE05E2Arn90194E20": {
        "Value": {
          "Fn::GetAtt": [
            "ProductFailureDlq76CE05E2",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductFailureDlq76CE05E2Arn90194E20"
        }
      },
      "ExportsOutputFnGetAttInvoicesTable011644E3Arn7C092917": {
        "Value": {
          "Fn::GetAtt": [
            "InvoicesTable011644E3",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoicesTable011644E3Arn7C092917"
        }
      },
      "ExportsOutputFnGetAttInvoiceEventsQueue17FA2460ArnE7E4B4B0": {
        "Value": {
          "Fn::GetAtt": [
            "InvoiceEventsQueue17FA2460",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceEventsQueue17FA2460ArnE7E4B4B0"
        }
      },
      "ExportsOutputFnGetAttInvoiceEventsDlqBDF8BC46ArnA51159B9": {
        "Value": {
          "Fn::GetAtt": [
            "InvoiceEventsDlqBDF8BC46",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceEventsDlqBDF8BC46ArnA51159B9"
        }
      },
      "ExportsOutputFnGetAttInvoiceBucket0B5E66FAArn5A49854C": {
        "Value": {
          "Fn::GetAtt": [
            "InvoiceBucket0B5E66FA",
            "Arn"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceBucket0B5E66FAArn5A49854C"
        }
      },
      "ExportsOutputRefProductsTable241ADBFF4DFBD40D": {
        "Value": {
          "Ref": "ProductsTable241ADBFF"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductsTable241ADBFF4DFBD40D"
        }
      },
      "ExportsOutputRefInvoiceBucket0B5E66FA0F4E0EAF": {
        "Value": {
          "Ref": "InvoiceBucket0B5E66FA"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoiceBucket0B5E66FA0F4E0EAF"
        }
      },
      "ExportsOutputRefAuditTableB07F8EEB58E4840A": {
        "Value": {
          "Ref": "AuditTableB07F8EEB"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefAuditTableB07F8EEB58E4840A"
        }
      },
      "ExportsOutputRefProductEventsQueue3C4340E57CB6D55A": {
        "Value": {
          "Ref": "ProductEventsQueue3C4340E5"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductEventsQueue3C4340E57CB6D55A"
        }
      },
      "ExportsOutputRefProductEventsDlq89DE295F855368D9": {
        "Value": {
          "Ref": "ProductEventsDlq89DE295F"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductEventsDlq89DE295F855368D9"
        }
      },
      "ExportsOutputRefProductFailureQueueC30A22506D14053E": {
        "Value": {
          "Ref": "ProductFailureQueueC30A2250"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductFailureQueueC30A22506D14053E"
        }
      },
      "ExportsOutputRefProductFailureDlq76CE05E2A4A7F329": {
        "Value": {
          "Ref": "ProductFailureDlq76CE05E2"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductFailureDlq76CE05E2A4A7F329"
        }
      },
      "ExportsOutputRefInvoicesTable011644E32F1EBDD1": {
        "Value": {
          "Ref": "InvoicesTable011644E3"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoicesTable011644E32F1EBDD1"
        }
      },
      "ExportsOutputRefInvoiceEventsQueue17FA2460C7F472CE": {
        "Value": {
          "Ref": "InvoiceEventsQueue17FA2460"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoiceEventsQueue17FA2460C7F472CE"
        }
      },
      "ExportsOutputRefInvoiceEventsDlqBDF8BC46B0B4D305": {
        "Value": {
          "Ref": "InvoiceEventsDlqBDF8BC46"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoiceEventsDlqBDF8BC46B0B4D305"
        }
      },
      "ExportsOutputFnGetAttInvoiceEventsQueue17FA2460QueueName92F54A1E": {
        "Value": {
          "Fn::GetAtt": [
            "InvoiceEventsQueue17FA2460",
            "QueueName"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceEventsQueue17FA2460QueueName92F54A1E"
        }
      },
      "ExportsOutputFnGetAttProductEventsQueue3C4340E5QueueNameBAF07735": {
        "Value": {
          "Fn::GetAtt": [
            "ProductEventsQueue3C4340E5",
            "QueueName"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductEventsQueue3C4340E5QueueNameBAF07735"
        }
      },
      "ExportsOutputFnGetAttProductFailureQueueC30A2250QueueName4ADEABDD": {
        "Value": {
          "Fn::GetAtt": [
            "ProductFailureQueueC30A2250",
            "QueueName"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductFailureQueueC30A2250QueueName4ADEABDD"
        }
      },
      "ExportsOutputFnGetAttInvoiceEventsDlqBDF8BC46QueueName091169C1": {
        "Value": {
          "Fn::GetAtt": [
            "InvoiceEventsDlqBDF8BC46",
            "QueueName"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceEventsDlqBDF8BC46QueueName091169C1"
        }
      },
      "ExportsOutputFnGetAttProductEventsDlq89DE295FQueueName4414B18D": {
        "Value": {
          "Fn::GetAtt": [
            "ProductEventsDlq89DE295F",
            "QueueName"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductEventsDlq89DE295FQueueName4414B18D"
        }
      },
      "ExportsOutputFnGetAttProductFailureDlq76CE05E2QueueName829ADE53": {
        "Value": {
          "Fn::GetAtt": [
            "ProductFailureDlq76CE05E2",
            "QueueName"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductFailureDlq76CE05E2QueueName829ADE53"
        }
      }
    },
    "Parameters": {
      "BootstrapVersion": {
        "Type": "AWS::SSM::Parameter::Value<String>",
        "Default": "/cdk-bootstrap/hnb659fds/version",
        "Description": "Version of the CDK Bootstrap resources in this environment, automatically retrieved from SSM Parameter Store. [cdk:skip]"
      }
    },
    "Rules": {
      "CheckBootstrapVersion": {
        "Assertions": [
          {
            "Assert": {
              "Fn::Not": [
                {
                  "Fn::Contains": [
                    [
                      "1",
                      "2",
                      "3",
                      "4",
                      "5"
                    ],
                    {
                      "Ref": "BootstrapVersion"
                    }
                  ]
                }
              ]
            },
            "AssertDescription": "CDK bootstrap stack version 6 required. Please run 'cdk bootstrap' with a recent version of the CDK CLI."
          }
        ]
      }
    }
  },
  "compute": {
    "Resources": {
      "AdvancedCluster1EB9476A": {
        "Type": "AWS::ECS::Cluster",
        "Properties": {
          "ClusterName": "cdk-adv-aws-cdk-advanced-cluster",
          "ClusterSettings": [
            {
              "Name": "containerInsights",
              "Value": "enabled"
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "AdvancedClusterFB5FDE01": {
        "Type": "AWS::ECS::ClusterCapacityProviderAssociations",
        "Properties": {
          "CapacityProviders": [
            "FARGATE",
            "FARGATE_SPOT"
          ],
          "Cluster": {
            "Ref": "AdvancedCluster1EB9476A"
          },
          "DefaultCapacityProviderStrategy": []
        }
      },
      "ProductsLogGroup06F9A901": {
        "Type": "AWS::Logs::LogGroup",
        "Properties": {
          "LogGroupName": "/aws/ecs/cdk-adv-aws-cdk-advanced-products-service",
          "RetentionInDays": 7,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "AuditLogGroup6D13791A": {
        "Type": "AWS::Logs::LogGroup",
        "Properties": {
          "LogGroupName": "/aws/ecs/cdk-adv-aws-cdk-advanced-audit-service",
          "RetentionInDays": 7,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "InvoicesLogGroupD8AF39F4": {
        "Type": "AWS::Logs::LogGroup",
        "Properties": {
          "LogGroupName": "/aws/ecs/cdk-adv-aws-cdk-advanced-invoices-service",
          "RetentionInDays": 7,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "ProductsTaskRoleAF577AAC": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "ecs-tasks.amazonaws.com"
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Description": "Advanced lab Products task role: scoped data/messaging grants and X-Ray trace write",
          "RoleName": "cdk-adv-aws-cdk-advanced-products-task-role",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "ProductsTaskRoleDefaultPolicyEB76EC97": {
        "Type": "AWS::IAM::Policy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": [
                  "dynamodb:BatchGetItem",
                  "dynamodb:Query",
                  "dynamodb:GetItem",
                  "dynamodb:Scan",
                  "dynamodb:ConditionCheckItem",
                  "dynamodb:BatchWriteItem",
                  "dynamodb:PutItem",
                  "dynamodb:UpdateItem",
                  "dynamodb:DeleteItem",
                  "dynamodb:DescribeTable"
                ],
                "Effect": "Allow",
                "Resource": [
                  {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductsTable241ADBFFArn55D06E2D"
                  },
                  {
                    "Fn::Join": [
                      "",
                      [
                        {
                          "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductsTable241ADBFFArn55D06E2D"
                        },
                        "/index/*"
                      ]
                    ]
                  }
                ]
              },
              {
                "Action": [
                  "dynamodb:GetRecords",
                  "dynamodb:GetShardIterator"
                ],
                "Effect": "Allow",
                "Resource": [
                  {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductsTable241ADBFFArn55D06E2D"
                  },
                  {
                    "Fn::Join": [
                      "",
                      [
                        {
                          "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductsTable241ADBFFArn55D06E2D"
                        },
                        "/index/*"
                      ]
                    ]
                  }
                ]
              },
              {
                "Action": "sns:Publish",
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductEventsTopic2164919A1EE23678"
                }
              },
              {
                "Action": "sns:Publish",
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductFailureTopicFADB62BFAFD4E8E4"
                }
              },
              {
                "Action": [
                  "xray:PutTraceSegments",
                  "xray:PutTelemetryRecords",
                  "xray:GetSamplingRules",
                  "xray:GetSamplingTargets"
                ],
                "Effect": "Allow",
                "Resource": "*",
                "Sid": "XRayTraceWrite"
              }
            ],
            "Version": "2012-10-17"
          },
          "PolicyName": "ProductsTaskRoleDefaultPolicyEB76EC97",
          "Roles": [
            {
              "Ref": "ProductsTaskRoleAF577AAC"
            }
          ]
        }
      },
      "AuditTaskRole4989C992": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "ecs-tasks.amazonaws.com"
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Description": "Advanced lab Audit task role: scoped data/messaging grants and X-Ray trace write",
          "RoleName": "cdk-adv-aws-cdk-advanced-audit-task-role",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "AuditTaskRoleDefaultPolicy133AF96B": {
        "Type": "AWS::IAM::Policy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": [
                  "dynamodb:BatchGetItem",
                  "dynamodb:Query",
                  "dynamodb:GetItem",
                  "dynamodb:Scan",
                  "dynamodb:ConditionCheckItem",
                  "dynamodb:BatchWriteItem",
                  "dynamodb:PutItem",
                  "dynamodb:UpdateItem",
                  "dynamodb:DeleteItem",
                  "dynamodb:DescribeTable"
                ],
                "Effect": "Allow",
                "Resource": [
                  {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttAuditTableB07F8EEBArn953CD61D"
                  }
                ]
              },
              {
                "Action": [
                  "dynamodb:GetRecords",
                  "dynamodb:GetShardIterator"
                ],
                "Effect": "Allow",
                "Resource": [
                  {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttAuditTableB07F8EEBArn953CD61D"
                  }
                ]
              },
              {
                "Action": [
                  "sqs:ReceiveMessage",
                  "sqs:ChangeMessageVisibility",
                  "sqs:GetQueueUrl",
                  "sqs:DeleteMessage",
                  "sqs:GetQueueAttributes"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductEventsQueue3C4340E5Arn9C888075"
                }
              },
              {
                "Action": [
                  "sqs:SendMessage",
                  "sqs:GetQueueAttributes",
                  "sqs:GetQueueUrl"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductEventsDlq89DE295FArn44F5E304"
                }
              },
              {
                "Action": [
                  "sqs:ReceiveMessage",
                  "sqs:ChangeMessageVisibility",
                  "sqs:GetQueueUrl",
                  "sqs:DeleteMessage",
                  "sqs:GetQueueAttributes"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductFailureQueueC30A2250ArnBAA7A146"
                }
              },
              {
                "Action": [
                  "sqs:SendMessage",
                  "sqs:GetQueueAttributes",
                  "sqs:GetQueueUrl"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductFailureDlq76CE05E2Arn90194E20"
                }
              },
              {
                "Action": [
                  "xray:PutTraceSegments",
                  "xray:PutTelemetryRecords",
                  "xray:GetSamplingRules",
                  "xray:GetSamplingTargets"
                ],
                "Effect": "Allow",
                "Resource": "*",
                "Sid": "XRayTraceWrite"
              }
            ],
            "Version": "2012-10-17"
          },
          "PolicyName": "AuditTaskRoleDefaultPolicy133AF96B",
          "Roles": [
            {
              "Ref": "AuditTaskRole4989C992"
            }
          ]
        }
      },
      "InvoicesTaskRole02F15CBD": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "ecs-tasks.amazonaws.com"
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Description": "Advanced lab Invoices task role: scoped data/messaging grants and X-Ray trace write",
          "RoleName": "cdk-adv-aws-cdk-advanced-invoices-task-role",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "InvoicesTaskRoleDefaultPolicy6933D9D8": {
        "Type": "AWS::IAM::Policy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": [
                  "dynamodb:BatchGetItem",
                  "dynamodb:Query",
                  "dynamodb:GetItem",
                  "dynamodb:Scan",
                  "dynamodb:ConditionCheckItem",
                  "dynamodb:BatchWriteItem",
                  "dynamodb:PutItem",
                  "dynamodb:UpdateItem",
                  "dynamodb:DeleteItem",
                  "dynamodb:DescribeTable"
                ],
                "Effect": "Allow",
                "Resource": [
                  {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoicesTable011644E3Arn7C092917"
                  },
                  {
                    "Fn::Join": [
                      "",
                      [
                        {
                          "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoicesTable011644E3Arn7C092917"
                        },
                        "/index/*"
                      ]
                    ]
                  }
                ]
              },
              {
                "Action": [
                  "dynamodb:GetRecords",
                  "dynamodb:GetShardIterator"
                ],
                "Effect": "Allow",
                "Resource": [
                  {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoicesTable011644E3Arn7C092917"
                  },
                  {
                    "Fn::Join": [
                      "",
                      [
                        {
                          "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoicesTable011644E3Arn7C092917"
                        },
                        "/index/*"
                      ]
                    ]
                  }
                ]
              },
              {
                "Action": [
                  "sqs:ReceiveMessage",
                  "sqs:ChangeMessageVisibility",
                  "sqs:GetQueueUrl",
                  "sqs:DeleteMessage",
                  "sqs:GetQueueAttributes"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceEventsQueue17FA2460ArnE7E4B4B0"
                }
              },
              {
                "Action": [
                  "sqs:SendMessage",
                  "sqs:GetQueueAttributes",
                  "sqs:GetQueueUrl"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceEventsDlqBDF8BC46ArnA51159B9"
                }
              },
              {
                "Action": [
                  "s3:GetObject",
                  "s3:PutObject",
                  "s3:DeleteObject",
                  "s3:AbortMultipartUpload",
                  "s3:ListBucket",
                  "s3:GetBucketLocation"
                ],
                "Effect": "Allow",
                "Resource": [
                  {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceBucket0B5E66FAArn5A49854C"
                  },
                  {
                    "Fn::Join": [
                      "",
                      [
                        {
                          "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceBucket0B5E66FAArn5A49854C"
                        },
                        "/*"
                      ]
                    ]
                  }
                ],
                "Sid": "InvoiceBucketObjects"
              },
              {
                "Action": [
                  "xray:PutTraceSegments",
                  "xray:PutTelemetryRecords",
                  "xray:GetSamplingRules",
                  "xray:GetSamplingTargets"
                ],
                "Effect": "Allow",
                "Resource": "*",
                "Sid": "XRayTraceWrite"
              }
            ],
            "Version": "2012-10-17"
          },
          "PolicyName": "InvoicesTaskRoleDefaultPolicy6933D9D8",
          "Roles": [
            {
              "Ref": "InvoicesTaskRole02F15CBD"
            }
          ]
        }
      },
      "ProductsServiceExecutionRoleCC17FB66": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "ecs-tasks.amazonaws.com"
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Description": "Advanced lab products execution role: pull image and write logs only",
          "RoleName": "cdk-adv-aws-cdk-advanced-products-execution-role",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "ProductsServiceExecutionRoleDefaultPolicy1035FD6F": {
        "Type": "AWS::IAM::Policy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": [
                  "ecr:BatchCheckLayerAvailability",
                  "ecr:GetDownloadUrlForLayer",
                  "ecr:BatchGetImage"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttProductsRepository3AD13E61Arn3143CFA9"
                }
              },
              {
                "Action": "ecr:GetAuthorizationToken",
                "Effect": "Allow",
                "Resource": "*"
              },
              {
                "Action": [
                  "logs:CreateLogStream",
                  "logs:PutLogEvents"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::GetAtt": [
                    "ProductsLogGroup06F9A901",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "PolicyName": "ProductsServiceExecutionRoleDefaultPolicy1035FD6F",
          "Roles": [
            {
              "Ref": "ProductsServiceExecutionRoleCC17FB66"
            }
          ]
        }
      },
      "ProductsServiceTaskDefinition8804B101": {
        "Type": "AWS::ECS::TaskDefinition",
        "Properties": {
          "ContainerDefinitions": [
            {
              "Environment": [
                {
                  "Name": "CATALOG_TABLE_NAME",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductsTable241ADBFF4DFBD40D"
                  }
                },
                {
                  "Name": "CATALOG_DYNAMODB_ENDPOINT",
                  "Value": " "
                },
                {
                  "Name": "CATALOG_DYNAMODB_REGION",
                  "Value": {
                    "Ref": "AWS::Region"
                  }
                },
                {
                  "Name": "CATALOG_DYNAMODB_ACCESS_KEY",
                  "Value": " "
                },
                {
                  "Name": "CATALOG_DYNAMODB_SECRET_KEY",
                  "Value": " "
                },
                {
                  "Name": "CATALOG_AUTO_CREATE_TABLE",
                  "Value": "false"
                },
                {
                  "Name": "PRODUCTS_TABLE_NAME",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductsTable241ADBFF4DFBD40D"
                  }
                },
                {
                  "Name": "INVOICE_BUCKET_NAME",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoiceBucket0B5E66FA0F4E0EAF"
                  }
                },
                {
                  "Name": "PRODUCT_EVENTS_TOPIC_ARN",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductEventsTopic2164919A1EE23678"
                  }
                },
                {
                  "Name": "PRODUCT_FAILURE_TOPIC_ARN",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductFailureTopicFADB62BFAFD4E8E4"
                  }
                },
                {
                  "Name": "ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED",
                  "Value": "false"
                },
                {
                  "Name": "KAFKA_BOOTSTRAP_SERVERS",
                  "Value": "127.0.0.1:19092"
                },
                {
                  "Name": "OAUTH_ISSUER_URI",
                  "Value": "https://issuer.invalid/realms/ecommerce"
                },
                {
                  "Name": "OAUTH_AUDIENCE",
                  "Value": "catalog-service"
                },
                {
                  "Name": "AWS_REGION",
                  "Value": {
                    "Ref": "AWS::Region"
                  }
                },
                {
                  "Name": "AWS_XRAY_DAEMON_ADDRESS",
                  "Value": "127.0.0.1:2000"
                },
                {
                  "Name": "AWS_XRAY_CONTEXT_MISSING",
                  "Value": "LOG_ERROR"
                },
                {
                  "Name": "AWS_XRAY_TRACING_NAME",
                  "Value": "cdk-adv-aws-cdk-advanced-products"
                }
              ],
              "Essential": true,
              "Image": {
                "Fn::Join": [
                  "",
                  [
                    {
                      "Fn::Select": [
                        4,
                        {
                          "Fn::Split": [
                            ":",
                            {
                              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttProductsRepository3AD13E61Arn3143CFA9"
                            }
                          ]
                        }
                      ]
                    },
                    ".dkr.ecr.",
                    {
                      "Fn::Select": [
                        3,
                        {
                          "Fn::Split": [
                            ":",
                            {
                              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttProductsRepository3AD13E61Arn3143CFA9"
                            }
                          ]
                        }
                      ]
                    },
                    ".",
                    {
                      "Ref": "AWS::URLSuffix"
                    },
                    "/",
                    {
                      "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputRefProductsRepository3AD13E6130EC4C9C"
                    },
                    ":latest"
                  ]
                ]
              },
              "LogConfiguration": {
                "LogDriver": "awslogs",
                "Options": {
                  "awslogs-group": {
                    "Ref": "ProductsLogGroup06F9A901"
                  },
                  "awslogs-stream-prefix": "products",
                  "awslogs-region": {
                    "Ref": "AWS::Region"
                  }
                }
              },
              "Name": "products-service",
              "PortMappings": [
                {
                  "ContainerPort": 8080,
                  "Protocol": "tcp"
                }
              ],
              "StopTimeout": 30,
              "User": "10001"
            },
            {
              "Environment": [
                {
                  "Name": "AWS_REGION",
                  "Value": {
                    "Ref": "AWS::Region"
                  }
                }
              ],
              "Essential": false,
              "Image": "public.ecr.aws/xray/aws-xray-daemon:3.3.15",
              "LogConfiguration": {
                "LogDriver": "awslogs",
                "Options": {
                  "awslogs-group": {
                    "Ref": "ProductsLogGroup06F9A901"
                  },
                  "awslogs-stream-prefix": "xray",
                  "awslogs-region": {
                    "Ref": "AWS::Region"
                  }
                }
              },
              "MemoryReservation": 64,
              "Name": "xray-daemon"
            }
          ],
          "Cpu": "512",
          "ExecutionRoleArn": {
            "Fn::GetAtt": [
              "ProductsServiceExecutionRoleCC17FB66",
              "Arn"
            ]
          },
          "Family": "cdk-adv-aws-cdk-advanced-products",
          "Memory": "1024",
          "NetworkMode": "awsvpc",
          "RequiresCompatibilities": [
            "FARGATE"
          ],
          "RuntimePlatform": {
            "CpuArchitecture": "X86_64",
            "OperatingSystemFamily": "LINUX"
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TaskRoleArn": {
            "Fn::GetAtt": [
              "ProductsTaskRoleAF577AAC",
              "Arn"
            ]
          }
        }
      },
      "ProductsServiceDC973D0F": {
        "Type": "AWS::ECS::Service",
        "Properties": {
          "Cluster": {
            "Ref": "AdvancedCluster1EB9476A"
          },
          "DeploymentConfiguration": {
            "Alarms": {
              "AlarmNames": [],
              "Enable": false,
              "Rollback": false
            },
            "DeploymentCircuitBreaker": {
              "Enable": true,
              "Rollback": true
            },
            "MaximumPercent": 100,
            "MinimumHealthyPercent": 0
          },
          "DeploymentController": {
            "Type": "ECS"
          },
          "DesiredCount": 1,
          "EnableECSManagedTags": false,
          "EnableExecuteCommand": false,
          "HealthCheckGracePeriodSeconds": 60,
          "LaunchType": "FARGATE",
          "LoadBalancers": [
            {
              "ContainerName": "products-service",
              "ContainerPort": 8080,
              "TargetGroupArn": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefNlbProductsTargetGroup0387CE719C622518"
              }
            },
            {
              "ContainerName": "products-service",
              "ContainerPort": 8080,
              "TargetGroupArn": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefAlbProductsTargetGroup037F645858DFDFA3"
              }
            }
          ],
          "NetworkConfiguration": {
            "AwsvpcConfiguration": {
              "AssignPublicIp": "DISABLED",
              "SecurityGroups": [
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputFnGetAttServiceSecurityGroup61DE1A49GroupIdF955CEC9"
                }
              ],
              "Subnets": [
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925973BB943"
                },
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB8B90EDD7"
                }
              ]
            }
          },
          "ServiceName": "cdk-adv-aws-cdk-advanced-products",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TaskDefinition": {
            "Ref": "ProductsServiceTaskDefinition8804B101"
          }
        },
        "DependsOn": [
          "ProductsTaskRoleDefaultPolicyEB76EC97",
          "ProductsTaskRoleAF577AAC"
        ]
      },
      "ProductsServiceTaskCountTargetC7819DE6": {
        "Type": "AWS::ApplicationAutoScaling::ScalableTarget",
        "Properties": {
          "MaxCapacity": 4,
          "MinCapacity": 1,
          "ResourceId": {
            "Fn::Join": [
              "",
              [
                "service/",
                {
                  "Ref": "AdvancedCluster1EB9476A"
                },
                "/",
                {
                  "Fn::GetAtt": [
                    "ProductsServiceDC973D0F",
                    "Name"
                  ]
                }
              ]
            ]
          },
          "RoleARN": {
            "Fn::Join": [
              "",
              [
                "arn:",
                {
                  "Ref": "AWS::Partition"
                },
                ":iam::",
                {
                  "Ref": "AWS::AccountId"
                },
                ":role/aws-service-role/ecs.application-autoscaling.amazonaws.com/AWSServiceRoleForApplicationAutoScaling_ECSService"
              ]
            ]
          },
          "ScalableDimension": "ecs:service:DesiredCount",
          "ServiceNamespace": "ecs",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "DependsOn": [
          "ProductsTaskRoleDefaultPolicyEB76EC97",
          "ProductsTaskRoleAF577AAC"
        ]
      },
      "ProductsServiceTaskCountTargetProductsServiceCpuTargetE03EB34E": {
        "Type": "AWS::ApplicationAutoScaling::ScalingPolicy",
        "Properties": {
          "PolicyName": "EcomCdkAdvawscdkadvancedComputeProductsServiceTaskCountTargetProductsServiceCpuTarget983E7F62",
          "PolicyType": "TargetTrackingScaling",
          "ScalingTargetId": {
            "Ref": "ProductsServiceTaskCountTargetC7819DE6"
          },
          "TargetTrackingScalingPolicyConfiguration": {
            "PredefinedMetricSpecification": {
              "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
            },
            "ScaleInCooldown": 300,
            "ScaleOutCooldown": 60,
            "TargetValue": 70
          }
        },
        "DependsOn": [
          "ProductsTaskRoleDefaultPolicyEB76EC97",
          "ProductsTaskRoleAF577AAC"
        ]
      },
      "ProductsServiceTaskCountTargetProductsServiceMemoryTarget8EB38142": {
        "Type": "AWS::ApplicationAutoScaling::ScalingPolicy",
        "Properties": {
          "PolicyName": "EcomCdkAdvawscdkadvancedComputeProductsServiceTaskCountTargetProductsServiceMemoryTargetACC2B00C",
          "PolicyType": "TargetTrackingScaling",
          "ScalingTargetId": {
            "Ref": "ProductsServiceTaskCountTargetC7819DE6"
          },
          "TargetTrackingScalingPolicyConfiguration": {
            "PredefinedMetricSpecification": {
              "PredefinedMetricType": "ECSServiceAverageMemoryUtilization"
            },
            "ScaleInCooldown": 300,
            "ScaleOutCooldown": 60,
            "TargetValue": 80
          }
        },
        "DependsOn": [
          "ProductsTaskRoleDefaultPolicyEB76EC97",
          "ProductsTaskRoleAF577AAC"
        ]
      },
      "AuditServiceExecutionRole9B8AE29B": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "ecs-tasks.amazonaws.com"
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Description": "Advanced lab audit execution role: pull image and write logs only",
          "RoleName": "cdk-adv-aws-cdk-advanced-audit-execution-role",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "AuditServiceExecutionRoleDefaultPolicy9AA5C489": {
        "Type": "AWS::IAM::Policy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": [
                  "ecr:BatchCheckLayerAvailability",
                  "ecr:GetDownloadUrlForLayer",
                  "ecr:BatchGetImage"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttAuditRepositoryF07AB735Arn0C071220"
                }
              },
              {
                "Action": "ecr:GetAuthorizationToken",
                "Effect": "Allow",
                "Resource": "*"
              },
              {
                "Action": [
                  "logs:CreateLogStream",
                  "logs:PutLogEvents"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::GetAtt": [
                    "AuditLogGroup6D13791A",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "PolicyName": "AuditServiceExecutionRoleDefaultPolicy9AA5C489",
          "Roles": [
            {
              "Ref": "AuditServiceExecutionRole9B8AE29B"
            }
          ]
        }
      },
      "AuditServiceTaskDefinitionE48FE48C": {
        "Type": "AWS::ECS::TaskDefinition",
        "Properties": {
          "ContainerDefinitions": [
            {
              "Environment": [
                {
                  "Name": "AUDIT_TABLE_NAME",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefAuditTableB07F8EEB58E4840A"
                  }
                },
                {
                  "Name": "PRODUCT_EVENTS_QUEUE_URL",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductEventsQueue3C4340E57CB6D55A"
                  }
                },
                {
                  "Name": "PRODUCT_EVENTS_DLQ_URL",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductEventsDlq89DE295F855368D9"
                  }
                },
                {
                  "Name": "PRODUCT_FAILURE_QUEUE_URL",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductFailureQueueC30A22506D14053E"
                  }
                },
                {
                  "Name": "PRODUCT_FAILURE_DLQ_URL",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductFailureDlq76CE05E2A4A7F329"
                  }
                },
                {
                  "Name": "ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED",
                  "Value": "false"
                },
                {
                  "Name": "KAFKA_BOOTSTRAP_SERVERS",
                  "Value": "127.0.0.1:19092"
                },
                {
                  "Name": "OAUTH_ISSUER_URI",
                  "Value": "https://issuer.invalid/realms/ecommerce"
                },
                {
                  "Name": "OAUTH_AUDIENCE",
                  "Value": "audit-service"
                },
                {
                  "Name": "AWS_REGION",
                  "Value": {
                    "Ref": "AWS::Region"
                  }
                },
                {
                  "Name": "AWS_XRAY_DAEMON_ADDRESS",
                  "Value": "127.0.0.1:2000"
                },
                {
                  "Name": "AWS_XRAY_CONTEXT_MISSING",
                  "Value": "LOG_ERROR"
                },
                {
                  "Name": "AWS_XRAY_TRACING_NAME",
                  "Value": "cdk-adv-aws-cdk-advanced-audit"
                }
              ],
              "Essential": true,
              "Image": {
                "Fn::Join": [
                  "",
                  [
                    {
                      "Fn::Select": [
                        4,
                        {
                          "Fn::Split": [
                            ":",
                            {
                              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttAuditRepositoryF07AB735Arn0C071220"
                            }
                          ]
                        }
                      ]
                    },
                    ".dkr.ecr.",
                    {
                      "Fn::Select": [
                        3,
                        {
                          "Fn::Split": [
                            ":",
                            {
                              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttAuditRepositoryF07AB735Arn0C071220"
                            }
                          ]
                        }
                      ]
                    },
                    ".",
                    {
                      "Ref": "AWS::URLSuffix"
                    },
                    "/",
                    {
                      "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputRefAuditRepositoryF07AB735003AFFA8"
                    },
                    ":latest"
                  ]
                ]
              },
              "LogConfiguration": {
                "LogDriver": "awslogs",
                "Options": {
                  "awslogs-group": {
                    "Ref": "AuditLogGroup6D13791A"
                  },
                  "awslogs-stream-prefix": "audit",
                  "awslogs-region": {
                    "Ref": "AWS::Region"
                  }
                }
              },
              "Name": "audit-service",
              "PortMappings": [
                {
                  "ContainerPort": 8080,
                  "Protocol": "tcp"
                }
              ],
              "StopTimeout": 30,
              "User": "10001"
            },
            {
              "Environment": [
                {
                  "Name": "AWS_REGION",
                  "Value": {
                    "Ref": "AWS::Region"
                  }
                }
              ],
              "Essential": false,
              "Image": "public.ecr.aws/xray/aws-xray-daemon:3.3.15",
              "LogConfiguration": {
                "LogDriver": "awslogs",
                "Options": {
                  "awslogs-group": {
                    "Ref": "AuditLogGroup6D13791A"
                  },
                  "awslogs-stream-prefix": "xray",
                  "awslogs-region": {
                    "Ref": "AWS::Region"
                  }
                }
              },
              "MemoryReservation": 64,
              "Name": "xray-daemon"
            }
          ],
          "Cpu": "512",
          "ExecutionRoleArn": {
            "Fn::GetAtt": [
              "AuditServiceExecutionRole9B8AE29B",
              "Arn"
            ]
          },
          "Family": "cdk-adv-aws-cdk-advanced-audit",
          "Memory": "1024",
          "NetworkMode": "awsvpc",
          "RequiresCompatibilities": [
            "FARGATE"
          ],
          "RuntimePlatform": {
            "CpuArchitecture": "X86_64",
            "OperatingSystemFamily": "LINUX"
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TaskRoleArn": {
            "Fn::GetAtt": [
              "AuditTaskRole4989C992",
              "Arn"
            ]
          }
        }
      },
      "AuditServiceE2BB7D9C": {
        "Type": "AWS::ECS::Service",
        "Properties": {
          "Cluster": {
            "Ref": "AdvancedCluster1EB9476A"
          },
          "DeploymentConfiguration": {
            "Alarms": {
              "AlarmNames": [],
              "Enable": false,
              "Rollback": false
            },
            "DeploymentCircuitBreaker": {
              "Enable": true,
              "Rollback": true
            },
            "MaximumPercent": 100,
            "MinimumHealthyPercent": 0
          },
          "DeploymentController": {
            "Type": "ECS"
          },
          "DesiredCount": 1,
          "EnableECSManagedTags": false,
          "EnableExecuteCommand": false,
          "HealthCheckGracePeriodSeconds": 60,
          "LaunchType": "FARGATE",
          "LoadBalancers": [
            {
              "ContainerName": "audit-service",
              "ContainerPort": 8080,
              "TargetGroupArn": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefNlbAuditTargetGroupA089EF7834ADB6FD"
              }
            },
            {
              "ContainerName": "audit-service",
              "ContainerPort": 8080,
              "TargetGroupArn": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefAlbAuditTargetGroup8B2E58D07C12A117"
              }
            }
          ],
          "NetworkConfiguration": {
            "AwsvpcConfiguration": {
              "AssignPublicIp": "DISABLED",
              "SecurityGroups": [
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputFnGetAttServiceSecurityGroup61DE1A49GroupIdF955CEC9"
                }
              ],
              "Subnets": [
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925973BB943"
                },
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB8B90EDD7"
                }
              ]
            }
          },
          "ServiceName": "cdk-adv-aws-cdk-advanced-audit",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TaskDefinition": {
            "Ref": "AuditServiceTaskDefinitionE48FE48C"
          }
        },
        "DependsOn": [
          "AuditTaskRoleDefaultPolicy133AF96B",
          "AuditTaskRole4989C992"
        ]
      },
      "AuditServiceTaskCountTargetCDEEC617": {
        "Type": "AWS::ApplicationAutoScaling::ScalableTarget",
        "Properties": {
          "MaxCapacity": 4,
          "MinCapacity": 1,
          "ResourceId": {
            "Fn::Join": [
              "",
              [
                "service/",
                {
                  "Ref": "AdvancedCluster1EB9476A"
                },
                "/",
                {
                  "Fn::GetAtt": [
                    "AuditServiceE2BB7D9C",
                    "Name"
                  ]
                }
              ]
            ]
          },
          "RoleARN": {
            "Fn::Join": [
              "",
              [
                "arn:",
                {
                  "Ref": "AWS::Partition"
                },
                ":iam::",
                {
                  "Ref": "AWS::AccountId"
                },
                ":role/aws-service-role/ecs.application-autoscaling.amazonaws.com/AWSServiceRoleForApplicationAutoScaling_ECSService"
              ]
            ]
          },
          "ScalableDimension": "ecs:service:DesiredCount",
          "ServiceNamespace": "ecs",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "DependsOn": [
          "AuditTaskRoleDefaultPolicy133AF96B",
          "AuditTaskRole4989C992"
        ]
      },
      "AuditServiceTaskCountTargetAuditServiceCpuTarget2EB3A229": {
        "Type": "AWS::ApplicationAutoScaling::ScalingPolicy",
        "Properties": {
          "PolicyName": "EcomCdkAdvawscdkadvancedComputeAuditServiceTaskCountTargetAuditServiceCpuTarget9DE32C90",
          "PolicyType": "TargetTrackingScaling",
          "ScalingTargetId": {
            "Ref": "AuditServiceTaskCountTargetCDEEC617"
          },
          "TargetTrackingScalingPolicyConfiguration": {
            "PredefinedMetricSpecification": {
              "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
            },
            "ScaleInCooldown": 300,
            "ScaleOutCooldown": 60,
            "TargetValue": 70
          }
        },
        "DependsOn": [
          "AuditTaskRoleDefaultPolicy133AF96B",
          "AuditTaskRole4989C992"
        ]
      },
      "AuditServiceTaskCountTargetAuditServiceMemoryTargetD89004F1": {
        "Type": "AWS::ApplicationAutoScaling::ScalingPolicy",
        "Properties": {
          "PolicyName": "EcomCdkAdvawscdkadvancedComputeAuditServiceTaskCountTargetAuditServiceMemoryTargetE7930BA5",
          "PolicyType": "TargetTrackingScaling",
          "ScalingTargetId": {
            "Ref": "AuditServiceTaskCountTargetCDEEC617"
          },
          "TargetTrackingScalingPolicyConfiguration": {
            "PredefinedMetricSpecification": {
              "PredefinedMetricType": "ECSServiceAverageMemoryUtilization"
            },
            "ScaleInCooldown": 300,
            "ScaleOutCooldown": 60,
            "TargetValue": 80
          }
        },
        "DependsOn": [
          "AuditTaskRoleDefaultPolicy133AF96B",
          "AuditTaskRole4989C992"
        ]
      },
      "InvoicesServiceExecutionRole51D23B02": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "ecs-tasks.amazonaws.com"
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "Description": "Advanced lab invoices execution role: pull image and write logs only",
          "RoleName": "cdk-adv-aws-cdk-advanced-invoices-execution-role",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "InvoicesServiceExecutionRoleDefaultPolicy45D4D21A": {
        "Type": "AWS::IAM::Policy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": [
                  "ecr:BatchCheckLayerAvailability",
                  "ecr:GetDownloadUrlForLayer",
                  "ecr:BatchGetImage"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttInvoicesRepositoryDC7EAF9CArn508B2269"
                }
              },
              {
                "Action": "ecr:GetAuthorizationToken",
                "Effect": "Allow",
                "Resource": "*"
              },
              {
                "Action": [
                  "logs:CreateLogStream",
                  "logs:PutLogEvents"
                ],
                "Effect": "Allow",
                "Resource": {
                  "Fn::GetAtt": [
                    "InvoicesLogGroupD8AF39F4",
                    "Arn"
                  ]
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "PolicyName": "InvoicesServiceExecutionRoleDefaultPolicy45D4D21A",
          "Roles": [
            {
              "Ref": "InvoicesServiceExecutionRole51D23B02"
            }
          ]
        }
      },
      "InvoicesServiceTaskDefinition1C32D223": {
        "Type": "AWS::ECS::TaskDefinition",
        "Properties": {
          "ContainerDefinitions": [
            {
              "Environment": [
                {
                  "Name": "INVOICES_TABLE_NAME",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoicesTable011644E32F1EBDD1"
                  }
                },
                {
                  "Name": "INVOICE_QUEUE_URL",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoiceEventsQueue17FA2460C7F472CE"
                  }
                },
                {
                  "Name": "INVOICE_DLQ_URL",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoiceEventsDlqBDF8BC46B0B4D305"
                  }
                },
                {
                  "Name": "INVOICE_BUCKET_NAME",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoiceBucket0B5E66FA0F4E0EAF"
                  }
                },
                {
                  "Name": "INVOICE_STORAGE_BUCKET",
                  "Value": {
                    "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoiceBucket0B5E66FA0F4E0EAF"
                  }
                },
                {
                  "Name": "ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED",
                  "Value": "false"
                },
                {
                  "Name": "KAFKA_BOOTSTRAP_SERVERS",
                  "Value": "127.0.0.1:19092"
                },
                {
                  "Name": "OAUTH_ISSUER_URI",
                  "Value": "https://issuer.invalid/realms/ecommerce"
                },
                {
                  "Name": "OAUTH_AUDIENCE",
                  "Value": "invoice-service"
                },
                {
                  "Name": "AWS_REGION",
                  "Value": {
                    "Ref": "AWS::Region"
                  }
                },
                {
                  "Name": "AWS_XRAY_DAEMON_ADDRESS",
                  "Value": "127.0.0.1:2000"
                },
                {
                  "Name": "AWS_XRAY_CONTEXT_MISSING",
                  "Value": "LOG_ERROR"
                },
                {
                  "Name": "AWS_XRAY_TRACING_NAME",
                  "Value": "cdk-adv-aws-cdk-advanced-invoices"
                }
              ],
              "Essential": true,
              "Image": {
                "Fn::Join": [
                  "",
                  [
                    {
                      "Fn::Select": [
                        4,
                        {
                          "Fn::Split": [
                            ":",
                            {
                              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttInvoicesRepositoryDC7EAF9CArn508B2269"
                            }
                          ]
                        }
                      ]
                    },
                    ".dkr.ecr.",
                    {
                      "Fn::Select": [
                        3,
                        {
                          "Fn::Split": [
                            ":",
                            {
                              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputFnGetAttInvoicesRepositoryDC7EAF9CArn508B2269"
                            }
                          ]
                        }
                      ]
                    },
                    ".",
                    {
                      "Ref": "AWS::URLSuffix"
                    },
                    "/",
                    {
                      "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Ecr:ExportsOutputRefInvoicesRepositoryDC7EAF9CF855598C"
                    },
                    ":latest"
                  ]
                ]
              },
              "LogConfiguration": {
                "LogDriver": "awslogs",
                "Options": {
                  "awslogs-group": {
                    "Ref": "InvoicesLogGroupD8AF39F4"
                  },
                  "awslogs-stream-prefix": "invoices",
                  "awslogs-region": {
                    "Ref": "AWS::Region"
                  }
                }
              },
              "Name": "invoices-service",
              "PortMappings": [
                {
                  "ContainerPort": 8080,
                  "Protocol": "tcp"
                }
              ],
              "StopTimeout": 30,
              "User": "10001"
            },
            {
              "Environment": [
                {
                  "Name": "AWS_REGION",
                  "Value": {
                    "Ref": "AWS::Region"
                  }
                }
              ],
              "Essential": false,
              "Image": "public.ecr.aws/xray/aws-xray-daemon:3.3.15",
              "LogConfiguration": {
                "LogDriver": "awslogs",
                "Options": {
                  "awslogs-group": {
                    "Ref": "InvoicesLogGroupD8AF39F4"
                  },
                  "awslogs-stream-prefix": "xray",
                  "awslogs-region": {
                    "Ref": "AWS::Region"
                  }
                }
              },
              "MemoryReservation": 64,
              "Name": "xray-daemon"
            }
          ],
          "Cpu": "512",
          "ExecutionRoleArn": {
            "Fn::GetAtt": [
              "InvoicesServiceExecutionRole51D23B02",
              "Arn"
            ]
          },
          "Family": "cdk-adv-aws-cdk-advanced-invoices",
          "Memory": "1024",
          "NetworkMode": "awsvpc",
          "RequiresCompatibilities": [
            "FARGATE"
          ],
          "RuntimePlatform": {
            "CpuArchitecture": "X86_64",
            "OperatingSystemFamily": "LINUX"
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TaskRoleArn": {
            "Fn::GetAtt": [
              "InvoicesTaskRole02F15CBD",
              "Arn"
            ]
          }
        }
      },
      "InvoicesService6C980C2E": {
        "Type": "AWS::ECS::Service",
        "Properties": {
          "Cluster": {
            "Ref": "AdvancedCluster1EB9476A"
          },
          "DeploymentConfiguration": {
            "Alarms": {
              "AlarmNames": [],
              "Enable": false,
              "Rollback": false
            },
            "DeploymentCircuitBreaker": {
              "Enable": true,
              "Rollback": true
            },
            "MaximumPercent": 100,
            "MinimumHealthyPercent": 0
          },
          "DeploymentController": {
            "Type": "ECS"
          },
          "DesiredCount": 1,
          "EnableECSManagedTags": false,
          "EnableExecuteCommand": false,
          "HealthCheckGracePeriodSeconds": 60,
          "LaunchType": "FARGATE",
          "LoadBalancers": [
            {
              "ContainerName": "invoices-service",
              "ContainerPort": 8080,
              "TargetGroupArn": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefNlbInvoicesTargetGroup022325E548160EFD"
              }
            },
            {
              "ContainerName": "invoices-service",
              "ContainerPort": 8080,
              "TargetGroupArn": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefAlbInvoicesTargetGroupB31836FB916CE41D"
              }
            }
          ],
          "NetworkConfiguration": {
            "AwsvpcConfiguration": {
              "AssignPublicIp": "DISABLED",
              "SecurityGroups": [
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputFnGetAttServiceSecurityGroup61DE1A49GroupIdF955CEC9"
                }
              ],
              "Subnets": [
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925973BB943"
                },
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB8B90EDD7"
                }
              ]
            }
          },
          "ServiceName": "cdk-adv-aws-cdk-advanced-invoices",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TaskDefinition": {
            "Ref": "InvoicesServiceTaskDefinition1C32D223"
          }
        },
        "DependsOn": [
          "InvoicesTaskRoleDefaultPolicy6933D9D8",
          "InvoicesTaskRole02F15CBD"
        ]
      },
      "InvoicesServiceTaskCountTarget63C07969": {
        "Type": "AWS::ApplicationAutoScaling::ScalableTarget",
        "Properties": {
          "MaxCapacity": 4,
          "MinCapacity": 1,
          "ResourceId": {
            "Fn::Join": [
              "",
              [
                "service/",
                {
                  "Ref": "AdvancedCluster1EB9476A"
                },
                "/",
                {
                  "Fn::GetAtt": [
                    "InvoicesService6C980C2E",
                    "Name"
                  ]
                }
              ]
            ]
          },
          "RoleARN": {
            "Fn::Join": [
              "",
              [
                "arn:",
                {
                  "Ref": "AWS::Partition"
                },
                ":iam::",
                {
                  "Ref": "AWS::AccountId"
                },
                ":role/aws-service-role/ecs.application-autoscaling.amazonaws.com/AWSServiceRoleForApplicationAutoScaling_ECSService"
              ]
            ]
          },
          "ScalableDimension": "ecs:service:DesiredCount",
          "ServiceNamespace": "ecs",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "DependsOn": [
          "InvoicesTaskRoleDefaultPolicy6933D9D8",
          "InvoicesTaskRole02F15CBD"
        ]
      },
      "InvoicesServiceTaskCountTargetInvoicesServiceCpuTargetAB2527C5": {
        "Type": "AWS::ApplicationAutoScaling::ScalingPolicy",
        "Properties": {
          "PolicyName": "EcomCdkAdvawscdkadvancedComputeInvoicesServiceTaskCountTargetInvoicesServiceCpuTarget32C076C7",
          "PolicyType": "TargetTrackingScaling",
          "ScalingTargetId": {
            "Ref": "InvoicesServiceTaskCountTarget63C07969"
          },
          "TargetTrackingScalingPolicyConfiguration": {
            "PredefinedMetricSpecification": {
              "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
            },
            "ScaleInCooldown": 300,
            "ScaleOutCooldown": 60,
            "TargetValue": 70
          }
        },
        "DependsOn": [
          "InvoicesTaskRoleDefaultPolicy6933D9D8",
          "InvoicesTaskRole02F15CBD"
        ]
      },
      "InvoicesServiceTaskCountTargetInvoicesServiceMemoryTargetEE661AC1": {
        "Type": "AWS::ApplicationAutoScaling::ScalingPolicy",
        "Properties": {
          "PolicyName": "EcomCdkAdvawscdkadvancedComputeInvoicesServiceTaskCountTargetInvoicesServiceMemoryTarget30D583BF",
          "PolicyType": "TargetTrackingScaling",
          "ScalingTargetId": {
            "Ref": "InvoicesServiceTaskCountTarget63C07969"
          },
          "TargetTrackingScalingPolicyConfiguration": {
            "PredefinedMetricSpecification": {
              "PredefinedMetricType": "ECSServiceAverageMemoryUtilization"
            },
            "ScaleInCooldown": 300,
            "ScaleOutCooldown": 60,
            "TargetValue": 80
          }
        },
        "DependsOn": [
          "InvoicesTaskRoleDefaultPolicy6933D9D8",
          "InvoicesTaskRole02F15CBD"
        ]
      }
    },
    "Outputs": {
      "ClusterName": {
        "Value": {
          "Ref": "AdvancedCluster1EB9476A"
        }
      },
      "ProductsServiceName": {
        "Value": {
          "Fn::GetAtt": [
            "ProductsServiceDC973D0F",
            "Name"
          ]
        }
      },
      "AuditServiceName": {
        "Value": {
          "Fn::GetAtt": [
            "AuditServiceE2BB7D9C",
            "Name"
          ]
        }
      },
      "InvoicesServiceName": {
        "Value": {
          "Fn::GetAtt": [
            "InvoicesService6C980C2E",
            "Name"
          ]
        }
      },
      "ExportsOutputRefAdvancedCluster1EB9476AED878E22": {
        "Value": {
          "Ref": "AdvancedCluster1EB9476A"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
        }
      },
      "ExportsOutputFnGetAttProductsServiceDC973D0FName648435FC": {
        "Value": {
          "Fn::GetAtt": [
            "ProductsServiceDC973D0F",
            "Name"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttProductsServiceDC973D0FName648435FC"
        }
      },
      "ExportsOutputFnGetAttAuditServiceE2BB7D9CName04AC3C21": {
        "Value": {
          "Fn::GetAtt": [
            "AuditServiceE2BB7D9C",
            "Name"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttAuditServiceE2BB7D9CName04AC3C21"
        }
      },
      "ExportsOutputFnGetAttInvoicesService6C980C2EName579A2EAE": {
        "Value": {
          "Fn::GetAtt": [
            "InvoicesService6C980C2E",
            "Name"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttInvoicesService6C980C2EName579A2EAE"
        }
      }
    },
    "Parameters": {
      "BootstrapVersion": {
        "Type": "AWS::SSM::Parameter::Value<String>",
        "Default": "/cdk-bootstrap/hnb659fds/version",
        "Description": "Version of the CDK Bootstrap resources in this environment, automatically retrieved from SSM Parameter Store. [cdk:skip]"
      }
    },
    "Rules": {
      "CheckBootstrapVersion": {
        "Assertions": [
          {
            "Assert": {
              "Fn::Not": [
                {
                  "Fn::Contains": [
                    [
                      "1",
                      "2",
                      "3",
                      "4",
                      "5"
                    ],
                    {
                      "Ref": "BootstrapVersion"
                    }
                  ]
                }
              ]
            },
            "AssertDescription": "CDK bootstrap stack version 6 required. Please run 'cdk bootstrap' with a recent version of the CDK CLI."
          }
        ]
      }
    }
  },
  "edge": {
    "Resources": {
      "PublicAlb84330974": {
        "Type": "AWS::ElasticLoadBalancingV2::LoadBalancer",
        "Properties": {
          "LoadBalancerAttributes": [
            {
              "Key": "deletion_protection.enabled",
              "Value": "false"
            },
            {
              "Key": "routing.http2.enabled",
              "Value": "true"
            },
            {
              "Key": "idle_timeout.timeout_seconds",
              "Value": "60"
            },
            {
              "Key": "routing.http.drop_invalid_header_fields.enabled",
              "Value": "true"
            }
          ],
          "Name": "cdk-adv-aws-cdk-advanced-alb",
          "Scheme": "internet-facing",
          "SecurityGroups": [
            {
              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputFnGetAttAlbSecurityGroup86A59E99GroupIdE3A37BC7"
            }
          ],
          "Subnets": [
            {
              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedpublicSubnet1Subnet2DF0EDEB1089A332"
            },
            {
              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedpublicSubnet2Subnet7A3ACF3059616FC1"
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Type": "application"
        }
      },
      "PublicAlbHttpListener347FBA68": {
        "Type": "AWS::ElasticLoadBalancingV2::Listener",
        "Properties": {
          "DefaultActions": [
            {
              "TargetGroupArn": {
                "Ref": "AlbProductsTargetGroup037F6458"
              },
              "Type": "forward"
            }
          ],
          "LoadBalancerArn": {
            "Ref": "PublicAlb84330974"
          },
          "Port": 80,
          "Protocol": "HTTP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "PublicAlbHttpListenerAuditRuleRule2DA92C0D": {
        "Type": "AWS::ElasticLoadBalancingV2::ListenerRule",
        "Properties": {
          "Actions": [
            {
              "TargetGroupArn": {
                "Ref": "AlbAuditTargetGroup8B2E58D0"
              },
              "Type": "forward"
            }
          ],
          "Conditions": [
            {
              "Field": "path-pattern",
              "PathPatternConfig": {
                "Values": [
                  "/audit",
                  "/audit/*"
                ]
              }
            }
          ],
          "ListenerArn": {
            "Ref": "PublicAlbHttpListener347FBA68"
          },
          "Priority": 10,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "PublicAlbHttpListenerInvoicesRuleRule9C311EE2": {
        "Type": "AWS::ElasticLoadBalancingV2::ListenerRule",
        "Properties": {
          "Actions": [
            {
              "TargetGroupArn": {
                "Ref": "AlbInvoicesTargetGroupB31836FB"
              },
              "Type": "forward"
            }
          ],
          "Conditions": [
            {
              "Field": "path-pattern",
              "PathPatternConfig": {
                "Values": [
                  "/invoices",
                  "/invoices/*"
                ]
              }
            }
          ],
          "ListenerArn": {
            "Ref": "PublicAlbHttpListener347FBA68"
          },
          "Priority": 20,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "InternalNlbFEE15427": {
        "Type": "AWS::ElasticLoadBalancingV2::LoadBalancer",
        "Properties": {
          "LoadBalancerAttributes": [
            {
              "Key": "deletion_protection.enabled",
              "Value": "false"
            },
            {
              "Key": "load_balancing.cross_zone.enabled",
              "Value": "true"
            }
          ],
          "Name": "cdk-adv-aws-cdk-advanced-nlb",
          "Scheme": "internal",
          "Subnets": [
            {
              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet1SubnetCD102925973BB943"
            },
            {
              "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpccdkadvawscdkadvancedprivateSubnet2SubnetDAE3D2FB8B90EDD7"
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Type": "network"
        }
      },
      "NlbProductsTargetGroup0387CE71": {
        "Type": "AWS::ElasticLoadBalancingV2::TargetGroup",
        "Properties": {
          "HealthCheckIntervalSeconds": 30,
          "HealthCheckPath": "/health/ready",
          "HealthCheckProtocol": "HTTP",
          "HealthCheckTimeoutSeconds": 5,
          "HealthyThresholdCount": 2,
          "Name": "cdk-adv-nlb-products",
          "Port": 8080,
          "Protocol": "TCP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TargetGroupAttributes": [
            {
              "Key": "deregistration_delay.timeout_seconds",
              "Value": "30"
            }
          ],
          "TargetType": "ip",
          "UnhealthyThresholdCount": 3,
          "VpcId": {
            "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpc7A5DD947A0ABF24D"
          }
        }
      },
      "NlbAuditTargetGroupA089EF78": {
        "Type": "AWS::ElasticLoadBalancingV2::TargetGroup",
        "Properties": {
          "HealthCheckIntervalSeconds": 30,
          "HealthCheckPath": "/health/ready",
          "HealthCheckProtocol": "HTTP",
          "HealthCheckTimeoutSeconds": 5,
          "HealthyThresholdCount": 2,
          "Name": "cdk-adv-nlb-audit",
          "Port": 8080,
          "Protocol": "TCP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TargetGroupAttributes": [
            {
              "Key": "deregistration_delay.timeout_seconds",
              "Value": "30"
            }
          ],
          "TargetType": "ip",
          "UnhealthyThresholdCount": 3,
          "VpcId": {
            "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpc7A5DD947A0ABF24D"
          }
        }
      },
      "NlbInvoicesTargetGroup022325E5": {
        "Type": "AWS::ElasticLoadBalancingV2::TargetGroup",
        "Properties": {
          "HealthCheckIntervalSeconds": 30,
          "HealthCheckPath": "/health/ready",
          "HealthCheckProtocol": "HTTP",
          "HealthCheckTimeoutSeconds": 5,
          "HealthyThresholdCount": 2,
          "Name": "cdk-adv-nlb-invoices",
          "Port": 8080,
          "Protocol": "TCP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TargetGroupAttributes": [
            {
              "Key": "deregistration_delay.timeout_seconds",
              "Value": "30"
            }
          ],
          "TargetType": "ip",
          "UnhealthyThresholdCount": 3,
          "VpcId": {
            "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpc7A5DD947A0ABF24D"
          }
        }
      },
      "ProductsListener8F6A250B": {
        "Type": "AWS::ElasticLoadBalancingV2::Listener",
        "Properties": {
          "DefaultActions": [
            {
              "TargetGroupArn": {
                "Ref": "NlbProductsTargetGroup0387CE71"
              },
              "Type": "forward"
            }
          ],
          "LoadBalancerArn": {
            "Ref": "InternalNlbFEE15427"
          },
          "Port": 8081,
          "Protocol": "TCP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "AuditListener80F9CDBE": {
        "Type": "AWS::ElasticLoadBalancingV2::Listener",
        "Properties": {
          "DefaultActions": [
            {
              "TargetGroupArn": {
                "Ref": "NlbAuditTargetGroupA089EF78"
              },
              "Type": "forward"
            }
          ],
          "LoadBalancerArn": {
            "Ref": "InternalNlbFEE15427"
          },
          "Port": 8082,
          "Protocol": "TCP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "InvoicesListenerC74D9152": {
        "Type": "AWS::ElasticLoadBalancingV2::Listener",
        "Properties": {
          "DefaultActions": [
            {
              "TargetGroupArn": {
                "Ref": "NlbInvoicesTargetGroup022325E5"
              },
              "Type": "forward"
            }
          ],
          "LoadBalancerArn": {
            "Ref": "InternalNlbFEE15427"
          },
          "Port": 8083,
          "Protocol": "TCP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "NlbVpcLink0C763025": {
        "Type": "AWS::ApiGateway::VpcLink",
        "Properties": {
          "Description": "Advanced lab API Gateway private integration to the internal NLB",
          "Name": "cdk-adv-aws-cdk-advanced-vpclink",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TargetArns": [
            {
              "Ref": "InternalNlbFEE15427"
            }
          ]
        }
      },
      "ApiAccessLogGroupCEA70788": {
        "Type": "AWS::Logs::LogGroup",
        "Properties": {
          "LogGroupName": "/aws/apigateway/cdk-adv-aws-cdk-advanced/access",
          "RetentionInDays": 7,
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Delete",
        "DeletionPolicy": "Delete"
      },
      "LabRestApi8B6365A4": {
        "Type": "AWS::ApiGateway::RestApi",
        "Properties": {
          "Description": "Advanced isolated lab API Gateway with VPC Link private integration",
          "EndpointConfiguration": {
            "Types": [
              "REGIONAL"
            ]
          },
          "Name": "cdk-adv-aws-cdk-advanced-api",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "LabRestApiCloudWatchRoleEFD7129E": {
        "Type": "AWS::IAM::Role",
        "Properties": {
          "AssumeRolePolicyDocument": {
            "Statement": [
              {
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                  "Service": "apigateway.amazonaws.com"
                }
              }
            ],
            "Version": "2012-10-17"
          },
          "ManagedPolicyArns": [
            {
              "Fn::Join": [
                "",
                [
                  "arn:",
                  {
                    "Ref": "AWS::Partition"
                  },
                  ":iam::aws:policy/service-role/AmazonAPIGatewayPushToCloudWatchLogs"
                ]
              ]
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        },
        "UpdateReplacePolicy": "Retain",
        "DeletionPolicy": "Retain"
      },
      "LabRestApiAccount8F1105FA": {
        "Type": "AWS::ApiGateway::Account",
        "Properties": {
          "CloudWatchRoleArn": {
            "Fn::GetAtt": [
              "LabRestApiCloudWatchRoleEFD7129E",
              "Arn"
            ]
          }
        },
        "DependsOn": [
          "LabRestApi8B6365A4"
        ],
        "UpdateReplacePolicy": "Retain",
        "DeletionPolicy": "Retain"
      },
      "LabRestApiDeploymentF8EE2D47d5df992f5e93516ea1fb8d5730c1cec9": {
        "Type": "AWS::ApiGateway::Deployment",
        "Properties": {
          "Description": "Advanced isolated lab API Gateway with VPC Link private integration",
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        },
        "DependsOn": [
          "LabRestApiBodyValidator3B60F6D6",
          "LabRestApiauditGETCBA591FD",
          "LabRestApiauditOPTIONS11A32321",
          "LabRestApiaudit70B847A5",
          "LabRestApiinvoicesGET39DBC05E",
          "LabRestApiinvoicesOPTIONS3F527970",
          "LabRestApiinvoicesPOSTC37ECBF7",
          "LabRestApiinvoicesF80250CB",
          "LabRestApiOPTIONS828476A4",
          "LabRestApiproductsGET50375EF4",
          "LabRestApiproductsOPTIONS9CE4FD68",
          "LabRestApiproductsPOST2A272E23",
          "LabRestApiproductsA485044A",
          "LabRestApiInvoiceModelF2AF60F6",
          "LabRestApiProductModelCBBAED69"
        ],
        "Metadata": {
          "aws:cdk:do-not-refactor": true
        }
      },
      "LabRestApiDeploymentStagelabF878C7B9": {
        "Type": "AWS::ApiGateway::Stage",
        "Properties": {
          "AccessLogSetting": {
            "DestinationArn": {
              "Fn::GetAtt": [
                "ApiAccessLogGroupCEA70788",
                "Arn"
              ]
            },
            "Format": "{\"requestId\":\"$context.requestId\",\"ip\":\"$context.identity.sourceIp\",\"user\":\"$context.identity.user\",\"caller\":\"$context.identity.caller\",\"requestTime\":\"$context.requestTime\",\"httpMethod\":\"$context.httpMethod\",\"resourcePath\":\"$context.resourcePath\",\"status\":\"$context.status\",\"protocol\":\"$context.protocol\",\"responseLength\":\"$context.responseLength\"}"
          },
          "DeploymentId": {
            "Ref": "LabRestApiDeploymentF8EE2D47d5df992f5e93516ea1fb8d5730c1cec9"
          },
          "MethodSettings": [
            {
              "DataTraceEnabled": false,
              "HttpMethod": "*",
              "LoggingLevel": "INFO",
              "MetricsEnabled": true,
              "ResourcePath": "/*",
              "ThrottlingBurstLimit": 50,
              "ThrottlingRateLimit": 25
            }
          ],
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          },
          "StageName": "lab",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TracingEnabled": true
        },
        "DependsOn": [
          "LabRestApiAccount8F1105FA"
        ]
      },
      "LabRestApiOPTIONS828476A4": {
        "Type": "AWS::ApiGateway::Method",
        "Properties": {
          "ApiKeyRequired": false,
          "AuthorizationType": "NONE",
          "HttpMethod": "OPTIONS",
          "Integration": {
            "IntegrationResponses": [
              {
                "ResponseParameters": {
                  "method.response.header.Access-Control-Allow-Headers": "'Content-Type,Authorization,X-Amz-Date,X-Api-Key'",
                  "method.response.header.Access-Control-Allow-Origin": "'https://lab.invalid'",
                  "method.response.header.Vary": "'Origin'",
                  "method.response.header.Access-Control-Allow-Methods": "'OPTIONS,GET,PUT,POST,DELETE,PATCH,HEAD'"
                },
                "StatusCode": "204"
              }
            ],
            "RequestTemplates": {
              "application/json": "{ statusCode: 200 }"
            },
            "Type": "MOCK"
          },
          "MethodResponses": [
            {
              "ResponseParameters": {
                "method.response.header.Access-Control-Allow-Headers": true,
                "method.response.header.Access-Control-Allow-Origin": true,
                "method.response.header.Vary": true,
                "method.response.header.Access-Control-Allow-Methods": true
              },
              "StatusCode": "204"
            }
          ],
          "ResourceId": {
            "Fn::GetAtt": [
              "LabRestApi8B6365A4",
              "RootResourceId"
            ]
          },
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiproductsA485044A": {
        "Type": "AWS::ApiGateway::Resource",
        "Properties": {
          "ParentId": {
            "Fn::GetAtt": [
              "LabRestApi8B6365A4",
              "RootResourceId"
            ]
          },
          "PathPart": "products",
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiproductsOPTIONS9CE4FD68": {
        "Type": "AWS::ApiGateway::Method",
        "Properties": {
          "ApiKeyRequired": false,
          "AuthorizationType": "NONE",
          "HttpMethod": "OPTIONS",
          "Integration": {
            "IntegrationResponses": [
              {
                "ResponseParameters": {
                  "method.response.header.Access-Control-Allow-Headers": "'Content-Type,Authorization,X-Amz-Date,X-Api-Key'",
                  "method.response.header.Access-Control-Allow-Origin": "'https://lab.invalid'",
                  "method.response.header.Vary": "'Origin'",
                  "method.response.header.Access-Control-Allow-Methods": "'OPTIONS,GET,PUT,POST,DELETE,PATCH,HEAD'"
                },
                "StatusCode": "204"
              }
            ],
            "RequestTemplates": {
              "application/json": "{ statusCode: 200 }"
            },
            "Type": "MOCK"
          },
          "MethodResponses": [
            {
              "ResponseParameters": {
                "method.response.header.Access-Control-Allow-Headers": true,
                "method.response.header.Access-Control-Allow-Origin": true,
                "method.response.header.Vary": true,
                "method.response.header.Access-Control-Allow-Methods": true
              },
              "StatusCode": "204"
            }
          ],
          "ResourceId": {
            "Ref": "LabRestApiproductsA485044A"
          },
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiproductsGET50375EF4": {
        "Type": "AWS::ApiGateway::Method",
        "Properties": {
          "ApiKeyRequired": true,
          "AuthorizationType": "NONE",
          "HttpMethod": "GET",
          "Integration": {
            "ConnectionId": {
              "Ref": "NlbVpcLink0C763025"
            },
            "ConnectionType": "VPC_LINK",
            "IntegrationHttpMethod": "ANY",
            "TimeoutInMillis": 29000,
            "Type": "HTTP_PROXY",
            "Uri": {
              "Fn::Join": [
                "",
                [
                  "http://",
                  {
                    "Fn::GetAtt": [
                      "InternalNlbFEE15427",
                      "DNSName"
                    ]
                  },
                  ":8081"
                ]
              ]
            }
          },
          "RequestValidatorId": {
            "Ref": "LabRestApiBodyValidator3B60F6D6"
          },
          "ResourceId": {
            "Ref": "LabRestApiproductsA485044A"
          },
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiproductsPOST2A272E23": {
        "Type": "AWS::ApiGateway::Method",
        "Properties": {
          "ApiKeyRequired": true,
          "AuthorizationType": "NONE",
          "HttpMethod": "POST",
          "Integration": {
            "ConnectionId": {
              "Ref": "NlbVpcLink0C763025"
            },
            "ConnectionType": "VPC_LINK",
            "IntegrationHttpMethod": "ANY",
            "TimeoutInMillis": 29000,
            "Type": "HTTP_PROXY",
            "Uri": {
              "Fn::Join": [
                "",
                [
                  "http://",
                  {
                    "Fn::GetAtt": [
                      "InternalNlbFEE15427",
                      "DNSName"
                    ]
                  },
                  ":8081"
                ]
              ]
            }
          },
          "RequestModels": {
            "application/json": {
              "Ref": "LabRestApiProductModelCBBAED69"
            }
          },
          "RequestValidatorId": {
            "Ref": "LabRestApiBodyValidator3B60F6D6"
          },
          "ResourceId": {
            "Ref": "LabRestApiproductsA485044A"
          },
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiaudit70B847A5": {
        "Type": "AWS::ApiGateway::Resource",
        "Properties": {
          "ParentId": {
            "Fn::GetAtt": [
              "LabRestApi8B6365A4",
              "RootResourceId"
            ]
          },
          "PathPart": "audit",
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiauditOPTIONS11A32321": {
        "Type": "AWS::ApiGateway::Method",
        "Properties": {
          "ApiKeyRequired": false,
          "AuthorizationType": "NONE",
          "HttpMethod": "OPTIONS",
          "Integration": {
            "IntegrationResponses": [
              {
                "ResponseParameters": {
                  "method.response.header.Access-Control-Allow-Headers": "'Content-Type,Authorization,X-Amz-Date,X-Api-Key'",
                  "method.response.header.Access-Control-Allow-Origin": "'https://lab.invalid'",
                  "method.response.header.Vary": "'Origin'",
                  "method.response.header.Access-Control-Allow-Methods": "'OPTIONS,GET,PUT,POST,DELETE,PATCH,HEAD'"
                },
                "StatusCode": "204"
              }
            ],
            "RequestTemplates": {
              "application/json": "{ statusCode: 200 }"
            },
            "Type": "MOCK"
          },
          "MethodResponses": [
            {
              "ResponseParameters": {
                "method.response.header.Access-Control-Allow-Headers": true,
                "method.response.header.Access-Control-Allow-Origin": true,
                "method.response.header.Vary": true,
                "method.response.header.Access-Control-Allow-Methods": true
              },
              "StatusCode": "204"
            }
          ],
          "ResourceId": {
            "Ref": "LabRestApiaudit70B847A5"
          },
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiauditGETCBA591FD": {
        "Type": "AWS::ApiGateway::Method",
        "Properties": {
          "ApiKeyRequired": true,
          "AuthorizationType": "NONE",
          "HttpMethod": "GET",
          "Integration": {
            "ConnectionId": {
              "Ref": "NlbVpcLink0C763025"
            },
            "ConnectionType": "VPC_LINK",
            "IntegrationHttpMethod": "ANY",
            "TimeoutInMillis": 29000,
            "Type": "HTTP_PROXY",
            "Uri": {
              "Fn::Join": [
                "",
                [
                  "http://",
                  {
                    "Fn::GetAtt": [
                      "InternalNlbFEE15427",
                      "DNSName"
                    ]
                  },
                  ":8082"
                ]
              ]
            }
          },
          "RequestValidatorId": {
            "Ref": "LabRestApiBodyValidator3B60F6D6"
          },
          "ResourceId": {
            "Ref": "LabRestApiaudit70B847A5"
          },
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiinvoicesF80250CB": {
        "Type": "AWS::ApiGateway::Resource",
        "Properties": {
          "ParentId": {
            "Fn::GetAtt": [
              "LabRestApi8B6365A4",
              "RootResourceId"
            ]
          },
          "PathPart": "invoices",
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiinvoicesOPTIONS3F527970": {
        "Type": "AWS::ApiGateway::Method",
        "Properties": {
          "ApiKeyRequired": false,
          "AuthorizationType": "NONE",
          "HttpMethod": "OPTIONS",
          "Integration": {
            "IntegrationResponses": [
              {
                "ResponseParameters": {
                  "method.response.header.Access-Control-Allow-Headers": "'Content-Type,Authorization,X-Amz-Date,X-Api-Key'",
                  "method.response.header.Access-Control-Allow-Origin": "'https://lab.invalid'",
                  "method.response.header.Vary": "'Origin'",
                  "method.response.header.Access-Control-Allow-Methods": "'OPTIONS,GET,PUT,POST,DELETE,PATCH,HEAD'"
                },
                "StatusCode": "204"
              }
            ],
            "RequestTemplates": {
              "application/json": "{ statusCode: 200 }"
            },
            "Type": "MOCK"
          },
          "MethodResponses": [
            {
              "ResponseParameters": {
                "method.response.header.Access-Control-Allow-Headers": true,
                "method.response.header.Access-Control-Allow-Origin": true,
                "method.response.header.Vary": true,
                "method.response.header.Access-Control-Allow-Methods": true
              },
              "StatusCode": "204"
            }
          ],
          "ResourceId": {
            "Ref": "LabRestApiinvoicesF80250CB"
          },
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiinvoicesGET39DBC05E": {
        "Type": "AWS::ApiGateway::Method",
        "Properties": {
          "ApiKeyRequired": true,
          "AuthorizationType": "NONE",
          "HttpMethod": "GET",
          "Integration": {
            "ConnectionId": {
              "Ref": "NlbVpcLink0C763025"
            },
            "ConnectionType": "VPC_LINK",
            "IntegrationHttpMethod": "ANY",
            "TimeoutInMillis": 29000,
            "Type": "HTTP_PROXY",
            "Uri": {
              "Fn::Join": [
                "",
                [
                  "http://",
                  {
                    "Fn::GetAtt": [
                      "InternalNlbFEE15427",
                      "DNSName"
                    ]
                  },
                  ":8083"
                ]
              ]
            }
          },
          "RequestValidatorId": {
            "Ref": "LabRestApiBodyValidator3B60F6D6"
          },
          "ResourceId": {
            "Ref": "LabRestApiinvoicesF80250CB"
          },
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiinvoicesPOSTC37ECBF7": {
        "Type": "AWS::ApiGateway::Method",
        "Properties": {
          "ApiKeyRequired": true,
          "AuthorizationType": "NONE",
          "HttpMethod": "POST",
          "Integration": {
            "ConnectionId": {
              "Ref": "NlbVpcLink0C763025"
            },
            "ConnectionType": "VPC_LINK",
            "IntegrationHttpMethod": "ANY",
            "TimeoutInMillis": 29000,
            "Type": "HTTP_PROXY",
            "Uri": {
              "Fn::Join": [
                "",
                [
                  "http://",
                  {
                    "Fn::GetAtt": [
                      "InternalNlbFEE15427",
                      "DNSName"
                    ]
                  },
                  ":8083"
                ]
              ]
            }
          },
          "RequestModels": {
            "application/json": {
              "Ref": "LabRestApiInvoiceModelF2AF60F6"
            }
          },
          "RequestValidatorId": {
            "Ref": "LabRestApiBodyValidator3B60F6D6"
          },
          "ResourceId": {
            "Ref": "LabRestApiinvoicesF80250CB"
          },
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          }
        }
      },
      "LabRestApiBodyValidator3B60F6D6": {
        "Type": "AWS::ApiGateway::RequestValidator",
        "Properties": {
          "Name": "body-and-params",
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          },
          "ValidateRequestBody": true,
          "ValidateRequestParameters": true
        }
      },
      "LabRestApiProductModelCBBAED69": {
        "Type": "AWS::ApiGateway::Model",
        "Properties": {
          "ContentType": "application/json",
          "Name": "ProductRequest",
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          },
          "Schema": {
            "type": "object",
            "required": [
              "name",
              "price"
            ],
            "properties": {
              "name": {
                "type": "string"
              },
              "price": {
                "type": "number"
              },
              "description": {
                "type": "string"
              }
            },
            "$schema": "http://json-schema.org/draft-04/schema#"
          }
        }
      },
      "LabRestApiInvoiceModelF2AF60F6": {
        "Type": "AWS::ApiGateway::Model",
        "Properties": {
          "ContentType": "application/json",
          "Name": "InvoiceRequest",
          "RestApiId": {
            "Ref": "LabRestApi8B6365A4"
          },
          "Schema": {
            "type": "object",
            "required": [
              "orderId",
              "amount"
            ],
            "properties": {
              "orderId": {
                "type": "string"
              },
              "amount": {
                "type": "number"
              },
              "currency": {
                "type": "string"
              }
            },
            "$schema": "http://json-schema.org/draft-04/schema#"
          }
        }
      },
      "LabRestApiLabApiKey6C5FE7BD": {
        "Type": "AWS::ApiGateway::ApiKey",
        "Properties": {
          "Description": "Advanced lab API key; value is generated by API Gateway and never committed",
          "Enabled": true,
          "Name": "cdk-adv-aws-cdk-advanced-api-key",
          "StageKeys": [
            {
              "RestApiId": {
                "Ref": "LabRestApi8B6365A4"
              },
              "StageName": {
                "Ref": "LabRestApiDeploymentStagelabF878C7B9"
              }
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "LabRestApiLabUsagePlanD499E56C": {
        "Type": "AWS::ApiGateway::UsagePlan",
        "Properties": {
          "ApiStages": [
            {
              "ApiId": {
                "Ref": "LabRestApi8B6365A4"
              },
              "Stage": {
                "Ref": "LabRestApiDeploymentStagelabF878C7B9"
              },
              "Throttle": {}
            }
          ],
          "Description": "Advanced lab usage plan: daily quota and burst/rate throttles",
          "Quota": {
            "Limit": 1000,
            "Period": "DAY"
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Throttle": {
            "BurstLimit": 50,
            "RateLimit": 25
          },
          "UsagePlanName": "cdk-adv-aws-cdk-advanced-usage-plan"
        }
      },
      "LabRestApiLabUsagePlanUsagePlanKeyResourceEcomCdkAdvawscdkadvancedEdgeLabRestApiLabApiKey8402F5D3B3257C79": {
        "Type": "AWS::ApiGateway::UsagePlanKey",
        "Properties": {
          "KeyId": {
            "Ref": "LabRestApiLabApiKey6C5FE7BD"
          },
          "KeyType": "API_KEY",
          "UsagePlanId": {
            "Ref": "LabRestApiLabUsagePlanD499E56C"
          }
        }
      },
      "AlbProductsTargetGroup037F6458": {
        "Type": "AWS::ElasticLoadBalancingV2::TargetGroup",
        "Properties": {
          "HealthCheckIntervalSeconds": 30,
          "HealthCheckPath": "/health/ready",
          "HealthCheckProtocol": "HTTP",
          "HealthCheckTimeoutSeconds": 5,
          "HealthyThresholdCount": 2,
          "Matcher": {
            "HttpCode": "200"
          },
          "Name": "cdk-adv-alb-products",
          "Port": 8080,
          "Protocol": "HTTP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TargetGroupAttributes": [
            {
              "Key": "deregistration_delay.timeout_seconds",
              "Value": "30"
            },
            {
              "Key": "stickiness.enabled",
              "Value": "false"
            }
          ],
          "TargetType": "ip",
          "UnhealthyThresholdCount": 3,
          "VpcId": {
            "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpc7A5DD947A0ABF24D"
          }
        }
      },
      "AlbAuditTargetGroup8B2E58D0": {
        "Type": "AWS::ElasticLoadBalancingV2::TargetGroup",
        "Properties": {
          "HealthCheckIntervalSeconds": 30,
          "HealthCheckPath": "/health/ready",
          "HealthCheckProtocol": "HTTP",
          "HealthCheckTimeoutSeconds": 5,
          "HealthyThresholdCount": 2,
          "Matcher": {
            "HttpCode": "200"
          },
          "Name": "cdk-adv-alb-audit",
          "Port": 8080,
          "Protocol": "HTTP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TargetGroupAttributes": [
            {
              "Key": "deregistration_delay.timeout_seconds",
              "Value": "30"
            },
            {
              "Key": "stickiness.enabled",
              "Value": "false"
            }
          ],
          "TargetType": "ip",
          "UnhealthyThresholdCount": 3,
          "VpcId": {
            "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpc7A5DD947A0ABF24D"
          }
        }
      },
      "AlbInvoicesTargetGroupB31836FB": {
        "Type": "AWS::ElasticLoadBalancingV2::TargetGroup",
        "Properties": {
          "HealthCheckIntervalSeconds": 30,
          "HealthCheckPath": "/health/ready",
          "HealthCheckProtocol": "HTTP",
          "HealthCheckTimeoutSeconds": 5,
          "HealthyThresholdCount": 2,
          "Matcher": {
            "HttpCode": "200"
          },
          "Name": "cdk-adv-alb-invoices",
          "Port": 8080,
          "Protocol": "HTTP",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TargetGroupAttributes": [
            {
              "Key": "deregistration_delay.timeout_seconds",
              "Value": "30"
            },
            {
              "Key": "stickiness.enabled",
              "Value": "false"
            }
          ],
          "TargetType": "ip",
          "UnhealthyThresholdCount": 3,
          "VpcId": {
            "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Network:ExportsOutputRefAdvancedVpc7A5DD947A0ABF24D"
          }
        }
      }
    },
    "Outputs": {
      "LabRestApiEndpointB52C46C6": {
        "Value": {
          "Fn::Join": [
            "",
            [
              "https://",
              {
                "Ref": "LabRestApi8B6365A4"
              },
              ".execute-api.",
              {
                "Ref": "AWS::Region"
              },
              ".",
              {
                "Ref": "AWS::URLSuffix"
              },
              "/",
              {
                "Ref": "LabRestApiDeploymentStagelabF878C7B9"
              },
              "/"
            ]
          ]
        }
      },
      "ApiUrl": {
        "Value": {
          "Fn::Join": [
            "",
            [
              "https://",
              {
                "Ref": "LabRestApi8B6365A4"
              },
              ".execute-api.",
              {
                "Ref": "AWS::Region"
              },
              ".",
              {
                "Ref": "AWS::URLSuffix"
              },
              "/",
              {
                "Ref": "LabRestApiDeploymentStagelabF878C7B9"
              },
              "/"
            ]
          ]
        }
      },
      "ApiKeyId": {
        "Value": {
          "Ref": "LabRestApiLabApiKey6C5FE7BD"
        }
      },
      "AlbDnsName": {
        "Value": {
          "Fn::GetAtt": [
            "PublicAlb84330974",
            "DNSName"
          ]
        }
      },
      "NlbDnsName": {
        "Value": {
          "Fn::GetAtt": [
            "InternalNlbFEE15427",
            "DNSName"
          ]
        }
      },
      "VpcLinkId": {
        "Value": {
          "Ref": "NlbVpcLink0C763025"
        }
      },
      "ExportsOutputRefNlbProductsTargetGroup0387CE719C622518": {
        "Value": {
          "Ref": "NlbProductsTargetGroup0387CE71"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefNlbProductsTargetGroup0387CE719C622518"
        }
      },
      "ExportsOutputRefAlbProductsTargetGroup037F645858DFDFA3": {
        "Value": {
          "Ref": "AlbProductsTargetGroup037F6458"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefAlbProductsTargetGroup037F645858DFDFA3"
        }
      },
      "ExportsOutputRefNlbAuditTargetGroupA089EF7834ADB6FD": {
        "Value": {
          "Ref": "NlbAuditTargetGroupA089EF78"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefNlbAuditTargetGroupA089EF7834ADB6FD"
        }
      },
      "ExportsOutputRefAlbAuditTargetGroup8B2E58D07C12A117": {
        "Value": {
          "Ref": "AlbAuditTargetGroup8B2E58D0"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefAlbAuditTargetGroup8B2E58D07C12A117"
        }
      },
      "ExportsOutputRefNlbInvoicesTargetGroup022325E548160EFD": {
        "Value": {
          "Ref": "NlbInvoicesTargetGroup022325E5"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefNlbInvoicesTargetGroup022325E548160EFD"
        }
      },
      "ExportsOutputRefAlbInvoicesTargetGroupB31836FB916CE41D": {
        "Value": {
          "Ref": "AlbInvoicesTargetGroupB31836FB"
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputRefAlbInvoicesTargetGroupB31836FB916CE41D"
        }
      },
      "ExportsOutputFnGetAttPublicAlb84330974LoadBalancerFullNameF7857A61": {
        "Value": {
          "Fn::GetAtt": [
            "PublicAlb84330974",
            "LoadBalancerFullName"
          ]
        },
        "Export": {
          "Name": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputFnGetAttPublicAlb84330974LoadBalancerFullNameF7857A61"
        }
      }
    },
    "Parameters": {
      "BootstrapVersion": {
        "Type": "AWS::SSM::Parameter::Value<String>",
        "Default": "/cdk-bootstrap/hnb659fds/version",
        "Description": "Version of the CDK Bootstrap resources in this environment, automatically retrieved from SSM Parameter Store. [cdk:skip]"
      }
    },
    "Rules": {
      "CheckBootstrapVersion": {
        "Assertions": [
          {
            "Assert": {
              "Fn::Not": [
                {
                  "Fn::Contains": [
                    [
                      "1",
                      "2",
                      "3",
                      "4",
                      "5"
                    ],
                    {
                      "Ref": "BootstrapVersion"
                    }
                  ]
                }
              ]
            },
            "AssertDescription": "CDK bootstrap stack version 6 required. Please run 'cdk bootstrap' with a recent version of the CDK CLI."
          }
        ]
      }
    }
  },
  "observability": {
    "Resources": {
      "AlarmTopicD01E77F9": {
        "Type": "AWS::SNS::Topic",
        "Properties": {
          "DisplayName": "Advanced lab operational alarms",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "TopicName": "cdk-adv-aws-cdk-advanced-alarms"
        }
      },
      "AlarmTopicPolicy309DB5F8": {
        "Type": "AWS::SNS::TopicPolicy",
        "Properties": {
          "PolicyDocument": {
            "Statement": [
              {
                "Action": "sns:Publish",
                "Condition": {
                  "Bool": {
                    "aws:SecureTransport": "false"
                  }
                },
                "Effect": "Deny",
                "Principal": "*",
                "Resource": {
                  "Ref": "AlarmTopicD01E77F9"
                },
                "Sid": "AllowPublishThroughSSLOnly"
              }
            ],
            "Version": "2012-10-17"
          },
          "Topics": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ]
        }
      },
      "LabDashboard7AC18CB8": {
        "Type": "AWS::CloudWatch::Dashboard",
        "Properties": {
          "DashboardBody": {
            "Fn::Join": [
              "",
              [
                "{\"widgets\":[{\"type\":\"metric\",\"width\":12,\"height\":6,\"x\":0,\"y\":0,\"properties\":{\"view\":\"timeSeries\",\"title\":\"ECS CPU utilization by service\",\"region\":\"",
                {
                  "Ref": "AWS::Region"
                },
                "\",\"metrics\":[[\"AWS/ECS\",\"CPUUtilization\",\"ClusterName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
                },
                "\",\"ServiceName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttProductsServiceDC973D0FName648435FC"
                },
                "\"],[\"AWS/ECS\",\"CPUUtilization\",\"ClusterName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
                },
                "\",\"ServiceName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttAuditServiceE2BB7D9CName04AC3C21"
                },
                "\"],[\"AWS/ECS\",\"CPUUtilization\",\"ClusterName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
                },
                "\",\"ServiceName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttInvoicesService6C980C2EName579A2EAE"
                },
                "\"]],\"yAxis\":{}}},{\"type\":\"metric\",\"width\":12,\"height\":6,\"x\":12,\"y\":0,\"properties\":{\"view\":\"timeSeries\",\"title\":\"ECS memory utilization by service\",\"region\":\"",
                {
                  "Ref": "AWS::Region"
                },
                "\",\"metrics\":[[\"AWS/ECS\",\"MemoryUtilization\",\"ClusterName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
                },
                "\",\"ServiceName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttProductsServiceDC973D0FName648435FC"
                },
                "\"],[\"AWS/ECS\",\"MemoryUtilization\",\"ClusterName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
                },
                "\",\"ServiceName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttAuditServiceE2BB7D9CName04AC3C21"
                },
                "\"],[\"AWS/ECS\",\"MemoryUtilization\",\"ClusterName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
                },
                "\",\"ServiceName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttInvoicesService6C980C2EName579A2EAE"
                },
                "\"]],\"yAxis\":{}}},{\"type\":\"metric\",\"width\":12,\"height\":6,\"x\":0,\"y\":6,\"properties\":{\"view\":\"timeSeries\",\"title\":\"Public ALB requests and 5xx\",\"region\":\"",
                {
                  "Ref": "AWS::Region"
                },
                "\",\"metrics\":[[\"AWS/ApplicationELB\",\"RequestCount\",\"LoadBalancer\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputFnGetAttPublicAlb84330974LoadBalancerFullNameF7857A61"
                },
                "\",{\"stat\":\"Sum\"}],[\"AWS/ApplicationELB\",\"HTTPCode_ELB_5XX_Count\",\"LoadBalancer\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputFnGetAttPublicAlb84330974LoadBalancerFullNameF7857A61"
                },
                "\",{\"stat\":\"Sum\"}]],\"yAxis\":{}}},{\"type\":\"metric\",\"width\":12,\"height\":6,\"x\":12,\"y\":6,\"properties\":{\"view\":\"timeSeries\",\"title\":\"API Gateway requests, 5xx and latency\",\"region\":\"",
                {
                  "Ref": "AWS::Region"
                },
                "\",\"metrics\":[[\"AWS/ApiGateway\",\"Count\",\"ApiName\",\"cdk-adv-aws-cdk-advanced-api\",{\"stat\":\"Sum\"}],[\"AWS/ApiGateway\",\"5XXError\",\"ApiName\",\"cdk-adv-aws-cdk-advanced-api\",{\"stat\":\"Sum\"}],[\"AWS/ApiGateway\",\"Latency\",\"ApiName\",\"cdk-adv-aws-cdk-advanced-api\",{\"stat\":\"p95\"}]],\"yAxis\":{}}},{\"type\":\"metric\",\"width\":12,\"height\":6,\"x\":0,\"y\":12,\"properties\":{\"view\":\"timeSeries\",\"title\":\"DynamoDB consumed read capacity\",\"region\":\"",
                {
                  "Ref": "AWS::Region"
                },
                "\",\"metrics\":[[\"AWS/DynamoDB\",\"ConsumedReadCapacityUnits\",\"TableName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductsTable241ADBFF4DFBD40D"
                },
                "\",{\"stat\":\"Sum\"}],[\"AWS/DynamoDB\",\"ConsumedReadCapacityUnits\",\"TableName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoicesTable011644E32F1EBDD1"
                },
                "\",{\"stat\":\"Sum\"}],[\"AWS/DynamoDB\",\"ConsumedReadCapacityUnits\",\"TableName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefAuditTableB07F8EEB58E4840A"
                },
                "\",{\"stat\":\"Sum\"}]],\"yAxis\":{}}},{\"type\":\"metric\",\"width\":12,\"height\":6,\"x\":12,\"y\":12,\"properties\":{\"view\":\"timeSeries\",\"title\":\"SQS oldest message age\",\"region\":\"",
                {
                  "Ref": "AWS::Region"
                },
                "\",\"metrics\":[[\"AWS/SQS\",\"ApproximateAgeOfOldestMessage\",\"QueueName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceEventsQueue17FA2460QueueName92F54A1E"
                },
                "\",{\"stat\":\"Maximum\"}],[\"AWS/SQS\",\"ApproximateAgeOfOldestMessage\",\"QueueName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductEventsQueue3C4340E5QueueNameBAF07735"
                },
                "\",{\"stat\":\"Maximum\"}],[\"AWS/SQS\",\"ApproximateAgeOfOldestMessage\",\"QueueName\",\"",
                {
                  "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductFailureQueueC30A2250QueueName4ADEABDD"
                },
                "\",{\"stat\":\"Maximum\"}]],\"yAxis\":{}}}]}"
              ]
            ]
          },
          "DashboardName": "cdk-adv-aws-cdk-advanced-operations",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "Alb5xxAlarm99BFF946": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "ALB returned 5 or more 5xx responses in 5 minutes",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-Alb5xxAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "LoadBalancer",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Edge:ExportsOutputFnGetAttPublicAlb84330974LoadBalancerFullNameF7857A61"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "HTTPCode_ELB_5XX_Count",
          "Namespace": "AWS/ApplicationELB",
          "Period": 300,
          "Statistic": "Sum",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 5,
          "TreatMissingData": "notBreaching"
        }
      },
      "Api5xxAlarm31F257DC": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "API Gateway returned 5 or more 5xx responses in 5 minutes",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-Api5xxAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "ApiName",
              "Value": "cdk-adv-aws-cdk-advanced-api"
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "5XXError",
          "Namespace": "AWS/ApiGateway",
          "Period": 300,
          "Statistic": "Sum",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 5,
          "TreatMissingData": "notBreaching"
        }
      },
      "ProductsCpuAlarmC679BB07": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Products service CPU utilization is at or above 80% for 2 periods",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-ProductsCpuAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "ClusterName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
              }
            },
            {
              "Name": "ServiceName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttProductsServiceDC973D0FName648435FC"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "CPUUtilization",
          "Namespace": "AWS/ECS",
          "Period": 300,
          "Statistic": "Average",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 80,
          "TreatMissingData": "notBreaching"
        }
      },
      "ProductsMemoryAlarm0482BDAE": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Products service memory utilization is at or above 85% for 2 periods",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-ProductsMemoryAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "ClusterName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
              }
            },
            {
              "Name": "ServiceName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttProductsServiceDC973D0FName648435FC"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "MemoryUtilization",
          "Namespace": "AWS/ECS",
          "Period": 300,
          "Statistic": "Average",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 85,
          "TreatMissingData": "notBreaching"
        }
      },
      "AuditCpuAlarm0379DE66": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Audit service CPU utilization is at or above 80% for 2 periods",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-AuditCpuAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "ClusterName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
              }
            },
            {
              "Name": "ServiceName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttAuditServiceE2BB7D9CName04AC3C21"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "CPUUtilization",
          "Namespace": "AWS/ECS",
          "Period": 300,
          "Statistic": "Average",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 80,
          "TreatMissingData": "notBreaching"
        }
      },
      "AuditMemoryAlarmAF29FE17": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Audit service memory utilization is at or above 85% for 2 periods",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-AuditMemoryAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "ClusterName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
              }
            },
            {
              "Name": "ServiceName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttAuditServiceE2BB7D9CName04AC3C21"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "MemoryUtilization",
          "Namespace": "AWS/ECS",
          "Period": 300,
          "Statistic": "Average",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 85,
          "TreatMissingData": "notBreaching"
        }
      },
      "InvoicesCpuAlarmF176AD8B": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Invoices service CPU utilization is at or above 80% for 2 periods",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-InvoicesCpuAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "ClusterName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
              }
            },
            {
              "Name": "ServiceName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttInvoicesService6C980C2EName579A2EAE"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "CPUUtilization",
          "Namespace": "AWS/ECS",
          "Period": 300,
          "Statistic": "Average",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 80,
          "TreatMissingData": "notBreaching"
        }
      },
      "InvoicesMemoryAlarmC11E5B4B": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Invoices service memory utilization is at or above 85% for 2 periods",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-InvoicesMemoryAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "ClusterName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputRefAdvancedCluster1EB9476AED878E22"
              }
            },
            {
              "Name": "ServiceName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Compute:ExportsOutputFnGetAttInvoicesService6C980C2EName579A2EAE"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "MemoryUtilization",
          "Namespace": "AWS/ECS",
          "Period": 300,
          "Statistic": "Average",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 85,
          "TreatMissingData": "notBreaching"
        }
      },
      "ProductsThrottleAlarm85C8F674": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Products DynamoDB table reported one or more throttled requests in 5 minutes",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-ProductsThrottleAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "EvaluationPeriods": 2,
          "Metrics": [
            {
              "Expression": "m0 + m1 + m2 + m3",
              "Id": "expr_1",
              "Label": "Products table throttled requests",
              "ReturnData": true
            },
            {
              "Id": "m0",
              "Label": "Products GetItem throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "GetItem"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductsTable241ADBFF4DFBD40D"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            },
            {
              "Id": "m1",
              "Label": "Products PutItem throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "PutItem"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductsTable241ADBFF4DFBD40D"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            },
            {
              "Id": "m2",
              "Label": "Products Query throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "Query"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductsTable241ADBFF4DFBD40D"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            },
            {
              "Id": "m3",
              "Label": "Products Scan throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "Scan"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefProductsTable241ADBFF4DFBD40D"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 1,
          "TreatMissingData": "notBreaching"
        }
      },
      "InvoicesThrottleAlarm3A1F3C3D": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Invoices DynamoDB table reported one or more throttled requests in 5 minutes",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-InvoicesThrottleAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "EvaluationPeriods": 2,
          "Metrics": [
            {
              "Expression": "m0 + m1 + m2 + m3",
              "Id": "expr_1",
              "Label": "Invoices table throttled requests",
              "ReturnData": true
            },
            {
              "Id": "m0",
              "Label": "Invoices GetItem throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "GetItem"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoicesTable011644E32F1EBDD1"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            },
            {
              "Id": "m1",
              "Label": "Invoices PutItem throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "PutItem"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoicesTable011644E32F1EBDD1"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            },
            {
              "Id": "m2",
              "Label": "Invoices Query throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "Query"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoicesTable011644E32F1EBDD1"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            },
            {
              "Id": "m3",
              "Label": "Invoices Scan throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "Scan"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefInvoicesTable011644E32F1EBDD1"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 1,
          "TreatMissingData": "notBreaching"
        }
      },
      "AuditThrottleAlarm3364D597": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Audit DynamoDB table reported one or more throttled requests in 5 minutes",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-AuditThrottleAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "EvaluationPeriods": 2,
          "Metrics": [
            {
              "Expression": "m0 + m1 + m2 + m3",
              "Id": "expr_1",
              "Label": "Audit table throttled requests",
              "ReturnData": true
            },
            {
              "Id": "m0",
              "Label": "Audit GetItem throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "GetItem"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefAuditTableB07F8EEB58E4840A"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            },
            {
              "Id": "m1",
              "Label": "Audit PutItem throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "PutItem"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefAuditTableB07F8EEB58E4840A"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            },
            {
              "Id": "m2",
              "Label": "Audit Query throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "Query"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefAuditTableB07F8EEB58E4840A"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            },
            {
              "Id": "m3",
              "Label": "Audit Scan throttles",
              "MetricStat": {
                "Metric": {
                  "Dimensions": [
                    {
                      "Name": "Operation",
                      "Value": "Scan"
                    },
                    {
                      "Name": "TableName",
                      "Value": {
                        "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputRefAuditTableB07F8EEB58E4840A"
                      }
                    }
                  ],
                  "MetricName": "ThrottledRequests",
                  "Namespace": "AWS/DynamoDB"
                },
                "Period": 300,
                "Stat": "Sum"
              },
              "ReturnData": false
            }
          ],
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 1,
          "TreatMissingData": "notBreaching"
        }
      },
      "InvoiceAgeAlarm557DBBA8": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Invoice queue oldest message is at or above 300 seconds",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-InvoiceAgeAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "QueueName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceEventsQueue17FA2460QueueName92F54A1E"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "ApproximateAgeOfOldestMessage",
          "Namespace": "AWS/SQS",
          "Period": 300,
          "Statistic": "Maximum",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 300,
          "TreatMissingData": "notBreaching"
        }
      },
      "ProductEventsAgeAlarm64BAAFEA": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "ProductEvents queue oldest message is at or above 300 seconds",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-ProductEventsAgeAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "QueueName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductEventsQueue3C4340E5QueueNameBAF07735"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "ApproximateAgeOfOldestMessage",
          "Namespace": "AWS/SQS",
          "Period": 300,
          "Statistic": "Maximum",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 300,
          "TreatMissingData": "notBreaching"
        }
      },
      "ProductFailureAgeAlarmED579263": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "ProductFailure queue oldest message is at or above 300 seconds",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-ProductFailureAgeAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "QueueName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductFailureQueueC30A2250QueueName4ADEABDD"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "ApproximateAgeOfOldestMessage",
          "Namespace": "AWS/SQS",
          "Period": 300,
          "Statistic": "Maximum",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 300,
          "TreatMissingData": "notBreaching"
        }
      },
      "InvoiceDlqAlarmFD89CB37": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "Invoice dead-letter queue has one or more visible messages",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-InvoiceDlqAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "QueueName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttInvoiceEventsDlqBDF8BC46QueueName091169C1"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "ApproximateNumberOfMessagesVisible",
          "Namespace": "AWS/SQS",
          "Period": 300,
          "Statistic": "Maximum",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 1,
          "TreatMissingData": "notBreaching"
        }
      },
      "ProductEventsDlqAlarmFB8CC969": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "ProductEvents dead-letter queue has one or more visible messages",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-ProductEventsDlqAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "QueueName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductEventsDlq89DE295FQueueName4414B18D"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "ApproximateNumberOfMessagesVisible",
          "Namespace": "AWS/SQS",
          "Period": 300,
          "Statistic": "Maximum",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 1,
          "TreatMissingData": "notBreaching"
        }
      },
      "ProductFailureDlqAlarmF0914C21": {
        "Type": "AWS::CloudWatch::Alarm",
        "Properties": {
          "AlarmActions": [
            {
              "Ref": "AlarmTopicD01E77F9"
            }
          ],
          "AlarmDescription": "ProductFailure dead-letter queue has one or more visible messages",
          "AlarmName": "EcomCdkAdv-aws-cdk-advanced-Observability-ProductFailureDlqAlarm",
          "ComparisonOperator": "GreaterThanOrEqualToThreshold",
          "Dimensions": [
            {
              "Name": "QueueName",
              "Value": {
                "Fn::ImportValue": "EcomCdkAdv-aws-cdk-advanced-Data:ExportsOutputFnGetAttProductFailureDlq76CE05E2QueueName829ADE53"
              }
            }
          ],
          "EvaluationPeriods": 2,
          "MetricName": "ApproximateNumberOfMessagesVisible",
          "Namespace": "AWS/SQS",
          "Period": 300,
          "Statistic": "Maximum",
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ],
          "Threshold": 1,
          "TreatMissingData": "notBreaching"
        }
      },
      "LabXRayGroup": {
        "Type": "AWS::XRay::Group",
        "Properties": {
          "FilterExpression": "service(\"cdk-adv-aws-cdk-advanced-products-service\") OR service(\"cdk-adv-aws-cdk-advanced-audit-service\") OR service(\"cdk-adv-aws-cdk-advanced-invoices-service\")",
          "GroupName": "cdk-adv-aws-cdk-advanced-svc",
          "InsightsConfiguration": {
            "InsightsEnabled": true,
            "NotificationsEnabled": false
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "LabSamplingRule": {
        "Type": "AWS::XRay::SamplingRule",
        "Properties": {
          "SamplingRule": {
            "FixedRate": 0.05,
            "HTTPMethod": "*",
            "Host": "*",
            "Priority": 100,
            "ReservoirSize": 1,
            "ResourceARN": "*",
            "RuleName": "cdk-adv-aws-cdk-advanced-default",
            "ServiceName": "*",
            "ServiceType": "*",
            "URLPath": "*",
            "Version": 1
          },
          "Tags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      },
      "LabMonthlyBudget": {
        "Type": "AWS::Budgets::Budget",
        "Properties": {
          "Budget": {
            "BudgetLimit": {
              "Amount": 25,
              "Unit": "USD"
            },
            "BudgetType": "COST",
            "TimeUnit": "MONTHLY"
          },
          "ResourceTags": [
            {
              "Key": "cost-center",
              "Value": "ecom-course"
            },
            {
              "Key": "data-class",
              "Value": "synthetic"
            },
            {
              "Key": "env",
              "Value": "aws-cdk-advanced"
            },
            {
              "Key": "expiry",
              "Value": "2026-12-31"
            },
            {
              "Key": "iac-owner",
              "Value": "cdk"
            },
            {
              "Key": "owner",
              "Value": "course-platform"
            },
            {
              "Key": "purpose",
              "Value": "ecommerce-platform-aws-cdk-advanced-lab"
            },
            {
              "Key": "track",
              "Value": "advanced-isolated"
            }
          ]
        }
      }
    },
    "Parameters": {
      "BootstrapVersion": {
        "Type": "AWS::SSM::Parameter::Value<String>",
        "Default": "/cdk-bootstrap/hnb659fds/version",
        "Description": "Version of the CDK Bootstrap resources in this environment, automatically retrieved from SSM Parameter Store. [cdk:skip]"
      }
    },
    "Rules": {
      "CheckBootstrapVersion": {
        "Assertions": [
          {
            "Assert": {
              "Fn::Not": [
                {
                  "Fn::Contains": [
                    [
                      "1",
                      "2",
                      "3",
                      "4",
                      "5"
                    ],
                    {
                      "Ref": "BootstrapVersion"
                    }
                  ]
                }
              ]
            },
            "AssertDescription": "CDK bootstrap stack version 6 required. Please run 'cdk bootstrap' with a recent version of the CDK CLI."
          }
        ]
      }
    }
  }
}
````

### File 17 — `05_INFRASTRUCTURE/aws-cdk-advanced/scripts/validate_template.py` — NEW (file 17 of 20 for optional reference 51A)

Purpose: Static validator for the six synthesized templates: isolation, names/tags, network/PrivateLink, data/encryption, messaging, ECR, ECS/X-Ray/scaling, edge/API Gateway, observability/budget and IAM scope.

````python
#!/usr/bin/env python3
"""Static guardrails for the synthesized reference 51A advanced CDK lab.

This script does not contact AWS. It validates the six CloudFormation
templates produced by `cdk synth --output <temp dir>`: ownership isolation,
naming/tags, network paths, data/messaging/security settings, ECS/X-Ray,
edge/API Gateway, observability, IAM scope and teardown-safe configuration.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

STACKS = {
    "EcomCdkAdv-aws-cdk-advanced-Network": 39,
    "EcomCdkAdv-aws-cdk-advanced-Ecr": 3,
    "EcomCdkAdv-aws-cdk-advanced-Data": 33,
    "EcomCdkAdv-aws-cdk-advanced-Compute": 32,
    "EcomCdkAdv-aws-cdk-advanced-Edge": 39,
    "EcomCdkAdv-aws-cdk-advanced-Observability": 23,
}
PREFIX = "cdk-adv-aws-cdk-advanced"
REQUIRED_TAGS = {
    "env": "aws-cdk-advanced",
    "owner": "course-platform",
    "purpose": "ecommerce-platform-aws-cdk-advanced-lab",
    "expiry": "2026-12-31",
    "iac-owner": "cdk",
    "data-class": "synthetic",
    "cost-center": "ecom-course",
    "track": "advanced-isolated",
}
ALLOWED_WILDCARD_ACTIONS = {
    "ecr:GetAuthorizationToken",
    "xray:PutTraceSegments",
    "xray:PutTelemetryRecords",
    "xray:GetSamplingRules",
    "xray:GetSamplingTargets",
}
ALLOWED_MANAGED_POLICIES = {
    "AmazonAPIGatewayPushToCloudWatchLogs",
    "AWSLambdaBasicExecutionRole",
}
FORBIDDEN_TYPES = {
    "AWS::CloudFront::Distribution",
    "AWS::CloudFormation::Stack",
    "AWS::ElastiCache::CacheCluster",
    "AWS::KMS::Key",
    "AWS::MSK::Cluster",
    "AWS::OpenSearchService::Domain",
    "AWS::RDS::DBInstance",
    "AWS::SecretsManager::Secret",
}
CORE_TAGGED_TYPES = {
    "AWS::DynamoDB::Table",
    "AWS::EC2::VPC",
    "AWS::ECR::Repository",
    "AWS::ECS::Cluster",
    "AWS::ECS::Service",
    "AWS::ECS::TaskDefinition",
    "AWS::ElasticLoadBalancingV2::LoadBalancer",
    "AWS::ElasticLoadBalancingV2::TargetGroup",
    "AWS::IAM::Role",
    "AWS::Logs::LogGroup",
    "AWS::S3::Bucket",
    "AWS::SNS::Topic",
    "AWS::SQS::Queue",
}
PSEUDO_PARAMETERS = {
    "AWS::AccountId",
    "AWS::Location",
    "AWS::NotificationARNs",
    "AWS::NoValue",
    "AWS::Partition",
    "AWS::Region",
    "AWS::StackId",
    "AWS::StackName",
    "AWS::URLSuffix",
}

errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def as_list(value) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def of_type(template: dict, resource_type: str) -> list[tuple[str, dict]]:
    return [
        (logical_id, resource)
        for logical_id, resource in template["Resources"].items()
        if resource["Type"] == resource_type
    ]


def props(resource: dict) -> dict:
    return resource.get("Properties", {})


def tags_of(resource: dict) -> dict[str, str]:
    return {
        tag.get("Key"): tag.get("Value")
        for tag in props(resource).get("Tags", [])
        if isinstance(tag, dict)
    }


def only_one(template: dict, resource_type: str, predicate=None) -> dict:
    matches = [
        resource
        for _, resource in of_type(template, resource_type)
        if predicate is None or predicate(resource)
    ]
    check(len(matches) == 1, f"expected exactly one {resource_type}, found {len(matches)}")
    return matches[0] if matches else {"Type": resource_type, "Properties": {}}


def check_references(node, template: dict, path: str = "$") -> None:
    if isinstance(node, dict):
        if "Ref" in node and len(node) == 1 and isinstance(node["Ref"], str):
            target = node["Ref"]
            check(
                target in template["Resources"]
                or target in template.get("Parameters", {})
                or target in PSEUDO_PARAMETERS,
                f"{path}: unresolved Ref {target}",
            )
        if "Fn::GetAtt" in node:
            value = node["Fn::GetAtt"]
            if isinstance(value, list) and value and isinstance(value[0], str):
                check(
                    value[0] in template["Resources"],
                    f"{path}: unresolved Fn::GetAtt resource {value[0]}",
                )
            else:
                errors.append(f"{path}: malformed Fn::GetAtt")
        for key, child in node.items():
            check_references(child, template, f"{path}.{key}")
    elif isinstance(node, list):
        for index, child in enumerate(node):
            check_references(child, template, f"{path}[{index}]")


def collect_iam_statements(templates: dict[str, dict]) -> list[tuple[str, dict]]:
    found: list[tuple[str, dict]] = []
    for stack, template in templates.items():
        for logical_id, resource in template["Resources"].items():
            if resource["Type"] == "AWS::IAM::Policy":
                for statement in props(resource).get("PolicyDocument", {}).get("Statement", []):
                    found.append((f"{stack}/{logical_id}", statement))
            if resource["Type"] == "AWS::IAM::Role":
                for policy in props(resource).get("Policies", []):
                    for statement in policy.get("PolicyDocument", {}).get("Statement", []):
                        found.append((f"{stack}/{logical_id}", statement))
    return found


def check_top_level(templates: dict[str, dict]) -> None:
    for stack, template in templates.items():
        check(
            set(template.keys()) <= {"Resources", "Outputs", "Parameters", "Rules"},
            f"{stack}: unexpected top-level keys {sorted(template.keys())}",
        )
        check(
            set(template.get("Parameters", {}).keys()) <= {"BootstrapVersion"},
            f"{stack}: unexpected parameters {sorted(template.get('Parameters', {}).keys())}",
        )
        check(
            set(template.get("Rules", {}).keys()) <= {"CheckBootstrapVersion"},
            f"{stack}: unexpected rules {sorted(template.get('Rules', {}).keys())}",
        )
        resource_types = {resource["Type"] for resource in template["Resources"].values()}
        check("AWS::CDK::Metadata" not in resource_types, f"{stack}: CDK metadata resource is forbidden")
        check(
            len(template["Resources"]) == STACKS[stack],
            f"{stack}: resource count {len(template['Resources'])} != expected {STACKS[stack]}",
        )
        check_references(template.get("Resources", {}), template, f"{stack}:Resources")
        check_references(template.get("Outputs", {}), template, f"{stack}:Outputs")


def check_ownership(templates: dict[str, dict]) -> None:
    for stack, template in templates.items():
        for logical_id, resource in template["Resources"].items():
            resource_type = resource["Type"]
            check(resource_type not in FORBIDDEN_TYPES, f"{stack}/{logical_id}: forbidden type {resource_type}")
            if resource_type == "AWS::Lambda::Function":
                check(stack.endswith("-Data"), f"{stack}/{logical_id}: Lambda only allowed for S3 custom-resource handlers")
                handler = str(props(resource).get("Handler", ""))
                check(handler == "index.handler", f"{stack}/{logical_id}: unexpected Lambda handler {handler}")
            if resource_type in CORE_TAGGED_TYPES and not logical_id.startswith(("CustomS3AutoDeleteObjects", "BucketNotifications")):
                tags = tags_of(resource)
                for key, value in REQUIRED_TAGS.items():
                    check(tags.get(key) == value, f"{stack}/{logical_id}: missing/wrong tag {key}={value!r}")
            if resource_type not in {"AWS::Lambda::Function", "Custom::S3AutoDeleteObjects", "Custom::S3BucketNotifications"}:
                text = json.dumps(resource)
                check("EcomCdkLab-" not in text, f"{stack}/{logical_id}: reference 51 stack name leaked")
                check("cdk-aws-cdk-lab" not in text, f"{stack}/{logical_id}: reference 51 prefix leaked")
                check("terraform" not in text.lower(), f"{stack}/{logical_id}: Terraform reference leaked")
                check("tf-" not in text.lower() or "utf-8" in text.lower(), f"{stack}/{logical_id}: tf- prefix leaked")
            for key in ("TableName", "RepositoryName", "TopicName", "QueueName", "RoleName", "LogGroupName"):
                value = props(resource).get(key)
                if isinstance(value, str):
                    if key == "LogGroupName":
                        check(PREFIX in value, f"{stack}/{logical_id}: {key} {value!r} must contain {PREFIX}")
                    else:
                        check(value.startswith(PREFIX), f"{stack}/{logical_id}: {key} {value!r} must start with {PREFIX}")
        for output_name, output in template.get("Outputs", {}).items():
            value = output.get("Export", {}).get("Name")
            if value is not None:
                check(
                    "EcomCdkAdv-aws-cdk-advanced-" in json.dumps(value),
                    f"{stack}: export {output_name} escapes the advanced lab",
                )


def check_iam(templates: dict[str, dict]) -> None:
    wildcard_actions: set[str] = set()
    for source, statement in collect_iam_statements(templates):
        actions = [str(action) for action in as_list(statement.get("Action"))]
        resources = as_list(statement.get("Resource"))
        check("*" not in actions, f"{source}: Action '*' is forbidden")
        for action in actions:
            check("*" not in action, f"{source}: wildcard action suffix forbidden: {action}")
        if "*" in resources:
            for action in actions:
                check(
                    action in ALLOWED_WILDCARD_ACTIONS,
                    f"{source}: Resource '*' not allowed for {action}",
                )
                wildcard_actions.add(action)
        for resource in resources:
            if isinstance(resource, str) and resource != "*" and "*" in resource:
                check(
                    resource.endswith("/*") or resource.endswith("/index/*"),
                    f"{source}: scoped wildcard resource expected, got {resource}",
                )
    check("ecr:GetAuthorizationToken" in wildcard_actions, "expected the unavoidable ECR auth-token wildcard")
    check("xray:PutTraceSegments" in wildcard_actions, "expected the X-Ray trace wildcard")

    for stack, template in templates.items():
        for logical_id, resource in template["Resources"].items():
            if resource["Type"] == "AWS::IAM::Role":
                for managed in props(resource).get("ManagedPolicyArns", []):
                    text = json.dumps(managed)
                    check(
                        any(policy in text for policy in ALLOWED_MANAGED_POLICIES),
                        f"{stack}/{logical_id}: unexpected managed policy {text}",
                    )


def check_network(template: dict) -> None:
    vpc = only_one(template, "AWS::EC2::VPC")
    check(props(vpc).get("CidrBlock") == "10.52.0.0/16", "VPC CIDR must be 10.52.0.0/16")
    check(props(vpc).get("EnableDnsHostnames") is True, "VPC DNS hostnames must be enabled")
    check(len(of_type(template, "AWS::EC2::Subnet")) == 4, "expected 4 subnets across 2 AZs")
    check(len(of_type(template, "AWS::EC2::NatGateway")) == 1, "expected exactly 1 NAT gateway")
    check(len(of_type(template, "AWS::EC2::InternetGateway")) == 1, "expected one internet gateway")
    endpoints = of_type(template, "AWS::EC2::VPCEndpoint")
    check(len(endpoints) == 6, "expected 6 VPC endpoints")
    gateway = [r for _, r in endpoints if props(r).get("VpcEndpointType") == "Gateway"]
    interface = [r for _, r in endpoints if props(r).get("VpcEndpointType") == "Interface"]
    check(len(gateway) == 2 and len(interface) == 4, "expected 2 gateway and 4 interface endpoints")
    gateway_text = json.dumps([props(r).get("ServiceName") for r in gateway])
    check("dynamodb" in gateway_text and "s3" in gateway_text, "DynamoDB and S3 gateway endpoints required")
    check(len(of_type(template, "AWS::EC2::FlowLog")) == 1, "expected one VPC flow log")
    check(len(of_type(template, "AWS::Logs::LogGroup")) == 1, "expected one flow-log group")

    groups = {props(r).get("GroupName"): r for _, r in of_type(template, "AWS::EC2::SecurityGroup")}
    alb = groups.get(f"{PREFIX}-alb-sg")
    service = groups.get(f"{PREFIX}-service-sg")
    check(alb is not None and service is not None, "expected ALB and service security groups")
    if alb and service:
        alb_ingress = props(alb).get("SecurityGroupIngress", [])
        check(len(alb_ingress) == 1, "ALB SG must have exactly one ingress rule")
        check(
            alb_ingress and alb_ingress[0].get("FromPort") == 80 and alb_ingress[0].get("CidrIp") == "0.0.0.0/0",
            "ALB SG must allow only HTTP 80 from 0.0.0.0/0",
        )
        alb_logical = next(lid for lid, r in of_type(template, "AWS::EC2::SecurityGroup") if props(r) is props(alb))
        service_logical = next(lid for lid, r in of_type(template, "AWS::EC2::SecurityGroup") if props(r) is props(service))
        standalone_egress = [
            props(r) for _, r in of_type(template, "AWS::EC2::SecurityGroupEgress")
            if props(r).get("GroupId", {}).get("Fn::GetAtt", [None])[0] == alb_logical
        ]
        check(
            len(standalone_egress) == 1 and standalone_egress[0].get("FromPort") == 8080,
            "ALB SG egress must be only a standalone rule to service port 8080",
        )
        service_ingress = list(props(service).get("SecurityGroupIngress", []))
        standalone_ingress = [
            props(r) for _, r in of_type(template, "AWS::EC2::SecurityGroupIngress")
            if props(r).get("GroupId", {}).get("Fn::GetAtt", [None])[0] == service_logical
        ]
        service_ingress.extend(standalone_ingress)
        check(len(service_ingress) == 2, "service SG must have exactly two ingress rules")
        check(
            all(rule.get("FromPort") == 8080 for rule in service_ingress),
            "service SG ingress must be only port 8080",
        )
        check(
            not any(rule.get("CidrIp") == "0.0.0.0/0" for rule in service_ingress),
            "service SG must never allow public ingress",
        )
        check(
            any(rule.get("CidrIp") == "10.52.0.0/16" for rule in service_ingress),
            "service SG must allow VPC-local NLB/API Gateway traffic",
        )
        service_egress = props(service).get("SecurityGroupEgress", [])
        check(any(rule.get("FromPort") == 443 and rule.get("CidrIp") == "0.0.0.0/0" for rule in service_egress), "service SG needs HTTPS egress via NAT/endpoints")
        check(all(rule.get("FromPort") in {443, 53} for rule in service_egress), "service SG egress must be only 443/53")


def check_data(template: dict) -> None:
    tables = {props(r).get("TableName"): r for _, r in of_type(template, "AWS::DynamoDB::Table")}
    check(len(tables) == 3, "expected 3 DynamoDB tables")
    products = tables.get(f"{PREFIX}-products")
    invoices = tables.get(f"{PREFIX}-invoices")
    audit = tables.get(f"{PREFIX}-audit")
    check(products is not None and invoices is not None and audit is not None, "missing DynamoDB table")
    if products and invoices and audit:
        check(props(products).get("BillingMode") == "PAY_PER_REQUEST", "products table must be on-demand")
        check(props(invoices).get("BillingMode") == "PAY_PER_REQUEST", "invoices table must be on-demand")
        check(props(audit).get("BillingMode", "PROVISIONED") == "PROVISIONED", "audit table must be provisioned")
        check(props(audit).get("ProvisionedThroughput", {}).get("ReadCapacityUnits") == 5, "audit table read capacity 5")
        check(len(props(products).get("GlobalSecondaryIndexes", [])) == 1, "products table GSI1")
        check(len(props(invoices).get("GlobalSecondaryIndexes", [])) == 2, "invoices table GSI1/GSI2")
        for table in (products, invoices, audit):
            check(props(table).get("PointInTimeRecoverySpecification", {}).get("PointInTimeRecoveryEnabled") is True, "PITR required")
            check(props(table).get("StreamSpecification", {}).get("StreamViewType") is not None, "streams required")
            check(props(table).get("SSESpecification", {}).get("SSEEnabled") is True, "table encryption required")
            check(len(props(table).get("KeySchema", [])) == 2, "composite key required")
    check(len(of_type(template, "AWS::ApplicationAutoScaling::ScalableTarget")) == 2, "audit table autoscaling targets")
    check(len(of_type(template, "AWS::ApplicationAutoScaling::ScalingPolicy")) == 2, "audit table scaling policies")

    bucket = only_one(template, "AWS::S3::Bucket")
    pab = props(bucket).get("PublicAccessBlockConfiguration", {})
    check(all(pab.get(key) is True for key in ("BlockPublicAcls", "BlockPublicPolicy", "IgnorePublicAcls", "RestrictPublicBuckets")), "S3 block public access must be complete")
    check(props(bucket).get("AccessControl") is None, "S3 must not use ACL access control")
    check(props(bucket).get("BucketEncryption", {}).get("ServerSideEncryptionConfiguration", [{}])[0].get("ServerSideEncryptionByDefault", {}).get("SSEAlgorithm") == "AES256", "S3 SSE-S3 encryption required")
    check(props(bucket).get("VersioningConfiguration", {}).get("Status") == "Enabled", "S3 versioning required")
    check(len(props(bucket).get("LifecycleConfiguration", {}).get("Rules", [])) >= 3, "S3 lifecycle rules required")
    check(len(props(bucket).get("CorsConfiguration", {}).get("CorsRules", [])) == 1, "S3 CORS required")
    check(len(of_type(template, "Custom::S3BucketNotifications")) == 1, "S3 event notification required")
    check(len(of_type(template, "Custom::S3AutoDeleteObjects")) == 1, "S3 auto-delete teardown helper required")
    bucket_policy = of_type(template, "AWS::S3::BucketPolicy")
    check(len(bucket_policy) == 1, "S3 enforceSSL bucket policy required")
    if bucket_policy:
        check("aws:SecureTransport" in json.dumps(props(bucket_policy[0][1])), "S3 bucket policy must enforce TLS")
    notifications = of_type(template, "Custom::S3BucketNotifications")
    if notifications:
        queue_configs = props(notifications[0][1]).get("NotificationConfiguration", {}).get("QueueConfigurations", [])
        check(len(queue_configs) == 1 and queue_configs[0].get("Filter", {}).get("Key", {}).get("FilterRules", [{}])[0].get("Value") == "invoices/", "S3 notification must filter invoices/ prefix")

    queues = {props(r).get("QueueName"): r for _, r in of_type(template, "AWS::SQS::Queue")}
    check(len(queues) == 6, "expected 6 SQS queues")
    for suffix in ("invoice-events", "product-events", "product-failure"):
        main = queues.get(f"{PREFIX}-{suffix}")
        dlq = queues.get(f"{PREFIX}-{suffix}-dlq")
        check(main is not None and dlq is not None, f"missing queue pair for {suffix}")
        if main:
            check(props(main).get("RedrivePolicy") is not None, f"{suffix} needs DLQ redrive")
            check(props(main).get("SqsManagedSseEnabled") is True, f"{suffix} needs SQS-managed encryption")
            check(props(main).get("ReceiveMessageWaitTimeSeconds") == 20, f"{suffix} needs long polling")
    for queue in queues.values():
        check(props(queue).get("SqsManagedSseEnabled") is True, "SQS managed encryption required")

    topics = {props(r).get("TopicName"): r for _, r in of_type(template, "AWS::SNS::Topic")}
    check(len(topics) == 2, "expected 2 SNS topics")
    for suffix in ("product-events", "product-failure"):
        topic = topics.get(f"{PREFIX}-{suffix}")
        check(topic is not None, f"missing SNS topic {suffix}")
        if topic:
            check("alias/aws/sns" in json.dumps(props(topic).get("KmsMasterKeyId")), "SNS topic must use AWS-managed key")
    subs = of_type(template, "AWS::SNS::Subscription")
    check(len(subs) == 2, "expected 2 SNS-to-SQS subscriptions")
    for _, subscription in subs:
        check(props(subscription).get("FilterPolicy") is not None, "SNS subscription filter policy required")
        check(props(subscription).get("RedrivePolicy") is not None, "SNS subscription DLQ required")
        check(props(subscription).get("RawMessageDelivery") is True, "SNS raw message delivery required")
    check(len(of_type(template, "AWS::SQS::QueuePolicy")) == 5, "expected 5 SQS queue policies")


def check_ecr(template: dict) -> None:
    repos = of_type(template, "AWS::ECR::Repository")
    check(len(repos) == 3, "expected 3 ECR repositories")
    for _, repo in repos:
        check(str(props(repo).get("RepositoryName", "")).startswith(PREFIX), "repo name prefix")
        check(props(repo).get("ImageTagMutability") == "IMMUTABLE", "ECR tags must be immutable")
        check(props(repo).get("ImageScanningConfiguration", {}).get("ScanOnPush") is True, "ECR scan on push required")
        check(props(repo).get("EmptyOnDelete") is True, "ECR emptyOnDelete required for teardown")
        policy = props(repo).get("LifecyclePolicy", {}).get("LifecyclePolicyText")
        check(policy is not None, "ECR lifecycle policy required")
        if isinstance(policy, str):
            rules = json.loads(policy).get("rules", [])
        else:
            rules = (policy or {}).get("rules", [])
        check(len(rules) == 2, "ECR lifecycle policy must have 2 rules")


def check_compute(template: dict) -> None:
    check(len(of_type(template, "AWS::ECS::Cluster")) == 1, "expected 1 ECS cluster")
    check(len(of_type(template, "AWS::ECS::TaskDefinition")) == 3, "expected 3 task definitions")
    check(len(of_type(template, "AWS::ECS::Service")) == 3, "expected 3 ECS services")
    task_defs = of_type(template, "AWS::ECS::TaskDefinition")
    for _, task in task_defs:
        containers = props(task).get("ContainerDefinitions", [])
        check(len(containers) == 2, "each task must have app + X-Ray sidecar")
        app = next((c for c in containers if c.get("Name") != "xray-daemon"), None)
        xray = next((c for c in containers if c.get("Name") == "xray-daemon"), None)
        check(app is not None and xray is not None, "missing app or X-Ray container")
        if app:
            env = {entry.get("Name"): entry.get("Value") for entry in app.get("Environment", [])}
            check(env.get("ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED") == "false", "event relay must be disabled")
            check(env.get("AWS_XRAY_DAEMON_ADDRESS") == "127.0.0.1:2000", "X-Ray daemon address required")
            check(app.get("User") == "10001", "container must run as non-root uid 10001")
            check(any(pm.get("ContainerPort") == 8080 for pm in app.get("PortMappings", [])), "container port 8080 required")
            check(not any("SECRET" in str(k) and str(v).strip() for k, v in env.items() if "SECRET_KEY" in str(k)), "secret env values must stay blank")
        if xray:
            check("xray/aws-xray-daemon" in json.dumps(xray.get("Image")), "X-Ray daemon sidecar image required")
    for _, service in of_type(template, "AWS::ECS::Service"):
        check(props(service).get("DesiredCount") == 1, "default desired count must be 1")
        deployment = props(service).get("DeploymentConfiguration", {})
        check(deployment.get("MinimumHealthyPercent") == 0 and deployment.get("MaximumPercent") == 100, "deployment percentages")
        check(deployment.get("DeploymentCircuitBreaker", {}).get("Rollback") is True, "circuit breaker rollback required")
        awsvpc = props(service).get("NetworkConfiguration", {}).get("AwsvpcConfiguration", {})
        check(awsvpc.get("AssignPublicIp") == "DISABLED", "tasks must not get public IPs")
    check(len(of_type(template, "AWS::ApplicationAutoScaling::ScalableTarget")) == 3, "expected 3 service scalable targets")
    check(len(of_type(template, "AWS::ApplicationAutoScaling::ScalingPolicy")) == 6, "expected 6 service scaling policies")
    check(len(of_type(template, "AWS::IAM::Role")) == 6, "expected 3 execution + 3 task roles")
    check(len(of_type(template, "AWS::IAM::Policy")) == 6, "expected 6 inline role policies")
    check(len(of_type(template, "AWS::Logs::LogGroup")) == 3, "expected 3 service log groups")


def check_edge(template: dict) -> None:
    load_balancers = of_type(template, "AWS::ElasticLoadBalancingV2::LoadBalancer")
    check(len(load_balancers) == 2, "expected ALB + NLB")
    alb = only_one(template, "AWS::ElasticLoadBalancingV2::LoadBalancer", lambda r: props(r).get("Type") == "application")
    nlb = only_one(template, "AWS::ElasticLoadBalancingV2::LoadBalancer", lambda r: props(r).get("Type") == "network")
    check(props(alb).get("Scheme") == "internet-facing", "ALB must be internet-facing")
    check(props(nlb).get("Scheme") == "internal", "NLB must be internal")
    check(props(alb).get("Name") == f"{PREFIX}-alb", "ALB name must carry the full lab prefix")
    check(props(nlb).get("Name") == f"{PREFIX}-nlb", "NLB name must carry the full lab prefix")
    target_groups = of_type(template, "AWS::ElasticLoadBalancingV2::TargetGroup")
    check(len(target_groups) == 6, "expected 3 NLB + 3 ALB target groups")
    for _, target_group in target_groups:
        check(props(target_group).get("HealthCheckPath") == "/health/ready", "target health check path")
        check(props(target_group).get("TargetType") == "ip", "target type IP")
    check(len(of_type(template, "AWS::ElasticLoadBalancingV2::Listener")) == 4, "expected 4 listeners")
    check(len(of_type(template, "AWS::ElasticLoadBalancingV2::ListenerRule")) == 2, "expected 2 ALB path rules")

    api = only_one(template, "AWS::ApiGateway::RestApi")
    check(props(api).get("Name") == f"{PREFIX}-api", "API name")
    vpc_link = only_one(template, "AWS::ApiGateway::VpcLink")
    check(props(vpc_link).get("Name") == f"{PREFIX}-vpclink", "VPC Link name must carry the full lab prefix")
    check(len(of_type(template, "AWS::ApiGateway::VpcLink")) == 1, "expected one VPC Link")
    check(len(of_type(template, "AWS::ApiGateway::RequestValidator")) == 1, "expected request validator")
    check(len(of_type(template, "AWS::ApiGateway::Model")) == 2, "expected 2 request models")
    usage_plan = only_one(template, "AWS::ApiGateway::UsagePlan")
    check(props(usage_plan).get("UsagePlanName") == f"{PREFIX}-usage-plan", "usage plan name must carry the full lab prefix")
    check(props(usage_plan).get("Throttle", {}).get("RateLimit") == 25, "usage plan rate limit must be 25")
    check(props(usage_plan).get("Throttle", {}).get("BurstLimit") == 50, "usage plan burst limit must be 50")
    check(props(usage_plan).get("Quota", {}).get("Limit") == 1000 and props(usage_plan).get("Quota", {}).get("Period") == "DAY", "usage plan daily quota must be 1000/day")
    api_key = only_one(template, "AWS::ApiGateway::ApiKey")
    check(props(api_key).get("Name") == f"{PREFIX}-api-key", "API key name must carry the full lab prefix")
    check(len(of_type(template, "AWS::ApiGateway::UsagePlanKey")) == 1, "expected usage plan key")
    check(len(of_type(template, "AWS::ApiGateway::Account")) == 1, "API Gateway CloudWatch account role required")
    check(len(of_type(template, "AWS::ApiGateway::Stage")) == 1, "expected one stage")
    methods = of_type(template, "AWS::ApiGateway::Method")
    check(len(methods) == 9, "expected 6 API methods + 3 CORS OPTIONS")
    for _, method in methods:
        if props(method).get("HttpMethod") == "OPTIONS":
            continue
        check(props(method).get("ApiKeyRequired") is True, "every non-OPTIONS method must require an API key")
        integration = props(method).get("Integration", {})
        check(integration.get("Type") == "HTTP_PROXY", "integration must be HTTP_PROXY")
        check(integration.get("ConnectionType") == "VPC_LINK", "integration must use VPC Link")
        uri = integration.get("Uri")
        check(uri is not None and ("DNSName" in json.dumps(uri) or ".elb.amazonaws.com" in json.dumps(uri)), "integration URI must target the NLB")
    for _, method in methods:
        if props(method).get("HttpMethod") == "POST":
            check(props(method).get("RequestModels") is not None, "POST needs request model validation")
            check(props(method).get("RequestValidatorId") is not None, "POST needs request validator")
    stage = only_one(template, "AWS::ApiGateway::Stage")
    check(props(stage).get("AccessLogSetting") is not None, "stage access logging required")
    check(props(stage).get("TracingEnabled") is True, "stage X-Ray tracing required")
    settings = props(stage).get("MethodSettings", [])
    check(settings and settings[0].get("MetricsEnabled") is True, "stage metrics required")
    check(len(of_type(template, "AWS::Logs::LogGroup")) == 1, "expected API access log group")


def check_observability(template: dict) -> None:
    check(len(of_type(template, "AWS::CloudWatch::Dashboard")) == 1, "expected dashboard")
    dashboard = only_one(template, "AWS::CloudWatch::Dashboard")
    body = props(dashboard).get("DashboardBody")
    check(body is not None, "dashboard body required")
    body_text = str(body)
    for title in ("ECS CPU", "ECS memory", "Public ALB", "API Gateway", "DynamoDB", "SQS"):
        check(title in body_text, f"dashboard widget missing: {title}")
    alarms = of_type(template, "AWS::CloudWatch::Alarm")
    check(len(alarms) == 17, "expected 17 CloudWatch alarms")
    topic_entries = of_type(template, "AWS::SNS::Topic")
    topic = only_one(template, "AWS::SNS::Topic")
    topic_ids = {logical_id for logical_id, _ in topic_entries}
    check(props(topic).get("TopicName") == f"{PREFIX}-alarms", "alarm topic name")
    for _, alarm in alarms:
        actions = props(alarm).get("AlarmActions", [])
        check(any(action.get("Ref") in topic_ids for action in actions), "alarm action must route to the alarm SNS topic")
        check(str(props(alarm).get("AlarmName", "")).startswith("EcomCdkAdv-aws-cdk-advanced-Observability-"), "alarm name prefix")
    group = only_one(template, "AWS::XRay::Group")
    group_name = props(group).get("GroupName", "")
    check(len(str(group_name)) <= 32 and str(group_name).startswith(PREFIX), "X-Ray group name must fit 32 chars and prefix")
    check(len(of_type(template, "AWS::XRay::SamplingRule")) == 1, "expected X-Ray sampling rule")
    budget = only_one(template, "AWS::Budgets::Budget")
    budget_props = props(budget).get("Budget", {})
    check(budget_props.get("BudgetType") == "COST" and budget_props.get("TimeUnit") == "MONTHLY", "monthly cost budget required")
    check(budget_props.get("BudgetLimit", {}).get("Amount") == 25 and budget_props.get("BudgetLimit", {}).get("Unit") == "USD", "budget limit must be 25 USD")


def validate(directory: Path) -> None:
    if not directory.is_dir():
        print(f"synth output directory not found: {directory}", file=sys.stderr)
        raise SystemExit(2)
    files = sorted(directory.glob("*.template.json"))
    templates: dict[str, dict] = {}
    for file in files:
        stack = file.name[: -len(".template.json")]
        templates[stack] = json.loads(file.read_text(encoding="utf-8"))

    check(set(templates.keys()) == set(STACKS.keys()), f"unexpected stack set: {sorted(templates.keys())}")
    if set(templates.keys()) != set(STACKS.keys()):
        return

    check_top_level(templates)
    check_ownership(templates)
    check_iam(templates)
    check_network(templates["EcomCdkAdv-aws-cdk-advanced-Network"])
    check_data(templates["EcomCdkAdv-aws-cdk-advanced-Data"])
    check_ecr(templates["EcomCdkAdv-aws-cdk-advanced-Ecr"])
    check_compute(templates["EcomCdkAdv-aws-cdk-advanced-Compute"])
    check_edge(templates["EcomCdkAdv-aws-cdk-advanced-Edge"])
    check_observability(templates["EcomCdkAdv-aws-cdk-advanced-Observability"])

    total = sum(len(template["Resources"]) for template in templates.values())
    types = Counter(
        resource["Type"]
        for template in templates.values()
        for resource in template["Resources"].values()
    )
    serialized = json.dumps(templates)
    for forbidden in ("AKIA", "ASIA", "BEGIN PRIVATE KEY", "ghp_"):
        check(forbidden not in serialized, f"template contains forbidden secret-like literal {forbidden}")
    if errors:
        print(f"TEMPLATE VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
        for index, error in enumerate(errors[:80], start=1):
            print(f"  {index:02d}. {error}", file=sys.stderr)
        if len(errors) > 80:
            print(f"  ... and {len(errors) - 80} more", file=sys.stderr)
        raise SystemExit(1)
    print(
        f"TEMPLATE VALIDATION PASSED: 6 isolated stacks, {total} resources across {len(types)} types; "
        "tags/names/ownership, network/PrivateLink, DynamoDB/S3/SQS/SNS, ECR, ECS/X-Ray/autoscaling, "
        "NLB/VPC Link/API Gateway/ALB, observability/budget, IAM scope and teardown-safe stores verified."
    )


def main() -> int:
    directory = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "cdk.out"
    validate(directory)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 18 — `05_INFRASTRUCTURE/aws-cdk-advanced/scripts/scan_project.py` — NEW (file 18 of 20 for optional reference 51A)

Purpose: Local secret, TODO/FIXME/HACK marker and suppression scan; skips dependencies/build output and itself.

````python
#!/usr/bin/env python3
"""Local secret and suppression scan for the isolated CDK lab project.

This is a teaching guardrail, not a replacement for a dedicated secret scanner.
It intentionally skips installed dependencies and build/synth output, which are
not committed. It never calls AWS.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP_DIRS = {"node_modules", "dist", "cdk.out", ".git", "__pycache__"}
SKIP_FILES = {"cdk.context.json"}
TEXT_SUFFIXES = {".ts", ".js", ".json", ".sh", ".py", ".md", ".yml", ".yaml", ".txt", ""}
MAX_FILE_BYTES = 1_500_000

# Build sensitive literals from fragments so this scanner does not flag itself.
FORBIDDEN_PATTERNS = [
    ("TODO/FIXME/HACK marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    ("TypeScript suppression", re.compile("@ts-" + "ignore|@ts-" + "expect-error")),
    ("lint suppression", re.compile("es" + "lint-disable|prettier-" + "ignore")),
    ("CDK nag suppression", re.compile("Nag" + "Suppressions|cdk-" + "nag-ignore|cfn_" + "nag")),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("AWS secret access key assignment", re.compile(r"aws_secret_access_key\s*[:=]\s*['\"][A-Za-z0-9/+=]{20,}['\"]", re.IGNORECASE)),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("hardcoded password assignment", re.compile(r"(?i)\b(password|passwd|secret)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]")),
]
ALLOW_EXTRA_JSON = {"tsconfig.json", "package-lock.json", "cdk.json", "package.json"}


def main() -> int:
    project_root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    if not project_root.is_dir():
        print(f"project root not found: {project_root}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    for path in sorted(project_root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue
        if path.name in SKIP_FILES:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        if path.suffix not in TEXT_SUFFIXES and path.name not in ALLOW_EXTRA_JSON:
            continue
        if path.stat().st_size > MAX_FILE_BYTES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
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

### File 19 — `05_INFRASTRUCTURE/aws-cdk-advanced/scripts/run-local-validation.sh` — NEW (file 19 of 20 for optional reference 51A)

Purpose: 7-step offline validation wrapper: offline npm ci, build, tests, temp-dir no-AWS synth, template validator, project scan and reference doc validator.

````bash
#!/usr/bin/env bash
# Offline, no-AWS local validation for the isolated advanced CDK lab (reference 51A).
# This script never runs cdk bootstrap, diff, deploy or destroy.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "[1/7] Installing pinned dependencies from the offline npm cache..."
npm ci --offline --ignore-scripts --no-audit --no-fund

echo "[2/7] Compiling TypeScript..."
npm run build

echo "[3/7] Running CDK assertion/unit tests and deterministic snapshot test..."
node --test test/*.test.js

TMP_OUT="$(mktemp -d "${TMPDIR:-/tmp}/ecom-cdk-advanced-synth.XXXXXX")"
cleanup() {
  rm -rf "$TMP_OUT"
}
trap cleanup EXIT

echo "[4/7] Synthesizing the six environment-agnostic stacks without AWS credentials..."
env -u AWS_PROFILE -u AWS_DEFAULT_PROFILE -u AWS_SESSION_TOKEN -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY -u AWS_SECURITY_TOKEN \
  AWS_EC2_METADATA_DISABLED=true CDK_DEFAULT_ACCOUNT= CDK_DEFAULT_REGION= \
  ./node_modules/.bin/cdk synth --no-notices --output "$TMP_OUT" >/dev/null

for stack in Network Ecr Data Compute Edge Observability; do
  test -f "$TMP_OUT/EcomCdkAdv-aws-cdk-advanced-${stack}.template.json"
done

echo "[5/7] Validating all six synthesized templates against reference 51A guardrails..."
python3 scripts/validate_template.py "$TMP_OUT"

echo "[6/7] Scanning project files for secrets, markers and suppressions..."
python3 scripts/scan_project.py "$PROJECT_DIR"

echo "[7/7] Verifying reference 51A full-file sections, diagrams, turn record and map pointer..."
python3 scripts/verify_reference_51a.py

echo "LOCAL VALIDATION PASSED: offline install, build, 11 tests, six-stack synth, template guardrails, project scan and reference 51A doc validation succeeded."
````

### File 20 — `05_INFRASTRUCTURE/aws-cdk-advanced/scripts/verify_reference_51a.py` — NEW (file 20 of 20 for optional reference 51A)

Purpose: Offline reference validator: exact 20 full-file sections, 10 numbered Mermaid diagrams, required disclosures, snapshot counts, no residue, map row 51A and pointer 52.

````python
#!/usr/bin/env python3
"""Offline validator for reference 51A documentation and project sections.

Checks that every documented full-file section matches the actual file exactly,
that required explanatory sections and numbered Mermaid diagrams exist, that the
turn record is preserved at the end, that the advanced snapshot holds six stack
templates, that no cdk.out residue exists, and that the service map keeps the
advanced extension row 51A while the canonical pointer stays at reference 52.
It never calls AWS.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[1]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"

EXPECTED_FILES = [
    "05_INFRASTRUCTURE/aws-cdk-advanced/.gitignore",
    "05_INFRASTRUCTURE/aws-cdk-advanced/package.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/package-lock.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/tsconfig.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/cdk.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/README.md",
    "05_INFRASTRUCTURE/aws-cdk-advanced/app/main.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/advanced-config.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/network-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/ecr-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/data-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/compute-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/edge-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/observability-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/test/advanced-lab.test.js",
    "05_INFRASTRUCTURE/aws-cdk-advanced/test/__snapshots__/advanced-lab.template.snapshot.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/scripts/validate_template.py",
    "05_INFRASTRUCTURE/aws-cdk-advanced/scripts/scan_project.py",
    "05_INFRASTRUCTURE/aws-cdk-advanced/scripts/run-local-validation.sh",
    "05_INFRASTRUCTURE/aws-cdk-advanced/scripts/verify_reference_51a.py",
]
REQUIRED_HEADINGS = [
    "# 51A — AWS CDK Advanced Isolated Capstone Lab Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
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


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 51A VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
    for index, error in enumerate(errors, start=1):
        print(f"  {index:02d}. {error}", file=sys.stderr)
    return 1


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
    diagram_headings = re.findall(r"^### Diagram 51A\.(\d+) — ", doc, re.M)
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

    required_disclosures = [
        "NOT EXECUTED",
        "ADR-0010",
        "ADR-0011",
        "audit-service",
        "invoice-service",
        "PostgreSQL",
        "Kafka",
        "catalog-service",
        "ecr:GetAuthorizationToken",
        "X-Ray",
        "residual",
        "optional",
        "reference 52",
        "52",
        "429",
        "Terraform",
        "SQS",
        "SNS",
        "DynamoDB",
        "PrivateLink",
        "VPC Link",
    ]
    for phrase in required_disclosures:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")

    placeholder_marker = "PLACE" + "HOLDER"
    if placeholder_marker in doc:
        errors.append(f"document still contains a {placeholder_marker} marker")

    snapshot_path = PROJECT_ROOT / "test/__snapshots__/advanced-lab.template.snapshot.json"
    try:
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"advanced snapshot cannot be loaded: {error}")
        snapshot = {}
    if len(snapshot) != 6:
        errors.append(f"snapshot must contain 6 stack templates, found {len(snapshot)}")
    total_resources = sum(len(template.get("Resources", {})) for template in snapshot.values())
    if total_resources != 169:
        errors.append(f"snapshot must contain 169 resources, found {total_resources}")

    if (PROJECT_ROOT / "cdk.out").exists():
        errors.append("cdk.out residue exists in project; synth must use a temp output directory")
    if (PROJECT_ROOT / "cdk.context.json").exists():
        errors.append("cdk.context.json residue exists in project")

    if not MAP_PATH.is_file():
        errors.append(f"service reference map missing: {MAP_PATH}")
    else:
        map_text = MAP_PATH.read_text(encoding="utf-8")
        row_51a = next(
            (
                line
                for line in map_text.splitlines()
                if line.startswith("| 51A |")
                and "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md" in line
            ),
            "",
        )
        if not row_51a:
            errors.append("service map row 51A registry entry is missing")
        if row_51a and ("PLANNED" in row_51a or "NOT CREATED" in row_51a):
            errors.append("service map registry row 51A still marks reference 51A as planned")
        if "reference **`52`**" not in map_text and "reference `52`" not in map_text:
            errors.append("service map does not point the next numbered move at reference 52")
        if "| 51 |" not in map_text:
            errors.append("service map row 51 was modified or removed")

    if errors:
        return fail(errors)
    print(
        "REFERENCE 51A VALIDATION PASSED: "
        f"{len(sections)}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{len(mermaid_blocks)} numbered Mermaid diagrams, six-stack 169-resource snapshot, "
        "required ADR-0010/ADR-0011 honesty disclosures, turn record at end, map row 51A and pointer at 52."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

## Local validation evidence (actually executed 2026-12-18, no AWS calls)

All commands below were run inside `05_INFRASTRUCTURE/aws-cdk-advanced/` on the local workstation only. No AWS credentials, account, region target, AWS CLI v2, CDK bootstrap/deploy/destroy or cloud API was invoked.

| Check | Exact command | Actual result (local only) |
|---|---|---|
| Offline dependency install | `npm ci --offline --ignore-scripts --no-audit --no-fund` | `added 27 packages` from offline npm cache; lockfile respected/unchanged. |
| Strict TypeScript build | `npm run build` | Exit 0, no errors; emits `dist/app/main.js` and `dist/stacks/*.js`. |
| Assertion + snapshot tests | `node --test test/*.test.js` | `tests 11`, `pass 11`, `fail 0`; snapshot matches committed six-stack projection. |
| No-AWS temp synth | wrapper clears AWS env + `CDK_DEFAULT_ACCOUNT`/`CDK_DEFAULT_REGION`, runs `./node_modules/.bin/cdk synth --no-notices --output <temp-dir>` | 6 template files for `EcomCdkAdv-aws-cdk-advanced-{Network,Ecr,Data,Compute,Edge,Observability}`; 169 resources across 56 types; no `AWS::CDK::Metadata`; temp dir removed by trap. |
| Template guardrails | `python3 scripts/validate_template.py <temp-dir>` | `TEMPLATE VALIDATION PASSED: 6 isolated stacks, 169 resources across 56 types...` (isolation/names/tags, network/PrivateLink, data/encryption, SQS/SNS/DLQ, ECR, ECS/X-Ray/scaling, ALB/NLB/VPC Link/API Gateway, observability/budget, IAM allowlist, teardown-safe settings). |
| Secret/marker/suppression scan | `python3 scripts/scan_project.py .` | `PROJECT SCAN PASSED: scanned 19 text files; no hardcoded secrets, TODO/FIXME/HACK markers or suppressions found.` (scanner intentionally skips itself). |
| Reference doc + map validator | `python3 scripts/verify_reference_51a.py` | `REFERENCE 51A VALIDATION PASSED: 20/20 exact full-file sections, 10 numbered Mermaid diagrams, six-stack 169-resource snapshot, required ADR-0010/ADR-0011 honesty disclosures, turn record at end, map row 51A and pointer at 52.` |
| Full local wrapper | `npm run validate:local` | Exit 0; final line `LOCAL VALIDATION PASSED: offline install, build, 11 tests, six-stack synth, template guardrails, project scan and reference 51A doc validation succeeded.` |
| Mermaid renders | `/opt/homebrew/bin/mmdc -i <diagram>.mmd -o <diagram>.svg` for all 10 blocks | 10/10 diagrams rendered successfully (no parse errors). |
| Map table widths | Local Python table-column check over all pipe tables in `SERVICE_REFERENCE_MAP.md` | `table column mismatch blocks: 0`; row `51A` present; row `51` kept; canonical pointer `52`. |
| Residue check | Inspect project workspace after validation | No `cdk.out/`, no `cdk.context.json`; `node_modules/`, `dist/` ignored by `.gitignore`; no cloud resource created. |

**What this evidence proves:** the TypeScript project compiles, the six CDK stacks synthesize deterministically without AWS environment lookup, the committed snapshot matches, static guardrails and scanners pass, the reference embeds every project file exactly and the diagrams render. **What it does not prove:** application compatibility with DynamoDB/SQS/SNS, deployed AWS behavior, API Gateway authentication/authorization security, `429` throttling behavior, alarm notification delivery, X-Ray ingestion or cost/teardown in a real account.

## Warnings, limitations and honest gap register

| Area | Limitation / warning | Required action before any cloud claim |
|---|---|---|
| Cloud execution | Nothing deployed; all `cdk bootstrap/diff/deploy/destroy`, image push, smoke, alarm proof, residual checks are **NOT EXECUTED**. | Recorded account/region/budget/expiry approval; run cloud-only steps and update evidence only with real outputs. |
| Java `audit-service` | Actual config uses PostgreSQL datasource, Kafka events and S3 archive bucket; synthesized task/env assumes DynamoDB audit table, SQS queues/DLQs and SNS/DLQ wiring. | Implement/test adapters or explicitly re-scope task definitions/env to actual service capability. Do not deploy as-is and claim DynamoDB/SQS/SNS works. |
| Java `invoice-service` | Actual config uses PostgreSQL datasource, Kafka storage events and S3 (`INVOICE_STORAGE_BUCKET`); synthesized wiring assumes DynamoDB invoices table, SQS invoice queue/DLQ and S3 vault. | Implement/test adapters or re-scope; verify S3 event path and bucket/policy integration. |
| `catalog-service` (`products`) | Closest match: supports DynamoDB table name/GSIs via `CATALOG_TABLE_NAME`; synthesized env includes SNS publish/X-Ray wiring that still needs verification against actual code/config. | Confirm exact env/property names and event publisher adapter; smoke-test only after approval. |
| Security | Public ALB is HTTP-only; no TLS/ACM/WAF; API key is lab placeholder; no Keycloak/BFF/IdP or real auth; Fargate sidecar uses public ECR image. | Treat as synthetic lab only; add real auth/TLS/WAF/private image mirroring in a separately approved production design. |
| Data durability/teardown | DynamoDB/S3/ECR removal policies are `DESTROY` with PITR/versioning/auto-delete helpers; S3 event/auto-delete Lambda custom resources exist. `cdk destroy` may still leave backups, versions, images, logs, budget objects, ENIs/EIPs, roles or VPC Link. | Apply reference `52` lifecycle/residual procedure; independently inventory all resources and billing after destroy. |
| Messaging semantics | SQS/SNS/DLQ/filter configuration is synthesized only; idempotency, ordering, replay, DLQ redrive and poison-message handling are not live-tested. | Add adapter-level and integration tests; run cloud smoke only with approval. |
| API Gateway/edge | Usage plan 25 rate/50 burst/1000 day and request validation are synthesized; `429` behavior and model enforcement not executed. `API Gateway Account`/CloudWatch role is global-ish account setting in a real account. | Review account impact, run approved smoke including negative requests and throttle/quota test; re-check residual after destroy. |
| Observability/cost | 17 alarms/dashboard/X-Ray group/sampling/budget are invalid until deployed; USD 25 budget is a notification object, not a hard spending cap. | Configure alarm subscriptions/confirmation, verify real metrics/traces and billing; keep teardown date/budget guardrails. |
| Scope/ownership | 51A is optional, non-numbered, not ADR-0010 and not enterprise production; sharing any Terraform/`51` resource is forbidden. | Keep reference `51`/ADR-0010 untouched and canonical pointer at `52`. |
| Local scan limits | `scan_project.py` is a teaching guardrail, not a full secret scanner; it skips dependencies/build output and itself. | Add repository-level secret scanning in CI if used beyond the course. |

## Cloud-only procedure (documented only, NOT EXECUTED)

**Precondition:** do **not** run any command in this section until all of these are true: (1) recorded human approval for AWS account, region, synthetic-data-only budget and teardown date; (2) review/decision on Java `audit-service`/`invoice-service` adapters or explicit task re-scope; (3) review of `cdk diff` and account-level API Gateway CloudWatch role impact; (4) reference `52` lifecycle/residual plan ready. This section is a procedure, not evidence.

```bash
cd 05_INFRASTRUCTURE/aws-cdk-advanced
export CDK_DEFAULT_ACCOUNT=<approved-account-id>
export CDK_DEFAULT_REGION=<approved-region>
export AWS_PROFILE=<approved-profile>
export CDK_ADV_ENV=aws-cdk-advanced
export CDK_ADV_IMAGE_TAG=<immutable-tag>
export CDK_ADV_OAUTH_ISSUER_URI=https://<approved-issuer>/realms/ecommerce
export CDK_ADV_EXPIRY=<approved-teardown-date-YYYY-MM-DD>

# Review build/synth/diff first.
npm run build
./node_modules/.bin/cdk synth --no-notices
./node_modules/.bin/cdk bootstrap aws://$CDK_DEFAULT_ACCOUNT/$CDK_DEFAULT_REGION

# Phase 1: create infrastructure and empty ECR repositories with zero tasks.
export CDK_ADV_DESIRED_COUNT=0
./node_modules/.bin/cdk diff --all
./node_modules/.bin/cdk deploy --all --require-approval never

# Build and push images to the three lab ECR repository URIs using immutable tags.
# (Requires adapter/re-scope decision before expecting services to function.)

# Phase 2: start steady-state services/autoscaling.
unset CDK_ADV_DESIRED_COUNT
./node_modules/.bin/cdk diff --all
./node_modules/.bin/cdk deploy --all --require-approval never
```

**Cloud smoke/alarm/usage-plan checks (NOT EXECUTED):** read stack outputs, ALB DNS, API Gateway URL/API key id, VPC Link id and dashboard name. Exercise only synthetic requests; verify `/health/ready` through ALB target groups, API key requirement, request model validation, usage-plan throttling/quota and `429` responses, S3 event -> SQS -> DLQ behavior, X-Ray traces/service names, dashboard widgets and alarm transitions/SNS delivery. Record actual command output/evidence; until then leave all cloud claims as NOT EXECUTED.

**Teardown/residual procedure (NOT EXECUTED):**

```bash
./node_modules/.bin/cdk destroy --all --force
```

After destroy, independently check under reference `52`: CloudFormation stacks/events, ECR repositories/images/lifecycle, S3 buckets/object versions/delete markers, DynamoDB tables/PITR/backups, SQS queues/DLQs, SNS topics/subscriptions, ECS cluster/services/tasks, ALB/NLB/target groups, API Gateway REST API/VPC Link/API key/usage plan/account role, VPC endpoints/NAT/EIP/ENIs/security groups/flow log groups, IAM roles/policies, X-Ray group/sampling rule, CloudWatch dashboard/alarms/log groups, budget object, CDK bootstrap toolkit retention decision and billing lag. `cdk destroy` alone is not proof of zero residual or zero cost.

## Turn record / chat transcript

### Learner request (preserved)

```text
Add 51A advanced lab (Recommended)
Local synth/tests only (Recommended)
```

### Work performed in this turn

- Preserved reference `51`, its 15-file documentation set and ADR-0010 untouched as the validated minimal single-stack CDK lab.
- Added a separate optional isolated advanced CDK v2 project under `05_INFRASTRUCTURE/aws-cdk-advanced/` with 20 project files:
  - pinned dependencies from the offline npm cache (`aws-cdk-lib 2.279.0`, `aws-cdk 2.1150.0`, `typescript 7.0.2`), lockfile v3, strict TypeScript, `cdk.json` with `versionReporting: false` and strong cross-stack references;
  - fail-closed config + six stacks (`Network`, `Ecr`, `Data`, `Compute`, `Edge`, `Observability`) with prefix `cdk-adv-aws-cdk-advanced`, env allowlist `aws-cdk-advanced`, VPC `10.52.0.0/16`, tags including `iac-owner=cdk` and `track=advanced-isolated`;
  - broader CDK surface: 2 gateway + 4 interface PrivateLink endpoints, flow logs, three immutable scanned lifecycle ECR repos, DynamoDB GSIs/PITR/streams/provisioned autoscaling, S3 encryption/public-block/TLS/versioning/lifecycle/CORS/event notification, SQS queues/DLQs, SNS filtered fan-out with subscription DLQs, one ECS cluster with three Fargate services + X-Ray sidecars + autoscaling + circuit breaker, public HTTP ALB + internal NLB + VPC Link + API Gateway validation/API key/usage plan/access logs/tracing, dashboard + 17 alarms + X-Ray group/sampling + USD 25 monthly COST budget;
  - 11 Node assertion/snapshot tests, deterministic six-stack 169-resource snapshot, template validator, project scanner, 7-step offline validation wrapper and doc/map validator.
- Added `02_ARCHITECTURE/adr/ADR-0011-advanced-isolated-cdk-capstone-lab.md` (accepted for local-only isolated lab; cloud deployment NOT approved) and `05_INFRASTRUCTURE/aws-cdk-advanced/README.md`.
- Added this `51A` full reference with 20 exact full-file sections and 10 numbered high-contrast Mermaid diagrams, plus updated `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` with row `51A`, status/log/turn-record/progress entries, table-width check 0 errors, while keeping canonical next numbered move at **`52`**.
- Executed locally only: `npm run validate:local` exit 0 (offline `npm ci` 27 packages, strict build, 11/11 tests, temp-dir no-AWS six-stack synth 169 resources/56 types no `AWS::CDK::Metadata`/no `cdk.out`, template validator pass, project scan 19 files clean, doc validator pass 20/20 sections + 10/10 Mermaid + disclosures + final turn record + map row 51A/pointer 52), `mmdc` 10/10 renders, and map table-width check 0 errors.
- Brutal honesty recorded: local synth/static validation only, **NOT EXECUTED** in AWS; no AWS credentials/account/CLI v2, no `cdk bootstrap/diff/deploy/destroy`, image push, live HTTP/API-key/JWT/`429` smoke, alarm delivery or residual check. Java `audit-service` uses PostgreSQL/Kafka/S3 archive and `invoice-service` uses PostgreSQL/Kafka/S3 (`INVOICE_STORAGE_BUCKET`); both need application adapters for the synthesized DynamoDB/SQS/SNS wiring. `products` maps to `catalog-service`, which supports DynamoDB. This optional lab is not ADR-0010 and never shares Terraform or reference `51` resources.
- Canonical next numbered reference remains **`52`** (`52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md`).
