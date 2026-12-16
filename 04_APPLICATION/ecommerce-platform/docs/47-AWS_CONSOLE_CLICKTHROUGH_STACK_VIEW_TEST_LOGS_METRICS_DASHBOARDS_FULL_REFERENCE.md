# 47 — AWS Console Clickthrough, Stack View, Test Logs, Metrics and Dashboards Full Reference

> **Reference order:** 47 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`
> **Service/scope:** AWS Console + read-only AWS CLI verification guide for the deployed Terraform stack from references 44/45/46, plus a local read-only verification bundle and evidence template under `platform/aws-console-verification/`.
> **Slice:** Post-deployment verification/visualization guide. It does not create infrastructure; it explains click-by-click Console navigation, equivalent read-only CLI checks, normal-vs-error states, HTTP/JWT/429 smoke checks, CloudWatch logs/metrics/alarms/dashboard and Budgets/Cost residual verification.
> **Document status:** REFERENCE CREATED — guide + local bundle created and offline-validated; **NO AWS Console click, AWS CLI call, Terraform plan/apply, curl smoke test or cloud resource verification was executed in this turn**
> **Applied in actual repository:** LOCAL DOCUMENTATION/BUNDLE YES (offline-validated); AWS STACK VERIFICATION NOT EXECUTED / NOT VERIFIED
> **Predecessor reference:** `46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md`

## Clear classification

- **IMPLEMENTED IN THIS SLICE (local documentation/bundle only):**
  - This complete AWS Console click-through + CLI verification reference covering identity/account guard, Terraform state/outputs view, VPC/subnets/route tables/security groups/NAT gateway/Elastic IP/VPC endpoints/flow logs, ECR repositories/images, ECS cluster/services/tasks/logs, ALB/target groups/target health/access logs, RDS PostgreSQL/Aurora view, DynamoDB table/GSI/streams/PITR, S3 buckets, KMS, Secrets Manager/SSM metadata, API Gateway HTTP API/VPC link/JWT authorizer/stage throttles, CloudFront/WAF/Route 53/ACM, CloudWatch Logs Insights/metrics/alarms/dashboard/SNS, X-Ray honesty check, Budgets/Cost Explorer/residual check, smoke HTTP tests (`/health`, `/health/live`, `/health/ready`, JWT negatives/positives, 429 rate-limit checks), troubleshooting normal-vs-error guide, evidence template and teardown sign-off gate.
  - `platform/aws-console-verification/README.md`: bundle instructions and safe usage.
  - `platform/aws-console-verification/evidence-template.md`: 22-area fillable PENDING evidence template with redaction rules and sign-off.
  - `platform/aws-console-verification/readonly-stack-checks.sh`: human-run account-guarded read-only AWS CLI helper; never mutates, never prints secret values.
  - `platform/aws-console-verification/validate_console_bundle.py`: offline validator (doc topics, Mermaid blocks, `bash -n`, no-mutation guard, evidence template, exact full-file sections).
- **OPTIONAL / ENVIRONMENT-DEPENDENT:** Public ALB minimal profile, full edge API Gateway/WAF/CloudFront/RDS Multi-AZ/Aurora, X-Ray traces, ELK/OpenSearch views, ACM certificate/Route 53 custom domain, Cost Explorer availability. If a feature was not enabled/deployed, mark **N/A** in evidence, not PASS-invented.
- **NOT IN THIS SLICE:** Creating/changing/deleting AWS resources, Terraform plan/apply/destroy, image push, RDS SQL writes, starting/stopping tasks, modifying alarms/budgets, enabling GuardDuty/Config, teardown execution (reference 52), load/autoscaling stress proof (reference 60), Grafana/ELK dashboard construction (reference 48), Confluent Cloud lab (reference 62), release gate (reference 56).
- **NOT IN PRODUCTION PATH / DO NOT DO:** Running any AWS CLI command without an approved SSO profile, expected 12-digit account guard, region and human approval; clicking **Delete/Terminate/Stop/Modify/Create** in Console during verification; printing secret values/tokens; committing screenshots/account IDs/tokens/PII; treating “resource missing” as pass when the feature was supposed to be deployed; claiming live verification when commands were not actually run.
- **Removed files:** None.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 47)

**Story in plain words (opening-day inspection of the guarded mall):** References 44–46 built the safe school district office, drew the mall blueprint and opened the shops. Reference 47 is **inspection day**. You walk through the mall with two clipboards: one for what you *see* in the AWS Console (clicking menus, reading green/amber/red badges) and one for what you *ask* the read-only CLI to report. You first check the front door badge (account/SSO identity), then the architect’s fireproof plan cabinet (Terraform state in S3 + KMS), then the fences and gates (VPC, subnets, route tables, security groups, NAT, Elastic IPs, VPC endpoints), then the locked parcel warehouses (ECR images), then the shops and workers (ECS services/tasks/logs), then the private reception desk and target health board (ALB/target groups/target health/access logs), then the inventory rooms (RDS PostgreSQL, DynamoDB table/GSI/streams, S3 buckets), then the key safes and secret cupboards (KMS, Secrets Manager metadata only), then the airport checkpoint (API Gateway/JWT/WAF/CloudFront/ACM/Route 53), then the CCTV room (CloudWatch Logs Insights, metrics, alarms, dashboard, SNS, X-Ray status), then you ring the doorbell with a few careful requests (health, JWT success/failure, small approved 429 test), and finally you check the electricity meter (Budgets/Cost Explorer) and look for lights left on (residual check). You write only what you actually observed in the evidence template and sign it. **Nothing is created, modified or deleted during inspection**; fixing or destroying belongs to its own approved step/reference 52.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What you do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Front-door badge check | IAM Identity Center SSO role, `aws sts get-caller-identity`, `EXPECTED_ACCOUNT_ID` guard | Confirms you inspect the approved account/role, not personal/prod. | Wrong account changes/reads or false evidence. |
| Architect’s fireproof cabinet | Terraform S3 state bucket, KMS key, outputs (`terraform output`) | Confirms encrypted/versioned/locked state and expected outputs/ARNs. | You inspect stale/unknown resources; lose drift/rollback evidence. |
| Fences, gates and door guards | VPC, public/private subnets, route tables, security groups, NAT gateway, Elastic IP, VPC endpoints, flow logs | Verifies private-by-default topology and exact ingress/egress. | Public DB/task, missing egress, surprise NAT/EIP bill, open admin ports. |
| Locked parcel warehouses | ECR repositories/images, immutable tags, digest, scan-on-push | Confirms the exact images task definitions pull. | ECS starts wrong/old image or fails ImagePullBackOff. |
| Shops, workers and daily logbook | ECS cluster/services/tasks, desired/running counts, private IPs, CloudWatch log groups | Confirms all 8 services are running healthy and logging JSON. | Silent crash loops, missing tasks, secrets/PII leaking in logs. |
| Reception desk and health board | ALB listeners/rules, target groups, target health `/health/live`, ALB access logs S3 bucket | Confirms traffic reaches healthy private targets and is logged privately. | Users get 404/502/503; unhealthy targets stay hidden. |
| Inventory rooms | RDS PostgreSQL/Aurora, DynamoDB table/GSI/streams/PITR, S3 buckets | Confirms private encrypted databases, correct table/GSI/stream, bucket protections. | Data loss, public storage, broken catalog queries/streams. |
| Key safes and secret cupboards | KMS key/alias/rotation/policy, Secrets Manager metadata, optional SSM parameters | Confirms encryption and secret containers without ever reading secret values. | Unencrypted data or accidental secret disclosure in evidence. |
| Airport checkpoint | API Gateway HTTP API, VPC link, JWT authorizer, stage throttles, WAF 429 rules, CloudFront/ACM/Route 53 | Confirms private backend integration, JWT checks, throttling and HTTPS edge. | Unauthenticated access, abuse bypass, broken DNS/TLS. |
| CCTV and alarm bell | CloudWatch Logs Insights, metrics, alarms, dashboard, SNS topic, X-Ray honesty check | Confirms detection, dashboards and notification path. | Outages discovered by users; no evidence for incidents. |
| Doorbell tests | `curl` `/health`, `/health/live`, `/health/ready`, JWT 401/403/200, approved 429 checks | Proves real request behavior from the user side. | “Looks green in console” but requests actually fail. |
| Electricity meter and lights-out check | Budgets/Cost Explorer/residual check, stop smoke traffic, scale to 0 before teardown | Prevents unexpected ongoing cost and orphaned billable resources. | Surprise bill, leftover ALB/NAT/CloudFront/Fargate. |
| Inspection clipboard | `evidence-template.md` with observed redacted result, PASS/FAIL/N/A, sign-off | Creates honest auditable verification evidence. | “Tested” claims with no actual outputs or wrong environment. |

### Baby-step Console/CLI verification steps — what to do, why, and how to verify

> **Read first:** Do not run any AWS step until reference 44 approval is signed, reference 45 bootstrap/base and reference 46 chosen runtime profile are actually deployed, and you have an approved SSO profile/region/expected account ID. All commands below are **read-only** (`describe`, `list`, `get`, `head`, `tail`, `filter-log-events`, `curl` GET/health reads, small approved rate test). Never use Console Delete/Stop/Modify/Create while inspecting. Fill `platform/aws-console-verification/evidence-template.md` with redacted observations.

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Open AWS Console in an approved browser profile, sign in through IAM Identity Center (SSO), choose the approved account and role, pick the approved region (default example `us-east-1`). In terminal export `AWS_PROFILE=course-dev AWS_REGION=us-east-1 EXPECTED_ACCOUNT_ID=<12-digit-approved-account>` and run `aws sts get-caller-identity --profile "$AWS_PROFILE" --region "$AWS_REGION" --query '{Account:Account,Arn:Arn,UserId:UserId}' --output table`. | Confirms who/where you are before reading anything; prevents inspecting wrong account. | Console top-right shows approved account/role/region; CLI Account equals `EXPECTED_ACCOUNT_ID`; ARN is an assumed-role SSO role (not root, no long-lived IAM access key). |
| 2 | Run offline validator first (no AWS call): `cd 04_APPLICATION/ecommerce-platform && python3 platform/aws-console-verification/validate_console_bundle.py && bash -n platform/aws-console-verification/readonly-stack-checks.sh`. | Proves the guide/bundle/script/Mermaid/full-file sections are internally consistent before you rely on them. | Prints `OK: reference 47 local bundle validated...`; `bash -n` exits 0. |
| 3 | Check Terraform state/outputs read-only: Console → S3 → `ecommerce-bootstrap-tfstate-<account>` → Properties (versioning, default encryption SSE-KMS, public access block) and Permissions (bucket policy TLS/KMS deny); Console → KMS → Customer managed keys → `alias/tf-aws-dev-platform` (rotation enabled). In `05_INFRASTRUCTURE/terraform/environments/aws-dev` run `terraform output` (read-only) and record only non-sensitive outputs; `terraform state list \| head` optionally. | Confirms state is encrypted/versioned/locked and outputs match what you inspect. | State bucket versioning Enabled, SSE-KMS enabled, block public access all true, policy denies non-TLS; KMS rotation Enabled; outputs show expected VPC/subnet/ALB/edge flags. **CloudFormation → Stacks** should show no stack for this Terraform stack (Terraform owns infra via S3 state, not CloudFormation); a stack named like this would be unexpected drift/ownership confusion — record N/A/explain if any unrelated stacks exist. |
| 4 | Run the read-only CLI helper with approved profile: `AWS_PROFILE=course-dev AWS_REGION=us-east-1 EXPECTED_ACCOUNT_ID=<account> ./platform/aws-console-verification/readonly-stack-checks.sh \| tee /tmp/aws-console-verification-evidence.txt`; redirect output securely/redacted. | Gives consistent read-only evidence for all areas; account guard aborts on mismatch. | Script prints sections 0–13, warnings only for intentionally absent optional resources (e.g. public ALB/edge/CloudFront), exits 0; no mutating command exists in script. |
| 5 | Network Console click path: **VPC → Your VPCs** (`tf-aws-dev-vpc`, CIDR default `10.20.0.0/16`), **Subnets** (2 public `tf-aws-dev-public-1/2`, 2 private `tf-aws-dev-private-1/2`; auto-assign public IPv4 **No**), **Route tables** (public has `0.0.0.0/0` → IGW; private has NAT route only if `enable_nat_gateway=true`), **Security groups**, **Endpoints** (S3 + DynamoDB gateway always; interface endpoints only if enabled), **NAT gateways**, **Elastic IPs**, **Flow logs** (if enabled). CLI equivalent is in script section 1. | Proves traffic topology, least-privilege SG rules, and cost switches match the approved profile. | Public subnets route to IGW; private subnets have no auto public IP; ALB SG 80/443 from approved CIDRs; internal ALB SG 80 from VPC CIDR only; ECS SG 8080 from ALB SGs only; RDS SG 5432 from ECS SG only and no `0.0.0.0/0` DB ingress; NAT/EIP count matches approval (0 by default); flow logs enabled. |
| 6 | ECR Console: **ECR → Repositories** → `tf-aws-dev/<service>` for the 8 services; open each → Images; verify tag mutability `IMMUTABLE`, scan-on-push enabled, encryption KMS, latest image digest pushed date/tag. CLI equivalent script section 2. | Confirms task definitions have real immutable images to pull. | 8 repos exist; each has at least one approved image tag/digest; no unexpected public repository policy. If an image is missing, ECS task will fail with ImagePullBackOff — record FAIL, do not mark runtime healthy. |
| 7 | ECS Console: **ECS → Clusters → `tf-aws-dev-cluster` → Services** (8 services: catalog, order, inventory, payment, invoice, audit, notification, analytics) and **Tasks**. Open a service → Configuration/Events/Tags; open a task → Configuration shows private subnet/security group and **no public IP**. CLI equivalent script section 3. | Confirms tasks run privately with desired/running counts, circuit breaker, and correct task definition revision. | All 8 services ACTIVE; desired/running counts match approval (after scale-up); no pending/crash loop; task ENI has private IP only; deployment circuit breaker rollback configured. Services may show events/warnings during initial startup — correlate logs before declaring failure. |
| 8 | CloudWatch Logs Console: **CloudWatch → Log groups → `/aws/ecs/tf-aws-dev/<service>`** → latest log stream; use **Logs Insights** with query `fields @timestamp, @message | filter @message like /ERROR|Exception|Started|Tomcat|Netty/ | sort @timestamp desc | limit 50` (run for each service or across log groups). CLI equivalent script section 3 and doc commands. | Confirms JSON logs, startup status, correlation/trace fields, and no secrets/PII; distinguishes normal startup warnings from real errors. | Log streams exist with recent events; logs are JSON with service/level/message/correlation fields; no plaintext tokens/passwords; no repeated crash/restart pattern. A single startup INFO line is normal; recurring ERROR/Exception/health failure is an error. |
| 9 | ALB Console: **EC2 → Load balancers** → `tf-aws-dev-internal` (Scheme **internal**) and optional `tf-aws-dev-public` (Scheme **internet-facing** only if approved); **Listeners/Rules**: internal HTTP 80 with `/health` fixed 200 + `/v1/products*`, `/v1/orders*`, `/v1/inventory*`, `/v1/payments*`, `/v1/invoices*`, `/v1/audit/records*`, `/v1/notifications*`, `/v1/analytics*` (actual controller prefixes; ALB does not rewrite paths) forwards; public HTTP 80 redirect 301 + HTTPS 443 TLS13 policy + same service rules. **Target groups** → `tf-aws-dev-<service>` → **Targets**: target health **healthy** for `/health/live` returning 200; check target port 8080. **S3 → `tf-aws-dev-alb-logs-<account>`** for access log objects when traffic exists. CLI equivalent script section 4. | Confirms routing, TLS, health and private access logs. | Internal ALB is internal and not internet reachable; public ALB only if approved with ACM cert; targets healthy 1/1 per service; target health reason healthy; access-log bucket versioned/SSE-KMS/public-blocked/TLS-only; `/health` on internal listener returns 200 fixed JSON. |
| 10 | RDS Console: **RDS → Databases → `tf-aws-dev-postgres`** → Connectivity & security (Publicly accessible **No**, VPC/private subnets/SG `tf-aws-dev-rds-postgres`), Configuration (engine PostgreSQL, class, storage encrypted KMS, backup retention, Multi-AZ as approved, deletion protection/skip final snapshot as approved), Maintenance & backups. For the disposable lab, use **RDS → Query Editor** with the RDS-managed secret (read-only SQL `SELECT datname FROM pg_database ORDER BY datname;`) to confirm 7 service databases exist (`orders`, `inventory`, `payments`, `invoices`, `audit`, `notifications`, `analytics`). CLI equivalent script section 5. | Confirms private encrypted DB, backup/teardown flags, and that the manual DB bootstrap SQL actually ran. | Publicly accessible false; Storage encrypted true; KMS key is platform key; status Available; 7 service databases listed (plus default `postgres`/`ecommerce` if present). Missing service DB is a FAIL even if RDS is Available — ECS tasks will fail Flyway/JDBC startup. |
| 11 | DynamoDB Console: **DynamoDB → Tables → `tf-aws-dev-catalog`** → Indexes (GSI1; hash `GSI1PK`, range `GSI1SK`, ALL projection), Capacity (On-demand/PAY_PER_REQUEST), Backups → Point-in-time recovery Enabled, Exports/streams → Streams enabled `NEW_AND_OLD_IMAGES`. CLI equivalent script section 6. | Confirms the catalog table matches service code and outbox/stream needs. | Table ACTIVE, PK/SK and GSI1 keys match, PITR enabled, KMS encryption enabled, stream enabled with `NEW_AND_OLD_IMAGES`, deletion protection only if approved. |
| 12 | S3 Console: **S3 → Buckets** → `tf-aws-dev-invoice-documents-<account>`, `tf-aws-dev-audit-archive-<account>`, `tf-aws-dev-flink-checkpoints-<account>`, `tf-aws-dev-alb-logs-<account>` (if ALB enabled): Properties → Bucket Versioning Enabled, Default encryption SSE-KMS, Block Public Access all settings ON, Object Ownership Bucket owner enforced; Permissions → Block public access + TLS-only bucket policy; Management → Lifecycle rule expiry/multipart abort. Do not click Upload/Delete. CLI equivalent script section 7. | Confirms data/document buckets are private, encrypted, versioned and lifecycle-managed. | All listed protections true; no public ACL/policy; lifecycle active; object listing optional/approved only (may contain synthetic documents, still do not paste content into evidence). |
| 13 | KMS + Secrets Manager Console: **KMS → Customer managed keys** → `alias/tf-aws-dev-platform`: Key policy allows account root + CloudWatch Logs/S3/DynamoDB use; Key rotation Enabled; alias matches. **Secrets Manager → Secrets** → `tf-aws-dev/payment-webhook-secret`, `tf-aws-dev/notification-receipt-secret` (and RDS-managed secret from RDS console `Master user secret`): verify names/ARNs/KMS/rotation metadata only. Never click “Retrieve secret value” during evidence collection and never paste values. Optional **Systems Manager → Parameter Store** only if you created non-secret parameters; none are required by reference 46 Terraform by default. CLI equivalent script sections 8–9. | Confirms encryption and secret containers without exposing secrets. | KMS key Enabled + rotation Enabled; secret containers exist with expected KMS key and no accidental deletion scheduled; no secret values appear in terminal output/evidence. |
| 14 | Edge Console (only if full edge profile enabled): **API Gateway → APIs → `tf-aws-dev-edge-http-api`** → Routes (`ANY /v1/{proxy+}` Authorization JWT; `GET /health` Authorization NONE), Authorizers (`keycloak-jwt` JWT with approved issuer/audience), Integrations (HTTP_PROXY VPC link to internal ALB listener), VPC links (`tf-aws-dev-edge-vpc-link` Available), Stages (`$default`, auto-deploy, throttling rate/burst, access log group `/aws/apigateway/tf-aws-dev-edge/access-logs`). **WAF & Shield → Web ACLs → `tf-aws-dev-edge-waf`** → Rules: global rate rule 2000/300s + critical `/v1/payments` rule 200/300s both custom response 429; managed common rules; Associated resources includes API Gateway stage ARN. **CloudFront → Distributions** if enabled: origin is API Gateway execute-api domain, viewer protocol redirect-to-https, origin protocol https-only, CachingDisabled cache policy, default certificate unless custom domain approved. **ACM → Certificates** (public ALB cert approved/ISSUED if public ALB enabled) and **Route 53 → Hosted zones** (only if custom domain exists; none required by default Terraform). CLI equivalent script sections 10–11. | Confirms edge privacy, JWT gate, throttling/WAF 429 rules, TLS and optional CDN behavior without exposing ALB publicly. | VPC link integration is private; `/api/{proxy+}` requires JWT; `/health` NONE; WAF global+critical rules return 429; WAF associated with stage; CloudFront HTTPS-only/no caching if enabled; public ALB absent unless approved; no public DB/admin routes. |
| 15 | Observability Console: **CloudWatch → Dashboards → `tf-aws-dev-runtime`** (ECS CPU/memory, ALB 5xx if ALB, log errors, DynamoDB throttles/errors, RDS CPU/memory/connections widgets); **CloudWatch → Alarms → All alarms** filter `tf-aws-dev` (43 with ALB, 27 without ALB); **SNS → Topics → `tf-aws-dev-runtime-alarms`** and Subscriptions (email PendingConfirmation until you click confirm in inbox); **CloudWatch → Logs → Metric filters** `/aws/ecs/tf-aws-dev/<service>` pattern `ERROR`; **CloudWatch → Metrics** namespaces `AWS/ECS`, `AWS/ApplicationELB` (if ALB), `AWS/RDS`, `AWS/DynamoDB`, `Ecommerce/Logs`. **X-Ray → Service map/Traces**: only populated if an approved OTel/X-Ray collector layer exists; reference 46 Terraform does not deploy X-Ray collector/OpenSearch/ELK, so mark N/A with honest note if no traces. CLI equivalent script section 12. | Confirms monitoring/alarm/notification path and keeps X-Ray/ELK claims honest. | Dashboard renders panels; alarm count matches 43/27; alarm states are OK/INSUFFICIENT_DATA (explain no traffic) not unexpected ALARM; SNS subscription confirmed if email configured; metric filters 8; logs show correlation IDs; X-Ray/ELK marked N/A unless separately deployed. |
| 16 | Run HTTP smoke checks using doc section “Smoke HTTP, JWT and 429 checks”: first `GET $EDGE_URL/health` (if full edge) expecting 200; `curl -i "$EDGE_URL/api/catalog/<approved-path>"` without token expecting 401/403; with valid approved Keycloak token expecting service response (200/400/404 as endpoint semantics, not 401/403/5xx); wrong-audience token rejected; public ALB profile `curl -k?` no — use proper TLS verification `curl -i https://<public-alb-dns>/api/catalog/<approved-path> -H "Authorization: Bearer $TOKEN"`; `curl -i http://<public-alb-dns>/...` expecting 301 HTTPS. Then run the small approved burst for **429** (`rate_limited`) on `/v1/payments/<approved-payment-id>` or stage throttle; record count/status/body; stop immediately. | Proves real request path, auth enforcement, TLS redirect and rate-limit response contract. | `/health` 200; no token/wrong token 401/403; valid token not 401/403/5xx; HTTP→HTTPS 301; approved burst yields HTTP 429 JSON containing `rate_limited`; service logs not overloaded; no secrets in curl output. This is live verification and must be actually run before marking PASS; reference 47 authoring turn did not execute it. |
| 17 | Budgets/Cost Explorer/residual: **Billing and Cost Management → Budgets** (approved budget + alerts), **Cost Explorer** (daily service costs for EC2/ECS/ALB/NAT/RDS/DynamoDB/S3/CloudFront/WAF/API Gateway/CloudWatch/Secrets Manager/KMS), **Billing → Cost allocation tags** (env/owner/purpose/expiry/iac-owner/data-class/cost-center). If pausing, scale ECS desired count to 0 only with approval (not during read-only evidence unless that is your approved action), then check residual: no unintended NAT gateway/Elastic IP/public ALB/CloudFront/API Gateway/WAF/interface endpoints; RDS/S3/logs/KMS/Secrets deletion windows understood. CLI equivalent script sections 13/residual notes. | Confirms cost guardrails and catches unexpected billable leftovers; prepares reference 52 teardown. | Budget exists and notifications configured; costs match approved resources; no unexpected billable NAT/EIP/ALB/CloudFront/API Gateway while supposed to be off; residual list recorded with owner/teardown date; billing lag acknowledged (cost data can lag hours). |
| 18 | Fill `platform/aws-console-verification/evidence-template.md` (copy to secure ignored location), mark each of 22 rows PASS/FAIL/N/A with redacted observation + command/Console path, record overall result, sign-off, evidence storage and teardown follow-up date. If any FAIL: record exact row, do not claim verified; use troubleshooting matrix and fix only through approved references (e.g. reference 46 apply/DB SQL/images/secrets/egress) before re-verifying. | Creates honest auditable evidence and clear next action. | Every row has state PASS/FAIL/N/A (no blank PENDING for claimed verification); overall result honest; no secret values/tokens/account-sensitive data committed; teardown owner/date recorded. |

### Verification and validation checklist (local, actually executed while creating reference 47)

```bash
cd 04_APPLICATION/ecommerce-platform
python3 platform/aws-console-verification/validate_console_bundle.py
bash -n platform/aws-console-verification/readonly-stack-checks.sh
# NOT RUN here (requires approved deployed stack):
# AWS_PROFILE=course-dev AWS_REGION=us-east-1 EXPECTED_ACCOUNT_ID=<account> ./platform/aws-console-verification/readonly-stack-checks.sh
```

**Honest status:** this reference authoring turn executed only the offline validator, `bash -n`, Mermaid rendering and secret scan. **No AWS Console click, AWS CLI call, live HTTP/JWT/429 test, Budgets/Cost Explorer query or teardown was executed; no AWS account/credentials used; no cloud resource created or modified.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 47.1 — Full inspection journey from account guard to evidence sign-off

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
P1["1. Confirm account region profile budget and approval"]:::security
    P2["2. Inspect Terraform state outputs in S3 and KMS"]:::step
    P3["3. Inspect network VPC subnets routes SGs endpoints NAT EIP"]:::data
    P4["4. Inspect ECR images ECS services tasks logs"]:::step
    P5["5. Inspect ALB target groups health and access logs"]:::security
    P6["6. Inspect RDS DynamoDB S3 KMS Secrets Manager"]:::data
    P7["7. Inspect API Gateway CloudFront WAF ACM Route 53"]:::security
    P8["8. Inspect CloudWatch dashboard alarms SNS X-Ray status"]:::verify
    P9["9. Run health JWT and 429 smoke checks"]:::verify
    P10["10. Check Budgets Cost Explorer residual then sign evidence"]:::verify
    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> P8 --> P9 --> P10
```

### Diagram 47.2 — Network and security-group verification flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
N1["1. VPC tf-aws-dev-vpc exists with DNS support and hostnames"]:::data
    N2["2. Two public subnets and two private subnets map public IP false"]:::security
    N3["3. Public route table has IGW default route private routes NAT only if approved"]:::step
    N4["4. S3 and DynamoDB gateway endpoints attached to private route tables"]:::data
    N5["5. Security groups allow only ALB paths ECS 8080 RDS 5432 from ECS"]:::security
    N6["6. No public DB ingress no public task IP flow logs enabled"]:::verify
    N1 --> N2 --> N3 --> N4 --> N5 --> N6
```

### Diagram 47.3 — ECS runtime, target health and logs verification flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
R1["1. ECS cluster tf-aws-dev-cluster Container Insights enabled"]:::step
    R2["2. Eight services desired and running counts match approved values"]:::data
    R3["3. Tasks in private subnets with assign_public_ip false"]:::security
    R4["4. Target groups report healthy for /health/live"]:::verify
    R5["5. Service logs show JSON startup and no secrets"]:::data
    R6["6. Deployment circuit breaker and autoscaling policies present"]:::security
    R1 --> R2 --> R3 --> R4 --> R5 --> R6
```

### Diagram 47.4 — Edge JWT and rate-limit/429 verification flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
E1["1. Health route GET /health has authorization NONE"]:::data
    E2["2. Route ANY /api/{proxy+} requires JWT authorizer"]:::security
    E3["3. Missing or wrong token rejected before ECS"]:::warn
    E4["4. Valid Keycloak token reaches expected service path"]:::verify
    E5["5. Burst above stage throttle returns HTTP 429"]:::warn
    E6["6. Burst above WAF rate rule returns HTTP 429 JSON rate_limited"]:::warn
    E1 --> E2 --> E3 --> E4
    E2 --> E5 --> E6
```

### Diagram 47.5 — Observability logs, metrics, alarms, SNS and dashboard flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
O1["1. Log groups /aws/ecs/tf-aws-dev/<service> contain JSON logs"]:::data
    O2["2. Logs Insights queries find startup errors correlationId traceId"]:::step
    O3["3. Metric filters per service emit Ecommerce/Logs errors"]:::data
    O4["4. Alarms exist 43 with ALB or 27 without ALB"]:::security
    O5["5. SNS runtime-alarms topic and confirmed email subscription"]:::security
    O6["6. Dashboard tf-aws-dev-runtime shows ECS ALB RDS DynamoDB panels"]:::verify
    O1 --> O2 --> O3 --> O4 --> O5 --> O6
```

### Diagram 47.6 — Cost, residual and teardown gate

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Stop smoke traffic and scale ECS to approved paused count"]:::step
    C2["2. Check Budgets alarms Cost Explorer expected vs actual"]:::data
    C3["3. Check residual ALB NAT EIP interface endpoints CloudFront API WAF"]:::warn
    C4["4. Check RDS snapshots S3 versions logs KMS secrets deletion windows"]:::warn
    C5["5. Record residual findings and billing lag caveat"]:::verify
    C6["6. Teardown only with reference 52 approval and destroy plan"]:::security
    C1 --> C2 --> C3 --> C4 --> C5 --> C6
```

### Diagram 47.7 — Operator Console/CLI/evidence sequence (no cloud call by this turn)

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#E3F2FD","actorTextColor":"#0D47A1","actorBorder":"#1565C0","signalColor":"#37474F","signalTextColor":"#1B5E20","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","noteBkgColor":"#E8F5E9","noteTextColor":"#1B5E20","noteBorderColor":"#2E7D32"}} }%%
sequenceDiagram
    autonumber
    participant Op as Operator
    participant Con as AWS Console
    participant Cli as AWS CLI read-only
    participant Ev as evidence-template
    Op->>Con: Sign in with approved SSO role and check account
    Op->>Cli: Run readonly-stack-checks.sh with expected account guard
    Cli-->>Op: Print redacted describe and list evidence
    Op->>Con: Click through VPC ECS ALB RDS DynamoDB S3 KMS edge observability
    Con-->>Op: Observe expected green and warning states
    Op->>Op: Run curl health JWT and approved 429 checks
    Op->>Ev: Record observed result PASS FAIL or N/A
    Note over Op,Ev: No cloud call is executed by reference 47 authoring turn
```

## Console click-through and CLI reference by area

### 1. Account, Terraform state and outputs

**Console click path:** AWS Console top-right account menu → verify account name/ID (approved) → Identity and Access Management / IAM Identity Center → Users → your user → AWS accounts → approved account → role; region selector top-right → approved region. **S3** → `ecommerce-bootstrap-tfstate-<account>` → Properties/Permissions; **KMS** → Customer managed keys → `alias/tf-aws-dev-platform`; **EC2/Terraform outputs** are local/terraform-state only (no Console page unless you read state via S3 object; do not browse/download raw state because it can contain sensitive values).

**Read-only CLI:**
```bash
export AWS_PROFILE=course-dev
export AWS_REGION=us-east-1
export EXPECTED_ACCOUNT_ID=REPLACE_WITH_12_DIGIT_APPROVED_ACCOUNT
aws sts get-caller-identity --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query '{Account:Account,Arn:Arn,UserId:UserId}' --output table
aws s3api get-bucket-versioning --bucket "ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}" --profile "$AWS_PROFILE" --region "$AWS_REGION"
aws s3api get-bucket-encryption --bucket "ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}" --profile "$AWS_PROFILE" --region "$AWS_REGION"
aws s3api get-public-access-block --bucket "ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}" --profile "$AWS_PROFILE" --region "$AWS_REGION"
aws kms describe-key --key-id alias/tf-aws-dev-platform --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'KeyMetadata.{Arn:Arn,Enabled:Enabled,KeyState:KeyState,DeletionDate:DeletionDate}' --output table
# Run from 05_INFRASTRUCTURE/terraform/environments/aws-dev with approved backend.hcl (read-only):
terraform output
# Optional read-only state listing (never paste raw state/secrets into evidence):
terraform state list | head -40
```
**Normal vs error:** assumed-role SSO ARN for approved account = normal; root ARN or personal account = STOP. State bucket versioning Enabled/SSE-KMS/public-blocked = normal; access denied may mean your SSO role lacks read permission (record as blocked, do not broaden permissions casually). Raw state may contain sensitive values — never paste.

### 2. VPC, subnets, route tables, security groups, NAT gateway, Elastic IP, VPC endpoints, flow logs

**Console click path:** **VPC → Your VPCs** → select `tf-aws-dev-vpc` → Details (CIDR, DNS hostnames/support enabled) → Resource map (visual topology). **VPC → Subnets** → verify 2 public + 2 private, AZs, auto-assign public IPv4 = No. **VPC → Route tables** → public route table has IGW default route, private route tables associated to private subnets, NAT route only if NAT approved. **VPC → Security groups** → open each SG → Inbound rules / Outbound rules:
- `tf-aws-dev-alb`: HTTPS 443 (and HTTP 80 if redirect enabled) from approved `alb_https_ingress_cidrs`.
- `tf-aws-dev-internal-alb`: HTTP 80 from VPC CIDR only; egress 8080 to ECS SG only.
- `tf-aws-dev-ecs-services`: 8080 from ALB SG and internal ALB SG only; egress 5432 to RDS SG + HTTPS 443 egress (for AWS APIs via NAT/interface endpoints).
- `tf-aws-dev-rds-postgres`: 5432 from ECS SG only; no public CIDR; no egress.
- `tf-aws-dev-vpc-endpoints`: HTTPS 443 from VPC CIDR only.
**VPC → Endpoints** → S3 + DynamoDB gateway endpoints attached to private route tables; optional interface endpoints only if approved. **VPC → NAT gateways / Elastic IPs** → count 0 by default; only approved paid egress. **VPC → Flow logs** → `/aws/vpc/tf-aws-dev/flow-logs` capture ALL if enabled.

**CLI (read-only):** script section 1, or individual commands:
```bash
aws ec2 describe-vpcs --filters 'Name=tag:Name,Values=tf-aws-dev-vpc' --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws ec2 describe-subnets --filters 'Name=tag:Name,Values=tf-aws-dev-*' --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'Subnets[].{Name:Tags[?Key==`Name`].Value|[0],Cidr:CidrBlock,AZ:AvailabilityZone,PublicIp:MapPublicIpOnLaunch}' --output table
aws ec2 describe-security-groups --filters 'Name=group-name,Values=tf-aws-dev-*' --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws ec2 describe-vpc-endpoints --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'VpcEndpoints[?starts_with(Tags[?Key==`Name`].Value|[0], `tf-aws-dev`)].{Name:Tags[?Key==`Name`].Value|[0],Type:VpcEndpointType,Service:ServiceName,State:State}' --output table
aws ec2 describe-nat-gateways --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws ec2 describe-addresses --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
```
**Normal vs error:** no NAT/EIP/interface endpoints while disabled = normal (cost guard); missing S3/DynamoDB gateway endpoints = error (free baseline); RDS SG with `0.0.0.0/0` on 5432 = security error; public subnet auto-assign IP true = error; ECS task public IP = error. NAT/EIP present only with approved NAT profile; interface endpoints count 6 only when approved.

### 3. ECR repositories and images

**Console click path:** **Elastic Container Registry → Repositories** → `tf-aws-dev/catalog`, `order`, `inventory`, `payment`, `invoice`, `audit`, `notification`, `analytics`; each → Images → tag/digest/pushed date/scan findings; Details → Tag mutability `IMMUTABLE`, scan on push `Enabled`, encryption `KMS` with platform key.

**CLI (read-only):**
```bash
for svc in catalog order inventory payment invoice audit notification analytics; do
  aws ecr describe-repositories --repository-names "tf-aws-dev/$svc" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'repositories[].{Name:repositoryName,TagMutability:imageTagMutability,ScanOnPush:imageScanningConfiguration.scanOnPush}' --output table
  aws ecr describe-images --repository-name "tf-aws-dev/$svc" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'reverse(sort_by(imageDetails,&imagePushedAt))[:1].{Tags:imageTags,Digest:imageDigest,PushedAt:imagePushedAt}' --output table
done
```
**Normal vs error:** 8 repos and configured image tags/digests = normal; zero images or tag mismatch with Terraform `runtime_image_tags`/`runtime_image_overrides` = error (ECS ImagePullBackOff); mutable tags or scan disabled = security/runtime config error; scan findings `HIGH/CRITICAL` require review before release.

### 4. ECS cluster, services, tasks and logs

**Console click path:** **ECS → Clusters → `tf-aws-dev-cluster`** → Cluster configuration (Container Insights enabled) → Services tab (8 services) → select each → Configuration/Deployments/Events/Tags; check desired/running/pending, task definition revision, deployment circuit breaker. Tasks tab → select task → Configuration → Network (private subnet, ECS SG, public IP **Disabled**), Containers → log link. **CloudWatch → Log groups → `/aws/ecs/tf-aws-dev/<service>`** → latest stream; **Logs Insights** query example:
```sql
fields @timestamp, @message
| filter @message like /ERROR|Exception|Started|Tomcat|Netty|health/
| sort @timestamp desc
| limit 50
```
**CLI (read-only):**
```bash
aws ecs describe-clusters --clusters tf-aws-dev-cluster --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws ecs describe-services --cluster tf-aws-dev-cluster --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --services catalog order inventory payment invoice audit notification analytics \
  --query 'services[].{Name:serviceName,Status:status,Desired:desiredCount,Running:runningCount,Pending:pendingCount,TaskDef:taskDefinition}' --output table
aws ecs list-tasks --cluster tf-aws-dev-cluster --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
# Replace with the actual task ARN from list-tasks:
# aws ecs describe-tasks --cluster tf-aws-dev-cluster --tasks <task-arn> --profile "$AWS_PROFILE" --region "$AWS_REGION" \
#   --query 'tasks[].{LastStatus:lastStatus,Health:healthStatus,Subnet:attachments[?type==`ElasticNetworkInterface`].details[?name==`subnetId`].value|[0][0],PublicIp:attachments[?type==`ElasticNetworkInterface`].details[?name==`publicIpv4Address`].value|[0][0]}' --output json
aws logs describe-log-streams --log-group-name /aws/ecs/tf-aws-dev/catalog --order-by LastEventTime --descending --max-items 3 --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
```
**Normal vs error:** desired=running with 1/1 per service and Container Insights enabled = normal; `ImagePullBackOff`/`CannotPullContainerError` = image/ECR/egress/IAM issue; task stops with DB connection/SQL error = RDS database bootstrap/secret/network issue; repeated restart/health check failure = app startup/config issue (Kafka/OAuth/DB/secret); task public IP not empty = security error; logs containing passwords/tokens = security issue (redact and investigate); `PENDING` long time = capacity/egress/image pull; missing log stream = task not starting or logging permission/egress issue.

### 5. ALB, target groups, target health and access logs

**Console click path:** **EC2 → Load balancers** → `tf-aws-dev-internal` → Details (Scheme internal, VPC, subnets private, SG `tf-aws-dev-internal-alb`, HTTP2 enabled, drop invalid headers true), Listeners (HTTP 80), Rules (`/health` fixed 200; `/v1/products*` ... `/v1/analytics*` forward to matching target groups); optional `tf-aws-dev-public` (Scheme internet-facing, HTTPS 443 TLS13 policy, HTTP 80 redirect 301, ACM cert approved). **EC2 → Target groups** → `tf-aws-dev-<service>` → Details (Protocol HTTP, port 8080, target type ip, health check path `/health/live`, interval 15, timeout 5, healthy 2, unhealthy 3) → Targets tab (healthy targets with private IP:8080; reason `Target.ResponseCodeMismatch` or `Target.Timeout` = error). **Targets → Health status** must be `healthy`. **S3 → `tf-aws-dev-alb-logs-<account>/alb-logs/AWSLogs/<account>/...`** → objects appear only after traffic; verify bucket versioning/SSE-KMS/public-access-block/TLS-only policy.

**CLI (read-only):**
```bash
aws elbv2 describe-load-balancers --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query "LoadBalancers[?starts_with(LoadBalancerName, 'tf-aws-dev')].{Name:LoadBalancerName,Scheme:Scheme,DNS:DNSName,State:State.Code}" --output table
aws elbv2 describe-target-groups --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].{Name:TargetGroupName,Port:Port,HealthPath:HealthCheckPath}" --output table
for tg in $(aws elbv2 describe-target-groups --profile "$AWS_PROFILE" --region "$AWS_REGION" --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].TargetGroupArn" --output text); do
  aws elbv2 describe-target-health --target-group-arn "$tg" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table
done
```
**Normal vs error:** internal ALB scheme is `internal`; 8 target groups (plus health rule) and targets healthy = normal; `unused`/`draining` during deployment = temporary; `unhealthy` with `Target.Timeout`/`Target.ResponseCodeMismatch` = app not ready/security group/port/path mismatch; public ALB present when not approved = security/cost error; HTTPS listener missing TLS13 policy or ACM cert = error; no access log objects with zero traffic = normal; missing bucket/policy = error.

### 6. RDS PostgreSQL / Aurora view

**Console click path:** **RDS → Databases** → `tf-aws-dev-postgres` (or Aurora cluster if a future approved profile created one; reference 45/46 default is single RDS PostgreSQL) → Connectivity & security (Endpoint, port 5432, VPC, subnet group `tf-aws-dev-rds-subnets`, SG `tf-aws-dev-rds-postgres`, Publicly accessible **No**, Master user secret link to Secrets Manager ARN); Configuration (Engine PostgreSQL, engine version approved, instance class, storage encrypted, KMS key, Multi-AZ, backup retention, deletion protection, auto minor upgrade); Monitoring/Maintenance & backups; Tags. **RDS → Query Editor** (if enabled in approved region/engine) → connect with database `postgres` or `ecommerce` and RDS-managed secret → run read-only `SELECT datname FROM pg_database ORDER BY datname;`. If Query Editor is unavailable, use the approved VPC-internal psql route from reference 46; never make RDS public.

**CLI (read-only):**
```bash
aws rds describe-db-instances --db-instance-identifier tf-aws-dev-postgres --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'DBInstances[].{Id:DBInstanceIdentifier,Engine:Engine,Version:EngineVersion,Status:DBInstanceStatus,Public:PubliclyAccessible,Encrypted:StorageEncrypted,KmsKey:KmsKeyId,MultiAZ:MultiAZ,BackupDays:BackupRetentionPeriod,Endpoint:Endpoint.Address,Port:Endpoint.Port,MasterSecretArn:MasterUserSecret.SecretArn}' --output table
# Aurora check (empty/N/A unless an approved Aurora profile exists):
aws rds describe-db-clusters --profile "$AWS_PROFILE" --region "$AWS_REGION" --query 'DBClusters[].{Id:DBClusterIdentifier,Engine:Engine,Status:Status}' --output table
```
**Normal vs error:** `Available`, `PubliclyAccessible=false`, `StorageEncrypted=true`, KMS key platform key, backups as approved = normal; `PubliclyAccessible=true` = security error; `StorageEncrypted=false` = error; status `Creating/Modifying/Backing-up` = temporary; `Failed/Incompatible-network` = investigate; missing 7 service databases = FAIL (run reference 46 manual SQL bootstrap through approved path); secret ARN missing = RDS managed secret issue.

### 7. DynamoDB catalog table

**Console click path:** **DynamoDB → Tables → `tf-aws-dev-catalog`** → Overview (Table status Active, Partition key PK string, Sort key SK string, Table class Standard, Capacity mode On-demand, Stream details Enabled/New and old images); Indexes tab (GSI1: partition GSI1PK, sort GSI1SK, projection ALL); Backups tab (Point-in-time recovery Enabled, earliest restore date); Additional settings (Encryption KMS platform key, deletion protection as approved); Monitor tab for consumed capacity/throttles.

**CLI (read-only):**
```bash
aws dynamodb describe-table --table-name tf-aws-dev-catalog --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'Table.{Name:TableName,Status:TableStatus,Billing:BillingModeSummary.BillingMode,Keys:KeySchema,GSI:GlobalSecondaryIndexes[].{Name:IndexName,Keys:KeySchema,Projection:Projection.ProjectionType},StreamEnabled:StreamSpecification.StreamEnabled,StreamView:StreamSpecification.StreamViewType,SSE:SSEDescription.Status}' --output json
aws dynamodb describe-continuous-backups --table-name tf-aws-dev-catalog --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.{Status:PointInTimeRecoveryStatus,Earliest:PointInTimeRecoveryAvailableTime}' --output table
```
**Normal vs error:** Active + PK/SK + GSI1 + PITR Enabled + stream Enabled `NEW_AND_OLD_IMAGES` + KMS = normal; status Creating/Updating = temporary; stream disabled or GSI missing = error (catalog queries/outbox assumptions broken); request throttles on on-demand may indicate hot partition or quota issue (reference 60).

### 8. S3 buckets

**Console click path:** **S3 → Buckets** → `tf-aws-dev-invoice-documents-<account>`, `tf-aws-dev-audit-archive-<account>`, `tf-aws-dev-flink-checkpoints-<account>`, `tf-aws-dev-alb-logs-<account>` → Properties (Bucket Versioning Enabled, Default encryption SSE-KMS with platform key + bucket key, Block Public Access all ON, Static website hosting Disabled), Permissions (Block public access ON; Bucket policy only TLS deny + ALB log delivery for logs bucket; no wildcard public Principal; Object Ownership Bucket owner enforced), Management (Lifecycle rule expiry + abort incomplete multipart), Tags. Do not open/download sensitive objects; list object count only if needed and approved.

**CLI (read-only):**
```bash
for bucket in "tf-aws-dev-invoice-documents-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-audit-archive-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-flink-checkpoints-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-alb-logs-${EXPECTED_ACCOUNT_ID}"; do
  echo "--- $bucket ---"
  aws s3api head-bucket --bucket "$bucket" --profile "$AWS_PROFILE" --region "$AWS_REGION" && echo "exists"
  aws s3api get-bucket-versioning --bucket "$bucket" --profile "$AWS_PROFILE" --region "$AWS_REGION"
  aws s3api get-bucket-encryption --bucket "$bucket" --profile "$AWS_PROFILE" --region "$AWS_REGION"
  aws s3api get-public-access-block --bucket "$bucket" --profile "$AWS_PROFILE" --region "$AWS_REGION"
done
```
**Normal vs error:** all four buckets if ALB enabled (three base buckets always) exist/private/encrypted/versioned/lifecycle = normal; `alb-logs` bucket absent when no ALB = normal (ingress module creates it only when ALB enabled); lifecycle missing/PublicAccessBlock false/encryption AES256 instead of KMS = error; 403/access denied may mean SSO permission gap (record blocked, do not change policy to investigate).

### 9. KMS, Secrets Manager and SSM

**Console click path:** **KMS → Customer managed keys** → `alias/tf-aws-dev-platform` → Key policy (account root + logs/S3/DynamoDB service statements), Key rotation Enabled, Aliases; **Secrets Manager → Secrets** → `tf-aws-dev/payment-webhook-secret`, `tf-aws-dev/notification-receipt-secret`, RDS-managed secret (name begins `rds!db-...` referenced from RDS console) → Overview: ARN, KMS key, rotation status, deletion protection/recovery window; **never** click Retrieve secret value during evidence collection. **Systems Manager → Parameter Store** → N/A unless you created approved non-secret parameters (none required by default Terraform).

**CLI (read-only):**
```bash
aws kms describe-key --key-id alias/tf-aws-dev-platform --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws kms get-key-rotation-status --key-id alias/tf-aws-dev-platform --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws secretsmanager describe-secret --secret-id tf-aws-dev/payment-webhook-secret --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query '{Name:Name,ARN:ARN,KmsKeyId:KmsKeyId,RotationEnabled:RotationEnabled,DeletedDate:DeletedDate}' --output table
aws secretsmanager describe-secret --secret-id tf-aws-dev/notification-receipt-secret --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query '{Name:Name,ARN:ARN,KmsKeyId:KmsKeyId,RotationEnabled:RotationEnabled,DeletedDate:DeletedDate}' --output table
```
**Normal vs error:** KMS Enabled + rotation true; secret containers exist with platform KMS key and no DeletedDate = normal; rotation false for placeholder secret = expected unless you configured rotation (note it); accidental deletion scheduled = warning; any command printing secret value = STOP and redact.

### 10. API Gateway, VPC link, JWT authorizer, WAF, CloudFront, ACM and Route 53

**Console click path (only if full edge profile enabled):** **API Gateway → APIs → `tf-aws-dev-edge-http-api`** → Routes: `ANY /v1/{proxy+}` Authorization JWT + `GET /health` Authorization NONE; Authorizers: `keycloak-jwt` JWT with issuer `https://<keycloak>/realms/<realm>` and audience `ecommerce-api`; Integrations: HTTP_PROXY to internal ALB listener via VPC link; VPC links: `tf-aws-dev-edge-vpc-link` status Available; Stages: `$default` auto-deploy, default route throttling rate/burst approved values, access log destination `/aws/apigateway/tf-aws-dev-edge/access-logs`. **WAF & Shield → Web ACLs → `tf-aws-dev-edge-waf`** (scope Regional) → Rules: global per-IP rate rule (`waf_rate_limit`/300s) custom response 429 JSON, critical route rule prefix `/v1/payments` (`critical_waf_rate_limit`/300s) custom 429 JSON, managed common rules; Associated AWS resources includes stage ARN. **CloudFront → Distributions** (if enabled): origin domain `*.execute-api.<region>.amazonaws.com` HTTPS-only, viewer protocol redirect-to-https, cache policy CachingDisabled, origin request policy AllViewer, default CloudFront cert; **ACM → Certificates** (public ALB cert ISSUED in same region if public ALB enabled; CloudFront default cert needs no ACM); **Route 53 → Hosted zones** (only if you created a custom domain; none required by Terraform by default).

**CLI (read-only):**
```bash
API_ID=$(aws apigatewayv2 get-apis --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query "Items[?Name=='tf-aws-dev-edge-http-api'].ApiId | [0]" --output text)
echo "API_ID=${API_ID:-NOT_ENABLED}"
if [ -n "$API_ID" ] && [ "$API_ID" != "None" ]; then
  aws apigatewayv2 get-routes --api-id "$API_ID" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'Items[].{Route:RouteKey,Auth:AuthorizationType,Target:Target}' --output table
  aws apigatewayv2 get-authorizers --api-id "$API_ID" --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
  aws apigatewayv2 get-stages --api-id "$API_ID" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'Items[].{Stage:StageName,AutoDeploy:AutoDeploy,Rate:DefaultRouteSettings.ThrottlingRateLimit,Burst:DefaultRouteSettings.ThrottlingBurstLimit}' --output table
fi
aws wafv2 list-web-acls --scope REGIONAL --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query "WebACLs[?Name=='tf-aws-dev-edge-waf'].{Name:Name,Id:Id,Arn:ARN}" --output table
aws cloudfront list-distributions --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'DistributionList.Items[].{Id:Id,Domain:DomainName,Status:Status,Enabled:Enabled,Comment:Comment}' --output table
aws acm list-certificates --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'CertificateSummaryList[].{Domain:DomainName,Status:Status,Arn:CertificateArn}' --output table
aws route53 list-hosted-zones --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'HostedZones[].{Name:Name,Id:Id,Private:Config.PrivateZone}' --output table
```
**Normal vs error:** `API_ID=NOT_ENABLED` when full edge profile was not enabled/approved = normal N/A; route `ANY /v1/{proxy+}` Authorization `JWT` and `/health` `NONE` = normal; route JWT missing = security error; VPC link not Available = error; WAF missing/rate rules missing/response not 429 = security error; CloudFront Distribution Status Deployed/Enabled with HTTPS-only/comment = normal (first deploy can take minutes); ACM cert PENDING_VALIDATION = follow DNS validation, not ready; Route 53 empty = normal (no custom domain in default). WAFv2 Console is under **WAF & Shield** in many accounts and may be labeled **AWS WAF**.

### 11. CloudWatch Logs Insights, metrics, alarms, dashboard, SNS and X-Ray

**Console click path:** **CloudWatch → Dashboards → `tf-aws-dev-runtime`** → review all widgets. **CloudWatch → Alarms → All alarms** → filter `tf-aws-dev` (names for log errors, ALB target 5xx, unhealthy hosts, ECS CPU/memory, RDS CPU/free storage, DynamoDB throttles). **CloudWatch → Logs → Log groups** → `/aws/ecs/tf-aws-dev/<service>`; **Logs Insights** example queries:
```sql
fields @timestamp, @message
| filter @message like /ERROR/
| stats count() by bin(5m)
```
```sql
fields @timestamp, @message
| filter @message like /traceId|correlationId|spanId/
| sort @timestamp desc
| limit 20
```
**CloudWatch → Logs → Metric filters** per service; **CloudWatch → Metrics → All metrics** namespaces `AWS/ECS` (CPUUtilization/MemoryUtilization per ClusterName/ServiceName), `AWS/ApplicationELB` (HTTPCode_Target_5XX_Count, UnHealthyHostCount, RequestCountPerTarget), `AWS/RDS`, `AWS/DynamoDB`, `Ecommerce/Logs`. **SNS → Topics → `tf-aws-dev-runtime-alarms`** → Subscriptions (email status PendingConfirmation until confirmed in inbox). **X-Ray → Service map/Traces** (and **CloudWatch → Application Signals** if present): populated only if a collector/tracing layer emits traces; reference 46 does not deploy X-Ray/OpenSearch/ELK, so mark N/A with honest note if no traces. For ELK/Kibana consult local stack reference 39/48; no managed ELK/OpenSearch exists in reference 46 Terraform.

**CLI (read-only):**
```bash
aws cloudwatch describe-alarms --alarm-name-prefix tf-aws-dev --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Metric:MetricName,Namespace:Namespace,Threshold:Threshold}' --output table
aws cloudwatch get-dashboard --dashboard-name tf-aws-dev-runtime --profile "$AWS_PROFILE" --region "$AWS_REGION" --query 'DashboardName' --output text
aws logs describe-metric-filters --log-group-name /aws/ecs/tf-aws-dev/catalog --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws logs filter-log-events --log-group-name /aws/ecs/tf-aws-dev/catalog --filter-pattern 'ERROR' --max-items 20 --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'events[].{Timestamp:timestamp,Message:message}' --output json
aws sns list-topics --profile "$AWS_PROFILE" --region "$AWS_REGION" --query "Topics[?contains(TopicArn, 'tf-aws-dev-runtime-alarms')].TopicArn" --output table
aws xray get-service-graph --start-time "$(date -u -v-1H +%s 2>/dev/null || date -u -d '1 hour ago' +%s)" --end-time "$(date -u +%s)" --profile "$AWS_PROFILE" --region "$AWS_REGION" 2>/dev/null || echo "XRAY=N/A_OR_NOT_ENABLED"
```
**Normal vs error:** dashboard present and widgets render; alarm count 43 with ALB or 27 without ALB; alarm state OK or INSUFFICIENT_DATA with explanation (no traffic yet) = normal; unexpected ALARM = investigate metric/log; SNS email PendingConfirmation = normal until owner clicks confirm; metric filters 8 one per service; no log streams/errors = check ECS task/egress/IAM logs permissions; X-Ray/ELK empty/N/A = expected unless separately approved/deployed; do not claim X-Ray/ELK works without actual traces/index.

## Health, readiness, routing paths and how to get an approved test token

### External prerequisites that must exist before live smoke can pass (no skip, no assume)

| Prerequisite | What must exist (outside reference 47 read-only checks) | If missing, expected result |
|---|---|---|
| Approved AWS account/region/SSO role | Reference 44 checklist signed, SSO profile/role, budget/teardown owner; `EXPECTED_ACCOUNT_ID` matches | Account guard aborts; do not continue |
| Terraform state/bootstrap | Reference 45 bootstrap S3 state bucket/KMS applied; `backend.hcl` configured | Environment resources not found; inspect with references 45/46 only after approval |
| Base + runtime applied | Reference 46 `enable_runtime=true` (and chosen internal ALB/public ALB/full edge flags) applied with approved plan | No ECS services/ALB/edge to verify (N/A only if intentionally not deployed) |
| Images | 8 ECR repos `tf-aws-dev/<service>` have immutable images matching `runtime_image_tags`/`runtime_image_overrides` | ECS ImagePullBackOff; target unhealthy; smoke fails |
| RDS SQL bootstrap | `bootstrap-service-databases.sql` run as RDS master; 7 DBs exist | DB services fail startup/Flyway; logs show JDBC/SQL errors |
| Secrets values | `tf-aws-dev/payment-webhook-secret`, `tf-aws-dev/notification-receipt-secret` populated outside Terraform; RDS managed secret available; any extra provider secrets defined | Payment/notification/RDS clients fail; logs show secret/auth errors |
| Keycloak issuer/audience/scopes | Approved realm issuer, audience `ecommerce-api` (or approved `keycloak_audience`), client/user test token; audience mapper/scopes configured; client secrets created outside Terraform | 401/403 in smoke; token endpoint `invalid_client` |
| Service-to-service Keycloak client secrets | Create Secrets Manager secrets outside Terraform and map ARNs in `terraform.tfvars` (ignored) using `runtime_extra_service_secrets`; never put secret values in tfvars/state. Example shape (replace ARNs): `runtime_extra_service_secrets = { order = { SAGA_INVENTORY_CLIENT_SECRET = "arn:aws:secretsmanager:<region>:<account>:secret:<name>", SAGA_PAYMENT_CLIENT_SECRET = "arn:aws:secretsmanager:<region>:<account>:secret:<name>" }, invoice = { INVOICE_ORDER_CLIENT_SECRET = "arn:aws:secretsmanager:<region>:<account>:secret:<name>" } }` (use `:json-key::` suffix only if secret stores JSON key; plain string secret uses full ARN) | Order checkout saga/invoice order-reference fail OAuth client auth; logs show 401/token errors |
| Kafka/Confluent bootstrap | Approved Kafka/Confluent bootstrap endpoint and topics/schemas/ACLs ready (reference 62/61); reachable from private tasks via approved egress; `kafka_bootstrap_servers` set | Outbox relays/consumers fail; logs show Kafka connection/timeout errors; services may still start with degraded async behavior |
| Private egress | S3 + DynamoDB gateway endpoints (free) exist; NAT gateway or interface endpoints enabled with cost approval for ECR/Logs/Secrets/Keycloak/Kafka | Image pull/log/secret/Kafka failures in private tasks |
| Public ALB optional | Approved ACM certificate in same region and `enable_public_alb=true`; DNS points to ALB if custom domain used | TLS/redirect smoke N/A or fails; public ALB not created |
| Full edge optional | `enable_edge_full_profile=true`, `enable_internal_alb=true`, Keycloak issuer/audience; optional `enable_cloudfront` | Edge sections N/A or `/health`/JWT smoke fails |
| X-Ray/ELK optional | Only if separately approved/deployed (not created by reference 46 Terraform) | Mark N/A in evidence; do not claim traces/ELK exist |

### Path-prefix contract (fixed after audit — no path rewrite assumed)

ALB listener rules and API Gateway HTTP API forward the request path unchanged to the service. Each service therefore exposes its real controller paths:
- catalog `/v1/products*`, order `/v1/orders*`, inventory `/v1/inventory*`, payment `/v1/payments*`, invoice `/v1/invoices*`, audit `/v1/audit/records*`, notification `/v1/notifications*`, analytics `/v1/analytics*`.
- Internal ALB `/health` is a **fixed 200 JSON response** (`{"status":"ok","surface":"internal-alb"}`) and never reaches ECS; use it to prove API Gateway → VPC link → internal ALB path.
- Target groups check each task's `/health/live` internally on port 8080; the app also exposes `/health/ready`, `/actuator/info` and `/actuator/prometheus`, but **ALB/edge do not expose `/health/ready` or `/actuator/*` by default** (no public admin/health surface). Verify readiness through target health (`healthy`), ECS task health/logs, and the service's JWT-protected `/v1/...` response; if you need a direct private readiness curl, use an approved VPC-internal diagnostic path/runbook, not a public rule.
- API Gateway routes are `GET /health` (authorization NONE → internal ALB fixed 200) and `ANY /v1/{proxy+}` (authorization JWT → same internal ALB, which then routes by service prefix). WAF critical rule prefix is `/v1/payments` default (`critical_route_prefix`).

### Obtain an approved Keycloak test token safely (template — NOT executed while creating this guide)

Use an approved Keycloak test client/user and keep secrets in shell variables from your secure approved source; never paste token/secret into evidence. Example for client-credentials token (replace placeholders; optional claim decode prints only safe metadata):
```bash
TOKEN_ENDPOINT="https://<approved-keycloak-host>/realms/<approved-realm>/protocol/openid-connect/token"
CLIENT_ID="<approved-test-client-id>"
CLIENT_SECRET="<approved-test-client-secret-from-secure-store>"
TOKEN="$(curl -sS -X POST "$TOKEN_ENDPOINT" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "grant_type=client_credentials" \
  --data-urlencode "client_id=$CLIENT_ID" \
  --data-urlencode "client_secret=$CLIENT_SECRET" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')"
if [ -z "$TOKEN" ]; then echo "FAILED to obtain token (check client/secret/audience)" >&2; fi
python3 - "$TOKEN" <<'PY'
import base64, json, sys
token=sys.argv[1]
payload=token.split('.')[1]
payload += '=' * (-len(payload) % 4)
claims=json.loads(base64.urlsafe_b64decode(payload))
print({k: claims.get(k) for k in ['iss','aud','azp','scope','exp']})
PY
unset CLIENT_SECRET
```
For a user/password test token, use `grant_type=password` with an approved test user (never real customer credentials); for BFF/browser flows use reference 40 flow. If Keycloak returns `invalid_client`/`unauthorized_client`, verify the client exists, secret matches, service account/client roles and audience mapper are configured in Keycloak (external prerequisite, reference 46 step 7/62).

## Smoke HTTP, JWT and 429 checks (live commands — NOT executed while creating this guide)

> Run only after approved deployment and with an approved test user/token in an approved environment. Prefer read-only GET endpoints; do not create/delete business data. Replace `<approved-payment-id>` with a safe read path/id or any path under `/v1/payments` for WAF testing (WAF blocks before app). Keep requests small; stop burst tests immediately. Never paste tokens into evidence/logs.

### A. Full edge profile (API Gateway HTTP API + VPC link v2 + internal ALB)

```bash
EDGE_URL="$(cd 05_INFRASTRUCTURE/terraform/environments/aws-dev && terraform output -raw edge_api_invoke_url)"
EDGE_URL="${EDGE_URL%/}"
case "$EDGE_URL" in https://*.execute-api.*.amazonaws.com) echo "edge url shape OK";; *) echo "check edge_api_invoke_url";; esac
# 1) Unauthenticated health through API GW -> VPC link -> internal ALB fixed 200:
curl -sS -i "$EDGE_URL/health"
# 2) Missing token must be rejected by JWT authorizer (401/403), not reach backend:
curl -sS -i "$EDGE_URL/v1/products?limit=1" | head -n 20
# 3) With an approved Keycloak token for correct audience:
TOKEN="<approved-access-token>"
curl -sS -i "$EDGE_URL/v1/products?limit=1" -H "Authorization: Bearer $TOKEN" | head -n 30
# 4) Wrong-audience or expired/invalid token must be rejected (401/403):
BAD_TOKEN="<approved-wrong-audience-or-expired-test-token>"
curl -sS -i "$EDGE_URL/v1/products?limit=1" -H "Authorization: Bearer $BAD_TOKEN" | head -n 20
unset TOKEN BAD_TOKEN
```
**Expected:** `/health` 200 JSON `{"status":"ok","surface":"internal-alb"}`; no token 401/403; valid token reaches catalog (`GET /v1/products?limit=1` returns a product page JSON 200 or an application error only if catalog dependencies are misconfigured; 401/403/5xx is not success); wrong audience 401/403; response does not leak stack traces/tokens. **Errors:** `/health` 404/502/503 = internal ALB rule/target health/VPC link issue; no-token 200 = authorizer route missing (security FAIL); valid token 401 = issuer/audience/token mismatch; valid token 404 = path/route/controller mismatch (check you used `/v1/products`, not `/api/...`); 403 from WAF = rate/IP/managed rule block (inspect WAF sampled requests).

### B. Public ALB minimal profile (only if enabled)

```bash
# Reference 46 environment output does NOT have public_alb_dns_name; read DNS from ELBv2 read-only:
PUBLIC_ALB_DNS="$(aws elbv2 describe-load-balancers --names tf-aws-dev-public \
  --profile "$AWS_PROFILE" --region "$AWS_REGION" --query 'LoadBalancers[0].DNSName' --output text 2>/dev/null || true)"
echo "PUBLIC_ALB_DNS=${PUBLIC_ALB_DNS:-NOT_ENABLED}"
# HTTP 80 should redirect to HTTPS (301):
curl -sS -I "http://${PUBLIC_ALB_DNS}/v1/products?limit=1"
# HTTPS 443 with approved token:
TOKEN="<approved-access-token>"
curl -sS -i "https://${PUBLIC_ALB_DNS}/v1/products?limit=1" -H "Authorization: Bearer $TOKEN" | head -n 30
unset TOKEN
```
**Expected:** HTTP 301 Location `https://...`; HTTPS certificate valid (do not use `-k` — it would hide TLS errors), TLS1.3/1.2 negotiated; service returns product page 200 (or service auth error if token audience/scope wrong), not ALB 502/503, not 404 from wrong `/api/...` path. **Errors:** TLS error = ACM cert/DNS mismatch or wrong DNS; 502/503/504 = target unhealthy/timeouts/security group; 404 on `/v1/products?limit=1` = listener rule/target mismatch; redirect loop = wrong listener/port; `PUBLIC_ALB_DNS=NOT_ENABLED` = public ALB profile not enabled (N/A, not failure).

### C. Rate limit / 429 checks (only with approval and small bounded loop)

Terraform reference 46 configures three different guards; test them separately so you know which one produced 429:
1. **API Gateway stage throttle**: `api_throttle_rate_limit` default 50 rps, `api_throttle_burst_limit` default 100; returns 429 from API Gateway (body/header format is AWS-generated; may include rate limit headers).
2. **WAF global per-IP rate rule**: `waf_rate_limit` default 2000 per `waf_evaluation_window_sec` 300s on any path.
3. **WAF critical route rule**: `critical_route_prefix` default `/v1/payments`, `critical_waf_rate_limit` default 200 per 300s, custom response **429 JSON** `{"error":"rate_limited","message":"Too many requests"}`.

**Important:** If you blast >100 requests instantly with default API Gateway burst 100, API Gateway throttles before WAF critical limit 200 and you will see API Gateway 429 rather than WAF's `rate_limited` body. To observe **WAF** critical 429 with default limits, either (a) use an approved lab config with `api_throttle_burst_limit` >= 300 and `api_throttle_rate_limit` >= 100 (cost/abuse review required) then burst > critical limit, or (b) pace requests below API Gateway rate (e.g. ~25 rps with `sleep 0.04`) while sending >200 requests to `/v1/payments/...` within 300s; WAF rule propagation/counting may take a short time, so continue only within approved bounded test and inspect WAF metrics/sampled requests. Stop as soon as you see 429; do not run in shared/prod accounts.

```bash
# Test 1: API Gateway throttle (bounded rapid burst; expect 429 from API Gateway at default burst 100):
for i in $(seq 1 160); do
  code=$(curl -sS -o /tmp/api-throttle-body.txt -w "%{http_code}" "$EDGE_URL/v1/products?limit=1" -H "Authorization: Bearer $TOKEN")
  echo "$i $code" >> /tmp/api-throttle-summary.txt
done
sort /tmp/api-throttle-summary.txt | uniq -c
grep -c ' 429' /tmp/api-throttle-summary.txt || true
head -c 200 /tmp/api-throttle-body.txt; echo

# Test 2: WAF critical route rate rule (only after approved config/plan above; path /v1/payments):
APPROVED_BURST=220
for i in $(seq 1 "$APPROVED_BURST"); do
  code=$(curl -sS -o /tmp/edge-waf-429-body.json -w "%{http_code}" "$EDGE_URL/v1/payments/<approved-payment-id>" -H "Authorization: Bearer $TOKEN")
  echo "$i $code $(head -c 120 /tmp/edge-waf-429-body.json | tr '\n' ' ')" >> /tmp/edge-waf-429-summary.txt
  sleep 0.04
done
grep -c ' 429 ' /tmp/edge-waf-429-summary.txt || true
head -c 300 /tmp/edge-waf-429-body.json; echo
# Stop immediately; confirm WAF Console -> tf-aws-dev-edge-waf -> Sampled requests / BlockedRequests metric and no service overload:
aws logs filter-log-events --log-group-name /aws/ecs/tf-aws-dev/payment --filter-pattern 'ERROR' --max-items 20 \
  --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
```
**Expected:** Test 1 yields 429 from API Gateway throttle during rapid burst; Test 2 yields 429 with `rate_limited` JSON after WAF critical threshold, WAF sampled requests/blocked metrics show blocking, and payment service logs do not show overload/5xx. **Normal vs error:** 429 before all requests = limit too low/previous traffic already in window, not necessarily bug; no 429 at all in Test 1 = API throttle config missing/higher than expected or burst too slow; no WAF 429 in Test 2 = WAF not associated/prefix mismatch/limit higher than sent or too slow (check Console WAF rules/association and metric); 403 instead of 429 = WAF custom response not applied; 5xx/errors in logs = load issue, stop test; body `rate_limited` absent in Test 1 is expected because API Gateway generated it.

## Troubleshooting matrix — what is normal vs error

| Symptom | Likely cause | Normal or error | Read-only check | Fix reference (do not mutate during verification) |
|---|---|---|---|---|
| ECS task `ImagePullBackOff` / `CannotPullContainerError` | Image tag not pushed, immutable tag mismatch, no egress to ECR, execution role issue | Error | ECR images/tag; task stopped reason; VPC endpoints/NAT; execution role policy | Reference 46 push correct image tag/digest or enable approved egress; re-apply/redeploy only with approval |
| ECS task stops with DB connection/Flyway failure | 7 service DBs not created, wrong DB_URL/secret, RDS SG/network/egress, RDS still creating | Error | RDS status/public/secret; Query Editor `pg_database`; task logs; RDS SG | Run approved `bootstrap-service-databases.sql`; fix secrets/network via reference 46 approved apply |
| Service logs Kafka/OAuth connection refused | `kafka_bootstrap_servers`/`oauth_issuer_uri` placeholder or unreachable; Kafka/Keycloak not ready; no egress/DNS | Error | Task env in task definition; logs; VPC route/NAT/endpoints; DNS | Reference 62/Keycloak prerequisites; update approved tfvars and apply |
| Target health `unhealthy` / `Target.ResponseCodeMismatch` | `/health/live` not 200, wrong port 8080, SG mismatch, app not started | Error (temporary during startup) | Target health reason; task logs; ALB SG/ECS SG rules; curl via edge `/health` | Fix app prerequisites/SG via reference 46; do not open public ports |
| Edge `/health` 404/502/503 | API GW route/VPC link not enabled, internal ALB listener/health rule missing, target unhealthy | Error | API Gateway routes/integration/VPC link; internal ALB rules/target health | Reference 46 edge/internal ALB approved apply |
| No-token API request returns 200 | Route authorizer missing/misconfigured | Security error | API Gateway routes Authorization | Fix reference 46 edge authorizer/route; treat as release blocker |
| Valid token returns 401/403 | Issuer/audience/scope mismatch; expired/wrong token; Keycloak client config | Error (after config check; 403 from WAF is different) | API authorizer config; WAF sampled requests; service logs | Correct Keycloak token/audience/scope or extra secrets via approved config; reference 46/62 |
| No 429 during approved burst | WAF not associated/limit too high/scope prefix mismatch; API throttle higher than burst rate | Error if expected throttle guard | Console WAF rules/association; API stage throttles `/tmp/edge-429-summary.txt` | Fix limits/association via reference 46 approved apply; do not run bigger blind bursts |
| Alarm count 43 vs 27 mismatch | ALB disabled/enabled difference or missing observability module | Expected difference: 43 with ALB, 27 without; otherwise error | Outputs/alarm names in Console; Terraform output `observability_alarm_count` | Reference 46 approved apply to reconcile |
| SNS email subscription `PendingConfirmation` | Owner has not clicked confirmation link | Normal until confirmed | SNS subscriptions list / inbox | Confirm in approved inbox; do not expose email in evidence |
| Budget data zero/missing | Billing/cost data lags (hours); Cost Explorer not enabled; budget created recently | Normal initially, investigate if persists | Budgets/Cost Explorer date range/timezone; approved budget setup | Reference 44 billing setup; wait/recheck; never claim zero cost |
| X-Ray/ELK empty or N/A | Not deployed by reference 46 Terraform | Expected N/A unless separately deployed | CloudWatch X-Ray console / local ELK reference 39 | Reference 48 for visualizations; do not claim traces/ELK exist |
| Residual NAT/EIP/ALB/CloudFront after pause | Paid features still enabled or not torn down; ECS tasks still running | Cost error/residual finding | Cost Explorer by service; EC2/NAT/EIP/ALB/CloudFront/API/WAF lists; ECS desired counts | Scale ECS to 0/disable features with approval; teardown only per reference 52 destroy plan |

## Evidence, cost and teardown gate

- **Evidence:** copy `platform/aws-console-verification/evidence-template.md` to secure/ignored storage, fill all 22 rows with redacted observed values, commands/Console paths, PASS/FAIL/N/A, sign-off. Never commit tokens, secret values, real customer/PII data, raw Terraform state, unrestricted screenshots or unredacted account/organization details.
- **Budgets/Cost Explorer Console paths:** **Billing and Cost Management → Budgets** (budget name/limit/alerts/notifications), **Cost Explorer** (group by Service, filter date range/timezone, tags `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`), **Cost allocation tags** (activate tags if needed; activation itself is an account setting, not part of read-only verification), **Bills** (current month by service). Costs may lag hours; verify no unexpected NAT gateway/Elastic IP/public ALB/CloudFront/API Gateway/WAF/interface endpoints/Fargate tasks when supposed to be off.
- **Residual before leaving:** stop any smoke traffic; if pausing for the day, scale ECS desired counts to 0 only under approved operational action (reference 52 runbook); note RDS/S3/KMS/Secrets/CloudWatch retention/logs may continue small costs; ALB/NAT/EIP/CloudFront/API Gateway/WAF/interface endpoints bill while they exist; ECR storage and CloudWatch log ingestion accrue. No zero-cost claim.
- **Teardown:** reference 52 owns destroy plan, typed confirmation, teardown order (ECS to 0 → edge/CloudFront/API/WAF → ALB → NAT/EIP → RDS/snapshots → DynamoDB backups/PITR → S3 buckets/versions → ECR images → logs/alarms/SNS → KMS/Secrets recovery windows → bootstrap state only after env state removed), residual check and billing lag. Reference 47 does not destroy anything.

## File tree (reference 47 local artifacts)

```text
04_APPLICATION/ecommerce-platform/
├── docs/
│   ├── 47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md   NEW
│   └── SERVICE_REFERENCE_MAP.md                                               UPDATED (row 47 status/pointer 48)
└── platform/aws-console-verification/
    ├── README.md                                                              NEW
    ├── evidence-template.md                                                   NEW
    ├── readonly-stack-checks.sh                                               NEW (read-only, bash -n checked)
    └── validate_console_bundle.py                                             NEW (offline validator)
```

## Complete file-purpose table (reference 47 changed/new files)

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/README.md` | NEW | Reference 47 verification bundle README: files, offline validation, approved read-only AWS usage and no-mutation/no-secret rules. |
| `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/evidence-template.md` | NEW | Fillable verification evidence template covering 22 areas, sign-off, teardown/residual, redaction and PENDING status. |
| `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/readonly-stack-checks.sh` | NEW | Account-guarded read-only AWS CLI walkthrough: identity, state-related buckets/KMS reads, network, ECR, ECS/logs, ALB/target health, RDS, DynamoDB, S3, KMS, Secrets metadata, API Gateway/WAF/CloudFront/ACM/Route53, CloudWatch/SNS, Budgets/Cost Explorer; no mutating calls or secret values. |
| `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/validate_console_bundle.py` | NEW | Offline validator for doc 47 and bundle: required topics, Mermaid blocks, bash -n, no-mutation guard, evidence template, exact full-file sections; never calls AWS. |
| `04_APPLICATION/ecommerce-platform/docs/47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md` | NEW | This complete AWS Console click-through + read-only CLI verification guide, baby-step story analogy, 7 Mermaid diagrams, smoke/JWT/429 commands, troubleshooting, cost/residual and turn record. |
| `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | UPDATED | Row 47 marked local doc/bundle created + offline validated (AWS verification not executed); roadmap/queue/log/pointer next 48; turn record added. |

## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact location/content (line numbers in current file) |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/README.md` | NEW | Full bundle README lines 1–43: files, offline validation, approved read-only usage, no-mutation/no-secret rules. |
| `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/evidence-template.md` | NEW | Lines 1–48: metadata, 22-row PENDING evidence table, sign-off/teardown/redaction fields. |
| `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/readonly-stack-checks.sh` | NEW | Lines 1–150: account guard (lines 19–31), `aws_ro` read-only wrapper (lines 24–26), section 0 identity, sections 1–13 network/ECR/ECS/ALB/RDS/DynamoDB/S3/KMS/Secrets/API/WAF/CloudFront/ACM/Route53/CloudWatch/SNS/Budgets/CE, final no-change reminder. |
| `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/validate_console_bundle.py` | NEW | Lines 1–94: doc Mermaid/required-topic checks, script `bash -n`/no-mutation/no-secret checks, evidence template tokens, exact full-file section match. |
| `04_APPLICATION/ecommerce-platform/docs/47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md` | NEW | This document (clear classification, story/analogy, 18-step baby guide, 7 Mermaid diagrams, Console/CLI per area, smoke/JWT/429, troubleshooting, cost/residual, full bundle files, evidence, limitations, turn record). |
| `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | UPDATED | Row 47 status local doc/bundle created + offline validated (AWS Console/CLI NOT executed); ordered queue/log/roadmap/pointer next 48; turn record appended. |

### Dependencies and configurations

- No Terraform, Java, Gradle, lockfile, SQL or cloud configuration changed by reference 47. Bundle scripts use only AWS CLI v2 read-only commands and Python standard library.
- Verification assumes deployed stack from references 44/45/46; optional profiles (public ALB, full edge/CloudFront, Multi-AZ/Aurora, X-Ray/ELK) must be marked N/A if not enabled rather than faked.
- Default names used by checks: `tf-aws-dev-vpc`, subnets `tf-aws-dev-public-1/2`/`private-1/2`, SGs `tf-aws-dev-alb`, `tf-aws-dev-internal-alb`, `tf-aws-dev-ecs-services`, `tf-aws-dev-rds-postgres`, target groups `tf-aws-dev-<service>`, ECS cluster `tf-aws-dev-cluster`, log groups `/aws/ecs/tf-aws-dev/<service>`, RDS `tf-aws-dev-postgres`, DynamoDB `tf-aws-dev-catalog`, buckets `tf-aws-dev-<bucket>-<account>` + `tf-aws-dev-alb-logs-<account>`, KMS alias `alias/tf-aws-dev-platform`, secrets `tf-aws-dev/payment-webhook-secret`/`notification-receipt-secret`, API `tf-aws-dev-edge-http-api`, VPC link `tf-aws-dev-edge-vpc-link`, WAF `tf-aws-dev-edge-waf`, dashboard `tf-aws-dev-runtime`, SNS `tf-aws-dev-runtime-alarms`. If your approved `name_prefix`/`environment` differs, adjust names consistently in Console/CLI and record in evidence.

## Complete file contents (copy-paste full current bundle files)

### File 1: `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/README.md`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/README.md`

Status: `NEW` — Reference 47 verification bundle README: files, offline validation, approved read-only AWS usage and no-mutation/no-secret rules.

````text
# AWS Console/CLI verification bundle (reference 47)

This bundle supports the read-only verification guide in
`docs/47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`.
It never creates, changes or deletes AWS resources. No AWS call was executed while creating this
bundle; every AWS command is a human-run template that requires an approved account/region/profile and
a deployed stack from references 44, 45 and 46.

## Files

- `readonly-stack-checks.sh` — optional read-only CLI walkthrough with an account guard. It uses only
  `describe-*`, `list-*`, `get-*`, `head-bucket` and `filter/tail` style reads. It never prints secret
  values. It is not a replacement for the Console clickthrough; it produces evidence for the template.
- `evidence-template.md` — copy this to an ignored/secure evidence location before filling observed
  results. Never paste secret values, tokens, full ARNs containing sensitive IDs if policy forbids it,
  or customer/PII data.
- `validate_console_bundle.py` — offline validator: checks this doc and bundle, required topics,
  Mermaid starter blocks, read-only script static assertions and `bash -n`, and exact full-file
  sections in doc 47. It does not call AWS.

## Run offline validation

```bash
cd 04_APPLICATION/ecommerce-platform
python3 platform/aws-console-verification/validate_console_bundle.py
bash -n platform/aws-console-verification/readonly-stack-checks.sh
```

## Run read-only AWS checks (only after approved deployment)

```bash
cd 04_APPLICATION/ecommerce-platform
AWS_PROFILE=course-dev AWS_REGION=us-east-1 EXPECTED_ACCOUNT_ID=111122223333 \
  ./platform/aws-console-verification/readonly-stack-checks.sh | tee /tmp/aws-console-verification-evidence.txt
```

Before running: complete reference 44 approval, deploy references 45/46 (or explicitly expect missing
optional resources such as public ALB/edge/CloudFront), confirm the caller account matches
`EXPECTED_ACCOUNT_ID`, and record the date/operator/budget/teardown owner in `evidence-template.md`.
The script prints warnings for optional/missing resources and exits non-zero only when the account
guard fails or the AWS CLI invocation is invalid. It does **not** run Terraform, image pushes, SQL,
teardown or any write operation. Do not claim live verification until you actually run it and attach
redacted output.
````

### File 2: `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/evidence-template.md`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/evidence-template.md`

Status: `NEW` — Fillable verification evidence template covering 22 areas, sign-off, teardown/residual, redaction and PENDING status.

````text
# Reference 47 — AWS Console/CLI verification evidence template

> Copy this file to an ignored/secure location. Do not commit real account IDs, tokens, secret values,
> customer PII or unrestricted screenshots. Record only approved/redacted evidence.

- Date (UTC):
- Operator:
- Approved AWS account ID:
- Approved region:
- AWS SSO profile used:
- Reference 44 approval checklist signed: [ ] yes [ ] no
- Reference 45 bootstrap/base applied: [ ] yes [ ] no
- Reference 46 runtime profile applied: [ ] internal ALB [ ] public ALB minimal [ ] full edge [ ] CloudFront
- Reference 46 runtime desired counts and image tags/digests:
- Budget/teardown owner and expiry:
- Reference 52 teardown runbook reviewed: [ ] yes [ ] no

| # | Verification area | Console path or CLI command used | Observed result (redacted) | Expected result | Status PASS/FAIL/N/A | Notes / follow-up |
|---:|---|---|---|---|---|---|
| 1 | Caller identity/account guard | IAM Identity Center -> AWS account -> role; `aws sts get-caller-identity` | PENDING | Approved account ID, SSO assumed-role ARN, no root/IAM access key | PENDING | |
| 2 | Terraform state/outputs | S3 -> bucket `ecommerce-bootstrap-tfstate-<account>`; `aws s3api get-bucket-versioning/get-bucket-encryption/get-public-access-block` | PENDING | Versioning enabled, SSE-KMS, public access blocked, TLS/KMS policy present | PENDING | |
| 3 | KMS platform key | KMS -> Customer managed keys -> `alias/tf-aws-dev-platform` | PENDING | Key enabled, rotation enabled, alias correct | PENDING | |
| 4 | VPC/subnets/routes | VPC -> Your VPCs/Subnets/Route tables | PENDING | `tf-aws-dev-vpc`, 2 public + 2 private subnets, public auto-assign IP false | PENDING | |
| 5 | Security groups | VPC -> Security groups | PENDING | ALB 80/443 approved CIDRs; internal ALB 80 VPC only; ECS 8080 from ALB SGs; RDS 5432 from ECS SG only; no 0.0.0.0/0 DB | PENDING | |
| 6 | Egress/NAT/EIP/VPC endpoints | VPC -> NAT gateways/Elastic IPs/Endpoints | PENDING | S3 + DynamoDB gateway endpoints; NAT/interface endpoints only if approved/costed | PENDING | |
| 7 | ECR repositories/images | ECR -> Repositories -> `tf-aws-dev/<service>` | PENDING | 8 repos immutable/scan-on-push/SSE-KMS; image digest and tag present | PENDING | |
| 8 | ECS cluster/services/tasks | ECS -> Clusters -> `tf-aws-dev-cluster` -> Services/Tasks | PENDING | 8 services running as approved, tasks private (no public IP), desired/running match | PENDING | |
| 9 | ECS logs | CloudWatch -> Log groups -> `/aws/ecs/tf-aws-dev/<service>` | PENDING | JSON logs with correlation/trace fields; no secrets/PII; startup errors explained | PENDING | |
| 10 | ALB/target groups/health | EC2 -> Load balancers/Target groups | PENDING | Internal ALB scheme internal; optional public ALB scheme internet-facing + HTTPS443; targets healthy `/health/live` | PENDING | |
| 11 | ALB access logs | S3 -> `tf-aws-dev-alb-logs-<account>` | PENDING | Versioned/SSE-KMS/public-blocked/TLS-only; log objects arriving if traffic | PENDING | |
| 12 | RDS PostgreSQL | RDS -> Databases -> `tf-aws-dev-postgres` | PENDING | Available, private/publicly accessible false, encrypted, backups as approved; 7 service databases initialized | PENDING | |
| 13 | DynamoDB catalog | DynamoDB -> Tables -> `tf-aws-dev-catalog` | PENDING | PK/SK + GSI1, PAY_PER_REQUEST, KMS, PITR, stream NEW_AND_OLD_IMAGES | PENDING | |
| 14 | S3 buckets | S3 -> `tf-aws-dev-invoice-documents-<account>`, `audit-archive`, `flink-checkpoints` | PENDING | Versioning, SSE-KMS, public access blocked, lifecycle, TLS-only policy | PENDING | |
| 15 | Secrets Manager | Secrets Manager -> `tf-aws-dev/*` | PENDING | Secret containers present; values populated outside Terraform; no secret value printed | PENDING | |
| 16 | API Gateway/VPC link/JWT | API Gateway -> APIs -> `tf-aws-dev-edge-http-api` -> Routes/Authorizers/Stages | PENDING | VPC link integration, JWT authorizer, `ANY /api/{proxy+}` JWT, `/health` NONE, stage throttles, access logs | PENDING | |
| 17 | WAF/CloudFront | WAF & Shield -> Web ACLs; CloudFront -> Distributions | PENDING | WAF global and critical `/api/payment/` rate rules 429; CloudFront CachingDisabled/HTTPS only if enabled | PENDING | |
| 18 | CloudWatch alarms/dashboard/SNS | CloudWatch -> Alarms/Dashboards; SNS -> Topics | PENDING | `tf-aws-dev-runtime` dashboard; 43 alarms with ALB or 27 without; SNS confirmed if email enabled | PENDING | |
| 19 | Health/JWT smoke tests | `curl` commands in doc 47 | PENDING | `/health` 200; missing/wrong JWT 401/403; valid token reaches service; no public DB/admin | PENDING | |
| 20 | Rate-limit 429 check | Approved burst against payment path or stage | PENDING | HTTP 429 JSON `rate_limited`; WAF/API metrics show block/throttle; service not overloaded | PENDING | |
| 21 | Budgets/Cost Explorer/residual | Billing and Cost Management -> Budgets/Cost Explorer; read-only CLI | PENDING | Approved budget/alarms visible; costs explained; no unexpected NAT/ALB/CloudFront/Fargate while paused | PENDING | |
| 22 | Teardown/residual (later) | Reference 52 lifecycle runbook | PENDING | ECS scaled to 0 before destroy; destroy plan reviewed; residual check recorded; billing lag acknowledged | PENDING | |

## Sign-off

- Overall result: PASS / FAIL / PARTIAL (list failed rows):
- Unexpected findings / security concerns:
- Cleanup/teardown follow-up date:
- Evidence storage location (secure/redacted):
````

### File 3: `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/readonly-stack-checks.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/readonly-stack-checks.sh`

Status: `NEW` — Account-guarded read-only AWS CLI walkthrough: identity, state-related buckets/KMS reads, network, ECR, ECS/logs, ALB/target health, RDS, DynamoDB, S3, KMS, Secrets metadata, API Gateway/WAF/CloudFront/ACM/Route53, CloudWatch/SNS, Budgets/Cost Explorer; no mutating calls or secret values.

````text
#!/usr/bin/env bash
# Reference 47 read-only AWS Console/CLI verification helper.
# HUMAN-RUN ONLY after approved deployment of references 44/45/46.
# It never runs Terraform, never changes/deletes resources and never prints secret values.
set -uo pipefail

PROFILE="${AWS_PROFILE:-}"
REGION="${AWS_REGION:-}"
EXPECTED_ACCOUNT_ID="${EXPECTED_ACCOUNT_ID:-}"
REGION="${REGION:-us-east-1}"

if [[ -z "$PROFILE" || -z "$EXPECTED_ACCOUNT_ID" ]]; then
  echo "Usage: AWS_PROFILE=<sso-profile> AWS_REGION=<region> EXPECTED_ACCOUNT_ID=<12-digit-approved-account> $0" >&2
  exit 2
fi
if ! [[ "$EXPECTED_ACCOUNT_ID" =~ ^[0-9]{12}$ ]]; then
  echo "EXPECTED_ACCOUNT_ID must be 12 digits" >&2
  exit 2
fi

aws_ro() {
  aws --profile "$PROFILE" --region "$REGION" --no-cli-pager "$@"
}

section() {
  echo
  echo "=================================================================="
  echo "$1"
  echo "=================================================================="
}

section "0. Identity/account guard (read-only)"
ACTUAL_ACCOUNT_ID="$(aws_ro sts get-caller-identity --query Account --output text 2>/dev/null || true)"
if [[ "$ACTUAL_ACCOUNT_ID" == "" ]]; then
  echo "ERROR: could not read caller identity. Run aws sso login --profile $PROFILE first." >&2
  exit 1
fi
if [[ "$ACTUAL_ACCOUNT_ID" != "$EXPECTED_ACCOUNT_ID" ]]; then
  echo "ERROR: account mismatch. Expected $EXPECTED_ACCOUNT_ID but profile $PROFILE is $ACTUAL_ACCOUNT_ID. Refusing to continue." >&2
  exit 1
fi
aws_ro sts get-caller-identity --query '{Account:Account,Arn:Arn,UserId:UserId}' --output table || true

STATE_BUCKET="ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}"
echo "--- state bucket metadata: $STATE_BUCKET ---"
aws_ro s3api head-bucket --bucket "$STATE_BUCKET" >/dev/null 2>&1 && echo "STATE_BUCKET_HEAD=OK" || echo "STATE_BUCKET_HEAD=NOT_FOUND_OR_NO_ACCESS"
aws_ro s3api get-bucket-versioning --bucket "$STATE_BUCKET" --output json || true
aws_ro s3api get-bucket-encryption --bucket "$STATE_BUCKET" --output json || true
aws_ro s3api get-public-access-block --bucket "$STATE_BUCKET" --output json || true

section "1. Network: VPC, subnets, routes, security groups, endpoints, NAT/EIP, flow logs"
VPC_ID="$(aws_ro ec2 describe-vpcs --filters 'Name=tag:Name,Values=tf-aws-dev-vpc' --query 'Vpcs[0].VpcId' --output text 2>/dev/null || true)"
echo "VPC_ID=${VPC_ID:-NOT_FOUND}"
aws_ro ec2 describe-vpcs --filters 'Name=tag:Name,Values=tf-aws-dev-vpc' --query 'Vpcs[].{VpcId:VpcId,Cidr:CidrBlock,State:State,Default:IsDefault}' --output table || true
if [[ "$VPC_ID" != "" && "$VPC_ID" != "None" ]]; then
  aws_ro ec2 describe-subnets --filters "Name=vpc-id,Values=$VPC_ID" --query 'Subnets[].{Name:Tags[?Key==`Name`].Value|[0],Cidr:CidrBlock,AZ:AvailabilityZone,MapPublicIp:MapPublicIpOnLaunch,State:State}' --output table || true
  aws_ro ec2 describe-route-tables --filters "Name=vpc-id,Values=$VPC_ID" --query 'RouteTables[].{Name:Tags[?Key==`Name`].Value|[0],Routes:Routes[].{Dest:DestinationCidrBlock,GW:GatewayId,NAT:NatGatewayId,State:State}}' --output json || true
  aws_ro ec2 describe-security-groups --filters "Name=vpc-id,Values=$VPC_ID" --query 'SecurityGroups[].{Name:GroupName,Id:GroupId,Ingress:IpPermissions,Egress:IpPermissionsEgress}' --output json || true
  aws_ro ec2 describe-vpc-endpoints --filters "Name=vpc-id,Values=$VPC_ID" --query 'VpcEndpoints[].{Id:VpcEndpointId,Type:VpcEndpointType,Service:ServiceName,State:State,Subnets:SubnetIds}' --output table || true
  aws_ro ec2 describe-nat-gateways --filter "Name=vpc-id,Values=$VPC_ID" --query 'NatGateways[].{Id:NatGatewayId,State:State,Subnet:SubnetId,PublicIp:NatGatewayAddresses[0].PublicIp}' --output table || true
  aws_ro ec2 describe-flow-logs --filter "Name=resource-id,Values=$VPC_ID" --query 'FlowLogs[].{Id:FlowLogId,Status:FlowLogStatus,Traffic:TrafficType,LogGroup:LogGroupName}' --output table || true
fi
aws_ro ec2 describe-addresses --query 'Addresses[].{PublicIp:PublicIp,AllocationId:AllocationId,AssociationId:AssociationId}' --output table || true

section "2. ECR repositories and latest image metadata"
for svc in catalog order inventory payment invoice audit notification analytics; do
  echo "--- tf-aws-dev/$svc ---"
  aws_ro ecr describe-repositories --repository-names "tf-aws-dev/$svc" --query 'repositories[].{Name:repositoryName,Uri:repositoryUri,TagMutability:imageTagMutability,ScanOnPush:imageScanningConfiguration.scanOnPush,Encryption:encryptionConfiguration.encryptionType}' --output table || true
  aws_ro ecr describe-images --repository-name "tf-aws-dev/$svc" --query 'max_by(imageDetails, &imagePushedAt).{Tags:imageTags,Digest:imageDigest,PushedAt:imagePushedAt,SizeMB:imageSizeInBytes}' --output json || true
done

section "3. ECS cluster, services, tasks and log streams"
aws_ro ecs describe-clusters --clusters tf-aws-dev-cluster --query 'clusters[].{Name:clusterName,Status:status,Arn:clusterArn,Settings:settings}' --output table || true
aws_ro ecs list-services --cluster tf-aws-dev-cluster --output table || true
aws_ro ecs describe-services --cluster tf-aws-dev-cluster --services catalog order inventory payment invoice audit notification analytics --query 'services[].{Name:serviceName,Status:status,Desired:desiredCount,Running:runningCount,Pending:pendingCount,TaskDefinition:taskDefinition,LaunchType:launchType}' --output table || true
aws_ro ecs list-tasks --cluster tf-aws-dev-cluster --output table || true
for svc in catalog order inventory payment invoice audit notification analytics; do
  echo "--- log group /aws/ecs/tf-aws-dev/$svc ---"
  aws_ro logs describe-log-streams --log-group-name "/aws/ecs/tf-aws-dev/$svc" --order-by LastEventTime --descending --max-items 3 --query 'logStreams[].{Stream:logStreamName,LastEvent:lastEventTimestamp,StoredBytes:storedBytes}' --output table || true
done

section "4. ALB, target groups and target health"
aws_ro elbv2 describe-load-balancers --query "LoadBalancers[?starts_with(LoadBalancerName, 'tf-aws-dev')].{Name:LoadBalancerName,Scheme:Scheme,Type:Type,DNS:DNSName,State:State.Code,Vpc:VpcId}" --output table || true
aws_ro elbv2 describe-target-groups --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].{Name:TargetGroupName,Port:Port,Protocol:Protocol,TargetType:TargetType,HealthPath:HealthCheckPath,HealthyThreshold:HealthyThresholdCount,UnhealthyThreshold:UnhealthyThresholdCount}" --output table || true
for tg in $(aws_ro elbv2 describe-target-groups --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].TargetGroupArn" --output text 2>/dev/null || true); do
  echo "--- target health $tg ---"
  aws_ro elbv2 describe-target-health --target-group-arn "$tg" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason,Description:TargetHealth.Description}' --output table || true
done

section "5. RDS PostgreSQL"
aws_ro rds describe-db-instances --db-instance-identifier tf-aws-dev-postgres --query 'DBInstances[].{Id:DBInstanceIdentifier,Class:DBInstanceClass,Engine:Engine,Version:EngineVersion,Status:DBInstanceStatus,Public:PubliclyAccessible,Encrypted:StorageEncrypted,KmsKey:KmsKeyId,MultiAZ:MultiAZ,BackupDays:BackupRetentionPeriod,DeletionProtection:DeletionProtection,Endpoint:Endpoint.Address,Port:Endpoint.Port,MasterSecretArn:MasterUserSecret.SecretArn}' --output table || true

section "6. DynamoDB catalog table"
aws_ro dynamodb describe-table --table-name tf-aws-dev-catalog --query 'Table.{Name:TableName,Status:TableStatus,Billing:BillingModeSummary.BillingMode,Keys:KeySchema,GSI:GlobalSecondaryIndexes[].IndexName,StreamEnabled:StreamSpecification.StreamEnabled,StreamView:StreamSpecification.StreamViewType,SSE:SSEDescription.Status}' --output json || true
aws_ro dynamodb describe-continuous-backups --table-name tf-aws-dev-catalog --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.{Status:PointInTimeRecoveryStatus,Earliest:PointInTimeRecoveryAvailableTime}' --output table || true

section "7. S3 buckets metadata (read-only; no object dumps)"
for bucket in "tf-aws-dev-invoice-documents-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-audit-archive-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-flink-checkpoints-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-alb-logs-${EXPECTED_ACCOUNT_ID}"; do
  echo "--- $bucket ---"
  aws_ro s3api head-bucket --bucket "$bucket" >/dev/null 2>&1 && echo "HEAD_BUCKET=OK" || echo "HEAD_BUCKET=NOT_FOUND_OR_NO_ACCESS"
  aws_ro s3api get-bucket-versioning --bucket "$bucket" --output json || true
  aws_ro s3api get-bucket-encryption --bucket "$bucket" --output json || true
  aws_ro s3api get-public-access-block --bucket "$bucket" --output json || true
  aws_ro s3api get-bucket-lifecycle-configuration --bucket "$bucket" --output json || true
done

section "8. KMS platform key and aliases"
aws_ro kms describe-key --key-id alias/tf-aws-dev-platform --query 'KeyMetadata.{KeyId:KeyId,Arn:Arn,Enabled:Enabled,Description:Description,KeyState:KeyState,DeletionDate:DeletionDate}' --output table || true
KMS_KEY_ID="$(aws_ro kms describe-key --key-id alias/tf-aws-dev-platform --query 'KeyMetadata.KeyId' --output text 2>/dev/null || true)"
if [[ "$KMS_KEY_ID" != "" && "$KMS_KEY_ID" != "None" ]]; then
  aws_ro kms get-key-rotation-status --key-id "$KMS_KEY_ID" --output table || true
fi
aws_ro kms list-aliases --query "Aliases[?starts_with(AliasName, 'alias/tf-aws-dev')].{Alias:AliasName,Target:TargetKeyId}" --output table || true

section "9. Secrets Manager metadata (never prints secret values)"
for secret in tf-aws-dev/payment-webhook-secret tf-aws-dev/notification-receipt-secret; do
  aws_ro secretsmanager describe-secret --secret-id "$secret" --query '{Name:Name,ARN:ARN,KmsKeyId:KmsKeyId,RotationEnabled:RotationEnabled,DeletedDate:DeletedDate}' --output table || true
done

section "10. API Gateway HTTP API, VPC link, authorizer, routes, stage"
API_ID="$(aws_ro apigatewayv2 get-apis --query "Items[?Name=='tf-aws-dev-edge-http-api'].ApiId | [0]" --output text 2>/dev/null || true)"
echo "API_ID=${API_ID:-NOT_ENABLED}"
if [[ "$API_ID" != "" && "$API_ID" != "None" ]]; then
  aws_ro apigatewayv2 get-api --api-id "$API_ID" --query '{Id:ApiId,Name:Name,Protocol:ProtocolType,Endpoint:ApiEndpoint}' --output table || true
  aws_ro apigatewayv2 get-vpc-links --query "Items[?Name=='tf-aws-dev-edge-vpc-link'].{Id:VpcLinkId,Name:Name,Status:VpcLinkStatus,Subnets:SubnetIds,SecurityGroups:SecurityGroupIds}" --output table || true
  aws_ro apigatewayv2 get-authorizers --api-id "$API_ID" --query 'Items[].{Name:Name,Type:AuthorizerType,Issuer:JwtConfiguration.Issuer,Audience:JwtConfiguration.Audience}' --output table || true
  aws_ro apigatewayv2 get-routes --api-id "$API_ID" --query 'Items[].{Route:RouteKey,Auth:AuthorizationType,Authorizer:AuthorizerId,Target:Target}' --output table || true
  aws_ro apigatewayv2 get-stages --api-id "$API_ID" --query 'Items[].{Stage:StageName,AutoDeploy:AutoDeploy,ThrottleRate:DefaultRouteSettings.ThrottlingRateLimit,ThrottleBurst:DefaultRouteSettings.ThrottlingBurstLimit,AccessLog:AccessLogSettings.DestinationArn}' --output table || true
fi

section "11. WAF, CloudFront and ACM (only if edge/CloudFront enabled)"
aws_ro wafv2 list-web-acls --scope REGIONAL --query "WebACLs[?Name=='tf-aws-dev-edge-waf'].{Name:Name,Id:Id,Arn:ARN}" --output table || true
aws_ro cloudfront list-distributions --query 'DistributionList.Items[].{Id:Id,Domain:DomainName,Status:Status,Enabled:Enabled,Comment:Comment,PriceClass:PriceClass}' --output table || true
aws_ro acm list-certificates --query 'CertificateSummaryList[].{Domain:DomainName,Status:Status,Arn:CertificateArn}' --output table || true
aws_ro route53 list-hosted-zones --query 'HostedZones[].{Name:Name,Id:Id,Private:Config.PrivateZone}' --output table || true

section "12. CloudWatch alarms, dashboard, metric filters, SNS"
aws_ro cloudwatch describe-alarms --alarm-name-prefix tf-aws-dev --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Metric:MetricName,Namespace:Namespace,Threshold:Threshold}' --output table || true
aws_ro cloudwatch get-dashboard --dashboard-name tf-aws-dev-runtime --query 'DashboardName' --output text 2>/dev/null || echo "DASHBOARD=NOT_FOUND"
aws_ro sns list-topics --query "Topics[?contains(TopicArn, 'tf-aws-dev-runtime-alarms')].TopicArn" --output table || true
aws_ro logs describe-metric-filters --log-group-name /aws/ecs/tf-aws-dev/catalog --query 'metricFilters[].{Name:filterName,Pattern:filterPattern}' --output table || true

section "13. Budgets and Cost Explorer (read-only; Cost Explorer may not be enabled)"
aws_ro budgets describe-budgets --account-id "$EXPECTED_ACCOUNT_ID" --query 'Budgets[].{Name:BudgetName,Limit:BudgetLimit.Amount,Unit:BudgetLimit.Unit,TimeUnit:TimeUnit}' --output table || true
START_DATE="$(date -u -v-7d +%Y-%m-%d 2>/dev/null || date -u -d '7 days ago' +%Y-%m-%d)"
END_DATE="$(date -u +%Y-%m-%d)"
aws_ro ce get-cost-and-usage --time-period "Start=$START_DATE,End=$END_DATE" --granularity DAILY --metrics UnblendedCost --query 'ResultsByTime[].{Start:TimePeriod.Start,Amount:Total.UnblendedCost.Amount,Unit:Total.UnblendedCost.Unit}' --output table || true

section "DONE — read-only checks complete; fill evidence-template.md and verify no unexpected billable resources remain"
echo "Reminder: this script made no changes. Teardown/destroy is reference 52 only after separate approval."
````

### File 4: `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/validate_console_bundle.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-console-verification/validate_console_bundle.py`

Status: `NEW` — Offline validator for doc 47 and bundle: required topics, Mermaid blocks, bash -n, no-mutation guard, evidence template, exact full-file sections; never calls AWS.

````text
#!/usr/bin/env python3
"""Offline local validation for reference 47 AWS Console/CLI verification guide and bundle.
Never calls AWS and requires no AWS credentials."""
from pathlib import Path
import re
import subprocess

APP_ROOT = Path(__file__).resolve().parents[2]
BUNDLE = Path(__file__).resolve().parent
WS = APP_ROOT.parents[1]
DOC = APP_ROOT / "docs" / "47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md"


def main() -> None:
    assert DOC.is_file(), f"missing doc: {DOC}"
    doc = DOC.read_text()

    mermaid = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    assert len(mermaid) >= 6, f"expected at least 6 mermaid diagrams, found {len(mermaid)}"
    for idx, block in enumerate(mermaid, 1):
        stripped = block.strip()
        non_comment = [line.strip() for line in stripped.splitlines() if line.strip() and not line.strip().startswith("%%")]
        assert non_comment and non_comment[0].startswith(("flowchart", "sequenceDiagram", "graph", "stateDiagram")), f"mermaid block {idx} invalid start"
        assert "```" not in stripped, f"mermaid block {idx} has nested fence"

    required = [
        "AWS Console", "AWS CLI", "Terraform state", "VPC", "subnets", "route tables", "security groups",
        "NAT gateway", "Elastic IP", "VPC endpoints", "ECR", "ECS", "Fargate", "tasks", "ALB",
        "target groups", "target health", "RDS", "DynamoDB", "GSI", "streams", "S3", "KMS",
        "Secrets Manager", "API Gateway", "CloudFront", "WAF", "Route 53", "ACM", "CloudWatch Logs Insights",
        "metrics", "alarms", "dashboard", "X-Ray", "Budgets", "Cost Explorer", "residual",
        "JWT", "429", "rate_limited", "/health/live", "/health/ready", "normal vs error",
        "NOT EXECUTED", "read-only", "reference 52", "approval", "evidence-template.md",
    ]
    missing = [item for item in required if item.lower() not in doc.lower()]
    assert not missing, f"doc missing required topics: {missing}"

    # Read-only script syntax and static no-mutation guard.
    script = BUNDLE / "readonly-stack-checks.sh"
    subprocess.run(["bash", "-n", str(script)], check=True)
    script_text = script.read_text()
    assert "sts get-caller-identity" in script_text
    assert 'ACTUAL_ACCOUNT_ID" != "$EXPECTED_ACCOUNT_ID' in script_text
    assert "get-secret-value" not in script_text, "read-only script must never print secret values"
    mutating_patterns = [
        r"\baws(?:_ro)?\b[^\n]*(?:create-|delete-|put-|update-|terminate-|start-|stop-|run-|modify-|attach-|detach-|execute-command|destroy)",
        r"\b(?:put-secret-value|delete-secret|create-secret)\b",
    ]
    for pattern in mutating_patterns:
        found = re.findall(pattern, script_text)
        assert not found, f"read-only script appears to contain mutating calls: {found}"

    # Every '### File N: `path`' full section in doc 47 must match the current workspace file exactly.
    sections = list(re.finditer(
        r"^### File \d+: `([^`]+)`\n\nFull workspace-relative path: `([^`]+)`\n\nStatus: `([^`]*)`.*?\n\n````[a-z]*\n(.*?)\n````\n",
        doc, re.S | re.M))
    assert len(sections) >= 4, f"expected at least 4 full-file sections in doc 47, found {len(sections)}"
    bad = []
    for match in sections:
        path = WS / match.group(2)
        if not path.is_file() or path.read_text().rstrip() != match.group(4):
            bad.append(match.group(2))
    assert not bad, f"doc full-file sections do not match workspace: {bad}"

    # Routing/path and smoke-command accuracy checks after reference-46 audit fix.
    for required_literal in [
        "/v1/products?limit=1",
        "ANY /v1/{proxy+}",
        "/v1/payments",
        'EDGE_URL="${EDGE_URL%/}"',
        "CloudFormation",
        "describe-load-balancers --names tf-aws-dev-public",
        "APPROVED_BURST",
        "grant_type=client_credentials",
    ]:
        assert required_literal in doc, f"doc missing corrected literal: {required_literal}"
    assert "STATE_BUCKET" in script_text and "KMS_KEY_ID" in script_text, "script must include state bucket and KMS rotation checks"
    assert "max_by(imageDetails" in script_text, "script must use max_by for latest ECR image"

    evidence = BUNDLE / "evidence-template.md"
    evidence_text = evidence.read_text()
    for token in ["PENDING", "Sign-off", "429", "JWT", "teardown"]:
        assert token.lower() in evidence_text.lower(), f"evidence template missing {token}"

    print(
        "OK: reference 47 local bundle validated: "
        f"{len(mermaid)} mermaid diagrams, {len(sections)} exact full-file sections, "
        "read-only script bash -n and no-mutation guard passed, evidence template present, no AWS calls"
    )


if __name__ == "__main__":
    main()
````


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- **Pros:** repeatable click-by-click Console + equivalent read-only CLI checks; account guard prevents wrong-account reads; no mutation/no secret printing; clear normal-vs-error troubleshooting; evidence template with 22 areas and sign-off; cost/residual and teardown gate; aligns observed resource names with Terraform reference 45/46.
- **Cons / trade-offs:** script is a human-run read-only helper, not a test suite; optional resources require N/A/approval; CLI output can include sensitive identifiers/ARNs and must be redacted before storage; cost data lags; Console labels/menus can change across AWS UI updates (use CLI equivalents as source of truth); AWS CLI v2 availability/regions and Cost Explorer enablement vary; X-Ray/ELK not present by default; custom domain/ACM/Route 53 absent unless added.
- **Operational:** run after approved deployment, keep burst tests small/bounded, never run in shared/prod account, record date/operator/account/region/budget/teardown owner, and follow reference 52 for teardown.

### Warnings — what NOT to do
- Never run verification with root credentials, long-lived access keys, personal account or production account for this disposable lab.
- Never click Delete/Terminate/Stop/Modify/Create or run `create-*`/`delete-*`/`put-*`/`update-*`/`start-*`/`stop-*`/`run-*`/`attach-*`/`detach-*` AWS CLI actions during verification; use approved reference 46/52 steps for fixes/teardown.
- Never call `get-secret-value`, never retrieve secret values in Console for evidence, never paste tokens/tokens-in-curl logs/raw Terraform state/screenshots with sensitive info.
- Never run large rate-limit bursts in an account without approval; stop at first clear 429 evidence; rate tests can trigger alarms/cost/incident noise.
- Never mark PASS from assumptions or from reference 46 offline tests; only observed Console/CLI/live-smoke output may mark PASS. Mark optional disabled features N/A.
- Never claim X-Ray/ELK/OpenSearch or Confluent Cloud topics exist; reference 46 only wires optional OTel endpoint env and external prerequisites belong to other references.
- Never claim zero cost; check Budgets/Cost Explorer and residual resources after verification.

## Validation commands and actual evidence

### Executed local offline validation on 2026-12-17
- `python3 platform/aws-console-verification/validate_console_bundle.py` → `OK: reference 47 local bundle validated: 7 mermaid diagrams, 4 exact full-file sections, read-only script bash -n and no-mutation guard passed, evidence template present, no AWS calls`.
- `bash -n platform/aws-console-verification/readonly-stack-checks.sh` → exit 0.
- `mmdc` rendered all Mermaid diagrams in this doc (validated 7/7 after fix if needed).
- Secret scan passed across `04_APPLICATION/ecommerce-platform` including new bundle/doc (script does not contain secrets; fake test tokens only in doc placeholders? No real values).
- `SERVICE_REFERENCE_MAP.md` table width validation: 0 table-width errors after row 47 update; map maintenance log/turn record updated.
- Doc full-file sections 4/4 match actual bundle files exactly (validator verified).
- **NOT EXECUTED:** AWS Console clicks, AWS CLI calls, `readonly-stack-checks.sh` against AWS, Terraform commands against AWS backend, live curl health/JWT/429 tests, Budgets/Cost Explorer queries, CloudFront/API Gateway/WAF/ALB reads, RDS Query Editor, or teardown. No AWS credentials/account used; no cloud resource created, modified or deleted.

### Honest limitations / deferred items
- This is a verification guide + offline-validated local bundle only; live AWS verification remains pending human approval and actual deployment of references 44/45/46.
- The read-only CLI helper has been syntactically checked and statically guarded against mutations, not executed against a real AWS account; AWS CLI output shapes/region-specific behavior, optional resource absence and SSO permissions may require adjustment during first real run (record changes/evidence).
- Public ALB, full edge/CloudFront, Multi-AZ/Aurora, X-Ray, ELK/OpenSearch, ACM/Route 53 custom domain are optional/environment-dependent; mark N/A when not deployed.
- No load/autoscaling/SLO proof (reference 60/55/48), no Confluent Cloud lab (reference 62), no release gate automation (reference 56), no teardown execution (reference 52).

## Next flow

Reference **48** (`48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md`) — hands-on local+cloud observability visualization: per-service Grafana dashboards, Prometheus scrape, ELK index patterns/Kibana searches, trace/log correlation, alert rules/SLO examples and click-through steps, pairing with local observability instrumentation reference 39 and the verification guide reference 47. It must be created/validated locally next in strict order; cloud execution still requires deployed stack and approval.

## Turn record / chat transcript (preserved at end of reference 47)

> Mandatory preservation rule requested by learner on 2026-12-17: every reference document must include the final chat/turn output at the end of the `.md` file so the turn output is not lost. Applied to reference 47 here and required for references 48 onward too.

### Learner request for this turn

```text
1. Next numbered document to create: 47
- 04_APPLICATION/ecommerce-platform/docs/47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md
- It is the AWS Console/CLI verification guide for the deployed stack.
2. Important dependency: 47’s live cloud checks can only be executed after 44–46 are actually approved and deployed.
3. If continuing document creation immediately: create/validate the 47 guide locally in strict order, then 48–65.
4. If doing real AWS setup now: follow the baby steps in doc 46 starting at reference 44 approval, then 45 bootstrap/base apply, then 46 runtime prerequisites and phased apply.
```

### Assistant final response for reference 47 (preserved)

```text
Reference **47** is complete as a locally validated AWS Console/CLI verification guide and read-only verification bundle. No AWS calls were executed.

**Doc:** `04_APPLICATION/ecommerce-platform/docs/47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`

### What reference 47 adds
- Full click-by-click **AWS Console** and equivalent **read-only AWS CLI** verification guide for the deployed references 45/46 stack:
  - Account/SSO identity guard and Terraform state/outputs view (S3 state bucket, KMS, no secret dumps)
  - VPC, subnets, route tables, security groups, NAT gateway, Elastic IP, VPC endpoints, flow logs
  - ECR repositories/images, ECS cluster/services/tasks/logs
  - ALB listeners/rules, target groups, target health, ALB access logs
  - RDS PostgreSQL/Aurora view and 7-database SQL bootstrap check
  - DynamoDB catalog table/GSI1/streams/PITR, S3 buckets, KMS, Secrets Manager/SSM metadata
  - API Gateway HTTP API, VPC link, JWT authorizer, routes/stage throttles, WAF 429 rules, CloudFront/ACM/Route 53
  - CloudWatch Logs Insights, metrics, alarms, dashboard, SNS, X-Ray honesty check
  - Budgets/Cost Explorer/residual and teardown gate
  - Health/live/ready, JWT positive/negative, and bounded 429 smoke commands with normal-vs-error troubleshooting matrix.
- `platform/aws-console-verification/README.md` — bundle usage and safe read-only rules.
- `platform/aws-console-verification/evidence-template.md` — 22-area fillable evidence template with PASS/FAIL/N/A and sign-off.
- `platform/aws-console-verification/readonly-stack-checks.sh` — account-guarded read-only CLI helper; never mutates and never prints secret values.
- `platform/aws-console-verification/validate_console_bundle.py` — offline validator.
- Updated `SERVICE_REFERENCE_MAP.md`: row 47 marked local guide/bundle created + offline-validated, 48–65 not created yet, next numbered move **48**.

### Local validation actually executed
- `validate_console_bundle.py` passed: 7 Mermaid diagrams, 4 exact full-file sections, required topics, `bash -n` passed, no-mutation/no-secret guard passed, evidence template present.
- All 7 high-contrast numbered Mermaid diagrams rendered with `mmdc`.
- Secret scan passed; map table-width validation passed (0 errors).
- **No AWS Console click, AWS CLI call, live curl/JWT/429 test, Budgets/Cost Explorer query, RDS query, or teardown was executed.** No AWS account/credentials used; no cloud resource created or modified.

### Honest limitations
- Live AWS verification remains pending human approval and actual deployment of references 44–46; mark optional features (public ALB, full edge/CloudFront, Multi-AZ/Aurora, X-Ray/ELK, custom domain) as N/A when not deployed.
- The read-only script is syntax/static validated only; first real run may need adjustments for SSO permissions/optional resource absence.
- No load/autoscaling proof, Confluent Cloud lab, release gate automation, or teardown execution occurred.

### Next move
Reference **48**: `04_APPLICATION/ecommerce-platform/docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md` is next in strict order. Reference 47’s cloud checks should be executed only after references 44–46 are approved and deployed.

### Post-creation audit correction (before first live AWS use)

Audit found and fixed four readiness issues: (1) reference 46 ingress/edge originally used `/api/<service>/*` while apps expose `/v1/...` controller prefixes without path rewrite, so ALB rules now use real prefixes and edge route is `ANY /v1/{proxy+}` with WAF critical prefix `/v1/payments`; (2) reference 46 runtime module now injects Cloud Map service URLs and Keycloak token URIs for order/invoice; Keycloak client secrets still come from approved secret ARNs via `runtime_extra_service_secrets`; (3) doc 47 smoke commands now use `/v1/products?limit=1`, normalized `EDGE_URL`, read public ALB DNS from `elbv2 describe-load-balancers` (no nonexistent Terraform output), separate API Gateway throttle 429 testing from WAF critical 429 testing, include a safe Keycloak token acquisition template, and clarify `/health/ready` is not exposed by ALB rules; (4) readonly script now checks state bucket metadata, resolves KMS key ID before rotation check, and uses `max_by` for latest ECR image. All offline validations re-run after the correction; no AWS calls executed.
```

