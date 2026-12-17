# 51 — AWS CDK Isolated Lab Full Reference

> **Reference order:** 51 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md`
> **Service/scope:** Isolated AWS CDK v2 TypeScript teaching lab for the catalogue service per ADR-0010 (`EcomCdkLab-aws-cdk-lab`), plus honest Terraform-vs-CDK ownership comparison.
> **Slice:** One self-contained CDK stack owning its own VPC (2 AZs, `10.42.0.0/16`), security groups, ECR repository, ECS Fargate catalogue service/task role, ALB, DynamoDB catalogue table, CloudWatch log group, ERROR metric filter and one alarm. Prefix `cdk-aws-cdk-lab`, tag `iac-owner=cdk`. No shared Terraform resource. Event publication disabled through the real catalogue scheduling switch; outbox rows are still written but nothing is delivered.
> **Document status:** **LOCAL PROJECT + TESTS + SYNTHESIS + SNAPSHOT + VALIDATORS + DOC CREATED AND EXECUTED OFFLINE ON 2026-12-17.** Cloud CDK commands are documented only and **NOT EXECUTED**.
> **Applied in actual repository:** **LOCAL CDK PROJECT/SOURCE/CONFIG/SCRIPTS/DOC YES; AWS BOOTSTRAP/DIFF/DEPLOY/DESTROY/RESIDUAL/IMAGE PUSH/LIVE SMOKE NOT EXECUTED / NOT VERIFIED.**
> **Predecessor reference:** `50-TERRAFORM_CERTIFICATION_HANDSON_PATH_ASSOCIATE_OPERATIONS_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md`

## Clear classification

- **IMPLEMENTED AND EXECUTED LOCALLY IN THIS SLICE:**
  - Complete project under `05_INFRASTRUCTURE/aws-cdk/` with exact pinned dependencies (`aws-cdk-lib 2.279.0`, `aws-cdk 2.1150.0`, `typescript 7.0.2`), lockfile v3, strict TypeScript config and CDK app entrypoint.
  - Fail-closed config (`stacks/lab-config.ts`): only environment `aws-cdk-lab`; stack `EcomCdkLab-aws-cdk-lab`; prefix `cdk-aws-cdk-lab`; mandatory tags; validated image tag, HTTPS non-localhost OAuth issuer URI, expiry date and bootstrap desired-count override.
  - Single self-contained stack (`stacks/ecom-cdk-lab-stack.ts`): exactly **42** synthesized resources across 27 CloudFormation types (VPC, 4 subnets, 4 routes/route tables, 1 EIP, 1 internet gateway, 1 NAT gateway, 2 gateway endpoints, 2 security groups, 1 ECR repository, 1 log group, 1 metric filter, 1 alarm, 1 DynamoDB table with GSI1/PITR/stream, 2 IAM roles, 1 IAM policy, 1 ECS cluster, capacity providers, 1 task definition, 1 service, 1 ALB, 1 listener, 1 target group).
  - **12 Node test-runner tests** using real `aws-cdk-lib/assertions` against the synthesized CDK stack, including negative config tests, boundary/type allowlist, security-group paths, ECR lifecycle, DynamoDB schema, log/alarm, IAM wildcard guard, ECS/container env, ALB health check, outputs and deterministic snapshot.
  - Committed deterministic snapshot of the 42-resource template (`test/__snapshots__/ecom-cdk-lab.template.snapshot.json`).
  - Offline Python template validator, project secret/suppression scanner, reference doc validator and 7-step `scripts/run-local-validation.sh` wrapper. All ran locally with exit 0; temp synth output cleaned; `cdk.out/` absent.
  - This full reference with analogy, 8 numbered high-contrast Mermaid diagrams (rendered with `mmdc`), full Terraform-vs-CDK comparison, exact full-file sections, warnings, limitations and final turn record.
- **DOCUMENTED PROCEDURES — NOT EXECUTED AGAINST AWS (cloud-only, require separate explicit approval):**
  - `cdk bootstrap aws://<account>/<region>` (CDK toolkit stack version 6; template includes the CDK bootstrap version parameter/rule).
  - `cdk diff EcomCdkLab-aws-cdk-lab` and two-phase `cdk deploy` (first desired count 0 to create ECR, push image, then steady desired count 1), catalogue Docker image build/push to the lab ECR, live ALB `/health/ready` smoke, log group/metric/alarm inspection, CloudFormation stack/resource verification, `cdk destroy EcomCdkLab-aws-cdk-lab`, independent residual inventory, cost/billing review.
  - Local environment has **no AWS CLI v2, no AWS credentials/account use and no cloud resource created**. Terraform cloud actions in references `44`–`47` are also still pending; this document does not claim them.
- **NOT IN THIS SLICE (and not claimed as CDK-implemented):**
  - The wider multi-stack/resume architecture sometimes sketched for CDK — NLB, VPC Link, API Gateway, SNS, SQS, S3 buckets, X-Ray, full eight-service CDK stack, RDS/Aurora, MSK/Confluent, Keycloak/BFF, WAF/ACM/TLS ALB, KMS CMKs, access-log bucket, CloudMap, ECS Exec, autoscaling, full observability stack — is **not the ADR-0010 minimal lab artifact**. Those remain Terraform-owned shared-platform scope or future explicitly isolated extension patterns requiring new design/ADR approval. Never claim Terraform-owned shared resources as CDK-owned.
- **NOT PRODUCTION PATH / DO NOT DO:**
  - Do not treat this synthetic single-AZ-NAT, public **HTTP-only** ALB lab as production: no TLS/ACM, no WAF, no ALB access logs, no KMS CMK, no multi-AZ NAT/HA, no autoscaling, no IdP deployment, no Kafka/MSK/Confluent and no event delivery/audit/analytics proof.
  - Do not use `aws-dev`, `tf-` names, `10.20.0.0/16`, Terraform state, Terraform IAM roles, shared VPC/subnets/SGs/ECR/ALB/DB or any cross-import. Only `aws-cdk-lab` is accepted.
  - Do not hide or broaden IAM: every action is explicit; the only `Resource: "*"` is the unavoidable `ecr:GetAuthorizationToken` statement added by CDK `EcrImage.bind`, explained below. Do not add wildcard actions or weaken the validator.
  - Do not claim `catalog.events.publisher.enabled` exists in the catalogue application; it does not. The real verified switch is `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`.
  - Do not commit `node_modules/`, `dist/`, `cdk.out/`, `cdk.context.json`, credentials/tokens, or run `cdk bootstrap/deploy/diff` against cloud without explicit account/region/budget/teardown approval.
- **Removed files:** None.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 51)

**Story in plain words (the separate fenced teaching kitchen):** The main restaurant (Terraform `aws-dev` platform) owns the shared building, water main, pantry, dining room and delivery fleet. To teach AWS-native cooking without touching the main restaurant, we build a **separate fenced teaching kitchen** on its own plot (`10.42.0.0/16`, not the main `10.20.0.0/16`): its own water/electric hookup (VPC/subnets/NAT), its own pantry shelf (ECR), one stove (Fargate catalogue service), its own front door (ALB), its own order notebook (DynamoDB table), and its own smoke/error bell (log group + alarm). Every item carries a big label `cdk-aws-cdk-lab-...` and `iac-owner=cdk`; nothing is borrowed from the main restaurant. The kitchen can serve catalogue health requests and store catalogue/outbox rows, but the **delivery bike to the event marketplace is chained**: the real scheduling switch is off (`ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`), no Kafka/MSK/Confluent kitchen exists, and notes written into the outbox drawer are never delivered. The front door is intentionally a plain HTTP practice door for synthetic data only. Before unlocking the real cloud kitchen, a supervisor must approve the account, region, budget and teardown date, run `cdk diff`, deploy in two phases (empty pantry first, then stock one image), and after class turn everything off and walk the lot with a residual checklist.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Separate fenced plot | Isolated VPC `10.42.0.0/16`, prefix `cdk-aws-cdk-lab`, tag `iac-owner=cdk` | Makes ownership visible; never touches Terraform `10.20.0.0/16`, `tf-` names or state. | State conflict, accidental shared-resource destroy, ownership ambiguity. |
| Own water/electric/door | VPC, 2 AZs, public/private subnets, 1 NAT, SGs, ALB | Self-contained lab network with narrow ingress/egress. | Sharing a VPC/SG/ALB breaks ADR-0010 and destroy order. |
| Own pantry shelf | Lab ECR repository immutable/scanned/limited | Catalogue image stored in lab-owned registry, max 5 images, untagged 7-day expiry. | Shared ECR ownership conflict; unbounded image cost/residue. |
| One stove | One ECS Fargate catalogue service/task | Teaches Fargate task role, service role, ALB target registration, health check, circuit breaker. | Multi-service sprawl/cost; brittle deployments or no rollback. |
| Order notebook | Lab DynamoDB table PK/SK/GSI1, PITR, stream | Catalogue persists products/outbox in isolated table; schema matches service code. | Using shared Terraform table; unbounded backup/deletion surprises. |
| Smoke/error bell | 7-day log group + `ERROR` metric filter + one alarm | Local log/alarm teaching without SNS/S3/KMS CMK cost. | Silent failure or overbuilt notification stack in a minimal lab. |
| Chained delivery bike | Real switch `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false` | Outbox rows still written; scheduled relay does not run; no Kafka/MSK/Confluent exists; no delivery/audit/analytics claim. | Fake claim that events work because rows exist; inventing a nonexistent config property. |
| Practice front door with no lock | Public HTTP-only ALB, no TLS/ACM/WAF/access logs | Explicit synthetic lab trade-off, documented in warnings. | Mistaking lab for production ingress or exposing real data. |
| Supervisor checklist before unlock | Approval, `cdk synth`, `cdk diff`, bootstrap, two-phase deploy | Prevents surprise cost/state changes; solves ECR-first chicken/egg with desired count 0 then 1. | Failed first deploy, no reviewed diff, unbudgeted cloud resources. |
| Walk the lot after class | `cdk destroy` + independent residual check | CloudFormation delete is not proof of zero residual ECR images/PITR/EIP/logs etc. | Surprise ongoing NAT/ALB/ECR/log costs and billing lag confusion. |
| Recipe cards, not another kitchen | Terraform-vs-CDK matrix | Explains what each tool owns and when to use which; rejects equivalence claims. | Copying the whole platform into CDK or mixing IaC owners. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Read `02_ARCHITECTURE/adr/ADR-0010-terraform-and-cdk-ownership.md`, `02_ARCHITECTURE/INFRASTRUCTURE_AND_CLOUD_MAPPING.md`, `05_INFRASTRUCTURE/README.md` and this document. Confirm only `aws-cdk-lab`/`EcomCdkLab-aws-cdk-lab` is in scope. | Establishes one owner per resource and isolated lab limits. | No shared Terraform VPC/ECR/ALB/DB/IAM references in stack code or synthesized template. |
| 2 | `cd 05_INFRASTRUCTURE/aws-cdk && npm ci --offline --ignore-scripts --no-audit --no-fund`. | Installs exact locked packages without network or lifecycle scripts. | `added 27 packages`; `node_modules` exists; lockfile unchanged. |
| 3 | `npm run build`. | Compiles strict TypeScript `app/` and `stacks/` to `dist/`. | Exit 0, no TypeScript errors, `dist/app/main.js` and `dist/stacks/*.js` exist. |
| 4 | `npm test`. | Runs 12 real CDK assertion/unit/snapshot tests. | `tests 12`, `pass 12`, `fail 0`; snapshot matches. |
| 5 | Synthesize offline into a temp directory with `AWS_*` unset and `CDK_DEFAULT_ACCOUNT=`/`CDK_DEFAULT_REGION=`. | Proves no AWS credentials/account lookup and no `cdk.out/` residue. | Temp folder contains `EcomCdkLab-aws-cdk-lab.template.json`; no `Parameters`/`Rules` surprises; 42 resources. |
| 6 | `python3 scripts/validate_template.py <temp-template>`. | Independently validates ADR-0010 boundary, names, tags, SG paths, IAM scope, ECR/DynamoDB/logs/alarm/ECS/ALB and outputs. | Prints `TEMPLATE VALIDATION PASSED ... 42 resources ...`. |
| 7 | `python3 scripts/scan_project.py .` and `python3 scripts/verify_reference_51.py`. | Scans secrets/markers/suppressions and proves doc sections/diagrams/turn record/map pointer. | Both print `PASSED`; 14 scanned text files; 15/15 file sections; 8 diagrams; map points to 52. |
| 8 | `npm run validate:local` (one wrapper repeats steps 2–7 with temp synth + cleanup). | Gives one reproducible offline evidence command for reviewers. | Exit 0; final line `LOCAL VALIDATION PASSED...`; no AWS call, no residue. |
| 9 | Read `stacks/ecom-cdk-lab-stack.ts` container env and IAM sections, and inspect snapshot env/policies. | Understands real blank overrides, real event switch, health check and unavoidable auth-token wildcard resource. | Env has `' '` for endpoint/access/secret keys, `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`; task policy has 10 DynamoDB actions incl `Scan`; only auth-token uses `Resource:"*"`. |
| 10 | **Cloud-only (NOT EXECUTED):** obtain explicit approval for account/region/budget/teardown date; export `CDK_DEFAULT_ACCOUNT`, `CDK_DEFAULT_REGION`, `AWS_PROFILE`, `CDK_LAB_ENV=aws-cdk-lab`, unique `CDK_CATALOG_IMAGE_TAG`, approved `CDK_OAUTH_ISSUER_URI`, `CDK_LAB_EXPIRY`. Run `cdk synth` + `validate_template.py` + `cdk bootstrap` + `cdk diff`. | Creates approved CDK toolkit bootstrap (version 6) and reviews exact diff before any deploy. | Diff/review shows only `EcomCdkLab-aws-cdk-lab` resources with `cdk-` names/tags and no Terraform references. |
| 11 | **Cloud-only (NOT EXECUTED):** set `CDK_LAB_DESIRED_COUNT=0`, run `cdk diff`, `cdk deploy`; read `CatalogRepositoryUri`; build/push catalogue image with the chosen immutable tag; unset override, run `cdk diff`, `cdk deploy` again. | Solves ECR-first bootstrap: first deploy creates empty lab ECR; second deploy starts desired count 1 with the image present. | First stack deploy succeeds with ECS desired 0; image push succeeds; second diff shows desired 0→1; service reaches 1 healthy task. |
| 12 | **Cloud-only (NOT EXECUTED):** smoke `curl http://<AlbDnsName>/health/ready`, inspect `/health/live`, protected API behavior, log group tail, alarm state, stack resources/tags, ECR image scan/lifecycle. | Evidence for actual cloud run, separate from local synth evidence. | `/health/ready` returns `UP`; task running/healthy; log streams exist; no event delivery claimed; ECR image present with scan status. |
| 13 | **Cloud-only (NOT EXECUTED):** `cdk destroy EcomCdkLab-aws-cdk-lab --force`; then run independent residual checks for stack, ECR, DynamoDB table/PITR/streams, log groups, ECS cluster/service, ALB/TG/SG, NAT/EIP, IAM roles, CloudFormation stack/events; decide bootstrap toolkit retention; record cost/billing lag. | `cdk destroy` alone is not proof of zero residue/cost. | Residual inventory documented with owner/action/date; no claim of zero cost before billing catches up. |
| 14 | Preserve this doc's turn record and update map row 51 status only with real evidence; next reference is 52. | Prevent loss of output and false cloud claims. | `verify_reference_51.py` pass; map row 51 local validated; next pointer 52. |

### Verification and validation checklist (actually executed for reference 51)

```bash
cd 05_INFRASTRUCTURE/aws-cdk
npm run validate:local
```

**Honest status:** offline install, build, 12 CDK assertion/unit/snapshot tests, temp-dir no-AWS `cdk synth`, Python template validator, project secret scan, reference doc validator and 8/8 Mermaid renders were executed locally. **NO `cdk bootstrap`, `cdk diff`, `cdk deploy`, `cdk destroy`, image push, AWS CLI/Console inspection, live smoke or residual check against AWS occurred. No AWS credentials/account used.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 51.1 — Isolated ADR-0010 lab architecture and request/data flow
```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    L1["1. Learner local npm/cdk synth; later approved AWS deploy"]:::step
    L2["2. CDK app main.ts + lab-config.ts<br/>allowlist aws-cdk-lab, prefix cdk-aws-cdk-lab"]:::security
    L3["3. One stack EcomCdkLab-aws-cdk-lab<br/>42 resources, tag iac-owner=cdk"]:::step
    L4["4. Lab VPC 10.42.0.0/16, 2 AZs<br/>public/private subnets, 1 NAT gateway"]:::data
    L5["5. Internet-facing ALB HTTP 80<br/>public subnets, no TLS in lab"]:::security
    L6["6. ECS Fargate catalogue service<br/>private subnets, 512 CPU / 1024 MiB"]:::step
    L7["7. DynamoDB cdk-aws-cdk-lab-catalog-table<br/>PK/SK, GSI1, PITR, stream"]:::data
    L8["8. CloudWatch log group + ERROR metric filter<br/>one alarm cdk-aws-cdk-lab-catalog-errors"]:::verify
    L9["9. Outbox rows written but scheduling disabled<br/>no event delivery, no Kafka resource"]:::warn
    L1 --> L2 --> L3
    L3 --> L4
    L3 --> L5
    L3 --> L6
    L3 --> L7
    L3 --> L8
    L5 --> L6
    L6 --> L7
    L6 --> L8
    L6 --> L9
```
### Diagram 51.2 — Ownership boundary: Terraform vs isolated CDK lab

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    T1["1. Terraform shared platform<br/>tf-aws-dev, VPC 10.20.0.0/16"]:::step
    T2["2. Terraform modules for network/ECR/RDS/S3/IAM/ECS<br/>state in S3 backend"]:::security
    T3["3. Primary IaC track refs 45/46/49/50<br/>tag iac-owner=terraform"]:::verify
    C1["4. CDK isolated stack EcomCdkLab-aws-cdk-lab<br/>CloudFormation-managed state"]:::step
    C2["5. CDK-owned VPC, ECR, ECS catalogue, ALB, DynamoDB, logs<br/>prefix cdk-aws-cdk-lab, tag iac-owner=cdk"]:::data
    B1["6. Forbidden: shared VPC, subnet, SG, ECR, ALB, DB, IAM or Kafka"]:::warn
    B2["7. Cross-import only with new ADR and documented state handover"]:::security
    T1 --> T2 --> T3
    C1 --> C2
    T1 -.->|must not share| C1
    C1 --> B1
    B2 --> C1
```
### Diagram 51.3 — Offline local validation pipeline (executed, no AWS calls)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    D1["1. Read pinned package.json and package-lock.json"]:::step
    D2["2. npm ci --offline --ignore-scripts<br/>27 locked packages"]:::security
    D3["3. npm run build: tsc strict to dist/"]:::step
    D4["4. node --test: 12 assertions + snapshot"]:::verify
    D5["5. cdk synth to temp dir<br/>no AWS credentials, no cdk.out"]:::data
    D6["6. validate_template.py<br/>ADR boundary, tags, SGs, IAM, resources"]:::verify
    D7["7. scan_project.py<br/>secrets, markers, suppressions"]:::security
    D8["8. verify_reference_51.py<br/>15 exact files, 8 diagrams, map pointer 52"]:::verify
    D9["9. Local pass recorded; cloud actions remain NOT EXECUTED"]:::warn
    D1 --> D2 --> D3 --> D4 --> D5 --> D6 --> D7 --> D8 --> D9
```
### Diagram 51.4 — Security-group paths and network egress

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    N1["1. Synthetic client on internet"]:::step
    N2["2. ALB SG ingress: TCP 80 from 0.0.0.0/0 only"]:::security
    N3["3. ALB listener HTTP 80, no TLS certificate"]:::security
    N4["4. Target group IP 8080, health check /health/ready"]:::verify
    N5["5. Service SG ingress: TCP 8080 from ALB SG only"]:::security
    N6["6. Fargate catalogue container 8080<br/>private subnet, no public IP"]:::step
    N7["7. DynamoDB table via private gateway endpoint"]:::data
    N8["8. Service SG egress: TCP 443 0.0.0.0/0<br/>plus DNS TCP/UDP 53 to 10.42.0.0/16"]:::security
    N9["9. NAT gateway for ECR/STS/Logs/OAuth HTTPS egress"]:::data
    N10["10. ALB SG egress: TCP 8080 to service SG only"]:::security
    N1 --> N2 --> N3 --> N4 --> N5 --> N6
    N10 --> N5
    N6 --> N7
    N6 --> N8
    N8 -->|"DynamoDB/S3 gateway"| N7
    N8 -->|"other AWS APIs"| N9
    N1 -.->|blocked: no direct public route| N6
```
### Diagram 51.5 — Honest event boundary: outbox rows exist, delivery does not

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    E1["1. Request reaches catalogue service"]:::step
    E2["2. Catalogue writes product data and outbox row to DynamoDB"]:::data
    E3["3. Outbox row is durable state inside lab table"]:::data
    E4["4. ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false stops scheduled relay"]:::security
    E5["5. KafkaProducer bean may exist for 127.0.0.1:19092 but no broker exists"]:::warn
    E6["6. No Kafka, MSK or Confluent resource; no delivery, audit or analytics claim"]:::warn
    E1 --> E2 --> E3 --> E4 --> E5 --> E6
```
### Diagram 51.6 — IAM role and policy scope (including unavoidable auth-token resource)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    R1["1. ECS task execution role<br/>cdk-aws-cdk-lab-catalog-execution-role"]:::step
    R2["2. ECR pull on lab repo ARN + ecr:GetAuthorizationToken Resource *<br/>logs CreateLogStream/PutLogEvents on lab log group ARN"]:::security
    R3["3. ECS task role<br/>cdk-aws-cdk-lab-catalog-task-role"]:::step
    R4["4. DynamoDB 10 actions incl Scan/DescribeTable<br/>lab table ARN + lab table ARN/index/*"]:::data
    R5["5. No wildcard actions, no managed policies,<br/>no KMS/S3/RDS/Kafka/Secrets Manager permissions"]:::verify
    R6["6. Auth-token Resource * is AWS/API-required and documented exception"]:::warn
    R1 --> R2
    R3 --> R4
    R2 --> R6
    R2 --> R5
    R4 --> R5
```
### Diagram 51.7 — Cloud lifecycle (documented only; NOT EXECUTED)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. Local synth, 12 tests, snapshot and template validator passed"]:::verify
    S2["2. Explicit approval: account, region, budget, expiry, teardown owner"]:::security
    S3["3. cdk bootstrap CDKToolkit version 6 in approved account/region"]:::step
    S4["4. First deploy with CDK_LAB_DESIRED_COUNT=0 creates empty lab ECR"]:::step
    S5["5. Build and push catalogue image with unique immutable tag"]:::data
    S6["6. Unset override, cdk diff review, second deploy desired count 1"]:::step
    S7["7. Smoke /health/ready, inspect logs/alarm/resources/tags"]:::verify
    S8["8. cdk destroy EcomCdkLab-aws-cdk-lab after lab"]:::warn
    S9["9. Independent residual inventory across ECR, DynamoDB, logs, EIP/NAT, ALB, IAM"]:::warn
    S10["10. Record billing lag and cost owner; never claim zero cost prematurely"]:::warn
    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10
```
### Diagram 51.8 — Ownership decision tree for new resources

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    Q1{"1. Shared platform, aws-dev, multi-cloud or Terraform-owned?"}:::security
    Q2{"2. ADR-0010 isolated single-stack catalogue lab resource?"}:::security
    T1["3. Terraform owns it<br/>tf- prefix, iac-owner=terraform, S3 state"]:::data
    C1["4. CDK isolated lab owns it<br/>cdk- prefix, iac-owner=cdk, CloudFormation state"]:::step
    O1["5. Out of minimal lab scope: keep Terraform-owned or require new ADR<br/>do not silently add to CDK"]:::warn
    Q1 -->|Yes| T1
    Q1 -->|No| Q2
    Q2 -->|Yes| C1
    Q2 -->|No| O1
```
## ADR-0010 boundary and component-by-component comparison (Terraform vs CDK)

### Implemented vs documented blueprint (brutal scope statement)

The **implemented** CDK artifact is the ADR-0010 minimal isolated single-stack lab: one catalogue Fargate service, one lab VPC/ECR/ALB/DynamoDB table/log group/alarm, prefix `cdk-aws-cdk-lab`, tag `iac-owner=cdk`, event publication disabled with real switch, no shared Terraform resource. Everything below marked **both** means **the same capability exists in each track as separate, non-shared instances** — not that CDK imports or manages Terraform resources. Anything about NLB, VPC Link, API Gateway, SNS, SQS, S3 buckets, X-Ray, full eight-service stacks, MSK/Confluent, RDS, KMS CMK, WAF/TLS ALB or multi-stack CDK blueprints is **not implemented in reference 51** and must not be cited as implemented evidence. Terraform remains the primary IaC and only owner of shared platform resources.

### Component matrix

| Component / capability | Category | Terraform track (refs 45/46/49/50 and modules) | CDK track (ref 51 implemented) | Use case / ownership rule |
|---|---|---|---|---|
| Primary environment and state | Terraform-only (as primary platform) | `aws-dev`, prefix `tf-`, tag `iac-owner=terraform`, S3 backend encryption/versioning/locking pattern, 14 modules, Conftest/TFLint/secret gate, local provider mock tests | Separate `aws-cdk-lab` stack `EcomCdkLab-aws-cdk-lab`, CloudFormation-managed state, prefix `cdk-aws-cdk-lab`, tag `iac-owner=cdk` | One owner per resource. Never import across tracks without new ADR + documented state handover. |
| VPC, subnets, NAT, endpoints | Present in both (separate instances) | `tf-aws-dev` VPC `10.20.0.0/16`, 2 AZs `us-east-1a/1b`, public `10.20.10-11.0/24`, private `10.20.20-21.0/24`; NAT gateway opt-in default off (`single_nat_gateway=true` when enabled); interface endpoints opt-in; VPC flow logs enabled with KMS/30d | `cdk-aws-cdk-lab-vpc` `10.42.0.0/16`, 2 AZs via `Fn::GetAZs`, public `10.42.0-1.0/24`, private `10.42.2-3.0/24`; 1 NAT gateway always; DynamoDB + S3 gateway endpoints; no interface endpoints/flow logs | Terraform for shared platform/network policy; CDK for disposable self-contained network teaching lab. CIDRs/names/tags never overlap. |
| Internet edge / ALB | Present in both (different scope) | `ingress` module opt-in runtime; public/internal ALB options, TLS certificate ARN variable, HTTP redirect variable, access logs enabled by root, deletion protection false in lab | `cdk-aws-cdk-lab-alb` internet-facing ALB in public subnets, **HTTP 80 only**, no certificate/SSL policy/access logs/WAF, HTTP/2 true, drop invalid headers true, idle 60s, deletion protection false, target health `/health/ready` | Terraform for production-like TLS/ingress platform; CDK minimal ALB only for synthetic lab demonstration and health/routing teaching. |
| ECS Fargate runtime | Present in both (separate instances) | `ecs-runtime` module opt-in, 8 service names, configurable CPU/memory/desired counts/tags, autoscaling variables, target group attachment, ECS service/task roles from IAM module | One `cdk-aws-cdk-lab-catalog-service`, family `cdk-aws-cdk-lab-catalog`, 0.5 vCPU/1024 MiB, x86_64 Linux, desired 1 default (bootstrap override 0 allowed), min 0/max 100, circuit breaker rollback, no autoscaling/ECS Exec/CloudMap | Terraform for full platform runtime orchestration; CDK single-service catalogue lab to teach constructs, task roles and deployment guardrails. |
| ECR repository | Present in both (separate instances) | Per-service repos via `ecr` module, KMS CMK encryption, max image count 10 default, Terraform-owned repo ARNs for IAM | One `cdk-aws-cdk-lab-catalog`: immutable tags, scan on push, untagged expire 7d, retain max 5 images, `EmptyOnDelete=true`, DESTROY; no KMS CMK | Terraform for shared multi-service registry; CDK lab owns its own disposable repo and must never reference `tf-` repos. |
| Catalogue DynamoDB table | Present in both (separate instances) | `tf-aws-dev-catalog` module: PAY_PER_REQUEST, PK/SK, GSI1 (GSI1PK/GSI1SK, ALL), PITR true, stream enabled true, deletion protection false, KMS CMK; Terraform IAM DynamoDB policy **omits `dynamodb:Scan`** (latent gap; `CatalogOutboxRepository.findDue` uses Scan) | `cdk-aws-cdk-lab-catalog-table`: same PK/SK/GSI1 schema, PITR true, `NEW_AND_OLD_IMAGES` stream, deletion protection false, DESTROY, AWS-managed SSE (no KMS CMK); task policy includes `Scan` + `DescribeTable` beyond Terraform list | Each track owns its table. CDK table is isolated synthetic lab; Terraform table remains shared platform data, and its IAM gap should be fixed in Terraform separately, never by sharing CDK roles. |
| CloudWatch logs and alarm | Present in both (different scope) | 8 service log groups, 30d retention, KMS CMK; ref 48 observability dashboards/alerts/SLO rules; ingress ALB access logs bucket | One log group `/aws/ecs/cdk-aws-cdk-lab/catalog-service`, 7d retention, DESTROY; literal `ERROR` metric filter `Ecommerce/Logs/catalog-service-errors`; one alarm `cdk-aws-cdk-lab-catalog-errors`, Sum>=1 5m, notBreaching, no actions/SNS | Terraform/shared observability for platform; CDK minimal log/error alarm teaching only, no notification or audit/analytics claim. |
| IAM roles and policies | Present in both (separate roles) | `iam` module per-service execution/task roles, KMS/S3/RDS/Secrets Manager/DynamoDB/SQS/SNS statements; managed policies avoided | Two dedicated lab roles, no managed policies: execution role ECR pull + logs scoped; task role 10 explicit DynamoDB actions on table ARN + index pattern; **only `ecr:GetAuthorizationToken` uses `Resource:"*"`** added by CDK; no wildcard actions | Separate trust/roles per track. Terraform roles never referenced by CDK; CDK roles grant nothing outside lab repo/log/table. |
| KMS CMK + Secrets Manager + S3 buckets | Terraform-only | KMS module CMK for shared resources; Secrets Manager placeholder secrets; S3 invoice/audit/ALB-log buckets with KMS/versioning controls | None. CDK table uses AWS-managed SSE; only an S3 **gateway endpoint** exists (no S3 bucket); no Secrets Manager/container secrets; blank static-key env selects ECS task role | Shared data/secrets/object storage are platform scope owned by Terraform; adding them to CDK would expand cost/ownership and needs new ADR/isolated design. |
| RDS PostgreSQL and service databases | Terraform-only | `rds-postgres` module, PostgreSQL service databases, RDS-managed master secret, private subnets/SG; bootstrap SQL run pending approval | None; catalogue uses DynamoDB only; no database/secret/Kafka env injection | Multi-service relational platform is Terraform-owned; minimal CDK lab is catalogue-only. |
| Kafka / Confluent / MSK and event delivery | Outside CDK; shared platform/future Confluent track (not created by this lab) | Terraform/shared environment supplies Kafka bootstrap/OAuth values in runtime variables; dedicated Confluent lab is later roadmap scope; no local AWS apply done | None. No MSK cluster, no Confluent cluster, no Kafka container. `KAFKA_BOOTSTRAP_SERVERS=127.0.0.1:19092`, `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`; outbox rows still written; relay not scheduled; no event delivery/audit/analytics claim | ADR-0010 explicitly rejects a second Kafka control plane for the lab. Sharing Terraform/Confluent would break ownership; event limitation is mandatory honesty. |
| API Gateway, NLB, VPC Link, SNS, SQS, X-Ray, WAF, CloudFront, CloudMap | Terraform-only/shared or **neither** (documented extension only) | Terraform `edge`/`observability`/ingress modules and refs 47/48 cover platform edge/monitoring scope where implemented; cloud execution pending | **Not implemented in ref 51.** No such resource type exists in the 42-resource template; validator allowlist rejects them | Wider CDK multi-stack blueprint (more services, NLB/VPC Link/API GW/SNS/SQS/S3/X-Ray) is a documented non-ADR blueprint only. If ever built it must be explicitly isolated as additional approved pattern/ADR, never silently merged or claimed implemented. |
| CDK authoring, assertions/snapshot, CloudFormation state | CDK-only (tooling/artifact) | Terraform has HCL, terraform test/Conftest/TFLint, S3 state; not CloudFormation/CDK constructs | TypeScript CDK v2 app/stacks, `aws-cdk-lib/assertions` tests + deterministic template snapshot, CloudFormation stack state and outputs, `versionReporting:false`, offline validators | Use CDK when teaching AWS-native constructs/CloudFormation lifecycle and isolated lab ownership. Use Terraform for portable multi-cloud shared platform and policy-as-code gates. |
| Broader CDK multi-stack/resume architecture (8 services, NLB/VPC Link/API GW/SNS/SQS/S3/X-Ray etc.) | Neither (documented non-ADR blueprint only) | Terraform owns the shared equivalent capabilities in its own track (where implemented) | Not implemented, not synthesized, not tested; only minimal single stack exists | Do not present optional isolated extensions as delivered code. Any future extension needs explicit isolation, cost approval, tests, docs and likely new ADR per ADR-0010 cross-import rule. |

### Actual event-publication control (honest correction to ADR wording)

- ADR-0010 / `INFRASTRUCTURE_AND_CLOUD_MAPPING.md` use blueprint wording `catalog.events.publisher.enabled=false`. **Source inspection of `catalog-service` found no such Spring property and no such environment variable mapping.** Setting an invented property would be dishonest and ineffective.
- The **real** control in the catalogue code is `ecommerce.outbox.kafka.scheduling-enabled`, bound to environment variable `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED`. `KafkaOutboxSchedulingConfig` uses `matchIfMissing=true` by default, so leaving it unset keeps the scheduled outbox relay active.
- The stack sets `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false` in the task definition. With that value the outbox relay is not scheduled; catalogue writes still persist product data and outbox rows to the lab DynamoDB table, so the data model remains honest.
- `KafkaOutboxMessagingConfig` still constructs a `KafkaProducer` bean using `KAFKA_BOOTSTRAP_SERVERS`; the task env supplies dead local value `127.0.0.1:19092`. There is **no Kafka broker, MSK cluster or Confluent cluster** in the stack or reachable from the task, and the relay does not run. No event is delivered, audited or analyzed; no evidence from this lab may claim delivery.
- Template validator/test assert `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`, absent nonexistent publisher env names, no Kafka/MSK/Confluent resource type, and no `catalog.events.publisher.enabled` key.

## Implementation walkthrough — every resource, setting and guardrail

### Configuration inputs and fail-closed validation

| Input env var | Default | Validation | Effect |
|---|---|---|---|
| `CDK_LAB_ENV` | `aws-cdk-lab` | Must equal allowlisted `aws-cdk-lab`; `aws-dev` and everything else throws | Prefix `cdk-aws-cdk-lab`, stack `EcomCdkLab-aws-cdk-lab`, env tag `aws-cdk-lab`; prevents Terraform overlap. |
| `CDK_CATALOG_IMAGE_TAG` | `latest` | ECR tag regex `^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$` | Image tag in ECS container definition. ECR repo is immutable, so use a fresh tag for each rebuild. |
| `CDK_OAUTH_ISSUER_URI` | `https://issuer.invalid/realms/ecommerce` | Must be `https://` host URL and reject `localhost`/`127.0.0.1` | `OAUTH_ISSUER_URI` env. Placeholder does not block startup because JWT decoder fetches JWKS lazily; protected APIs need real approved issuer reachable via lab egress. |
| `CDK_LAB_EXPIRY` | `2026-12-31` | `YYYY-MM-DD` | `expiry` tag on taggable resources; update to approved teardown date before cloud deploy. |
| `CDK_LAB_DESIRED_COUNT` | `1` | Only `0` or `1`; `2`, `-1`, text throw | ECS service desired count. Default snapshot/tests use 1. Value `0` exists only for the documented cloud first deploy that creates empty ECR before image push; steady state must be 1. |
| `CDK_DEFAULT_ACCOUNT` + `CDK_DEFAULT_REGION` | unset/empty | Stack env set only when both non-empty; otherwise environment-agnostic | Keeps offline synth from performing account/region lookup. CDK CLI may inject a default region without account; main ignores incomplete pair so local synth remains offline. Cloud deploy requires both explicitly. |

### Resource inventory (42 synthesized resources)

| AWS CloudFormation type | Count | Purpose in this isolated lab |
|---|---:|---|
| `AWS::CloudWatch::Alarm` | 1 | One ERROR-count alarm (`cdk-aws-cdk-lab-catalog-errors`), 5-minute Sum >= 1, one period, missing=notBreaching, no notification actions. |
| `AWS::DynamoDB::Table` | 1 | `cdk-aws-cdk-lab-catalog-table`: PAY_PER_REQUEST, PK/SK, GSI1 (GSI1PK/GSI1SK, ALL), AWS-managed SSE, PITR on, NEW_AND_OLD_IMAGES stream, deletion protection off, Delete policy. |
| `AWS::EC2::EIP` | 1 | One public IPv4 for the single NAT gateway; destroy removes it, residual check must verify release. |
| `AWS::EC2::InternetGateway` | 1 | One internet gateway for the lab VPC public subnets. |
| `AWS::EC2::NatGateway` | 1 | One cost-guarded NAT gateway in a public subnet for private-task HTTPS egress (ECR, STS, CloudWatch Logs, optional external OAuth issuer JWKS). |
| `AWS::EC2::Route` | 4 | Two public default routes to the internet gateway and two private default routes to the single NAT gateway. |
| `AWS::EC2::RouteTable` | 4 | Two public and two private route tables; DynamoDB/S3 gateway endpoints attach to the two private tables. |
| `AWS::EC2::SecurityGroup` | 2 | Two groups: ALB SG (public HTTP 80 ingress) and catalogue service SG (ingress only from ALB SG). |
| `AWS::EC2::SecurityGroupEgress` | 1 | Standalone ALB SG egress rule: TCP 8080 to the service SG only. |
| `AWS::EC2::SecurityGroupIngress` | 1 | Standalone service SG ingress rule: TCP 8080 from the ALB SG only. |
| `AWS::EC2::Subnet` | 4 | Four subnets across two AZs: public `10.42.0.0/24`, `10.42.1.0/24` and private `10.42.2.0/24`, `10.42.3.0/24`; no public IP auto-assignment. |
| `AWS::EC2::SubnetRouteTableAssociation` | 4 | Four associations binding each public/private subnet to its route table. |
| `AWS::EC2::VPC` | 1 | `cdk-aws-cdk-lab-vpc`, CIDR `10.42.0.0/16`, DNS hostnames/support enabled, default tenancy. |
| `AWS::EC2::VPCEndpoint` | 2 | Two Gateway endpoints (DynamoDB and S3) attached to both private route tables; no interface endpoints. |
| `AWS::EC2::VPCGatewayAttachment` | 1 | Attaches the internet gateway to the lab VPC. |
| `AWS::ECR::Repository` | 1 | `cdk-aws-cdk-lab-catalog`: scan on push, immutable tags, untagged expire 7 days, max 5 images, EmptyOnDelete, Delete policy. |
| `AWS::ECS::Cluster` | 1 | `cdk-aws-cdk-lab-cluster`, container insights enabled, Fargate capacity providers enabled. |
| `AWS::ECS::ClusterCapacityProviderAssociations` | 1 | Associates FARGATE and FARGATE_SPOT capacity providers with the lab cluster. |
| `AWS::ECS::Service` | 1 | `cdk-aws-cdk-lab-catalog-service`: Fargate, default desired 1 (bootstrap override 0 allowed), private subnets, no public IP, no ECS Exec, circuit breaker with rollback, 0/100 deployment. |
| `AWS::ECS::TaskDefinition` | 1 | `cdk-aws-cdk-lab-catalog`: 512 CPU, 1024 MiB, awsvpc, x86_64 Linux, execution/task roles, one catalogue container on 8080 with non-blocking awslogs and scoped env. |
| `AWS::ElasticLoadBalancingV2::Listener` | 1 | HTTP 80 listener forwarding only to the catalogue target group; no TLS certificate or SSL policy. |
| `AWS::ElasticLoadBalancingV2::LoadBalancer` | 1 | `cdk-aws-cdk-lab-alb`: internet-facing application LB in both public subnets, HTTP/2 on, drop invalid headers on, idle 60s, deletion protection off. |
| `AWS::ElasticLoadBalancingV2::TargetGroup` | 1 | `cdk-aws-cdk-lab-catalog-tg`: target type ip, HTTP 8080, health check `/health/ready` 15s/5s, healthy 2, unhealthy 3, deregistration 30s. |
| `AWS::IAM::Policy` | 1 | CDK-generated default policy attached to the execution role: ECR pull scoped to lab repo, `ecr:GetAuthorizationToken` on `*`, logs scoped to lab log group. |
| `AWS::IAM::Role` | 2 | Two ECS task roles: `cdk-aws-cdk-lab-catalog-execution-role` and `cdk-aws-cdk-lab-catalog-task-role`; no managed policies. |
| `AWS::Logs::LogGroup` | 1 | `/aws/ecs/cdk-aws-cdk-lab/catalog-service`: 7-day retention, Delete policy. |
| `AWS::Logs::MetricFilter` | 1 | Literal `ERROR` filter on the lab log group emitting `Ecommerce/Logs` / `catalog-service-errors` count. |
| **Total** | **42** | **Single stack `EcomCdkLab-aws-cdk-lab`; no nested stack, no cross-stack import.** |

### Naming, tags and outputs

- **Stack:** `EcomCdkLab-aws-cdk-lab` (single stack, no nested stacks).
- **Prefix:** `cdk-aws-cdk-lab` on named resources: VPC `cdk-aws-cdk-lab-vpc` (Name tag), subnets/route tables (CDK-generated names + tags), SGs `cdk-aws-cdk-lab-alb-sg`/`cdk-aws-cdk-lab-catalog-sg`, ECR `cdk-aws-cdk-lab-catalog`, log group `/aws/ecs/cdk-aws-cdk-lab/catalog-service`, table `cdk-aws-cdk-lab-catalog-table`, roles `cdk-aws-cdk-lab-catalog-execution-role`/`cdk-aws-cdk-lab-catalog-task-role`, cluster `cdk-aws-cdk-lab-cluster`, task family `cdk-aws-cdk-lab-catalog`, service `cdk-aws-cdk-lab-catalog-service`, ALB `cdk-aws-cdk-lab-alb`, target group `cdk-aws-cdk-lab-catalog-tg`, alarm `cdk-aws-cdk-lab-catalog-errors`.
- **Tags on every taggable resource:** `env=aws-cdk-lab`, `owner=course-platform`, `purpose=ecommerce-platform-aws-cdk-lab`, `expiry` (default `2026-12-31`), `iac-owner=cdk`, `data-class=synthetic`, `cost-center=ecom-course`. Untaggable child resources (routes, SG rules, associations, attachment, policy, metric filter, capacity associations) inherit ownership through parent stack/resource names; tests cover all taggable types.
- **Outputs (non-secret identifiers only):**

| Output | Value / purpose |
|---|---|
| `LabPrefix` | `cdk-aws-cdk-lab` ownership prefix |
| `AlbDnsName` | Lab ALB public DNS for HTTP-only smoke (synthetic lab) |
| `CatalogRepositoryUri` | Lab ECR repository URI for image build/push |
| `CatalogTableName` | Lab DynamoDB catalogue table name |
| `CatalogLogGroupName` | `/aws/ecs/cdk-aws-cdk-lab/catalog-service` |
| `CatalogErrorAlarmName` | `cdk-aws-cdk-lab-catalog-errors` |

### Network, security groups and egress paths

- **VPC:** `10.42.0.0/16`, DNS hostnames/support enabled, default tenancy, two AZs selected via `Fn::GetAZs` indices 0 and 1. Two public subnets (`10.42.0.0/24`, `10.42.1.0/24`) and two private-with-egress subnets (`10.42.2.0/24`, `10.42.3.0/24`); `MapPublicIpOnLaunch=false` for all. One internet gateway, one NAT gateway + EIP in a public subnet, four routes (public→IGW, private→NAT) and four route tables.
- **Gateway endpoints:** DynamoDB and S3 Gateway endpoints attached to both private route tables; no interface endpoints. NAT still exists for ECR/STS/CloudWatch Logs and optional external OAuth JWKS HTTPS.
- **ALB SG (`cdk-aws-cdk-lab-alb-sg`):** default egress denied (`allowAllOutbound:false`); inline ingress only TCP 80 from `0.0.0.0/0`; standalone egress only TCP 8080 to service SG. No IPv6, no all-protocol rules.
- **Catalogue SG (`cdk-aws-cdk-lab-catalog-sg`):** default egress denied; ingress only TCP 8080 from ALB SG (standalone rule); egress TCP 443 to `0.0.0.0/0` for AWS APIs, DNS UDP 53 and TCP 53 to `10.42.0.0/16` only. No wildcard `-1` protocol rule.
- **ALB:** internet-facing application LB in both public subnets, HTTP/2 enabled, drop invalid headers enabled, idle timeout 60s, deletion protection false; listener HTTP 80 forwarding only to `cdk-aws-cdk-lab-catalog-tg`, no TLS cert/SSL policy. Target group target type `ip`, HTTP 8080, `/health/ready` health check interval 15s/timeout 5s/healthy 2/unhealthy 3, deregistration delay 30s.
- **Honest ingress limitation:** public HTTP/80 without TLS is a synthetic-lab teaching choice so no ACM certificate/Route 53/DNS validation is required. Never send real credentials/data; production needs HTTPS/ACM (or external TLS terminator), WAF/rate limiting, access logs and stronger DNS/domain ownership.

### Catalogue container, health and DynamoDB settings

- **Task:** Fargate, 512 CPU units (0.5 vCPU), 1024 MiB, `awsvpc`, x86_64 Linux, one essential container `catalog-service`, image from lab ECR with `CDK_CATALOG_IMAGE_TAG`, user `10001`, port 8080/tcp, stop timeout 30s.
- **Logging:** AWS Logs driver, stream prefix `catalog`, non-blocking mode, 25 MiB buffer, lab log group. CDK automatically grants the execution role `logs:CreateLogStream`/`logs:PutLogEvents` scoped to the log group ARN.
- **Service:** `cdk-aws-cdk-lab-catalog-service`, desired default 1, private subnets across both AZs, `assignPublicIp=DISABLED`, service SG only, health check grace 60s, min healthy 0/max 100 (brief stop-then-start accepted in single-task lab), ECS deployment circuit breaker enabled with rollback, ECS Exec disabled, ECS-managed tags enabled, tags propagated from service. No autoscaling/service discovery.
- **Container environment:**

| Env var | Synthesized value | Why |
|---|---|---|
| `CATALOG_DYNAMODB_ENDPOINT` | single space `' '` | `application.yml` defaults target local DynamoDB; `CatalogDynamoDbConfig.hasText` treats blank (`isBlank`) as absent, selecting AWS regional endpoint. One space is deliberate because empty string can be dropped/unclear in ECS env handling. |
| `CATALOG_DYNAMODB_REGION` | `{Ref: AWS::Region}` | Stack region resolved at deployment; matches lab table region. |
| `CATALOG_DYNAMODB_ACCESS_KEY` | single space `' '` | Blank override selects default AWS credential chain (ECS task role), no static keys in template. |
| `CATALOG_DYNAMODB_SECRET_KEY` | single space `' '` | Blank override selects default AWS credential chain, no secret in template/logs. |
| `CATALOG_TABLE_NAME` | `{Ref: CatalogTable...}` | Binds service to the lab table, not Terraform table. |
| `CATALOG_AUTO_CREATE_TABLE` | `false` | Table is owned by CDK stack; service must not create/alter schema implicitly. |
| `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED` | `false` | Real catalogue switch disables scheduled outbox relay; outbox rows still written; no event delivery claim. |
| `KAFKA_BOOTSTRAP_SERVERS` | `127.0.0.1:19092` | Satisfies bean construction in `KafkaOutboxMessagingConfig`; dead local target, no broker exists. |
| `OAUTH_ISSUER_URI` | default `https://issuer.invalid/realms/ecommerce` or approved override | Lazy JWKS fetch does not block app startup/health; protected JWT APIs need reachable issuer in cloud. |
| `OAUTH_AUDIENCE` | `catalog-service` | Matches catalogue resource-server audience. |

- **Health check truth:** target group checks `/health/ready`. Catalogue `PlatformHealthController` returns literal `UP` for readiness once the application process responds (security config permits health endpoints without auth). It is **not** a deep DynamoDB/Kafka dependency check; ALB healthy means app process started and responds, not that event delivery or every external dependency works.
- **DynamoDB table:** `cdk-aws-cdk-lab-catalog-table`, PAY_PER_REQUEST, string attributes PK/SK + GSI1PK/GSI1SK, GSI1 projection ALL, PITR enabled, `NEW_AND_OLD_IMAGES` stream, AWS-managed encryption at rest (SSE enabled, no CMK), deletion protection false, deletion/replacement `Delete` for teardown. Stream enforcement matches Terraform table but CDK stack does not consume the stream.
- **ECR:** `cdk-aws-cdk-lab-catalog`, scan on push, immutable tags, untagged expire after 7 days, retain at most 5 images (priority order), `EmptyOnDelete=true`, Delete policy. No KMS CMK; AWS-managed ECR encryption. ECR removal/backups residue still checked independently after destroy.

### IAM roles and the unavoidable ECR authorization-token wildcard

| Role | Trust | Effective permissions (all statements `Allow`, no managed policies) | Boundary notes |
|---|---|---|---|
| `cdk-aws-cdk-lab-catalog-execution-role` | `ecs-tasks.amazonaws.com` via `sts:AssumeRole`, no conditions | `ecr:BatchCheckLayerAvailability`, `ecr:GetDownloadUrlForLayer`, `ecr:BatchGetImage` on lab repository ARN; `ecr:GetAuthorizationToken` on `*`; `logs:CreateLogStream`, `logs:PutLogEvents` on lab log group ARN | CDK `EcrImage.bind` adds the ECR statements automatically; `AwsLogDriver` adds log stream/put statements. No ECR create/delete/push, no KMS, no Secrets Manager, no S3/RDS. |
| `cdk-aws-cdk-lab-catalog-task-role` | `ecs-tasks.amazonaws.com` via `sts:AssumeRole`, no conditions | Inline `CatalogDynamoDbAccess`: `dynamodb:GetItem`, `PutItem`, `UpdateItem`, `DeleteItem`, `Query`, `Scan`, `ConditionCheckItem`, `TransactWriteItems`, `TransactGetItems`, `DescribeTable` on lab table ARN and `lab-table-arn/index/*` | Includes `Scan` used by `CatalogOutboxRepository.findDue` and `DescribeTable` used by `CatalogTableInitializer`; Terraform IAM policy currently omits `Scan` (latent gap to fix there). No wildcard action; no access to other tables. |

**Brutal honesty on “no wildcard IAM”:** every action string is explicit — there is no `dynamodb:*`, `ecr:*`, `logs:*` or action `"*"`, and no `NotAction`. However, AWS requires `ecr:GetAuthorizationToken` to use `Resource: "*"` because it is an account/registry-level token operation; CDK's `EcrImage.bind` generates that statement automatically. The template and tests allow **only** that single action on `"*"` and reject every other wildcard action or resource. If a zero-`Resource:"*"` constraint is ever mandatory, it needs a deliberate ADR/exception and custom L1 override/construct replacement—not hidden or falsely claimed absent. Validator and tests enforce this boundary.

### Logs, metric filter and alarm

- Log group `/aws/ecs/cdk-aws-cdk-lab/catalog-service`, retention **7 days**, delete policy; no KMS CMK.
- Metric filter literal `ERROR` on the log group emitting count metric `catalog-service-errors` in namespace `Ecommerce/Logs` (default 0, unit Count).
- Alarm `cdk-aws-cdk-lab-catalog-errors`: namespace `Ecommerce/Logs`, metric `catalog-service-errors`, statistic Sum, period 300s, evaluation periods 1, threshold >= 1, missing data `notBreaching`; **no `AlarmActions`, `OKActions` or `InsufficientDataActions`** (no SNS/SQS/email). Inspect manually in CloudWatch when approved.

### Teardown and residual-risk map

| Resource | Stack deletion behavior | Residual risk to check independently |
|---|---|---|
| ECS service/task, ALB, listener, target group, SGs, EIP, NAT gateway, IGW, subnets, VPC | CloudFormation delete removes stack resources; `EmptyOnDelete` for ECR | Confirm ECS tasks/ENIs gone, ALB deleted, EIP released, NAT gone, SGs/route tables/subnets/VPC gone; check CloudFormation stack DELETE_COMPLETE. |
| ECR repository `cdk-aws-cdk-lab-catalog` | `DeletionPolicy: Delete`, `UpdateReplacePolicy: Delete`, `EmptyOnDelete: true` | Confirm repo and images gone; check lifecycle only mattered during life; ECR scan findings gone with repo. |
| DynamoDB table | `DeletionPolicy: Delete`, `Delete`, deletion protection off | Confirm table gone; check PITR/backup/stream artifacts if any, no shared table touched; verify only lab table. |
| Log group / metric filter / alarm | Delete policies on log group; metric filter/alarm deleted with stack | Confirm log group not retained, no alarm, no unexpected streams; alarm history is transient. |
| IAM execution/task roles and policy | Deleted with stack (no retained policy) | Confirm roles/policies gone; no Terraform role modified. |
| CDK bootstrap `CDKToolkit` stack | Separate from lab stack; not deleted by `cdk destroy EcomCdkLab-aws-cdk-lab` | Decide whether approved account/region keeps toolkit for future labs or removes it after verifying no other CDK stacks depend on it; record decision/cost. |
| CloudWatch custom metric | Metric data may persist briefly after filter deletion | Confirm no unexpected billing/alarm residue; billing can lag. |

### File tree (reference 51 status-marked)

```text
05_INFRASTRUCTURE/aws-cdk/
├── .gitignore                                                       NEW (ref 51)
├── README.md                                                        UPDATED (ref 51)
├── app/
│   └── main.ts                                                      NEW (ref 51)
├── cdk.json                                                         NEW (ref 51)
├── package.json                                                     NEW (ref 51)
├── package-lock.json                                                NEW (ref 51)
├── scripts/
│   ├── run-local-validation.sh                                      NEW (ref 51)
│   ├── scan_project.py                                              NEW (ref 51)
│   ├── validate_template.py                                         NEW (ref 51)
│   └── verify_reference_51.py                                       NEW (ref 51)
├── stacks/
│   ├── ecom-cdk-lab-stack.ts                                        NEW (ref 51)
│   └── lab-config.ts                                                NEW (ref 51)
├── test/
│   ├── __snapshots__/
│   │   └── ecom-cdk-lab.template.snapshot.json                      GENERATED (ref 51, committed)
│   └── ecom-cdk-lab.test.js                                         NEW (ref 51)
└── tsconfig.json                                                    NEW (ref 51)
04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md   NEW (ref 51, this document)
04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md      UPDATED (ref 51)
```

Generated/ignored and not committed: `05_INFRASTRUCTURE/aws-cdk/node_modules/`, `dist/`, `cdk.out/`, `cdk.context.json`, `*.tsbuildinfo`, `.DS_Store`. The local synth command writes to a temporary directory and removes it with a shell trap, so `cdk.out/` is never created in the repository.

### Complete file-purpose table (reference 51 changed/new files)

| Full relative path from workspace root | Mark | Lines | Purpose |
|---|---|---:|---|
| `05_INFRASTRUCTURE/aws-cdk/.gitignore` | NEW (ref 51) | 6 | Ignores local CDK install, build, synth output, context cache and OS files; ensures no generated dependency/artifact is committed. |
| `05_INFRASTRUCTURE/aws-cdk/package.json` | NEW (ref 51) | 20 | Exact dependency pins (`aws-cdk-lib 2.279.0`, `aws-cdk 2.1150.0`, `typescript 7.0.2`) and local npm scripts for build, synth, test, snapshot update and full validation. |
| `05_INFRASTRUCTURE/aws-cdk/package-lock.json` | NEW (ref 51) | 685 | Lockfile v3 generated from pinned package.json; records resolved tarballs/integrity for offline reproducible `npm ci` (27 packages). |
| `05_INFRASTRUCTURE/aws-cdk/tsconfig.json` | NEW (ref 51) | 13 | Strict TypeScript compilation (`ES2022`, `commonjs`, `strict`, `outDir dist`) for `app/` and `stacks/`. |
| `05_INFRASTRUCTURE/aws-cdk/cdk.json` | NEW (ref 51) | 4 | CDK app entrypoint `node dist/app/main.js`; disables version-reporting analytics metadata so the synthesized template stays the 42-resource lab without CDKMetadata/Conditions. |
| `05_INFRASTRUCTURE/aws-cdk/README.md` | UPDATED (ref 51) | 111 | Track entrypoint: scope/layout, offline validation quick start, cloud-only bootstrap/two-phase deploy/push/teardown residual commands and limitations. |
| `05_INFRASTRUCTURE/aws-cdk/app/main.ts` | NEW (ref 51) | 18 | Creates the CDK app and only `EcomCdkLab-aws-cdk-lab`; environment-agnostic offline synth when account/region are incomplete; explicit env only when both non-empty. |
| `05_INFRASTRUCTURE/aws-cdk/stacks/lab-config.ts` | NEW (ref 51) | 73 | Fail-closed config: allowlisted env `aws-cdk-lab`, prefix/stack naming, image tag/issuer/expiry/desired-count validation, and mandatory seven-tag map including `iac-owner=cdk`. |
| `05_INFRASTRUCTURE/aws-cdk/stacks/ecom-cdk-lab-stack.ts` | NEW (ref 51) | 347 | Complete ADR-0010 single stack: own VPC/SGs/gateway endpoints, ECR, log group/metric filter/alarm, DynamoDB table/GSI, ECS cluster/roles/task/service, ALB/listener/target group, outputs. |
| `05_INFRASTRUCTURE/aws-cdk/test/ecom-cdk-lab.test.js` | NEW (ref 51) | 602 | 12 Node test-runner tests using `aws-cdk-lib/assertions`: negative config tests, resource inventory/boundary, network/SG, ECR, DynamoDB, logs/alarm, IAM wildcard guard, ECS/ALB/env, outputs and deterministic snapshot. |
| `05_INFRASTRUCTURE/aws-cdk/test/__snapshots__/ecom-cdk-lab.template.snapshot.json` | GENERATED (ref 51) | 2047 | Committed deterministic snapshot of the 42-resource stack template (no CDKMetadata/Conditions); generated via `UPDATE_SNAPSHOT=1 npm test`, compared byte-for-byte by tests and accepted by template validator. |
| `05_INFRASTRUCTURE/aws-cdk/scripts/validate_template.py` | NEW (ref 51) | 1017 | Static synthesized-template guardrail: top-level inventory/counts, no Terraform/shared/external resources, tags/names, VPC/subnets/routes/endpoints, exact SG rules, ECR/DynamoDB/logs/alarm, IAM scope/wildcard exception, ECS/ALB config, outputs and reference integrity; supports documented override env values. |
| `05_INFRASTRUCTURE/aws-cdk/scripts/scan_project.py` | NEW (ref 51) | 79 | Local secret/marker/suppression scan over project text files excluding dependencies, build output, `cdk.context.json` cache and itself. |
| `05_INFRASTRUCTURE/aws-cdk/scripts/run-local-validation.sh` | NEW (ref 51) | 41 | Offline 7-step validator wrapper: offline `npm ci`, build, 12 tests/snapshot, temp-dir no-AWS `cdk synth`, template validator, project scan, reference doc validator; trap removes temp output. |
| `05_INFRASTRUCTURE/aws-cdk/scripts/verify_reference_51.py` | NEW (ref 51) | 188 | Offline doc/artifact validator: 15 exact full-file sections, 8 numbered Mermaid diagrams with high-contrast init/classDef and numbered nodes, required honest disclosures, final turn record, snapshot count, no `cdk.out` residue and map pointer to 52. |
| `04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md` | NEW (ref 51) | self | This complete reference: analogy, ADR boundary, Terraform-vs-CDK matrix, exact files, commands, evidence, limitations, diagrams, turn record. Not self-embedded. |
| `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | UPDATED (ref 51) | source of truth | Row 51 status, current status/next pointer 52, progress counts, update log and turn record. Not embedded because it is the map itself. |

### Dependency deltas and lockfile generation

- Runtime dependency: `aws-cdk-lib 2.279.0` (exact pin; brings CDK construct libraries/cloud assembly transitively via lockfile).
- Dev dependencies: `aws-cdk 2.1150.0` (local CLI, no global install), `typescript 7.0.2` (strict compiler). No `@types/node` added: tests and scripts are plain Node/JS, and TypeScript files declare the minimal `process.env` shape themselves.
- Lockfile: `package-lock.json` lockfileVersion 3, exact resolved tarballs/integrity for 27 installed packages; verified by offline `npm ci --offline --ignore-scripts --no-audit --no-fund`.
- No Java/Gradle/application source changes, no Terraform provider/module changes, no AWS SDK addition to the CDK project, no AWS CLI dependency.
- Lockfile generation commands (exact, offline-safe in this workspace cache):

```bash
cd 05_INFRASTRUCTURE/aws-cdk
npm install --package-lock-only --offline --ignore-scripts --no-audit --no-fund
npm ci --offline --ignore-scripts --no-audit --no-fund
```

- Snapshot generation command (only when intentionally changing the stack/template after review):

```bash
cd 05_INFRASTRUCTURE/aws-cdk
UPDATE_SNAPSHOT=1 npm test
```

### Applied changes and exact locations

- **NEW** `05_INFRASTRUCTURE/aws-cdk/`: complete isolated CDK lab project (15 tracked files in the full-file sections below) including TypeScript app/stacks, pinned package files, tests/snapshot, scripts, README and `.gitignore`.
- **UPDATED** `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md`: row 51 status, current status/next pointer 52, progress counts, Update Reference Log entry and turn record.
- **NEW** `04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md`: this document (not self-embedded; checked by `verify_reference_51.py`).
- **UNCHANGED:** Terraform modules/environments, application Java/Gradle/Dockerfiles, existing numbered references `01`–`50`, ADR-0010 text, infrastructure mapping. No cloud resource changed.

## Complete file contents (copy-paste full current files for reference 51)

Every tracked lab file below is embedded verbatim inside a four-backtick fence so inner markdown/bash fences remain intact. `scripts/verify_reference_51.py` re-reads these sections and verifies exact byte-for-line equality with the workspace files (trailing newline normalized by fence).

### File 01 — `05_INFRASTRUCTURE/aws-cdk/.gitignore`

NEW (ref 51). Ignores local CDK install, build, synth output, context cache and OS files; ensures no generated dependency/artifact is committed.

````text
node_modules/
dist/
cdk.out/
cdk.context.json
*.tsbuildinfo
.DS_Store
````

### File 02 — `05_INFRASTRUCTURE/aws-cdk/package.json`

NEW (ref 51). Exact dependency pins (`aws-cdk-lib 2.279.0`, `aws-cdk 2.1150.0`, `typescript 7.0.2`) and local npm scripts for build, synth, test, snapshot update and full validation.

````json
{
  "name": "enterprise-ecommerce-cdk-lab",
  "private": true,
  "version": "1.0.0",
  "description": "Isolated AWS CDK v2 catalogue teaching lab for reference 51 (ADR-0010 ownership boundary)",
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

### File 03 — `05_INFRASTRUCTURE/aws-cdk/package-lock.json`

NEW (ref 51). Lockfile v3 generated from pinned package.json; records resolved tarballs/integrity for offline reproducible `npm ci` (27 packages).

````json
{
  "name": "enterprise-ecommerce-cdk-lab",
  "version": "1.0.0",
  "lockfileVersion": 3,
  "requires": true,
  "packages": {
    "": {
      "name": "enterprise-ecommerce-cdk-lab",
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

### File 04 — `05_INFRASTRUCTURE/aws-cdk/tsconfig.json`

NEW (ref 51). Strict TypeScript compilation (`ES2022`, `commonjs`, `strict`, `outDir dist`) for `app/` and `stacks/`.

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

### File 05 — `05_INFRASTRUCTURE/aws-cdk/cdk.json`

NEW (ref 51). CDK app entrypoint `node dist/app/main.js`; disables version-reporting analytics metadata so the synthesized template stays the 42-resource lab without CDKMetadata/Conditions.

````json
{
  "app": "node dist/app/main.js",
  "versionReporting": false
}
````

### File 06 — `05_INFRASTRUCTURE/aws-cdk/README.md`

UPDATED (ref 51). Track entrypoint: scope/layout, offline validation quick start, cloud-only bootstrap/two-phase deploy/push/teardown residual commands and limitations.

````markdown
# AWS CDK v2 track

CDK is a separate AWS-native track. The only implemented CDK artifact is the
ADR-0010 isolated single-stack teaching lab `EcomCdkLab-aws-cdk-lab`. It owns
its own VPC (two AZs, CIDR `10.42.0.0/16`), ECR repository, ECS Fargate
catalogue service/task role, internet-facing HTTP ALB, DynamoDB table,
CloudWatch log group/metric filter/alarm and nothing from the Terraform stack.

Reference:
[`04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md`](../../04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md)
and [`ADR-0010`](../../02_ARCHITECTURE/adr/ADR-0010-terraform-and-cdk-ownership.md).

## Layout

- `app/main.ts`: CDK app entrypoint; environment-agnostic unless both
  `CDK_DEFAULT_ACCOUNT` and `CDK_DEFAULT_REGION` are explicitly set.
- `stacks/lab-config.ts`: allowlisted environment `aws-cdk-lab`, ownership
  prefix `cdk-aws-cdk-lab`, required tags and fail-closed input validation.
- `stacks/ecom-cdk-lab-stack.ts`: the complete single-stack lab.
- `test/ecom-cdk-lab.test.js`: 12 Node test-runner tests using
  `aws-cdk-lib/assertions`, including negative config and security tests.
- `test/__snapshots__/ecom-cdk-lab.template.snapshot.json`: deterministic
  synthesized template snapshot generated from the stack.
- `scripts/run-local-validation.sh`: offline install, build, tests, temporary
  synth, template guardrails and project scan. It never contacts AWS.
- `scripts/validate_template.py`: ADR-0010 boundary/naming/tag/network/IAM/
  ECR/DynamoDB/ECS/ALB validator for the synthesized template.
- `scripts/scan_project.py`: local secret, marker and suppression scan.
- `scripts/verify_reference_51.py`: offline check that reference 51 embeds every
  tracked lab file exactly, keeps 8 numbered Mermaid diagrams, discloses the
  lab limits and points the service map at reference 52.

## Local-only quick start

Prerequisites: Node.js 24.x, npm, Python 3. Dependencies are pinned in
`package.json` / `package-lock.json`: `aws-cdk-lib 2.279.0`,
`aws-cdk 2.1150.0`, `typescript 7.0.2`.

```bash
cd 05_INFRASTRUCTURE/aws-cdk
npm ci --offline --ignore-scripts --no-audit --no-fund
npm run validate:local
```

Individual local commands:

```bash
npm run build
npm test
./node_modules/.bin/cdk synth --no-notices --output /tmp/ecom-cdk-lab-synth
python3 scripts/validate_template.py /tmp/ecom-cdk-lab-synth/EcomCdkLab-aws-cdk-lab.template.json
python3 scripts/scan_project.py .
```

Do not commit `node_modules/`, `dist/`, `cdk.out/` or `cdk.context.json`.

## Cloud-only procedure (requires separate explicit approval)

Nothing in this section has been run. Never deploy without an approved AWS
account, region, synthetic data-only budget and teardown date.

```bash
export CDK_DEFAULT_ACCOUNT=<approved-account-id>
export CDK_DEFAULT_REGION=<approved-region>
export AWS_PROFILE=<approved-profile>
export CDK_LAB_ENV=aws-cdk-lab
export CDK_CATALOG_IMAGE_TAG=latest
export CDK_OAUTH_ISSUER_URI=https://<approved-issuer>/realms/ecommerce
export CDK_LAB_EXPIRY=YYYY-MM-DD

./node_modules/.bin/cdk synth --no-notices
./node_modules/.bin/cdk bootstrap aws://$CDK_DEFAULT_ACCOUNT/$CDK_DEFAULT_REGION

# First deploy: desired count 0 exists only to create the empty lab ECR
# repository; ECS Fargate cannot start before a catalogue image is pushed.
export CDK_LAB_DESIRED_COUNT=0
./node_modules/.bin/cdk diff EcomCdkLab-aws-cdk-lab
./node_modules/.bin/cdk deploy EcomCdkLab-aws-cdk-lab --require-approval never

# Build and push the catalogue image to the CatalogRepositoryUri output.
# The ECR repository is immutable: use a fresh CDK_CATALOG_IMAGE_TAG per rebuild.

# Second deploy: unset the bootstrap override to restore steady state count 1.
unset CDK_LAB_DESIRED_COUNT
./node_modules/.bin/cdk diff EcomCdkLab-aws-cdk-lab
./node_modules/.bin/cdk deploy EcomCdkLab-aws-cdk-lab --require-approval never
```

After the second deployment, verify the ALB DNS output and the lab log
group/alarm. The minimal stack deploys no identity provider, Kafka,
Confluent, SNS, SQS, S3 bucket, RDS database, KMS CMK, access-log bucket or
shared Terraform resource. Event publication is disabled through the real
catalogue property `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`; outbox
rows are still written but no events are delivered.

Teardown and independent residual check remain required:

```bash
./node_modules/.bin/cdk destroy EcomCdkLab-aws-cdk-lab --force
aws cloudformation describe-stacks --stack-name EcomCdkLab-aws-cdk-lab
aws ecr describe-repositories --repository-names cdk-aws-cdk-lab-catalog
aws dynamodb describe-table --table-name cdk-aws-cdk-lab-catalog-table
aws logs describe-log-groups --log-group-name-prefix /aws/ecs/cdk-aws-cdk-lab
aws ecs describe-clusters --clusters cdk-aws-cdk-lab-cluster
```

`cdk destroy` is not proof of zero residual resources: verify ECR images,
DynamoDB PITR/backups and streams, log groups, EIPs/NAT gateway, security
groups, IAM roles and the ALB/target group independently. `cdk diff` precedes
deployment; verify account, region and stack name before every destructive
operation.
````

### File 07 — `05_INFRASTRUCTURE/aws-cdk/app/main.ts`

NEW (ref 51). Creates the CDK app and only `EcomCdkLab-aws-cdk-lab`; environment-agnostic offline synth when account/region are incomplete; explicit env only when both non-empty.

````typescript
import * as cdk from 'aws-cdk-lib';
import { EcomCdkLabStack } from '../stacks/ecom-cdk-lab-stack';
import { loadLabConfig } from '../stacks/lab-config';

declare const process: { env: Record<string, string | undefined> };

const app = new cdk.App();
const labConfig = loadLabConfig();

const account = (process.env.CDK_DEFAULT_ACCOUNT ?? '').trim();
const region = (process.env.CDK_DEFAULT_REGION ?? '').trim();
// The CDK CLI may inject CDK_DEFAULT_REGION even without an account. Pass an explicit
// environment only when both values are non-empty, keeping local synth environment-agnostic
// (no account/region lookup) while still allowing an explicit approved target.
const env = account && region ? { account, region } : undefined;

new EcomCdkLabStack(app, labConfig.stackName, { env, labConfig });
app.synth();
````

### File 08 — `05_INFRASTRUCTURE/aws-cdk/stacks/lab-config.ts`

NEW (ref 51). Fail-closed config: allowlisted env `aws-cdk-lab`, prefix/stack naming, image tag/issuer/expiry/desired-count validation, and mandatory seven-tag map including `iac-owner=cdk`.

````typescript
declare const process: { env: Record<string, string | undefined> };

export const ALLOWED_ENVIRONMENTS = ['aws-cdk-lab'] as const;
export const DEFAULT_IMAGE_TAG = 'latest';
export const DEFAULT_OAUTH_ISSUER_URI = 'https://issuer.invalid/realms/ecommerce';
export const DEFAULT_EXPIRY = '2026-12-31';
export const LAB_VPC_CIDR = '10.42.0.0/16';

export interface LabConfig {
  readonly envName: string;
  readonly prefix: string;
  readonly stackName: string;
  readonly imageTag: string;
  readonly oauthIssuerUri: string;
  readonly desiredCount: number;
  readonly tags: Record<string, string>;
}

export function resolveLabConfig(env: Record<string, string | undefined>): LabConfig {
  const envName = (env.CDK_LAB_ENV ?? 'aws-cdk-lab').trim();
  if (!(ALLOWED_ENVIRONMENTS as readonly string[]).includes(envName)) {
    throw new Error(
      `CDK_LAB_ENV must be one of [${ALLOWED_ENVIRONMENTS.join(', ')}]; refusing to overlap Terraform environments`,
    );
  }

  const imageTag = (env.CDK_CATALOG_IMAGE_TAG ?? DEFAULT_IMAGE_TAG).trim();
  if (!/^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$/.test(imageTag)) {
    throw new Error('CDK_CATALOG_IMAGE_TAG must be a valid ECR tag (letters, digits, dot, underscore, hyphen; 1-128 chars)');
  }

  const oauthIssuerUri = (env.CDK_OAUTH_ISSUER_URI ?? DEFAULT_OAUTH_ISSUER_URI).trim();
  if (
    !/^https:\/\/[A-Za-z0-9.-]+(?::\d+)?(?:\/.*)?$/.test(oauthIssuerUri)
    || /\/\/(localhost|127\.0\.0\.1)(?::\d+)?(?:\/|$)/.test(oauthIssuerUri)
  ) {
    throw new Error('CDK_OAUTH_ISSUER_URI must be an https:// URL and must not point at localhost or 127.0.0.1');
  }

  const expiry = (env.CDK_LAB_EXPIRY ?? DEFAULT_EXPIRY).trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(expiry)) {
    throw new Error('CDK_LAB_EXPIRY must be the approved teardown date YYYY-MM-DD');
  }

  const desiredCountRaw = (env.CDK_LAB_DESIRED_COUNT ?? '1').trim();
  if (!/^[01]$/.test(desiredCountRaw)) {
    throw new Error('CDK_LAB_DESIRED_COUNT must be 0 or 1 (0 only for the documented first-deploy ECR bootstrap; steady state is 1)');
  }
  const desiredCount = Number(desiredCountRaw);

  const prefix = `cdk-${envName}`;
  return {
    envName,
    prefix,
    stackName: `EcomCdkLab-${envName}`,
    imageTag,
    oauthIssuerUri,
    desiredCount,
    tags: {
      env: envName,
      owner: 'course-platform',
      purpose: 'ecommerce-platform-aws-cdk-lab',
      expiry,
      'iac-owner': 'cdk',
      'data-class': 'synthetic',
      'cost-center': 'ecom-course',
    },
  };
}

export function loadLabConfig(): LabConfig {
  return resolveLabConfig(process.env);
}
````

### File 09 — `05_INFRASTRUCTURE/aws-cdk/stacks/ecom-cdk-lab-stack.ts`

NEW (ref 51). Complete ADR-0010 single stack: own VPC/SGs/gateway endpoints, ECR, log group/metric filter/alarm, DynamoDB table/GSI, ECS cluster/roles/task/service, ALB/listener/target group, outputs.

````typescript
import * as cdk from 'aws-cdk-lib';
import * as cloudwatch from 'aws-cdk-lib/aws-cloudwatch';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as elbv2 from 'aws-cdk-lib/aws-elasticloadbalancingv2';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';
import { LAB_VPC_CIDR, LabConfig } from './lab-config';

export interface EcomCdkLabStackProps extends cdk.StackProps {
  readonly labConfig: LabConfig;
}

/**
 * ADR-0010 isolated CDK lab: one self-contained stack owning its own VPC (2 AZs),
 * ECR repository, ECS Fargate catalogue service/task role, ALB, DynamoDB table,
 * CloudWatch log group and one log-error alarm. It shares nothing with Terraform.
 */
export class EcomCdkLabStack extends cdk.Stack {
  public readonly vpc: ec2.Vpc;
  public readonly repository: ecr.Repository;
  public readonly table: dynamodb.Table;
  public readonly logGroup: logs.LogGroup;
  public readonly cluster: ecs.Cluster;
  public readonly service: ecs.FargateService;
  public readonly loadBalancer: elbv2.ApplicationLoadBalancer;

  constructor(scope: Construct, id: string, props: EcomCdkLabStackProps) {
    const { labConfig, ...stackProps } = props;
    super(scope, id, stackProps);
    const prefix = labConfig.prefix;

    for (const [key, value] of Object.entries(labConfig.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.vpc = new ec2.Vpc(this, 'LabVpc', {
      vpcName: `${prefix}-vpc`,
      ipAddresses: ec2.IpAddresses.cidr(LAB_VPC_CIDR),
      maxAzs: 2,
      natGateways: 1,
      enableDnsHostnames: true,
      enableDnsSupport: true,
      subnetConfiguration: [
        {
          name: `${prefix}-public`,
          subnetType: ec2.SubnetType.PUBLIC,
          cidrMask: 24,
          mapPublicIpOnLaunch: false,
        },
        {
          name: `${prefix}-private`,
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

    const albSecurityGroup = new ec2.SecurityGroup(this, 'AlbSecurityGroup', {
      vpc: this.vpc,
      securityGroupName: `${prefix}-alb-sg`,
      description: 'CDK lab ALB: public HTTP listener to the lab catalogue service only',
      allowAllOutbound: false,
    });
    albSecurityGroup.addIngressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(80),
      'Lab HTTP listener on port 80 (synthetic lab only; no TLS certificate in this minimal stack)',
    );

    const serviceSecurityGroup = new ec2.SecurityGroup(this, 'CatalogServiceSecurityGroup', {
      vpc: this.vpc,
      securityGroupName: `${prefix}-catalog-sg`,
      description: 'CDK lab catalogue task: ingress only from the lab ALB; HTTPS and DNS egress only',
      allowAllOutbound: false,
    });
    serviceSecurityGroup.addIngressRule(
      albSecurityGroup,
      ec2.Port.tcp(8080),
      'Catalogue traffic from the lab ALB only',
    );
    albSecurityGroup.addEgressRule(
      serviceSecurityGroup,
      ec2.Port.tcp(8080),
      'ALB to catalogue target only',
    );
    serviceSecurityGroup.addEgressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(443),
      'HTTPS to AWS APIs through the lab NAT gateway / gateway endpoints',
    );
    serviceSecurityGroup.addEgressRule(
      ec2.Peer.ipv4(LAB_VPC_CIDR),
      ec2.Port.udp(53),
      'DNS UDP to the VPC resolver',
    );
    serviceSecurityGroup.addEgressRule(
      ec2.Peer.ipv4(LAB_VPC_CIDR),
      ec2.Port.tcp(53),
      'DNS TCP to the VPC resolver',
    );

    this.repository = new ecr.Repository(this, 'CatalogRepository', {
      repositoryName: `${prefix}-catalog`,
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
          description: 'Retain only the five most recent images',
          tagStatus: ecr.TagStatus.ANY,
          maxImageCount: 5,
        },
      ],
    });

    this.logGroup = new logs.LogGroup(this, 'CatalogLogGroup', {
      logGroupName: `/aws/ecs/${prefix}/catalog-service`,
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    const errorMetricFilter = new logs.MetricFilter(this, 'CatalogErrorMetricFilter', {
      logGroup: this.logGroup,
      filterPattern: logs.FilterPattern.literal('ERROR'),
      metricNamespace: 'Ecommerce/Logs',
      metricName: 'catalog-service-errors',
      metricValue: '1',
      defaultValue: 0,
      unit: cloudwatch.Unit.COUNT,
    });

    new cloudwatch.Alarm(this, 'CatalogErrorAlarm', {
      alarmName: `${prefix}-catalog-errors`,
      alarmDescription:
        'CDK lab catalogue task logged ERROR lines; inspect the lab log group (no notification topic exists in this minimal stack)',
      metric: errorMetricFilter.metric({
        statistic: 'Sum',
        period: cdk.Duration.minutes(5),
      }),
      threshold: 1,
      evaluationPeriods: 1,
      comparisonOperator: cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });

    this.table = new dynamodb.Table(this, 'CatalogTable', {
      tableName: `${prefix}-catalog-table`,
      partitionKey: { name: 'PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'SK', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      encryption: dynamodb.TableEncryption.AWS_MANAGED,
      pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
      stream: dynamodb.StreamViewType.NEW_AND_OLD_IMAGES,
      deletionProtection: false,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.table.addGlobalSecondaryIndex({
      indexName: 'GSI1',
      partitionKey: { name: 'GSI1PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'GSI1SK', type: dynamodb.AttributeType.STRING },
      projectionType: dynamodb.ProjectionType.ALL,
    });

    const executionRole = new iam.Role(this, 'CatalogExecutionRole', {
      roleName: `${prefix}-catalog-execution-role`,
      assumedBy: new iam.ServicePrincipal('ecs-tasks.amazonaws.com'),
      description: 'CDK lab catalogue task execution role: pull image from the lab ECR repo and write lab logs only',
    });

    const taskRole = new iam.Role(this, 'CatalogTaskRole', {
      roleName: `${prefix}-catalog-task-role`,
      assumedBy: new iam.ServicePrincipal('ecs-tasks.amazonaws.com'),
      description: 'CDK lab catalogue task role: DynamoDB access to the lab catalogue table and its GSI only',
      inlinePolicies: {
        CatalogDynamoDbAccess: new iam.PolicyDocument({
          statements: [
            new iam.PolicyStatement({
              sid: 'CatalogDynamoDbAccess',
              actions: [
                'dynamodb:GetItem',
                'dynamodb:PutItem',
                'dynamodb:UpdateItem',
                'dynamodb:DeleteItem',
                'dynamodb:Query',
                'dynamodb:Scan',
                'dynamodb:ConditionCheckItem',
                'dynamodb:TransactWriteItems',
                'dynamodb:TransactGetItems',
                'dynamodb:DescribeTable',
              ],
              resources: [this.table.tableArn, `${this.table.tableArn}/index/*`],
            }),
          ],
        }),
      },
    });

    this.cluster = new ecs.Cluster(this, 'LabCluster', {
      clusterName: `${prefix}-cluster`,
      vpc: this.vpc,
      containerInsightsV2: ecs.ContainerInsights.ENABLED,
      enableFargateCapacityProviders: true,
    });

    const taskDefinition = new ecs.FargateTaskDefinition(this, 'CatalogTaskDefinition', {
      family: `${prefix}-catalog`,
      cpu: 512,
      memoryLimitMiB: 1024,
      runtimePlatform: {
        cpuArchitecture: ecs.CpuArchitecture.X86_64,
        operatingSystemFamily: ecs.OperatingSystemFamily.LINUX,
      },
      executionRole,
      taskRole,
    });

    taskDefinition.addContainer('catalog', {
      containerName: 'catalog-service',
      image: ecs.ContainerImage.fromEcrRepository(this.repository, labConfig.imageTag),
      essential: true,
      user: '10001',
      stopTimeout: cdk.Duration.seconds(30),
      portMappings: [{ containerPort: 8080, protocol: ecs.Protocol.TCP }],
      environment: {
        // The catalogue's application.yml defaults are local-only. A single space is a
        // deliberate blank override: CatalogDynamoDbConfig.hasText() treats it as absent,
        // selecting DefaultCredentialsProvider (ECS task role) and the regional AWS endpoint.
        CATALOG_DYNAMODB_ENDPOINT: ' ',
        CATALOG_DYNAMODB_REGION: cdk.Aws.REGION,
        CATALOG_DYNAMODB_ACCESS_KEY: ' ',
        CATALOG_DYNAMODB_SECRET_KEY: ' ',
        CATALOG_TABLE_NAME: this.table.tableName,
        CATALOG_AUTO_CREATE_TABLE: 'false',
        // Real catalogue switch controlling the @Scheduled outbox relay; event publication is
        // disabled. Outbox rows are still written to DynamoDB, but nothing is delivered.
        ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED: 'false',
        KAFKA_BOOTSTRAP_SERVERS: '127.0.0.1:19092',
        // No identity provider is deployed in this minimal ADR-0010 stack. Health endpoints stay
        // public; JWT-protected product APIs need an external issuer reachable over the lab NAT.
        OAUTH_ISSUER_URI: labConfig.oauthIssuerUri,
        OAUTH_AUDIENCE: 'catalog-service',
      },
      logging: new ecs.AwsLogDriver({
        streamPrefix: 'catalog',
        mode: ecs.AwsLogDriverMode.NON_BLOCKING,
        maxBufferSize: cdk.Size.mebibytes(25),
        logGroup: this.logGroup,
      }),
    });

    this.service = new ecs.FargateService(this, 'CatalogService', {
      serviceName: `${prefix}-catalog-service`,
      cluster: this.cluster,
      taskDefinition,
      desiredCount: labConfig.desiredCount,
      assignPublicIp: false,
      vpcSubnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      securityGroups: [serviceSecurityGroup],
      minHealthyPercent: 0,
      maxHealthyPercent: 100,
      healthCheckGracePeriod: cdk.Duration.seconds(60),
      circuitBreaker: { enable: true, rollback: true },
      enableExecuteCommand: false,
      enableECSManagedTags: true,
      propagateTags: ecs.PropagatedTagSource.SERVICE,
    });

    this.loadBalancer = new elbv2.ApplicationLoadBalancer(this, 'CatalogAlb', {
      loadBalancerName: `${prefix}-alb`,
      vpc: this.vpc,
      internetFacing: true,
      vpcSubnets: { subnetType: ec2.SubnetType.PUBLIC },
      securityGroup: albSecurityGroup,
      http2Enabled: true,
      idleTimeout: cdk.Duration.seconds(60),
      dropInvalidHeaderFields: true,
      deletionProtection: false,
    });

    const listener = this.loadBalancer.addListener('HttpListener', {
      port: 80,
      protocol: elbv2.ApplicationProtocol.HTTP,
      open: false,
    });
    listener.addTargets('CatalogTargets', {
      targetGroupName: `${prefix}-catalog-tg`,
      protocol: elbv2.ApplicationProtocol.HTTP,
      port: 8080,
      targets: [this.service],
      deregistrationDelay: cdk.Duration.seconds(30),
      healthCheck: {
        path: '/health/ready',
        protocol: elbv2.Protocol.HTTP,
        interval: cdk.Duration.seconds(15),
        timeout: cdk.Duration.seconds(5),
        healthyThresholdCount: 2,
        unhealthyThresholdCount: 3,
      },
    });

    new cdk.CfnOutput(this, 'LabPrefix', {
      value: prefix,
      description: 'Ownership prefix for every resource in this isolated CDK lab stack',
    });
    new cdk.CfnOutput(this, 'AlbDnsName', {
      value: this.loadBalancer.loadBalancerDnsName,
      description: 'Public DNS name of the lab ALB (HTTP only; synthetic lab)',
    });
    new cdk.CfnOutput(this, 'CatalogRepositoryUri', {
      value: this.repository.repositoryUri,
      description: 'ECR repository URI for the catalogue image',
    });
    new cdk.CfnOutput(this, 'CatalogTableName', {
      value: this.table.tableName,
      description: 'DynamoDB catalogue table owned by this CDK lab stack',
    });
    new cdk.CfnOutput(this, 'CatalogLogGroupName', {
      value: this.logGroup.logGroupName,
      description: 'CloudWatch log group for the lab catalogue task',
    });
    new cdk.CfnOutput(this, 'CatalogErrorAlarmName', {
      value: `${prefix}-catalog-errors`,
      description: 'CloudWatch alarm name for catalogue ERROR log lines',
    });
  }
}
````

### File 10 — `05_INFRASTRUCTURE/aws-cdk/test/ecom-cdk-lab.test.js`

NEW (ref 51). 12 Node test-runner tests using `aws-cdk-lib/assertions`: negative config tests, resource inventory/boundary, network/SG, ECR, DynamoDB, logs/alarm, IAM wildcard guard, ECS/ALB/env, outputs and deterministic snapshot.

````javascript
'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const cdk = require('aws-cdk-lib');
const { Template } = require('aws-cdk-lib/assertions');
const { EcomCdkLabStack } = require('../dist/stacks/ecom-cdk-lab-stack');
const { resolveLabConfig } = require('../dist/stacks/lab-config');

const SNAPSHOT_PATH = path.join(__dirname, '__snapshots__', 'ecom-cdk-lab.template.snapshot.json');

function buildStack(envOverrides = {}) {
  const app = new cdk.App();
  const labConfig = resolveLabConfig({ CDK_LAB_ENV: 'aws-cdk-lab', ...envOverrides });
  const stack = new EcomCdkLabStack(app, labConfig.stackName, { labConfig });
  const template = Template.fromStack(stack);
  return { app, stack, labConfig, template, json: template.toJSON() };
}

function resourcesByType(json, type) {
  return Object.entries(json.Resources)
    .filter(([, resource]) => resource.Type === type)
    .map(([logicalId, resource]) => ({ logicalId, ...resource }));
}

function onlyResource(json, type, predicate = () => true) {
  const matches = resourcesByType(json, type).filter(predicate);
  assert.equal(matches.length, 1, `expected exactly one ${type}, found ${matches.length}`);
  return matches[0];
}

function tagsOf(resource) {
  const tags = resource.Properties && resource.Properties.Tags;
  assert.ok(Array.isArray(tags), `expected Tags on ${resource.logicalId}`);
  return Object.fromEntries(tags.map((tag) => [tag.Key, tag.Value]));
}

function policyStatements(json) {
  const statements = [];
  for (const policyResource of resourcesByType(json, 'AWS::IAM::Policy')) {
    statements.push(...policyResource.Properties.PolicyDocument.Statement);
  }
  for (const role of resourcesByType(json, 'AWS::IAM::Role')) {
    for (const policy of role.Properties.Policies || []) {
      statements.push(...policy.PolicyDocument.Statement);
    }
  }
  return statements;
}

const DEFAULT = buildStack();

test('lab config defaults, tags and fail-closed validation', () => {
  const config = resolveLabConfig({});
  assert.equal(config.envName, 'aws-cdk-lab');
  assert.equal(config.prefix, 'cdk-aws-cdk-lab');
  assert.equal(config.stackName, 'EcomCdkLab-aws-cdk-lab');
  assert.equal(config.imageTag, 'latest');
  assert.equal(config.oauthIssuerUri, 'https://issuer.invalid/realms/ecommerce');
  assert.equal(config.desiredCount, 1);
  assert.equal(resolveLabConfig({ CDK_LAB_DESIRED_COUNT: '0' }).desiredCount, 0);
  assert.deepEqual(config.tags, {
    env: 'aws-cdk-lab',
    owner: 'course-platform',
    purpose: 'ecommerce-platform-aws-cdk-lab',
    expiry: '2026-12-31',
    'iac-owner': 'cdk',
    'data-class': 'synthetic',
    'cost-center': 'ecom-course',
  });

  assert.throws(() => resolveLabConfig({ CDK_LAB_ENV: 'aws-dev' }), /must be one of/);
  assert.throws(() => resolveLabConfig({ CDK_CATALOG_IMAGE_TAG: 'bad tag' }), /valid ECR tag/);
  assert.throws(() => resolveLabConfig({ CDK_OAUTH_ISSUER_URI: 'http://auth.example.com' }), /https/);
  assert.throws(() => resolveLabConfig({ CDK_OAUTH_ISSUER_URI: 'https://localhost:8443/realms/x' }), /localhost/);
  assert.throws(() => resolveLabConfig({ CDK_OAUTH_ISSUER_URI: 'https://127.0.0.1/realms/x' }), /localhost/);
  assert.throws(() => resolveLabConfig({ CDK_LAB_EXPIRY: 'soon' }), /YYYY-MM-DD/);
  assert.throws(() => resolveLabConfig({ CDK_LAB_DESIRED_COUNT: '2' }), /must be 0 or 1/);
  assert.throws(() => resolveLabConfig({ CDK_LAB_DESIRED_COUNT: '-1' }), /must be 0 or 1/);
  assert.throws(() => resolveLabConfig({ CDK_LAB_DESIRED_COUNT: 'one' }), /must be 0 or 1/);
});

test('overrides flow into image tag, issuer, bootstrap desired count and tags without changing stack ownership', () => {
  const { json } = buildStack({
    CDK_CATALOG_IMAGE_TAG: 'sha-1234abcd',
    CDK_OAUTH_ISSUER_URI: 'https://auth.example.com/realms/ecommerce',
    CDK_LAB_EXPIRY: '2026-12-20',
    CDK_LAB_DESIRED_COUNT: '0',
  });
  const serviceForBootstrap = onlyResource(json, 'AWS::ECS::Service');
  assert.equal(serviceForBootstrap.Properties.DesiredCount, 0);
  const taskDefinition = onlyResource(json, 'AWS::ECS::TaskDefinition');
  const container = taskDefinition.Properties.ContainerDefinitions[0];
  assert.ok(JSON.stringify(container.Image).includes('sha-1234abcd'));
  const env = Object.fromEntries(container.Environment.map((entry) => [entry.Name, entry.Value]));
  assert.equal(env.OAUTH_ISSUER_URI, 'https://auth.example.com/realms/ecommerce');
  const vpc = onlyResource(json, 'AWS::EC2::VPC');
  assert.equal(tagsOf(vpc).expiry, '2026-12-20');
  assert.equal(tagsOf(vpc)['iac-owner'], 'cdk');
});

test('single isolated ADR-0010 stack with only allowed resource types', () => {
  const allowedTypes = new Set([
    'AWS::CloudWatch::Alarm',
    'AWS::DynamoDB::Table',
    'AWS::EC2::EIP',
    'AWS::EC2::InternetGateway',
    'AWS::EC2::NatGateway',
    'AWS::EC2::Route',
    'AWS::EC2::RouteTable',
    'AWS::EC2::SecurityGroup',
    'AWS::EC2::SecurityGroupEgress',
    'AWS::EC2::SecurityGroupIngress',
    'AWS::EC2::Subnet',
    'AWS::EC2::SubnetRouteTableAssociation',
    'AWS::EC2::VPC',
    'AWS::EC2::VPCEndpoint',
    'AWS::EC2::VPCGatewayAttachment',
    'AWS::ECR::Repository',
    'AWS::ECS::Cluster',
    'AWS::ECS::ClusterCapacityProviderAssociations',
    'AWS::ECS::Service',
    'AWS::ECS::TaskDefinition',
    'AWS::ElasticLoadBalancingV2::Listener',
    'AWS::ElasticLoadBalancingV2::LoadBalancer',
    'AWS::ElasticLoadBalancingV2::TargetGroup',
    'AWS::IAM::Policy',
    'AWS::IAM::Role',
    'AWS::Logs::LogGroup',
    'AWS::Logs::MetricFilter',
  ]);
  const actualTypes = new Set(Object.values(DEFAULT.json.Resources).map((resource) => resource.Type));
  assert.deepEqual([...actualTypes].sort(), [...allowedTypes].sort());

  const serialized = JSON.stringify(DEFAULT.json);
  assert.ok(!serialized.includes('tf-'));
  assert.ok(!serialized.includes('"Value":"terraform"'));
  assert.ok(!serialized.includes('10.20.'));

  assert.equal(Object.keys(DEFAULT.json.Resources).length, 42);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::EC2::VPC').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::EC2::Subnet').length, 4);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::EC2::NatGateway').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ECR::Repository').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ECS::Cluster').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ECS::TaskDefinition').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ECS::Service').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::LoadBalancer').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::Listener').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::TargetGroup').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::DynamoDB::Table').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::Logs::LogGroup').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::Logs::MetricFilter').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::CloudWatch::Alarm').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::IAM::Role').length, 2);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::IAM::Policy').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::EC2::VPCEndpoint').length, 2);
  for (const forbidden of [
    'AWS::MSK::Cluster',
    'AWS::S3::Bucket',
    'AWS::RDS::DBInstance',
    'AWS::SNS::Topic',
    'AWS::SQS::Queue',
    'AWS::ApiGateway::RestApi',
    'AWS::ApiGatewayV2::Api',
    'AWS::XRay::Group',
    'AWS::KMS::Key',
    'AWS::SecretsManager::Secret',
    'AWS::CloudFormation::Stack',
  ]) {
    assert.equal(resourcesByType(DEFAULT.json, forbidden).length, 0, `${forbidden} must not exist`);
  }
});

test('VPC, two-AZ subnets, NAT, gateway endpoints and security groups are isolated', () => {
  const vpc = onlyResource(DEFAULT.json, 'AWS::EC2::VPC');
  assert.equal(vpc.Properties.CidrBlock, '10.42.0.0/16');
  assert.equal(vpc.Properties.EnableDnsHostnames, true);
  assert.equal(vpc.Properties.EnableDnsSupport, true);
  assert.equal(tagsOf(vpc).Name, 'cdk-aws-cdk-lab-vpc');
  assert.deepEqual(tagsOf(vpc), {
    'cost-center': 'ecom-course',
    'data-class': 'synthetic',
    env: 'aws-cdk-lab',
    expiry: '2026-12-31',
    'iac-owner': 'cdk',
    Name: 'cdk-aws-cdk-lab-vpc',
    owner: 'course-platform',
    purpose: 'ecommerce-platform-aws-cdk-lab',
  });

  const subnets = resourcesByType(DEFAULT.json, 'AWS::EC2::Subnet');
  assert.equal(subnets.length, 4);
  for (const subnet of subnets) {
    assert.equal(subnet.Properties.MapPublicIpOnLaunch, false);
    assert.ok(subnet.Properties.CidrBlock.startsWith('10.42.'));
    const az = subnet.Properties.AvailabilityZone['Fn::Select'][0];
    assert.ok(az === 0 || az === 1);
    assert.equal(tagsOf(subnet)['iac-owner'], 'cdk');
  }
  assert.equal(subnets.filter((subnet) => tagsOf(subnet)['aws-cdk:subnet-type'] === 'Public').length, 2);
  assert.equal(subnets.filter((subnet) => tagsOf(subnet)['aws-cdk:subnet-type'] === 'Private').length, 2);

  const endpoints = resourcesByType(DEFAULT.json, 'AWS::EC2::VPCEndpoint');
  assert.equal(endpoints.length, 2);
  for (const endpoint of endpoints) {
    assert.equal(endpoint.Properties.VpcEndpointType, 'Gateway');
    assert.equal(endpoint.Properties.RouteTableIds.length, 2);
  }
  const endpointServices = endpoints.map((endpoint) =>
    JSON.stringify(endpoint.Properties.ServiceName));
  assert.ok(endpointServices.some((service) => service.includes('.dynamodb')));
  assert.ok(endpointServices.some((service) => service.includes('.s3')));

  const albSg = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroup', (res) =>
    res.Properties.GroupName === 'cdk-aws-cdk-lab-alb-sg');
  assert.equal(albSg.Properties.SecurityGroupIngress.length, 1);
  assert.equal(albSg.Properties.SecurityGroupIngress[0].FromPort, 80);
  assert.equal(albSg.Properties.SecurityGroupIngress[0].ToPort, 80);
  assert.equal(albSg.Properties.SecurityGroupIngress[0].CidrIp, '0.0.0.0/0');
  assert.equal(albSg.Properties.SecurityGroupEgress, undefined);

  const serviceSg = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroup', (res) =>
    res.Properties.GroupName === 'cdk-aws-cdk-lab-catalog-sg');
  assert.equal(serviceSg.Properties.SecurityGroupIngress, undefined);
  assert.equal(serviceSg.Properties.SecurityGroupEgress.length, 3);
  const egress = serviceSg.Properties.SecurityGroupEgress;
  assert.ok(egress.some((rule) => rule.IpProtocol === 'tcp' && rule.FromPort === 443 && rule.ToPort === 443 && rule.CidrIp === '0.0.0.0/0'));
  assert.ok(egress.some((rule) => rule.IpProtocol === 'udp' && rule.FromPort === 53 && rule.CidrIp === '10.42.0.0/16'));
  assert.ok(egress.some((rule) => rule.IpProtocol === 'tcp' && rule.FromPort === 53 && rule.CidrIp === '10.42.0.0/16'));
  assert.ok(!egress.some((rule) => rule.IpProtocol === '-1'));

  const albEgress = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroupEgress');
  assert.equal(albEgress.Properties.FromPort, 8080);
  assert.equal(albEgress.Properties.ToPort, 8080);
  assert.deepEqual(albEgress.Properties.DestinationSecurityGroupId, {
    'Fn::GetAtt': [serviceSg.logicalId, 'GroupId'],
  });
  assert.deepEqual(albEgress.Properties.GroupId, {
    'Fn::GetAtt': [albSg.logicalId, 'GroupId'],
  });

  const serviceIngress = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroupIngress');
  assert.equal(serviceIngress.Properties.FromPort, 8080);
  assert.equal(serviceIngress.Properties.ToPort, 8080);
  assert.equal(serviceIngress.Properties.CidrIp, undefined);
  assert.deepEqual(serviceIngress.Properties.SourceSecurityGroupId, {
    'Fn::GetAtt': [albSg.logicalId, 'GroupId'],
  });
  assert.deepEqual(serviceIngress.Properties.GroupId, {
    'Fn::GetAtt': [serviceSg.logicalId, 'GroupId'],
  });
});

test('ECR repository is immutable, scanned, lifecycle-bounded and deletable', () => {
  const repository = onlyResource(DEFAULT.json, 'AWS::ECR::Repository');
  assert.equal(repository.Properties.RepositoryName, 'cdk-aws-cdk-lab-catalog');
  assert.equal(repository.Properties.ImageScanningConfiguration.ScanOnPush, true);
  assert.equal(repository.Properties.ImageTagMutability, 'IMMUTABLE');
  assert.equal(repository.Properties.EmptyOnDelete, true);
  assert.equal(repository.DeletionPolicy, 'Delete');
  assert.equal(repository.UpdateReplacePolicy, 'Delete');
  assert.equal(tagsOf(repository)['iac-owner'], 'cdk');

  const lifecycle = JSON.parse(repository.Properties.LifecyclePolicy.LifecyclePolicyText);
  assert.equal(lifecycle.rules.length, 2);
  const untaggedRule = lifecycle.rules.find((rule) => rule.selection.tagStatus === 'untagged');
  assert.equal(untaggedRule.selection.countType, 'sinceImagePushed');
  assert.equal(untaggedRule.selection.countNumber, 7);
  assert.equal(untaggedRule.selection.countUnit, 'days');
  const anyRule = lifecycle.rules.find((rule) => rule.selection.tagStatus === 'any');
  assert.equal(anyRule.selection.countType, 'imageCountMoreThan');
  assert.equal(anyRule.selection.countNumber, 5);
  assert.ok(anyRule.rulePriority > untaggedRule.rulePriority);
});

test('DynamoDB catalogue table matches the service schema and stays destroyable', () => {
  const table = onlyResource(DEFAULT.json, 'AWS::DynamoDB::Table');
  assert.equal(table.Properties.TableName, 'cdk-aws-cdk-lab-catalog-table');
  assert.equal(table.Properties.BillingMode, 'PAY_PER_REQUEST');
  assert.equal(table.Properties.DeletionProtectionEnabled, false);
  assert.equal(table.DeletionPolicy, 'Delete');
  assert.equal(table.UpdateReplacePolicy, 'Delete');
  assert.equal(table.Properties.SSESpecification.SSEEnabled, true);
  assert.equal(table.Properties.PointInTimeRecoverySpecification.PointInTimeRecoveryEnabled, true);
  assert.equal(table.Properties.StreamSpecification.StreamViewType, 'NEW_AND_OLD_IMAGES');
  assert.deepEqual(table.Properties.KeySchema, [
    { AttributeName: 'PK', KeyType: 'HASH' },
    { AttributeName: 'SK', KeyType: 'RANGE' },
  ]);
  assert.deepEqual(
    table.Properties.AttributeDefinitions.map((attribute) => `${attribute.AttributeName}:${attribute.AttributeType}`).sort(),
    ['GSI1PK:S', 'GSI1SK:S', 'PK:S', 'SK:S'],
  );
  assert.equal(table.Properties.GlobalSecondaryIndexes.length, 1);
  const gsi = table.Properties.GlobalSecondaryIndexes[0];
  assert.equal(gsi.IndexName, 'GSI1');
  assert.equal(gsi.Projection.ProjectionType, 'ALL');
  assert.deepEqual(gsi.KeySchema, [
    { AttributeName: 'GSI1PK', KeyType: 'HASH' },
    { AttributeName: 'GSI1SK', KeyType: 'RANGE' },
  ]);
  assert.equal(tagsOf(table)['iac-owner'], 'cdk');
});

test('log group, ERROR metric filter and single alarm have no notification topic', () => {
  const logGroup = onlyResource(DEFAULT.json, 'AWS::Logs::LogGroup');
  assert.equal(logGroup.Properties.LogGroupName, '/aws/ecs/cdk-aws-cdk-lab/catalog-service');
  assert.equal(logGroup.Properties.RetentionInDays, 7);
  assert.equal(logGroup.DeletionPolicy, 'Delete');
  assert.equal(logGroup.UpdateReplacePolicy, 'Delete');
  assert.equal(tagsOf(logGroup)['iac-owner'], 'cdk');

  const filter = onlyResource(DEFAULT.json, 'AWS::Logs::MetricFilter');
  assert.equal(filter.Properties.FilterPattern, 'ERROR');
  assert.deepEqual(filter.Properties.LogGroupName, { Ref: logGroup.logicalId });
  assert.deepEqual(filter.Properties.MetricTransformations, [
    {
      DefaultValue: 0,
      MetricName: 'catalog-service-errors',
      MetricNamespace: 'Ecommerce/Logs',
      MetricValue: '1',
      Unit: 'Count',
    },
  ]);

  const alarm = onlyResource(DEFAULT.json, 'AWS::CloudWatch::Alarm');
  assert.equal(alarm.Properties.AlarmName, 'cdk-aws-cdk-lab-catalog-errors');
  assert.equal(alarm.Properties.Namespace, 'Ecommerce/Logs');
  assert.equal(alarm.Properties.MetricName, 'catalog-service-errors');
  assert.equal(alarm.Properties.Statistic, 'Sum');
  assert.equal(alarm.Properties.Period, 300);
  assert.equal(alarm.Properties.EvaluationPeriods, 1);
  assert.equal(alarm.Properties.Threshold, 1);
  assert.equal(alarm.Properties.ComparisonOperator, 'GreaterThanOrEqualToThreshold');
  assert.equal(alarm.Properties.TreatMissingData, 'notBreaching');
  assert.equal(alarm.Properties.AlarmActions, undefined);
  assert.equal(alarm.Properties.OKActions, undefined);
  assert.equal(tagsOf(alarm)['iac-owner'], 'cdk');
});

test('IAM roles use explicit scoped policies with only the unavoidable ECR auth-token wildcard', () => {
  const roles = resourcesByType(DEFAULT.json, 'AWS::IAM::Role');
  assert.equal(roles.length, 2);
  const executionRole = onlyResource(DEFAULT.json, 'AWS::IAM::Role', (res) =>
    res.Properties.RoleName === 'cdk-aws-cdk-lab-catalog-execution-role');
  const taskRole = onlyResource(DEFAULT.json, 'AWS::IAM::Role', (res) =>
    res.Properties.RoleName === 'cdk-aws-cdk-lab-catalog-task-role');
  for (const role of [executionRole, taskRole]) {
    assert.equal(role.Properties.ManagedPolicyArns, undefined);
    assert.deepEqual(role.Properties.AssumeRolePolicyDocument.Statement, [
      {
        Action: 'sts:AssumeRole',
        Effect: 'Allow',
        Principal: { Service: 'ecs-tasks.amazonaws.com' },
      },
    ]);
    assert.equal(tagsOf(role)['iac-owner'], 'cdk');
  }

  const statements = policyStatements(DEFAULT.json);
  assert.equal(statements.length, 4);

  const allActions = [];
  for (const statement of statements) {
    assert.equal(statement.Effect, 'Allow');
    assert.equal(statement.NotAction, undefined);
    const actions = Array.isArray(statement.Action) ? statement.Action : [statement.Action];
    allActions.push(...actions);
    for (const action of actions) {
      assert.ok(!action.includes('*'), `wildcard action forbidden: ${action}`);
      assert.notEqual(action, '*');
    }
    const resources = Array.isArray(statement.Resource) ? statement.Resource : [statement.Resource];
    const isAuthToken = actions.length === 1 && actions[0] === 'ecr:GetAuthorizationToken';
    if (resources.some((resource) => resource === '*')) {
      assert.ok(isAuthToken, 'only ecr:GetAuthorizationToken may use Resource *');
      assert.deepEqual(resources, ['*']);
    }
  }
  assert.deepEqual(allActions.sort(), [
    'dynamodb:ConditionCheckItem',
    'dynamodb:DeleteItem',
    'dynamodb:DescribeTable',
    'dynamodb:GetItem',
    'dynamodb:PutItem',
    'dynamodb:Query',
    'dynamodb:Scan',
    'dynamodb:TransactGetItems',
    'dynamodb:TransactWriteItems',
    'dynamodb:UpdateItem',
    'ecr:BatchCheckLayerAvailability',
    'ecr:BatchGetImage',
    'ecr:GetAuthorizationToken',
    'ecr:GetDownloadUrlForLayer',
    'logs:CreateLogStream',
    'logs:PutLogEvents',
  ]);

  const taskStatement = taskRole.Properties.Policies[0].PolicyDocument.Statement[0];
  assert.equal(taskRole.Properties.Policies.length, 1);
  assert.equal(taskStatement.Sid, 'CatalogDynamoDbAccess');
  assert.equal(taskRole.Properties.Policies[0].PolicyName, 'CatalogDynamoDbAccess');
  assert.equal(taskStatement.Resource.length, 2);
  assert.deepEqual(taskStatement.Resource[0], {
    'Fn::GetAtt': [onlyResource(DEFAULT.json, 'AWS::DynamoDB::Table').logicalId, 'Arn'],
  });
  const indexArn = JSON.stringify(taskStatement.Resource[1]);
  assert.ok(indexArn.includes('CatalogTable'));
  assert.ok(indexArn.includes('/index/*'));
  assert.ok(!JSON.stringify(taskStatement.Resource).includes('"*"'));
});

test('ECS cluster, task definition, catalogue container env and service are scoped', () => {
  const cluster = onlyResource(DEFAULT.json, 'AWS::ECS::Cluster');
  assert.equal(cluster.Properties.ClusterName, 'cdk-aws-cdk-lab-cluster');
  assert.deepEqual(cluster.Properties.ClusterSettings, [
    { Name: 'containerInsights', Value: 'enabled' },
  ]);
  const capacityProvider = onlyResource(DEFAULT.json, 'AWS::ECS::ClusterCapacityProviderAssociations');
  assert.deepEqual(capacityProvider.Properties.CapacityProviders, ['FARGATE', 'FARGATE_SPOT']);
  assert.deepEqual(capacityProvider.Properties.Cluster, { Ref: cluster.logicalId });

  const taskDefinition = onlyResource(DEFAULT.json, 'AWS::ECS::TaskDefinition');
  assert.equal(taskDefinition.Properties.Family, 'cdk-aws-cdk-lab-catalog');
  assert.equal(taskDefinition.Properties.Cpu, '512');
  assert.equal(taskDefinition.Properties.Memory, '1024');
  assert.equal(taskDefinition.Properties.NetworkMode, 'awsvpc');
  assert.deepEqual(taskDefinition.Properties.RequiresCompatibilities, ['FARGATE']);
  assert.deepEqual(taskDefinition.Properties.RuntimePlatform, {
    CpuArchitecture: 'X86_64',
    OperatingSystemFamily: 'LINUX',
  });
  const executionRole = onlyResource(DEFAULT.json, 'AWS::IAM::Role', (res) =>
    res.Properties.RoleName === 'cdk-aws-cdk-lab-catalog-execution-role');
  const taskRole = onlyResource(DEFAULT.json, 'AWS::IAM::Role', (res) =>
    res.Properties.RoleName === 'cdk-aws-cdk-lab-catalog-task-role');
  assert.deepEqual(taskDefinition.Properties.ExecutionRoleArn, {
    'Fn::GetAtt': [executionRole.logicalId, 'Arn'],
  });
  assert.deepEqual(taskDefinition.Properties.TaskRoleArn, {
    'Fn::GetAtt': [taskRole.logicalId, 'Arn'],
  });

  const containers = taskDefinition.Properties.ContainerDefinitions;
  assert.equal(containers.length, 1);
  const container = containers[0];
  assert.equal(container.Name, 'catalog-service');
  assert.equal(container.Essential, true);
  assert.equal(container.User, '10001');
  assert.equal(container.StopTimeout, 30);
  assert.deepEqual(container.PortMappings, [{ ContainerPort: 8080, Protocol: 'tcp' }]);
  assert.ok(JSON.stringify(container.Image).includes('CatalogRepository'));
  assert.equal(container.Image['Fn::Join'][1].slice(-1)[0], ':latest');

  assert.equal(container.LogConfiguration.LogDriver, 'awslogs');
  assert.deepEqual(container.LogConfiguration.Options, {
    'awslogs-group': { Ref: onlyResource(DEFAULT.json, 'AWS::Logs::LogGroup').logicalId },
    'awslogs-stream-prefix': 'catalog',
    'awslogs-region': { Ref: 'AWS::Region' },
    mode: 'non-blocking',
    'max-buffer-size': '26214400b',
  });

  const env = Object.fromEntries(container.Environment.map((entry) => [entry.Name, entry.Value]));
  assert.deepEqual(Object.keys(env).sort(), [
    'CATALOG_AUTO_CREATE_TABLE',
    'CATALOG_DYNAMODB_ACCESS_KEY',
    'CATALOG_DYNAMODB_ENDPOINT',
    'CATALOG_DYNAMODB_REGION',
    'CATALOG_DYNAMODB_SECRET_KEY',
    'CATALOG_TABLE_NAME',
    'ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED',
    'KAFKA_BOOTSTRAP_SERVERS',
    'OAUTH_AUDIENCE',
    'OAUTH_ISSUER_URI',
  ]);
  assert.equal(env.CATALOG_DYNAMODB_ENDPOINT.trim(), '');
  assert.equal(env.CATALOG_DYNAMODB_ACCESS_KEY.trim(), '');
  assert.equal(env.CATALOG_DYNAMODB_SECRET_KEY.trim(), '');
  assert.deepEqual(env.CATALOG_DYNAMODB_REGION, { Ref: 'AWS::Region' });
  assert.deepEqual(env.CATALOG_TABLE_NAME, {
    Ref: onlyResource(DEFAULT.json, 'AWS::DynamoDB::Table').logicalId,
  });
  assert.equal(env.CATALOG_AUTO_CREATE_TABLE, 'false');
  assert.equal(env.ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED, 'false');
  assert.equal(env.KAFKA_BOOTSTRAP_SERVERS, '127.0.0.1:19092');
  assert.equal(env.OAUTH_AUDIENCE, 'catalog-service');
  assert.equal(env.OAUTH_ISSUER_URI, 'https://issuer.invalid/realms/ecommerce');
  assert.ok(!Object.keys(env).some((name) => name.includes('catalog.events.publisher.enabled')));
  assert.ok(!Object.keys(env).some((name) => name.includes('CATALOG_EVENTS_PUBLISHER')));

  const service = onlyResource(DEFAULT.json, 'AWS::ECS::Service');
  assert.equal(service.Properties.ServiceName, 'cdk-aws-cdk-lab-catalog-service');
  assert.equal(service.Properties.LaunchType, 'FARGATE');
  assert.equal(service.Properties.DesiredCount, 1);
  assert.equal(service.Properties.EnableExecuteCommand, false);
  assert.equal(service.Properties.HealthCheckGracePeriodSeconds, 60);
  assert.equal(service.Properties.EnableECSManagedTags, true);
  assert.equal(service.Properties.PropagateTags, 'SERVICE');
  assert.deepEqual(service.Properties.DeploymentConfiguration.DeploymentCircuitBreaker, { Enable: true, Rollback: true });
  assert.equal(service.Properties.DeploymentConfiguration.MaximumPercent, 100);
  assert.equal(service.Properties.DeploymentConfiguration.MinimumHealthyPercent, 0);
  assert.equal(service.Properties.NetworkConfiguration.AwsvpcConfiguration.AssignPublicIp, 'DISABLED');
  const serviceSg = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroup', (res) =>
    res.Properties.GroupName === 'cdk-aws-cdk-lab-catalog-sg');
  assert.deepEqual(service.Properties.NetworkConfiguration.AwsvpcConfiguration.SecurityGroups, [
    { 'Fn::GetAtt': [serviceSg.logicalId, 'GroupId'] },
  ]);
  assert.equal(service.Properties.NetworkConfiguration.AwsvpcConfiguration.Subnets.length, 2);
  for (const subnetRef of service.Properties.NetworkConfiguration.AwsvpcConfiguration.Subnets) {
    assert.deepEqual(subnetRef, { Ref: subnetRef.Ref });
    const subnet = DEFAULT.json.Resources[subnetRef.Ref];
    assert.equal(subnet.Type, 'AWS::EC2::Subnet');
    assert.equal(tagsOf({ logicalId: subnetRef.Ref, ...subnet })['aws-cdk:subnet-type'], 'Private');
  }
  assert.deepEqual(service.Properties.Cluster, { Ref: cluster.logicalId });
  assert.deepEqual(service.Properties.TaskDefinition, { Ref: taskDefinition.logicalId });
  assert.equal(service.Properties.LoadBalancers.length, 1);
  assert.equal(service.Properties.LoadBalancers[0].ContainerName, 'catalog-service');
  assert.equal(service.Properties.LoadBalancers[0].ContainerPort, 8080);
});

test('ALB is public HTTP only for the lab with target health check /health/ready', () => {
  const alb = onlyResource(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::LoadBalancer');
  assert.equal(alb.Properties.Name, 'cdk-aws-cdk-lab-alb');
  assert.equal(alb.Properties.Scheme, 'internet-facing');
  assert.equal(alb.Properties.Type, 'application');
  const attributes = Object.fromEntries(alb.Properties.LoadBalancerAttributes.map((attribute) =>
    [attribute.Key, attribute.Value]));
  assert.equal(attributes['deletion_protection.enabled'], 'false');
  assert.equal(attributes['routing.http2.enabled'], 'true');
  assert.equal(attributes['idle_timeout.timeout_seconds'], '60');
  assert.equal(attributes['routing.http.drop_invalid_header_fields.enabled'], 'true');

  const albSg = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroup', (res) =>
    res.Properties.GroupName === 'cdk-aws-cdk-lab-alb-sg');
  assert.deepEqual(alb.Properties.SecurityGroups, [
    { 'Fn::GetAtt': [albSg.logicalId, 'GroupId'] },
  ]);
  assert.equal(alb.Properties.Subnets.length, 2);
  for (const subnetRef of alb.Properties.Subnets) {
    const subnet = DEFAULT.json.Resources[subnetRef.Ref];
    assert.equal(subnet.Type, 'AWS::EC2::Subnet');
    assert.equal(tagsOf({ logicalId: subnetRef.Ref, ...subnet })['aws-cdk:subnet-type'], 'Public');
  }

  const listener = onlyResource(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::Listener');
  assert.equal(listener.Properties.Port, 80);
  assert.equal(listener.Properties.Protocol, 'HTTP');
  assert.equal(listener.Properties.Certificates, undefined);
  assert.deepEqual(listener.Properties.LoadBalancerArn, { Ref: alb.logicalId });
  const targetGroup = onlyResource(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::TargetGroup');
  assert.equal(targetGroup.Properties.Name, 'cdk-aws-cdk-lab-catalog-tg');
  assert.equal(targetGroup.Properties.TargetType, 'ip');
  assert.equal(targetGroup.Properties.Protocol, 'HTTP');
  assert.equal(targetGroup.Properties.Port, 8080);
  assert.equal(targetGroup.Properties.HealthCheckPath, '/health/ready');
  assert.equal(targetGroup.Properties.HealthCheckProtocol, 'HTTP');
  assert.equal(targetGroup.Properties.HealthCheckIntervalSeconds, 15);
  assert.equal(targetGroup.Properties.HealthCheckTimeoutSeconds, 5);
  assert.equal(targetGroup.Properties.HealthyThresholdCount, 2);
  assert.equal(targetGroup.Properties.UnhealthyThresholdCount, 3);
  assert.deepEqual(listener.Properties.DefaultActions, [
    { TargetGroupArn: { Ref: targetGroup.logicalId }, Type: 'forward' },
  ]);
  const tgAttributes = Object.fromEntries(targetGroup.Properties.TargetGroupAttributes.map((attribute) =>
    [attribute.Key, attribute.Value]));
  assert.equal(tgAttributes['deregistration_delay.timeout_seconds'], '30');
  const service = onlyResource(DEFAULT.json, 'AWS::ECS::Service');
  assert.deepEqual(service.Properties.LoadBalancers[0].TargetGroupArn, { Ref: targetGroup.logicalId });
});

test('stack outputs expose only non-secret lab endpoints and identifiers', () => {
  const outputs = DEFAULT.json.Outputs;
  assert.deepEqual(Object.keys(outputs).sort(), [
    'AlbDnsName',
    'CatalogErrorAlarmName',
    'CatalogLogGroupName',
    'CatalogRepositoryUri',
    'CatalogTableName',
    'LabPrefix',
  ]);
  assert.equal(outputs.LabPrefix.Value, 'cdk-aws-cdk-lab');
  assert.equal(outputs.CatalogErrorAlarmName.Value, 'cdk-aws-cdk-lab-catalog-errors');
  assert.ok(!JSON.stringify(outputs).toLowerCase().includes('secret'));
  assert.ok(!JSON.stringify(outputs).toLowerCase().includes('password'));
});

test('snapshot matches committed CloudFormation template projection', () => {
  const actual = `${JSON.stringify(DEFAULT.json, null, 2)}\n`;
  if (process.env.UPDATE_SNAPSHOT === '1') {
    fs.mkdirSync(path.dirname(SNAPSHOT_PATH), { recursive: true });
    fs.writeFileSync(SNAPSHOT_PATH, actual, 'utf8');
    return;
  }
  assert.ok(fs.existsSync(SNAPSHOT_PATH), 'snapshot missing; run npm run snapshot:update');
  const expected = fs.readFileSync(SNAPSHOT_PATH, 'utf8');
  assert.equal(actual, expected);
});
````

### File 11 — `05_INFRASTRUCTURE/aws-cdk/test/__snapshots__/ecom-cdk-lab.template.snapshot.json`

GENERATED (ref 51). Committed deterministic snapshot of the 42-resource stack template (no CDKMetadata/Conditions); generated via `UPDATE_SNAPSHOT=1 npm test`, compared byte-for-byte by tests and accepted by template validator.

````json
{
  "Resources": {
    "LabVpc17F821B7": {
      "Type": "AWS::EC2::VPC",
      "Properties": {
        "CidrBlock": "10.42.0.0/16",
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
            "Value": "aws-cdk-lab"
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
            "Value": "cdk-aws-cdk-lab-vpc"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      }
    },
    "LabVpccdkawscdklabpublicSubnet1Subnet33698B58": {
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
        "CidrBlock": "10.42.0.0/24",
        "MapPublicIpOnLaunch": false,
        "Tags": [
          {
            "Key": "aws-cdk:subnet-name",
            "Value": "cdk-aws-cdk-lab-public"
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-publicSubnet1"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpccdkawscdklabpublicSubnet1RouteTableAE9A0ABD": {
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-publicSubnet1"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpccdkawscdklabpublicSubnet1RouteTableAssociationB2E27949": {
      "Type": "AWS::EC2::SubnetRouteTableAssociation",
      "Properties": {
        "RouteTableId": {
          "Ref": "LabVpccdkawscdklabpublicSubnet1RouteTableAE9A0ABD"
        },
        "SubnetId": {
          "Ref": "LabVpccdkawscdklabpublicSubnet1Subnet33698B58"
        }
      }
    },
    "LabVpccdkawscdklabpublicSubnet1DefaultRoute1977BF81": {
      "Type": "AWS::EC2::Route",
      "Properties": {
        "DestinationCidrBlock": "0.0.0.0/0",
        "GatewayId": {
          "Ref": "LabVpcIGW82336A21"
        },
        "RouteTableId": {
          "Ref": "LabVpccdkawscdklabpublicSubnet1RouteTableAE9A0ABD"
        }
      },
      "DependsOn": [
        "LabVpcVPCGW932EA6D0"
      ]
    },
    "LabVpccdkawscdklabpublicSubnet1EIP58E0B267": {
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-publicSubnet1"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      }
    },
    "LabVpccdkawscdklabpublicSubnet1NATGatewayFE0B89AE": {
      "Type": "AWS::EC2::NatGateway",
      "Properties": {
        "AllocationId": {
          "Fn::GetAtt": [
            "LabVpccdkawscdklabpublicSubnet1EIP58E0B267",
            "AllocationId"
          ]
        },
        "SubnetId": {
          "Ref": "LabVpccdkawscdklabpublicSubnet1Subnet33698B58"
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-publicSubnet1"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      },
      "DependsOn": [
        "LabVpccdkawscdklabpublicSubnet1DefaultRoute1977BF81",
        "LabVpccdkawscdklabpublicSubnet1RouteTableAssociationB2E27949"
      ]
    },
    "LabVpccdkawscdklabpublicSubnet2SubnetA5F537B2": {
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
        "CidrBlock": "10.42.1.0/24",
        "MapPublicIpOnLaunch": false,
        "Tags": [
          {
            "Key": "aws-cdk:subnet-name",
            "Value": "cdk-aws-cdk-lab-public"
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-publicSubnet2"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpccdkawscdklabpublicSubnet2RouteTable7B566C84": {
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-publicSubnet2"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpccdkawscdklabpublicSubnet2RouteTableAssociationD6DFF4E1": {
      "Type": "AWS::EC2::SubnetRouteTableAssociation",
      "Properties": {
        "RouteTableId": {
          "Ref": "LabVpccdkawscdklabpublicSubnet2RouteTable7B566C84"
        },
        "SubnetId": {
          "Ref": "LabVpccdkawscdklabpublicSubnet2SubnetA5F537B2"
        }
      }
    },
    "LabVpccdkawscdklabpublicSubnet2DefaultRouteF735FFED": {
      "Type": "AWS::EC2::Route",
      "Properties": {
        "DestinationCidrBlock": "0.0.0.0/0",
        "GatewayId": {
          "Ref": "LabVpcIGW82336A21"
        },
        "RouteTableId": {
          "Ref": "LabVpccdkawscdklabpublicSubnet2RouteTable7B566C84"
        }
      },
      "DependsOn": [
        "LabVpcVPCGW932EA6D0"
      ]
    },
    "LabVpccdkawscdklabprivateSubnet1SubnetB09495D8": {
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
        "CidrBlock": "10.42.2.0/24",
        "MapPublicIpOnLaunch": false,
        "Tags": [
          {
            "Key": "aws-cdk:subnet-name",
            "Value": "cdk-aws-cdk-lab-private"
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-privateSubnet1"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpccdkawscdklabprivateSubnet1RouteTableCCE02FDE": {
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-privateSubnet1"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpccdkawscdklabprivateSubnet1RouteTableAssociationD7C4E30A": {
      "Type": "AWS::EC2::SubnetRouteTableAssociation",
      "Properties": {
        "RouteTableId": {
          "Ref": "LabVpccdkawscdklabprivateSubnet1RouteTableCCE02FDE"
        },
        "SubnetId": {
          "Ref": "LabVpccdkawscdklabprivateSubnet1SubnetB09495D8"
        }
      }
    },
    "LabVpccdkawscdklabprivateSubnet1DefaultRouteE4397D50": {
      "Type": "AWS::EC2::Route",
      "Properties": {
        "DestinationCidrBlock": "0.0.0.0/0",
        "NatGatewayId": {
          "Ref": "LabVpccdkawscdklabpublicSubnet1NATGatewayFE0B89AE"
        },
        "RouteTableId": {
          "Ref": "LabVpccdkawscdklabprivateSubnet1RouteTableCCE02FDE"
        }
      }
    },
    "LabVpccdkawscdklabprivateSubnet2SubnetC948603D": {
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
        "CidrBlock": "10.42.3.0/24",
        "MapPublicIpOnLaunch": false,
        "Tags": [
          {
            "Key": "aws-cdk:subnet-name",
            "Value": "cdk-aws-cdk-lab-private"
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-privateSubnet2"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpccdkawscdklabprivateSubnet2RouteTable864F960E": {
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
            "Value": "aws-cdk-lab"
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
            "Value": "EcomCdkLab-aws-cdk-lab/LabVpc/cdk-aws-cdk-lab-privateSubnet2"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpccdkawscdklabprivateSubnet2RouteTableAssociation719FC2AF": {
      "Type": "AWS::EC2::SubnetRouteTableAssociation",
      "Properties": {
        "RouteTableId": {
          "Ref": "LabVpccdkawscdklabprivateSubnet2RouteTable864F960E"
        },
        "SubnetId": {
          "Ref": "LabVpccdkawscdklabprivateSubnet2SubnetC948603D"
        }
      }
    },
    "LabVpccdkawscdklabprivateSubnet2DefaultRouteC0AEBA92": {
      "Type": "AWS::EC2::Route",
      "Properties": {
        "DestinationCidrBlock": "0.0.0.0/0",
        "NatGatewayId": {
          "Ref": "LabVpccdkawscdklabpublicSubnet1NATGatewayFE0B89AE"
        },
        "RouteTableId": {
          "Ref": "LabVpccdkawscdklabprivateSubnet2RouteTable864F960E"
        }
      }
    },
    "LabVpcIGW82336A21": {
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
            "Value": "aws-cdk-lab"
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
            "Value": "cdk-aws-cdk-lab-vpc"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      }
    },
    "LabVpcVPCGW932EA6D0": {
      "Type": "AWS::EC2::VPCGatewayAttachment",
      "Properties": {
        "InternetGatewayId": {
          "Ref": "LabVpcIGW82336A21"
        },
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpcDynamoDbGatewayEndpoint69B713F8": {
      "Type": "AWS::EC2::VPCEndpoint",
      "Properties": {
        "RouteTableIds": [
          {
            "Ref": "LabVpccdkawscdklabprivateSubnet1RouteTableCCE02FDE"
          },
          {
            "Ref": "LabVpccdkawscdklabprivateSubnet2RouteTable864F960E"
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
            "Value": "aws-cdk-lab"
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
            "Value": "cdk-aws-cdk-lab-vpc"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcEndpointType": "Gateway",
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "LabVpcS3GatewayEndpoint69804721": {
      "Type": "AWS::EC2::VPCEndpoint",
      "Properties": {
        "RouteTableIds": [
          {
            "Ref": "LabVpccdkawscdklabprivateSubnet1RouteTableCCE02FDE"
          },
          {
            "Ref": "LabVpccdkawscdklabprivateSubnet2RouteTable864F960E"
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
            "Value": "aws-cdk-lab"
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
            "Value": "cdk-aws-cdk-lab-vpc"
          },
          {
            "Key": "owner",
            "Value": "course-platform"
          },
          {
            "Key": "purpose",
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcEndpointType": "Gateway",
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "AlbSecurityGroup86A59E99": {
      "Type": "AWS::EC2::SecurityGroup",
      "Properties": {
        "GroupDescription": "CDK lab ALB: public HTTP listener to the lab catalogue service only",
        "GroupName": "cdk-aws-cdk-lab-alb-sg",
        "SecurityGroupIngress": [
          {
            "CidrIp": "0.0.0.0/0",
            "Description": "Lab HTTP listener on port 80 (synthetic lab only; no TLS certificate in this minimal stack)",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "AlbSecurityGrouptoEcomCdkLabawscdklabCatalogServiceSecurityGroup245671A1808074AE5FE7": {
      "Type": "AWS::EC2::SecurityGroupEgress",
      "Properties": {
        "Description": "ALB to catalogue target only",
        "DestinationSecurityGroupId": {
          "Fn::GetAtt": [
            "CatalogServiceSecurityGroupCD8067A5",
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
    "CatalogServiceSecurityGroupCD8067A5": {
      "Type": "AWS::EC2::SecurityGroup",
      "Properties": {
        "GroupDescription": "CDK lab catalogue task: ingress only from the lab ALB; HTTPS and DNS egress only",
        "GroupName": "cdk-aws-cdk-lab-catalog-sg",
        "SecurityGroupEgress": [
          {
            "CidrIp": "0.0.0.0/0",
            "Description": "HTTPS to AWS APIs through the lab NAT gateway / gateway endpoints",
            "FromPort": 443,
            "IpProtocol": "tcp",
            "ToPort": 443
          },
          {
            "CidrIp": "10.42.0.0/16",
            "Description": "DNS UDP to the VPC resolver",
            "FromPort": 53,
            "IpProtocol": "udp",
            "ToPort": 53
          },
          {
            "CidrIp": "10.42.0.0/16",
            "Description": "DNS TCP to the VPC resolver",
            "FromPort": 53,
            "IpProtocol": "tcp",
            "ToPort": 53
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "VpcId": {
          "Ref": "LabVpc17F821B7"
        }
      }
    },
    "CatalogServiceSecurityGroupfromEcomCdkLabawscdklabAlbSecurityGroup411DE9388080724618EA": {
      "Type": "AWS::EC2::SecurityGroupIngress",
      "Properties": {
        "Description": "Catalogue traffic from the lab ALB only",
        "FromPort": 8080,
        "GroupId": {
          "Fn::GetAtt": [
            "CatalogServiceSecurityGroupCD8067A5",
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
    },
    "CatalogRepositoryB6B9933B": {
      "Type": "AWS::ECR::Repository",
      "Properties": {
        "EmptyOnDelete": true,
        "ImageScanningConfiguration": {
          "ScanOnPush": true
        },
        "ImageTagMutability": "IMMUTABLE",
        "LifecyclePolicy": {
          "LifecyclePolicyText": "{\"rules\":[{\"rulePriority\":1,\"description\":\"Expire untagged images after seven days\",\"selection\":{\"tagStatus\":\"untagged\",\"countType\":\"sinceImagePushed\",\"countNumber\":7,\"countUnit\":\"days\"},\"action\":{\"type\":\"expire\"}},{\"rulePriority\":2,\"description\":\"Retain only the five most recent images\",\"selection\":{\"tagStatus\":\"any\",\"countType\":\"imageCountMoreThan\",\"countNumber\":5},\"action\":{\"type\":\"expire\"}}]}"
        },
        "RepositoryName": "cdk-aws-cdk-lab-catalog",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      },
      "UpdateReplacePolicy": "Delete",
      "DeletionPolicy": "Delete"
    },
    "CatalogLogGroupB739A745": {
      "Type": "AWS::Logs::LogGroup",
      "Properties": {
        "LogGroupName": "/aws/ecs/cdk-aws-cdk-lab/catalog-service",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      },
      "UpdateReplacePolicy": "Delete",
      "DeletionPolicy": "Delete"
    },
    "CatalogErrorMetricFilterB497A3B4": {
      "Type": "AWS::Logs::MetricFilter",
      "Properties": {
        "FilterPattern": "ERROR",
        "LogGroupName": {
          "Ref": "CatalogLogGroupB739A745"
        },
        "MetricTransformations": [
          {
            "DefaultValue": 0,
            "MetricName": "catalog-service-errors",
            "MetricNamespace": "Ecommerce/Logs",
            "MetricValue": "1",
            "Unit": "Count"
          }
        ]
      }
    },
    "CatalogErrorAlarmCB37644D": {
      "Type": "AWS::CloudWatch::Alarm",
      "Properties": {
        "AlarmDescription": "CDK lab catalogue task logged ERROR lines; inspect the lab log group (no notification topic exists in this minimal stack)",
        "AlarmName": "cdk-aws-cdk-lab-catalog-errors",
        "ComparisonOperator": "GreaterThanOrEqualToThreshold",
        "EvaluationPeriods": 1,
        "MetricName": "catalog-service-errors",
        "Namespace": "Ecommerce/Logs",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "Threshold": 1,
        "TreatMissingData": "notBreaching"
      }
    },
    "CatalogTableF8EA09BD": {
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
        "TableName": "cdk-aws-cdk-lab-catalog-table",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      },
      "UpdateReplacePolicy": "Delete",
      "DeletionPolicy": "Delete"
    },
    "CatalogExecutionRole5DAE8D41": {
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
        "Description": "CDK lab catalogue task execution role: pull image from the lab ECR repo and write lab logs only",
        "RoleName": "cdk-aws-cdk-lab-catalog-execution-role",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      }
    },
    "CatalogExecutionRoleDefaultPolicy30D93D1A": {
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
                "Fn::GetAtt": [
                  "CatalogRepositoryB6B9933B",
                  "Arn"
                ]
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
                  "CatalogLogGroupB739A745",
                  "Arn"
                ]
              }
            }
          ],
          "Version": "2012-10-17"
        },
        "PolicyName": "CatalogExecutionRoleDefaultPolicy30D93D1A",
        "Roles": [
          {
            "Ref": "CatalogExecutionRole5DAE8D41"
          }
        ]
      }
    },
    "CatalogTaskRole559CC3F6": {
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
        "Description": "CDK lab catalogue task role: DynamoDB access to the lab catalogue table and its GSI only",
        "Policies": [
          {
            "PolicyDocument": {
              "Statement": [
                {
                  "Action": [
                    "dynamodb:GetItem",
                    "dynamodb:PutItem",
                    "dynamodb:UpdateItem",
                    "dynamodb:DeleteItem",
                    "dynamodb:Query",
                    "dynamodb:Scan",
                    "dynamodb:ConditionCheckItem",
                    "dynamodb:TransactWriteItems",
                    "dynamodb:TransactGetItems",
                    "dynamodb:DescribeTable"
                  ],
                  "Effect": "Allow",
                  "Resource": [
                    {
                      "Fn::GetAtt": [
                        "CatalogTableF8EA09BD",
                        "Arn"
                      ]
                    },
                    {
                      "Fn::Join": [
                        "",
                        [
                          {
                            "Fn::GetAtt": [
                              "CatalogTableF8EA09BD",
                              "Arn"
                            ]
                          },
                          "/index/*"
                        ]
                      ]
                    }
                  ],
                  "Sid": "CatalogDynamoDbAccess"
                }
              ],
              "Version": "2012-10-17"
            },
            "PolicyName": "CatalogDynamoDbAccess"
          }
        ],
        "RoleName": "cdk-aws-cdk-lab-catalog-task-role",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      }
    },
    "LabClusterA4B25836": {
      "Type": "AWS::ECS::Cluster",
      "Properties": {
        "ClusterName": "cdk-aws-cdk-lab-cluster",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      }
    },
    "LabCluster09270888": {
      "Type": "AWS::ECS::ClusterCapacityProviderAssociations",
      "Properties": {
        "CapacityProviders": [
          "FARGATE",
          "FARGATE_SPOT"
        ],
        "Cluster": {
          "Ref": "LabClusterA4B25836"
        },
        "DefaultCapacityProviderStrategy": []
      }
    },
    "CatalogTaskDefinitionAA191C7E": {
      "Type": "AWS::ECS::TaskDefinition",
      "Properties": {
        "ContainerDefinitions": [
          {
            "Environment": [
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
                "Name": "CATALOG_TABLE_NAME",
                "Value": {
                  "Ref": "CatalogTableF8EA09BD"
                }
              },
              {
                "Name": "CATALOG_AUTO_CREATE_TABLE",
                "Value": "false"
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
                            "Fn::GetAtt": [
                              "CatalogRepositoryB6B9933B",
                              "Arn"
                            ]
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
                            "Fn::GetAtt": [
                              "CatalogRepositoryB6B9933B",
                              "Arn"
                            ]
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
                    "Ref": "CatalogRepositoryB6B9933B"
                  },
                  ":latest"
                ]
              ]
            },
            "LogConfiguration": {
              "LogDriver": "awslogs",
              "Options": {
                "awslogs-group": {
                  "Ref": "CatalogLogGroupB739A745"
                },
                "awslogs-stream-prefix": "catalog",
                "awslogs-region": {
                  "Ref": "AWS::Region"
                },
                "mode": "non-blocking",
                "max-buffer-size": "26214400b"
              }
            },
            "Name": "catalog-service",
            "PortMappings": [
              {
                "ContainerPort": 8080,
                "Protocol": "tcp"
              }
            ],
            "StopTimeout": 30,
            "User": "10001"
          }
        ],
        "Cpu": "512",
        "ExecutionRoleArn": {
          "Fn::GetAtt": [
            "CatalogExecutionRole5DAE8D41",
            "Arn"
          ]
        },
        "Family": "cdk-aws-cdk-lab-catalog",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "TaskRoleArn": {
          "Fn::GetAtt": [
            "CatalogTaskRole559CC3F6",
            "Arn"
          ]
        }
      }
    },
    "CatalogServiceD9F8E450": {
      "Type": "AWS::ECS::Service",
      "Properties": {
        "Cluster": {
          "Ref": "LabClusterA4B25836"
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
        "EnableECSManagedTags": true,
        "EnableExecuteCommand": false,
        "HealthCheckGracePeriodSeconds": 60,
        "LaunchType": "FARGATE",
        "LoadBalancers": [
          {
            "ContainerName": "catalog-service",
            "ContainerPort": 8080,
            "TargetGroupArn": {
              "Ref": "CatalogAlbHttpListenerCatalogTargetsGroupC850AA5E"
            }
          }
        ],
        "NetworkConfiguration": {
          "AwsvpcConfiguration": {
            "AssignPublicIp": "DISABLED",
            "SecurityGroups": [
              {
                "Fn::GetAtt": [
                  "CatalogServiceSecurityGroupCD8067A5",
                  "GroupId"
                ]
              }
            ],
            "Subnets": [
              {
                "Ref": "LabVpccdkawscdklabprivateSubnet1SubnetB09495D8"
              },
              {
                "Ref": "LabVpccdkawscdklabprivateSubnet2SubnetC948603D"
              }
            ]
          }
        },
        "PropagateTags": "SERVICE",
        "ServiceName": "cdk-aws-cdk-lab-catalog-service",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "TaskDefinition": {
          "Ref": "CatalogTaskDefinitionAA191C7E"
        }
      },
      "DependsOn": [
        "CatalogAlbHttpListenerCatalogTargetsGroupC850AA5E",
        "CatalogAlbHttpListenerBB93436B",
        "CatalogTaskRole559CC3F6"
      ]
    },
    "CatalogAlbFF0487BE": {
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
        "Name": "cdk-aws-cdk-lab-alb",
        "Scheme": "internet-facing",
        "SecurityGroups": [
          {
            "Fn::GetAtt": [
              "AlbSecurityGroup86A59E99",
              "GroupId"
            ]
          }
        ],
        "Subnets": [
          {
            "Ref": "LabVpccdkawscdklabpublicSubnet1Subnet33698B58"
          },
          {
            "Ref": "LabVpccdkawscdklabpublicSubnet2SubnetA5F537B2"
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ],
        "Type": "application"
      },
      "DependsOn": [
        "LabVpccdkawscdklabpublicSubnet1DefaultRoute1977BF81",
        "LabVpccdkawscdklabpublicSubnet1RouteTableAssociationB2E27949",
        "LabVpccdkawscdklabpublicSubnet2DefaultRouteF735FFED",
        "LabVpccdkawscdklabpublicSubnet2RouteTableAssociationD6DFF4E1"
      ]
    },
    "CatalogAlbHttpListenerBB93436B": {
      "Type": "AWS::ElasticLoadBalancingV2::Listener",
      "Properties": {
        "DefaultActions": [
          {
            "TargetGroupArn": {
              "Ref": "CatalogAlbHttpListenerCatalogTargetsGroupC850AA5E"
            },
            "Type": "forward"
          }
        ],
        "LoadBalancerArn": {
          "Ref": "CatalogAlbFF0487BE"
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
          }
        ]
      }
    },
    "CatalogAlbHttpListenerCatalogTargetsGroupC850AA5E": {
      "Type": "AWS::ElasticLoadBalancingV2::TargetGroup",
      "Properties": {
        "HealthCheckIntervalSeconds": 15,
        "HealthCheckPath": "/health/ready",
        "HealthCheckProtocol": "HTTP",
        "HealthCheckTimeoutSeconds": 5,
        "HealthyThresholdCount": 2,
        "Name": "cdk-aws-cdk-lab-catalog-tg",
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
            "Value": "aws-cdk-lab"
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
            "Value": "ecommerce-platform-aws-cdk-lab"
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
          "Ref": "LabVpc17F821B7"
        }
      }
    }
  },
  "Outputs": {
    "LabPrefix": {
      "Description": "Ownership prefix for every resource in this isolated CDK lab stack",
      "Value": "cdk-aws-cdk-lab"
    },
    "AlbDnsName": {
      "Description": "Public DNS name of the lab ALB (HTTP only; synthetic lab)",
      "Value": {
        "Fn::GetAtt": [
          "CatalogAlbFF0487BE",
          "DNSName"
        ]
      }
    },
    "CatalogRepositoryUri": {
      "Description": "ECR repository URI for the catalogue image",
      "Value": {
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
                      "Fn::GetAtt": [
                        "CatalogRepositoryB6B9933B",
                        "Arn"
                      ]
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
                      "Fn::GetAtt": [
                        "CatalogRepositoryB6B9933B",
                        "Arn"
                      ]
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
              "Ref": "CatalogRepositoryB6B9933B"
            }
          ]
        ]
      }
    },
    "CatalogTableName": {
      "Description": "DynamoDB catalogue table owned by this CDK lab stack",
      "Value": {
        "Ref": "CatalogTableF8EA09BD"
      }
    },
    "CatalogLogGroupName": {
      "Description": "CloudWatch log group for the lab catalogue task",
      "Value": {
        "Ref": "CatalogLogGroupB739A745"
      }
    },
    "CatalogErrorAlarmName": {
      "Description": "CloudWatch alarm name for catalogue ERROR log lines",
      "Value": "cdk-aws-cdk-lab-catalog-errors"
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
````

### File 12 — `05_INFRASTRUCTURE/aws-cdk/scripts/validate_template.py`

NEW (ref 51). Static synthesized-template guardrail: top-level inventory/counts, no Terraform/shared/external resources, tags/names, VPC/subnets/routes/endpoints, exact SG rules, ECR/DynamoDB/logs/alarm, IAM scope/wildcard exception, ECS/ALB config, outputs and reference integrity; supports documented override env values.

````python
#!/usr/bin/env python3
"""Static guardrails for the synthesized ADR-0010 isolated CDK lab template.

This script does not contact AWS. It validates the CloudFormation template
produced by `cdk synth --output <temp dir>` against the lab's ownership,
naming, tagging, network, IAM and teardown boundaries.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

PREFIX = "cdk-aws-cdk-lab"
STACK = "EcomCdkLab-aws-cdk-lab"
VPC_CIDR = "10.42.0.0/16"
DEFAULT_ISSUER = "https://issuer.invalid/realms/ecommerce"
DEFAULT_IMAGE_TAG = "latest"
REQUIRED_TAGS = {
    "env": "aws-cdk-lab",
    "owner": "course-platform",
    "purpose": "ecommerce-platform-aws-cdk-lab",
    "expiry": "2026-12-31",
    "iac-owner": "cdk",
    "data-class": "synthetic",
    "cost-center": "ecom-course",
}
EXPECTED_COUNTS = {
    "AWS::CloudWatch::Alarm": 1,
    "AWS::DynamoDB::Table": 1,
    "AWS::EC2::EIP": 1,
    "AWS::EC2::InternetGateway": 1,
    "AWS::EC2::NatGateway": 1,
    "AWS::EC2::Route": 4,
    "AWS::EC2::RouteTable": 4,
    "AWS::EC2::SecurityGroup": 2,
    "AWS::EC2::SecurityGroupEgress": 1,
    "AWS::EC2::SecurityGroupIngress": 1,
    "AWS::EC2::Subnet": 4,
    "AWS::EC2::SubnetRouteTableAssociation": 4,
    "AWS::EC2::VPC": 1,
    "AWS::EC2::VPCEndpoint": 2,
    "AWS::EC2::VPCGatewayAttachment": 1,
    "AWS::ECR::Repository": 1,
    "AWS::ECS::Cluster": 1,
    "AWS::ECS::ClusterCapacityProviderAssociations": 1,
    "AWS::ECS::Service": 1,
    "AWS::ECS::TaskDefinition": 1,
    "AWS::ElasticLoadBalancingV2::Listener": 1,
    "AWS::ElasticLoadBalancingV2::LoadBalancer": 1,
    "AWS::ElasticLoadBalancingV2::TargetGroup": 1,
    "AWS::IAM::Policy": 1,
    "AWS::IAM::Role": 2,
    "AWS::Logs::LogGroup": 1,
    "AWS::Logs::MetricFilter": 1,
}
TAGGABLE_TYPES = {
    "AWS::CloudWatch::Alarm",
    "AWS::DynamoDB::Table",
    "AWS::EC2::EIP",
    "AWS::EC2::InternetGateway",
    "AWS::EC2::NatGateway",
    "AWS::EC2::RouteTable",
    "AWS::EC2::SecurityGroup",
    "AWS::EC2::Subnet",
    "AWS::EC2::VPC",
    "AWS::EC2::VPCEndpoint",
    "AWS::ECR::Repository",
    "AWS::ECS::Cluster",
    "AWS::ECS::Service",
    "AWS::ECS::TaskDefinition",
    "AWS::ElasticLoadBalancingV2::Listener",
    "AWS::ElasticLoadBalancingV2::LoadBalancer",
    "AWS::ElasticLoadBalancingV2::TargetGroup",
    "AWS::IAM::Role",
    "AWS::Logs::LogGroup",
}
FORBIDDEN_TYPES = {
    "AWS::ApiGateway::RestApi",
    "AWS::ApiGatewayV2::Api",
    "AWS::CloudFormation::Stack",
    "AWS::CloudMap::Namespace",
    "AWS::KMS::Key",
    "AWS::MSK::Cluster",
    "AWS::RDS::DBInstance",
    "AWS::S3::Bucket",
    "AWS::SecretsManager::Secret",
    "AWS::ServiceDiscovery::PrivateDnsNamespace",
    "AWS::SNS::Topic",
    "AWS::SQS::Queue",
    "AWS::XRay::Group",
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


def of_type(template: dict, resource_type: str) -> list[tuple[str, dict]]:
    return [
        (logical_id, resource)
        for logical_id, resource in template["Resources"].items()
        if resource["Type"] == resource_type
    ]


def exactly_one(template: dict, resource_type: str, predicate=None) -> tuple[str, dict]:
    matches = [
        (logical_id, resource)
        for logical_id, resource in of_type(template, resource_type)
        if predicate is None or predicate(logical_id, resource)
    ]
    check(len(matches) == 1, f"expected exactly one {resource_type}, found {len(matches)}")
    if not matches:
        return "", {"Type": resource_type, "Properties": {}}
    return matches[0]


def props(resource: dict) -> dict:
    return resource.get("Properties", {})


def tags_of(resource: dict) -> dict[str, str]:
    raw_tags = props(resource).get("Tags", [])
    return {tag["Key"]: tag["Value"] for tag in raw_tags if isinstance(tag, dict)}


def getatt_value(value) -> tuple[str, str] | None:
    if (
        isinstance(value, dict)
        and isinstance(value.get("Fn::GetAtt"), list)
        and len(value["Fn::GetAtt"]) == 2
    ):
        return value["Fn::GetAtt"][0], value["Fn::GetAtt"][1]
    return None


def ref_value(value) -> str | None:
    if isinstance(value, dict) and isinstance(value.get("Ref"), str):
        return value["Ref"]
    return None


def as_list(value) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def collect_policy_statements(role: dict) -> list[dict]:
    statements: list[dict] = []
    for policy in props(role).get("Policies", []):
        statements.extend(policy.get("PolicyDocument", {}).get("Statement", []))
    return statements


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


def validate_top_level(raw: str, template: dict) -> None:
    check(
        set(template.keys()) == {"Resources", "Outputs", "Parameters", "Rules"},
        f"unexpected top-level template keys: {sorted(template.keys())}",
    )
    check(
        set(template.get("Parameters", {}).keys()) == {"BootstrapVersion"},
        "only the CDK BootstrapVersion parameter is allowed",
    )
    check(
        set(template.get("Rules", {}).keys()) == {"CheckBootstrapVersion"},
        "only the CDK bootstrap version rule is allowed",
    )
    check("AWS::CDK::Metadata" not in {r["Type"] for r in template["Resources"].values()}, "unexpected CDK metadata resource")
    check(len(template["Resources"]) == sum(EXPECTED_COUNTS.values()), "unexpected total resource count")
    check(
        len(template["Resources"]) == 42,
        "resource count must remain 42 for the minimal ADR-0010 lab",
    )

    forbidden_literals = [
        "tf-",
        "10.20.",
        '"terraform"',
        "iac-owner\": \"terraform",
        "secretsmanager",
        "Kafka::Cluster",
        "MSK::Cluster",
        "confluent",
        "Confluent",
        "nonprod-",
        "shared-vpc",
    ]
    for literal in forbidden_literals:
        check(literal not in raw, f"template contains forbidden Terraform/shared/external literal: {literal}")

    for pattern, label in [
        (r"AKIA[0-9A-Z]{16}", "AWS access key id"),
        (r"aws_secret_access_key", "AWS secret access key marker"),
        (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key material"),
        (r"ghp_[A-Za-z0-9]{20,}", "GitHub token"),
    ]:
        check(re.search(pattern, raw) is None, f"template contains {label}")


def validate_resource_inventory(template: dict) -> None:
    actual_counts: dict[str, int] = {}
    for resource in template["Resources"].values():
        actual_counts[resource["Type"]] = actual_counts.get(resource["Type"], 0) + 1
    check(
        actual_counts == EXPECTED_COUNTS,
        f"resource inventory differs from ADR-0010 minimal lab: {actual_counts}",
    )
    actual_types = set(actual_counts)
    check(
        actual_types.isdisjoint(FORBIDDEN_TYPES),
        f"forbidden resources present: {sorted(actual_types & FORBIDDEN_TYPES)}",
    )
    check(
        actual_types == set(EXPECTED_COUNTS),
        f"unexpected resource types present: {sorted(actual_types - set(EXPECTED_COUNTS))}",
    )


def validate_tags(template: dict, expected_tags: dict[str, str]) -> None:
    for logical_id, resource in template["Resources"].items():
        resource_type = resource["Type"]
        if resource_type not in TAGGABLE_TYPES:
            continue
        actual_tags = tags_of(resource)
        for key, value in expected_tags.items():
            check(
                actual_tags.get(key) == value,
                f"{logical_id}: tag {key} must be {value!r}, got {actual_tags.get(key)!r}",
            )
        check(
            all(actual_tags.get(key) == value for key, value in expected_tags.items()),
            f"{logical_id}: incomplete required tag set",
        )


def validate_named_resources(template: dict) -> None:
    expected = {
        "AWS::EC2::SecurityGroup": {
            "cdk-aws-cdk-lab-alb-sg",
            "cdk-aws-cdk-lab-catalog-sg",
        },
        "AWS::ECR::Repository": {"cdk-aws-cdk-lab-catalog"},
        "AWS::Logs::LogGroup": {"/aws/ecs/cdk-aws-cdk-lab/catalog-service"},
        "AWS::DynamoDB::Table": {"cdk-aws-cdk-lab-catalog-table"},
        "AWS::IAM::Role": {
            "cdk-aws-cdk-lab-catalog-execution-role",
            "cdk-aws-cdk-lab-catalog-task-role",
        },
        "AWS::ECS::Cluster": {"cdk-aws-cdk-lab-cluster"},
        "AWS::ECS::TaskDefinition": {"cdk-aws-cdk-lab-catalog"},
        "AWS::ECS::Service": {"cdk-aws-cdk-lab-catalog-service"},
        "AWS::ElasticLoadBalancingV2::LoadBalancer": {"cdk-aws-cdk-lab-alb"},
        "AWS::ElasticLoadBalancingV2::TargetGroup": {"cdk-aws-cdk-lab-catalog-tg"},
        "AWS::CloudWatch::Alarm": {"cdk-aws-cdk-lab-catalog-errors"},
    }
    for resource_type, expected_names in expected.items():
        actual_names = set()
        for logical_id, resource in of_type(template, resource_type):
            properties = props(resource)
            name = (
                properties.get("GroupName")
                or properties.get("RepositoryName")
                or properties.get("LogGroupName")
                or properties.get("TableName")
                or properties.get("RoleName")
                or properties.get("ClusterName")
                or properties.get("Family")
                or properties.get("ServiceName")
                or properties.get("Name")
                or properties.get("AlarmName")
            )
            actual_names.add(name)
            check(
                isinstance(name, str) and PREFIX in name,
                f"{logical_id}: resource name {name!r} lacks ownership prefix {PREFIX}",
            )
        check(
            actual_names == expected_names,
            f"{resource_type} names {sorted(str(n) for n in actual_names)} != {sorted(expected_names)}",
        )

    vpc_id, vpc = exactly_one(template, "AWS::EC2::VPC")
    check(tags_of(vpc).get("Name") == f"{PREFIX}-vpc", "VPC Name tag must be cdk-aws-cdk-lab-vpc")


def validate_network(template: dict) -> None:
    vpc_id, vpc = exactly_one(template, "AWS::EC2::VPC")
    check(props(vpc).get("CidrBlock") == VPC_CIDR, "VPC CIDR must be 10.42.0.0/16")
    check(props(vpc).get("EnableDnsHostnames") is True, "VPC DNS hostnames must be enabled")
    check(props(vpc).get("EnableDnsSupport") is True, "VPC DNS support must be enabled")

    public_subnets = []
    private_subnets = []
    for logical_id, subnet in of_type(template, "AWS::EC2::Subnet"):
        properties = props(subnet)
        check(
            isinstance(properties.get("CidrBlock"), str)
            and properties["CidrBlock"].startswith("10.42."),
            f"{logical_id}: subnet CIDR outside 10.42.0.0/16",
        )
        check(
            properties.get("MapPublicIpOnLaunch") is False,
            f"{logical_id}: public IP auto-assignment must be disabled",
        )
        availability_zone = properties.get("AvailabilityZone")
        selected_az = (
            availability_zone.get("Fn::Select", [None])[0]
            if isinstance(availability_zone, dict)
            else None
        )
        check(
            selected_az in (0, 1),
            f"{logical_id}: subnet must span one of the two selected AZs",
        )
        subnet_type = tags_of(subnet).get("aws-cdk:subnet-type")
        if subnet_type == "Public":
            public_subnets.append(logical_id)
        elif subnet_type == "Private":
            private_subnets.append(logical_id)
        else:
            errors.append(f"{logical_id}: unknown subnet type {subnet_type!r}")
        check(
            tags_of(subnet).get("aws-cdk:subnet-name") in {f"{PREFIX}-public", f"{PREFIX}-private"},
            f"{logical_id}: subnet name tag lacks ownership prefix",
        )
    check(len(public_subnets) == 2, "expected 2 public subnets")
    check(len(private_subnets) == 2, "expected 2 private subnets")
    public_azs = {
        props(template["Resources"][lid]).get("AvailabilityZone", {}).get("Fn::Select", [None])[0]
        for lid in public_subnets
    }
    private_azs = {
        props(template["Resources"][lid]).get("AvailabilityZone", {}).get("Fn::Select", [None])[0]
        for lid in private_subnets
    }
    check(public_azs == {0, 1}, "public subnets must cover both AZs")
    check(private_azs == {0, 1}, "private subnets must cover both AZs")

    check(len(of_type(template, "AWS::EC2::NatGateway")) == 1, "exactly one cost-guarded NAT gateway is required")
    check(len(of_type(template, "AWS::EC2::InternetGateway")) == 1, "one internet gateway is required")
    check(len(of_type(template, "AWS::EC2::VPCGatewayAttachment")) == 1, "one gateway attachment is required")
    routes = of_type(template, "AWS::EC2::Route")
    check(len(routes) == 4, "expected four VPC routes")
    nat_gateway_ids = {logical_id for logical_id, _ in of_type(template, "AWS::EC2::NatGateway")}
    igw_ids = {logical_id for logical_id, _ in of_type(template, "AWS::EC2::InternetGateway")}
    nat_routes = [r for _, r in routes if ref_value(props(r).get("NatGatewayId")) in nat_gateway_ids]
    igw_routes = [r for _, r in routes if ref_value(props(r).get("GatewayId")) in igw_ids]
    check(len(nat_routes) == 2, "both private subnets need a NAT default route")
    check(len(igw_routes) == 2, "both public subnets need an internet gateway route")
    check(
        all(props(route).get("DestinationCidrBlock") == "0.0.0.0/0" for _, route in routes),
        "all routes must be default routes",
    )

    endpoints = of_type(template, "AWS::EC2::VPCEndpoint")
    check(len(endpoints) == 2, "expected DynamoDB and S3 gateway endpoints")
    endpoint_services = []
    for logical_id, endpoint in endpoints:
        properties = props(endpoint)
        check(properties.get("VpcEndpointType") == "Gateway", f"{logical_id}: endpoint must be a Gateway endpoint")
        check(len(properties.get("RouteTableIds", [])) == 2, f"{logical_id}: endpoint must attach to both private route tables")
        check(ref_value(properties.get("VpcId")) == vpc_id, f"{logical_id}: endpoint VPC reference mismatch")
        endpoint_services.append(json.dumps(properties.get("ServiceName")))
    check(any(".dynamodb" in service for service in endpoint_services), "DynamoDB gateway endpoint missing")
    check(any(".s3" in service for service in endpoint_services), "S3 gateway endpoint missing")
    check(
        all("com.amazonaws." in service for service in endpoint_services),
        "gateway endpoints must use regional AWS service names",
    )

    alb_sg_id, alb_sg = exactly_one(template, "AWS::EC2::SecurityGroup", lambda _, r: props(r).get("GroupName") == f"{PREFIX}-alb-sg")
    service_sg_id, service_sg = exactly_one(template, "AWS::EC2::SecurityGroup", lambda _, r: props(r).get("GroupName") == f"{PREFIX}-catalog-sg")
    alb_props = props(alb_sg)
    service_props = props(service_sg)
    check(alb_props.get("SecurityGroupEgress") is None, "ALB security group must use the explicit egress rule only")
    alb_ingress = alb_props.get("SecurityGroupIngress", [])
    check(len(alb_ingress) == 1, "ALB security group needs exactly one ingress rule")
    if alb_ingress:
        rule = alb_ingress[0]
        check(rule.get("IpProtocol") == "tcp", "ALB ingress protocol must be tcp")
        check((rule.get("FromPort"), rule.get("ToPort")) == (80, 80), "ALB ingress must be HTTP 80 only")
        check(rule.get("CidrIp") == "0.0.0.0/0", "ALB ingress must be scoped to the documented lab public HTTP only")
        check(rule.get("CidrIpv6") is None, "IPv6 ingress is out of scope")
    check(service_props.get("SecurityGroupIngress") is None, "service security group must not define inline ingress")
    service_egress = service_props.get("SecurityGroupEgress", [])
    check(len(service_egress) == 3, "service security group needs exactly three egress rules")
    check(
        any(
            rule.get("IpProtocol") == "tcp"
            and (rule.get("FromPort"), rule.get("ToPort")) == (443, 443)
            and rule.get("CidrIp") == "0.0.0.0/0"
            for rule in service_egress
        ),
        "service needs HTTPS 443 egress for AWS APIs",
    )
    for protocol in ("udp", "tcp"):
        check(
            any(
                rule.get("IpProtocol") == protocol
                and (rule.get("FromPort"), rule.get("ToPort")) == (53, 53)
                and rule.get("CidrIp") == VPC_CIDR
                for rule in service_egress
            ),
            f"service needs {protocol.upper()} 53 egress to the VPC resolver",
        )
    for logical_id, resource in template["Resources"].items():
        properties = props(resource)
        if resource["Type"] in {"AWS::EC2::SecurityGroup", "AWS::EC2::SecurityGroupIngress", "AWS::EC2::SecurityGroupEgress"}:
            check(properties.get("IpProtocol") != "-1", f"{logical_id}: all-protocol security group rules are forbidden")

    egress_id, egress = exactly_one(template, "AWS::EC2::SecurityGroupEgress")
    check(getatt_value(props(egress).get("GroupId")) == (alb_sg_id, "GroupId"), "ALB egress must belong to the ALB security group")
    check(
        getatt_value(props(egress).get("DestinationSecurityGroupId")) == (service_sg_id, "GroupId"),
        "ALB egress must target the service security group",
    )
    check((props(egress).get("FromPort"), props(egress).get("ToPort")) == (8080, 8080), "ALB egress must be port 8080")
    check(props(egress).get("IpProtocol") == "tcp", "ALB egress protocol must be tcp")
    check(props(egress).get("CidrIp") is None, "ALB egress must not use a CIDR")

    ingress_id, ingress = exactly_one(template, "AWS::EC2::SecurityGroupIngress")
    check(getatt_value(props(ingress).get("GroupId")) == (service_sg_id, "GroupId"), "service ingress must belong to the service security group")
    check(
        getatt_value(props(ingress).get("SourceSecurityGroupId")) == (alb_sg_id, "GroupId"),
        "service ingress must come from the ALB security group only",
    )
    check((props(ingress).get("FromPort"), props(ingress).get("ToPort")) == (8080, 8080), "service ingress must be port 8080")
    check(props(ingress).get("IpProtocol") == "tcp", "service ingress protocol must be tcp")
    check(props(ingress).get("CidrIp") is None, "service ingress must not use a CIDR")


def validate_ecr_logs_alarm(template: dict) -> None:
    _, repository = exactly_one(template, "AWS::ECR::Repository")
    repository_props = props(repository)
    check(repository_props.get("ImageScanningConfiguration", {}).get("ScanOnPush") is True, "ECR scan on push must be enabled")
    check(repository_props.get("ImageTagMutability") == "IMMUTABLE", "ECR tags must be immutable")
    check(repository_props.get("EmptyOnDelete") is True, "ECR repository must use EmptyOnDelete for teardown")
    check(repository.get("DeletionPolicy") == "Delete", "ECR repository must be deletable")
    check(repository.get("UpdateReplacePolicy") == "Delete", "ECR replacement must delete")
    lifecycle = json.loads(repository_props.get("LifecyclePolicy", {}).get("LifecyclePolicyText", "{}"))
    rules = lifecycle.get("rules", [])
    check(len(rules) == 2, "ECR lifecycle needs two bounded retention rules")
    untagged = next((rule for rule in rules if rule.get("selection", {}).get("tagStatus") == "untagged"), None)
    any_tag = next((rule for rule in rules if rule.get("selection", {}).get("tagStatus") == "any"), None)
    check(untagged is not None, "ECR untagged image expiry rule missing")
    check(any_tag is not None, "ECR image-count retention rule missing")
    if untagged:
        check(
            untagged["selection"].get("countType") == "sinceImagePushed"
            and untagged["selection"].get("countNumber") == 7
            and untagged["selection"].get("countUnit") == "days",
            "ECR untagged images must expire after seven days",
        )
    if any_tag:
        check(
            any_tag["selection"].get("countType") == "imageCountMoreThan"
            and any_tag["selection"].get("countNumber") == 5,
            "ECR repository must retain at most five images",
        )
    if untagged and any_tag:
        check(untagged["rulePriority"] < any_tag["rulePriority"], "untagged expiry rule must run before count rule")

    log_group_id, log_group = exactly_one(template, "AWS::Logs::LogGroup")
    check(props(log_group).get("RetentionInDays") == 7, "log group must retain seven days")
    check(log_group.get("DeletionPolicy") == "Delete", "log group must be deletable")
    check(log_group.get("UpdateReplacePolicy") == "Delete", "log group replacement must delete")

    _, metric_filter = exactly_one(template, "AWS::Logs::MetricFilter")
    check(props(metric_filter).get("FilterPattern") == "ERROR", "metric filter must match ERROR")
    check(ref_value(props(metric_filter).get("LogGroupName")) == log_group_id, "metric filter must target the lab log group")
    transformations = props(metric_filter).get("MetricTransformations", [])
    check(len(transformations) == 1, "metric filter must emit exactly one metric")
    if transformations:
        metric = transformations[0]
        check(metric.get("MetricNamespace") == "Ecommerce/Logs", "metric namespace mismatch")
        check(metric.get("MetricName") == "catalog-service-errors", "metric name mismatch")
        check(metric.get("MetricValue") == "1", "metric value must be 1")
        check(metric.get("DefaultValue") == 0, "metric default must be 0")
        check(metric.get("Unit") == "Count", "metric unit must be Count")

    _, alarm = exactly_one(template, "AWS::CloudWatch::Alarm")
    alarm_props = props(alarm)
    check(alarm_props.get("Namespace") == "Ecommerce/Logs", "alarm namespace mismatch")
    check(alarm_props.get("MetricName") == "catalog-service-errors", "alarm metric mismatch")
    check(alarm_props.get("Statistic") == "Sum", "alarm statistic must be Sum")
    check(alarm_props.get("Period") == 300, "alarm period must be 300 seconds")
    check(alarm_props.get("EvaluationPeriods") == 1, "alarm evaluation periods must be 1")
    check(alarm_props.get("Threshold") == 1, "alarm threshold must be 1")
    check(alarm_props.get("ComparisonOperator") == "GreaterThanOrEqualToThreshold", "alarm comparison mismatch")
    check(alarm_props.get("TreatMissingData") == "notBreaching", "alarm missing data must be notBreaching")
    check(alarm_props.get("AlarmActions") is None, "minimal lab must not create alarm notification actions")
    check(alarm_props.get("OKActions") is None, "minimal lab must not create OK notification actions")
    check(alarm_props.get("InsufficientDataActions") is None, "minimal lab must not create insufficient-data actions")


def validate_dynamodb(template: dict) -> None:
    table_id, table = exactly_one(template, "AWS::DynamoDB::Table")
    properties = props(table)
    check(properties.get("BillingMode") == "PAY_PER_REQUEST", "table must use on-demand billing")
    check(properties.get("DeletionProtectionEnabled") is False, "table deletion protection must be off for teardown")
    check(table.get("DeletionPolicy") == "Delete", "table must be deletable")
    check(table.get("UpdateReplacePolicy") == "Delete", "table replacement must delete")
    check(properties.get("SSESpecification", {}).get("SSEEnabled") is True, "table encryption at rest must be enabled")
    check(
        properties.get("PointInTimeRecoverySpecification", {}).get("PointInTimeRecoveryEnabled") is True,
        "PITR must be enabled; destroy/residual check must account for backup deletion",
    )
    check(
        properties.get("StreamSpecification", {}).get("StreamViewType") == "NEW_AND_OLD_IMAGES",
        "table stream must be NEW_AND_OLD_IMAGES",
    )
    check(
        properties.get("KeySchema")
        == [
            {"AttributeName": "PK", "KeyType": "HASH"},
            {"AttributeName": "SK", "KeyType": "RANGE"},
        ],
        "table key schema must be PK/SK",
    )
    check(
        sorted(
            f"{attribute.get('AttributeName')}:{attribute.get('AttributeType')}"
            for attribute in properties.get("AttributeDefinitions", [])
        )
        == ["GSI1PK:S", "GSI1SK:S", "PK:S", "SK:S"],
        "attribute definitions must match PK, SK, GSI1PK and GSI1SK as strings",
    )
    gsis = properties.get("GlobalSecondaryIndexes", [])
    check(len(gsis) == 1, "expected exactly one GSI")
    if gsis:
        gsi = gsis[0]
        check(gsi.get("IndexName") == "GSI1", "GSI name must be GSI1")
        check(gsi.get("Projection", {}).get("ProjectionType") == "ALL", "GSI1 must project ALL")
        check(
            gsi.get("KeySchema")
            == [
                {"AttributeName": "GSI1PK", "KeyType": "HASH"},
                {"AttributeName": "GSI1SK", "KeyType": "RANGE"},
            ],
            "GSI1 key schema must be GSI1PK/GSI1SK",
        )
    check(properties.get("TableName") == f"{PREFIX}-catalog-table", "table name mismatch")
    check(table_id in template["Resources"], "table logical id missing")


def validate_iam(template: dict) -> None:
    execution_role_id, execution_role = exactly_one(
        template,
        "AWS::IAM::Role",
        lambda _, r: props(r).get("RoleName") == f"{PREFIX}-catalog-execution-role",
    )
    task_role_id, task_role = exactly_one(
        template,
        "AWS::IAM::Role",
        lambda _, r: props(r).get("RoleName") == f"{PREFIX}-catalog-task-role",
    )
    table_id, _ = exactly_one(template, "AWS::DynamoDB::Table")
    repository_id, _ = exactly_one(template, "AWS::ECR::Repository")
    log_group_id, _ = exactly_one(template, "AWS::Logs::LogGroup")

    for role_id, role in [(execution_role_id, execution_role), (task_role_id, task_role)]:
        properties = props(role)
        check(properties.get("ManagedPolicyArns") is None, f"{role_id}: managed policies are forbidden")
        assume = properties.get("AssumeRolePolicyDocument", {}).get("Statement", [])
        check(len(assume) == 1, f"{role_id}: expected exactly one trust statement")
        if assume:
            statement = assume[0]
            check(statement.get("Action") == "sts:AssumeRole", f"{role_id}: trust must be sts:AssumeRole")
            check(statement.get("Effect") == "Allow", f"{role_id}: trust effect must be Allow")
            check(
                statement.get("Principal") == {"Service": "ecs-tasks.amazonaws.com"},
                f"{role_id}: trust must be limited to ecs-tasks.amazonaws.com",
            )
            check(statement.get("Condition") is None, f"{role_id}: trust conditions not expected")

    check(len(props(execution_role).get("Policies", [])) == 0, "execution role should only carry the CDK default policy")
    task_inline = props(task_role).get("Policies", [])
    check(len(task_inline) == 1, "task role must carry exactly one inline policy")
    if task_inline:
        check(task_inline[0].get("PolicyName") == "CatalogDynamoDbAccess", "task inline policy name mismatch")
        task_statement = task_inline[0].get("PolicyDocument", {}).get("Statement", [])
        check(len(task_statement) == 1, "task inline policy must have one statement")
        if task_statement:
            statement = task_statement[0]
            check(statement.get("Sid") == "CatalogDynamoDbAccess", "task statement Sid mismatch")
            check(statement.get("Effect") == "Allow", "task statement effect must be Allow")
            actual_actions = sorted(as_list(statement.get("Action")))
            expected_task_actions = sorted(
                [
                    "dynamodb:GetItem",
                    "dynamodb:PutItem",
                    "dynamodb:UpdateItem",
                    "dynamodb:DeleteItem",
                    "dynamodb:Query",
                    "dynamodb:Scan",
                    "dynamodb:ConditionCheckItem",
                    "dynamodb:TransactWriteItems",
                    "dynamodb:TransactGetItems",
                    "dynamodb:DescribeTable",
                ]
            )
            check(actual_actions == expected_task_actions, f"task role actions mismatch: {actual_actions}")
            resources = as_list(statement.get("Resource"))
            check(len(resources) == 2, "task role must scope to table ARN and index ARN pattern")
            if len(resources) == 2:
                check(getatt_value(resources[0]) == (table_id, "Arn"), "task role table ARN mismatch")
                index_pattern = resources[1]
                check(
                    isinstance(index_pattern, dict)
                    and index_pattern.get("Fn::Join") == ["", [{"Fn::GetAtt": [table_id, "Arn"]}, "/index/*"]],
                    "task role index ARN pattern mismatch",
                )
            check(statement.get("NotAction") is None, "NotAction is forbidden")

    standalone = of_type(template, "AWS::IAM::Policy")
    check(len(standalone) == 1, "expected exactly one CDK-generated policy resource")
    policy_id, policy = standalone[0]
    check(ref_value(props(policy).get("Roles", [{}])[0]) == execution_role_id, "generated policy must attach only to execution role")
    statements = props(policy).get("PolicyDocument", {}).get("Statement", [])
    check(len(statements) == 3, "execution role policy must have three statements")
    all_actions: list[str] = []
    for statement in statements:
        check(statement.get("Effect") == "Allow", "all policy statements must be Allow")
        check(statement.get("NotAction") is None, "NotAction is forbidden")
        actions = as_list(statement.get("Action"))
        resources = as_list(statement.get("Resource"))
        all_actions.extend(actions)
        for action in actions:
            check(
                isinstance(action, str) and "*" not in action and "?" not in action,
                f"wildcard IAM action is forbidden: {action!r}",
            )
        if "*" in resources:
            check(
                actions == ["ecr:GetAuthorizationToken"] and resources == ["*"],
                "Resource '*' is only allowed for the unavoidable ecr:GetAuthorizationToken statement",
            )
        else:
            check(len(resources) >= 1, "policy statement must have explicit resources")
            for resource in resources:
                ok = (
                    getatt_value(resource) in {(repository_id, "Arn"), (log_group_id, "Arn")}
                    or (
                        isinstance(resource, dict)
                        and resource.get("Fn::Join") == ["", [{"Fn::GetAtt": [table_id, "Arn"]}, "/index/*"]]
                    )
                )
                check(ok, f"policy statement references unexpected resource {resource!r}")
    expected_execution_actions = sorted(
        [
            "ecr:BatchCheckLayerAvailability",
            "ecr:BatchGetImage",
            "ecr:GetAuthorizationToken",
            "ecr:GetDownloadUrlForLayer",
            "logs:CreateLogStream",
            "logs:PutLogEvents",
        ]
    )
    check(
        sorted(all_actions) == expected_execution_actions,
        f"execution role actions mismatch: {sorted(all_actions)}",
    )

    statements_by_actions = {}
    for statement in statements:
        key = tuple(sorted(as_list(statement.get("Action"))))
        statements_by_actions[key] = statement
    expected_execution = {
        ("ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"),
        ("ecr:GetAuthorizationToken",),
        ("logs:CreateLogStream", "logs:PutLogEvents"),
    }
    check(set(statements_by_actions) == expected_execution, "execution role statement grouping mismatch")
    if ("ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer") in statements_by_actions:
        statement = statements_by_actions[("ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer")]
        check(as_list(statement.get("Resource")) == [{"Fn::GetAtt": [repository_id, "Arn"]}], "ECR pull actions must target the lab repository only")
    if ("ecr:GetAuthorizationToken",) in statements_by_actions:
        statement = statements_by_actions[("ecr:GetAuthorizationToken",)]
        check(statement.get("Resource") == "*", "ECR auth token statement must use Resource *")
        check(statement.get("Condition") is None, "ECR auth token statement has no condition")
    if ("logs:CreateLogStream", "logs:PutLogEvents") in statements_by_actions:
        statement = statements_by_actions[("logs:CreateLogStream", "logs:PutLogEvents")]
        check(as_list(statement.get("Resource")) == [{"Fn::GetAtt": [log_group_id, "Arn"]}], "log actions must target the lab log group only")


def validate_ecs_alb(template: dict, image_tag: str, desired_count: int, issuer_uri: str) -> None:
    vpc_id, _ = exactly_one(template, "AWS::EC2::VPC")
    table_id, _ = exactly_one(template, "AWS::DynamoDB::Table")
    repository_id, _ = exactly_one(template, "AWS::ECR::Repository")
    log_group_id, _ = exactly_one(template, "AWS::Logs::LogGroup")
    execution_role_id, _ = exactly_one(template, "AWS::IAM::Role", lambda _, r: props(r).get("RoleName") == f"{PREFIX}-catalog-execution-role")
    task_role_id, _ = exactly_one(template, "AWS::IAM::Role", lambda _, r: props(r).get("RoleName") == f"{PREFIX}-catalog-task-role")
    alb_sg_id, _ = exactly_one(template, "AWS::EC2::SecurityGroup", lambda _, r: props(r).get("GroupName") == f"{PREFIX}-alb-sg")
    service_sg_id, _ = exactly_one(template, "AWS::EC2::SecurityGroup", lambda _, r: props(r).get("GroupName") == f"{PREFIX}-catalog-sg")

    cluster_id, cluster = exactly_one(template, "AWS::ECS::Cluster")
    cluster_props = props(cluster)
    check(cluster_props.get("ClusterName") == f"{PREFIX}-cluster", "cluster name mismatch")
    check(
        cluster_props.get("ClusterSettings") == [{"Name": "containerInsights", "Value": "enabled"}],
        "container insights must be enabled",
    )
    capacity_id, capacity = exactly_one(template, "AWS::ECS::ClusterCapacityProviderAssociations")
    check(props(capacity).get("CapacityProviders") == ["FARGATE", "FARGATE_SPOT"], "Fargate capacity providers mismatch")
    check(ref_value(props(capacity).get("Cluster")) == cluster_id, "capacity provider cluster mismatch")

    task_id, task_definition = exactly_one(template, "AWS::ECS::TaskDefinition")
    task_props = props(task_definition)
    check(task_props.get("Family") == f"{PREFIX}-catalog", "task family mismatch")
    check(task_props.get("Cpu") == "512", "task CPU must be 0.5 vCPU")
    check(task_props.get("Memory") == "1024", "task memory must be 1024 MiB")
    check(task_props.get("NetworkMode") == "awsvpc", "task network mode must be awsvpc")
    check(task_props.get("RequiresCompatibilities") == ["FARGATE"], "task compatibility must be FARGATE only")
    check(
        task_props.get("RuntimePlatform") == {"CpuArchitecture": "X86_64", "OperatingSystemFamily": "LINUX"},
        "runtime platform mismatch",
    )
    check(getatt_value(task_props.get("ExecutionRoleArn")) == (execution_role_id, "Arn"), "task execution role mismatch")
    check(getatt_value(task_props.get("TaskRoleArn")) == (task_role_id, "Arn"), "task role mismatch")

    containers = task_props.get("ContainerDefinitions", [])
    check(len(containers) == 1, "expected one container definition")
    container = containers[0] if containers else {}
    check(container.get("Name") == "catalog-service", "container name mismatch")
    check(container.get("Essential") is True, "container must be essential")
    check(container.get("User") == "10001", "container user must be 10001")
    check(container.get("StopTimeout") == 30, "container stop timeout must be 30 seconds")
    check(container.get("PortMappings") == [{"ContainerPort": 8080, "Protocol": "tcp"}], "container port must be 8080/tcp")
    image = container.get("Image")
    check(
        isinstance(image, dict)
        and image.get("Fn::Join", [None])[0] == ""
        and image["Fn::Join"][1][-1] == f":{image_tag}"
        and image["Fn::Join"][1][-2] == {"Ref": repository_id},
        f"container image must be the lab ECR repository at tag {image_tag}",
    )
    check(
        container.get("LogConfiguration")
        == {
            "LogDriver": "awslogs",
            "Options": {
                "awslogs-group": {"Ref": log_group_id},
                "awslogs-stream-prefix": "catalog",
                "awslogs-region": {"Ref": "AWS::Region"},
                "mode": "non-blocking",
                "max-buffer-size": "26214400b",
            },
        },
        "container logging configuration mismatch",
    )
    check(container.get("Secrets") is None, "container must not declare secrets in the minimal lab")
    environment = {entry["Name"]: entry["Value"] for entry in container.get("Environment", [])}
    expected_keys = {
        "CATALOG_AUTO_CREATE_TABLE",
        "CATALOG_DYNAMODB_ACCESS_KEY",
        "CATALOG_DYNAMODB_ENDPOINT",
        "CATALOG_DYNAMODB_REGION",
        "CATALOG_DYNAMODB_SECRET_KEY",
        "CATALOG_TABLE_NAME",
        "ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED",
        "KAFKA_BOOTSTRAP_SERVERS",
        "OAUTH_AUDIENCE",
        "OAUTH_ISSUER_URI",
    }
    check(set(environment) == expected_keys, f"container environment keys mismatch: {sorted(environment)}")
    check(environment.get("CATALOG_DYNAMODB_ENDPOINT") == " ", "DynamoDB endpoint must be a single-space override")
    check(environment.get("CATALOG_DYNAMODB_ACCESS_KEY") == " ", "DynamoDB access key must be a single-space override")
    check(environment.get("CATALOG_DYNAMODB_SECRET_KEY") == " ", "DynamoDB secret key must be a single-space override")
    check(environment.get("CATALOG_DYNAMODB_REGION") == {"Ref": "AWS::Region"}, "DynamoDB region must resolve to the stack region")
    check(environment.get("CATALOG_TABLE_NAME") == {"Ref": table_id}, "table name must resolve to the lab table")
    check(environment.get("CATALOG_AUTO_CREATE_TABLE") == "false", "table auto-create must be false")
    check(environment.get("ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED") == "false", "outbox Kafka scheduling must be disabled")
    check(environment.get("KAFKA_BOOTSTRAP_SERVERS") == "127.0.0.1:19092", "Kafka bootstrap must be a dead local placeholder")
    check(environment.get("OAUTH_AUDIENCE") == "catalog-service", "OAuth audience mismatch")
    check(environment.get("OAUTH_ISSUER_URI") == issuer_uri, f"OAuth issuer must equal {issuer_uri!r}")
    check("catalog.events.publisher.enabled" not in json.dumps(environment), "nonexistent publisher property must not be set")

    service_id, service = exactly_one(template, "AWS::ECS::Service")
    service_props = props(service)
    check(service_props.get("ServiceName") == f"{PREFIX}-catalog-service", "service name mismatch")
    check(service_props.get("LaunchType") == "FARGATE", "service launch type must be FARGATE")
    check(
        service_props.get("DesiredCount") == desired_count,
        f"service desired count must be {desired_count} (0 is only allowed for the documented ECR bootstrap deploy)",
    )
    check(service_props.get("EnableExecuteCommand") is False, "ECS Exec must be disabled")
    check(service_props.get("HealthCheckGracePeriodSeconds") == 60, "health check grace period must be 60 seconds")
    check(service_props.get("EnableECSManagedTags") is True, "ECS managed tags must be enabled")
    check(service_props.get("PropagateTags") == "SERVICE", "service tags must propagate to tasks")
    check(service_props.get("DeploymentController") == {"Type": "ECS"}, "deployment controller must be ECS")
    deployment = service_props.get("DeploymentConfiguration", {})
    check(
        deployment.get("DeploymentCircuitBreaker") == {"Enable": True, "Rollback": True},
        "deployment circuit breaker rollback must be enabled",
    )
    check(
        (deployment.get("MinimumHealthyPercent"), deployment.get("MaximumPercent")) == (0, 100),
        "single-task deployment must allow stop-then-start with 0/100",
    )
    check(ref_value(service_props.get("Cluster")) == cluster_id, "service cluster mismatch")
    check(ref_value(service_props.get("TaskDefinition")) == task_id, "service task definition mismatch")
    network = service_props.get("NetworkConfiguration", {}).get("AwsvpcConfiguration", {})
    check(network.get("AssignPublicIp") == "DISABLED", "service must not assign public IPs")
    check(network.get("SecurityGroups") == [{"Fn::GetAtt": [service_sg_id, "GroupId"]}], "service security group mismatch")
    subnets = network.get("Subnets", [])
    check(len(subnets) == 2, "service must run across both private subnets")
    for subnet_ref in subnets:
        subnet_id = ref_value(subnet_ref)
        check(subnet_id in template["Resources"], "service subnet reference missing")
        if subnet_id in template["Resources"]:
            subnet = template["Resources"][subnet_id]
            check(subnet["Type"] == "AWS::EC2::Subnet", "service network target must be a subnet")
            check(tags_of(subnet).get("aws-cdk:subnet-type") == "Private", "service subnet must be private")
            check(
                ref_value(props(subnet).get("VpcId")) == vpc_id,
                "service subnet must belong to the lab VPC",
            )
    load_balancers = service_props.get("LoadBalancers", [])
    check(len(load_balancers) == 1, "service must register with one target group")
    if load_balancers:
        check(load_balancers[0].get("ContainerName") == "catalog-service", "service target container mismatch")
        check(load_balancers[0].get("ContainerPort") == 8080, "service target port mismatch")

    alb_id, alb = exactly_one(template, "AWS::ElasticLoadBalancingV2::LoadBalancer")
    alb_props = props(alb)
    check(alb_props.get("Name") == f"{PREFIX}-alb", "ALB name mismatch")
    check(alb_props.get("Scheme") == "internet-facing", "ALB must be internet-facing for the lab")
    check(alb_props.get("Type") == "application", "LB type must be application")
    check(alb_props.get("SecurityGroups") == [{"Fn::GetAtt": [alb_sg_id, "GroupId"]}], "ALB security group mismatch")
    attributes = {attribute.get("Key"): attribute.get("Value") for attribute in alb_props.get("LoadBalancerAttributes", [])}
    check(attributes.get("deletion_protection.enabled") == "false", "ALB deletion protection must be off")
    check(attributes.get("routing.http2.enabled") == "true", "ALB HTTP/2 must be enabled")
    check(attributes.get("idle_timeout.timeout_seconds") == "60", "ALB idle timeout must be 60 seconds")
    check(attributes.get("routing.http.drop_invalid_header_fields.enabled") == "true", "ALB must drop invalid headers")
    check(alb_props.get("Subnets") and len(alb_props["Subnets"]) == 2, "ALB must use both public subnets")
    for subnet_ref in alb_props.get("Subnets", []):
        subnet_id = ref_value(subnet_ref)
        check(subnet_id in template["Resources"], "ALB subnet reference missing")
        if subnet_id in template["Resources"]:
            subnet = template["Resources"][subnet_id]
            check(tags_of(subnet).get("aws-cdk:subnet-type") == "Public", "ALB subnet must be public")
            check(
                ref_value(props(subnet).get("VpcId")) == vpc_id,
                "ALB subnet must belong to the lab VPC",
            )

    listener_id, listener = exactly_one(template, "AWS::ElasticLoadBalancingV2::Listener")
    listener_props = props(listener)
    check(listener_props.get("Port") == 80, "listener must be HTTP 80 only")
    check(listener_props.get("Protocol") == "HTTP", "listener protocol must be HTTP")
    check(listener_props.get("Certificates") is None, "minimal lab has no TLS certificate")
    check(listener_props.get("SslPolicy") is None, "minimal lab has no TLS policy")
    check(ref_value(listener_props.get("LoadBalancerArn")) == alb_id, "listener must bind the lab ALB")

    target_group_id, target_group = exactly_one(template, "AWS::ElasticLoadBalancingV2::TargetGroup")
    target_props = props(target_group)
    check(target_props.get("Name") == f"{PREFIX}-catalog-tg", "target group name mismatch")
    check(target_props.get("TargetType") == "ip", "target group type must be ip for Fargate")
    check(target_props.get("Protocol") == "HTTP", "target group protocol must be HTTP")
    check(target_props.get("Port") == 8080, "target group port must be 8080")
    check(target_props.get("HealthCheckPath") == "/health/ready", "health check path must be /health/ready")
    check(target_props.get("HealthCheckProtocol") == "HTTP", "health check protocol must be HTTP")
    check(target_props.get("HealthCheckIntervalSeconds") == 15, "health check interval must be 15 seconds")
    check(target_props.get("HealthCheckTimeoutSeconds") == 5, "health check timeout must be 5 seconds")
    check(target_props.get("HealthyThresholdCount") == 2, "healthy threshold must be 2")
    check(target_props.get("UnhealthyThresholdCount") == 3, "unhealthy threshold must be 3")
    target_attributes = {attribute.get("Key"): attribute.get("Value") for attribute in target_props.get("TargetGroupAttributes", [])}
    check(target_attributes.get("deregistration_delay.timeout_seconds") == "30", "deregistration delay must be 30 seconds")
    check(
        listener_props.get("DefaultActions") == [{"TargetGroupArn": {"Ref": target_group_id}, "Type": "forward"}],
        "listener must forward only to the lab target group",
    )
    check(
        service_props.get("LoadBalancers", [{}])[0].get("TargetGroupArn") == {"Ref": target_group_id},
        "service must register with the lab target group",
    )


def validate_outputs(raw: str, template: dict) -> None:
    outputs = template.get("Outputs", {})
    expected = {
        "LabPrefix",
        "AlbDnsName",
        "CatalogRepositoryUri",
        "CatalogTableName",
        "CatalogLogGroupName",
        "CatalogErrorAlarmName",
    }
    check(set(outputs) == expected, f"outputs mismatch: {sorted(outputs)}")
    if "LabPrefix" in outputs:
        check(outputs["LabPrefix"].get("Value") == PREFIX, "LabPrefix output mismatch")
    if "CatalogErrorAlarmName" in outputs:
        check(outputs["CatalogErrorAlarmName"].get("Value") == f"{PREFIX}-catalog-errors", "alarm output mismatch")
    serialized_outputs = json.dumps(outputs).lower()
    for word in ("secret", "password", "token", "privatekey", "accesskey"):
        check(word not in serialized_outputs, f"outputs must not expose {word}")


def validate_references(template: dict) -> None:
    check_references(template, template)


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print("usage: validate_template.py <synthesized-template.json> [expected-image-tag]", file=sys.stderr)
        return 2
    template_path = Path(sys.argv[1])
    if not template_path.is_file():
        print(f"template not found: {template_path}", file=sys.stderr)
        return 2
    image_tag = (
        sys.argv[2]
        if len(sys.argv) == 3
        else os.environ.get("CDK_CATALOG_IMAGE_TAG", DEFAULT_IMAGE_TAG).strip()
    )
    desired_count_raw = os.environ.get("CDK_LAB_DESIRED_COUNT", "1").strip()
    issuer_uri = os.environ.get("CDK_OAUTH_ISSUER_URI", DEFAULT_ISSUER).strip()
    expiry = os.environ.get("CDK_LAB_EXPIRY", REQUIRED_TAGS["expiry"]).strip()
    if not re.match(r"^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$", image_tag):
        print(f"invalid expected image tag: {image_tag!r}", file=sys.stderr)
        return 2
    if not re.match(r"^[01]$", desired_count_raw):
        print(f"invalid CDK_LAB_DESIRED_COUNT: {desired_count_raw!r}", file=sys.stderr)
        return 2
    desired_count = int(desired_count_raw)
    if not re.match(r"^https://[A-Za-z0-9.-]+(?::\d+)?(?:/.*)?$", issuer_uri) or re.search(
        r"//(localhost|127\.0\.0\.1)(?::\d+)?(?:/|$)", issuer_uri
    ):
        print(f"invalid CDK_OAUTH_ISSUER_URI: {issuer_uri!r}", file=sys.stderr)
        return 2
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", expiry):
        print(f"invalid CDK_LAB_EXPIRY: {expiry!r}", file=sys.stderr)
        return 2
    raw = template_path.read_text(encoding="utf-8")
    try:
        template = json.loads(raw)
    except json.JSONDecodeError as error:
        print(f"template is not valid JSON: {error}", file=sys.stderr)
        return 2

    expected_tags = dict(REQUIRED_TAGS)
    expected_tags["expiry"] = expiry

    validate_top_level(raw, template)
    validate_resource_inventory(template)
    validate_tags(template, expected_tags)
    validate_named_resources(template)
    validate_network(template)
    validate_ecr_logs_alarm(template)
    validate_dynamodb(template)
    validate_iam(template)
    validate_ecs_alb(template, image_tag, desired_count, issuer_uri)
    validate_outputs(raw, template)
    validate_references(template)

    if errors:
        print(f"TEMPLATE VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
        for index, error in enumerate(errors, start=1):
            print(f"  {index:02d}. {error}", file=sys.stderr)
        return 1
    print(
        "TEMPLATE VALIDATION PASSED: "
        f"{template_path.name} has {len(template['Resources'])} resources, "
        "single isolated stack, required tags, scoped SGs/IAM, bounded ECR/logs, teardown-safe data stores."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 13 — `05_INFRASTRUCTURE/aws-cdk/scripts/scan_project.py`

NEW (ref 51). Local secret/marker/suppression scan over project text files excluding dependencies, build output, `cdk.context.json` cache and itself.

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

### File 14 — `05_INFRASTRUCTURE/aws-cdk/scripts/run-local-validation.sh`

NEW (ref 51). Offline 7-step validator wrapper: offline `npm ci`, build, 12 tests/snapshot, temp-dir no-AWS `cdk synth`, template validator, project scan, reference doc validator; trap removes temp output.

````bash
#!/usr/bin/env bash
# Offline, no-AWS local validation for the isolated ADR-0010 CDK lab.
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

TMP_OUT="$(mktemp -d "${TMPDIR:-/tmp}/ecom-cdk-lab-synth.XXXXXX")"
cleanup() {
  rm -rf "$TMP_OUT"
}
trap cleanup EXIT

echo "[4/7] Synthesizing the environment-agnostic template without AWS credentials..."
env -u AWS_PROFILE -u AWS_DEFAULT_PROFILE -u AWS_SESSION_TOKEN -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY -u AWS_SECURITY_TOKEN \
  AWS_EC2_METADATA_DISABLED=true CDK_DEFAULT_ACCOUNT= CDK_DEFAULT_REGION= \
  ./node_modules/.bin/cdk synth --no-notices --output "$TMP_OUT" >/dev/null

TEMPLATE="$TMP_OUT/EcomCdkLab-aws-cdk-lab.template.json"
test -f "$TEMPLATE"

echo "[5/7] Validating the synthesized template against ADR-0010 boundaries..."
python3 scripts/validate_template.py "$TEMPLATE"

echo "[6/7] Scanning project files for secrets, markers and suppressions..."
python3 scripts/scan_project.py "$PROJECT_DIR"

echo "[7/7] Verifying reference 51 full-file sections, diagrams, turn record and map pointer..."
python3 scripts/verify_reference_51.py

echo "LOCAL VALIDATION PASSED: offline install, build, 12 tests, synth, template guardrails, project scan and reference 51 doc validation succeeded."
````

### File 15 — `05_INFRASTRUCTURE/aws-cdk/scripts/verify_reference_51.py`

NEW (ref 51). Offline doc/artifact validator: 15 exact full-file sections, 8 numbered Mermaid diagrams with high-contrast init/classDef and numbered nodes, required honest disclosures, final turn record, snapshot count, no `cdk.out` residue and map pointer to 52.

````python
#!/usr/bin/env python3
"""Offline validator for reference 51 documentation and project sections.

Checks that every documented full-file section matches the actual file exactly,
that required explanatory sections and numbered Mermaid diagrams exist, that the
turn record is preserved at the end, and that the service map points to 52.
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
    "04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"

EXPECTED_FILES = [
    "05_INFRASTRUCTURE/aws-cdk/.gitignore",
    "05_INFRASTRUCTURE/aws-cdk/package.json",
    "05_INFRASTRUCTURE/aws-cdk/package-lock.json",
    "05_INFRASTRUCTURE/aws-cdk/tsconfig.json",
    "05_INFRASTRUCTURE/aws-cdk/cdk.json",
    "05_INFRASTRUCTURE/aws-cdk/README.md",
    "05_INFRASTRUCTURE/aws-cdk/app/main.ts",
    "05_INFRASTRUCTURE/aws-cdk/stacks/lab-config.ts",
    "05_INFRASTRUCTURE/aws-cdk/stacks/ecom-cdk-lab-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk/test/ecom-cdk-lab.test.js",
    "05_INFRASTRUCTURE/aws-cdk/test/__snapshots__/ecom-cdk-lab.template.snapshot.json",
    "05_INFRASTRUCTURE/aws-cdk/scripts/validate_template.py",
    "05_INFRASTRUCTURE/aws-cdk/scripts/scan_project.py",
    "05_INFRASTRUCTURE/aws-cdk/scripts/run-local-validation.sh",
    "05_INFRASTRUCTURE/aws-cdk/scripts/verify_reference_51.py",
]
REQUIRED_HEADINGS = [
    "# 51 — AWS CDK Isolated Lab Full Reference",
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
    print(f"REFERENCE 51 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 51\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, {len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != 8:
        errors.append(f"expected 8 Mermaid diagrams, found {len(mermaid_blocks)}")
    numbered = [int(number) for number in diagram_headings]
    if numbered != list(range(1, len(mermaid_blocks) + 1)):
        errors.append(f"Mermaid diagram headings must be numbered sequentially from 1: {numbered}")
    for index, block in enumerate(mermaid_blocks, start=1):
        if "classDef" not in block:
            errors.append(f"Mermaid diagram {index} is missing high-contrast classDef styling")
        if "%%{init:" not in block:
            errors.append(f"Mermaid diagram {index} is missing the high-contrast init theme")
        if not re.search(r"\bL\d+|\bD\d+|\bS\d+|\bT\d+|\bC\d+|\bR\d+|\bQ\d+", block):
            errors.append(f"Mermaid diagram {index} has no numbered nodes")

    required_disclosures = [
        "NOT EXECUTED",
        "ADR-0010",
        "ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED",
        "ecr:GetAuthorizationToken",
        "catalog.events.publisher.enabled",
        "Terraform",
        "DynamoDB",
        "residual",
    ]
    for phrase in required_disclosures:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")

    placeholder_marker = "PLACE" + "HOLDER"
    if placeholder_marker in doc:
        errors.append(f"document still contains a {placeholder_marker} marker")

    if json.loads((PROJECT_ROOT / "test/__snapshots__/ecom-cdk-lab.template.snapshot.json").read_text())["Resources"]:
        snapshot = json.loads(
            (PROJECT_ROOT / "test/__snapshots__/ecom-cdk-lab.template.snapshot.json").read_text()
        )
        if len(snapshot["Resources"]) != 42:
            errors.append("snapshot must contain 42 resources")
    if (PROJECT_ROOT / "cdk.out").exists():
        errors.append("cdk.out residue exists in project; synth must use a temp output directory")

    if not MAP_PATH.is_file():
        errors.append(f"service reference map missing: {MAP_PATH}")
    else:
        map_text = MAP_PATH.read_text(encoding="utf-8")
        row_51 = next(
            (
                line
                for line in map_text.splitlines()
                if line.startswith("| 51 |")
                and "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md" in line
            ),
            "",
        )
        if not row_51:
            errors.append("service map row 52/registry entry for reference 51 missing")
        if row_51 and ("PLANNED" in row_51 or "NOT CREATED" in row_51):
            errors.append("service map registry row 51 still marks reference 51 as planned")
        if "reference **`52`**" not in map_text and "reference `52`" not in map_text:
            errors.append("service map does not point the next numbered move at reference 52")

    if errors:
        return fail(errors)
    print(
        "REFERENCE 51 VALIDATION PASSED: "
        f"{len(sections)}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{len(mermaid_blocks)} numbered Mermaid diagrams, "
        "required ADR-0010 honesty disclosures, turn record at end, map pointer at 52."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

## Local validation commands, actual evidence, warnings and cloud-only procedures

### Pre-build checks and exact local commands

```bash
cd 05_INFRASTRUCTURE/aws-cdk
node --version
npm --version
python3 --version
test ! -d cdk.out
```

Executed on local machine: Node `v24.7.0`, npm `11.5.1`, Python 3 available, `mmdc` available at `/opt/homebrew/bin/mmdc`. No global `cdk` is required; the wrapper uses `./node_modules/.bin/cdk`.

**One-command offline validation (executed):**

```bash
cd 05_INFRASTRUCTURE/aws-cdk
npm run validate:local
```

**Equivalent individual commands (executed pieces):**

```bash
cd 05_INFRASTRUCTURE/aws-cdk
npm ci --offline --ignore-scripts --no-audit --no-fund
npm run build
node --test test/*.test.js

TMP_OUT="$(mktemp -d "${TMPDIR:-/tmp}/ecom-cdk-lab-synth.XXXXXX")"
env -u AWS_PROFILE -u AWS_DEFAULT_PROFILE -u AWS_SESSION_TOKEN \
  -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY -u AWS_SECURITY_TOKEN \
  AWS_EC2_METADATA_DISABLED=true CDK_DEFAULT_ACCOUNT= CDK_DEFAULT_REGION= \
  ./node_modules/.bin/cdk synth --no-notices --output "$TMP_OUT" >/dev/null
python3 scripts/validate_template.py "$TMP_OUT/EcomCdkLab-aws-cdk-lab.template.json"
rm -rf "$TMP_OUT"

python3 scripts/scan_project.py .
python3 scripts/verify_reference_51.py
```

If the image tag/issuer/expiry is intentionally overridden for a cloud synth, export the same `CDK_CATALOG_IMAGE_TAG`, `CDK_OAUTH_ISSUER_URI`, `CDK_LAB_EXPIRY`, `CDK_LAB_DESIRED_COUNT` values before calling `validate_template.py` (or pass the image tag as the optional second argument) so the validator checks the intended values. Local default commands use `latest`, placeholder issuer, `2026-12-31`, desired `1`.

### Executed local evidence on 2026-12-17

```bash
cd 05_INFRASTRUCTURE/aws-cdk
npm run validate:local
```

- **Offline install:** `npm ci --offline --ignore-scripts --no-audit --no-fund` succeeded: `added 27 packages`.
- **Build:** `tsc --project tsconfig.json` exit 0.
- **Tests:** `node --test test/*.test.js`: **12 tests, 12 pass, 0 fail**.
- **Synthesis:** `cdk synth --no-notices` into temp directory with AWS env unset/empty and metadata reporting disabled: exit 0; template `EcomCdkLab-aws-cdk-lab.template.json` contains **42 resources**, top-level keys `Resources`, `Outputs`, `Parameters` (`BootstrapVersion`), `Rules` (`CheckBootstrapVersion`); no `AWS::CDK::Metadata`, no `Conditions`, no `cdk.out/` residue.
- **Template validator:** `TEMPLATE VALIDATION PASSED: EcomCdkLab-aws-cdk-lab.template.json has 42 resources, single isolated stack, required tags, scoped SGs/IAM, bounded ECR/logs, teardown-safe data stores.`
- **Project scan:** `PROJECT SCAN PASSED: scanned 14 text files; no hardcoded secrets, TODO/FIXME/HACK markers or suppressions found.`
- **Reference validator:** `REFERENCE 51 VALIDATION PASSED: 15/15 exact full-file sections, 8 numbered Mermaid diagrams, required ADR-0010 honesty disclosures, turn record at end, map pointer at 52.`
- **Snapshot:** committed JSON contains 42 resources; test compares `Template.fromStack` JSON byte-for-byte; default env stack is deterministic.
- **Mermaid:** 8/8 diagrams rendered locally with `mmdc`; zero render failures.
- **Map:** row 51 marked local-created/validated (not cloud), next move 52; table-width checker reports 0 errors.
- **NOT EXECUTED:** `cdk bootstrap`, `cdk diff` against a real account, `cdk deploy`, catalogue image build/push to ECR, `aws` CLI/Console read-back, live ALB HTTP smoke, JWT-protected API smoke, CloudWatch log/alarm inspection, `cdk destroy`, independent residual check, billing verification. No AWS CLI v2 installed, no AWS credentials/account used, no cloud resource created, no cost incurred.

### Cloud-only procedure — requires separate explicit approval (NOT EXECUTED)

> **STOP:** Every command in this subsection is documentation only. Do not run without explicit human approval of AWS account, region, synthetic-data-only budget, teardown date/owner and confirmation that reference `44` approval gates/safeguards are satisfied. Never reuse Terraform `aws-dev` resources, `tf-` names or state. Never run `cdk bootstrap`/`deploy`/`destroy` automatically from a test/lab script. Never claim the steps were executed in this reference.

#### Phase 1 — approval, local artifact, bootstrap and diff (NOT EXECUTED)

```bash
cd 05_INFRASTRUCTURE/aws-cdk
export CDK_DEFAULT_ACCOUNT=<approved-account-id>
export CDK_DEFAULT_REGION=<approved-region>
export AWS_PROFILE=<approved-profile>
export CDK_LAB_ENV=aws-cdk-lab
export CDK_CATALOG_IMAGE_TAG=<unique-ecr-tag>   # e.g. 51-20261217-a
export CDK_OAUTH_ISSUER_URI=https://<approved-issuer>/realms/ecommerce
export CDK_LAB_EXPIRY=<YYYY-MM-DD-approved-teardown-date>

npm ci --offline --ignore-scripts --no-audit --no-fund
npm test
./node_modules/.bin/cdk synth --no-notices --output /tmp/ecom-cdk-lab-synth
python3 scripts/validate_template.py /tmp/ecom-cdk-lab-synth/EcomCdkLab-aws-cdk-lab.template.json "$CDK_CATALOG_IMAGE_TAG"
./node_modules/.bin/cdk bootstrap aws://$CDK_DEFAULT_ACCOUNT/$CDK_DEFAULT_REGION
./node_modules/.bin/cdk diff EcomCdkLab-aws-cdk-lab
```

- `cdk bootstrap` creates/updates the **CDK toolkit stack** (version 6 required by template rule) in the approved account/region. It is separate from Terraform state buckets/KMS and separate from `EcomCdkLab-aws-cdk-lab`; confirm no conflict with existing resources. Never bootstrap into a Terraform-owned state bucket.
- Review the diff/template before deploy: exactly one stack `EcomCdkLab-aws-cdk-lab`; all named resources `cdk-aws-cdk-lab-*`; tag `iac-owner=cdk`; no `tf-`/`iac-owner=terraform`/`10.20.*` references; no Kafka/Confluent/MSK/SNS/SQS/S3 bucket/RDS/KMS CMK/Secrets Manager/API Gateway/NLB/VPC Link/X-Ray. `cdk diff` is mandatory per ADR-0010; if first-deploy diff has no existing stack, also review the synthesized template and expected resource list explicitly.

#### Phase 2 — first deploy at desired 0, push immutable image, steady deploy (NOT EXECUTED)

```bash
cd 05_INFRASTRUCTURE/aws-cdk
# Still approved shell with exports from Phase 1.
export CDK_LAB_DESIRED_COUNT=0
./node_modules/.bin/cdk synth --no-notices --output /tmp/ecom-cdk-lab-synth-bootstrap
python3 scripts/validate_template.py /tmp/ecom-cdk-lab-synth-bootstrap/EcomCdkLab-aws-cdk-lab.template.json "$CDK_CATALOG_IMAGE_TAG"
./node_modules/.bin/cdk diff EcomCdkLab-aws-cdk-lab
./node_modules/.bin/cdk deploy EcomCdkLab-aws-cdk-lab --require-approval never

REPO_URI="$(aws cloudformation describe-stacks \
  --stack-name EcomCdkLab-aws-cdk-lab \
  --query "Stacks[0].Outputs[?OutputKey=='CatalogRepositoryUri'].OutputValue" \
  --output text)"
REGISTRY="${REPO_URI%%/*}"
aws ecr get-login-password --region "$CDK_DEFAULT_REGION" | \
  docker login --username AWS --password-stdin "$REGISTRY"
docker build \
  -t "$REPO_URI:$CDK_CATALOG_IMAGE_TAG" \
  04_APPLICATION/ecommerce-platform/services/catalog-service
docker push "$REPO_URI:$CDK_CATALOG_IMAGE_TAG"

unset CDK_LAB_DESIRED_COUNT
./node_modules/.bin/cdk synth --no-notices --output /tmp/ecom-cdk-lab-synth-steady
python3 scripts/validate_template.py /tmp/ecom-cdk-lab-synth-steady/EcomCdkLab-aws-cdk-lab.template.json "$CDK_CATALOG_IMAGE_TAG"
./node_modules/.bin/cdk diff EcomCdkLab-aws-cdk-lab
./node_modules/.bin/cdk deploy EcomCdkLab-aws-cdk-lab --require-approval never
rm -rf /tmp/ecom-cdk-lab-synth /tmp/ecom-cdk-lab-synth-bootstrap /tmp/ecom-cdk-lab-synth-steady
```

Why two deploys: CloudFormation creates the ECR repository and ECS service in the same stack. With desired count 1 before any image exists, Fargate tasks cannot pull and the service cannot stabilize. The first approved deploy uses `CDK_LAB_DESIRED_COUNT=0` **only to create empty ECR and base resources**; after the image is pushed to the immutable tag, the second deploy restores desired count 1. Rebuilds require a **new** `CDK_CATALOG_IMAGE_TAG` because ECR tags are immutable. Docker build/push is cloud-only and was not executed locally.

#### Phase 3 — live smoke, logs, alarm and resource checks (NOT EXECUTED)

```bash
ALB_DNS="$(aws cloudformation describe-stacks \
  --stack-name EcomCdkLab-aws-cdk-lab \
  --query "Stacks[0].Outputs[?OutputKey=='AlbDnsName'].OutputValue" \
  --output text)"
curl -fsS "http://$ALB_DNS/health/live"
curl -fsS "http://$ALB_DNS/health/ready"
# Readiness returns literal UP once the process responds; it is not a deep DynamoDB/Kafka proof.

aws ecs describe-services \
  --cluster cdk-aws-cdk-lab-cluster \
  --services cdk-aws-cdk-lab-catalog-service \
  --query 'services[0].{desired:desiredCount,running:runningCount,status:status,deployments:deployments}'
aws logs describe-log-streams \
  --log-group-name /aws/ecs/cdk-aws-cdk-lab/catalog-service \
  --order-by LastEventTime --descending --max-items 5
aws cloudwatch describe-alarms --alarm-names cdk-aws-cdk-lab-catalog-errors
aws ecr describe-images --repository-name cdk-aws-cdk-lab-catalog
aws cloudformation list-stack-resources --stack-name EcomCdkLab-aws-cdk-lab \
  --query 'StackResourceSummaries[].{type:ResourceType,id:LogicalResourceId,status:ResourceStatus}'
```

- JWT-protected catalogue endpoints require a real issuer/audience approved for the lab; the default `issuer.invalid` supports health/startup demonstration only. No IdP was deployed.
- Outbox rows in the lab DynamoDB table are expected; **do not claim Kafka event delivery, audit ingestion or analytics**. No Kafka/MSK/Confluent resource exists in the stack, and scheduling is disabled.
- Verify live resource tags show `iac-owner=cdk`, `env=aws-cdk-lab`, `expiry=<approved-date>`, etc.; verify no Terraform-owned resources were touched.

#### Phase 4 — destroy and independent residual check (NOT EXECUTED)

```bash
cd 05_INFRASTRUCTURE/aws-cdk
./node_modules/.bin/cdk destroy EcomCdkLab-aws-cdk-lab --force

# Independent read-only residual checks:
aws cloudformation describe-stacks --stack-name EcomCdkLab-aws-cdk-lab
aws ecr describe-repositories --repository-names cdk-aws-cdk-lab-catalog
aws dynamodb describe-table --table-name cdk-aws-cdk-lab-catalog-table
aws logs describe-log-groups --log-group-name-prefix /aws/ecs/cdk-aws-cdk-lab
aws ecs describe-clusters --clusters cdk-aws-cdk-lab-cluster --include ATTACHMENTS
aws elbv2 describe-load-balancers --names cdk-aws-cdk-lab-alb
aws ec2 describe-addresses --filters "Name=tag:iac-owner,Values=cdk"
aws iam list-roles --query "Roles[?starts_with(RoleName,'cdk-aws-cdk-lab')].RoleName"
aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE
```

- `cdk destroy EcomCdkLab-aws-cdk-lab --force` deletes only the lab stack, not Terraform resources or other CDK stacks. Confirm stack `DELETE_COMPLETE` or absence; confirm ECR repo/images gone; DynamoDB table/PITR/streams/backups gone; log group/alarm gone; ECS tasks/ENIs/cluster gone; ALB/TG/SG gone; NAT gateway/EIP/IGW/subnets/VPC gone; lab IAM roles/policy gone.
- Decide and record the `CDKToolkit` bootstrap stack retention per approved account policy; it is outside the lab stack and may remain for future CDK labs.
- Record any remaining resource owner, manual cleanup action, timestamp and cost/billing lag. Never claim zero cost before billing reflects teardown.

### Warnings — what NOT to do

- Never run cloud `cdk bootstrap`, `diff`, `deploy`, `destroy` or `docker push` without explicit account/region/budget/teardown approval; never run them automatically from tests/wrapper.
- Never point CDK at Terraform state/VPC/subnets/SGs/ECR/ALB/RDS/DynamoDB/IAM/Kafka/Confluent; never add `import`/context lookup of Terraform resources; never create resources under `tf-` names or `iac-owner=terraform`; never use env `aws-dev` in CDK.
- Never add forbidden resource types/extensions (NLB/VPC Link/API GW/SNS/SQS/S3 bucket/X-Ray/MSK/Confluent/Secrets Manager/KMS CMK/RDS/WAF/CloudFront/CloudMap) to this minimal lab and call it ADR-0010; if a future extension is approved it needs isolation design, new tests/docs and likely new ADR.
- Never hide wildcard IAM: no wildcard actions; only `ecr:GetAuthorizationToken` on `Resource:"*"` is allowed. Do not grant broad ECR/DynamoDB/Logs/KMS/S3/RDS permissions or managed policies to make deployment “easier”.
- Never remove `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false` and pretend events work; no broker exists. Never set nonexistent `catalog.events.publisher.enabled` and call it validated.
- Never use public HTTP ALB with real credentials/PII; never claim `/health/ready` proves DynamoDB/Kafka health; never confuse outbox-row persistence with delivery/audit/analytics.
- Never commit `node_modules/`, `dist/`, `cdk.out/`, `cdk.context.json`, state, credentials/tokens, SSH keys or generated reports; never use `npm install` without exact lockfile/offline validation; never add suppressions/TODO/HACK markers.
- Never treat `cdk destroy` as complete proof of zero residual resources or zero cost; always run independent residual checks and account for billing lag.

### Honest limitations / deferred items

- **No cloud execution at all:** no AWS CLI v2/credentials/account, no `cdk bootstrap/diff/deploy/destroy`, no image push, no live HTTP/JWT/logs/alarm/residual checks. Cloud procedures are documented only. Terraform cloud apply remains separately pending too.
- **Minimal ADR-0010 scope only:** one catalogue service, no IdP, no Kafka/MSK/Confluent, no event delivery/audit/analytics, no RDS/S3 buckets/SNS/SQS/API Gateway/NLB/VPC Link/X-Ray/WAF/ACM/TLS/CloudMap/ECS Exec/autoscaling/KMS CMK/access logs/SNS alarm actions. Wider multi-stack blueprint is not implemented or claimed.
- **Public HTTP-only ALB and no TLS/WAF/access logs:** synthetic lab only; production requires HTTPS/ACM/domain validation, WAF/rate limits, access logs, stronger HA/multi-NAT and monitoring.
- **Single NAT gateway and single Fargate task (0/100):** cost-guarded teaching defaults, not HA; AZ failure during lab affects tasks/NAT. State change briefly interrupts service.
- **IAM unavoidable resource wildcard:** explicit actions everywhere and only `ecr:GetAuthorizationToken` uses `Resource:"*"` due AWS API/CDK behavior; documented exception, not hidden. Terraform DynamoDB policy omits `Scan` (latent gap outside this slice).
- **Health check is shallow:** `/health/ready` returns literal `UP` once app runs; OAuth JWKS fetched lazily, placeholder issuer does not block startup but protected APIs need real issuer; no Kafka/DynamoDB health proof from ALB.
- **Teardown/backup caveats:** ECR `EmptyOnDelete` and table DESTROY are configured, but PITR/streams/EIP/NAT/logs/bootstrap toolkit/billing lag still require independent checks; no evidence of actual cloud destroy/residual.
- **Local tool output noise:** local CDK CLI prints `AI agent detected` and a feature-flags notice; these do not change synthesis/template validity. CDK CLI may inject default region env; app deliberately ignores incomplete account/region pair to preserve offline environment-agnostic synth.

## Next flow

Reference **52** (`52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md`) — environment lifecycle/teardown/restart runbook and scripts for local/disposable cloud, per-hour billable teardown and residual checks, following this isolated CDK lab (and still not a substitute for actual cloud approval evidence). Create next in strict order; do not skip ahead.

## Turn record / chat transcript (preserved at end of reference 51)

### Learner request for this turn

```text
then complete 51   one after another in all details without narrow down any . every parts and code and configuration would be complete
```

### Assistant final response for reference 51 (preserved)

```text
Reference **51** is complete as a locally validated, offline AWS CDK v2 isolated lab for ADR-0010, with all cloud CDK commands documented only and NOT executed.

**Doc:** `04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md`

### What reference 51 adds
- `05_INFRASTRUCTURE/aws-cdk/` — complete pinned CDK v2 TypeScript project:
  - `app/main.ts` + `stacks/lab-config.ts`: allowlisted env `aws-cdk-lab`, stack `EcomCdkLab-aws-cdk-lab`, prefix `cdk-aws-cdk-lab`, required 7 tags incl `iac-owner=cdk`, fail-closed validation of image tag, HTTPS non-localhost issuer, expiry and optional bootstrap desired count 0/1.
  - `stacks/ecom-cdk-lab-stack.ts`: one self-contained stack with own VPC `10.42.0.0/16` (2 AZs, public/private subnets, 1 NAT, DynamoDB+S3 gateway endpoints), 2 SGs with narrow paths, immutable/scanned/lifecycle-bounded ECR, 7-day log group + ERROR metric filter + one alarm, DynamoDB catalogue table PK/SK/GSI1/PITR/stream, ECS cluster/roles/task/service, internet-facing HTTP-only lab ALB with `/health/ready` target check, 6 outputs; 42 resources total.
  - Container env uses real blank overrides (`CATALOG_DYNAMODB_ENDPOINT/ACCESS_KEY/SECRET_KEY` single space) for regional AWS endpoint + ECS task-role default chain; `CATALOG_AUTO_CREATE_TABLE=false`; real event switch `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`; dead local `KAFKA_BOOTSTRAP_SERVERS=127.0.0.1:19092`; `OAUTH_AUDIENCE=catalog-service`.
  - IAM: two scoped roles/no managed policies; task role includes 10 real DynamoDB actions incl `Scan` and `DescribeTable`; execution role ECR pull/logs only; only unavoidable `ecr:GetAuthorizationToken` uses `Resource:"*"` (CDK `EcrImage.bind`), documented explicitly.
  - `test/ecom-cdk-lab.test.js`: 12 real Node/`aws-cdk-lib/assertions` tests + deterministic snapshot; negative config tests; snapshot 42-resource template.
  - `scripts/validate_template.py`, `scripts/scan_project.py`, `scripts/verify_reference_51.py`, `scripts/run-local-validation.sh`: offline 7-step wrapper with temp synth, ADR boundary/security/tag/IAM/network/ECS/ALB validator, secret/suppression scan and doc/diagram/turn-record/map validator.
- Doc 51 includes story analogy, ADR-0010 boundary, brutal Terraform-vs-CDK component matrix (both/separate, CDK-only tooling, Terraform-only shared platform, non-ADR wider blueprint explicitly not implemented), exact event-control correction (`catalog.events.publisher.enabled` does not exist; real switch is `ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED=false`), exact network/IAM/container/teardown details, 15 exact full-file sections, 8 numbered high-contrast Mermaid diagrams, local evidence, cloud-only two-phase bootstrap/diff/deploy/image-push/smoke/destroy/residual procedures, warnings, limitations and turn record.
- Updated `SERVICE_REFERENCE_MAP.md`: row 51 local-created/validated (not cloud), current status, log, turn record, next numbered move **52**.

### Actual local validation executed
- `npm run validate:local` exit 0:
  - offline `npm ci` added 27 packages; strict TypeScript build OK.
  - `node --test`: **12 tests, 12 pass, 0 fail**.
  - temp-dir no-AWS `cdk synth`: 42-resource template, no `cdk.out` residue, no CDKMetadata/Conditions.
  - `validate_template.py`: pass (single stack, tags, SGs, IAM wildcard exception, ECR/DynamoDB/logs/alarm/ECS/ALB, outputs, references).
  - `scan_project.py`: pass (14 text files, no secrets/markers/suppressions).
  - `verify_reference_51.py`: pass (15/15 exact full-file sections, 8 diagrams, disclosures, final turn record, map pointer 52).
  - 8/8 Mermaid diagrams rendered with `mmdc`; map table widths 0 errors.
- **NOT EXECUTED / NOT VERIFIED:** AWS CLI/Console/credentials/account, `cdk bootstrap`, cloud `cdk diff`/`deploy`/`destroy`, ECR image build/push, live ALB `/health/ready` smoke, JWT-protected API smoke, CloudWatch logs/alarm checks, independent residual inventory, billing check. No cloud resource or cost created. Cloud procedures are documented only and require separate explicit approval.

### Honest limitations
- Public HTTP-only ALB, single NAT, single task/0-100 deployment, no TLS/WAF/access logs/KMS CMK/IdP/SNS/SQS/S3 bucket/RDS/API GW/NLB/VPC Link/X-Ray/Kafka/MSK/Confluent in the minimal lab.
- Outbox rows still written but scheduling disabled: no event delivery/audit/analytics claim. Nonexistent `catalog.events.publisher.enabled` is not used or invented.
- Only unavoidable IAM `Resource:"*"` is `ecr:GetAuthorizationToken` (no wildcard actions); Terraform DynamoDB IAM lacks `Scan` (latent gap documented).
- `/health/ready` is shallow literal `UP`; placeholder OAuth issuer works for startup/health only.
- Wider CDK multi-stack blueprint is NOT implemented; Terraform owns shared resources.

### Next move
Reference **52**: environment lifecycle up/down/status/residual runbook next in strict order.
```
