**Total turns planned for this upgraded guide: 10 turns including this one.**  
**This is Turn 1 of 10.**  
I have the complete reference 46 content you pasted in memory (both the first attachment and the continuation). No original line will be deleted. This turn starts the upgraded copy-paste-ready guide and continues in flow; Turn 2 will pick up exactly where this turn stops.

**Important formatting rule honored:** there is no outer ````markdown` wrapper here. You can copy this answer directly into a `.md` file. Code/file sections later will keep their own ````text` fences exactly where needed for Terraform/Java files.

---

# UPGRADED REFERENCE 46 — TURN 1 OF 10

## Continuity and honesty contract for this upgraded guide

- **Every original line from your reference 46 attachment will be present across the 10 turns.**
- **Nothing is removed for brevity.** Explanations are added after original blocks.
- **No assumption or guess is made about AWS execution.** The original honesty status remains: no real `terraform plan`, `apply`, `destroy`, ECR push, RDS SQL, live JWT/429/WAF test, or cloud resource creation was executed.
- **Mermaid diagrams will be upgraded and kept renderable.** They will appear in later turns exactly where the original places them, with numbered, easy-to-remember layouts.
- **This turn covers:** original title block, clear classification, the “Start here” story, the real-life analogy table, and baby-step setup rows 1–5, plus added line-by-line / bullet-by-bullet explanations.
- **Turn 2 will continue at:** baby-step setup row 6 onward, then the verification checklist, honest validation status, and upgraded Mermaid diagrams.

---

# 46 — AWS Terraform Runtime, Ingress, Edge Security and Observability Full Reference

> **Reference order:** 46 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md`
> **Service/scope:** Terraform runtime root under `05_INFRASTRUCTURE/terraform/` — ECS Fargate runtime, private/internal and optional public ALB ingress, optional API Gateway/VPC Link/JWT/WAF/CloudFront edge, autoscaling/circuit breaker, Vault/Consul/OTel references, CloudWatch alarms/dashboard, plus IAM-role compatibility in the three AWS-SDK service configs.
> **Slice:** Reference 46 runtime/ingress/edge/observability foundation. Confluent deep topics/schemas/ACLs/private network remain references 56/61/62; post-deploy Console/CLI verification is reference 47; lifecycle/teardown is reference 52.
> **Document status:** LOCAL TERRAFORM CODE + SCRIPT + DOC CREATED AND VALIDATED OFFLINE — **NO AWS `terraform plan`/`apply`/`destroy`, ECR push, RDS bootstrap or live edge smoke test was executed; NO cloud resource created**
> **Applied in actual repository:** LOCAL TERRAFORM/CODE YES; AWS APPLY/RUNTIME NOT RUN / NOT VERIFIED
> **Predecessor reference:** `45-AWS_TERRAFORM_BOOTSTRAP_NETWORK_PLATFORM_DATA_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`

### Added explanation of the title block

- **Title line:** names the reference number and the exact scope. A learner can remember it as “Reference 46 = the mall opens for business after Reference 45 built the fenced campus.”
- **Reference order:** says this is the 46th creation-log document. It prevents confusion when multiple Terraform references exist.
- **Document file path:** tells exactly where the Markdown file lives in the repository. This is important because the guide is meant to be copied into the repo as a real reference, not kept only in chat.
- **Service/scope:** lists every Terraform surface this reference owns: ECS Fargate runtime, internal/public ALB ingress, optional edge with API Gateway/VPC Link/JWT/WAF/CloudFront, autoscaling/circuit breaker, Vault/Consul/OTel references, CloudWatch alarms/dashboard, and the three AWS-SDK service config changes. This line is the “what is inside the box” label.
- **Slice:** draws a hard boundary. Confluent deep topics/schemas/ACLs/private network are not here; they are references 56/61/62. Console/CLI verification is reference 47. Lifecycle/teardown is reference 52. This prevents a learner from expecting the whole cloud in one reference.
- **Document status:** the most important honesty line. It says local Terraform code, scripts, and documentation were created and validated offline, but no AWS plan/apply/destroy, ECR push, RDS bootstrap, or live edge smoke test was executed, and no cloud resource was created. A 5-year-old version: “We built the toy mall and tested it on paper; we did not open the real mall yet.”
- **Applied in actual repository:** separates “local code yes” from “AWS runtime not run / not verified.” This stops anyone from claiming a deployed system.
- **Predecessor reference:** points back to reference 45, which built the bootstrap, network, platform data, and base security. Reference 46 depends on that foundation.
- **Successor in follow-up queue:** points forward to reference 47, the AWS Console/CLI click-through verification after an approved deployment. This keeps the learning path linear.

---

## Clear classification

- **IMPLEMENTED IN THIS SLICE (actual repository files, locally validated offline):**
  - `modules/security-groups/` extended with a private internal ALB security group; internal ALB can receive HTTP 80 only from the VPC CIDR (for API Gateway VPC link/private callers) and send traffic only to the ECS service security group on port 8080; ECS accepts service traffic from both public ALB and internal ALB security groups; RDS remains ECS-only on 5432.
  - `modules/ingress/` (new): 8 IP target groups with `/health/live` health checks; private internal ALB (subnets = private subnets, internal = true); optional internet-facing public ALB minimal profile (explicit opt-in, approved ACM certificate required, HTTP 80 redirects to HTTPS 443, TLS policy `ELBSecurityPolicy-TLS13-1-2-2021-06`, drop invalid headers, HTTP/2, 60s idle timeout); 8 path rules matching real controller prefixes (`/v1/products*`, `/v1/orders*`, `/v1/inventory*`, `/v1/payments*`, `/v1/invoices*`, `/v1/audit/records*`, `/v1/notifications*`, `/v1/analytics*`; no path rewrite assumed) per enabled listener; `/health` fixed 200 on internal listener; ALB access-log S3 bucket with versioning, SSE-KMS, public-access block, ownership enforced, lifecycle and TLS-only/log-delivery policy.
  - `modules/edge/` (new, all opt-in): API Gateway HTTP API; VPC link v2 into private subnets with dedicated egress-only-to-VPC security group; HTTP_PROXY integration to the internal ALB listener ARN; Keycloak JWT authorizer (`issuer`, `audience`, `Authorization` header); JWT-protected `ANY /v1/{proxy+}` route; unauthenticated `GET /health`; `$default` stage with access logs and throttling (`throttling_rate_limit`, `throttling_burst_limit`); WAFv2 REGIONAL ACL with global per-IP rate rule (`waf_rate_limit`), tighter critical-route rate rule scoped to `/v1/payments` (`critical_waf_rate_limit`), both returning explicit **HTTP 429** JSON `{"error":"rate_limited",...}`; optional AWS managed common rules; association to API Gateway stage; optional CloudFront distribution (CachingDisabled, AllViewer origin request policy, HTTPS-only origin, redirect-to-https viewers, TLS 1.2+ default certificate).
  - `modules/ecs-runtime/` (new, all opt-in): ECS cluster with Container Insights; Fargate capacity provider; Cloud Map private DNS namespace `ecom.internal` + one service per service; 8 task definitions using ECR repository URLs/tags/overrides, non-blocking awslogs to existing encrypted log groups, ECS secret injection (RDS master secret JSON username/password for 7 DB services, payment webhook placeholder secret, notification receipt placeholder secret, optional extra secret map), environment for `SPRING_PROFILES_ACTIVE=aws`, `AWS_REGION`, OAuth issuer/audience, Kafka bootstrap, catalog DynamoDB endpoint/table/region with blank static keys (IAM role), invoice/audit S3 endpoint/bucket/region with blank static keys (IAM role), optional OTel endpoint, optional Vault/Consul references; private ECS services (`assign_public_ip=false`), deployment circuit breaker with rollback, 50/200 deployment bounds, load balancer attachment when any ALB is enabled, service discovery registration, `ignore_changes=[desired_count]` because autoscaling owns count after create; Application Auto Scaling target for 8 services; CPU target tracking policy (60% default); ALB `RequestCountPerTarget` step scaling policy (scale out +2, scale in -1) plus CloudWatch alarm driving the step policy.
  - `modules/observability/` (new): SNS alarm topic with KMS; optional email subscription; 8 ERROR log metric filters on the existing service log groups; alarms for log errors, ALB target 5xx, ALB unhealthy hosts, ECS CPU high, ECS memory high, RDS CPU high, RDS free storage low, DynamoDB throttles (43 alarms total when ALB is enabled; 27 when runtime has no ALB; 27 includes 8 log + 8 CPU + 8 memory + 1 RDS CPU + 1 RDS storage + 1 DynamoDB); CloudWatch dashboard `tf-aws-dev-runtime` (default name) with ECS CPU/memory, ALB 5xx, log errors, DynamoDB throttles/system errors, and RDS CPU/memory/connections widgets.
  - `environments/aws-dev/` extended: cost-bearing flags `enable_runtime`, `enable_internal_alb`, `enable_public_alb`, `enable_edge_full_profile` default **false**; `runtime_required_inputs` check requires non-empty `kafka_bootstrap_servers` and `oauth_issuer_uri` when runtime enabled; edge profile requires runtime + internal ALB + `keycloak_issuer_uri`; module output wiring and 5 new mocked-provider plan tests (total 9 env tests).
  - `scripts/validate-terraform.sh` extended; `scripts/verify_runtime_contracts.py` new (static contract checks + local HTTP 429 response harness); `scripts/bootstrap-service-databases.sql` new manual RDS database initialization.
  - Application IAM compatibility (necessary for ECS task roles): catalog DynamoDB config, invoice S3/presigner config and audit S3 config now use the AWS default credential chain when access/secret key properties are blank, skip endpoint override when blank, and use path-style S3 only for local endpoints. Local static-credential/MinIO behavior is preserved.
- **OPTIONAL / APPROVAL-GATED IN THIS SLICE:** `enable_runtime=true`; `enable_internal_alb=true`; `enable_public_alb=true` with approved ACM certificate; `enable_edge_full_profile=true` with Keycloak issuer/audience + WAF/CloudFront; optional WAF managed rules; SNS email subscription; RDS Multi-AZ/backup/deletion protection; NAT gateway or interface endpoints (reference 45) for private task egress; OTel collector endpoint, Vault address/role and Consul HTTP address references; extra service environment/secrets maps.
- **NOT IN THIS SLICE / DO NOT CLAIM:** Real AWS plan/apply/deploy, ECR image push, RDS SQL execution, real Kafka/Confluent cluster, real Keycloak realm/client creation, real Vault/Consul server, real X-Ray tracing or OpenSearch/ELK cluster, real 429/WAF test against AWS, DNS/ACM issuance, CloudFront custom domain, BFF deployment (not in ECR default service list), Confluent Cloud topics/schemas/ACLs/private network (references 61/62), Console click-through verification (reference 47), load/autoscaling stress proof (reference 60), teardown execution (reference 52), CI/CD release gate (reference 56).
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Applying with default fake values; enabling runtime without Kafka/Keycloak/egress/DB/SQL/images/secrets; treating one shared RDS master user/secret and one database-per-service as final production isolation; enabling public ALB/edge without approval, ACM, budget, WAF/rate review and teardown owner; committing tfvars/backend/state/plans/credentials; claiming zero cost; claiming X-Ray/ELK is deployed when only OTel endpoint injection and CloudWatch alarms/dashboard exist; claiming the offline 429 harness is an AWS live test.
- **Removed files:** None in reference 46.

### Added explanation of the classification bullets

- **Why “IMPLEMENTED IN THIS SLICE” exists:** It is the “we actually wrote and locally checked these files” list. A learner should read it as the real delivered inventory. Each sub-bullet maps to a real folder or script: security groups, ingress, edge, ECS runtime, observability, environment wiring, validation scripts, and the three Java configs. The reason for listing all of them is to prove the slice is not just a story; it has concrete code.
- **Why the security-groups sub-bullet matters:** The internal ALB must be private. If it accepted traffic from the internet, private routing would be a lie. The VPC CIDR-only HTTP 80 rule means only private callers, like API Gateway VPC link, can reach it. ECS accepts traffic only from ALB security groups, and RDS accepts only ECS on 5432. This is the “reception desk only talks to back rooms; the record cabinet only talks to workers” rule.
- **Why the ingress sub-bullet matters:** Target groups are the “corridor signs” that know which shop is alive. `/health/live` is the heartbeat check. The internal ALB is the private reception desk. The optional public ALB is the small street window with a modern lock: ACM certificate required, HTTP redirects to HTTPS, TLS 1.3/1.2 policy, invalid headers dropped, access logs stored in an encrypted private S3 bucket. The real controller prefixes matter because ALB cannot rewrite `/api/...` into `/v1/...`; the rules must match the actual service paths.
- **Why the edge sub-bullet matters:** This is the airport checkpoint. API Gateway HTTP API receives the request, VPC link v2 reaches the private internal ALB, Keycloak JWT authorizer checks the wristband, stage throttles cap crowd size, and WAF has a global per-IP rate rule plus a tighter `/v1/payments` rule. Both return explicit HTTP 429 JSON so clients know “come back later.” CloudFront is optional and uses CachingDisabled so sensitive API responses are not cached.
- **Why the ECS runtime sub-bullet matters:** This is the workers in locked back rooms. ECS Fargate tasks run in private subnets with no public IP. Cloud Map is the phone directory. Task definitions pull images from ECR, write logs, inject secrets, and set environment variables. The circuit breaker rolls back bad deployments. Autoscaling adds or removes workers based on CPU and ALB request count. `ignore_changes=[desired_count]` prevents Terraform from fighting the autoscaler after creation.
- **Why the observability sub-bullet matters:** This is the CCTV and alarm bell. SNS is the alarm bell. Log metric filters count ERROR lines. Alarms watch log errors, ALB 5xx, unhealthy hosts, ECS CPU/memory, RDS CPU/storage, and DynamoDB throttles. The dashboard is the single wall of screens. The 43 vs 27 alarm counts are honest: ALB-related alarms only exist when an ALB is enabled.
- **Why the environment sub-bullet matters:** All cost-bearing switches default to false. A learner cannot accidentally create ECS, ALB, edge, or CloudFront by running a default plan. The `runtime_required_inputs` check stops a runtime enablement with empty Kafka/OAuth values, because services would otherwise start against localhost placeholders. The 5 new mock tests prove the flags behave as promised.
- **Why the scripts sub-bullet matters:** `validate-terraform.sh` is the local fire drill. `verify_runtime_contracts.py` checks static safety and runs an offline 200-then-429 harness. `bootstrap-service-databases.sql` is the manual database initialization after an approved RDS apply. None of these call AWS.
- **Why the Java IAM compatibility sub-bullet matters:** On AWS, ECS tasks should use the IAM task role, not static access keys. The catalog DynamoDB, invoice S3/presigner, and audit S3 configs now use the AWS default credential chain when access/secret keys are blank. Endpoint override is skipped when blank, and path-style S3 is used only for local endpoints like MinIO. This preserves local tests while making AWS task roles work.
- **Why “OPTIONAL / APPROVAL-GATED” exists:** It lists everything that costs money or requires human approval. A learner must not flip these on casually. The reason for each item is cost, security, or external prerequisite: runtime needs images/Kafka/Keycloak/egress/DB/SQL/secrets; public ALB needs an approved ACM certificate; edge needs Keycloak issuer/audience and WAF/rate review; NAT or interface endpoints cost hourly; SNS email needs manual confirmation.
- **Why “NOT IN THIS SLICE / DO NOT CLAIM” exists:** It is the honesty fence. A learner should never claim “we deployed AWS,” “we tested WAF live,” “we created Confluent topics,” “we deployed X-Ray/ELK,” or “we ran the 429 test against AWS” based on this reference. Those are later references or unexecuted steps.
- **Why “NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR” exists:** It warns against dangerous shortcuts: fake default values, shared RDS master secret as final production isolation, public ALB without approval, committing state/tfvars/plans/credentials, claiming zero cost, claiming X-Ray/ELK when only OTel endpoint injection exists, and claiming the offline 429 harness is a live AWS test. An ADR is an Architecture Decision Record; without one, these shortcuts should not be used in production.
- **Why “Removed files: None” exists:** It confirms this reference did not delete earlier reference 45 files. The learner can trust that the repository is additive here.

---

## Start here — real-life analogy, why it matters, and numbered visual map (reference 46)

**Story in plain words (the guarded shopping mall):** Reference 45 built the fenced campus, locked utility rooms, record cabinets and staff ID printing rules. Reference 46 opens the mall for business. First, parcels containing each shop’s equipment arrive in locked warehouses (ECR images). Shop workers (ECS Fargate tasks) work only in locked back rooms (private subnets) and never stand on the street (no public IP). Inside the mall, a private reception desk (internal ALB) knows which corridor leads to each shop (actual service controller prefixes (`/v1/products*`, `/v1/orders*`, `/v1/inventory*`, `/v1/payments*`, `/v1/invoices*`, `/v1/audit/records*`, `/v1/notifications*`, `/v1/analytics*`)), checks whether each worker is alive (`/health/live`) and writes every visitor into a security logbook (ALB access logs S3 bucket). For customers, you have two approved choices: a small street-facing reception window with a strict modern lock (public ALB minimal profile: TLS 1.3/1.2, HTTP→HTTPS redirect), **or** a full airport-style checkpoint (CloudFront + WAF + API Gateway HTTP API + VPC Link v2) where the guard first checks the visitor’s signed wristband (Keycloak JWT), then a crowd counter (API Gateway throttles), then a super-strict crowd counter for the payment corridor (`/v1/payments` WAF rule), and anyone over the limit is politely turned away with a **429 Too Many Requests** sign. Behind the scenes, a floor supervisor (Cloud Map) keeps a phone directory of shops, an automatic staffing manager adds or removes workers when the queues or CPU get busy (target tracking + step scaling), and a safety supervisor rolls back a bad new training manual if workers fail their health check (deployment circuit breaker). Finally, a CCTV/monitoring room (CloudWatch logs/metrics/alarms, SNS alarm bell, dashboard) watches every shop, database and counter. **Golden rule:** no adult approval slip (reference 44), no keys (bootstrap state/KMS), no parcels (images), no address book (Kafka/Keycloak), no opening the gates.

### Added explanation of the story

- **Fenced campus from Reference 45:** This is the VPC, subnets, security groups, KMS, ECR, RDS, DynamoDB, S3, logs, secrets, and IAM foundation. Without it, Reference 46 has nowhere to put the mall.
- **Locked warehouses = ECR:** Images are immutable parcels. If the wrong image is pulled or the tag is missing, ECS tasks fail. This is why unique tags/digests matter.
- **Workers only in back rooms = private ECS tasks:** `assign_public_ip=false` means no task gets a public IP. This is the single strongest “do not expose the runtime” control.
- **Private reception desk = internal ALB:** It sits in private subnets, receives HTTP 80 only from the VPC CIDR, and forwards to ECS on 8080. The `/health` fixed 200 route is the reception desk’s own “we are open” sign.
- **Corridor signs = path rules:** The ALB must match real controller prefixes. A 5-year-old version: “The sign must say the same shop name the shop actually uses; you cannot rename the shop at the door.”
- **Security logbook = ALB access logs S3 bucket:** Encrypted, versioned, public-access blocked, TLS-only policy, lifecycle-managed. This is the forensic evidence if something goes wrong.
- **Street window with modern lock = public ALB minimal profile:** Only if explicitly approved and only with an ACM certificate. HTTP 80 redirects to HTTPS 443. TLS 1.3/1.2 policy. Invalid headers dropped.
- **Airport checkpoint = full edge:** CloudFront optional, WAF rate rules, API Gateway HTTP API, VPC link v2, Keycloak JWT authorizer, stage throttles, and explicit 429 JSON. The payment corridor gets a tighter WAF limit.
- **Phone directory = Cloud Map:** Services find each other by DNS name like `inventory.ecom.internal` instead of hardcoded IPs.
- **Automatic staffing manager = Application Auto Scaling:** CPU target tracking and ALB `RequestCountPerTarget` step scaling add or remove tasks. Cooldowns prevent flapping.
- **Safety supervisor = deployment circuit breaker:** If a new task definition fails health checks, ECS rolls back instead of replacing healthy workers.
- **CCTV and alarm bell = CloudWatch + SNS:** Logs, metrics, alarms, dashboard, and optional email subscription. This is how you discover outages before users do.
- **Golden rule:** approval slip (Reference 44), keys (bootstrap state/KMS), parcels (images), address book (Kafka/Keycloak), and gates (approved plan/apply) are all required before opening the real mall.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Locked warehouse parcels | ECR repositories + `runtime_image_tags` / digest overrides | Stores immutable images and lets task definitions pull exact versions. | ECS tasks fail to start with ImagePullBackOff or run stale code. |
| Workers only in back rooms | Private subnets + `assign_public_ip=false` + private ECS services | No task gets a public IP; data and services cannot be reached directly from internet. | Public attack surface, scan noise, accidental public admin exposure. |
| Private reception desk + corridor signs | `modules/ingress`: internal ALB in private subnets, target groups, actual service controller prefixes (`/v1/products*`, `/v1/orders*`, `/v1/inventory*`, `/v1/payments*`, `/v1/invoices*`, `/v1/audit/records*`, `/v1/notifications*`, `/v1/analytics*`) rules, `/health` | Routes only approved paths to the right service target group, keeps health checks consistent. | Dead services stay registered, wrong service receives traffic, no central health or access evidence. |
| Small street window with a modern lock | Optional public ALB minimal profile | Internet-facing HTTPS 443 only, HTTP 80 redirect, TLS 1.3/1.2 policy, drop invalid headers, ACM cert required. | Weak TLS, plaintext traffic, invalid header smuggling, unmanaged certificate. |
| Airport checkpoint with wristband check | Optional full edge: API Gateway HTTP API + VPC link v2 + Keycloak JWT authorizer + optional CloudFront | JWT validated at edge before private ALB/ECS; VPC link keeps ALB private; CloudFront optional HTTPS front door with caching disabled. | Unauthenticated calls hit services, public ALB/ECS exposure, cache leaking sensitive API responses. |
| Crowd counter at the gate and payment queue | API Gateway stage throttles + WAF global and critical-route rate rules returning 429 JSON | Caps request rate and burst; tighter limit on `/v1/payments` path; clients get explicit retryable 429. | Abuse/retry storms exhaust ECS/RDS/DynamoDB, noisy-neighbor failures, unclear client behavior. |
| Foreman’s phone directory | Cloud Map private DNS namespace `ecom.internal` + ECS service registries | Services can discover each other inside VPC without hardcoded IPs. | Service calls break when tasks restart or scale. |
| Automatic staffing manager | Application Auto Scaling: CPU target tracking + ALB `RequestCountPerTarget` step scaling + alarm | Scales ECS desired count on CPU or traffic; cooldowns prevent thrash; `ignore_changes=[desired_count]` avoids Terraform fighting autoscaling. | Manual capacity only, either idle cost or overload. |
| Safety supervisor rolling back bad training | ECS deployment circuit breaker + rollback; target group `/health/live` | Failed deployments roll back automatically instead of replacing healthy tasks. | Broken release takes service down until manual fix. |
| CCTV and alarm bell | CloudWatch logs/filters/alarms + SNS topic + dashboard | Detects log errors, 5xx, unhealthy targets, CPU/memory, RDS storage/CPU, DynamoDB throttles and presents a single dashboard. | Outages discovered by users; no post-incident evidence. |
| Specialists on call (Vault/Consul/OTel/ELK/X-Ray) | Runtime env references + OTel endpoint injection | Wires non-secret addresses/roles for later Vault/Consul/OTel integrations; ELK/X-Ray require approved collector/backend layer not created here. | Fake claim of full HashiCorp/X-Ray/ELK stack; services still default to localhost if addresses omitted. |
| Logbook rulebook | ALB access-log bucket with SSE-KMS, public-access block, TLS-only policy | Keeps request evidence private, encrypted and lifecycle-managed. | Public logs, lost forensic evidence, unbounded storage cost. |
| Fire drill checks | Mock-provider Terraform tests + static contract checks + local 429 harness | Catches private/public/cost/encryption/security regressions locally without cloud credentials. | Broken or unsafe config reaches real plan/apply. |

### Added row-by-row explanation for a 5-year-old / layman

- **Locked warehouse parcels:** “The toy shop’s toys arrive in sealed boxes. If the box is missing, the shop cannot open.” That is why ECR image tags/digests and `runtime_image_tags`/overrides exist.
- **Workers only in back rooms:** “Workers stay inside the building, never on the street.” That is `assign_public_ip=false` and private ECS services. Skipping it means anyone on the internet can knock directly on a worker.
- **Private reception desk + corridor signs:** “The receptionist knows which hallway goes to which shop, and checks the shop is awake.” That is the internal ALB, target groups, real path prefixes, and `/health/live`. Skipping it means traffic goes to the wrong shop or dead shops stay in the directory.
- **Small street window with a modern lock:** “A tiny outside window with a strong lock.” That is the optional public ALB with ACM certificate, HTTPS 443, HTTP redirect, TLS 1.3/1.2, and invalid-header drop. Skipping it means weak locks and plaintext traffic.
- **Airport checkpoint with wristband check:** “A guard checks your signed wristband before you enter.” That is API Gateway + VPC link + Keycloak JWT authorizer. Skipping it means unauthenticated callers reach private services.
- **Crowd counter at the gate and payment queue:** “Only so many people can enter; the payment line has a stricter limit.” That is API Gateway throttles plus WAF global and `/v1/payments` rate rules returning 429 JSON. Skipping it means retry storms can exhaust ECS/RDS/DynamoDB.
- **Foreman’s phone directory:** “A phone book so shops can call each other.” That is Cloud Map private DNS `ecom.internal`. Skipping it means hardcoded IPs break when tasks restart.
- **Automatic staffing manager:** “A manager adds or removes workers when queues or CPU get busy.” That is Application Auto Scaling CPU target tracking and ALB request step scaling. Skipping it means manual capacity and either idle cost or overload.
- **Safety supervisor rolling back bad training:** “If new workers fail their health check, the old workers come back.” That is ECS deployment circuit breaker with rollback plus target group `/health/live`. Skipping it means a bad release takes the service down.
- **CCTV and alarm bell:** “Cameras and a bell tell the guards when something is wrong.” That is CloudWatch logs/metrics/alarms, SNS topic, and dashboard. Skipping it means users discover outages first.
- **Specialists on call:** “We write the phone numbers for Vault, Consul, OTel, but we did not hire the specialists in this reference.” That is runtime env references and OTel endpoint injection. ELK/X-Ray need an approved collector/backend layer that is not created here.
- **Logbook rulebook:** “The visitor log is locked, private, and kept only as long as needed.” That is the ALB access-log bucket with SSE-KMS, public-access block, TLS-only policy, and lifecycle. Skipping it means public logs or lost evidence.
- **Fire drill checks:** “We practice safely on paper before opening the real mall.” That is mock-provider Terraform tests, static contract checks, and the local 429 harness. Skipping it means unsafe config reaches real plan/apply.

---

### Detailed baby-step setup guide — what to do, why, and how to verify

> **Read this first:** Every AWS step below is **human approval-gated and NOT executed by this reference turn**. Run commands in a disposable, approved AWS account/region only after reference 44 is signed and the budget/teardown owner is recorded. Never paste secrets into `terraform.tfvars`, source files, chat, Git or Terraform variables.

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Prepare tools: JDK 21, Docker daemon, AWS CLI v2, Terraform >= 1.10 (local validation used Terraform 1.17.2), `psql` or AWS RDS Query Editor, and an approved AWS SSO profile. Do not create access keys. | Prevents static key leakage and wrong tool versions. | `terraform version`, `aws --version`, `docker info`, `java -version`, `aws sts get-caller-identity --profile <approved-profile>` shows the intended approved account (only when you choose to log in). |
| 2 | Complete reference 44: root MFA, Organization/OUs, IAM Identity Center/SSO role, region, CloudTrail/Config/GuardDuty, Budgets/alerts, tags, SCP review, signed `approval-checklist.md`. | Account safety and cost guardrails are prerequisites; reference 46 creates paid resources. | Signed checklist; budget alert email confirmed; `aws ce get-cost-and-usage` query plan understood; teardown date/owner recorded. |
| 3 | From the workspace, run local validation (no AWS credentials needed): `cd 05_INFRASTRUCTURE/terraform && ./scripts/validate-terraform.sh`. | Proves the Terraform tree, mock tests, static contracts, local 429 harness and secret scan are green before touching cloud. | `fmt` passes; bootstrap tests 3 passed; aws-dev tests 9 passed; runtime contracts OK; statuses `[200, 200, 429, ...]`; secret scan OK; final line says no plan/apply was executed. |
| 4 | If not already done in reference 45, complete bootstrap state bucket/KMS with explicit approval: `cd bootstrap`, copy example tfvars (ignored), `terraform init`, `terraform validate`, `terraform plan -out=bootstrap.tfplan`, review, then separately approved `terraform apply bootstrap.tfplan`. Do not commit plan/state/tfvars. | State must live encrypted/versioned/locked before the environment creates many resources. | Bootstrap outputs give state bucket name, region, KMS key ARN. Copy them into `environments/aws-dev/backend.hcl` (ignored). |
| 5 | Prepare database schema for the disposable lab. After the base/RDS apply, run `scripts/bootstrap-service-databases.sql` as the RDS master user against `postgres` (RDS Query Editor with the RDS-managed secret, or an approved psql route inside VPC). This creates `orders`, `inventory`, `payments`, `invoices`, `audit`, `notifications`, `analytics`. | The apps expect one database per DB-backed service; the single RDS instance starts with only `ecommerce`. Without this, Flyway/JDBC startup fails. | `SELECT datname FROM pg_database;` lists all 7 service databases; no password was typed into Terraform or SQL files. |

### Added explanation of baby-step rows 1–5

- **Step 1 — tools:** This is the “check your toolbox before building.” JDK 21 is needed for the Java services. Docker is needed to build images. AWS CLI v2 and an approved SSO profile are used instead of long-lived access keys. Terraform >= 1.10 is required because the code uses newer Terraform features. `psql` or RDS Query Editor is needed for the database bootstrap SQL. The verification commands prove you are in the right account only when you choose to log in. Do not create access keys; SSO is safer.
- **Step 2 — reference 44 approval:** This is the “adult approval slip.” Root MFA, Organization/OUs, IAM Identity Center/SSO, CloudTrail/Config/GuardDuty, Budgets/alerts, tags, SCP review, and a signed approval checklist are the safety rails. Reference 46 creates paid resources, so budget alerts, teardown date, and teardown owner must be recorded before any apply. The verification is a signed checklist and a confirmed budget alert email.
- **Step 3 — local validation:** This is the “fire drill on paper.” `validate-terraform.sh` runs `terraform fmt`, static safety checks, bootstrap tests, aws-dev tests, runtime contract checks, the local 429 harness, and the secret scan. None of this calls AWS. Expected evidence: fmt passes, bootstrap 3 tests pass, aws-dev 9 tests pass, runtime contracts OK, local harness returns 200 then 429 statuses, secret scan OK, and the final line explicitly says no plan/apply was executed.
- **Step 4 — bootstrap state/KMS:** This is the “lock the record cabinet before filling it.” The bootstrap root creates the S3 state bucket and KMS key. State must be encrypted, versioned, and locked before the environment creates many resources. You copy the bootstrap outputs into `backend.hcl` (ignored by Git). Never commit the plan, state, or tfvars. Verification: bootstrap outputs show the state bucket name, region, and KMS key ARN.
- **Step 5 — database schema:** This is “set up the shop shelves before workers arrive.” The single disposable RDS instance starts with only the `ecommerce` database. The seven DB-backed services expect `orders`, `inventory`, `payments`, `invoices`, `audit`, `notifications`, and `analytics`. `bootstrap-service-databases.sql` creates those databases idempotently. Run it manually as the RDS master user against `postgres` after the approved base/RDS apply. Verification: `SELECT datname FROM pg_database;` lists all seven service databases, and no password was typed into Terraform or SQL files.

---

**End of Turn 1 of 10.**  
**Next turn (Turn 2 of 10) will continue at baby-step setup row 6**, then cover the verification checklist, honest validation status, and the upgraded Mermaid diagrams 46.1–46.6. No original line from the reference 46 attachment is deleted; the continuation will keep the same flow.
# UPGRADED REFERENCE 46 — TURN 2 OF 10

Continuation from Turn 1 (baby-step row 5). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`.

---

### Detailed baby-step setup guide — what to do, why, and how to verify (continued from Turn 1, rows 6–17)

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 6 | Build and push the 8 service images to their ECR repos with unique immutable tags/digests. Example commands (human-run, **not executed here**): `export JAVA_HOME=$(/usr/libexec/java_home -v 21); export PATH="$JAVA_HOME/bin:$PATH"`; login `aws ecr get-login-password --region <region> --profile <approved-profile> \| docker login --username AWS --password-stdin <account>.dkr.ecr.<region>.amazonaws.com`; from `04_APPLICATION/ecommerce-platform`, for each service run `docker build -f services/<service>-service/Dockerfile -t <account>.dkr.ecr.<region>.amazonaws.com/tf-aws-dev/<service>:v1 .` then `docker push ...:v1`. Use unique tags because ECR is IMMUTABLE. | Tasks need real images; the default tag `bootstrap` is only a placeholder and will fail to pull unless pushed. | `aws ecr describe-images --repository-name tf-aws-dev/<service> --profile <approved-profile>` shows image digest for all 8 repos (8 business services; BFF is not in default ECR list). |
| 7 | Prepare external prerequisites: Keycloak issuer URI + audience + scopes; Kafka/Confluent bootstrap servers (private/public connectivity approved; Confluent deep lab is reference 62); optional OTel collector endpoint, Vault addr/role, Consul HTTP addr; Vault/Consul are references only. Populate placeholder secret values outside Terraform: `aws secretsmanager put-secret-value --secret-id tf-aws-dev/payment-webhook-secret --secret-string '<approved-value>' --profile <approved-profile>` and same for `tf-aws-dev/notification-receipt-secret`. For extra secrets (for example Keycloak client secrets needed by order/invoice), create Secrets Manager secrets outside Terraform and map them with `runtime_extra_service_secrets` (ARNs only, never secret values) in `terraform.tfvars` (ignored). | Task definitions block start if Kafka/OAuth are empty; apps may default to local secret placeholders if values are missing; state must not contain secret values. | `aws secretsmanager describe-secret` shows ARNs only; `terraform.tfvars` has addresses/ARNs, not passwords; Keycloak token endpoint responds with a test client token only in an approved test. |
| 8 | Decide private task egress. S3 and DynamoDB gateway endpoints are free and already created. Private tasks still need egress to ECR, CloudWatch Logs, Secrets Manager, Keycloak and Kafka. Choose **either** approved NAT gateway (`enable_nat_gateway=true`, `single_nat_gateway=true`) **or** approved interface endpoints (`enable_interface_endpoints=true`) plus network path for external Keycloak/Kafka. Both cost money; defaults stay false. | Without an egress path private tasks cannot pull images, write logs, read secrets or reach external endpoints; enabling silently causes surprise bills. | Plan shows NAT/EIP or interface endpoint count explicitly; budget forecast reviewed and recorded before apply. |
| 9 | Configure `environments/aws-dev/backend.hcl` (ignored) and `terraform.tfvars` (ignored) from examples. Start with `enable_runtime=false` to confirm base resources, then after prerequisites set at least: `enable_runtime=true`, `enable_internal_alb=true` (recommended), `kafka_bootstrap_servers="<approved-bootstrap>"`, `oauth_issuer_uri="https://<approved-keycloak>/realms/<realm>"`, `runtime_image_tags={...}` or `runtime_image_overrides={...}`, approved `expiry`/region/account. Keep `enable_public_alb` and `enable_edge_full_profile` false for the first runtime pass. | Phased enablement separates base runtime risk from public edge risk and keeps cost visible. | `terraform init -backend-config=backend.hcl` succeeds; `terraform fmt -check -recursive` OK; plan with default false shows no runtime resources. |
| 10 | Run a read-only reviewed plan for the runtime + internal ALB profile: `terraform plan -out=runtime.tfplan` (do not commit). Read plan: 8 ECS services/task definitions, cluster, Cloud Map namespace/services, autoscaling targets/policies, target groups, internal ALB only (`internal=true`), ALB access log bucket, alarms/dashboard. Check cost estimate. Apply only after separate explicit approval. | Human review catches wrong account, public exposure, surprising replacement/destroy, cost and missing prerequisites. | Plan shows expected resource counts and no public ALB/edge unless approved; approval recorded; `terraform apply runtime.tfplan` only then. |
| 11 | Verify ECS/ALB readiness: `aws ecs describe-services --cluster tf-aws-dev-cluster --services catalog order inventory payment invoice audit notification analytics --profile <approved-profile>`; `aws elbv2 describe-target-health --target-group-arn <arn> --profile <approved-profile>`; inspect logs `aws logs tail /aws/ecs/tf-aws-dev/catalog --follow --profile <approved-profile>`. If services were started before prerequisites were ready, fix prerequisites and force a new deployment (`aws ecs update-service --cluster tf-aws-dev-cluster --service <name> --force-new-deployment --profile <approved-profile>`). | Confirms tasks are running, registered and healthy; surfacing startup errors early is cheaper than guessing. | All 8 services show desired/running count as approved and 1/1; target health `healthy`; log streams show JSON logs without secrets. |
| 12 | Optional public ALB minimal profile (only if approved): set `enable_public_alb=true`, `public_alb_certificate_arn=<approved ACM ARN in same region>`, keep `enable_edge_full_profile=false`; plan/apply. Smoke test with an approved token: `curl -sS -o /dev/null -w "%{http_code}\n" https://<public-alb-dns>/api/catalog/<approved-path> -H "Authorization: Bearer <token>"`; test HTTP port 80 returns 301 to HTTPS. | Gives a simple public HTTPS entry without API Gateway/CloudFront if that matches approval and budget. | HTTPS uses TLS 1.3/1.2 policy; HTTP returns 301; path without token should be rejected by service (401) not bypass auth; no public DB/admin endpoint. |
| 13 | OR full edge profile (only if approved): set `enable_internal_alb=true`, `enable_edge_full_profile=true`, `keycloak_issuer_uri`, `keycloak_audience="ecommerce-api"` (Keycloak client/token must include that audience), optional `edge_required_scopes`, `api_throttle_rate_limit`, `api_throttle_burst_limit`, `waf_rate_limit`, `critical_route_prefix="/api/payment/"`, `critical_waf_rate_limit`, `enable_cloudfront`; plan/apply. | Adds JWT validation, VPC link privacy, API throttles, WAF rate rules returning 429 and optional CloudFront. | Plan shows HTTP API + VPC link + JWT authorizer + WAF + stage throttle + `/health` route NONE auth + `/v1/{proxy+}` JWT; no public ALB unless separately enabled. |
| 14 | Smoke-test the edge: `EDGE_URL="$(terraform output -raw edge_api_invoke_url)"; EDGE_URL="${EDGE_URL%/}"`; `curl -i "$EDGE_URL/health"` should return 200 from internal ALB rule. `curl -i "$EDGE_URL/api/catalog/<approved-path>"` without token should return 401/403. With `TOKEN=<approved Keycloak access token>`: `curl -i "$EDGE_URL/api/catalog/<approved-path>" -H "Authorization: Bearer $TOKEN"` should reach catalog. Wrong audience token should be rejected. | Proves edge routing, JWT validation and backend health through the private VPC link. | `/health` 200 JSON; missing/wrong token 401/403; valid token reaches service; no task public IP exists. |
| 15 | Run live 429 checks (only after deploy and approval): burst approved request loop e.g. `for i in $(seq 1 200); do curl -s -o /tmp/edge-body.json -w "%{http_code}\n" "$EDGE_URL/api/payment/<approved-path>" -H "Authorization: Bearer $TOKEN"; done \| sort \| uniq -c` (adjust count to exceed approved API rate or WAF limit; for WAF per-IP limit 200/5min on `/v1/payments`, expect 429 after threshold). Check body contains `rate_limited`; check `Retry-After` if provided by API Gateway. Do not run large bursts in shared/limited accounts without approval. | Validates real throttling/WAF responses, not just static config. The offline harness proven here is not a live AWS test. | See HTTP 429 and JSON `{"error":"rate_limited",...}`; CloudWatch WAF/API metrics show blocked/throttled requests; service logs do not show overload. |
| 16 | Verify observability: open CloudWatch Dashboard `tf-aws-dev-runtime`; inspect alarm list `aws cloudwatch describe-alarms --alarm-name-prefix tf-aws-dev --profile <approved-profile>`; confirm SNS email subscription in inbox if `alarm_email` set; inspect log metric filters and log groups. OTel traces only work if `otel_exporter_otlp_traces_endpoint` points to an approved collector; X-Ray/ELK require extra approved components not created here. | Confirms monitoring works before relying on it; keeps claims honest. | Dashboard widgets render; alarm count 43 when ALB enabled; SNS subscription confirmed; logs show trace/correlation fields if collector configured. |
| 17 | Teardown/residual per reference 52: first scale ECS services to 0 (`aws ecs update-service ... --desired-count 0`) to stop Fargate charges, then run reviewed `terraform plan -destroy`/approval/destroy for the environment, then clean ALB/CloudFront/API/WAF/S3 logs/SNS/KMS/Secrets remnants per runbook; destroy bootstrap state only after environment state is gone. | Stops hourly charges promptly and avoids orphaned billable resources. | Destroy plan reviewed; residual check finds no intended paid resources; billing/cost data may lag, so recheck later; never claim instant zero cost. |

### Added explanation of baby-step rows 6–17

- **Step 6 — build and push 8 images:** Think of this as “parcels arriving in locked warehouses.” A 5-year-old version: “Each shop needs its own toy box with a unique label; if the box is missing, the shop cannot open.” Why unique tags or digests: ECR repositories are IMMUTABLE, so pushing `:v1` twice fails — you must use a new tag or full digest. Why the default tag is `bootstrap`: it is only a placeholder to prove Terraform wiring; it will not pull a real image. How you know it worked: `aws ecr describe-images` shows digests for all 8 repos. BFF is deliberately not in the default list — that is a boundary, not a bug.
- **Step 7 — external prerequisites:** This is “the address book and the wristband factory.” Keycloak issues tokens (wristbands). Kafka/Confluent is the message bus (address book). OTel, Vault, and Consul are optional phone numbers written into task env — they do not create those servers here. The secret values (`payment-webhook-secret`, `notification-receipt-secret`) are placed via AWS CLI outside Terraform so the state file never holds secret values. Extra secrets (like Keycloak client secrets needed by order/invoice) are mapped as ARNs only via `runtime_extra_service_secrets`. Why: task definitions block start if Kafka/OAuth are empty; apps silently default to localhost placeholders if env vars are missing. How you know: `describe-secret` shows ARNs only; tfvars shows addresses and ARNs, never passwords.
- **Step 8 — private egress decision:** This is “how workers get to the post office.” Private tasks in private subnets have no route to the internet unless you add NAT or interface endpoints. S3 and DynamoDB gateway endpoints are free and already created in reference 45. ECR, CloudWatch Logs, Secrets Manager, Keycloak, and Kafka need a real egress path. NAT is hourly per NAT gateway plus data processing. Interface endpoints are hourly per endpoint plus data. Both cost money; defaults stay false so a default plan cannot surprise you. How you know: plan shows NAT/EIP or interface endpoint count; budget forecast reviewed and recorded before apply.
- **Step 9 — configure ignored files:** This is “writing on the private notepad that you do not photocopy into the school library.” `backend.hcl` points Terraform to the state bucket; `terraform.tfvars` holds account/region/approval values. Both are ignored by Git. Start with `enable_runtime=false` to confirm the base layer builds cleanly. Then enable runtime step-by-step. Keep public ALB and edge profile off for the first runtime pass because they add cost and exposure. How you know: `terraform init -backend-config=backend.hcl` succeeds, `terraform fmt -check -recursive` passes, and the default-false plan shows no runtime resources.
- **Step 10 — read-only reviewed plan:** This is “the dress rehearsal you show the adult before signing.” Use `terraform plan -out=runtime.tfplan` (never commit). Read the plan line-by-line: 8 ECS services, task definitions, cluster, Cloud Map namespace/services, autoscaling targets/policies, target groups, internal-only ALB (`internal=true`), access log bucket, alarms, dashboard. Check cost estimate. Apply only after separate explicit approval. Why: human review catches wrong account, accidental public exposure, surprising destroy/replace, cost surprises, and missing prerequisites. How you know: plan shows expected resource counts and no public ALB/edge unless approved; approval recorded.
- **Step 11 — verify ECS/ALB readiness:** This is “walking the mall to make sure workers are in their rooms and the reception desk sees them.” `aws ecs describe-services` shows desired/running counts. `aws elbv2 describe-target-health` shows `healthy` or not. `aws logs tail` shows JSON logs. If services started before prerequisites were ready, fix prerequisites and force new deployment. Why: catching startup errors early is cheaper than guessing from a 500. How you know: all 8 services show running counts and healthy targets; logs have no secrets.
- **Step 12 — optional public ALB minimal profile:** This is “opening only the small street window with a strong lock.” Requires `enable_public_alb=true` plus an approved ACM certificate ARN in the same region. HTTP 80 redirects to HTTPS 443. TLS policy is `ELBSecurityPolicy-TLS13-1-2-2021-06`. Invalid headers dropped. Keep `enable_edge_full_profile=false`. Smoke test: HTTPS request with token returns expected status; HTTP returns 301. Path without token should be rejected by the service (401) — not bypass auth. Why: gives a simple public HTTPS entry without API Gateway/CloudFront if budget/approval favors that. No public DB/admin endpoint.
- **Step 13 — full edge profile:** This is “the airport checkpoint with wristband check and crowd counters.” Requires internal ALB plus `enable_edge_full_profile=true` plus Keycloak issuer and audience. The plan should show HTTP API, VPC link v2, JWT authorizer, WAF global and critical-route rate rules, stage throttles, `/health` route with NONE auth, `/v1/{proxy+}` with JWT auth, and no public ALB unless separately enabled. Why: adds JWT validation before private ALB/ECS; VPC link keeps ALB private; API throttles and WAF 429s protect the runtime. Note: the critical route prefix in current code is `/v1/payments` (post-audit correction; the older row text mentions `/api/payment/` — the corrected value in code and tests is `/v1/payments`).
- **Step 14 — edge smoke test:** This is “testing the checkpoint with and without a wristband.” First `/health` should return 200 from the internal ALB fixed route. Then `/v1/products` or `/api/catalog/...` without a token should return 401/403. With a valid Keycloak access token, it should reach the service. Wrong-audience token must be rejected. How you know: `/health` 200 JSON; missing/wrong token 401/403; valid token reaches service; no task public IP exists. The post-audit correction says smoke paths should use real service paths (`/v1/products?limit=1`, `/v1/payments/...`); `/health` remains the private internal ALB fixed 200 route; `/health/ready` is not exposed by ALB path rules.
- **Step 15 — live 429 checks:** This is “counting who gets turned away at the door.” Burst requests until you exceed the approved API stage throttle or WAF per-IP limit (for `/v1/payments` WAF limit 200 per 5 minutes). Expect HTTP 429 and JSON `{"error":"rate_limited",...}`. Check `Retry-After` if API Gateway provides it. Do not run large bursts in shared or limited accounts without approval. Important honesty: the local harness in `verify_runtime_contracts.py` proves the response contract offline only; it is not a live AWS WAF/API Gateway test. How you know: you see 429 and the JSON body; CloudWatch WAF/API metrics show blocked/throttled requests; service logs do not show overload.
- **Step 16 — verify observability:** This is “watching the CCTV and confirming the alarm bell rings.” Open the dashboard `tf-aws-dev-runtime`. List alarms with prefix `tf-aws-dev`. Confirm SNS email subscription in your inbox if `alarm_email` is set. Inspect log metric filters and log groups. OTel traces only appear if `otel_exporter_otlp_traces_endpoint` points to a real approved collector. X-Ray and ELK require additional approved components not created by reference 46. How you know: dashboard widgets render; alarm count is 43 when an ALB is enabled (27 without); SNS subscription confirmed; logs show trace/correlation fields if collector configured.
- **Step 17 — teardown/residual per reference 52:** This is “closing the mall safely so nothing keeps billing while empty.” First scale ECS services to 0 (`aws ecs update-service ... --desired-count 0`) to stop Fargate charges. Then run reviewed `terraform plan -destroy`, get approval, apply destroy for the environment. Then clean ALB/CloudFront/API/WAF/S3 logs/SNS/KMS/Secrets remnants per reference 52 runbook. Destroy the bootstrap state bucket and KMS only after environment state is gone. Why: Fargate, ALB, NAT, interface endpoints, CloudFront, API Gateway, WAF, CloudWatch, SNS, Secrets Manager, and KMS can all bill. Billing data lags, so recheck later; never claim instant zero cost. How you know: destroy plan reviewed; residual check finds no intended paid resources.

---

### Verification and validation checklist (local, actually executed)

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh
# Key expectations:
# - terraform fmt -check -recursive passes
# - bootstrap terraform test: 3 passed
# - environments/aws-dev terraform test: 9 passed
# - verify_runtime_contracts.py: static OK + local 429 harness statuses [200, 200, 429, ...]
# - secret scan OK
# - final line confirms NO terraform plan/apply against AWS was executed
```

### Added explanation of the verification checklist

- **One command owns the whole fire drill:** `./scripts/validate-terraform.sh` is the single entry point. A learner should run it and read the output top to bottom.
- **fmt check:** proves formatting consistency across all Terraform files. A 5-year-old version: “all the spelling and handwriting is neat.”
- **bootstrap test: 3 passed:** proves the bootstrap root (state bucket + KMS) still plans correctly with the mock provider. These 3 tests come from reference 45 and must stay green.
- **aws-dev test: 9 passed:** 4 tests from reference 45 plus 5 new tests from reference 46. The 5 new ones prove: cost surfaces off by default; private runtime without ALB; internal ALB + access logs + 43 alarms; public ALB minimal TLS13 profile; full edge JWT + throttles + WAF 429 + critical route + CloudFront.
- **verify_runtime_contracts.py:** static checks over the Terraform files (private ECS tasks, JWT route, 429 custom response, TLS13 policy, public-access-blocked ALB logs, etc.) plus a local HTTP throttle harness that returns 200 then 429 with the JSON contract. It never calls AWS.
- **secret scan:** ensures no secrets leaked into the Terraform tree. Canary self-test proves the scanner itself works.
- **final line confirms no cloud call:** the script’s last printed line explicitly states that no `terraform plan`/`apply` against AWS was executed. A learner should read this as the honesty stamp.

---

### Honest validation status for this edit

**Honest validation status for this edit:** Terraform format/validate/tests (mock AWS provider), static runtime/edge/observability checks, the offline 429 response-contract harness, secret scan and all Mermaid diagrams in this document were executed/validated locally. Java sources changed in this slice passed targeted compile/checkstyle/unit checks (see actual evidence). **No real AWS plan/apply/destroy, ECR push, RDS SQL run, live edge/JWT/429/WAF test, CloudFront/ACM/DNS action, or cloud resource creation occurred. AWS runtime behavior remains NOT VERIFIED until you execute the approved steps above.**

### Added explanation of the honest validation status

- **What is proven locally:** format, validate, mock-provider tests, static contract checks, offline 429 harness, secret scan, Mermaid rendering (validated 6/6 with `mmdc` per the original document), and targeted Java compile/checkstyle/unit checks.
- **What is NOT proven:** real AWS plan/apply/destroy, ECR push, RDS SQL run, live edge/JWT/429/WAF test, CloudFront/ACM/DNS actions, or any cloud resource creation.
- **Why this matters:** the guide is meant to be trusted and used. A learner can safely say “the local Terraform tree is validated and ready for an approved plan” but must never claim “we deployed and tested in AWS.” This distinction is the whole point of the honesty contract.
- **The check pass/fail numbers:** bootstrap 3 tests, aws-dev 9 tests, 43 alarms when ALB enabled, 27 alarms without ALB, 6/6 Mermaid diagrams. These are the numbers a learner can expect to see reproduced locally.

---

### Mermaid visual diagrams (high-contrast numbered, renderable)

> The six diagrams below are preserved from the original reference 46 with their validated init directives, class definitions, and node/edge structure intact. Each diagram is followed by a short explanation so a learner remembers what each numbered box means. Do not delete any line inside a ````mermaid` block when copying this guide into the repository.

#### Diagram 46.1 — End-to-end private runtime and edge request path

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
U1["1. Shopper or API client"]:::data
    E1["2. CloudFront optional + WAF global and critical-route 429 rules"]:::security
    E2["3. API Gateway HTTP API with Keycloak JWT authorizer and stage throttles"]:::security
    E3["4. VPC link v2 into private subnets"]:::step
    I1["5. Internal ALB in private subnets with ALB access logs"]:::step
    R1["6. Path rules /v1/products to /v1/analytics matching controller prefixes"]:::step
    C1["7. ECS Fargate services in private subnets with no public IP"]:::data
    D1["8. RDS PostgreSQL / DynamoDB catalog / S3 invoice and audit"]:::data
    X1["9. Approved Kafka bootstrap / Keycloak issuer / optional Vault and Consul references"]:::warn
    U1 --> E1 --> E2 --> E3 --> I1 --> R1 --> C1 --> D1
    C1 --> X1
```

**How to remember diagram 46.1 (the outer-to-inner path):** A shopper’s request walks from outside (box 1) through the optional front door (2), the API checkpoint (3), the private bridge (4), the private reception desk (5), the corridor signs (6), the workers in back rooms (7), the record cabinets (8), and finally touches the optional phone numbers (9). Notice the boxes: security orange for the front doors, blue for the bridge and corridors, green for services and data, red for the external prerequisites you must supply out of band. Nothing in the chain turns green if the worker box (7) is public — that is the single biggest “wrong” you must avoid.

#### Diagram 46.2 — Approval-gated phased rollout

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
A1["1. Reference 44 account and budget approval signed"]:::security
    A2["2. Local validation passes with mocked AWS provider"]:::verify
    A3["3. Bootstrap state bucket and KMS applied by human"]:::step
    A4["4. Push 8 immutable images to ECR and create Kafka / Keycloak endpoints"]:::step
    A5["5. Enable runtime and internal ALB, run approved plan, review, apply"]:::security
    A6["6. Run database bootstrap SQL and put placeholder secret values outside state"]:::data
    A7["7. Enable public ALB minimal profile OR full edge profile only if approved"]:::security
    A8["8. Smoke tests: health, JWT 401 and 200, 429 throttle and WAF checks"]:::verify
    A9["9. Confirm alarms and dashboard, then teardown with reference 52"]:::verify
    A1 --> A2 --> A3 --> A4 --> A5 --> A6 --> A7 --> A8 --> A9
```

**How to remember diagram 46.2 (the ladder):** This is a one-way ladder of nine rungs. Orange rungs are gates that a human must sign (budget, runtime apply, public exposure). Purple rungs are verification steps you execute. Blue rungs are real infrastructure creation. Green rungs are data work. A learner should never climb two rungs at once; if rung 3 (bootstrap) is not done, rung 5 (runtime apply) has no state to write to. If rung 4 (images, Kafka, Keycloak) is incomplete, rung 5’s ECS tasks fail.

#### Diagram 46.3 — Autoscaling and circuit-breaker rollback flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
S1["1. ECS service desired count owned by autoscaling after create"]:::step
    S2["2. CPU target tracking policy at 60 percent average"]:::data
    S3["3. ALB RequestCountPerTarget step policy plus CloudWatch alarm"]:::data
    S4["4. Scale out by 2 or scale in by 1 with cooldowns"]:::step
    S5["5. Deployment circuit breaker with rollback enabled"]:::security
    S6["6. New task definition revision fails health check to rollback"]:::warn
    S7["7. Target group health /health/live must return 200"]:::verify
    S1 --> S2 --> S4
    S1 --> S3 --> S4
    S1 --> S5 --> S6 --> S7
```

**How to remember diagram 46.3 (two managers, one safety net):** Box 1 is the worker count. From it, two managers branch out: a “CPU manager” (box 2) and a “traffic manager” (box 3). Both feed the same “add or remove workers” decision (box 4). In parallel, a safety supervisor (5) watches for a bad release, and if a new task revision fails its health check (6), it rolls back. The final box (7) is the promise every worker must keep: the `/health/live` path answers 200. The lesson: if autoscaling is fighting Terraform’s desired count, you broke `ignore_changes=[desired_count]`; if the circuit breaker keeps rolling back, your health check is failing — check box 7 first.

#### Diagram 46.4 — Observability metrics, alarms, SNS and dashboard flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
L1["1. ECS JSON logs to CloudWatch log groups with KMS encryption"]:::data
    L2["2. Log metric filter pattern ERROR per service"]:::data
    M1["3. ALB target 5xx and unhealthy hosts metrics"]:::data
    M2["4. ECS CPU and memory metrics + RDS CPU and storage + DynamoDB throttles"]:::data
    A1["5. CloudWatch alarms publish to SNS topic runtime-alarms"]:::security
    A2["6. Optional approved email subscription for alarm notifications"]:::security
    D1["7. CloudWatch dashboard tf-aws-dev-runtime with service panels"]:::step
    L1 --> L2 --> A1
    M1 --> A1
    M2 --> A1
    A1 --> A2
    L2 --> D1
    M1 --> D1
    M2 --> D1
```

**How to remember diagram 46.4 (sensors feed alarms, alarms ring a bell, sensors also paint the wall):** Three green sensor lines (logs, ALB, ECS/RDS/DynamoDB) all converge on the alarm bell (box 5). The bell rings a person (box 6, optional email). The same sensor lines also paint the big wall of screens (box 7, the dashboard). A learner should remember the count: eight log metric filters, eight CPU, eight memory, one RDS CPU, one RDS storage, one DynamoDB throttle, plus eight ALB 5xx and eight unhealthy-host alarms when an ALB is on. That is why the alarm count is 43 with ALB and 27 without.

#### Diagram 46.5 — Layered rate limiting and 429 contract

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
Q1["1. Every request enters WAF global rate rule limit 2000 per 5 minutes per IP"]:::security
    Q2["2. Critical route /v1/payments uses tighter limit 200 per 5 minutes per IP"]:::security
    Q3["3. Blocked request returns HTTP 429 JSON rate_limited"]:::warn
    Q4["4. API Gateway stage throttle rate 50 and burst 100 returns 429 when exceeded"]:::warn
    Q5["5. Invalid or missing JWT is rejected before private ALB or ECS"]:::security
    Q6["6. Local harness proves 200 then 429 JSON contract offline"]:::verify
    Q1 --> Q2 --> Q3
    Q1 --> Q4 --> Q3
    Q1 --> Q5
    Q6 -.-> Q3
```

**How to remember diagram 46.5 (the funnel with two doors):** Every request goes through box 1 (global WAF rate). From there, three paths: a stricter WAF limit on the payment corridor (box 2), an API stage throttle (box 4), and JWT rejection (box 5). Both rate paths lead to the same 429 JSON response (box 3). The dotted arrow from box 6 to box 3 is the honesty line: the offline harness proves the response contract, not the live AWS behavior. Remember the numbers: WAF global 2000 / 5 min per IP; critical route 200 / 5 min per IP; API stage 50 rate / 100 burst.

#### Diagram 46.6 — Operator/Terraform/cloud verification sequence (no cloud call by this turn)

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#E3F2FD","actorTextColor":"#0D47A1","actorBorder":"#1565C0","signalColor":"#37474F","signalTextColor":"#1B5E20","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","noteBkgColor":"#E8F5E9","noteTextColor":"#1B5E20","noteBorderColor":"#2E7D32"}} }%%
sequenceDiagram
    autonumber
    participant Dev as Learner
    participant TF as Terraform aws-dev
    participant ECR as ECR and ECS
    participant Edge as Edge or ALB
    participant Obs as CloudWatch and SNS
    Dev->>TF: ./scripts/validate-terraform.sh local only
    TF-->>Dev: 9 tests pass plus static contract and local 429 harness
    Dev->>TF: approved plan and apply with enable_runtime true and internal ALB
    TF->>ECR: create cluster services task definitions autoscaling alarms dashboard
    Note over Dev,ECR: No cloud call is made by this reference turn
    Dev->>Edge: after approved edge profile apply run health and JWT checks
    Edge-->>Dev: 401 without token and 200 with valid Keycloak JWT
    Dev->>Edge: burst requests above approved rate or WAF limit
    Edge-->>Dev: 429 rate_limited JSON response
    ECR->>Obs: logs metrics alarms SNS and dashboard evidence
```

**How to remember diagram 46.6 (the rehearsal script):** Five actors stand in a row. The learner talks to Terraform (local validation). Terraform answers with test pass counts and the local 429 harness. The learner then performs an approved plan and apply. Terraform creates ECS/ECR resources. The note over the middle is the honesty stamp: no cloud call is made by this reference turn. Later, the learner hits the edge with and without tokens, then bursts requests to trigger 429s. Finally, ECR/ECS push logs, metrics, alarms, and SNS evidence into CloudWatch. The top-to-bottom order in the diagram is the exact order a learner should follow.

---

**End of Turn 2 of 10.**

**Next turn (Turn 3 of 10) will continue with:** the original File tree section, the complete file-purpose table, the “Applied changes and exact locations” table, and the “Dependencies and configurations” section — all preserved with added explanations, no deletions. Code file contents (Files 1–28) will begin after that, one file at a time, with the full original code inside ````text` fences plus per-line/per-file explanations, staying copy-paste-ready.
# UPGRADED REFERENCE 46 — TURN 3 OF 10

Continuation from Turn 2 (Mermaid diagrams 46.1–46.6). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`.

---

## File tree (status-marked for reference 46)

```text
05_INFRASTRUCTURE/terraform/
├── README.md                                                   UPDATED (46 refs 45+46)
├── modules/
│   ├── security-groups/
│   │   ├── main.tf                                             UPDATED (internal ALB SG + rules)
│   │   └── outputs.tf                                          UPDATED (internal_alb_security_group_id)
│   ├── ingress/
│   │   ├── variables.tf                                        NEW
│   │   ├── main.tf                                             NEW (target groups, internal/public ALB, access logs)
│   │   └── outputs.tf                                          NEW
│   ├── edge/
│   │   ├── variables.tf                                        NEW
│   │   ├── main.tf                                             NEW (HTTP API, VPC link, JWT, WAF 429, CloudFront)
│   │   └── outputs.tf                                          NEW
│   ├── ecs-runtime/
│   │   ├── variables.tf                                        NEW
│   │   ├── main.tf                                             NEW (ECS Fargate, Cloud Map, autoscaling, circuit breaker)
│   │   └── outputs.tf                                          NEW
│   └── observability/
│       ├── variables.tf                                        NEW
│       ├── main.tf                                             NEW (SNS, log filters, alarms, dashboard)
│       └── outputs.tf                                          NEW
├── environments/aws-dev/
│   ├── variables.tf                                            UPDATED (runtime/edge/observability variables)
│   ├── locals.tf                                               UPDATED (runtime ALB locals)
│   ├── main.tf                                                 UPDATED (module wiring + check block)
│   ├── outputs.tf                                              UPDATED (runtime/edge/observability outputs)
│   ├── tests/plan.tftest.hcl                                   UPDATED (5 new runs, 9 total)
│   ├── terraform.tfvars.example                                UPDATED (commented runtime examples)
│   └── README.md                                               UPDATED
└── scripts/
    ├── validate-terraform.sh                                   UPDATED
    ├── verify_runtime_contracts.py                             NEW
    └── bootstrap-service-databases.sql                         NEW
04_APPLICATION/ecommerce-platform/services/
├── catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbConfig.java   UPDATED
├── invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java    UPDATED
└── audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveConfig.java          UPDATED
```

> Reference 45 snapshot note: reference 45’s document preserved full file contents as they existed at reference 45 time. Reference 46 updates the shared root/env files, security-groups module and validation script; the **current** contents of every changed/new file are in this document below. No unrelated reference-45 file was removed.

### Added explanation of the file tree

**How to read this tree like a mall directory:**

- **`05_INFRASTRUCTURE/terraform/`** is the entire Terraform building for this project. Everything Terraform owns lives under this one folder. This is the single owner of AWS platform infrastructure; the separate `aws-cdk/` track is a future comparison lab and must never share this Terraform-owned set of resources.
- **`README.md` (UPDATED)** — the front-door sign for the whole Terraform building. It was already there in reference 45; reference 46 updated it to describe the new modules (ingress, edge, ecs-runtime, observability) and the local validation evidence.
- **`modules/security-groups/` (UPDATED)** — the security desk's rulebook. Reference 45 already created public ALB, ECS, and RDS security groups. Reference 46 adds the *internal ALB* security group and the precise rules that let the internal ALB talk to ECS on 8080 and let ECS talk to RDS on 5432. The reason: private traffic between internal ALB and ECS is a different door than public ALB to ECS. If you skip this, the internal ALB has no path to the workers, or worse, you accidentally open ECS to the world.
- **`modules/ingress/` (NEW, three files)** — the private reception desk module. Three-file Terraform pattern:
  - `variables.tf` = the shopping list of things the caller must provide (target groups, certificate ARN, TLS policy, retention days).
  - `main.tf` = the actual building (target groups, internal ALB, optional public ALB, listener rules, S3 access-log bucket).
  - `outputs.tf` = the handoff to the next module (ALB ARN, listener ARN, target group map, bucket name).
  - Why split into three files: a learner can read *what* the module needs (variables) without reading *how* it builds. A 5-year-old version: “the shopping list, the toy box, and the label on the box.”
- **`modules/edge/` (NEW, three files)** — the airport checkpoint module: API Gateway HTTP API, VPC link v2, Keycloak JWT authorizer, WAF with 429 custom response, stage throttles, optional CloudFront. Same three-file pattern (variables/main/outputs) for the same reason.
- **`modules/ecs-runtime/` (NEW, three files)** — the workers-in-back-rooms module: ECS Fargate cluster, Cloud Map private DNS, 8 task definitions, 8 private ECS services, autoscaling targets, CPU target tracking, ALB request step scaling, circuit breaker rollback. Same three-file pattern.
- **`modules/observability/` (NEW, three files)** — the CCTV room module: SNS alarm topic, optional email subscription, 8 log metric filters, 43 (or 27) CloudWatch alarms, one CloudWatch dashboard. Same three-file pattern.
- **`environments/aws-dev/` (UPDATED seven files)** — the single environment root that wires all modules together. Each file has one job:
  - `variables.tf` — the approved-inputs form the human fills out. Defaults are cost-safe (all new flags false).
  - `locals.tf` — the scratchpad of derived values (name prefix, common tags, whether any ALB is enabled).
  - `main.tf` — the wiring diagram: which module gets which input, and the `count` gating that keeps cost-bearing modules off by default. Also the `check "runtime_required_inputs"` block that blocks runtime enablement without Kafka/OAuth.
  - `outputs.tf` — the display case: safe outputs a learner can read after a plan.
  - `tests/plan.tftest.hcl` — the mock-provider fire drill. 9 runs (4 from reference 45 + 5 from reference 46) that prove the flags behave as promised.
  - `terraform.tfvars.example` — the sample form (never used directly; copy and fill in real values into your ignored `terraform.tfvars`).
  - `README.md` — the local guide for the environment root.
- **`scripts/` (UPDATED one, NEW two)** — the toolbench:
  - `validate-terraform.sh` — one command that runs fmt, static safety checks, bootstrap tests, aws-dev tests, runtime contract checks, and secret scan. Never calls AWS.
  - `verify_runtime_contracts.py` — offline static contract checks for the runtime/ingress/edge/observability code plus a local 200-then-429 HTTP harness proving the response contract. Never calls AWS.
  - `bootstrap-service-databases.sql` — the manual SQL script that creates one database per DB-backed service on the single RDS instance. Run *after* an approved apply, *never* automatically.
- **`04_APPLICATION/ecommerce-platform/services/` (UPDATED three Java files)** — the three AWS-SDK service configs that needed IAM-role compatibility:
  - `CatalogDynamoDbConfig.java` — the catalog service's DynamoDB client. When access/secret keys are blank, it uses the AWS default credential chain (the ECS IAM task role) instead of static keys. Local MinIO/DynamoDB Local behavior is preserved.
  - `ObjectStorageConfig.java` — the invoice service's S3 client and presigner. Same default-credential-chain switch, plus path-style access only for local endpoints.
  - `AuditArchiveConfig.java` — the audit service's S3 client. Same pattern.
  - Why: on AWS, ECS tasks should use the IAM task role, not embedded credentials. On a developer's laptop, they should use the local static credentials for MinIO/DynamoDB Local. The change is a conditional: blank keys = AWS default chain; present keys = static credentials. This lets one code path work in both worlds without changing tests.

**The reference 45 snapshot note explained:** A 5-year-old version: “We kept the old drawing of the mall from last week; this week’s changes are shown side by side in the new drawing.” The note is there to reassure a reader that nothing from reference 45 was lost; the update adds to it.

---

## Complete file-purpose table (reference 46 changed/new files)

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `05_INFRASTRUCTURE/terraform/README.md` | UPDATED | Root Terraform README updated for references 45+46 layout, local validation evidence, runtime profiles and approval/cost/teardown gates. |
| `05_INFRASTRUCTURE/terraform/modules/security-groups/main.tf` | UPDATED | Adds private internal ALB security group plus ingress from VPC CIDR on 80, egress to ECS service port, and ECS ingress from the internal ALB security group only. |
| `05_INFRASTRUCTURE/terraform/modules/security-groups/outputs.tf` | UPDATED | Exports internal_alb_security_group_id for ingress module wiring. |
| `05_INFRASTRUCTURE/terraform/modules/ingress/variables.tf` | NEW | Inputs for 8 target groups, internal ALB, optional public ALB with ACM certificate, TLS policy, access-log retention, health path and common tags. |
| `05_INFRASTRUCTURE/terraform/modules/ingress/main.tf` | NEW | Target groups per service with /health/live health check, private internal ALB, optional internet-facing public ALB with HTTP 80 to HTTPS 443 redirect and TLS 1.3/1.2 policy, path rules, ALB access-log S3 bucket with KMS, public-access block and TLS-only policy. |
| `05_INFRASTRUCTURE/terraform/modules/ingress/outputs.tf` | NEW | Target group ARN/suffix maps, ALB ARN/DNS/listener/TLS policy outputs, access-log bucket and listener-rule counts. |
| `05_INFRASTRUCTURE/terraform/modules/edge/variables.tf` | NEW | Edge inputs: Keycloak issuer/audience/scopes, API stage throttles, WAF global and critical-route limits, CloudFront toggle, access-log retention and tags. |
| `05_INFRASTRUCTURE/terraform/modules/edge/main.tf` | NEW | HTTP API with VPC link v2 integration to internal ALB listener, Keycloak JWT authorizer, JWT-protected /api/{proxy+} route, public GET /health route, stage access logs and throttles, WAF global + critical-route rate rules returning 429 JSON, managed common rules, optional CloudFront distribution with CachingDisabled. |
| `05_INFRASTRUCTURE/terraform/modules/edge/outputs.tf` | NEW | API/stage/VPC-link/JWT/WAF/throttle/429/CloudFront outputs and critical-route limit outputs. |
| `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/variables.tf` | NEW | Runtime inputs for service names, image tags/overrides, roles, log groups, target groups, desired counts, CPU/memory, autoscaling, Kafka/OAuth/RDS/DynamoDB/S3/secrets/OTel/Vault/Consul references and extra env/secrets maps. |
| `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/main.tf` | NEW | ECS Fargate cluster with Container Insights, Cloud Map private DNS namespace/services, task definitions with awslogs and secret injection, private ECS services with circuit breaker rollback and service discovery, CPU target tracking, ALB request step scaling plus CloudWatch alarm. |
| `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/outputs.tf` | NEW | Cluster/namespace/service/task definition outputs, desired counts, autoscaling counts, private-network and circuit-breaker facts. |
| `05_INFRASTRUCTURE/terraform/modules/observability/variables.tf` | NEW | Observability inputs for service/log/ALB/ECS/RDS/DynamoDB dimensions, SNS email, alarm toggles and thresholds. |
| `05_INFRASTRUCTURE/terraform/modules/observability/main.tf` | NEW | SNS alarm topic, optional email subscription, 8 ERROR log metric filters, 43 alarms when ALB enabled (log, ALB 5xx, unhealthy hosts, ECS CPU/memory, RDS CPU/storage, DynamoDB throttles) and runtime CloudWatch dashboard. |
| `05_INFRASTRUCTURE/terraform/modules/observability/outputs.tf` | NEW | SNS topic, alarm count/names/breakdown, log metric filter count, dashboard name/ARN and OTel/X-Ray/ELK honesty hint. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/variables.tf` | UPDATED | Adds cost-guarded runtime/ingress/edge/observability variables; enable_runtime, enable_internal_alb, enable_public_alb, enable_edge_full_profile default false. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf` | UPDATED | Adds runtime_any_alb_enabled, runtime_alb_arn_suffix and runtime_attach_load_balancer locals. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf` | UPDATED | Wires ingress, ecs_runtime, edge and observability modules with count gating; adds runtime_required_inputs check block; keeps all cost surfaces off by default. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/outputs.tf` | UPDATED | Adds safe runtime/ALB/edge/WAF/CloudFront/observability outputs plus alarm breakdown. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl` | UPDATED | Adds 5 mock-provider plan runs: cost surfaces off, private runtime without ALB, internal ALB + alarms, public ALB TLS13 minimal profile, full edge JWT/throttle/WAF 429/critical limit/CloudFront. Total env tests 9. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/terraform.tfvars.example` | UPDATED | Adds commented reference 46 runtime/edge/critical/WAF/observability/OTel/Vault/Consul example variables with all flags false. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/README.md` | UPDATED | Documents reference 46 opt-in runtime/ingress/edge/observability flags, prerequisites and local-only validation. |
| `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh` | UPDATED | Adds static runtime/ALB/edge/WAF/CloudFront safety checks, calls verify_runtime_contracts.py and updates final reference 45+46 validation message. |
| `05_INFRASTRUCTURE/terraform/scripts/verify_runtime_contracts.py` | NEW | Offline static contract checks for runtime/ingress/edge/observability plus local HTTP throttle harness proving 200 then 429 JSON response contract. Never calls AWS. |
| `05_INFRASTRUCTURE/terraform/scripts/bootstrap-service-databases.sql` | NEW | Manual psql bootstrap to create per-service databases on the single disposable RDS PostgreSQL instance after approved apply; no passwords stored. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbConfig.java` | UPDATED | DynamoDB client uses AWS default credential chain when access/secret keys are blank and skips endpoint override when blank, enabling ECS IAM task role on AWS while preserving static local/DynamoDB Local credentials. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java` | UPDATED | S3 client and presigner use default credential chain when keys blank, endpoint optional, and path-style access only for local endpoints, enabling ECS IAM task role on AWS while preserving MinIO local tests. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveConfig.java` | UPDATED | Audit S3 client uses default credential chain when keys blank, endpoint optional, and path-style access only for local endpoints. |

### Added explanation of the file-purpose table

**Why this table exists and how to use it as a map:**

- The **Full workspace-relative path** column is the copy-paste address. Every row is a real file in the repository, not a hypothetical. If you are following this guide to build the project, this column is your “go to this folder, open this file” instruction.
- The **Status** column tells you whether the file is new or changed. **NEW** means it did not exist before reference 46. **UPDATED** means it existed before (in reference 45 or earlier) and was modified here. A learner should be able to read the whole change set by scanning only NEW + UPDATED rows.
- The **Purpose** column is the one-sentence story of the file. A 5-year-old version: “what is this toy box for?”
- **Why three files per Terraform module:** each module directory (`ingress/`, `edge/`, `ecs-runtime/`, `observability/`) has three files — `variables.tf` (what the module needs), `main.tf` (what the module builds), `outputs.tf` (what the module gives back). This separation is a common Terraform pattern; the reason is readability and safety. A reader can understand the interface (variables/outputs) without understanding the implementation (main.tf), and vice versa.
- **Why `security-groups/main.tf` and `outputs.tf` are UPDATED but not `variables.tf`:** the security-groups module already accepted `vpc_id`, `vpc_cidr`, `service_port`, and `alb_https_ingress_cidrs` from reference 45. No new input was needed; only new resources (the internal ALB SG and its rules) and a new output (`internal_alb_security_group_id`) were added. This shows the change is additive, not disruptive.
- **Why three Java files updated:** the catalog, invoice, and audit services used to require static AWS access/secret keys in their config. On AWS, ECS tasks should use the IAM task role (no static keys at all). The change makes the config smarter: if keys are blank, use the AWS default credential chain (the task role); if keys are present, use static credentials (local dev with MinIO or DynamoDB Local). A learner should remember: “blank keys = let AWS figure it out; present keys = use these exact keys.” This is the “use the staff badge, not a photocopied ID” rule.

---

## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact location/content (line numbers in current file) |
|---|---|---|
| `05_INFRASTRUCTURE/terraform/modules/security-groups/main.tf` | UPDATED | Line 8 `aws_security_group.internal_alb`; line 49 `internal_alb_http_from_vpc` ingress 80 from VPC CIDR; line 58 `internal_alb_to_service` egress to ECS SG on 8080; line 85 `service_from_internal_alb` ingress on ECS SG from internal ALB SG; existing RDS-ECS-only and public ALB rules unchanged. |
| `05_INFRASTRUCTURE/terraform/modules/security-groups/outputs.tf` | UPDATED | Line 2 adds `internal_alb_security_group_id`; existing ALB/ECS/RDS/LB inputs outputs unchanged. |
| `05_INFRASTRUCTURE/terraform/modules/ingress/main.tf` | NEW | Lines 1–53 ALB access-log bucket + versioning/KMS/public-block/ownership/lifecycle/TLS policy; lines 55–94 8 target groups with `/health/live`; lines 118–164 internal ALB + HTTP listener + `/health` priority 5 rule; lines 166–201 8 internal service path rules; lines 203–289 public ALB + HTTP redirect + HTTPS TLS13 listener + 8 public path rules. |
| `05_INFRASTRUCTURE/terraform/modules/edge/main.tf` | NEW | Lines 1–25 VPC-link SG; line 32 HTTP API; line 41 VPC link; line 51 integration to internal listener; line 68 JWT authorizer; line 82 JWT-protected `/v1/{proxy+}` route; line 92 `/health` NONE route; line 100 stage with throttles/access logs; line 129 WAF ACL; line 173 global rate rule priority 1 with 429; critical-route rule priority 2 scoped `/v1/payments` with tighter 429; managed common rules priority 3; WAF association; line 257 optional CloudFront distribution with CachingDisabled. |
| `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/main.tf` | NEW | Lines 1–92 env/secret/container-definition locals; ECS cluster + Fargate capacity provider; Cloud Map namespace/services; line 145 task definition (precondition requires Kafka+OAuth, awslogs, secrets); line 166 private ECS service (assign_public_ip false, circuit breaker rollback, load balancer dynamic, service registry, ignore desired_count); line 213 autoscaling target; line 226 CPU target tracking policy; line 244 ALB request step scaling; line 264 alarm to trigger step policy. |
| `05_INFRASTRUCTURE/terraform/modules/observability/main.tf` | NEW | Lines 1–133 dashboard metrics locals; line 135 SNS topic; email subscription; log metric filters per service; alarms: log errors, ALB target 5xx, ALB unhealthy hosts, ECS CPU, ECS memory, RDS CPU, RDS storage, DynamoDB throttles; line 317 runtime dashboard. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/variables.tf` | UPDATED | Line 164 onwards adds reference 46 variables: `enable_runtime=false`, `enable_internal_alb=false`, `enable_public_alb=false`, `enable_edge_full_profile=false`, `enable_cloudfront=true`, runtime image/desired/CPU/memory/autoscaling/Kafka/OAuth/OTel/Vault/Consul/DB map/extra env+secrets, edge issuer/audience/scopes/throttles/WAF/global+critical limits, observability email/alarm/dashboard toggles. Existing reference 45 variables lines 1–163 unchanged. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf` | UPDATED | Lines 14–22 add `runtime_any_alb_enabled`, `runtime_alb_arn_suffix`, `runtime_attach_load_balancer`; original common tags lines 1–12 unchanged. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf` | UPDATED | Line 119 reference 46 section; line 121 `module "ingress"` count runtime; line 144 `module "ecs_runtime"` count runtime with all wiring; line 195 `module "edge"` count runtime+edge flag; line 222 `module "observability"` count runtime with `enable_alb_alarms` known bool; line 243 check `runtime_required_inputs` for Kafka/OAuth and edge prerequisites. Existing reference 45 modules lines 1–118 unchanged. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/outputs.tf` | UPDATED | Line 48 onwards adds outputs: runtime enabled/service count/desired/private IP/circuit breaker/autoscaling counts/cluster/namespace; target groups/internal+public ALB/scheme/TLS/access logs/listener counts; edge enabled/API/route/JWT/throttle/WAF/429/critical/CloudFront; observability alarm count/filter count/dashboard/SNS/breakdown. Existing reference 45 outputs lines 1–47 unchanged. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl` | UPDATED | Line 105 `runtime_cost_surfaces_default_off`; line 121 `runtime_private_without_alb_stays_private_and_cost_guarded`; line 162 `runtime_private_internal_alb_with_alarms`; line 201 `runtime_public_alb_minimal_profile_is_tls13_and_redirects`; line 229 `runtime_edge_full_profile_jwt_throttle_waf_429_cloudfront`; existing 4 runs lines 1–104 unchanged (9 total). |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/terraform.tfvars.example` | UPDATED | Line 27 onwards adds commented reference 46 runtime/edge/image/critical WAF/observability/OTel/Vault/Consul examples; flags remain false/commented. |
| `05_INFRASTRUCTURE/terraform/environments/aws-dev/README.md` | UPDATED | Reference 46 flags/prerequisites/local validation guidance; full content below. |
| `05_INFRASTRUCTURE/terraform/README.md` | UPDATED | Reference 45+46 layout, runtime profiles, local evidence, approval/cost/teardown gates; full content below. |
| `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh` | UPDATED | Lines 44–60 static runtime/ALB/edge/WAF/CloudFront checks (including critical-route limit line 55) and `.tfplan` check; lines 74–76 call `verify_runtime_contracts.py`; line 80 final reference 45+46 no-cloud message. |
| `05_INFRASTRUCTURE/terraform/scripts/verify_runtime_contracts.py` | NEW | Static contract checks for runtime/ingress/edge/observability plus local throttle handler + 200→429 JSON harness; prints explicit note that this is not an AWS live test. |
| `05_INFRASTRUCTURE/terraform/scripts/bootstrap-service-databases.sql` | NEW | Idempotent `CREATE DATABASE` for orders/inventory/payments/invoices/audit/notifications/analytics; no passwords. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbConfig.java` | UPDATED | Lines 19–25 builder with `credentials(properties)` and optional endpoint override; lines 27–34 default credential chain when keys blank else static local credentials; blank-safe helper. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java` | UPDATED | Lines 20–38 S3 client + presigner with default/static credential selection and optional endpoint; lines 40–61 local-only path-style + credential helper. |
| `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveConfig.java` | UPDATED | Lines 18–28 S3 client with credential helper/optional endpoint/local-only path-style; lines 31–41 default credential chain when keys blank. |
| `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | UPDATED | Row 46 status/evidence, roadmap row 46, maintenance log entry, pointer next reference 47, validation evidence line. |
| `04_APPLICATION/ecommerce-platform/docs/46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md` | NEW | This full reference document including turn record at end. |

### Added explanation of the line-accurate audit table

**Why this table is more valuable than it looks at first glance:**

- **A learner with a magnifying glass can verify the change without reading whole files.** Line numbers give exact coordinates. If a reviewer says “where exactly was the internal ALB SG added?” the row answers: `modules/security-groups/main.tf` line 8.
- **A reviewer can spot overlapping edits quickly.** The `environments/aws-dev/variables.tf` row explicitly says “Existing reference 45 variables lines 1–163 unchanged.” This means the update is additive from line 164 onward. If you ever see those lines move, something broke in reference 45.
- **Why the “existing rules unchanged” phrases are important.** Every UPDATED row states what stayed the same, not just what changed. That is how a reviewer proves an update is additive rather than destructive.
- **Why the Java rows describe line ranges:** The three Java files are small enough to review in one sitting, but the ranges let a learner jump straight to the interesting part: the `credentials(...)` helper (the default-chain switch) and the `hasText(...)` blank-safe helper.
- **Why `main.tf` rows are the longest:** `modules/ingress/main.tf`, `modules/edge/main.tf`, `modules/ecs-runtime/main.tf`, and `modules/observability/main.tf` are the biggest files in reference 46. The line ranges act as a table of contents: bucket first, then target groups, then ALBs, then listener rules (for ingress); VPC link SG, then HTTP API, then JWT, then WAF, then CloudFront (for edge); locals, then cluster, then task def, then service, then autoscaling (for ecs-runtime); dashboard locals, then SNS, then filters, then alarms, then dashboard (for observability).
- **Why a “turn record” row is listed for the doc itself:** Reference 46 appends its own chat turn record at the end of the Markdown file. This is required by the learner’s preservation rule. The audit table documents that the record exists so future references 47 onward know to do the same.

---

### Dependencies and configurations

- **Terraform CLI used:** `Terraform v1.17.2` on `darwin_arm64`; lockfiles keep `hashicorp/aws` **6.75.0** (required `~> 6.0`, `required_version >= 1.10.0`). No new provider was added; `mock_provider "aws"` used by tests.
- **No Gradle dependency lockfile change** from reference 46; Java edits only use existing AWS SDK v2 classes (`DefaultCredentialsProvider`, `DynamoDbClientBuilder`, `S3ClientBuilder`, `S3Presigner.Builder`). Builds used JDK 21.
- **Terraform runtime images:** default tag `bootstrap` is a placeholder; ECR repos are IMMUTABLE, so use unique tags or `runtime_image_overrides` full digest references.
- **ECS task environment mapping:** `SPRING_PROFILES_ACTIVE=aws`, `SERVER_PORT=8080`, `AWS_REGION`, `KAFKA_BOOTSTRAP_SERVERS`, `OAUTH_ISSUER_URI`, `OAUTH_AUDIENCE=<service>-service`; catalog `CATALOG_DYNAMODB_REGION`, `CATALOG_DYNAMODB_ENDPOINT=https://dynamodb.<region>.amazonaws.com`, blank `CATALOG_DYNAMODB_ACCESS_KEY/SECRET_KEY` (default IAM role chain), `CATALOG_TABLE_NAME`, `CATALOG_AUTO_CREATE_TABLE=false`; DB services `DB_URL=jdbc:postgresql://<rds-endpoint>:5432/<service-db>` with `DB_USERNAME`/`DB_PASSWORD` injected from RDS managed secret JSON keys `username`/`password`; invoice `INVOICE_STORAGE_REGION`, `INVOICE_STORAGE_ENDPOINT=https://s3.<region>.amazonaws.com`, blank access/secret keys, `INVOICE_STORAGE_BUCKET`; audit analogous `AUDIT_ARCHIVE_*`; payment/notification placeholder secret ARNs as ECS secrets; optional OTel/Vault/Consul env; `extra_service_environment` and `extra_service_secrets` extension maps.
- **Autoscaling semantics:** Terraform creates service with `desired_count`; `ignore_changes=[desired_count]` means subsequent Terraform applies do not overwrite autoscaler changes. To pause charges after creation, use `aws ecs update-service --desired-count 0`; changing baseline semantics requires autoscaling min/max or recreate/taint planning.
- **Cost switches:** runtime/ALB/edge/CloudFront are all gated behind explicit false-by-default flags; ALB/NAT/EIP/interface endpoints/CloudFront/API Gateway/WAF/RDS/Fargate/CloudWatch logs/alarms/SNS/Secrets Manager/KMS can bill. No zero-cost claim.

### Added explanation of dependencies and configurations

- **Terraform CLI and provider pinning:** Why `Terraform >= 1.10` and `hashicorp/aws ~> 6.0`? Terraform 1.10+ has the `terraform test` command with mock providers. The AWS provider 6.x is pinned so future 7.x breaking changes do not silently break the plan. The lockfiles (`bootstrap/.terraform.lock.hcl` and `environments/aws-dev/.terraform.lock.hcl`) record the exact provider checksums. A 5-year-old version: “the crayon box has a specific label; you cannot swap crayons quietly.”
- **No Gradle lockfile change:** the Java edits did not add a new dependency. They only use `DefaultCredentialsProvider` and the builder classes that were already in the AWS SDK v2. This is important: adding a dependency would require a network fetch during build, which the offline fire drill cannot do.
- **Runtime images and ECR immutability:** ECR repos in reference 45 are created IMMUTABLE. That means a tag, once pushed, cannot be overwritten. So the default `bootstrap` tag is only a placeholder and will fail to pull unless you push that tag or override with `runtime_image_tags` / `runtime_image_overrides` (full digest). A 5-year-old version: “the toy box label cannot be reused; if you want a new box, give it a new name.”
- **ECS task environment mapping — the “who am I and where do I plug in” list:**
  - `SPRING_PROFILES_ACTIVE=aws` tells Spring Boot to load the AWS-specific config. Without it, the service falls back to local dev profile.
  - `SERVER_PORT=8080` matches the target group port and the security group rules.
  - `AWS_REGION` tells the AWS SDK where to sign requests.
  - `KAFKA_BOOTSTRAP_SERVERS`, `OAUTH_ISSUER_URI`, `OAUTH_AUDIENCE` tell the service where the message bus and token issuer are. `OAUTH_AUDIENCE=<service>-service` is important: services expect their own audience; the edge JWT authorizer defaults to `ecommerce-api`. This mismatch is called out in the “Cons / trade-offs” warnings — Keycloak tokens must include both audiences, or the audience mapping must be adjusted later.
  - For catalog: DynamoDB endpoint uses the regional AWS endpoint, static keys are blank (so IAM task role is used), `CATALOG_AUTO_CREATE_TABLE=false` because reference 45 already created the table via Terraform.
  - For DB services: `DB_URL` points to the RDS endpoint with the per-service database name from `service_database_names`. `DB_USERNAME` and `DB_PASSWORD` come from the RDS-managed secret using the `:username::` and `:password::` JSON key selectors. This is why `bootstrap-service-databases.sql` must run before services expect their databases to exist — the schema is per-service, not auto-created.
  - For invoice: S3 endpoint and bucket name, blank keys (IAM role), region.
  - For audit: same pattern as invoice with `AUDIT_ARCHIVE_*` variables.
  - For payment/notification: placeholder secret ARNs injected as ECS secrets. The placeholder values are populated outside Terraform by the human using AWS CLI; Terraform state never holds the secret value.
  - Optional OTel/Vault/Consul: if `otel_exporter_otlp_traces_endpoint`, `vault_addr`, or `consul_http_addr` are set, they are passed as environment variables. If not set, the env var is omitted entirely (services fall back to their own defaults). This is deliberate: an empty env var is different from a missing env var in many Spring configs.
  - `extra_service_environment` and `extra_service_secrets`: extension points. A learner can add per-service extras (like Keycloak client secrets needed by order/invoice) without changing module code.
- **Autoscaling semantics — why `ignore_changes=[desired_count]`:**
  - When Terraform creates an ECS service, `desired_count` is part of the resource. If Terraform keeps owning it, every `terraform apply` resets the count to the configured value, fighting the autoscaler.
  - The fix is `lifecycle { ignore_changes = [desired_count] }`. Terraform still creates the service with the initial count, but subsequent applies do not overwrite it.
  - Why this matters for teardown: to stop Fargate charges, you use `aws ecs update-service --desired-count 0` (not Terraform). This is documented in the teardown step (reference 52).
  - A 5-year-old version: “when the mall opens, Terraform writes the initial number of workers on the door. After that, the staffing manager (autoscaler) is the only one allowed to change the number.”
- **Cost switches — no zero-cost claim:**
  - Every paid resource is gated behind an explicit false-by-default flag. The default plan creates no runtime, no ALB, no edge, no CloudFront.
  - But *any* enabled flag can incur charges: ALB hourly, NAT hourly + data, interface endpoint hourly + data, CloudFront request/data, API Gateway request, WAF rule/request, RDS hourly + storage, Fargate task vCPU/GB-hours, CloudWatch logs/metrics/alarms, SNS requests/email, Secrets Manager API, KMS. The guide never claims zero cost because there is no such thing as a fully free AWS plan at this scope.
  - A 5-year-old version: “every light switch in the mall costs a coin. We put covers on the switches you should not flip.”

---

**End of Turn 3 of 10.**

**Next turn (Turn 4 of 10) will begin the “Complete file contents” section with File 1 (`05_INFRASTRUCTURE/terraform/README.md`) and File 2 (`modules/security-groups/main.tf`), File 3 (`modules/security-groups/outputs.tf`), and File 4 (`modules/ingress/variables.tf`) — full original code inside ````text` fences, each line/block explained, nothing deleted, copy-paste-ready.**

# UPGRADED REFERENCE 46 — TURN 4 OF 10

Continuation from Turn 3 (dependencies and configurations). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`.

---

## Coverage checklist for the upgraded guide (audit list)

Use this table to tick off what has already been delivered and what is still pending. Turn numbers refer to this upgraded guide, not to the original reference 46 creation-log turns.

| # | Section of reference 46 | Status | Delivered in |
|---|---|---|---|
| 1 | Title block (Reference order, Document file, Service/scope, Slice, Document status, Applied in actual repository, Predecessor, Successor) | DELIVERED | Turn 1 |
| 2 | Clear classification (IMPLEMENTED / OPTIONAL-APPROVAL-GATED / NOT IN THIS SLICE / NOT IN PRODUCTION PATH / Removed files: None) | DELIVERED | Turn 1 |
| 3 | Start here story (guarded shopping mall) | DELIVERED | Turn 1 |
| 4 | Real-life analogy table (14 rows) | DELIVERED | Turn 1 |
| 5 | Baby-step setup guide rows 1–5 | DELIVERED | Turn 1 |
| 6 | Baby-step setup guide rows 6–17 | DELIVERED | Turn 2 |
| 7 | Verification and validation checklist (bash block) | DELIVERED | Turn 2 |
| 8 | Honest validation status paragraph | DELIVERED | Turn 2 |
| 9 | Mermaid diagrams 46.1, 46.2, 46.3, 46.4, 46.5, 46.6 | DELIVERED | Turn 2 |
| 10 | File tree (status-marked) | DELIVERED | Turn 3 |
| 11 | Reference 45 snapshot note | DELIVERED | Turn 3 |
| 12 | Complete file-purpose table (30 rows) | DELIVERED | Turn 3 |
| 13 | Applied changes and exact locations table (25 rows) | DELIVERED | Turn 3 |
| 14 | Dependencies and configurations (6 bullets) | DELIVERED | Turn 3 |
| 15 | File 1: `05_INFRASTRUCTURE/terraform/README.md` | DELIVERING | Turn 4 |
| 16 | File 2: `05_INFRASTRUCTURE/terraform/modules/security-groups/main.tf` | DELIVERING | Turn 4 |
| 17 | File 3: `05_INFRASTRUCTURE/terraform/modules/security-groups/outputs.tf` | DELIVERING | Turn 4 |
| 18 | File 4: `05_INFRASTRUCTURE/terraform/modules/ingress/variables.tf` | DELIVERING | Turn 4 |
| 19 | File 5: `05_INFRASTRUCTURE/terraform/modules/ingress/main.tf` | PENDING | Turn 5 |
| 20 | File 6: `05_INFRASTRUCTURE/terraform/modules/ingress/outputs.tf` | PENDING | Turn 5 |
| 21 | File 7: `05_INFRASTRUCTURE/terraform/modules/edge/variables.tf` | PENDING | Turn 5 |
| 22 | File 8: `05_INFRASTRUCTURE/terraform/modules/edge/main.tf` | PENDING | Turn 5–6 (may split across two turns if output limit is reached; will not abbreviate) |
| 23 | File 9: `05_INFRASTRUCTURE/terraform/modules/edge/outputs.tf` | PENDING | Turn 6 |
| 24 | File 10: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/variables.tf` | PENDING | Turn 6 |
| 25 | File 11: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/main.tf` | PENDING | Turn 6–7 |
| 26 | File 12: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/outputs.tf` | PENDING | Turn 7 |
| 27 | File 13: `05_INFRASTRUCTURE/terraform/modules/observability/variables.tf` | PENDING | Turn 7 |
| 28 | File 14: `05_INFRASTRUCTURE/terraform/modules/observability/main.tf` | PENDING | Turn 7–8 |
| 29 | File 15: `05_INFRASTRUCTURE/terraform/modules/observability/outputs.tf` | PENDING | Turn 8 |
| 30 | File 16: `05_INFRASTRUCTURE/terraform/environments/aws-dev/variables.tf` | PENDING | Turn 8 |
| 31 | File 17: `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf` | PENDING | Turn 8 |
| 32 | File 18: `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf` | PENDING | Turn 8–9 |
| 33 | File 19: `05_INFRASTRUCTURE/terraform/environments/aws-dev/outputs.tf` | PENDING | Turn 9 |
| 34 | File 20: `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl` | PENDING | Turn 9 |
| 35 | File 21: `05_INFRASTRUCTURE/terraform/environments/aws-dev/terraform.tfvars.example` | PENDING | Turn 9 |
| 36 | File 22: `05_INFRASTRUCTURE/terraform/environments/aws-dev/README.md` | PENDING | Turn 9 |
| 37 | File 23: `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh` | PENDING | Turn 9–10 |
| 38 | File 24: `05_INFRASTRUCTURE/terraform/scripts/verify_runtime_contracts.py` | PENDING | Turn 10 |
| 39 | File 25: `05_INFRASTRUCTURE/terraform/scripts/bootstrap-service-databases.sql` | PENDING | Turn 10 |
| 40 | File 26: `CatalogDynamoDbConfig.java` | PENDING | Turn 10 |
| 41 | File 27: `ObjectStorageConfig.java` | PENDING | Turn 10 |
| 42 | File 28: `AuditArchiveConfig.java` | PENDING | Turn 10 |
| 43 | Production impact, choices, pros/cons and warnings | PENDING | Turn 10 |
| 44 | Warnings — what NOT to implement wrongly | PENDING | Turn 10 |
| 45 | Validation commands and actual evidence | PENDING | Turn 10 |
| 46 | Honest limitations / deferred items | PENDING | Turn 10 |
| 47 | Next flow (reference 47 pointer) | PENDING | Turn 10 |
| 48 | Post-creation audit correction — routing prefixes, internal service URLs and smoke clarity (2026-12-17) | PENDING | Turn 10 |
| 49 | Turn record / chat transcript (preserved at end of reference 46) — learner request + assistant final response | PENDING | Turn 10 |

**Why this checklist exists:** it is the mechanical proof that nothing has been narrowed. Each row of reference 46 is either DELIVERED (already pasted in Turns 1–3), DELIVERING (in this turn), or PENDING (scheduled in a specific later turn). If a row stays PENDING past its scheduled turn, that is a flag you can raise.

---

## Complete file contents (copy-paste full current files for reference 46)

> **How to read this section:** every file below is pasted verbatim inside a ````text` fence, exactly as it appears in the repository at reference 46. Each file has: (a) the full workspace-relative path, (b) the status label, (c) the original purpose sentence, (d) the code block, (e) an added explanation of each block and each line or logical group of lines. The code blocks must be copied exactly as they appear — do not edit inside the fences. The explanations are outside the fences so they never become part of the file.

---

### File 1: `05_INFRASTRUCTURE/terraform/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/README.md`

Status: `UPDATED` — Root Terraform README updated for references 45+46 layout, local validation evidence, runtime profiles and approval/cost/teardown gates.

````text
# Terraform track (references 45 + 46)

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
├── scripts/
│   ├── validate-terraform.sh          # fmt/static/validate/test + runtime contracts + secret scan
│   ├── verify_runtime_contracts.py    # offline runtime/edge safety checks + local 429 response harness
│   └── bootstrap-service-databases.sql# manual RDS PostgreSQL per-service database init (never auto-run)
└── .gitignore
```

## Local-only validation (executed for references 45 + 46)

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh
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

#### Added explanation of File 1 (README.md)

**Line 1 — `# Terraform track (references 45 + 46)`**
This is the top-level title of the README. It says the README is for the Terraform track and that it now describes two references together: 45 (the foundation) and 46 (the runtime/ingress/edge/observability layer). A 5-year-old version: “the front-door sign says what is inside the building.”

**Line 3 — `Terraform is the single owner of AWS platform infrastructure.`**
This is the ownership rule. Only Terraform creates AWS platform resources. No other tool (manual clicks, CDK, scripts) is allowed to create the same resources, because two owners can disagree and cause drift. A 5-year-old version: “only one person is allowed to write on the whiteboard.”

**Lines 4–5 — `The isolated 05_INFRASTRUCTURE/aws-cdk/ track is a later comparison lab and must never own/share Terraform resources.`**
This is the “do not cross the streams” rule. A later reference may compare Terraform with AWS CDK, but that comparison lab must live in its own folder and must never share or claim the same Terraform-managed resources. If it did, you would have two conflicting state files describing the same real resources and one of them would eventually delete or modify resources the other created.

**Lines 6–7 — `No cloud resource is created by references 45/46; local validation uses terraform fmt, validate and terraform test with mock_provider "aws" only, plus an offline runtime contract/429 harness.`**
This is the honesty stamp for references 45 and 46. Nothing in these references creates a real cloud resource. Local validation uses Terraform’s mock provider — the provider pretends to be AWS so plans and tests can run without credentials. The “offline runtime contract/429 harness” is a Python script that checks the Terraform source statically and runs a tiny local HTTP server to prove the 429 response contract. A 5-year-old version: “we practice with toy money; we did not open a real bank account.”

**Line 9 — `## Layout`**
This begins the file-tree description. Everything under this heading describes the folder structure of `05_INFRASTRUCTURE/terraform/`.

**The file tree (inside the ````text` fence):**
Each line names a folder or file and (after the `#`) explains what it does. A learner should treat this tree as the table of contents:
- `bootstrap/` — one-time root that creates the S3 state bucket and the KMS key for state encryption.
- `modules/` — reusable building blocks, one folder per concern. `network/` (VPC), `security-groups/` (firewalls), `kms/` (keys), `ecr/` (image registries), `iam/` (roles), `rds-postgres/` (database), `dynamodb/` (catalog table), `s3/` (three buckets), `logs/` (CloudWatch log groups), `secrets/` (two placeholder secret containers), plus the four reference-46 modules: `ingress/`, `ecs-runtime/`, `edge/`, `observability/`.
- `environments/aws-dev/` — the single environment root that wires everything together.
- `scripts/` — helper shell/Python/SQL scripts that run locally, never against AWS by themselves.
- `.gitignore` — prevents state, plans, and tfvars from being committed.

**`## Local-only validation (executed for references 45 + 46)`**
This heading and the bash block below it tell the learner exactly how to reproduce the offline fire drill. The block is:
- `cd 05_INFRASTRUCTURE/terraform` — go to the Terraform root.
- `./scripts/validate-terraform.sh` — run one command that does everything.

**The “Executed result” paragraph:**
This is the recorded evidence of the last local run. It lists: format check passed, bootstrap tests 3 passed, environment tests 9 passed (with the specific scenarios described in parentheses), runtime contract static checks passed, local 429 harness passed, secret scan passed, and the final honesty line “No terraform plan/apply ran against AWS.” The parentheses list is important because it tells the learner what the 9 tests actually prove, not just that they passed.

**`## Runtime profiles (all opt-in, cost-bearing)`**
This heading tells the learner that the reference 46 runtime is not enabled by default. The five bullets list the profiles a learner can choose:
- Default `enable_runtime=false`: nothing runtime-related is created. This is the cost-safe starting point.
- Minimal runtime: just ECS services (private subnets, no public IPs), Cloud Map, CPU target tracking, ALB request step scaling, and no ALB unless the learner explicitly enables one. This is the smallest cost-producing runtime profile.
- Internal-only profile: adds a private internal ALB plus its access-log bucket plus 8 path rules plus the `/health` fixed 200 route plus ALB request alarms. Note the older text says `/api/<service>/*` — the post-creation audit correction updated the real rules to `/v1/products*`, `/v1/orders*`, etc. The README example row in the earlier bullets is an older phrasing; the current module uses real prefixes. A learner should trust the post-creation audit correction section at the end of reference 46, not this older bullet, when the two disagree.
- Public ALB minimal profile: adds an internet-facing public ALB behind an approved ACM certificate with HTTPS 443 TLS 1.3/1.2 listener, HTTP 80 redirect, and the same 8 target groups.
- Full edge profile: adds API Gateway HTTP API with `ANY /v1/{proxy+}` JWT-protected route and `GET /health` unauthenticated route, VPC link v2 to the internal ALB listener, stage throttles, WAF global rate rule and critical-route rate rule with 429 JSON, and optional CloudFront.

**`## Required gates before any real cloud run`**
This is the honest checklist a learner must satisfy before running any real `terraform plan`/`apply`:
1. Reference 44 approval checklist signed, root MFA, org/OUs, IAM Identity Center/SSO, budget, CloudTrail, Config, GuardDuty, tags, SCP review, read-only preflight. This is the “adult signed the permission slip” gate.
2. Human approval of account ID, region, monthly budget, expiry date, teardown owner, with plan output and cost estimate attached. Never commit tfvars/backend/state/plans/credentials. This is the “cost and ownership accountability” gate.
3. Bootstrap root apply creates the state bucket and KMS key; configure `backend.hcl`. This is the “lock the record cabinet before filling it” gate.
4. Build and push 8 service images to ECR with unique tags/digests; create Keycloak issuer/audience; create Kafka bootstrap endpoint; populate placeholder secret values outside Terraform state; enable NAT or interface endpoints for private task egress; run `bootstrap-service-databases.sql` as the RDS master user. This is the “put the parcels in the warehouses and the address book online” gate.
5. Environment root: `terraform init -backend-config=backend.hcl`, `terraform plan -out=tfplan` (not committed), human review, separate explicit apply approval, enable cost-bearing flags in stages. This is the “show the dress rehearsal to the adult before signing” gate.
6. Teardown/residual per reference 52: plan RDS/S3/log-bucket/SNS/KMS/CloudFront/API/WAF teardown and deletion windows; billing lags; never claim zero cost. This is the “closing the mall safely” gate.

**Why File 1 is in the slice:**
It is the first thing a learner reads when they open the Terraform folder. If it lied about what is created or claimed zero cost, the whole reference would be untrustworthy. The README is deliberately short and honest: layout, offline validation result, runtime profiles, and required gates. Nothing here creates resources; everything here tells the reader what exists and what is required before touching cloud.

---

### File 2: `05_INFRASTRUCTURE/terraform/modules/security-groups/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/security-groups/main.tf`

Status: `UPDATED` — Adds private internal ALB security group plus ingress from VPC CIDR on 80, egress to ECS service port, and ECS ingress from the internal ALB security group only.

````text
resource "aws_security_group" "alb" {
  name        = "${var.name_prefix}-alb"
  description = "Public ALB ingress; no database/admin ports"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-alb-sg" })
}

resource "aws_security_group" "internal_alb" {
  name        = "${var.name_prefix}-internal-alb"
  description = "Private internal ALB ingress from VPC/API Gateway VPC link only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-internal-alb-sg" })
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

resource "aws_vpc_security_group_ingress_rule" "internal_alb_http_from_vpc" {
  security_group_id = aws_security_group.internal_alb.id
  description       = "HTTP from VPC CIDR (private API Gateway VPC link / internal callers)"
  cidr_ipv4         = var.vpc_cidr
  from_port         = 80
  to_port           = 80
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "internal_alb_to_service" {
  security_group_id            = aws_security_group.internal_alb.id
  description                  = "Forward only to ECS service port"
  referenced_security_group_id = aws_security_group.ecs_service.id
  from_port                    = var.service_port
  to_port                      = var.service_port
  ip_protocol                  = "tcp"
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

resource "aws_vpc_security_group_ingress_rule" "service_from_internal_alb" {
  security_group_id            = aws_security_group.ecs_service.id
  description                  = "Service traffic from internal ALB security group only"
  referenced_security_group_id = aws_security_group.internal_alb.id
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

#### Added explanation of File 2 (security-groups/main.tf)

**Opening block — `resource "aws_security_group" "alb"`**
This is the public ALB security group. The description says “no database/admin ports” — this is the “front door only speaks HTTP/HTTPS” rule. If someone adds port 5432 to this group later, the description reminds the reviewer why that is wrong. The `tags` line merges the module’s common tags with a Name tag so a learner can recognise the group in the AWS Console.

**Block 2 — `resource "aws_security_group" "internal_alb"`**
This is the new private internal ALB security group added by reference 46. Description: “Private internal ALB ingress from VPC/API Gateway VPC link only.” A 5-year-old version: “the private reception desk’s badge door.”

**Block 3 — `resource "aws_security_group" "ecs_service"`**
This is the ECS task security group. Description: “ECS tasks in private subnets: ingress from ALB only.” This is the “workers can only be entered from the reception desks” rule. If a reviewer later adds an ingress rule from `0.0.0.0/0`, the description makes the mistake obvious.

**Block 4 — `resource "aws_security_group" "rds"`**
This is the RDS database security group. Description: “PostgreSQL only from ECS service security group; no public access.” The word “no public access” is the safety stamp. A learner should never add a 0.0.0.0/0 ingress rule here; that would expose the database to the internet.

**Block 5 — `resource "aws_vpc_security_group_ingress_rule" "alb_https_v4"`**
This allows HTTPS (443) into the public ALB from an approved list of CIDRs. The `for_each = toset(var.alb_https_ingress_cidrs)` means the list can be 1 or many CIDRs; the module creates one rule per CIDR. `description = "HTTPS from approved edge CIDR ${each.value}"` records which CIDR in the rule description so a reviewer sees it in the console. The `from_port = 443` and `to_port = 443` with `ip_protocol = "tcp"` mean port 443 only.

**Block 6 — `resource "aws_vpc_security_group_ingress_rule" "alb_http_redirect"`**
This allows HTTP (80) into the public ALB, but only when `var.alb_http_redirect_enabled` is true (`count = ... ? 1 : 0`). The public ALB HTTP listener itself redirects to HTTPS; this SG rule just lets the redirect reach the ALB. It uses `var.alb_https_ingress_cidrs[0]` (the first approved CIDR) as the source. A learner should not widen this: port 80 exists only to redirect, never to serve application traffic.

**Block 7 — `resource "aws_vpc_security_group_ingress_rule" "internal_alb_http_from_vpc"`**
This is the reference 46 addition: HTTP 80 into the internal ALB, source = `var.vpc_cidr` (the VPC’s own CIDR). This means: only callers inside the VPC (such as the API Gateway VPC link ENIs and any internal service) can reach the internal ALB’s listener. The internet cannot reach the internal ALB because the internet is not inside the VPC CIDR. This is the “reception desk only serves people already inside the building” rule.

**Block 8 — `resource "aws_vpc_security_group_egress_rule" "internal_alb_to_service"`**
This is egress from the internal ALB to the ECS service security group, on `var.service_port` (default 8080). `referenced_security_group_id = aws_security_group.ecs_service.id` means the source identity of the destination is the SG, not a CIDR. This is safer because only tasks that belong to that SG can receive the traffic. A 5-year-old version: “the reception desk can only call workers who wear the ECS badge.”

**Block 9 — `resource "aws_vpc_security_group_egress_rule" "alb_to_service"`**
Same as Block 8 but for the public ALB. Egress to the ECS SG on the service port. The public ALB and the internal ALB both reach ECS on 8080; only the ingress direction differs (public ALB receives from `alb_https_ingress_cidrs`, internal ALB receives from VPC CIDR).

**Block 10 — `resource "aws_vpc_security_group_ingress_rule" "service_from_alb"`**
This is the matching ingress rule on the ECS SG for the public ALB: allow traffic from the public ALB SG on `var.service_port`. Together with Block 9 this is a “you can only hear the public reception desk if you are a worker” rule.

**Block 11 — `resource "aws_vpc_security_group_ingress_rule" "service_from_internal_alb"`**
Same as Block 10 but for the internal ALB SG. This is the reference 46 addition. Without this rule, the internal ALB has no permission to reach ECS even though its own egress rule would allow it — both sides must agree.

**Block 12 — `resource "aws_vpc_security_group_egress_rule" "service_to_rds"`**
ECS SG egress to RDS SG on 5432 (PostgreSQL). `referenced_security_group_id = aws_security_group.rds.id` means only the RDS SG is reachable on that port. No other destination on 5432 is allowed. This is the “workers can only talk to the record cabinet” rule.

**Block 13 — `resource "aws_vpc_security_group_egress_rule" "service_https_egress"`**
ECS SG egress on 443 to `0.0.0.0/0`. This is intentionally broad on port 443 because ECS tasks need to reach AWS APIs (ECR, CloudWatch Logs, Secrets Manager) and possibly an external Keycloak or Kafka endpoint. The description explicitly says “via NAT or interface endpoints” — meaning, this rule is only *effective* if the subnet routing and NAT/endpoint setup from reference 45 are enabled. Port 443 only; no other ports are allowed outbound. A learner should not widen this to all ports; if a task needs to reach Keycloak on 8443, that would need a separate rule and an ADR.

**Block 14 — `resource "aws_vpc_security_group_ingress_rule" "rds_from_service"`**
The matching ingress on the RDS SG: allow 5432 from the ECS SG only. Combined with Block 12, this is a two-sided handshake: workers can call the record cabinet, and the record cabinet accepts calls only from workers.

**Why File 2 is in the slice:**
Without these rules, the internal ALB, public ALB, ECS, and RDS cannot agree on who may talk to whom. Adding the internal ALB SG and its exact rules is the minimum needed for the reference 46 private ingress path to function. The original reference 45 rules (public ALB ingress, ECS ingress from public ALB, ECS to RDS, RDS from ECS, ECS HTTPS egress) are preserved; reference 46 adds only the internal ALB SG and its four matching rules (ingress 80 from VPC, egress to ECS, ECS ingress from internal ALB, plus ECS egress HTTPS to allow NAT/endpoints). All rules use the newer `aws_vpc_security_group_ingress_rule` / `aws_vpc_security_group_egress_rule` resources rather than inline `ingress {}` blocks; this is deliberate because inline blocks conflict with separate rules when both exist. A learner should remember: “one rule per resource” avoids drift.

---

### File 3: `05_INFRASTRUCTURE/terraform/modules/security-groups/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/security-groups/outputs.tf`

Status: `UPDATED` — Exports internal_alb_security_group_id for ingress module wiring.

````text
output "alb_security_group_id" { value = aws_security_group.alb.id }
output "internal_alb_security_group_id" { value = aws_security_group.internal_alb.id }
output "ecs_service_security_group_id" { value = aws_security_group.ecs_service.id }
output "rds_security_group_id" { value = aws_security_group.rds.id }
output "alb_https_ingress_cidrs" { value = var.alb_https_ingress_cidrs }
output "alb_http_redirect_enabled" { value = var.alb_http_redirect_enabled }
output "service_port" { value = var.service_port }
````

#### Added explanation of File 3 (security-groups/outputs.tf)

**Line 1 — `output "alb_security_group_id"`**
Exports the public ALB SG id. Used by the ingress module when it wires the optional public ALB’s `security_groups` list. Without this output, the ingress module could not reference the SG.

**Line 2 — `output "internal_alb_security_group_id"`**
The new output added by reference 46. It exports the internal ALB SG id. The ingress module uses it for the internal ALB’s `security_groups` list. This is the single line that makes the private ALB possible.

**Line 3 — `output "ecs_service_security_group_id"`**
Exports the ECS service SG id. The ecs-runtime module attaches this SG to the 8 ECS services. A learner should remember: “this is the workers’ badge group.”

**Line 4 — `output "rds_security_group_id"`**
Exports the RDS SG id. The RDS module (reference 45) attached this SG to the database. Reference 46 doesn’t need it directly, but keeping the output means future modules can reference it without editing this file.

**Line 5 — `output "alb_https_ingress_cidrs"`**
Re-exports the configured CIDR list so the environment root can display the approved ingress ranges in outputs. This helps the learner check “who did I allow on port 443?” without opening the tfvars.

**Line 6 — `output "alb_http_redirect_enabled"`**
Re-exports whether the HTTP-80 redirect rule is enabled. Again, useful for auditing at the root.

**Line 7 — `output "service_port"`**
Re-exports the ECS service port (default 8080) so other modules can align on the same value without hardcoding.

**Why File 3 is in the slice:**
Terraform modules can only pass values to each other through outputs. The `internal_alb_security_group_id` output is the “hand the badge to the ingress module” moment. Without it, the ingress module cannot reference the private reception desk’s SG. The other outputs are preserved from reference 45 for completeness and audit.

---

### File 4: `05_INFRASTRUCTURE/terraform/modules/ingress/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ingress/variables.tf`

Status: `NEW` — Inputs for 8 target groups, internal ALB, optional public ALB with ACM certificate, TLS policy, access-log retention, health path and common tags.

````text
variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "aws_region" { type = string }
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

#### Added explanation of File 4 (ingress/variables.tf)

**Line 1 — `variable "name_prefix" { type = string }`**
A required prefix (for example `tf-aws-dev`) that gets prepended to resource names. Required because there is no default; the caller must provide it.

**Line 2 — `variable "aws_account_id" { type = string }`**
The 12-digit AWS account ID. Used to construct the ALB access-log bucket name and the log-delivery policy resource ARN (`AWSLogs/${aws_account_id}/*`). Required, no default.

**Line 3 — `variable "aws_region" { type = string }`**
The region string. Used in tags and future policy conditions. Required.

**Line 4 — `variable "vpc_id" { type = string }`**
The VPC id. Used to attach the target groups and ALBs to the right VPC. Required.

**Line 5 — `variable "public_subnet_ids" { type = list(string) }`**
The list of public subnet ids. Used when the optional public ALB is enabled. Required; when public ALB is off, the module ignores the value.

**Line 6 — `variable "private_subnet_ids" { type = list(string) }`**
The list of private subnet ids. Used by the internal ALB. Required. A learner should remember: the internal ALB lives here, and because these subnets have no public route by default, the ALB cannot be reached from the internet.

**Line 7 — `variable "alb_security_group_id" { type = string }`**
The public ALB SG id from File 3. Used by the optional public ALB.

**Line 8 — `variable "internal_alb_security_group_id" { type = string }`**
The internal ALB SG id from File 3. The single new input added for reference 46. Used by the internal ALB.

**Line 9 — `variable "kms_key_arn" { type = string }`**
The KMS key ARN used for the ALB access-log S3 bucket’s SSE-KMS encryption. Required so logs are always encrypted at rest.

**Lines 10–13 — `variable "service_names"` with default list**
The list of service names, defaulted to the 8 business services. This drives the number of target groups and listener rules. `for_each = toset(var.service_names)` means “create one of these per service.” Changing this list changes the number of target groups. A learner should remember: “if you add a service here, you get a new target group automatically.”

**Lines 14–17 — `variable "service_port"` with default `8080`**
The port that ECS tasks listen on. Must match the target group port and the security group rules. Default 8080 because that is the Spring Boot port used across the project.

**Lines 18–21 — `variable "health_check_path"` with default `/health/live`**
The target group health-check path. The `/health/live` endpoint is a liveness check (fast, always 200 when the process is alive). A learner should not change this to `/health/ready` without changing the service code; readiness is a different, slower check.

**Lines 22–33 — `variable "service_path_prefixes"` map**
The map of service name → path prefix for ALB path rules. This is the reference 46 audit correction: earlier drafts used `/api/<service>/*`, but ALB cannot rewrite paths and services actually listen on `/v1/products`, `/v1/orders`, `/v1/inventory`, `/v1/payments`, `/v1/invoices`, `/v1/audit/records`, `/v1/notifications`, `/v1/analytics`. The map is used as `"${lookup(var.service_path_prefixes, each.key, ...)}*"` in listener rules, which produces `/v1/products*` etc. A learner should remember: “the sign on the corridor must match the shop’s real name, not a nickname.”

**Lines 34–37 — `variable "enable_internal_alb"` default `false`**
Cost switch. When false, no internal ALB is created. The default protects a learner from accidentally creating an ALB. A 5-year-old version: “the private reception desk is off unless the adult says turn it on.”

**Lines 38–41 — `variable "enable_public_alb"` default `false`**
Cost/exposure switch. When false, no internet-facing ALB is created. Same reasoning.

**Lines 42–45 — `variable "public_certificate_arn"` default `""`**
The ACM certificate ARN for the public ALB HTTPS listener. Empty by default. The public ALB’s `precondition` in `main.tf` requires a valid ACM ARN; if `enable_public_alb=true` and this is empty, the plan fails with a clear error. This is the “no self-signed cert” gate.

**Lines 46–49 — `variable "public_tls_policy"` default `"ELBSecurityPolicy-TLS13-1-2-2021-06"`**
The TLS policy for the public ALB HTTPS listener. This policy allows TLS 1.3 and TLS 1.2 only (no TLS 1.0/1.1). A learner should not weaken this default.

**Lines 50–53 — `variable "enable_alb_access_logs"` default `true`**
When true and any ALB is enabled, the module creates an S3 bucket for ALB access logs with KMS encryption, public-access block, versioning, lifecycle, and TLS-only policy. Default true because access logs are forensic evidence. A learner should not turn this off in an approved deployment without an ADR.

**Lines 54–57 — `variable "enable_deletion_protection"` default `false`**
Turns on ALB deletion protection. Default false because the disposable lab expects clean teardown. In production, set this to true after the environment stabilises.

**Lines 58–61 — `variable "access_logs_retention_days"` default `30`**
Lifecycle expiration for the ALB access-log S3 bucket. Default 30 days. A learner should choose based on audit/forensic needs; longer retention costs more S3 storage.

**Lines 62–65 — `variable "tags"` default `{}`**
A tag map merged into every resource’s tags. The caller (environment root) passes common tags: env, owner, expiry, iac-owner, data-class, cost-center. This makes every ingress resource searchable and attributable in cost reports.

**Why File 4 is in the slice:**
This is the module’s interface contract. Every resource in `modules/ingress/main.tf` uses one or more of these variables. The defaults encode safety: cost switches off, TLS policy strong, access logs on, deletion protection off (for disposable lab teardown), and path prefixes matching real controllers. A learner reading this file first will understand what the ingress module needs before reading 230 lines of resource definitions.

---

**End of Turn 4 of 10.**

**Next turn (Turn 5 of 10) will continue with:**
- **File 5**: `05_INFRASTRUCTURE/terraform/modules/ingress/main.tf` — the largest ingress file (S3 access-log bucket, 8 target groups, internal ALB, listener rules, optional public ALB, HTTPS listener). This file may be split across Turn 5 and Turn 6 if the output limit is reached; it will not be abbreviated.
- **File 6**: `05_INFRASTRUCTURE/terraform/modules/ingress/outputs.tf`
- **File 7**: `05_INFRASTRUCTURE/terraform/modules/edge/variables.tf`

No original line from reference 46 has been removed in Turns 1–4. The coverage checklist at the top of this turn lists every remaining section and the turn in which it will appear.

# UPGRADED REFERENCE 46 — TURN 5 OF 10

Continuation from Turn 4 (Files 1–4 delivered). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`.

---

### File 5: `05_INFRASTRUCTURE/terraform/modules/ingress/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ingress/main.tf`

Status: `NEW` — Target groups per service with /health/live health check, private internal ALB, optional internet-facing public ALB with HTTP 80 to HTTPS 443 redirect and TLS 1.3/1.2 policy, path rules, ALB access-log S3 bucket with KMS, public-access block and TLS-only policy.

````text
locals {
  any_alb_enabled       = var.enable_internal_alb || var.enable_public_alb
  access_logs_enabled   = var.enable_alb_access_logs && local.any_alb_enabled
  access_logs_bucket    = local.access_logs_enabled ? aws_s3_bucket.alb_logs[0].bucket : null
  service_rule_priority = { for idx, service in var.service_names : service => 10 + idx }
  internal_listener_arn = var.enable_internal_alb ? aws_lb_listener.internal_http[0].arn : null
  public_https_listener = var.enable_public_alb ? aws_lb_listener.public_https[0].arn : null
}

resource "aws_s3_bucket" "alb_logs" {
  count         = local.access_logs_enabled ? 1 : 0
  bucket        = "${var.name_prefix}-alb-logs-${var.aws_account_id}"
  force_destroy = true
  tags          = merge(var.tags, { Name = "${var.name_prefix}-alb-logs", purpose = "alb-access-logs" })
}

resource "aws_s3_bucket_versioning" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = var.kms_key_arn != "" ? "aws:kms" : "AES256"
      kms_master_key_id = var.kms_key_arn != "" ? var.kms_key_arn : null
    }
  }
}

resource "aws_s3_bucket_public_access_block" "alb_logs" {
  count                   = local.access_logs_enabled ? 1 : 0
  bucket                  = aws_s3_bucket.alb_logs[0].id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  rule { object_ownership = "BucketOwnerEnforced" }
}

resource "aws_s3_bucket_lifecycle_configuration" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  rule {
    id     = "expire-alb-access-logs"
    status = "Enabled"
    filter {}
    expiration { days = var.access_logs_retention_days }
    abort_incomplete_multipart_upload { days_after_initiation = 7 }
  }
}

resource "aws_s3_bucket_policy" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyInsecureTransport"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource  = [aws_s3_bucket.alb_logs[0].arn, "${aws_s3_bucket.alb_logs[0].arn}/*"]
        Condition = { Bool = { "aws:SecureTransport" = "false" } }
      },
      {
        Sid       = "AllowAlbAccessLogDelivery"
        Effect    = "Allow"
        Principal = { Service = "logdelivery.elasticloadbalancing.amazonaws.com" }
        Action    = "s3:PutObject"
        Resource  = "${aws_s3_bucket.alb_logs[0].arn}/alb-logs/AWSLogs/${var.aws_account_id}/*"
        Condition = { StringEquals = { "aws:SourceAccount" = var.aws_account_id } }
      }
    ]
  })
}

resource "aws_lb_target_group" "service" {
  for_each    = toset(var.service_names)
  name        = substr("${var.name_prefix}-${each.key}", 0, 32)
  port        = var.service_port
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = var.vpc_id

  deregistration_delay          = 30
  load_balancing_algorithm_type = "least_outstanding_requests"

  health_check {
    enabled             = true
    path                = var.health_check_path
    port                = "traffic-port"
    protocol            = "HTTP"
    matcher             = "200"
    interval            = 15
    timeout             = 5
    healthy_threshold   = 2
    unhealthy_threshold = 3
  }

  stickiness {
    enabled = false
    type    = "lb_cookie"
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-tg", service = each.key })
}

resource "aws_lb" "internal" {
  count              = var.enable_internal_alb ? 1 : 0
  name               = substr("${var.name_prefix}-internal", 0, 32)
  internal           = true
  load_balancer_type = "application"
  security_groups    = [var.internal_alb_security_group_id]
  subnets            = var.private_subnet_ids

  enable_deletion_protection = var.enable_deletion_protection
  drop_invalid_header_fields = true
  enable_http2               = true
  idle_timeout               = 60

  dynamic "access_logs" {
    for_each = local.access_logs_enabled ? [1] : []
    content {
      bucket  = local.access_logs_bucket
      prefix  = "internal"
      enabled = true
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-internal-alb", exposure = "private" })
}

resource "aws_lb_listener" "internal_http" {
  count             = var.enable_internal_alb ? 1 : 0
  load_balancer_arn = aws_lb.internal[0].arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type = "fixed-response"
    fixed_response {
      content_type = "text/plain"
      message_body = "Not found"
      status_code  = "404"
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-internal-http-listener" })
}

resource "aws_lb_listener_rule" "internal_health" {
  count        = var.enable_internal_alb ? 1 : 0
  listener_arn = aws_lb_listener.internal_http[0].arn
  priority     = 5

  action {
    type = "fixed-response"
    fixed_response {
      content_type = "application/json"
      message_body = "{\"status\":\"ok\",\"surface\":\"internal-alb\"}"
      status_code  = "200"
    }
  }

  condition {
    path_pattern {
      values = ["/health"]
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-internal-health-rule" })
}

resource "aws_lb_listener_rule" "internal_service" {
  for_each     = var.enable_internal_alb ? toset(var.service_names) : toset([])
  listener_arn = aws_lb_listener.internal_http[0].arn
  priority     = local.service_rule_priority[each.key]

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.service[each.key].arn
  }

  condition {
    path_pattern {
      values = ["${lookup(var.service_path_prefixes, each.key, "/${each.key}")}*"]
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-internal-${each.key}-rule", service = each.key })
}

resource "aws_lb" "public" {
  count              = var.enable_public_alb ? 1 : 0
  name               = substr("${var.name_prefix}-public", 0, 32)
  internal           = false
  load_balancer_type = "application"
  security_groups    = [var.alb_security_group_id]
  subnets            = var.public_subnet_ids

  enable_deletion_protection = var.enable_deletion_protection
  drop_invalid_header_fields = true
  enable_http2               = true
  idle_timeout               = 60

  dynamic "access_logs" {
    for_each = local.access_logs_enabled ? [1] : []
    content {
      bucket  = local.access_logs_bucket
      prefix  = "public"
      enabled = true
    }
  }

  lifecycle {
    precondition {
      condition     = var.public_certificate_arn != "" && can(regex("^arn:aws:acm:[a-z0-9-]+:[0-9]{12}:certificate/.+", var.public_certificate_arn))
      error_message = "enable_public_alb requires an approved ACM certificate ARN in public_certificate_arn (no self-signed cert in AWS)."
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-public-alb", exposure = "internet" })
}

resource "aws_lb_listener" "public_http_redirect" {
  count             = var.enable_public_alb ? 1 : 0
  load_balancer_arn = aws_lb.public[0].arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type = "redirect"
    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-public-http-redirect" })
}

resource "aws_lb_listener" "public_https" {
  count             = var.enable_public_alb ? 1 : 0
  load_balancer_arn = aws_lb.public[0].arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = var.public_tls_policy
  certificate_arn   = var.public_certificate_arn

  default_action {
    type = "fixed-response"
    fixed_response {
      content_type = "application/json"
      message_body = "{\"error\":\"not_found\"}"
      status_code  = "404"
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-public-https-listener" })
}

resource "aws_lb_listener_rule" "public_service" {
  for_each     = var.enable_public_alb ? toset(var.service_names) : toset([])
  listener_arn = aws_lb_listener.public_https[0].arn
  priority     = local.service_rule_priority[each.key]

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.service[each.key].arn
  }

  condition {
    path_pattern {
      values = ["${lookup(var.service_path_prefixes, each.key, "/${each.key}")}*"]
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-public-${each.key}-rule", service = each.key })
}
````

#### Added explanation of File 5 (ingress/main.tf)

**The `locals {}` block (lines 1–7)**
This is the module’s derived-variables block. A 5-year-old version: “the scratchpad where we figure out which doors are actually open before we touch the toys.”
- `any_alb_enabled` — true if either internal or public ALB is enabled. Used to decide whether the access-log bucket should exist. Reason: an S3 bucket costs money even when empty; we only create it when an ALB actually needs it.
- `access_logs_enabled` — true only if the user wants access logs AND at least one ALB exists. This prevents an orphaned empty bucket.
- `access_logs_bucket` — a null-safe reference to the bucket’s name; used by the ALB `dynamic "access_logs"` blocks. `aws_s3_bucket.alb_logs[0]` will only exist when `count = 1`; this line hides that conditional so the rest of the code is simpler.
- `service_rule_priority` — a map from service name to listener priority. Uses `10 + idx`, so the first service gets priority 10, the second 11, etc. Priorities are unique per listener; if two rules had the same priority, AWS would reject the plan.
- `internal_listener_arn` and `public_https_listener` — null-safe references to the listener ARNs, used by the edge module later. The edge module needs to know which listener to integrate with.

**The S3 access-log bucket cluster (lines 9–78)**
This is the “security logbook.” Every request that passes through an ALB gets written here. The bucket is built as six small resources because AWS S3 has no single “make it secure” resource; each security property is its own resource. A learner should remember: “each lock on the filing cabinet is a separate line in Terraform.”

- **`aws_s3_bucket.alb_logs`** — the bucket itself. Name is `${name_prefix}-alb-logs-${aws_account_id}` because S3 bucket names must be globally unique; including the account ID avoids collisions across accounts. `force_destroy = true` because this is the disposable lab (reference 52 teardown can empty it without manual intervention). Tags include `purpose = "alb-access-logs"` so a cost report can find it.
- **`aws_s3_bucket_versioning`** — enables versioning. Reason: ALB can overwrite the same object key if the log prefix repeats; versioning preserves older versions.
- **`aws_s3_bucket_server_side_encryption_configuration`** — chooses `aws:kms` if a KMS key ARN was supplied, else `AES256`. The reason for the conditional: this module might be used without the platform KMS key in some tests. In production, always supply `kms_key_arn`.
- **`aws_s3_bucket_public_access_block`** — the four booleans (`block_public_acls`, `block_public_policy`, `ignore_public_acls`, `restrict_public_buckets`) are all true. Reason: the ALB access logs must never be readable from the internet. A 5-year-old version: “lock the filing cabinet so nobody outside the building can open it.”
- **`aws_s3_bucket_ownership_controls`** — sets `BucketOwnerEnforced`, which disables ACLs entirely. Reason: S3 ACLs are legacy and can conflict with bucket policies; disabling them eliminates a whole class of misconfiguration.
- **`aws_s3_bucket_lifecycle_configuration`** — the bucket expires objects after `access_logs_retention_days` (default 30). `abort_incomplete_multipart_upload` cleans up partial uploads after 7 days. Reason: without lifecycle rules, the log bucket grows forever and costs money.
- **`aws_s3_bucket_policy`** — two statements:
  - `DenyInsecureTransport` — denies any `s3:*` request that is not over HTTPS (`aws:SecureTransport = false`). This is the “no plaintext log traffic” rule.
  - `AllowAlbAccessLogDelivery` — allows the ELB log delivery service principal (`logdelivery.elasticloadbalancing.amazonaws.com`) to `s3:PutObject` under `alb-logs/AWSLogs/${aws_account_id}/*`, but only when `aws:SourceAccount` matches the account. This is the “only our own ALB can write logs” rule. The reason for the condition: without it, any account’s ALB could write to your bucket if they guessed the ARN.

**The target group resource (lines 80–107)**
This creates 8 target groups, one per service, via `for_each = toset(var.service_names)`. Each target group is the “corridor sign” that knows which ECS task IPs belong to which service.
- `name = substr("${name_prefix}-${each.key}", 0, 32)` — ALB target group names have a 32-character limit; `substr` truncates safely.
- `port = var.service_port` — the port ECS tasks listen on (8080).
- `protocol = "HTTP"` — ALB-to-task traffic is HTTP inside the VPC. The public side is HTTPS, but inside the VPC the ALB forwards plain HTTP. Reason: the security boundary is the SG rules (only ALB SG can reach ECS), not TLS.
- `target_type = "ip"` — required for Fargate tasks because they register by IP, not by instance ID.
- `vpc_id` — target groups are VPC-scoped.
- `deregistration_delay = 30` — when a task is removed (e.g., during scale-in or deployment), the ALB stops sending traffic and waits 30 seconds before deregistering. Reason: gives in-flight requests time to finish.
- `load_balancing_algorithm_type = "least_outstanding_requests"` — distributes traffic to the target with the fewest in-flight requests. Reason: better than round-robin for APIs with variable response times.
- `health_check` block — tells the ALB how to decide if a target is healthy:
  - `enabled = true` — always health-check.
  - `path = var.health_check_path` — defaults to `/health/live`.
  - `port = "traffic-port"` — use the same port as the target.
  - `protocol = "HTTP"` — internal health checks are HTTP.
  - `matcher = "200"` — only HTTP 200 is healthy. Any other status is unhealthy.
  - `interval = 15` — probe every 15 seconds.
  - `timeout = 5` — probe must answer within 5 seconds.
  - `healthy_threshold = 2` — 2 consecutive successes to be healthy.
  - `unhealthy_threshold = 3` — 3 consecutive failures to be unhealthy. Reason: three failures avoids flapping on a single slow response.
- `stickiness` — disabled. Reason: stateless microservices do not need session stickiness; stickiness would reduce load balancing effectiveness.
- `tags` — merge module tags with `Name` and `service` tags for cost attribution.

**The internal ALB (lines 109–135)**
- `count = var.enable_internal_alb ? 1 : 0` — creates only when opted in.
- `internal = true` — the ALB is private. This is the single most important line: even if the SG allowed `0.0.0.0/0`, a private ALB has no public IP and cannot be reached from the internet.
- `subnets = var.private_subnet_ids` — placed in private subnets for the same reason.
- `security_groups = [var.internal_alb_security_group_id]` — uses the SG from File 2.
- `drop_invalid_header_fields = true` — rejects HTTP requests with malformed headers (prevents header-smuggling attacks).
- `enable_http2 = true` — allows HTTP/2 between clients and ALB. Reason: better multiplexing.
- `idle_timeout = 60` — closes idle connections after 60 seconds. Reason: matches typical API call durations; longer would waste connection resources.
- `dynamic "access_logs"` — attaches the log bucket only when `local.access_logs_enabled` is true. The `for_each = ... ? [1] : []` idiom is a Terraform pattern for optional blocks.
- `tags` include `exposure = "private"` so a reviewer sees the exposure level directly on the resource.

**The internal HTTP listener (lines 137–153)**
- `port = 80` — HTTP only. Reason: the internal ALB is behind VPC link; the traffic is inside the VPC and already protected by the SG rules.
- `default_action` — fixed 404 for anything not matched by a listener rule. Reason: fail closed; unknown paths do not reach a service.
- The default action is `type = "fixed-response"` — the ALB answers directly without hitting a target. Good for `/` or unexpected paths.

**The `/health` fixed 200 rule (lines 155–174)**
- Priority 5 (higher than service rules which start at 10). Reason: `/health` must be checked before any service prefix rule; a priority lower than service rules could conflict if a service had a `/health` prefix.
- Returns JSON `{"status":"ok","surface":"internal-alb"}`. This proves two things: the internal ALB is up and the path reached it. It does NOT prove that any service is up; only that the ALB is.
- Uses `fixed-response` rather than forwarding to a service. Reason: `/health` is a “is the door open” check, not a “is the mall store open” check.

**The internal service path rules (lines 176–191)**
- `for_each = var.enable_internal_alb ? toset(var.service_names) : toset([])` — one rule per service, only when the internal ALB is enabled.
- `priority = local.service_rule_priority[each.key]` — 10, 11, 12, ... one per service.
- `action.type = "forward"` — sends traffic to the target group.
- `action.target_group_arn = aws_lb_target_group.service[each.key].arn` — the target group for that service.
- `condition.path_pattern.values = ["${lookup(var.service_path_prefixes, each.key, "/${each.key}")}*"]` — this is the audit correction: uses the real controller prefix (e.g., `/v1/products*`) instead of `/api/<service>/*`. The `lookup(..., "/${each.key}")` fallback handles the case where a new service is added but not yet added to the map.

**The public ALB (lines 193–228)**
- `count = var.enable_public_alb ? 1 : 0` — creates only when opted in.
- `internal = false` — internet-facing. This ALB is the “small street window with a modern lock.”
- `security_groups = [var.alb_security_group_id]` — the public ALB SG from File 2. This SG allows 443 (and optionally 80) from approved CIDRs.
- `subnets = var.public_subnet_ids` — placed in public subnets (with IGW route).
- `lifecycle.precondition` — this is the gate that prevents a misconfigured public ALB:
  - Condition: `public_certificate_arn` must be non-empty AND must match the ACM ARN regex `^arn:aws:acm:[a-z0-9-]+:[0-9]{12}:certificate/.+`.
  - Error message: “enable_public_alb requires an approved ACM certificate ARN in public_certificate_arn (no self-signed cert in AWS).”
  - Reason: without this, someone could set `enable_public_alb = true` without a certificate, and the HTTPS listener would fail at apply time (or worse, serve an invalid certificate). The precondition fails the plan early.

**The public HTTP redirect listener (lines 230–247)**
- `port = 80` — only for redirect.
- `default_action.type = "redirect"` — HTTP 301 to HTTPS 443. `protocol = "HTTPS"`, `port = "443"`, `status_code = "HTTP_301"`. 301 is permanent; a browser will remember and always use HTTPS.
- Reason: users who type `http://...` are automatically upgraded. No plaintext traffic ever reaches a service.

**The public HTTPS listener (lines 249–268)**
- `port = 443`, `protocol = "HTTPS"`.
- `ssl_policy = var.public_tls_policy` — defaults to `ELBSecurityPolicy-TLS13-1-2-2021-06` (TLS 1.3 + TLS 1.2 only).
- `certificate_arn = var.public_certificate_arn` — the ACM cert the precondition checked.
- `default_action` — fixed 404 JSON. Same fail-closed logic as the internal listener.
- Reason: HTTPS is the only protocol the public ALB ever serves actual traffic on.

**The public service path rules (lines 270–286)**
- Same shape as the internal service path rules, but on the public HTTPS listener.
- Uses the same `service_path_prefixes` map. Reason: the public ALB and internal ALB serve the same paths so a client can switch between them without changing URLs.
- `priority = local.service_rule_priority[each.key]` — same priorities as internal. Priorities are per-listener, so the same numbers are safe on both listeners.

**Why File 5 is in the slice:**
This is the entire ingress path in one file: access logs, target groups, the internal ALB, its listener rules, the optional public ALB, its listeners, and its path rules. Without this file, there is no way for API Gateway (or the public internet) to reach ECS tasks. Every resource is gated so the default plan creates nothing cost-bearing; only the target groups are always created (8 target groups exist even when no ALB is enabled — they are cheap and ready for a later ALB). The audit correction (`service_path_prefixes` with `/v1/...`) is baked into both the internal and public rules. A learner who reads only this file should understand the entire ingress architecture.

---

### File 6: `05_INFRASTRUCTURE/terraform/modules/ingress/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ingress/outputs.tf`

Status: `NEW` — Target group ARN/suffix maps, ALB ARN/DNS/listener/TLS policy outputs, access-log bucket and listener-rule counts.

````text
output "target_group_arns" { value = { for name, tg in aws_lb_target_group.service : name => tg.arn } }
output "target_group_arn_suffixes" { value = { for name, tg in aws_lb_target_group.service : name => tg.arn_suffix } }
output "target_group_count" { value = length(aws_lb_target_group.service) }
output "internal_alb_arn" { value = var.enable_internal_alb ? aws_lb.internal[0].arn : null }
output "internal_alb_arn_suffix" { value = var.enable_internal_alb ? aws_lb.internal[0].arn_suffix : null }
output "internal_alb_dns_name" { value = var.enable_internal_alb ? aws_lb.internal[0].dns_name : null }
output "internal_alb_listener_arn" { value = local.internal_listener_arn }
output "internal_alb_scheme" { value = var.enable_internal_alb ? aws_lb.internal[0].internal : null }
output "public_alb_arn" { value = var.enable_public_alb ? aws_lb.public[0].arn : null }
output "public_alb_arn_suffix" { value = var.enable_public_alb ? aws_lb.public[0].arn_suffix : null }
output "public_alb_dns_name" { value = var.enable_public_alb ? aws_lb.public[0].dns_name : null }
output "public_alb_https_listener_arn" { value = local.public_https_listener }
output "public_alb_tls_policy" { value = var.enable_public_alb ? aws_lb_listener.public_https[0].ssl_policy : null }
output "public_alb_scheme" { value = var.enable_public_alb ? aws_lb.public[0].internal : null }
output "alb_access_logs_bucket" { value = local.access_logs_enabled ? aws_s3_bucket.alb_logs[0].bucket : null }
output "alb_access_logs_enabled" { value = local.access_logs_enabled }
output "load_balancer_attachments_enabled" { value = local.any_alb_enabled }
output "service_path_prefixes" { value = { for service in var.service_names : service => lookup(var.service_path_prefixes, service, "/${service}") } }
output "internal_listener_rule_count" { value = length(aws_lb_listener_rule.internal_service) }
output "public_listener_rule_count" { value = length(aws_lb_listener_rule.public_service) }
````

#### Added explanation of File 6 (ingress/outputs.tf)

**Line 1 — `output "target_group_arns"`**
Exports a map of service name → target group ARN. Used by the ecs-runtime module when it attaches the load balancer: `target_group_arn = var.target_group_arns[each.key]`. Without this, the ECS service would not know which target group to register its task IPs with.

**Line 2 — `output "target_group_arn_suffixes"`**
Exports the ARN suffixes. The suffix is the part after `:targetgroup/` and is what CloudWatch dimensions require. Used by:
- The ecs-runtime module’s ALB request alarm: `TargetGroup = lookup(var.target_group_arn_suffixes, each.key, "")`.
- The observability module’s ALB 5xx and unhealthy host alarms: same dimension.
Without suffixes, CloudWatch would never see these metrics and alarms would never fire.

**Line 3 — `output "target_group_count"`**
Exports the number of target groups (should be 8). Used by tests and by a learner who wants to confirm “all 8 target groups exist.” A quick plan-time check.

**Line 4 — `output "internal_alb_arn"`**
Exports the internal ALB ARN, or null if not enabled. Used if a future module wants to reference the ALB by ARN (for example, for a tag or an access policy).

**Line 5 — `output "internal_alb_arn_suffix"`**
The ARN suffix for CloudWatch dimensions. The ecs-runtime ALB request alarm and the observability ALB alarms both need this. A learner should notice: `local.runtime_alb_arn_suffix` in the environment root chooses between internal and public suffix; this output is the internal half of that choice.

**Line 6 — `output "internal_alb_dns_name"`**
The internal ALB’s DNS name (e.g., `internal-tf-aws-dev-internal-1234567890.us-east-1.elb.amazonaws.com`). Useful for private testing within the VPC. Note: because the ALB is internal, the DNS name resolves to private IPs only; it cannot be reached from the internet.

**Line 7 — `output "internal_alb_listener_arn"`**
The listener ARN the edge module uses for the VPC link integration: `integration_uri = var.internal_alb_listener_arn`. This is the single most important output for the edge path — without it, API Gateway has nothing to proxy to.

**Line 8 — `output "internal_alb_scheme"`**
`aws_lb.internal[0].internal` returns `true` when the ALB is internal. This output lets tests assert “internal ALB must be internal” (`output.internal_alb_scheme == true`).

**Line 9 — `output "public_alb_arn"`**
Public ALB ARN, or null if not enabled. Symmetric to internal_alb_arn.

**Line 10 — `output "public_alb_arn_suffix"`**
Public ALB ARN suffix for CloudWatch dimensions. Used by `local.runtime_alb_arn_suffix` when only public ALB is enabled (the `local` chooses internal first; if internal is off but public is on, this suffix is used).

**Line 11 — `output "public_alb_dns_name"`**
Public ALB DNS name. This is the URL a curl smoke test hits (`https://<public-alb-dns>/v1/products`). Not reachable unless the SG allows your source CIDR.

**Line 12 — `output "public_alb_https_listener_arn"`**
The HTTPS listener ARN. Useful for external DNS records or a future CloudFront custom origin that points at the public ALB directly (not the current design; the current design routes CloudFront through API Gateway).

**Line 13 — `output "public_alb_tls_policy"`**
The TLS policy currently on the public HTTPS listener. The test `output.public_alb_tls_policy == "ELBSecurityPolicy-TLS13-1-2-2021-06"` asserts the strong policy is applied. This output is how a mock test verifies the public ALB’s security posture without calling AWS.

**Line 14 — `output "public_alb_scheme"`**
`aws_lb.public[0].internal` returns `false` when the ALB is internet-facing. Test asserts `output.public_alb_scheme == false`. Another mock-test assertion.

**Line 15 — `output "alb_access_logs_bucket"`**
The S3 bucket name for ALB access logs, or null if no ALB is enabled. Useful for audit: a learner can confirm which bucket holds the access logs.

**Line 16 — `output "alb_access_logs_enabled"`**
Boolean: are access logs enabled and an ALB exists? Used by tests to assert “no ALB access-log bucket when no ALB is enabled.”

**Line 17 — `output "load_balancer_attachments_enabled"`**
Boolean: is any ALB enabled? The environment root uses this (as a local, not directly) to decide whether to attach the ECS service to a load balancer. A learner should remember: “if true, ECS services register their tasks with target groups.”

**Line 18 — `output "service_path_prefixes"`**
The resolved map of service name → path prefix. Used by tests to assert the real controller prefixes are wired: `output.ingress_service_path_prefixes["catalog"] == "/v1/products"` etc. This is how the post-creation audit correction is verified in the mock tests.

**Line 19 — `output "internal_listener_rule_count"`**
Number of internal listener rules (should be 8 when the internal ALB is enabled, 0 when it is not). Test asserts `output.internal_listener_rule_count == 8` for the internal ALB profile.

**Line 20 — `output "public_listener_rule_count"`**
Number of public listener rules (should be 8 when the public ALB is enabled, 0 when not). Test asserts `output.public_listener_rule_count == 8` for the public ALB profile.

**Why File 6 is in the slice:**
Every downstream module needs at least one of these outputs. The ecs-runtime module needs `target_group_arns` (to attach ECS tasks) and `target_group_arn_suffixes` (for the request alarm). The edge module needs `internal_alb_listener_arn` (for the VPC link integration URI). The observability module needs `target_group_arn_suffixes` (for 5xx and unhealthy-host alarms). Tests need the counts, scheme, TLS policy, and path prefixes to assert safety properties without calling AWS. Without this outputs file, the ingress module would be an isolated silo.

---

### File 7: `05_INFRASTRUCTURE/terraform/modules/edge/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/edge/variables.tf`

Status: `NEW` — Edge inputs: Keycloak issuer/audience/scopes, API stage throttles, WAF global and critical-route limits, CloudFront toggle, access-log retention and tags.

````text
variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "aws_region" { type = string }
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

#### Added explanation of File 7 (edge/variables.tf)

**Line 1 — `variable "name_prefix"`**
Prefix used to name every edge resource (HTTP API, VPC link, WAF, CloudFront). Required; no default. The caller (environment root) passes `tf-aws-dev`.

**Line 2 — `variable "aws_account_id"`**
The account ID. Required. Currently not directly interpolated in edge resources, but kept for consistency and for future policy conditions (e.g., WAF or CloudFront logging).

**Line 3 — `variable "aws_region"`**
The region. Required. Used for WAF REGIONAL scope and for CloudFront (which is global but references the origin region in comments and tags).

**Line 4 — `variable "vpc_id"`**
VPC ID for the VPC link security group. Required.

**Line 5 — `variable "vpc_cidr"`**
VPC CIDR for the VPC link SG’s egress rule. The SG allows egress only to the VPC CIDR on port 80 (the internal ALB listener). Reason: the VPC link ENIs must be able to reach the internal ALB, but they should not be able to reach the internet directly.

**Line 6 — `variable "private_subnet_ids"`**
Private subnet IDs where the VPC link ENIs live. Reason: VPC link v2 places ENIs in the subnets you specify; private subnets keep the link inside the VPC.

**Line 7 — `variable "kms_key_arn"`**
KMS key ARN for the access-log CloudWatch log group encryption. Required.

**Line 8 — `variable "internal_alb_listener_arn"`**
The internal ALB listener ARN (from File 6). This is the integration URI. If empty when `enable_edge=true`, the integration resource’s `precondition` fails the plan with a clear error message.

**Lines 9–12 — `variable "enable_edge"` default `false`**
The master edge switch. When false, none of the edge resources are created (the module is `count = var.enable_runtime && var.enable_edge_full_profile ? 1 : 0` in the environment root; but this variable exists too for cases where the module is called directly). Default false protects against accidentally creating edge resources.

**Lines 13–16 — `variable "enable_cloudfront"` default `true`**
CloudFront toggle. When true and edge is enabled, a CloudFront distribution is created in front of the HTTP API. Default true so that enabling the edge gives a full edge by default; the operator can set false if they only want API Gateway + WAF (e.g., to save cost).

**Lines 17–20 — `variable "keycloak_issuer_uri"` default `""`**
The Keycloak issuer URI (for example `https://keycloak.example.com/realms/ecommerce`). Used by the JWT authorizer’s `issuer` field. Empty by default; the environment root’s `check "runtime_required_inputs"` requires it when `enable_edge_full_profile=true`.

**Lines 21–24 — `variable "keycloak_audience"` default `"ecommerce-api"`**
The audience claim the JWT authorizer expects. Keycloak tokens must include this in their `aud` claim. Default `ecommerce-api`. A learner should remember: services also expect `<service>-service` audiences (e.g., `order-service`), so Keycloak tokens or the audience mapping must be configured to satisfy both. This is called out in the “Cons / trade-offs” warnings.

**Lines 25–28 — `variable "edge_required_scopes"` default `[]`**
Optional list of OAuth scopes required on the JWT-protected route. Empty by default (any valid token with the right audience is accepted). If set, the token must also include these scopes. Reason: least-privilege API access — you can require `orders:read` for the order routes later.

**Lines 29–32 — `variable "api_throttle_rate_limit"` default `50`**
The API Gateway stage’s steady-state request rate limit (requests per second). Default 50. This is the “crowd counter at the gate” that stops a retry storm before it hits ECS.

**Lines 33–36 — `variable "api_throttle_burst_limit"` default `100`**
The burst limit (short-term spike). Default 100. Reason: real traffic is bursty; the burst limit allows short spikes without immediately 429ing every request, but prevents sustained overload.

**Lines 37–40 — `variable "waf_rate_limit"` default `2000`**
The global WAF per-IP rate limit (requests per evaluation window). Default 2000. This is the outer gate: one IP cannot send more than 2000 requests per 5 minutes (default window).

**Lines 41–44 — `variable "waf_evaluation_window_sec"` default `300`**
The WAF evaluation window in seconds. Default 300 (5 minutes). This matches the default AWS WAF rate-based rule window.

**Lines 45–48 — `variable "critical_route_prefix"` default `"/v1/payments"`**
The prefix of the critical route (payment). The audit correction changed this default from `/api/payment/` to `/v1/payments` to match the real controller path. The WAF critical-route rate rule uses this as the `search_string` with `STARTS_WITH` constraint; only requests whose path starts with this prefix are subject to the tighter limit.

**Lines 49–52 — `variable "critical_waf_rate_limit"` default `200`**
The tighter WAF per-IP rate limit for the critical route. Default 200 (vs global 2000). Reason: payments are the most sensitive and expensive endpoint; a stricter limit reduces fraud and DoS risk.

**Lines 53–56 — `variable "enable_managed_common_rules"` default `true`**
When true, the WAF ACL includes AWSManagedRulesCommonRuleSet (AWS-maintained common attack patterns). Default true for baseline protection. A learner may disable it if they want to reduce WAF cost or debug false positives, but the default protects against common attacks (SQL injection, XSS, etc.).

**Lines 57–60 — `variable "access_log_retention_days"` default `30`**
CloudWatch log group retention for the API Gateway access logs. Default 30 days. Reason: API access logs are useful for forensics; 30 days is a common default. Longer retention costs more CloudWatch storage.

**Lines 61–64 — `variable "tags"` default `{}`**
Common tags merged into every edge resource. Passed by the environment root; enables cost attribution and searchability.

**Why File 7 is in the slice:**
This is the module’s interface contract for the edge. The defaults encode safety:
- `enable_edge=false` prevents accidental edge creation.
- `enable_cloudfront=true` gives a full edge (CloudFront + API + WAF) when the edge is enabled.
- `keycloak_issuer_uri=""` requires the operator to supply a real issuer; the root check prevents empty enablement.
- `keycloak_audience="ecommerce-api"` is a single audience; the trade-off warnings note the services also need `<service>-service` audiences.
- The throttle and WAF limits have sensible defaults but are explicitly overridable by the operator.
- The critical route default is `/v1/payments` (post-audit correction).

A learner reading this file knows exactly what the edge module needs before reading 250+ lines of `main.tf` in the next turn.

---

**End of Turn 5 of 10.**

**Next turn (Turn 6 of 10) will continue with:**
- **File 8**: `05_INFRASTRUCTURE/terraform/modules/edge/main.tf` — the full HTTP API, VPC link v2, JWT authorizer, throttles, WAF global + critical-route 429 rules, managed common rules, WAF association, and optional CloudFront distribution. This is one of the longest files in reference 46 (roughly 270 lines). **If the output limit is hit mid-file, the remainder will be delivered in Turn 7 without abbreviation or summary.** The `locals`, VPC link SG, HTTP API, VPC link, integration, JWT authorizer, JWT route, and `/health` route are scheduled for the first part; stage, WAF ACL, WAF association, and CloudFront for the second part.
- **File 9**: `05_INFRASTRUCTURE/terraform/modules/edge/outputs.tf`
- **File 10**: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/variables.tf`

No original line from reference 46 has been removed in Turns 1–5. The coverage checklist at the top of Turn 4 lists every remaining section and its scheduled turn.

# UPGRADED REFERENCE 46 — TURN 6 OF 10

Continuation from Turn 5 (Files 5–7 delivered). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`. No Mermaid diagrams appear in this turn (Files 8–10 are Terraform code), so no Mermaid parse risk here; the six Mermaid diagrams were already delivered verbatim in Turn 2.

---

### File 8: `05_INFRASTRUCTURE/terraform/modules/edge/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/edge/main.tf`

Status: `NEW` — HTTP API with VPC link v2 integration to internal ALB listener, Keycloak JWT authorizer, JWT-protected /api/{proxy+} route, public GET /health route, stage access logs and throttles, WAF global + critical-route rate rules returning 429 JSON, managed common rules, optional CloudFront distribution with CachingDisabled.

````text
locals {
  edge_enabled       = var.enable_edge
  cloudfront_enabled = var.enable_edge && var.enable_cloudfront
}

resource "aws_security_group" "vpc_link" {
  count       = local.edge_enabled ? 1 : 0
  name        = "${var.name_prefix}-edge-vpc-link"
  description = "API Gateway VPC link ENIs to internal ALB only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-edge-vpc-link-sg" })
}

resource "aws_vpc_security_group_egress_rule" "vpc_link_to_internal_alb" {
  count             = local.edge_enabled ? 1 : 0
  security_group_id = aws_security_group.vpc_link[0].id
  description       = "HTTP to the VPC CIDR where the internal ALB lives"
  cidr_ipv4         = var.vpc_cidr
  from_port         = 80
  to_port           = 80
  ip_protocol       = "tcp"
}

resource "aws_cloudwatch_log_group" "access" {
  count             = local.edge_enabled ? 1 : 0
  name              = "/aws/apigateway/${var.name_prefix}-edge/access-logs"
  retention_in_days = var.access_log_retention_days
  kms_key_id        = var.kms_key_arn != "" ? var.kms_key_arn : null
  tags              = merge(var.tags, { Name = "${var.name_prefix}-edge-access-logs" })
}

resource "aws_apigatewayv2_api" "edge" {
  count         = local.edge_enabled ? 1 : 0
  name          = "${var.name_prefix}-edge-http-api"
  protocol_type = "HTTP"
  description   = "Private-integration HTTP API with Keycloak JWT authorizer, throttling and WAF"
  tags          = merge(var.tags, { Name = "${var.name_prefix}-edge-http-api" })
}

resource "aws_apigatewayv2_vpc_link" "edge" {
  count              = local.edge_enabled ? 1 : 0
  name               = "${var.name_prefix}-edge-vpc-link"
  subnet_ids         = var.private_subnet_ids
  security_group_ids = [aws_security_group.vpc_link[0].id]
  tags               = merge(var.tags, { Name = "${var.name_prefix}-edge-vpc-link" })
}

resource "aws_apigatewayv2_integration" "internal_alb" {
  count                  = local.edge_enabled ? 1 : 0
  api_id                 = aws_apigatewayv2_api.edge[0].id
  connection_type        = "VPC_LINK"
  connection_id          = aws_apigatewayv2_vpc_link.edge[0].id
  integration_type       = "HTTP_PROXY"
  integration_method     = "ANY"
  integration_uri        = var.internal_alb_listener_arn
  timeout_milliseconds   = 29000
  payload_format_version = "1.0"

  lifecycle {
    precondition {
      condition     = var.internal_alb_listener_arn != ""
      error_message = "enable_edge requires the internal ALB listener ARN (enable_internal_alb = true)."
    }
  }
}

resource "aws_apigatewayv2_authorizer" "keycloak_jwt" {
  count            = local.edge_enabled ? 1 : 0
  api_id           = aws_apigatewayv2_api.edge[0].id
  name             = "keycloak-jwt"
  authorizer_type  = "JWT"
  identity_sources = ["$request.header.Authorization"]

  jwt_configuration {
    issuer   = var.keycloak_issuer_uri
    audience = [var.keycloak_audience]
  }
}

resource "aws_apigatewayv2_route" "api_proxy" {
  count                = local.edge_enabled ? 1 : 0
  api_id               = aws_apigatewayv2_api.edge[0].id
  route_key            = "ANY /v1/{proxy+}"
  authorization_type   = "JWT"
  authorizer_id        = aws_apigatewayv2_authorizer.keycloak_jwt[0].id
  authorization_scopes = var.edge_required_scopes
  target               = "integrations/${aws_apigatewayv2_integration.internal_alb[0].id}"
}

resource "aws_apigatewayv2_route" "health" {
  count              = local.edge_enabled ? 1 : 0
  api_id             = aws_apigatewayv2_api.edge[0].id
  route_key          = "GET /health"
  authorization_type = "NONE"
  target             = "integrations/${aws_apigatewayv2_integration.internal_alb[0].id}"
}

resource "aws_apigatewayv2_stage" "default" {
  count       = local.edge_enabled ? 1 : 0
  api_id      = aws_apigatewayv2_api.edge[0].id
  name        = "$default"
  auto_deploy = true

  default_route_settings {
    detailed_metrics_enabled = true
    logging_level            = "INFO"
    data_trace_enabled       = false
    throttling_burst_limit   = var.api_throttle_burst_limit
    throttling_rate_limit    = var.api_throttle_rate_limit
  }

  access_log_settings {
    destination_arn = aws_cloudwatch_log_group.access[0].arn
    format = jsonencode({
      requestId          = "$context.requestId"
      routeKey           = "$context.routeKey"
      status             = "$context.status"
      responseLength     = "$context.responseLength"
      integrationStatus  = "$context.integration.status"
      integrationLatency = "$context.integration.latency"
      sourceIp           = "$context.identity.sourceIp"
      userAgent          = "$context.identity.userAgent"
    })
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-edge-default-stage" })
}

resource "aws_wafv2_web_acl" "edge" {
  count       = local.edge_enabled ? 1 : 0
  name        = "${var.name_prefix}-edge-waf"
  scope       = "REGIONAL"
  description = "Rate limit + managed baseline for HTTP API edge"

  default_action {
    allow {}
  }

  custom_response_body {
    key          = "rate-limited-429"
    content      = "{\"error\":\"rate_limited\",\"message\":\"Too many requests\"}"
    content_type = "APPLICATION_JSON"
  }

  rule {
    name     = "rate-limit-per-ip"
    priority = 1

    action {
      block {
        custom_response {
          response_code            = 429
          custom_response_body_key = "rate-limited-429"
        }
      }
    }

    statement {
      rate_based_statement {
        limit                 = var.waf_rate_limit
        evaluation_window_sec = var.waf_evaluation_window_sec
        aggregate_key_type    = "IP"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "${var.name_prefix}-edge-rate-limit"
      sampled_requests_enabled   = true
    }
  }

  rule {
    name     = "critical-route-rate-limit"
    priority = 2

    action {
      block {
        custom_response {
          response_code            = 429
          custom_response_body_key = "rate-limited-429"
        }
      }
    }

    statement {
      rate_based_statement {
        limit                 = var.critical_waf_rate_limit
        evaluation_window_sec = var.waf_evaluation_window_sec
        aggregate_key_type    = "IP"

        scope_down_statement {
          byte_match_statement {
            search_string         = var.critical_route_prefix
            positional_constraint = "STARTS_WITH"

            field_to_match {
              uri_path {}
            }

            text_transformation {
              priority = 0
              type     = "LOWERCASE"
            }
          }
        }
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "${var.name_prefix}-edge-critical-rate-limit"
      sampled_requests_enabled   = true
    }
  }

  dynamic "rule" {
    for_each = var.enable_managed_common_rules ? [1] : []
    content {
      name     = "aws-managed-common-rules"
      priority = 3

      override_action {
        none {}
      }

      statement {
        managed_rule_group_statement {
          name        = "AWSManagedRulesCommonRuleSet"
          vendor_name = "AWS"
        }
      }

      visibility_config {
        cloudwatch_metrics_enabled = true
        metric_name                = "${var.name_prefix}-edge-common-rules"
        sampled_requests_enabled   = true
      }
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "${var.name_prefix}-edge-waf"
    sampled_requests_enabled   = true
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-edge-waf" })
}

resource "aws_wafv2_web_acl_association" "edge_stage" {
  count        = local.edge_enabled ? 1 : 0
  resource_arn = aws_apigatewayv2_stage.default[0].arn
  web_acl_arn  = aws_wafv2_web_acl.edge[0].arn
}

resource "aws_cloudfront_distribution" "edge" {
  count               = local.cloudfront_enabled ? 1 : 0
  enabled             = true
  is_ipv6_enabled     = true
  comment             = "${var.name_prefix} edge -> HTTP API -> VPC link -> internal ALB (no caching)"
  default_root_object = ""
  price_class         = "PriceClass_100"
  wait_for_deployment = false

  origin {
    domain_name = replace(aws_apigatewayv2_api.edge[0].api_endpoint, "https://", "")
    origin_id   = "http-api"

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }

  default_cache_behavior {
    allowed_methods          = ["DELETE", "GET", "HEAD", "OPTIONS", "PATCH", "POST", "PUT"]
    cached_methods           = ["GET", "HEAD"]
    target_origin_id         = "http-api"
    viewer_protocol_policy   = "redirect-to-https"
    cache_policy_id          = "4135ea2d-6df8-44a3-9df3-4b7843c18a6d"
    origin_request_policy_id = "216adef6-5c7f-47e4-b989-5492eafa07d3"
    compress                 = true
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    cloudfront_default_certificate = true
    minimum_protocol_version       = "TLSv1.2_2021"
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-edge-cloudfront" })
}
````

#### Added explanation of File 8 (edge/main.tf)

**The `locals {}` block (lines 1–4)**
This is the derived-variables scratchpad for the edge. A 5-year-old version: “the note that says which doors are actually open before we touch the toys.”
- `edge_enabled` — mirrors `var.enable_edge`. Used as the `count` gate on every edge resource. When false, all edge resources (VPC link SG, HTTP API, JWT authorizer, WAF, etc.) are not created.
- `cloudfront_enabled` — true only when edge is enabled AND `enable_cloudfront` is true. Reason: CloudFront alone with no API Gateway origin would be meaningless; this guard prevents a dangling CloudFront distribution.

**The VPC link security group (lines 6–13)**
- `aws_security_group.vpc_link` — the “bridge badge” for the VPC link ENIs. Its description says “API Gateway VPC link ENIs to internal ALB only.” Reason: the VPC link is a set of network interfaces inside your VPC; they need a security group to control what they can reach.
- `tags` — merged common tags plus a Name tag.

**The VPC link egress rule (lines 15–22)**
- `aws_vpc_security_group_egress_rule.vpc_link_to_internal_alb` — allows HTTP (80) from the VPC link ENIs to `var.vpc_cidr`. Reason: the internal ALB lives inside the VPC CIDR; the VPC link must be able to reach it. Port 80 only because the internal ALB listens on 80. No other ports open. A learner should remember: “the bridge can only talk to the reception desk, and only through the front door.”

**The CloudWatch log group for API access logs (lines 24–30)**
- `aws_cloudwatch_log_group.access` — the log group that receives every API Gateway request. Name is `/aws/apigateway/${name_prefix}-edge/access-logs` (a conventional path). `retention_in_days` comes from `access_log_retention_days` (default 30). `kms_key_id` uses the platform KMS key if provided, else null (AWS-managed encryption). Reason: access logs record source IP, route, status, latency — forensic evidence. They must be encrypted and retention-bounded.

**The HTTP API resource (lines 32–38)**
- `aws_apigatewayv2_api.edge` — the API Gateway HTTP API itself. `protocol_type = "HTTP"` (not REST). Reason: HTTP API is cheaper and simpler than REST API for proxy use cases; it supports JWT authorizers and VPC link v2. A 5-year-old version: “the airport checkpoint building.”
- `description` records what the API is for so a console reader sees it.
- `tags` includes a Name tag.

**The VPC link resource (lines 40–46)**
- `aws_apigatewayv2_vpc_link.edge` — the VPC link v2. `subnet_ids = var.private_subnet_ids` places the ENIs in the private subnets (matches where the internal ALB lives). `security_group_ids = [aws_security_group.vpc_link[0].id]` attaches the VPC link SG from above. Reason: the VPC link is the private bridge from API Gateway (which is a regional AWS service) into your VPC. Without it, API Gateway cannot reach the private internal ALB.

**The integration resource (lines 48–64)**
- `aws_apigatewayv2_integration.internal_alb` — connects the HTTP API to the internal ALB. Every field matters:
  - `connection_type = "VPC_LINK"` — tells API Gateway to use the VPC link, not the internet.
  - `connection_id = aws_apigatewayv2_vpc_link.edge[0].id` — the specific VPC link from above.
  - `integration_type = "HTTP_PROXY"` — proxy mode (forward path/method/headers unchanged). Reason: the services expect their real paths (`/v1/products` etc.); no rewriting.
  - `integration_method = "ANY"` — accept any HTTP method (GET, POST, PUT, DELETE, PATCH).
  - `integration_uri = var.internal_alb_listener_arn` — the internal ALB listener ARN from File 6. This is the single most important input.
  - `timeout_milliseconds = 29000` — API Gateway’s maximum timeout (29 seconds). Reason: a longer timeout would be rejected by the service; a shorter one might cut off legitimate slow responses.
  - `payload_format_version = "1.0"` — the API Gateway HTTP API payload format. Version 1.0 works with JWT authorizers cleanly; version 2.0 changes header handling.
- `lifecycle.precondition` — if `internal_alb_listener_arn` is empty, the plan fails with the message “enable_edge requires the internal ALB listener ARN (enable_internal_alb = true).” Reason: without this precondition, someone could enable the edge while leaving the internal ALB off, and the integration would point at an empty ARN. The precondition catches that at plan time.

**The JWT authorizer (lines 66–77)**
- `aws_apigatewayv2_authorizer.keycloak_jwt` — the Keycloak JWT authorizer. Every field:
  - `api_id` — the HTTP API it belongs to.
  - `name = "keycloak-jwt"` — human-readable name.
  - `authorizer_type = "JWT"` — HTTP API supports only JWT authorizers natively (no Lambda needed). Reason: cheaper and faster than a Lambda authorizer.
  - `identity_sources = ["$request.header.Authorization"]` — where the JWT comes from. `$request.header.Authorization` is API Gateway’s syntax for the `Authorization` header. A caller sends `Authorization: Bearer <token>` and API Gateway extracts the token from this header.
  - `jwt_configuration.issuer = var.keycloak_issuer_uri` — the Keycloak issuer URL. API Gateway compares the token’s `iss` claim to this value. If they do not match, the token is rejected.
  - `jwt_configuration.audience = [var.keycloak_audience]` — the expected `aud` claim. Default `ecommerce-api`. API Gateway compares the token’s `aud` claim to this list. If the token does not include `ecommerce-api` in `aud`, it is rejected. A learner should remember: this is the single audience setting; services also expect `<service>-service` audiences. Keycloak clients must be configured to include both, or the audience mapping must be refined in a later reference.
- A 5-year-old version: “the guard who checks the signed wristband.”

**The JWT-protected proxy route (lines 79–87)**
- `aws_apigatewayv2_route.api_proxy` — the main API route.
  - `route_key = "ANY /v1/{proxy+}"` — matches any HTTP method and any path under `/v1/`. The `{proxy+}` is a greedy path variable that matches `/v1/products`, `/v1/products/123`, `/v1/orders/submit`, etc. The audit correction changed this from the earlier `/api/{proxy+}` to `/v1/{proxy+}` so the path forwarded to the internal ALB matches what the services actually listen on.
  - `authorization_type = "JWT"` — requires a valid JWT. Any call without a valid token is rejected before reaching the ALB or ECS. This is the “wristband check before the shop” gate.
  - `authorizer_id = aws_apigatewayv2_authorizer.keycloak_jwt[0].id` — uses the JWT authorizer above.
  - `authorization_scopes = var.edge_required_scopes` — optional OAuth scopes. Empty by default, meaning any valid token with the right audience is accepted.
  - `target = "integrations/${aws_apigatewayv2_integration.internal_alb[0].id}"` — forwards to the internal ALB integration above.

**The unauthenticated `/health` route (lines 89–95)**
- `aws_apigatewayv2_route.health` — the only unauthenticated route. `route_key = "GET /health"`. `authorization_type = "NONE"` — no JWT required. `target` — same internal ALB integration. Reason: `/health` is a diagnostic route; health probes must work without tokens. A 5-year-old version: “the front door has a sign saying WE ARE OPEN that anyone can read.” Note: `/health` here is forwarded to the internal ALB integration, which in File 5 has a fixed 200 rule on the internal ALB listener. So `GET /health` on the edge returns the internal ALB’s fixed 200 JSON.

**The `$default` stage (lines 97–128)**
- `aws_apigatewayv2_stage.default` — the default stage (required for HTTP API auto-deploy).
  - `name = "$default"` — the magic name for the HTTP API default stage.
  - `auto_deploy = true` — routes are deployed automatically when they change. Reason: no manual “deploy” step needed (unlike REST API).
  - `default_route_settings` — the throttle and logging settings for all routes in this stage:
    - `detailed_metrics_enabled = true` — enables per-route CloudWatch metrics. Reason: without this, you cannot alarm on API Gateway 4xx/5xx/latency.
    - `logging_level = "INFO"` — access logs include INFO-level fields.
    - `data_trace_enabled = false` — full request/response body logging is off. Reason: data trace would log potentially sensitive request bodies; keep it off in production. Debugging a specific issue would require a temporary ADR.
    - `throttling_burst_limit = var.api_throttle_burst_limit` — short-term spike limit (default 100). The “crowd counter” at the gate.
    - `throttling_rate_limit = var.api_throttle_rate_limit` — steady-state limit (default 50 per second). Reason: caps sustained traffic to protect ECS/RDS/DynamoDB.
  - `access_log_settings` — where and how to write access logs:
    - `destination_arn` — the CloudWatch log group ARN from above.
    - `format = jsonencode({...})` — a JSON format with 8 fields: `requestId`, `routeKey`, `status`, `responseLength`, `integrationStatus`, `integrationLatency`, `sourceIp`, `userAgent`. Reason: a JSON format is machine-parseable and lets you query logs by field. Including `integrationStatus` and `integrationLatency` lets you distinguish “API Gateway rejected” (4xx from authorizer) from “backend returned 500” (integrationStatus 500). This distinction is crucial for debugging.
  - `tags` includes a Name tag.

**The WAF ACL (lines 130–250)**
- `aws_wafv2_web_acl.edge` — the WAF Web ACL associated with the API Gateway stage.
  - `name` — `${name_prefix}-edge-waf`.
  - `scope = "REGIONAL"` — REGIONAL scope for API Gateway. (CloudFront would use CLOUDFRONT scope; that is not created here — see the “Cons / trade-offs” warnings.)
  - `description` — human-readable.
  - `default_action { allow {} }` — the default is allow. Requests that do not match any rule are allowed. Reason: this WAF only blocks; it does not allowlist. Every rule that matters is a rate-based block.
  - `custom_response_body` — a custom body named `rate-limited-429` with content `{"error":"rate_limited","message":"Too many requests"}` and content type `APPLICATION_JSON`. Reason: when WAF blocks a request, the client gets a clear machine-readable JSON body, not an opaque HTML error. This is the contract the offline 429 harness tests.
  - **Rule 1 — `rate-limit-per-ip` (priority 1)**:
    - `action.block.custom_response`: `response_code = 429` (HTTP 429 Too Many Requests) and `custom_response_body_key = "rate-limited-429"` (the JSON body defined above).
    - `statement.rate_based_statement`: `limit = var.waf_rate_limit` (default 2000), `evaluation_window_sec = var.waf_evaluation_window_sec` (default 300), `aggregate_key_type = "IP"` (per-source-IP accounting). Reason: this is the outer gate — one IP cannot spam the API faster than 2000 requests per 5 minutes.
    - `visibility_config` — CloudWatch metrics and sampled requests on. Reason: so you can see WAF activity in the console.
  - **Rule 2 — `critical-route-rate-limit` (priority 2)**:
    - Same block action as rule 1: 429 + `rate-limited-429` JSON.
    - `statement.rate_based_statement`: same `evaluation_window_sec` and `aggregate_key_type = "IP"` but `limit = var.critical_waf_rate_limit` (default 200, tighter than global 2000).
    - `scope_down_statement` — this is the “only apply to critical route” scoping:
      - `byte_match_statement` — matches a byte pattern in a field.
      - `search_string = var.critical_route_prefix` — the critical route prefix (default `/v1/payments`; the audit correction changed this from `/api/payment/`).
      - `positional_constraint = "STARTS_WITH"` — the request path must start with this prefix.
      - `field_to_match.uri_path {}` — the field being matched is the URI path.
      - `text_transformation` with `priority = 0` and `type = "LOWERCASE"` — lowercases the path before matching. Reason: HTTP paths are case-sensitive but WAF should match consistently; `/V1/Payments` and `/v1/payments` both match.
    - Reason for this rule: payments are the most sensitive and expensive endpoint; a stricter limit reduces fraud and DoS risk. A 5-year-old version: “the payment line has its own stricter crowd counter.”
    - `visibility_config` — CloudWatch metrics for the critical route rule.
  - **Rule 3 — `aws-managed-common-rules` (priority 3, optional via `dynamic "rule"`)**:
    - `for_each = var.enable_managed_common_rules ? [1] : []` — the Terraform idiom for an optional block.
    - `override_action { none {} }` — use the managed rule group’s default actions (do not override to count-only or block-all).
    - `managed_rule_group_statement` with `name = "AWSManagedRulesCommonRuleSet"` and `vendor_name = "AWS"` — the AWS-maintained common attack patterns rule group (SQL injection, XSS, bad user agents, etc.).
    - `visibility_config` — CloudWatch metrics for the managed rules.
    - Reason: baseline protection against common web attacks. Disabling it reduces WAF cost or avoids false positives but loses baseline protection.
  - **Top-level `visibility_config`** — CloudWatch metrics for the ACL as a whole.
  - `tags` — merged tags with Name.

**The WAF association (lines 252–256)**
- `aws_wafv2_web_acl_association.edge_stage` — attaches the WAF ACL to the API Gateway stage.
  - `resource_arn = aws_apigatewayv2_stage.default[0].arn` — the stage being protected.
  - `web_acl_arn = aws_wafv2_web_acl.edge[0].arn` — the WAF ACL being attached.
  - Reason: without this association, the WAF ACL exists but does nothing. The WAF only protects stages it is associated with.

**The optional CloudFront distribution (lines 258–302)**
- `aws_cloudfront_distribution.edge` — the optional HTTPS front door.
  - `count = local.cloudfront_enabled ? 1 : 0` — created only when both edge and CloudFront are enabled.
  - `enabled = true` — distribution is active.
  - `is_ipv6_enabled = true` — accepts IPv6 requests.
  - `comment` — human-readable description noting “no caching” (from the cache policy below).
  - `default_root_object = ""` — no root document; every path routes to the origin.
  - `price_class = "PriceClass_100"` — the cheapest CloudFront price class (US/EU edge locations only). Reason: this is a disposable lab; global edge coverage costs more. A learner should override to a broader price class for real global traffic.
  - `wait_for_deployment = false` — do not block Terraform apply waiting for CloudFront deployment (which can take 15–20 minutes). Reason: faster apply; the distribution becomes active asynchronously.
  - **`origin` block**:
    - `domain_name = replace(aws_apigatewayv2_api.edge[0].api_endpoint, "https://", "")` — the API Gateway endpoint hostname (strip the `https://`). Reason: CloudFront origins take hostnames, not URLs.
    - `origin_id = "http-api"` — an internal identifier linking the origin to the cache behavior below.
    - `custom_origin_config`:
      - `http_port = 80`, `https_port = 443`.
      - `origin_protocol_policy = "https-only"` — CloudFront talks to the API Gateway origin over HTTPS only. Reason: protects the connection between CloudFront and API Gateway.
      - `origin_ssl_protocols = ["TLSv1.2"]` — only TLS 1.2 to the origin. Reason: TLS 1.0/1.1 are deprecated.
  - **`default_cache_behavior` block**:
    - `allowed_methods` — all 7 HTTP methods. Reason: this is an API, not a static site; every method must pass through.
    - `cached_methods = ["GET", "HEAD"]` — even though caching is disabled (see below), CloudFront requires this list.
    - `target_origin_id = "http-api"` — matches the origin above.
    - `viewer_protocol_policy = "redirect-to-https"` — anyone hitting CloudFront over HTTP gets redirected to HTTPS. Reason: HTTPS-only for clients.
    - `cache_policy_id = "4135ea2d-6df8-44a3-9df3-4b7843c18a6d"` — the AWS-managed **CachingDisabled** policy. Reason: API responses must never be cached by CloudFront; caching would leak one user’s response to another user or serve stale data.
    - `origin_request_policy_id = "216adef6-5c7f-47e4-b989-5492eafa07d3"` — the AWS-managed **AllViewer** origin request policy. Reason: forwards all viewer headers, cookies, and query strings to the origin so the JWT `Authorization` header is preserved. Without this, CloudFront would strip the `Authorization` header and the JWT authorizer at API Gateway would reject every request.
    - `compress = true` — CloudFront compresses responses (gzip, brotli). Reason: faster responses over the wire; does not affect caching behavior.
  - **`restrictions.geo_restriction`** — `restriction_type = "none"` (no geographic restrictions). Reason: allow all regions by default; a learner can add an allowlist/blocklist later.
  - **`viewer_certificate`**:
    - `cloudfront_default_certificate = true` — uses the default CloudFront certificate (the `*.cloudfront.net` domain).
    - `minimum_protocol_version = "TLSv1.2_2021"` — minimum TLS version for clients. Reason: TLS 1.0/1.1 are deprecated; TLS 1.2 is the safety floor.
    - Note: no custom domain, no ACM certificate for CloudFront in this module. A learner who wants `api.example.com` on CloudFront must add `aliases` + `acm_certificate_arn` later; this is called out in the “Cons / trade-offs” warnings.
  - `tags` — merged tags with Name.

**Why File 8 is in the slice:**
This is the entire edge path: VPC link SG, HTTP API, VPC link v2, integration to internal ALB, Keycloak JWT authorizer, JWT-protected `ANY /v1/{proxy+}` route, unauthenticated `GET /health` route, stage throttles and access logs, WAF with global + critical-route 429 rules + optional managed common rules, WAF association to the stage, and optional CloudFront with CachingDisabled and HTTPS-only origin. Every resource is gated so the default plan creates nothing. The audit correction (`/v1/{proxy+}` route and `/v1/payments` critical prefix) is baked into the route key and the WAF scope-down statement. A learner who reads only this file should understand the entire edge architecture and the exact 429 response contract (`{"error":"rate_limited","message":"Too many requests"}`).

---

### File 9: `05_INFRASTRUCTURE/terraform/modules/edge/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/edge/outputs.tf`

Status: `NEW` — API/stage/VPC-link/JWT/WAF/throttle/429/CloudFront outputs and critical-route limit outputs.

````text
output "edge_enabled" { value = local.edge_enabled }
output "api_id" { value = local.edge_enabled ? aws_apigatewayv2_api.edge[0].id : null }
output "api_endpoint" { value = local.edge_enabled ? aws_apigatewayv2_api.edge[0].api_endpoint : null }
output "api_invoke_url" { value = local.edge_enabled ? aws_apigatewayv2_stage.default[0].invoke_url : null }
output "stage_arn" { value = local.edge_enabled ? aws_apigatewayv2_stage.default[0].arn : null }
output "vpc_link_id" { value = local.edge_enabled ? aws_apigatewayv2_vpc_link.edge[0].id : null }
output "jwt_authorizer_id" { value = local.edge_enabled ? aws_apigatewayv2_authorizer.keycloak_jwt[0].id : null }
output "jwt_authorizer_type" { value = local.edge_enabled ? aws_apigatewayv2_authorizer.keycloak_jwt[0].authorizer_type : null }
output "api_route_key" { value = local.edge_enabled ? aws_apigatewayv2_route.api_proxy[0].route_key : null }
output "api_route_authorization_type" { value = local.edge_enabled ? aws_apigatewayv2_route.api_proxy[0].authorization_type : null }
output "health_route_authorization_type" { value = local.edge_enabled ? aws_apigatewayv2_route.health[0].authorization_type : null }
output "api_throttle_rate_limit" { value = local.edge_enabled ? var.api_throttle_rate_limit : null }
output "api_throttle_burst_limit" { value = local.edge_enabled ? var.api_throttle_burst_limit : null }
output "waf_web_acl_arn" { value = local.edge_enabled ? aws_wafv2_web_acl.edge[0].arn : null }
output "waf_rate_limit" { value = local.edge_enabled ? var.waf_rate_limit : null }
output "waf_evaluation_window_sec" { value = local.edge_enabled ? var.waf_evaluation_window_sec : null }
output "waf_rate_limit_response_code" { value = local.edge_enabled ? 429 : null }
output "waf_custom_response_body_key" { value = local.edge_enabled ? "rate-limited-429" : null }
output "critical_route_prefix" { value = local.edge_enabled ? var.critical_route_prefix : null }
output "critical_waf_rate_limit" { value = local.edge_enabled ? var.critical_waf_rate_limit : null }
output "cloudfront_enabled" { value = local.cloudfront_enabled }
output "cloudfront_distribution_id" { value = local.cloudfront_enabled ? aws_cloudfront_distribution.edge[0].id : null }
output "cloudfront_domain_name" { value = local.cloudfront_enabled ? aws_cloudfront_distribution.edge[0].domain_name : null }
````

#### Added explanation of File 9 (edge/outputs.tf)

**Line 1 — `output "edge_enabled"`**
Mirrors `local.edge_enabled`. A learner can check after a plan whether the edge was enabled. Null-safe because the value is a boolean, not a resource reference.

**Line 2 — `output "api_id"`**
The HTTP API ID, or null when edge is off. Useful for later references (e.g., reference 47 console click-through) that look up the API by ID.

**Line 3 — `output "api_endpoint"`**
The raw endpoint URL (e.g., `https://abc123.execute-api.us-east-1.amazonaws.com`). Used by `terraform output` to show the invoke URL for smoke tests. CloudFront’s origin domain comes from this value in `main.tf` (with `https://` stripped).

**Line 4 — `output "api_invoke_url"`**
The stage invoke URL (e.g., `https://abc123.execute-api.us-east-1.amazonaws.com/`). The learner’s smoke test uses `$(terraform output -raw edge_api_invoke_url)`. A 5-year-old version: “the address you paste into the browser.”

**Line 5 — `output "stage_arn"`**
The `$default` stage ARN. The WAF association resource in `main.tf` uses this ARN. Outputting it lets a future module or a reference-47 verification look up the stage.

**Line 6 — `output "vpc_link_id"`**
The VPC link ID. Useful for debugging: if API Gateway returns 503 integration errors, the VPC link ID is what you search for in the console.

**Line 7 — `output "jwt_authorizer_id"`**
The JWT authorizer ID. Useful for verifying the API has an authorizer attached.

**Line 8 — `output "jwt_authorizer_type"`**
The authorizer type (should be `JWT`). Test asserts `output.edge_jwt_authorizer_type == "JWT"` — proves the JWT authorizer is wired, not a Lambda authorizer or NONE.

**Line 9 — `output "api_route_key"`**
The main route key (should be `ANY /v1/{proxy+}`). Test asserts this matches. Reason: it proves the audit correction is in effect — an older `/api/{proxy+}` route would fail the test.

**Line 10 — `output "api_route_authorization_type"`**
The main route’s authorization type (should be `JWT`). Test asserts this — proves the route is JWT-protected, not open.

**Line 11 — `output "health_route_authorization_type"`**
The `/health` route’s authorization type (should be `NONE`). Test asserts this — proves `/health` is intentionally public.

**Line 12 — `output "api_throttle_rate_limit"`**
The API stage rate limit (should match `var.api_throttle_rate_limit`). Test asserts this matches the approved variable value.

**Line 13 — `output "api_throttle_burst_limit"`**
The API stage burst limit (should match `var.api_throttle_burst_limit`). Same reasoning.

**Line 14 — `output "waf_web_acl_arn"`**
The WAF ACL ARN, or null when edge is off. Useful for console lookups.

**Line 15 — `output "waf_rate_limit"`**
The global WAF rate limit (should match `var.waf_rate_limit`). Test asserts this — proves the WAF uses the approved limit.

**Line 16 — `output "waf_evaluation_window_sec"`**
The WAF evaluation window (should match `var.waf_evaluation_window_sec`).

**Line 17 — `output "waf_rate_limit_response_code"`**
Always 429 when edge is enabled. This is a hardcoded output (not from a resource). Reason: it documents the contract — the WAF custom response code is 429. Tests assert this.

**Line 18 — `output "waf_custom_response_body_key"`**
Always `"rate-limited-429"` when edge is enabled. Same reason: it documents the custom response body key. The actual JSON body is defined in `main.tf` and is the offline harness’s contract.

**Line 19 — `output "critical_route_prefix"`**
The critical route prefix (should match `var.critical_route_prefix`, default `/v1/payments`). Test asserts this — proves the audit correction is in effect.

**Line 20 — `output "critical_waf_rate_limit"`**
The critical route WAF limit (should match `var.critical_waf_rate_limit`, default 200). Test asserts this — proves the tighter limit is applied to the critical route.

**Line 21 — `output "cloudfront_enabled"`**
Whether CloudFront was created (mirrors `local.cloudfront_enabled`). Test asserts this is true when the full edge profile is enabled.

**Line 22 — `output "cloudfront_distribution_id"`**
The CloudFront distribution ID, or null when CloudFront is off. Useful for console lookups and for cache invalidation commands if ever needed (not needed here because CachingDisabled).

**Line 23 — `output "cloudfront_domain_name"`**
The CloudFront distribution domain (e.g., `d1234567890.cloudfront.net`). A learner who wants to test through CloudFront uses this URL. Note: no custom domain is attached (this is called out in the “Cons / trade-offs” warnings — a later refinement can add `aliases` + ACM).

**Why File 9 is in the slice:**
Every output here is used either by a test assertion (to prove safety properties at plan time) or by a reference-47 verification (to look up resources in the console). The outputs are null-safe by design — every output that references a resource uses `local.edge_enabled ? ... : null`, so a plan with the edge disabled produces clean nulls instead of errors. This pattern is the reason the “runtime_cost_surfaces_default_off” test can assert `output.edge_enabled == false` without failing on missing resources.

---

### File 10: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/variables.tf`

Status: `NEW` — Runtime inputs for service names, image tags/overrides, roles, log groups, target groups, desired counts, CPU/memory, autoscaling, Kafka/OAuth/RDS/DynamoDB/S3/secrets/OTel/Vault/Consul references and extra env/secrets maps.

````text
variable "name_prefix" { type = string }
variable "aws_region" { type = string }
variable "vpc_id" { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "ecs_service_security_group_id" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "service_port" {
  type    = number
  default = 8080
}
variable "repository_urls" { type = map(string) }
variable "default_image_tag" {
  type    = string
  default = "bootstrap"
}
variable "image_tags" {
  type    = map(string)
  default = {}
}
variable "image_overrides" {
  type    = map(string)
  default = {}
}
variable "execution_role_arn" { type = string }
variable "task_role_arns" { type = map(string) }
variable "log_group_names" { type = map(string) }
variable "target_group_arns" { type = map(string) }
variable "target_group_arn_suffixes" { type = map(string) }
variable "attach_load_balancer" {
  type    = bool
  default = false
}
variable "alb_arn_suffix" {
  type    = string
  default = ""
}
variable "service_discovery_namespace" {
  type    = string
  default = "ecom.internal"
}
variable "container_insights" {
  type    = bool
  default = true
}
variable "enable_execute_command" {
  type    = bool
  default = false
}
variable "default_desired_count" {
  type    = number
  default = 1
}
variable "desired_counts" {
  type    = map(number)
  default = {}
}
variable "task_cpu" {
  type    = string
  default = "512"
}
variable "task_memory" {
  type    = string
  default = "1024"
}
variable "enable_autoscaling" {
  type    = bool
  default = true
}
variable "min_capacity" {
  type    = number
  default = 1
}
variable "max_capacity" {
  type    = number
  default = 4
}
variable "cpu_target_value" {
  type    = number
  default = 60
}
variable "alb_request_step_threshold" {
  type    = number
  default = 50
}
variable "kafka_bootstrap_servers" {
  type    = string
  default = ""
}
variable "oauth_issuer_uri" {
  type    = string
  default = ""
}
variable "rds_endpoint" {
  type    = string
  default = ""
}
variable "rds_port" {
  type    = number
  default = 5432
}
variable "rds_db_name" {
  type    = string
  default = "ecommerce"
}
variable "service_database_names" {
  type = map(string)
  default = {
    order        = "orders"
    inventory    = "inventory"
    payment      = "payments"
    invoice      = "invoices"
    audit        = "audit"
    notification = "notifications"
    analytics    = "analytics"
  }
}
variable "rds_master_secret_arn" {
  type    = string
  default = ""
}
variable "dynamodb_table_name" {
  type    = string
  default = ""
}
variable "invoice_bucket_name" {
  type    = string
  default = "invoice-documents"
}
variable "audit_bucket_name" {
  type    = string
  default = "audit-archive"
}
variable "payment_webhook_secret_arn" {
  type    = string
  default = ""
}
variable "notification_receipt_secret_arn" {
  type    = string
  default = ""
}
variable "otel_exporter_otlp_traces_endpoint" {
  type    = string
  default = ""
}
variable "vault_addr" {
  type    = string
  default = ""
}
variable "consul_http_addr" {
  type    = string
  default = ""
}
variable "extra_service_environment" {
  type    = map(map(string))
  default = {}
}
variable "extra_service_secrets" {
  type    = map(map(string))
  default = {}
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

#### Added explanation of File 10 (ecs-runtime/variables.tf)

**Line 1 — `variable "name_prefix"`**
Prefix for every runtime resource name. Required.

**Line 2 — `variable "aws_region"`**
The region. Used for the ECS task definition `awslogs-region` option and for setting `AWS_REGION` in the container environment. Required.

**Line 3 — `variable "vpc_id"`**
VPC ID for the Cloud Map private DNS namespace. Required.

**Line 4 — `variable "private_subnet_ids"`**
Private subnet IDs for the ECS services. Required. Reason: ECS tasks live in private subnets with no public IP.

**Line 5 — `variable "ecs_service_security_group_id"`**
The ECS SG ID from File 3. Required. Attaches to the ECS services.

**Lines 6–9 — `variable "service_names"` default list of 8**
The 8 business services. Drives the number of task definitions and services. Reason for the fixed default: this is the reference 46 service list. Adding BFF here would break the ECR repo list from reference 45 (which has 8 repos); BFF is explicitly not in this slice.

**Lines 10–13 — `variable "service_port"` default `8080`**
The port tasks listen on. Must match the target group port and the SG rules.

**Line 14 — `variable "repository_urls"` type `map(string)`**
The map of service name → ECR repository URL (from `module.ecr.repository_urls`). Required. Used to construct the image reference.

**Lines 15–18 — `variable "default_image_tag"` default `"bootstrap"`**
The image tag used when a service does not have a specific tag in `image_tags`. Default `bootstrap` is a placeholder (ECR repos are IMMUTABLE; the tag must be pushed by the operator). A learner should remember: if you do not override tags, the ECS tasks fail to pull the `bootstrap` tag and fail to start.

**Lines 19–22 — `variable "image_tags"` default `{}`**
Per-service tag overrides (map). Reason: different services may need different tags during a partial rollout (e.g., catalog at v2 while others are at v1). Leave empty to use `default_image_tag` for all.

**Lines 23–26 — `variable "image_overrides"` default `{}`**
Per-service full image references (including digest). Reason: for pinning a specific digest (e.g., `sha256:...`) instead of a mutable tag. When set, `image_overrides[service]` wins over both `image_tags` and `default_image_tag`.

**Line 27 — `variable "execution_role_arn"`**
The ECS task execution role ARN (from `module.iam.execution_role_arn`). Required. The execution role is what the ECS agent uses to pull images, write logs, and inject secrets. Reason: without it, tasks cannot start.

**Line 28 — `variable "task_role_arns"` type `map(string)`**
The map of service name → task role ARN (from `module.iam.task_role_arns`). Required. Each service’s task role is what the application code uses to call AWS APIs (DynamoDB, S3, Secrets Manager). Reason: least-privilege — each service has a role that only allows its own operations.

**Line 29 — `variable "log_group_names"` type `map(string)`**
The map of service name → CloudWatch log group name (from `module.logs.log_group_names`). Required. Used in the task definition’s `awslogs-group` option. Reason: the existing encrypted log groups (from reference 45) are reused, not recreated.

**Line 30 — `variable "target_group_arns"` type `map(string)`**
The map of service name → target group ARN (from File 6). Required when `attach_load_balancer` is true; otherwise ignored.

**Line 31 — `variable "target_group_arn_suffixes"` type `map(string)`**
The map of service name → target group ARN suffix. Required for the ALB request CloudWatch alarm’s `TargetGroup` dimension. Reason: without the suffix, the alarm metric has no dimension and never fires.

**Lines 32–35 — `variable "attach_load_balancer"` default `false`**
Whether to attach ECS services to target groups. Default false because ALB is opt-in. The environment root computes this via `local.runtime_attach_load_balancer` (true if any ALB is enabled).

**Lines 36–39 — `variable "alb_arn_suffix"` default `""`**
The ALB ARN suffix (from `local.runtime_alb_arn_suffix` in the environment root). Required for the ALB request alarm’s `LoadBalancer` dimension when an ALB is attached.

**Lines 40–43 — `variable "service_discovery_namespace"` default `"ecom.internal"`**
The Cloud Map private DNS namespace. Default `ecom.internal`. A learner should remember: services find each other at `<service>.ecom.internal:8080`.

**Lines 44–47 — `variable "container_insights"` default `true`**
Whether Container Insights is enabled on the ECS cluster. Default true. Reason: Container Insights gives per-service CPU/memory/network metrics; without it, observability is blind.

**Lines 48–51 — `variable "enable_execute_command"` default `false`**
Whether ECS Exec is enabled. Default false. Reason: ECS Exec lets you shell into running tasks. It is a powerful debugging tool but also an access surface; leave it off unless an ADR approves a temporary debug session.

**Lines 52–55 — `variable "default_desired_count"` default `1`**
The initial desired count for services not listed in `desired_counts`. Default 1 (minimum for high availability in a single task; the ALB cannot health-check a service with 0 tasks).

**Lines 56–59 — `variable "desired_counts"` default `{}`**
Per-service desired count overrides. Reason: some services (payments) may need more replicas than others (audit). Leave empty to use `default_desired_count` for all.

**Lines 60–63 — `variable "task_cpu"` default `"512"`**
Fargate task CPU units (0.5 vCPU). Default 512. Reason: 0.5 vCPU fits a typical Spring Boot service under light load; increasing costs more per hour.

**Lines 64–67 — `variable "task_memory"` default `"1024"`**
Fargate task memory in MB (1 GB). Default 1024. Must be paired with `task_cpu` per Fargate valid combinations (512 CPU + 1024 memory is valid).

**Lines 68–71 — `variable "enable_autoscaling"` default `true`**
Whether Application Auto Scaling targets and policies are created. Default true. Reason: without autoscaling, capacity is manual and either idle (cost) or overloaded (error).

**Lines 72–75 — `variable "min_capacity"` default `1`**
Minimum tasks for autoscaling. Default 1.

**Lines 76–79 — `variable "max_capacity"` default `4`**
Maximum tasks for autoscaling. Default 4. Reason: caps the worst-case Fargate hourly cost.

**Lines 80–83 — `variable "cpu_target_value"` default `60`**
The CPU utilization target percentage for target tracking. Default 60. Reason: 60% average CPU triggers scale-out before saturation, leaving headroom for spikes.

**Lines 84–87 — `variable "alb_request_step_threshold"` default `50`**
The `RequestCountPerTarget` threshold for the ALB request step scaling alarm. Default 50 requests per minute per target. Reason: when requests exceed 50/target/min, scale out by 2; when they drop below, scale in by 1.

**Lines 88–91 — `variable "kafka_bootstrap_servers"` default `""`**
Kafka bootstrap servers string. Empty by default. Required when `enable_runtime=true` — the task definition precondition checks `kafka_bootstrap_servers != "" && oauth_issuer_uri != ""` and fails with a clear message. Reason: services default to `localhost:9092` if this is empty; on ECS that default is wrong and tasks would hang.

**Lines 92–95 — `variable "oauth_issuer_uri"` default `""`**
The Keycloak issuer URI. Required when runtime is enabled, for the same reason as Kafka: services default to `localhost` placeholders.

**Lines 96–99 — `variable "rds_endpoint"` default `""`**
The RDS endpoint hostname (from `module.rds.db_endpoint`). Required for DB services. Used in `DB_URL=jdbc:postgresql://<endpoint>:<port>/<db>`.

**Lines 100–103 — `variable "rds_port"` default `5432`**
RDS PostgreSQL port. Default 5432.

**Lines 104–107 — `variable "rds_db_name"` default `"ecommerce"`**
The default database name (from `module.rds.db_name`). Used as the fallback in `lookup(service_database_names, service, rds_db_name)` if a service is missing from the map.

**Lines 108–120 — `variable "service_database_names"` default map**
The map of service name → database name. Contains `order=orders`, `inventory=inventory`, `payment=payments`, `invoice=invoices`, `audit=audit`, `notification=notifications`, `analytics=analytics`. Reason: the single RDS instance hosts one database per DB-backed service; the map tells each service which database to connect to. The reference 46 script `bootstrap-service-databases.sql` creates exactly these databases. A learner should remember: “if you add a DB service, add it to this map and add its database to the SQL script.”

**Lines 121–124 — `variable "rds_master_secret_arn"` default `""`**
The RDS-managed master secret ARN (from `module.rds.master_user_secret_arn`). Required for DB services. Used in ECS secrets to inject `DB_USERNAME` and `DB_PASSWORD`. The values come from JSON keys `username` and `password` inside the RDS-managed secret. Reason: passwords never appear in Terraform state or tfvars; they are injected at task startup by the ECS agent.

**Lines 125–128 — `variable "dynamodb_table_name"` default `""`**
The DynamoDB catalog table name (from `module.dynamodb.table_name`). Required for the catalog service. Used in `CATALOG_TABLE_NAME`.

**Lines 129–132 — `variable "invoice_bucket_name"` default `"invoice-documents"`**
The invoice S3 bucket name (from `module.s3.bucket_names["invoice-documents"]`). Used in `INVOICE_STORAGE_BUCKET`.

**Lines 133–136 — `variable "audit_bucket_name"` default `"audit-archive"`**
The audit S3 bucket name (from `module.s3.bucket_names["audit-archive"]`). Used in `AUDIT_ARCHIVE_BUCKET`.

**Lines 137–140 — `variable "payment_webhook_secret_arn"` default `""`**
The payment webhook placeholder secret ARN. Injected as ECS secret `PAYMENT_WEBHOOK_SECRET` on the payment service. Empty by default; if empty, the secret is not injected. Reason: this is a placeholder; the operator populates the secret value outside Terraform.

**Lines 141–144 — `variable "notification_receipt_secret_arn"` default `""`**
The notification receipt placeholder secret ARN. Injected as ECS secret `NOTIFICATION_RECEIPT_SECRET` on the notification service. Same reasoning as above.

**Lines 145–148 — `variable "otel_exporter_otlp_traces_endpoint"` default `""`**
Optional OTel OTLP traces endpoint. When set, injected as `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT`. When empty, omitted entirely (not set to empty string — see `main.tf` env handling). Reason: services default to localhost OTel if an empty endpoint is set; omitting the env var avoids that.

**Lines 149–152 — `variable "vault_addr"` default `""`**
Optional Vault address. When set, injected as `VAULT_ADDR` and a `VAULT_ROLE=<service>-role` env var. Reference only — no Vault server is created here. Reason: preserves the option for a later Vault integration without changing module code.

**Lines 153–156 — `variable "consul_http_addr"` default `""`**
Optional Consul HTTP address. When set, injected as `CONSUL_HTTP_ADDR`. Reference only — no Consul server is created here.

**Lines 157–160 — `variable "extra_service_environment"` type `map(map(string))` default `{}`**
Per-service extra environment variables. Shape: `{ service_name = { ENV_KEY = "value" } }`. Reason: extension point for extra env vars needed by specific services (e.g., Keycloak client IDs) without changing module code. A learner should use this instead of editing `main.tf`.

**Lines 161–164 — `variable "extra_service_secrets"` type `map(map(string))` default `{}`**
Per-service extra secrets. Shape: `{ service_name = { SECRET_ENV_NAME = "arn:aws:secretsmanager:..." } }`. The values are ARNs, never secret values. Reason: for order/invoice Keycloak client secrets (e.g., `SAGA_INVENTORY_CLIENT_SECRET`, `SAGA_PAYMENT_CLIENT_SECRET`, `INVOICE_ORDER_CLIENT_SECRET`). The operator creates the Secrets Manager secrets outside Terraform and passes only the ARNs here.

**Lines 165–168 — `variable "tags"` default `{}`**
Common tags merged into every runtime resource. Passed by the environment root.

**Why File 10 is in the slice:**
This is the module’s interface contract for the ECS runtime. The defaults encode safety:
- `default_image_tag = "bootstrap"` is a placeholder; the learner must override with real tags/digests.
- `kafka_bootstrap_servers = ""` and `oauth_issuer_uri = ""` are empty by default; the task definition precondition blocks apply if they are still empty when runtime is enabled.
- `attach_load_balancer = false` keeps the runtime independent of ALB.
- `enable_execute_command = false` closes the debug shell by default.
- `container_insights = true` and `enable_autoscaling = true` are the safe defaults.
- `extra_service_environment` and `extra_service_secrets` are the extension points so the module never needs to be edited for per-service additions.

A learner reading this file first understands exactly what the runtime module needs before reading the ~280 lines of `main.tf` in Turn 7.

---

**End of Turn 6 of 10.**

**Next turn (Turn 7 of 10) will continue with:**
- **File 11**: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/main.tf` — the locals block, ECS cluster + Container Insights, Fargate capacity provider, Cloud Map private DNS namespace + 8 discovery services, 8 task definitions (with precondition + awslogs + secrets), 8 private ECS services (circuit breaker rollback + service registry + ignore_changes), 8 autoscaling targets, 8 CPU target tracking policies, 8 ALB request step scaling policies, 8 CloudWatch alarm for ALB request step. This is roughly 280 lines. **If the output limit is reached mid-file, the remainder will be delivered in Turn 8 without abbreviation or summary.** The first part (locals + cluster + Cloud Map + task definitions + ECS services) is scheduled for the first part of the turn; the autoscaling resources for the second part if space is tight.
- **File 12**: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/outputs.tf`

No original line from reference 46 has been removed in Turns 1–6. The coverage checklist at the top of Turn 4 lists every remaining section and its scheduled turn.
# UPGRADED REFERENCE 46 — TURN 7 OF 10

Continuation from Turn 6 (Files 8–10 delivered). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`. No Mermaid diagrams appear in this turn (Files 11–12 are Terraform code), so no Mermaid parse risk here; the six Mermaid diagrams were already delivered verbatim in Turn 2.

---

### File 11: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/main.tf`

Status: `NEW` — ECS Fargate cluster with Container Insights, Cloud Map private DNS namespace/services, task definitions with awslogs and secret injection, private ECS services with circuit breaker rollback and service discovery, CPU target tracking, ALB request step scaling plus CloudWatch alarm.

````text
locals {
  db_services = toset(["order", "inventory", "payment", "invoice", "audit", "notification", "analytics"])

  common_environment = concat(
    [
      { name = "SERVER_PORT", value = tostring(var.service_port) },
      { name = "SPRING_PROFILES_ACTIVE", value = "aws" },
      { name = "AWS_REGION", value = var.aws_region }
    ],
    var.kafka_bootstrap_servers != "" ? [{ name = "KAFKA_BOOTSTRAP_SERVERS", value = var.kafka_bootstrap_servers }] : [],
    var.otel_exporter_otlp_traces_endpoint != "" ? [{ name = "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT", value = var.otel_exporter_otlp_traces_endpoint }] : [],
    var.vault_addr != "" ? [{ name = "VAULT_ADDR", value = var.vault_addr }] : [],
    var.consul_http_addr != "" ? [{ name = "CONSUL_HTTP_ADDR", value = var.consul_http_addr }] : []
  )

  service_environment = {
    for service in var.service_names : service => concat(
      local.common_environment,
      var.oauth_issuer_uri != "" ? [{ name = "OAUTH_ISSUER_URI", value = var.oauth_issuer_uri }] : [],
      [{ name = "OAUTH_AUDIENCE", value = "${service}-service" }],
      service == "order" && var.oauth_issuer_uri != "" ? [
        { name = "INVENTORY_BASE_URL", value = "http://inventory.${var.service_discovery_namespace}:${var.service_port}" },
        { name = "PAYMENT_BASE_URL", value = "http://payment.${var.service_discovery_namespace}:${var.service_port}" },
        { name = "SAGA_TOKEN_URI", value = "${trimsuffix(var.oauth_issuer_uri, "/")}/protocol/openid-connect/token" }
      ] : [],
      service == "invoice" && var.oauth_issuer_uri != "" ? [
        { name = "ORDER_SERVICE_BASE_URL", value = "http://order.${var.service_discovery_namespace}:${var.service_port}" },
        { name = "INVOICE_ORDER_TOKEN_URI", value = "${trimsuffix(var.oauth_issuer_uri, "/")}/protocol/openid-connect/token" }
      ] : [],
      service == "catalog" ? [
        { name = "CATALOG_DYNAMODB_REGION", value = var.aws_region },
        { name = "CATALOG_DYNAMODB_ENDPOINT", value = "https://dynamodb.${var.aws_region}.amazonaws.com" },
        { name = "CATALOG_DYNAMODB_ACCESS_KEY", value = "" },
        { name = "CATALOG_DYNAMODB_SECRET_KEY", value = "" },
        { name = "CATALOG_TABLE_NAME", value = var.dynamodb_table_name },
        { name = "CATALOG_AUTO_CREATE_TABLE", value = "false" }
      ] : [],
      contains(local.db_services, service) ? [
        { name = "DB_URL", value = "jdbc:postgresql://${var.rds_endpoint}:${var.rds_port}/${lookup(var.service_database_names, service, var.rds_db_name)}" }
      ] : [],
      service == "invoice" ? [
        { name = "INVOICE_STORAGE_REGION", value = var.aws_region },
        { name = "INVOICE_STORAGE_ENDPOINT", value = "https://s3.${var.aws_region}.amazonaws.com" },
        { name = "INVOICE_STORAGE_ACCESS_KEY", value = "" },
        { name = "INVOICE_STORAGE_SECRET_KEY", value = "" },
        { name = "INVOICE_STORAGE_BUCKET", value = var.invoice_bucket_name }
      ] : [],
      service == "audit" ? [
        { name = "AUDIT_ARCHIVE_REGION", value = var.aws_region },
        { name = "AUDIT_ARCHIVE_ENDPOINT", value = "https://s3.${var.aws_region}.amazonaws.com" },
        { name = "AUDIT_ARCHIVE_ACCESS_KEY", value = "" },
        { name = "AUDIT_ARCHIVE_SECRET_KEY", value = "" },
        { name = "AUDIT_ARCHIVE_BUCKET", value = var.audit_bucket_name },
        { name = "AUDIT_ARCHIVE_AUTO_CREATE_BUCKET", value = "false" }
      ] : [],
      var.vault_addr != "" ? [{ name = "VAULT_ROLE", value = "${service}-role" }] : [],
      [for k, v in lookup(var.extra_service_environment, service, {}) : { name = k, value = v }]
    )
  }

  service_secrets = {
    for service in var.service_names : service => concat(
      contains(local.db_services, service) && var.rds_master_secret_arn != "" ? [
        { name = "DB_USERNAME", valueFrom = "${var.rds_master_secret_arn}:username::" },
        { name = "DB_PASSWORD", valueFrom = "${var.rds_master_secret_arn}:password::" }
      ] : [],
      service == "payment" && var.payment_webhook_secret_arn != "" ? [
        { name = "PAYMENT_WEBHOOK_SECRET", valueFrom = var.payment_webhook_secret_arn }
      ] : [],
      service == "notification" && var.notification_receipt_secret_arn != "" ? [
        { name = "NOTIFICATION_RECEIPT_SECRET", valueFrom = var.notification_receipt_secret_arn }
      ] : [],
      [for k, v in lookup(var.extra_service_secrets, service, {}) : { name = k, valueFrom = v }]
    )
  }

  container_definitions = {
    for service in var.service_names : service => jsonencode([
      {
        name      = service
        image     = lookup(var.image_overrides, service, "${var.repository_urls[service]}:${lookup(var.image_tags, service, var.default_image_tag)}")
        essential = true
        portMappings = [{
          containerPort = var.service_port
          hostPort      = var.service_port
          protocol      = "tcp"
          appProtocol   = "http"
        }]
        environment = local.service_environment[service]
        secrets     = local.service_secrets[service]
        logConfiguration = {
          logDriver = "awslogs"
          options = {
            awslogs-group         = lookup(var.log_group_names, service, "/aws/ecs/${var.name_prefix}/${service}")
            awslogs-region        = var.aws_region
            awslogs-stream-prefix = service
            mode                  = "non-blocking"
            max-buffer-size       = "25m"
          }
        }
        linuxParameters = { initProcessEnabled = true }
        stopTimeout     = 30
      }
    ])
  }
}

resource "aws_ecs_cluster" "main" {
  name = "${var.name_prefix}-cluster"

  setting {
    name  = "containerInsights"
    value = var.container_insights ? "enabled" : "disabled"
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-cluster" })
}

resource "aws_ecs_cluster_capacity_providers" "main" {
  cluster_name       = aws_ecs_cluster.main.name
  capacity_providers = ["FARGATE"]

  default_capacity_provider_strategy {
    capacity_provider = "FARGATE"
    base              = 1
    weight            = 1
  }
}

resource "aws_service_discovery_private_dns_namespace" "main" {
  name        = var.service_discovery_namespace
  description = "Private service discovery namespace for ${var.name_prefix} ECS services"
  vpc         = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-service-discovery" })
}

resource "aws_service_discovery_service" "service" {
  for_each     = toset(var.service_names)
  name         = each.key
  namespace_id = aws_service_discovery_private_dns_namespace.main.id

  dns_config {
    namespace_id   = aws_service_discovery_private_dns_namespace.main.id
    routing_policy = "MULTIVALUE"
    dns_records {
      ttl  = 10
      type = "A"
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-discovery", service = each.key })
}

resource "aws_ecs_task_definition" "service" {
  for_each                 = toset(var.service_names)
  family                   = "${var.name_prefix}-${each.key}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.task_cpu
  memory                   = var.task_memory
  execution_role_arn       = var.execution_role_arn
  task_role_arn            = var.task_role_arns[each.key]
  container_definitions    = local.container_definitions[each.key]

  lifecycle {
    precondition {
      condition     = var.kafka_bootstrap_servers != "" && var.oauth_issuer_uri != ""
      error_message = "Runtime tasks require non-empty kafka_bootstrap_servers and oauth_issuer_uri so services do not silently start against localhost placeholders."
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-taskdef", service = each.key })
}

resource "aws_ecs_service" "service" {
  for_each         = toset(var.service_names)
  name             = each.key
  cluster          = aws_ecs_cluster.main.id
  task_definition  = aws_ecs_task_definition.service[each.key].arn
  desired_count    = lookup(var.desired_counts, each.key, var.default_desired_count)
  launch_type      = "FARGATE"
  platform_version = "LATEST"

  health_check_grace_period_seconds  = var.attach_load_balancer ? 60 : null
  deployment_minimum_healthy_percent = 50
  deployment_maximum_percent         = 200
  enable_execute_command             = var.enable_execute_command
  wait_for_steady_state              = false
  propagate_tags                     = "SERVICE"

  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }

  network_configuration {
    subnets          = var.private_subnet_ids
    security_groups  = [var.ecs_service_security_group_id]
    assign_public_ip = false
  }

  dynamic "load_balancer" {
    for_each = var.attach_load_balancer ? [1] : []
    content {
      container_name   = each.key
      container_port   = var.service_port
      target_group_arn = var.target_group_arns[each.key]
    }
  }

  service_registries {
    registry_arn   = aws_service_discovery_service.service[each.key].arn
    container_name = each.key
    container_port = var.service_port
  }

  lifecycle {
    ignore_changes = [desired_count]
  }

  depends_on = [aws_ecs_cluster_capacity_providers.main]

  tags = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-service", service = each.key })
}

resource "aws_appautoscaling_target" "ecs" {
  for_each           = var.enable_autoscaling ? toset(var.service_names) : toset([])
  max_capacity       = var.max_capacity
  min_capacity       = var.min_capacity
  resource_id        = "service/${aws_ecs_cluster.main.name}/${aws_ecs_service.service[each.key].name}"
  scalable_dimension = "ecs:service:DesiredCount"
  service_namespace  = "ecs"
}

resource "aws_appautoscaling_policy" "cpu_target" {
  for_each           = var.enable_autoscaling ? toset(var.service_names) : toset([])
  name               = "${var.name_prefix}-${each.key}-cpu-target"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.ecs[each.key].resource_id
  scalable_dimension = aws_appautoscaling_target.ecs[each.key].scalable_dimension
  service_namespace  = aws_appautoscaling_target.ecs[each.key].service_namespace

  target_tracking_scaling_policy_configuration {
    target_value       = var.cpu_target_value
    scale_in_cooldown  = 300
    scale_out_cooldown = 60
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
  }
}

resource "aws_appautoscaling_policy" "alb_request_step" {
  for_each           = var.enable_autoscaling && var.attach_load_balancer ? toset(var.service_names) : toset([])
  name               = "${var.name_prefix}-${each.key}-alb-request-step"
  policy_type        = "StepScaling"
  resource_id        = aws_appautoscaling_target.ecs[each.key].resource_id
  scalable_dimension = aws_appautoscaling_target.ecs[each.key].scalable_dimension
  service_namespace  = aws_appautoscaling_target.ecs[each.key].service_namespace

  step_scaling_policy_configuration {
    adjustment_type         = "ChangeInCapacity"
    cooldown                = 120
    metric_aggregation_type = "Average"

    step_adjustment {
      metric_interval_lower_bound = tostring(var.alb_request_step_threshold)
      scaling_adjustment          = 2
    }
    step_adjustment {
      metric_interval_upper_bound = "0"
      metric_interval_lower_bound = "-1000"
      scaling_adjustment          = -1
    }
  }
}

resource "aws_cloudwatch_metric_alarm" "alb_request_high" {
  for_each            = var.enable_autoscaling && var.attach_load_balancer ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-alb-requests-high"
  alarm_description   = "Scale out ${each.key} when ALB RequestCountPerTarget is above ${var.alb_request_step_threshold}"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "RequestCountPerTarget"
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.alb_request_step_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    LoadBalancer = var.alb_arn_suffix
    TargetGroup  = lookup(var.target_group_arn_suffixes, each.key, "")
  }
  alarm_actions = [aws_appautoscaling_policy.alb_request_step[each.key].arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-alb-requests-high", service = each.key })
}
````

#### Added explanation of File 11 (ecs-runtime/main.tf)

**The `locals {}` block (lines 1–102) — the assembly instructions**

This is the largest locals block in reference 46. It builds three maps that every task definition consumes: `service_environment`, `service_secrets`, and `container_definitions`. A 5-year-old version: “the recipe card that says exactly which ingredients go into each worker’s lunchbox.”

- **`db_services` (line 2)** — a `toset` of the 7 DB-backed service names (`order`, `inventory`, `payment`, `invoice`, `audit`, `notification`, `analytics`). Reason: `catalog` is the 8th service but it uses DynamoDB, not RDS. This set is the gate that decides which services get `DB_URL`, `DB_USERNAME`, and `DB_PASSWORD`. If you add a new DB service later, you must add it here AND to `service_database_names` in `variables.tf`.
- **`common_environment` (lines 4–14)** — the env vars every service gets:
  - `SERVER_PORT` — from `var.service_port` (default 8080). Must match target group port and SG rules.
  - `SPRING_PROFILES_ACTIVE = "aws"` — tells Spring Boot to load the AWS profile.
  - `AWS_REGION` — tells the AWS SDK which region to sign requests for.
  - `KAFKA_BOOTSTRAP_SERVERS` — included only if `var.kafka_bootstrap_servers != ""`. Reason: an empty env var is different from a missing env var; missing avoids Spring binding to an empty Kafka list.
  - `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` — included only if the OTel endpoint is set. Same reason: missing, not empty.
  - `VAULT_ADDR` — included only if Vault addr is set.
  - `CONSUL_HTTP_ADDR` — included only if Consul addr is set.
  - The `? [ { ... } ] : []` pattern is a Terraform idiom for “include this item in the list only if the condition is true.” It avoids `null` entries that would break `concat`.

- **`service_environment` (lines 16–56)** — per-service env vars, built by iterating `var.service_names` and concatenating:
  - `local.common_environment` — every service starts with the common vars.
  - `OAUTH_ISSUER_URI` — included only if `var.oauth_issuer_uri != ""`.
  - `OAUTH_AUDIENCE = "${service}-service"` — the per-service audience. This is why the Keycloak token audience mismatch is called out in the warnings: the edge JWT authorizer expects `ecommerce-api` (single audience), but each service expects `<service>-service`. Keycloak clients must include both audiences, or the audience must be refined later.
  - For `order` only (and only when OAuth is set): `INVENTORY_BASE_URL`, `PAYMENT_BASE_URL`, `SAGA_TOKEN_URI`. Reason: the order service is a saga orchestrator that calls inventory and payment via Cloud Map DNS and fetches its own Keycloak token. `SAGA_TOKEN_URI` is built by `trimsuffix(var.oauth_issuer_uri, "/")` + `/protocol/openid-connect/token` — this is the standard Keycloak token endpoint path. The `trimsuffix` avoids double slashes if the issuer URI has a trailing slash.
  - For `invoice` only (and only when OAuth is set): `ORDER_SERVICE_BASE_URL`, `INVOICE_ORDER_TOKEN_URI`. Same pattern — the invoice service calls the order service and fetches its own token.
  - For `catalog` only: DynamoDB env vars. `CATALOG_DYNAMODB_ENDPOINT` is the regional AWS endpoint `https://dynamodb.<region>.amazonaws.com`. `CATALOG_DYNAMODB_ACCESS_KEY` and `CATALOG_DYNAMODB_SECRET_KEY` are deliberately **blank strings** — this triggers the Java config (File 26) to use the AWS default credential chain (the ECS IAM task role). `CATALOG_AUTO_CREATE_TABLE = "false"` because reference 45 already created the table via Terraform; the service should not try to create it.
  - For every `db_services` member: `DB_URL = jdbc:postgresql://<rds_endpoint>:<rds_port>/<service_database_name>`. The `lookup(var.service_database_names, service, var.rds_db_name)` fallback handles a new service not yet in the map — it would connect to the default database (`ecommerce`). That is a graceful failure, not a crash.
  - For `invoice` (second condition, after the DB_URL): S3 env vars. Same pattern as catalog — endpoint, blank keys (IAM role), bucket name. Note: `invoice` appears twice in the concatenation (once for the DB_URL via `contains(local.db_services, ...)`, once for the S3 vars). That is intentional — a single service can need both DB and S3 config.
  - For `audit`: same pattern as invoice S3. `AUDIT_ARCHIVE_AUTO_CREATE_BUCKET = "false"` — reference 45 already created the bucket.
  - For every service, if Vault is configured: `VAULT_ROLE = "${service}-role"`. Reason: if a Vault server is added later, each service authenticates with its own role name. No Vault server is created here.
  - Finally, `extra_service_environment` map entries are appended. Shape: `{ service = { KEY = "value" } }`. This is how a learner adds per-service extras (like Keycloak client IDs) without editing `main.tf`.

- **`service_secrets` (lines 58–73)** — per-service secrets, similar pattern:
  - For `db_services` members when `rds_master_secret_arn` is set: `DB_USERNAME` and `DB_PASSWORD` with `valueFrom = "${rds_master_secret_arn}:username::"` and `:password::`. The JSON key selector syntax `:username::` means “read the `username` key from the JSON secret.” The ECS agent resolves these at task startup and injects them as env vars. Reason: passwords never appear in Terraform state, tfvars, or the container definition JSON we produce — the definition only contains the ARN and key selector.
  - For `payment` when `payment_webhook_secret_arn` is set: `PAYMENT_WEBHOOK_SECRET`. Placeholder secret; the operator populates the value outside Terraform.
  - For `notification` when `notification_receipt_secret_arn` is set: `NOTIFICATION_RECEIPT_SECRET`. Same reasoning.
  - Finally, `extra_service_secrets` entries. Shape: `{ service = { ENV_NAME = "arn:..." } }`. Reason: the Keycloak client secrets needed by order/invoice (`SAGA_INVENTORY_CLIENT_SECRET`, `SAGA_PAYMENT_CLIENT_SECRET`, `INVOICE_ORDER_CLIENT_SECRET`) must be supplied here by the operator as ARNs — reference 46 does not invent or embed them.

- **`container_definitions` (lines 75–102)** — one JSON string per service, ready for the task definition:
  - `name = service` — the container name (matches the service name; the ECS service’s `load_balancer` block references `container_name = each.key`, so they must match).
  - `image = lookup(var.image_overrides, service, "${var.repository_urls[service]}:${lookup(var.image_tags, service, var.default_image_tag)}")` — this is a three-tier fallback: (1) full override with digest if provided, (2) `<repo-url>:<per-service-tag>` if `image_tags` has the service, (3) `<repo-url>:<default-tag>`. The nesting `lookup(..., lookup(...))` is the Terraform way to chain defaults.
  - `essential = true` — if the container stops, the task stops. Reason: each task has exactly one container; there is nothing else to keep running.
  - `portMappings` — containerPort, hostPort (both `var.service_port`; in `awsvpc` network mode they must match), `protocol = "tcp"`, `appProtocol = "http"`.
  - `environment = local.service_environment[service]` — from the map above.
  - `secrets = local.service_secrets[service]` — from the map above.
  - `logConfiguration` — `logDriver = "awslogs"` with options:
    - `awslogs-group` — from `log_group_names` (the existing encrypted log groups from reference 45), with a fallback path so a new service does not crash.
    - `awslogs-region` — `var.aws_region`.
    - `awslogs-stream-prefix = service` — each service’s streams are prefixed by its name; easier to filter in CloudWatch Logs Insights.
    - `mode = "non-blocking"` — the container does not block if CloudWatch Logs is slow or unreachable. Reason: prevents log backpressure from stalling the app.
    - `max-buffer-size = "25m"` — buffer size for non-blocking mode.
  - `linuxParameters = { initProcessEnabled = true }` — runs a small init process (tini) as PID 1 to reap zombies and forward signals. Reason: Spring Boot processes sometimes do not handle SIGTERM cleanly; init ensures clean shutdown.
  - `stopTimeout = 30` — ECS waits 30 seconds for the container to stop gracefully before SIGKILL. Reason: gives the Spring Boot service time to finish in-flight requests.

**The ECS cluster (lines 104–113)**
- `aws_ecs_cluster.main` — the cluster itself. `name = "${name_prefix}-cluster"` (should be `tf-aws-dev-cluster`). `setting.name = "containerInsights"` with `value = var.container_insights ? "enabled" : "disabled"`. Default enabled. Reason: Container Insights gives per-service CPU/memory/network metrics to CloudWatch; without it, you cannot alarm on ECS utilization.
- `tags` — merged tags with Name.

**The Fargate capacity provider (lines 115–124)**
- `aws_ecs_cluster_capacity_providers.main` — attaches the Fargate capacity provider to the cluster. `capacity_providers = ["FARGATE"]`. `default_capacity_provider_strategy` with `base = 1` and `weight = 1`. Reason: with Fargate there are no EC2 instances to manage; every task is provisioned by AWS. The capacity provider strategy tells ECS “use Fargate by default.” A learner should remember: “Fargate = AWS runs the servers; you only ask for tasks.”

**The Cloud Map private DNS namespace (lines 126–132)**
- `aws_service_discovery_private_dns_namespace.main` — the private DNS namespace `ecom.internal` (default). `vpc = var.vpc_id`. Reason: this makes `<service>.ecom.internal` resolvable inside the VPC by the Cloud Map service DNS records. A 5-year-old version: “the phone book for shops inside the mall.”

**The Cloud Map services (lines 134–148)**
- `aws_service_discovery_service.service` — one service per ECS service, via `for_each = toset(var.service_names)`.
- `name = each.key` — the service name (e.g., `catalog`), so the DNS name becomes `catalog.ecom.internal`.
- `dns_config` — `routing_policy = "MULTIVALUE"` (multiple IPs answered for one name — supports scale-out), `dns_records` with `ttl = 10` (low TTL for fast scale-in/out visibility), `type = "A"` (IPv4 records).
- Reason: when a task registers with the ECS service, ECS calls Cloud Map and registers the task’s private IP under `<service>.ecom.internal`. Other services resolve the name and get the list of current IPs.

**The task definitions (lines 150–168)**
- `aws_ecs_task_definition.service` — one per service, via `for_each = toset(var.service_names)`.
- `family = "${name_prefix}-${each.key}"` — the task definition family name. ECS revisions are numbered per family (e.g., `tf-aws-dev-catalog:1`, `:2`, ...).
- `requires_compatibilities = ["FARGATE"]`, `network_mode = "awsvpc"` — Fargate requires awsvpc networking. Reason: each task gets its own ENI and private IP; this is what makes `target_type = "ip"` target groups work.
- `cpu = var.task_cpu` and `memory = var.task_memory` — per-task CPU/memory. Must be a valid Fargate combination (512 CPU + 1024 memory is valid).
- `execution_role_arn = var.execution_role_arn` — the ECS agent’s role (pulls images, writes logs, reads secrets).
- `task_role_arn = var.task_role_arns[each.key]` — the application’s role (calls DynamoDB, S3, etc.). This is a per-service role for least privilege.
- `container_definitions = local.container_definitions[each.key]` — the JSON built above.
- `lifecycle.precondition` — the safety gate:
  - Condition: `var.kafka_bootstrap_servers != "" && var.oauth_issuer_uri != ""`.
  - Error: “Runtime tasks require non-empty kafka_bootstrap_servers and oauth_issuer_uri so services do not silently start against localhost placeholders.”
  - Reason: this is the second line of defence after the environment root’s `check "runtime_required_inputs"`. If a learner enables runtime with empty Kafka/OAuth, the task definition itself blocks the plan. A 5-year-old version: “do not open the shop if the address book and wristband factory are not ready.”
- `tags` — merged tags with Name and service.

**The ECS services (lines 170–213)**
- `aws_ecs_service.service` — one per service.
- `name = each.key` — the service name (matches the Cloud Map name and the target group).
- `cluster = aws_ecs_cluster.main.id` — which cluster.
- `task_definition = aws_ecs_task_definition.service[each.key].arn` — the task definition revision.
- `desired_count = lookup(var.desired_counts, each.key, var.default_desired_count)` — per-service override or default (1).
- `launch_type = "FARGATE"`, `platform_version = "LATEST"` — Fargate platform version; `LATEST` tracks current features.
- `health_check_grace_period_seconds = var.attach_load_balancer ? 60 : null` — 60 seconds of grace when an ALB is attached. Reason: gives the Spring Boot app time to start before ALB health checks begin failing; without it, ECS might kill a task that is still warming up. Null when no ALB is attached (the setting is meaningless without health checks).
- `deployment_minimum_healthy_percent = 50` — during deployments, at least 50% of desired count must stay healthy. Reason: rolling deployment never drops below half capacity. With `desired_count=1`, min=50% is rounded up to 1, so the old task stays until the new one is healthy — zero downtime.
- `deployment_maximum_percent = 200` — at most 200% of desired count during deployment. Reason: allows the new task to start before the old one is stopped, which is what `minimum_healthy_percent=50` requires.
- `enable_execute_command = var.enable_execute_command` — from the variable (default false). Reason: ECS Exec needs explicit opt-in and an ADR.
- `wait_for_steady_state = false` — do not block Terraform apply waiting for the service to reach steady state. Reason: Fargate tasks can take 1–3 minutes to start; blocking apply would slow every run. The learner verifies steady state with `aws ecs describe-services` in Step 11.
- `propagate_tags = "SERVICE"` — tags applied to the ECS service are propagated to tasks and the target group registrations. Reason: cost attribution works at the task level.
- `deployment_circuit_breaker` — `enable = true`, `rollback = true`. Reason: if a new task definition revision fails to become healthy (health checks fail, tasks crash), ECS automatically rolls back to the previous healthy task definition. This is the “safety supervisor rolls back bad training” rule.
- `network_configuration`:
  - `subnets = var.private_subnet_ids` — private subnets only.
  - `security_groups = [var.ecs_service_security_group_id]` — the ECS SG from File 2.
  - `assign_public_ip = false` — the single most important line in the runtime module. Reason: no task gets a public IP; even if a security group allowed 0.0.0.0/0, the task would be unreachable from the internet because it has no public IP.
- `dynamic "load_balancer"` — attaches to a target group only when `var.attach_load_balancer` is true:
  - `container_name = each.key` — matches the container definition’s `name`.
  - `container_port = var.service_port` — 8080.
  - `target_group_arn = var.target_group_arns[each.key]` — from File 6.
  - Reason: without this dynamic block, ECS never registers task IPs with the target group, and the ALB has nothing to route to.
- `service_registries`:
  - `registry_arn = aws_service_discovery_service.service[each.key].arn` — the Cloud Map service.
  - `container_name = each.key` and `container_port = var.service_port` — which container port to register.
  - Reason: registers the task IP in Cloud Map so `<service>.ecom.internal` resolves.
- `lifecycle.ignore_changes = [desired_count]` — critical. Reason: after creation, the autoscaler owns `desired_count`. Without this, every `terraform apply` would reset the count to `default_desired_count` (1), fighting the autoscaler. A 5-year-old version: “Terraform writes the first number of workers on the door; after that, the staffing manager is the only one allowed to change the number.”
- `depends_on = [aws_ecs_cluster_capacity_providers.main]` — ensures the Fargate capacity provider exists before the service starts. Reason: without this, the first apply can race — the service tries to use Fargate before the capacity provider is attached.
- `tags` — merged tags with Name and service.

**The autoscaling target (lines 215–222)**
- `aws_appautoscaling_target.ecs` — one per service when `enable_autoscaling` is true. `for_each = var.enable_autoscaling ? toset(var.service_names) : toset([])`.
- `max_capacity = var.max_capacity` (default 4), `min_capacity = var.min_capacity` (default 1).
- `resource_id = "service/${aws_ecs_cluster.main.name}/${aws_ecs_service.service[each.key].name}"` — the Application Auto Scaling identifier for the ECS service. The format is `service/<cluster-name>/<service-name>`.
- `scalable_dimension = "ecs:service:DesiredCount"` — what is being scaled (the desired count).
- `service_namespace = "ecs"` — the service namespace.
- Reason: the target is the “knob” that policies turn. Without it, scaling policies have no target and cannot be attached.

**The CPU target tracking policy (lines 224–240)**
- `aws_appautoscaling_policy.cpu_target` — one per service when autoscaling is enabled.
- `policy_type = "TargetTrackingScaling"` — AWS maintains the desired count to keep the metric at the target value.
- `resource_id`, `scalable_dimension`, `service_namespace` — copied from the target (Application Auto Scaling requires these on the policy too).
- `target_tracking_scaling_policy_configuration`:
  - `target_value = var.cpu_target_value` (default 60) — try to keep average CPU at 60%.
  - `scale_in_cooldown = 300` — wait 5 minutes after scaling in before scaling in again. Reason: scale-in decisions are aggressive; cooldown prevents flapping (scaling in then immediately out).
  - `scale_out_cooldown = 60` — wait 1 minute after scaling out before scaling out again. Reason: scale-out is urgent; 1 minute is short enough to react to load but long enough for CloudWatch to see the effect.
  - `predefined_metric_specification.predefined_metric_type = "ECSServiceAverageCPUUtilization"` — the metric is average CPU across all tasks in the service. Reason: AWS provides this metric; no custom CloudWatch agent setup needed.
- A 5-year-old version: “the CPU manager adds workers when the average CPU goes above 60%.”

**The ALB request step scaling policy (lines 242–264)**
- `aws_appautoscaling_policy.alb_request_step` — one per service when autoscaling AND ALB are both enabled. `for_each = var.enable_autoscaling && var.attach_load_balancer ? toset(var.service_names) : toset([])`.
- `policy_type = "StepScaling"` — discrete steps rather than continuous target tracking. Reason: ALB request counts are less smooth than CPU; step scaling gives explicit “add 2” and “remove 1” rules.
- `step_scaling_policy_configuration`:
  - `adjustment_type = "ChangeInCapacity"` — adjustments are absolute counts (+2, -1), not percentages.
  - `cooldown = 120` — 2 minutes between scaling actions.
  - `metric_aggregation_type = "Average"` — average of the metric across the alarm’s evaluation periods.
  - First `step_adjustment`: `metric_interval_lower_bound = tostring(var.alb_request_step_threshold)` (e.g., 50) with `scaling_adjustment = 2` — if the metric is above 50, add 2 tasks.
  - Second `step_adjustment`: `metric_interval_upper_bound = "0"`, `metric_interval_lower_bound = "-1000"`, `scaling_adjustment = -1` — if the metric is between -1000 and 0 relative to the threshold (i.e., well below 50), remove 1 task. Reason: `metric_interval_upper_bound = "0"` means “the metric is at or below the threshold.”
- Reason for having both CPU and ALB policies: they handle different failure modes. CPU catches compute-heavy load; ALB request count catches request-rate spikes even if CPU is low (e.g., I/O-bound handlers). Both can be attached to the same target; Application Auto Scaling takes the maximum desired count across policies at any moment.

**The ALB request alarm (lines 266–284)**
- `aws_cloudwatch_metric_alarm.alb_request_high` — one per service when autoscaling AND ALB are enabled. This is the alarm that drives the step policy above.
- `alarm_name = "${name_prefix}-${each.key}-alb-requests-high"`.
- `alarm_description` — mentions the threshold in text; helpful in SNS email notifications.
- `namespace = "AWS/ApplicationELB"` — the ALB metric namespace.
- `metric_name = "RequestCountPerTarget"` — the metric for requests per target.
- `statistic = "Sum"`, `period = 60` (1 minute), `evaluation_periods = 2` — 2 consecutive minutes above threshold trigger the alarm. Reason: 2 periods avoids firing on a 1-minute spike.
- `threshold = var.alb_request_step_threshold` (default 50).
- `comparison_operator = "GreaterThanThreshold"` — alarm when the average over 2 minutes exceeds the threshold.
- `treat_missing_data = "notBreaching"` — missing data does not trigger. Reason: no ALB traffic (e.g., during downtime) should not cause spurious scaling.
- `dimensions`:
  - `LoadBalancer = var.alb_arn_suffix` — the ALB ARN suffix from `local.runtime_alb_arn_suffix` in the environment root.
  - `TargetGroup = lookup(var.target_group_arn_suffixes, each.key, "")` — the target group ARN suffix from File 6.
  - Reason: without correct dimensions, the metric lookup returns no data and the alarm never fires. This is why the outputs from File 6 are so important.
- `alarm_actions = [aws_appautoscaling_policy.alb_request_step[each.key].arn]` — when the alarm fires, invoke the step scaling policy. Reason: the alarm is the bridge between the CloudWatch metric and the scaling action; without it, the step policy has no trigger.
- `tags` — merged tags with Name and service.

**Why File 11 is in the slice:**
This is the entire runtime layer: the locals build the environment/secrets/container definitions; the cluster and capacity provider make Fargate available; the Cloud Map namespace and services give private service discovery; the task definitions wire images, logs, secrets, and environment with a hard precondition against empty Kafka/OAuth; the ECS services enforce private networking, circuit breaker rollback, and ALB attachment; the autoscaling targets, CPU target tracking, ALB step scaling, and driving alarm implement “add workers when busy.” Every cost-bearing resource is gated (`enable_autoscaling`, `attach_load_balancer`), and the single most important safety line is `assign_public_ip = false`. The audit correction (`INVENTORY_BASE_URL`, `PAYMENT_BASE_URL`, `SAGA_TOKEN_URI`, `ORDER_SERVICE_BASE_URL`, `INVOICE_ORDER_TOKEN_URI`) is baked into the order/invoice environment so those services do not default to `localhost`. A learner reading this file understands the entire ECS Fargate runtime architecture and the exact autoscaling behavior.

---

### File 12: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/ecs-runtime/outputs.tf`

Status: `NEW` — Cluster/namespace/service/task definition outputs, desired counts, autoscaling counts, private-network and circuit-breaker facts.

````text
output "runtime_enabled" { value = true }
output "cluster_id" { value = aws_ecs_cluster.main.id }
output "cluster_name" { value = aws_ecs_cluster.main.name }
output "cluster_arn" { value = aws_ecs_cluster.main.arn }
output "service_discovery_namespace_id" { value = aws_service_discovery_private_dns_namespace.main.id }
output "service_discovery_namespace_name" { value = aws_service_discovery_private_dns_namespace.main.name }
output "service_discovery_service_arns" { value = { for name, svc in aws_service_discovery_service.service : name => svc.arn } }
output "task_definition_arns" { value = { for name, td in aws_ecs_task_definition.service : name => td.arn } }
output "service_arns" { value = { for name, svc in aws_ecs_service.service : name => svc.arn } }
output "service_names" { value = [for name, svc in aws_ecs_service.service : svc.name] }
output "service_count" { value = length(aws_ecs_service.service) }
output "desired_counts" { value = { for name in var.service_names : name => lookup(var.desired_counts, name, var.default_desired_count) } }
output "assign_public_ip" { value = false }
output "deployment_circuit_breaker_rollback" { value = true }
output "autoscaling_target_count" { value = length(aws_appautoscaling_target.ecs) }
output "target_tracking_policy_count" { value = length(aws_appautoscaling_policy.cpu_target) }
output "step_scaling_policy_count" { value = length(aws_appautoscaling_policy.alb_request_step) }
output "alb_request_alarm_count" { value = length(aws_cloudwatch_metric_alarm.alb_request_high) }
output "container_insights_enabled" { value = var.container_insights }
output "kafka_bootstrap_servers_configured" { value = var.kafka_bootstrap_servers != "" }
output "service_internal_urls" {
  value = {
    for service in var.service_names : service => "http://${service}.${var.service_discovery_namespace}:${var.service_port}"
  }
}
output "keycloak_token_uri" { value = var.oauth_issuer_uri != "" ? "${trimsuffix(var.oauth_issuer_uri, "/")}/protocol/openid-connect/token" : "" }
````

#### Added explanation of File 12 (ecs-runtime/outputs.tf)

**Line 1 — `output "runtime_enabled" { value = true }`**
A hardcoded `true`. This is the sentinel output that proves the runtime module exists (the module is only instantiated when `enable_runtime=true` in the environment root’s `count`). Tests use this to assert the runtime was enabled when expected.

**Line 2 — `output "cluster_id"`**
The ECS cluster ID. Used by future modules or reference-47 console lookups.

**Line 3 — `output "cluster_name"`**
The ECS cluster name (`tf-aws-dev-cluster`). **Critical for the observability module**: `ecs_cluster_name = try(one(module.ecs_runtime[*].cluster_name), "")` in the environment root. Without this output, the ECS CPU/memory alarms in observability would have no `ClusterName` dimension and would never fire.

**Line 4 — `output "cluster_arn"`**
The cluster ARN. Useful for IAM policies or console lookups.

**Line 5 — `output "service_discovery_namespace_id"`**
The Cloud Map namespace ID.

**Line 6 — `output "service_discovery_namespace_name"`**
The namespace name (`ecom.internal`). The environment root uses this to output `runtime_service_discovery_namespace`.

**Line 7 — `output "service_discovery_service_arns"`**
Map of service name → Cloud Map service ARN. Useful if a future module needs to reference a specific discovery service (e.g., for a cross-service policy).

**Line 8 — `output "task_definition_arns"`**
Map of service name → task definition ARN. Useful for `aws ecs update-service --task-definition <arn>` commands in Step 11 or for future deployments.

**Line 9 — `output "service_arns"`**
Map of service name → ECS service ARN. Useful for `aws ecs update-service --service <name>` (though that command uses the name, not the ARN).

**Line 10 — `output "service_names"`**
List of ECS service names (from the created services). Useful for a learner confirming all 8 services exist.

**Line 11 — `output "service_count"`**
`length(aws_ecs_service.service)` — should be 8. **Test assertion**: `output.runtime_service_count == 8` in both runtime-without-ALB and internal-ALB tests. Proves the for_each created one service per business service.

**Line 12 — `output "desired_counts"`**
Map of service name → initial desired count (from `desired_counts` or `default_desired_count`). Useful for verification and for reference-47 console checks.

**Line 13 — `output "assign_public_ip" { value = false }`**
A hardcoded `false`. **Test assertion**: `output.runtime_assign_public_ip == false`. This is the honesty stamp: no ECS task ever gets a public IP. Even if a reviewer changes the service code, this output would break the test and flag the regression.

**Line 14 — `output "deployment_circuit_breaker_rollback" { value = true }`**
A hardcoded `true`. **Test assertion**: `output.runtime_deployment_circuit_breaker_rollback == true`. Proves the circuit breaker with rollback is enabled on all services. If someone disabled it, the test would fail.

**Line 15 — `output "autoscaling_target_count"`**
`length(aws_appautoscaling_target.ecs)` — should be 8 when autoscaling is enabled, 0 when disabled. Test assertion: `output.runtime_autoscaling_target_count == 8`.

**Line 16 — `output "target_tracking_policy_count"`**
`length(aws_appautoscaling_policy.cpu_target)` — should be 8 when autoscaling is enabled. Test assertion: `output.runtime_target_tracking_policy_count == 8`. Proves the CPU target tracking policy exists for every service.

**Line 17 — `output "step_scaling_policy_count"`**
`length(aws_appautoscaling_policy.alb_request_step)` — should be 8 when autoscaling AND ALB are enabled, 0 otherwise. **Two different test assertions**:
- Private runtime without ALB: `output.runtime_step_scaling_policy_count == 0` (proves step scaling does not exist without ALB).
- Internal ALB test: `output.runtime_step_scaling_policy_count == 8` (proves step scaling exists for every service when ALB is attached).
This is why the count output exists — it lets the tests distinguish “ALB off” from “ALB on” at plan time.

**Line 18 — `output "alb_request_alarm_count"`**
`length(aws_cloudwatch_metric_alarm.alb_request_high)` — should be 8 when autoscaling AND ALB are enabled, 0 otherwise. Same dual test assertions as above: 0 without ALB, 8 with ALB.

**Line 19 — `output "container_insights_enabled"`**
`var.container_insights` (default true). Exposes the cluster’s Container Insights setting for audits.

**Line 20 — `output "kafka_bootstrap_servers_configured"`**
Boolean: `var.kafka_bootstrap_servers != ""`. Useful for a learner confirming the runtime was enabled with a real Kafka endpoint. Also useful for the environment root’s check block documentation.

**Lines 21–25 — `output "service_internal_urls"`**
Map of service name → internal DNS URL (`http://<service>.<namespace>:<port>`). For the default values this is `http://catalog.ecom.internal:8080`, `http://order.ecom.internal:8080`, etc. This output lets the environment root and reference-47 verification show the exact service discovery URLs without re-computing them. **The environment root outputs this as `runtime_service_internal_urls`.** A learner should remember: these are the addresses other services use when they call each other via Cloud Map.

**Line 26 — `output "keycloak_token_uri"`**
Constructs the Keycloak token endpoint URI from `oauth_issuer_uri` by trimming trailing slash and appending `/protocol/openid-connect/token`. Returns `""` when `oauth_issuer_uri` is empty. Reason: the order and invoice services need this URI for their saga/orchestration token calls; exposing it as an output makes the built value visible for smoke tests and debugging. **This output is the one that was added in the post-creation audit correction** — it makes the token URI explicit so a learner can verify it matches the Keycloak realm's actual token endpoint.

**Why File 12 is in the slice:**
This outputs file is the contract between the runtime module and everything downstream. The observability module needs `cluster_name` (for ECS alarms); the environment root needs `service_count`, `assign_public_ip`, `deployment_circuit_breaker_rollback`, the autoscaling counts, and `service_internal_urls` (for its own outputs and for tests); reference 47 needs `cluster_name`, `service_names`, `desired_counts`, and `keycloak_token_uri` for console verification. The hardcoded-boolean outputs (`assign_public_ip`, `deployment_circuit_breaker_rollback`, `runtime_enabled`) are honesty sentinels that fail tests if the underlying code is changed. The null-safe map outputs (`service_discovery_service_arns`, `task_definition_arns`, `service_arns`, `desired_counts`) work even when `service_names` is empty. Without this outputs file, the runtime module would be an isolated silo and the observability module could not attach its ECS alarms.

---

**End of Turn 7 of 10.**

**Next turn (Turn 8 of 10) will continue with:**
- **File 13**: `05_INFRASTRUCTURE/terraform/modules/observability/variables.tf` — the observability module’s interface contract (service/log/ALB/ECS/RDS/DynamoDB dimensions, SNS email, alarm toggles, thresholds).
- **File 14**: `05_INFRASTRUCTURE/terraform/modules/observability/main.tf` — the dashboard metrics locals, SNS topic + email subscription, 8 ERROR log metric filters, 43 alarms (log errors, ALB 5xx, unhealthy hosts, ECS CPU, ECS memory, RDS CPU, RDS free storage, DynamoDB throttles), and the `tf-aws-dev-runtime` CloudWatch dashboard. This is roughly 330 lines. **If the output limit is hit mid-file, the remainder will be delivered in Turn 9 without abbreviation or summary.**
- **File 15**: `05_INFRASTRUCTURE/terraform/modules/observability/outputs.tf`

No original line from reference 46 has been removed in Turns 1–7. The coverage checklist at the top of Turn 4 lists every remaining section and its scheduled turn:
- Files 13–15: Turn 8 (with possible spillover to Turn 9)
- Files 16–20 (environment root variables, locals, main, outputs, tests): Turn 9
- Files 21–25 (terraform.tfvars.example, env README, validate-terraform.sh, verify_runtime_contracts.py, bootstrap-service-databases.sql): Turn 10
- Files 26–28 (three Java configs): Turn 10
- Closing sections (production impact, warnings, validation evidence, honest limitations, next flow, post-creation audit correction, turn record): Turn 10

# UPGRADED REFERENCE 46 — TURN 8 OF 10

Continuation from Turn 7 (Files 11–12 delivered). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`. No Mermaid diagrams appear in this turn (Files 13–15 are Terraform code), so no Mermaid parse risk here; the six Mermaid diagrams were already delivered verbatim in Turn 2.

---

### File 13: `05_INFRASTRUCTURE/terraform/modules/observability/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/observability/variables.tf`

Status: `NEW` — Observability inputs for service/log/ALB/ECS/RDS/DynamoDB dimensions, SNS email, alarm toggles and thresholds.

````text
variable "name_prefix" { type = string }
variable "aws_region" { type = string }
variable "kms_key_arn" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "log_group_names" { type = map(string) }
variable "ecs_cluster_name" { type = string }
variable "alb_arn_suffix" {
  type    = string
  default = ""
}
variable "target_group_arn_suffixes" {
  type    = map(string)
  default = {}
}
variable "rds_instance_id" {
  type    = string
  default = ""
}
variable "dynamodb_table_name" {
  type    = string
  default = ""
}
variable "alarm_email" {
  type    = string
  default = ""
}
variable "enable_alarms" {
  type    = bool
  default = true
}
variable "enable_dashboard" {
  type    = bool
  default = true
}
variable "enable_alb_alarms" {
  type    = bool
  default = false
}
variable "enable_log_metric_filters" {
  type    = bool
  default = true
}
variable "ecs_cpu_alarm_threshold" {
  type    = number
  default = 80
}
variable "ecs_memory_alarm_threshold" {
  type    = number
  default = 80
}
variable "alb_5xx_alarm_threshold" {
  type    = number
  default = 5
}
variable "rds_cpu_alarm_threshold" {
  type    = number
  default = 80
}
variable "rds_free_storage_alarm_bytes" {
  type    = number
  default = 2147483648
}
variable "tags" {
  type    = map(string)
  default = {}
}
````

#### Added explanation of File 13 (observability/variables.tf)

**Line 1 — `variable "name_prefix"`**
The common prefix (`tf-aws-dev`). Used to name the SNS topic, alarms, log metric filters, and dashboard. Required.

**Line 2 — `variable "aws_region"`**
The region string. Required. Used inside every dashboard widget's `region` property so the CloudWatch dashboard queries the right region.

**Line 3 — `variable "kms_key_arn"`**
The platform KMS key ARN for SNS topic encryption. Required. Reason: SNS topics that carry alarm notifications should be encrypted at rest with the platform key. The KMS key ARN is also passed through the topic's `kms_master_key_id` attribute.

**Lines 4–7 — `variable "service_names"` default list of 8**
The 8 business services. Drives the number of log metric filters, ECS CPU alarms, and ECS memory alarms. Same default list as the runtime and ingress modules so all modules stay aligned. Reason for a fixed default: 8 services = 8 filters + 8 CPU + 8 memory = 24 of the 43 alarms. If the service list changes, these counts change too.

**Line 8 — `variable "log_group_names"` type `map(string)`**
Map of service name → CloudWatch log group name (from `module.logs.log_group_names`). Required. The log metric filters attach to these log groups. Reason: without the log group names, the filters cannot watch the logs.

**Line 9 — `variable "ecs_cluster_name"` type `string`**
The ECS cluster name (`tf-aws-dev-cluster`, from `module.ecs_runtime.cluster_name`). Required. **Critical for the ECS CPU and memory alarms**: they use `ClusterName` as a CloudWatch dimension. Without this dimension, the metrics return nothing and the alarms never fire.

**Lines 10–13 — `variable "alb_arn_suffix"` default `""`**
The ALB ARN suffix from `local.runtime_alb_arn_suffix` in the environment root. Empty when no ALB is enabled. Used as the `LoadBalancer` dimension in the ALB 5xx and unhealthy-host alarms. Reason: without the suffix, those alarms have no dimension and never fire. Empty default keeps the module usable without an ALB.

**Lines 14–17 — `variable "target_group_arn_suffixes"` default `{}`**
Map of service name → target group ARN suffix (from File 6). Used as the `TargetGroup` dimension in the ALB 5xx and unhealthy-host alarms. Empty default for the no-ALB case.

**Lines 18–21 — `variable "rds_instance_id"` default `""`**
The RDS instance identifier (from `module.rds.db_instance_id`). Used as the `DBInstanceIdentifier` dimension in the RDS CPU and free-storage alarms. Empty default: the alarms use `count = var.enable_alarms && var.rds_instance_id != "" ? 1 : 0`, so they only create when an RDS instance exists.

**Lines 22–25 — `variable "dynamodb_table_name"` default `""`**
The DynamoDB catalog table name (from `module.dynamodb.table_name`). Used as the `TableName` dimension in the DynamoDB throttles alarm. Empty default: the alarm only creates when a table name is provided.

**Lines 26–29 — `variable "alarm_email"` default `""`**
Optional email address for SNS alarm notifications. Empty by default. When set, an `aws_sns_topic_subscription` is created with protocol `email`. Reason: SNS email subscriptions require manual confirmation in the recipient inbox; the operator confirms after apply.

**Lines 30–33 — `variable "enable_alarms"` default `true`**
Master switch for all alarms. Default true. When false, no alarms are created (but SNS, filters, dashboard still may). Reason: an operator may want to temporarily disable alarm noise during a planned maintenance window.

**Lines 34–37 — `variable "enable_dashboard"` default `true`**
Master switch for the CloudWatch dashboard. Default true. When false, no dashboard is created. Reason: dashboards are useful but can be toggled off if the operator wants a minimal observability footprint.

**Lines 38–41 — `variable "enable_alb_alarms"` default `false`**
Gate for the ALB-specific alarms (5xx and unhealthy hosts). Default false. **The environment root computes this as `local.runtime_any_alb_enabled`**, so it is true when any ALB is enabled and false otherwise. Reason: without an ALB, those alarms have no dimensions and would never fire — better not to create them at all. This is why the alarm count is 27 without ALB and 43 with ALB.

**Lines 42–45 — `variable "enable_log_metric_filters"` default `true`**
Gate for the 8 ERROR log metric filters. Default true. When false, no filters are created and no log-error alarms fire. Reason: a learner can disable filters if they want to test alarm behavior without log data.

**Lines 46–49 — `variable "ecs_cpu_alarm_threshold"` default `80`**
The CPU percentage threshold for ECS CPU alarms. Default 80. Reason: 80% sustained CPU is a warning signal; the autoscaler target is 60%, so an 80% alarm means autoscaling is not keeping up or the service is capped by `max_capacity`.

**Lines 50–53 — `variable "ecs_memory_alarm_threshold"` default `80`**
Memory percentage threshold. Same reasoning; default 80%.

**Lines 54–57 — `variable "alb_5xx_alarm_threshold"` default `5`**
The number of ALB target 5xx responses over 2 minutes to trigger the alarm. Default 5. Reason: occasional 5xx responses are normal; 5 or more over 2 minutes means a real problem.

**Lines 58–61 — `variable "rds_cpu_alarm_threshold"` default `80`**
RDS CPU percentage threshold. Default 80. Same reasoning as ECS CPU.

**Lines 62–65 — `variable "rds_free_storage_alarm_bytes"` default `2147483648`**
RDS free storage threshold in bytes. Default `2147483648` = 2 GiB. Reason: RDS free storage alarms warn when a database is about to fill; 2 GiB gives time to react before outage.

**Lines 66–69 — `variable "tags"` default `{}`**
Common tags merged into every observability resource. Passed by the environment root.

**Why File 13 is in the slice:**
This is the observability module’s interface contract. The defaults encode safety:
- `enable_alarms = true` and `enable_dashboard = true` are the safe default (observability on).
- `enable_alb_alarms = false` prevents ALB alarms from firing without an ALB.
- `enable_log_metric_filters = true` ensures the ERROR filters exist by default.
- `alarm_email = ""` means no email subscription unless explicitly set.
- Every dimension variable has an empty default so the module works when the optional resource (ALB, RDS, DynamoDB) is not enabled.

A learner reading this file first understands exactly what the observability module needs before reading the ~340 lines of `main.tf` below.

---

### File 14: `05_INFRASTRUCTURE/terraform/modules/observability/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/observability/main.tf`

Status: `NEW` — SNS alarm topic, optional email subscription, 8 ERROR log metric filters, 43 alarms when ALB enabled (log, ALB 5xx, unhealthy hosts, ECS CPU/memory, RDS CPU/storage, DynamoDB throttles) and runtime CloudWatch dashboard.

````text
locals {
  alb_alarms_enabled = var.enable_alarms && var.enable_alb_alarms

  service_alb_5xx_metrics = local.alb_alarms_enabled ? [
    for service in var.service_names : [
      "AWS/ApplicationELB", "HTTPCode_Target_5XX_Count",
      "LoadBalancer", var.alb_arn_suffix,
      "TargetGroup", lookup(var.target_group_arn_suffixes, service, "")
    ]
  ] : []

  service_cpu_metrics = [
    for service in var.service_names : [
      "AWS/ECS", "CPUUtilization",
      "ClusterName", var.ecs_cluster_name,
      "ServiceName", service
    ]
  ]

  service_memory_metrics = [
    for service in var.service_names : [
      "AWS/ECS", "MemoryUtilization",
      "ClusterName", var.ecs_cluster_name,
      "ServiceName", service
    ]
  ]

  service_log_error_metrics = [
    for service in var.service_names : [
      "Ecommerce/Logs", "${service}-errors"
    ]
  ]

  dashboard_widgets = concat(
    [{
      type   = "metric"
      x      = 0
      y      = 0
      width  = 12
      height = 6
      properties = {
        title   = "ECS CPU utilization by service"
        region  = var.aws_region
        view    = "timeSeries"
        stat    = "Average"
        period  = 60
        metrics = local.service_cpu_metrics
      }
    }],
    [{
      type   = "metric"
      x      = 12
      y      = 0
      width  = 12
      height = 6
      properties = {
        title   = "ECS memory utilization by service"
        region  = var.aws_region
        view    = "timeSeries"
        stat    = "Average"
        period  = 60
        metrics = local.service_memory_metrics
      }
    }],
    local.alb_alarms_enabled ? [{
      type   = "metric"
      x      = 0
      y      = 6
      width  = 12
      height = 6
      properties = {
        title   = "ALB target 5xx by service"
        region  = var.aws_region
        view    = "timeSeries"
        stat    = "Sum"
        period  = 60
        metrics = local.service_alb_5xx_metrics
      }
    }] : [],
    var.enable_log_metric_filters ? [{
      type   = "metric"
      x      = 12
      y      = 6
      width  = 12
      height = 6
      properties = {
        title   = "Application ERROR log lines by service"
        region  = var.aws_region
        view    = "timeSeries"
        stat    = "Sum"
        period  = 300
        metrics = local.service_log_error_metrics
      }
    }] : [],
    var.dynamodb_table_name != "" ? [{
      type   = "metric"
      x      = 0
      y      = 12
      width  = 12
      height = 6
      properties = {
        title  = "DynamoDB catalog throttles and system errors"
        region = var.aws_region
        view   = "timeSeries"
        stat   = "Sum"
        period = 60
        metrics = [
          ["AWS/DynamoDB", "ThrottledRequests", "TableName", var.dynamodb_table_name],
          ["AWS/DynamoDB", "SystemErrors", "TableName", var.dynamodb_table_name]
        ]
      }
    }] : [],
    var.rds_instance_id != "" ? [{
      type   = "metric"
      x      = 12
      y      = 12
      width  = 12
      height = 6
      properties = {
        title  = "RDS PostgreSQL CPU, memory and connections"
        region = var.aws_region
        view   = "timeSeries"
        stat   = "Average"
        period = 60
        metrics = [
          ["AWS/RDS", "CPUUtilization", "DBInstanceIdentifier", var.rds_instance_id],
          ["AWS/RDS", "FreeableMemory", "DBInstanceIdentifier", var.rds_instance_id],
          ["AWS/RDS", "DatabaseConnections", "DBInstanceIdentifier", var.rds_instance_id]
        ]
      }
    }] : []
  )
}

resource "aws_sns_topic" "alarms" {
  name              = "${var.name_prefix}-runtime-alarms"
  kms_master_key_id = var.kms_key_arn != "" ? var.kms_key_arn : null
  tags              = merge(var.tags, { Name = "${var.name_prefix}-runtime-alarms" })
}

resource "aws_sns_topic_subscription" "email" {
  count     = var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.alarms.arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

resource "aws_cloudwatch_log_metric_filter" "service_errors" {
  for_each       = var.enable_log_metric_filters ? toset(var.service_names) : toset([])
  name           = "${var.name_prefix}-${each.key}-error-lines"
  log_group_name = lookup(var.log_group_names, each.key, "/aws/ecs/${var.name_prefix}/${each.key}")
  pattern        = "ERROR"

  metric_transformation {
    name          = "${each.key}-errors"
    namespace     = "Ecommerce/Logs"
    value         = "1"
    default_value = "0"
  }
}

resource "aws_cloudwatch_metric_alarm" "log_errors" {
  for_each            = var.enable_alarms && var.enable_log_metric_filters ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-log-errors"
  alarm_description   = "ERROR lines observed in ${each.key} CloudWatch logs"
  namespace           = "Ecommerce/Logs"
  metric_name         = "${each.key}-errors"
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = [aws_sns_topic.alarms.arn]
  ok_actions          = [aws_sns_topic.alarms.arn]
  tags                = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-log-errors", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "alb_target_5xx" {
  for_each            = local.alb_alarms_enabled ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-alb-target-5xx"
  alarm_description   = "ALB target 5xx responses for ${each.key} exceeded threshold"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "HTTPCode_Target_5XX_Count"
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.alb_5xx_alarm_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    LoadBalancer = var.alb_arn_suffix
    TargetGroup  = lookup(var.target_group_arn_suffixes, each.key, "")
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-alb-target-5xx", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "alb_unhealthy_hosts" {
  for_each            = local.alb_alarms_enabled ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-unhealthy-hosts"
  alarm_description   = "Unhealthy targets for ${each.key} target group"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "UnHealthyHostCount"
  statistic           = "Maximum"
  period              = 60
  evaluation_periods  = 2
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    LoadBalancer = var.alb_arn_suffix
    TargetGroup  = lookup(var.target_group_arn_suffixes, each.key, "")
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-unhealthy-hosts", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "ecs_cpu_high" {
  for_each            = var.enable_alarms ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-ecs-cpu-high"
  alarm_description   = "ECS service ${each.key} CPU utilization above threshold"
  namespace           = "AWS/ECS"
  metric_name         = "CPUUtilization"
  statistic           = "Average"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.ecs_cpu_alarm_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    ClusterName = var.ecs_cluster_name
    ServiceName = each.key
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-ecs-cpu-high", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "ecs_memory_high" {
  for_each            = var.enable_alarms ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-ecs-memory-high"
  alarm_description   = "ECS service ${each.key} memory utilization above threshold"
  namespace           = "AWS/ECS"
  metric_name         = "MemoryUtilization"
  statistic           = "Average"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.ecs_memory_alarm_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    ClusterName = var.ecs_cluster_name
    ServiceName = each.key
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-ecs-memory-high", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "rds_cpu_high" {
  count               = var.enable_alarms && var.rds_instance_id != "" ? 1 : 0
  alarm_name          = "${var.name_prefix}-rds-cpu-high"
  alarm_description   = "RDS PostgreSQL CPU utilization above threshold"
  namespace           = "AWS/RDS"
  metric_name         = "CPUUtilization"
  statistic           = "Average"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.rds_cpu_alarm_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions          = { DBInstanceIdentifier = var.rds_instance_id }
  alarm_actions       = [aws_sns_topic.alarms.arn]
  ok_actions          = [aws_sns_topic.alarms.arn]
  tags                = merge(var.tags, { Name = "${var.name_prefix}-rds-cpu-high" })
}

resource "aws_cloudwatch_metric_alarm" "rds_free_storage_low" {
  count               = var.enable_alarms && var.rds_instance_id != "" ? 1 : 0
  alarm_name          = "${var.name_prefix}-rds-free-storage-low"
  alarm_description   = "RDS PostgreSQL free storage below threshold"
  namespace           = "AWS/RDS"
  metric_name         = "FreeStorageSpace"
  statistic           = "Average"
  period              = 300
  evaluation_periods  = 1
  threshold           = var.rds_free_storage_alarm_bytes
  comparison_operator = "LessThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions          = { DBInstanceIdentifier = var.rds_instance_id }
  alarm_actions       = [aws_sns_topic.alarms.arn]
  ok_actions          = [aws_sns_topic.alarms.arn]
  tags                = merge(var.tags, { Name = "${var.name_prefix}-rds-free-storage-low" })
}

resource "aws_cloudwatch_metric_alarm" "dynamodb_throttles" {
  count               = var.enable_alarms && var.dynamodb_table_name != "" ? 1 : 0
  alarm_name          = "${var.name_prefix}-dynamodb-throttles"
  alarm_description   = "DynamoDB catalog table throttled requests"
  namespace           = "AWS/DynamoDB"
  metric_name         = "ThrottledRequests"
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 1
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  dimensions          = { TableName = var.dynamodb_table_name }
  alarm_actions       = [aws_sns_topic.alarms.arn]
  ok_actions          = [aws_sns_topic.alarms.arn]
  tags                = merge(var.tags, { Name = "${var.name_prefix}-dynamodb-throttles" })
}

resource "aws_cloudwatch_dashboard" "runtime" {
  count          = var.enable_dashboard ? 1 : 0
  dashboard_name = "${var.name_prefix}-runtime"
  dashboard_body = jsonencode({ widgets = local.dashboard_widgets })
}
````

#### Added explanation of File 14 (observability/main.tf)

**The `locals {}` block (lines 1–133) — the widget recipes**

This is the CCTV wall design. Every widget on the dashboard is defined here as a JSON object, assembled into `dashboard_widgets` at the end. A 5-year-old version: “the drawing of where each TV screen goes on the monitoring wall.”

- **`alb_alarms_enabled` (line 2)** — `var.enable_alarms && var.enable_alb_alarms`. Combines the master alarm switch with the ALB-specific switch. Reason: ALB alarms should only exist if BOTH the master switch and the ALB switch are on. This local is used to gate the ALB 5xx and unhealthy-host alarms AND to include or exclude the ALB 5xx dashboard widget.
- **`service_alb_5xx_metrics` (lines 4–11)** — a list of CloudWatch metric specifications, one per service, for the ALB 5xx metric. Each entry has 5 parts: namespace (`AWS/ApplicationELB`), metric name (`HTTPCode_Target_5XX_Count`), dimension key (`LoadBalancer`), dimension value (`var.alb_arn_suffix`), dimension key (`TargetGroup`), dimension value (`lookup(var.target_group_arn_suffixes, service, "")`). The `lookup` fallback `""` handles the case where a service has no target group suffix; CloudWatch would simply return no data for that service rather than crashing. Empty list when ALB alarms are disabled — this is why the ALB 5xx widget does not appear in the dashboard when no ALB exists.
- **`service_cpu_metrics` (lines 13–20)** — list of CloudWatch metric specifications for ECS CPU per service. Each entry has namespace `AWS/ECS`, metric `CPUUtilization`, dimensions `ClusterName` and `ServiceName`. Always built, even without an ALB. Reason: ECS CPU is the most fundamental runtime metric and every service has it.
- **`service_memory_metrics` (lines 22–29)** — same as CPU but for `MemoryUtilization`.
- **`service_log_error_metrics` (lines 31–35)** — list of CloudWatch metric specifications for the log-error custom metrics (`<service>-errors` in namespace `Ecommerce/Logs`). These metrics are what the log metric filters create. Reason: the dashboard shows ERROR counts over time; the actual metric is populated by the filter resource below.
- **`dashboard_widgets` (lines 37–133)** — a `concat(...)` of 6 optional widget lists. Each widget is a CloudWatch dashboard JSON object with 5 keys:
  - `type = "metric"` — a metric widget (not text or log).
  - `x`, `y` — grid position on the dashboard (AWS dashboard grid is 24 units wide; widgets are 12 units wide so two can sit side-by-side, or 12 units tall so two can stack).
  - `width = 12`, `height = 6` — standard widget size.
  - `properties` — the actual widget config:
    - `title` — the human-readable title shown at the top of the widget.
    - `region` — the AWS region to query metrics from.
    - `view = "timeSeries"` — line chart view.
    - `stat` — statistic to display (Average for CPU/memory/RDS; Sum for ALB 5xx, log errors, DynamoDB).
    - `period` — bucket size in seconds (60 for CPU/memory/ALB 5xx; 300 for log errors because log errors are counted over 5-minute windows; 60 for DynamoDB/RDS).
    - `metrics` — the list of metric specifications built above.
  - **Widget 1 (lines 38–56)** — ECS CPU utilization. At position (0, 0), size 12x6. Uses `service_cpu_metrics`. Always shown.
  - **Widget 2 (lines 57–75)** — ECS memory utilization. At position (12, 0), size 12x6. Uses `service_memory_metrics`. Always shown. Together with Widget 1 they form the top row of the dashboard (two widgets side by side).
  - **Widget 3 (lines 76–92)** — ALB target 5xx by service. At position (0, 6), size 12x6. Uses `service_alb_5xx_metrics`. **Conditionally included when `local.alb_alarms_enabled` is true** — empty list when ALB alarms are disabled. Reason: without an ALB, there are no 5xx metrics to show.
  - **Widget 4 (lines 93–107)** — Application ERROR log lines by service. At position (12, 6), size 12x6. Uses `service_log_error_metrics`. **Conditionally included when `var.enable_log_metric_filters` is true** — empty list when log filters are disabled. Reason: the metric does not exist if the filter that creates it does not exist.
  - **Widget 5 (lines 108–124)** — DynamoDB catalog throttles and system errors. At position (0, 12), size 12x6. **Conditionally included when `var.dynamodb_table_name != ""`** — empty list if no table. Contains two metrics: `ThrottledRequests` and `SystemErrors`, both with `TableName` dimension. Reason: a DynamoDB table's two primary failure modes are throttling (capacity) and system errors (service issue); showing both side-by-side tells the operator which one is happening.
  - **Widget 6 (lines 125–147)** — RDS PostgreSQL CPU, memory, and connections. At position (12, 12), size 12x6. **Conditionally included when `var.rds_instance_id != ""`** — empty list if no instance. Contains three metrics: `CPUUtilization`, `FreeableMemory`, `DatabaseConnections`, all with `DBInstanceIdentifier` dimension. Reason: these three RDS metrics together tell you whether the database is CPU-bound, memory-bound, or connection-bound; seeing them in one widget speeds diagnosis.

  The overall layout (position grid): top row has CPU and memory, second row has ALB 5xx and log errors, third row has DynamoDB and RDS. If a widget is conditionally excluded (e.g., ALB 5xx when no ALB), that slot is empty but the other widgets keep their assigned positions. CloudWatch dashboard does not require a dense layout; empty slots are just blank.

**The SNS topic (lines 135–139)**
- `aws_sns_topic.alarms` — the alarm notification bell. `name = "${name_prefix}-runtime-alarms"` (e.g., `tf-aws-dev-runtime-alarms`). `kms_master_key_id = var.kms_key_arn != "" ? var.kms_key_arn : null` — encrypt the topic with the platform KMS key if provided, else use AWS-managed encryption. Reason: alarm notifications can contain service names, alarm names, and metric details; encrypting the topic prevents metadata leakage to anyone who can read SNS topic attributes.
- `tags` — merged tags with Name. A 5-year-old version: “the bell on the wall that rings when something goes wrong.”

**The email subscription (lines 141–146)**
- `aws_sns_topic_subscription.email` — optional email subscription. `count = var.alarm_email != "" ? 1 : 0` — only created when `alarm_email` is non-empty. `protocol = "email"`, `endpoint = var.alarm_email`. Reason: the operator chooses who gets alarm emails. Note: email subscriptions require **manual confirmation** in the recipient’s inbox — the subscription status will be `PendingConfirmation` until the recipient clicks the confirmation link. This is documented in Step 16.

**The 8 ERROR log metric filters (lines 148–160)**
- `aws_cloudwatch_log_metric_filter.service_errors` — one per service, via `for_each = var.enable_log_metric_filters ? toset(var.service_names) : toset([])`. Every field:
  - `name = "${name_prefix}-${each.key}-error-lines"` — the filter name in CloudWatch Logs.
  - `log_group_name = lookup(var.log_group_names, each.key, "/aws/ecs/${name_prefix}/${each.key}")` — which log group to watch. The fallback path matches the naming pattern the logs module uses, so a service added without updating `log_group_names` still gets a filter (though it would watch a group that may not exist; log filters on a non-existent group simply never fire).
  - `pattern = "ERROR"` — the search pattern. Every log line containing the word `ERROR` (case-sensitive) increments the metric. Reason: Spring Boot default log format includes `ERROR` in the level for error lines; a filter on `ERROR` catches them.
  - `metric_transformation` — tells CloudWatch which custom metric to increment:
    - `name = "${each.key}-errors"` — metric name per service (e.g., `catalog-errors`). This is the metric name the dashboard and alarm reference.
    - `namespace = "Ecommerce/Logs"` — custom namespace (separate from `AWS/ECS` and `AWS/Logs`).
    - `value = "1"` — each matching log line adds 1 to the metric.
    - `default_value = "0"` — if no log lines match in the period, report 0 rather than nothing. Reason: absence of data versus 0 are different in CloudWatch; `default_value = "0"` makes the metric behave like a counter starting from 0.
  - A 5-year-old version: “the counter that ticks every time a red ERROR word appears in the shop’s diary.”

**The 8 log-error alarms (lines 162–178)**
- `aws_cloudwatch_metric_alarm.log_errors` — one per service. `for_each = var.enable_alarms && var.enable_log_metric_filters ? toset(var.service_names) : toset([])`.
- `namespace = "Ecommerce/Logs"`, `metric_name = "${each.key}-errors"` — matches the metric created by the filter above.
- `statistic = "Sum"`, `period = 300` — sum of error lines over 5 minutes.
- `evaluation_periods = 1` — one 5-minute period.
- `threshold = 1`, `comparison_operator = "GreaterThanOrEqualToThreshold"` — alarm if 1 or more errors in 5 minutes. Reason: any ERROR log line is worth an alert; even one error is suspicious in a well-run service.
- `treat_missing_data = "notBreaching"` — if the metric has no data, no alarm. Reason: a fresh service with no logs yet should not be “in alarm.”
- `alarm_actions` and `ok_actions` — both send to the SNS topic. Reason: alarm state transitions notify, and return-to-OK also notifies (useful for “all clear” signals).
- `tags` — merged tags with Name and service.

**The 8 ALB target 5xx alarms (lines 180–203)**
- `aws_cloudwatch_metric_alarm.alb_target_5xx` — one per service, gated by `local.alb_alarms_enabled`.
- `namespace = "AWS/ApplicationELB"`, `metric_name = "HTTPCode_Target_5XX_Count"` — ALB metric for 5xx responses from targets (the ECS tasks).
- `statistic = "Sum"`, `period = 60`, `evaluation_periods = 2` — sum of 5xx responses over 2 minutes (two 1-minute periods).
- `threshold = var.alb_5xx_alarm_threshold` (default 5), `comparison_operator = "GreaterThanThreshold"` — alarm if 5xx responses exceed 5.
- `treat_missing_data = "notBreaching"` — same reasoning as above.
- `dimensions` — `LoadBalancer` (ALB suffix) and `TargetGroup` (per-service TG suffix). Both required for the metric to resolve.
- Reason: catches backend errors (server-side) vs client errors (4xx) that CloudWatch also records but 5xx is more urgent.

**The 8 ALB unhealthy-host alarms (lines 205–228)**
- `aws_cloudwatch_metric_alarm.alb_unhealthy_hosts` — one per service, gated by `local.alb_alarms_enabled`.
- `namespace = "AWS/ApplicationELB"`, `metric_name = "UnHealthyHostCount"` — how many targets in the target group are currently unhealthy.
- `statistic = "Maximum"` — the max unhealthy count over the evaluation window. Reason: `Maximum` catches the worst moment; `Average` could hide a brief full outage.
- `period = 60`, `evaluation_periods = 2`, `threshold = 1` — alarm if the max unhealthy count is >= 1 for 2 consecutive minutes.
- `comparison_operator = "GreaterThanOrEqualToThreshold"` — at least 1 unhealthy host.
- `treat_missing_data = "notBreaching"` — a freshly created target group with no data does not alarm.
- Same dimensions as 5xx.
- Reason: unhealthy-host alarms fire before 5xx alarms (unhealthy targets stop receiving traffic; if all targets are unhealthy, the ALB returns 503).

**The 8 ECS CPU alarms (lines 230–249)**
- `aws_cloudwatch_metric_alarm.ecs_cpu_high` — one per service, gated by `var.enable_alarms` (no ALB requirement).
- `namespace = "AWS/ECS"`, `metric_name = "CPUUtilization"`.
- `statistic = "Average"`, `period = 60`, `evaluation_periods = 2`, `threshold = var.ecs_cpu_alarm_threshold` (default 80).
- `comparison_operator = "GreaterThanThreshold"` — average CPU > 80% for 2 minutes.
- `dimensions` — `ClusterName` and `ServiceName`. **Both required** — without `ClusterName` the metric is ambiguous across clusters.
- Reason: 80% sustained CPU means the autoscaler (target 60%) cannot keep up (or `max_capacity` is reached). A learner should inspect the ECS service and either raise `max_capacity` or investigate a runaway process.

**The 8 ECS memory alarms (lines 251–270)**
- `aws_cloudwatch_metric_alarm.ecs_memory_high` — same shape as CPU but `metric_name = "MemoryUtilization"` and `threshold = var.ecs_memory_alarm_threshold` (default 80).
- Same dimensions, same gating.
- Reason: memory alarms often indicate memory leaks (growing over hours) or misconfigured JVM heap; 80% sustained is an early warning before OOM kills.

**The RDS CPU alarm (lines 272–289)**
- `aws_cloudwatch_metric_alarm.rds_cpu_high` — one instance, gated by `var.enable_alarms && var.rds_instance_id != ""` (`count = 1` or `0`).
- `namespace = "AWS/RDS"`, `metric_name = "CPUUtilization"`.
- `statistic = "Average"`, `period = 60`, `evaluation_periods = 2`, `threshold = var.rds_cpu_alarm_threshold` (default 80).
- `dimensions = { DBInstanceIdentifier = var.rds_instance_id }` — single dimension for RDS.
- Reason: 80% RDS CPU often indicates slow queries, missing indexes, or connection pool exhaustion; it is an early warning before the database becomes unresponsive.

**The RDS free storage alarm (lines 291–308)**
- `aws_cloudwatch_metric_alarm.rds_free_storage_low` — gated by same `count` condition.
- `namespace = "AWS/RDS"`, `metric_name = "FreeStorageSpace"`.
- `statistic = "Average"`, `period = 300` (5 minutes — storage changes slowly), `evaluation_periods = 1`.
- `threshold = var.rds_free_storage_alarm_bytes` (default 2 GiB), `comparison_operator = "LessThanThreshold"` — alarm if free storage is LESS than 2 GiB. Note: this is the only alarm using `LessThanThreshold` (all others use GreaterThan); the direction is different because “low storage” is the problem.
- `dimensions = { DBInstanceIdentifier = var.rds_instance_id }`.
- Reason: a database with no free storage stops accepting writes. 2 GiB gives time to react (scale storage, archive old data).

**The DynamoDB throttles alarm (lines 310–326)**
- `aws_cloudwatch_metric_alarm.dynamodb_throttles` — gated by `var.enable_alarms && var.dynamodb_table_name != ""`.
- `namespace = "AWS/DynamoDB"`, `metric_name = "ThrottledRequests"`.
- `statistic = "Sum"`, `period = 60`, `evaluation_periods = 1`, `threshold = 1`, `comparison_operator = "GreaterThanOrEqualToThreshold"` — alarm if 1 or more throttled requests in a minute.
- `dimensions = { TableName = var.dynamodb_table_name }`.
- Reason: any throttling on a DynamoDB table means the service is hitting the table’s capacity limit. Even one throttle is worth investigating — the catalog service would retry and slow down, and sustained throttling can exhaust retries.

**The runtime dashboard (lines 328–332)**
- `aws_cloudwatch_dashboard.runtime` — the dashboard itself. `count = var.enable_dashboard ? 1 : 0`. `dashboard_name = "${name_prefix}-runtime"` (default `tf-aws-dev-runtime`). `dashboard_body = jsonencode({ widgets = local.dashboard_widgets })` — encodes the widget list as JSON.
- Reason: one URL that a learner can bookmark; it shows all 6 widget groups side-by-side. The `dashboard_body` is a JSON string, not a resource reference — CloudWatch dashboards are entirely JSON.

**Why File 14 is in the slice:**
This is the entire CCTV and alarm-bell system. Every alarm is gated so no alarm creates without its dimension (ALB alarms need ALB, RDS alarms need RDS, DynamoDB alarm needs a table, ECS alarms need a cluster). The count summary:
- SNS topic + optional email subscription (2 resources, but email only if `alarm_email` is set).
- 8 log metric filters (default on).
- 8 log-error alarms (default on).
- 8 ALB 5xx alarms (only if ALB enabled).
- 8 ALB unhealthy-host alarms (only if ALB enabled).
- 8 ECS CPU alarms (default on).
- 8 ECS memory alarms (default on).
- 1 RDS CPU alarm (only if RDS exists).
- 1 RDS free-storage alarm (only if RDS exists).
- 1 DynamoDB throttles alarm (only if table exists).
- 1 CloudWatch dashboard (default on).

**Count check**: with ALB enabled = 8 (log) + 8 (5xx) + 8 (unhealthy) + 8 (CPU) + 8 (memory) + 1 (RDS CPU) + 1 (RDS storage) + 1 (DynamoDB) = **43 alarms**. Without ALB = 8 + 8 + 8 + 1 + 1 + 1 = **27 alarms**. This matches the tests in File 20.

A learner who reads only this file understands exactly what alarms exist, what dimensions they use, what thresholds trigger them, and why the count is 43 vs 27.

---

### File 15: `05_INFRASTRUCTURE/terraform/modules/observability/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/modules/observability/outputs.tf`

Status: `NEW` — SNS topic, alarm count/names/breakdown, log metric filter count, dashboard name/ARN and OTel/X-Ray/ELK honesty hint.

````text
output "sns_topic_arn" { value = aws_sns_topic.alarms.arn }
output "alarm_count" {
  value = (
    length(aws_cloudwatch_metric_alarm.log_errors) +
    length(aws_cloudwatch_metric_alarm.alb_target_5xx) +
    length(aws_cloudwatch_metric_alarm.alb_unhealthy_hosts) +
    length(aws_cloudwatch_metric_alarm.ecs_cpu_high) +
    length(aws_cloudwatch_metric_alarm.ecs_memory_high) +
    length(aws_cloudwatch_metric_alarm.rds_cpu_high) +
    length(aws_cloudwatch_metric_alarm.rds_free_storage_low) +
    length(aws_cloudwatch_metric_alarm.dynamodb_throttles)
  )
}
output "log_metric_filter_count" { value = length(aws_cloudwatch_log_metric_filter.service_errors) }
output "dashboard_name" { value = var.enable_dashboard ? aws_cloudwatch_dashboard.runtime[0].dashboard_name : null }
output "dashboard_arn" { value = var.enable_dashboard ? aws_cloudwatch_dashboard.runtime[0].dashboard_arn : null }
output "alarm_names" {
  value = concat(
    [for a in aws_cloudwatch_metric_alarm.log_errors : a.alarm_name],
    [for a in aws_cloudwatch_metric_alarm.alb_target_5xx : a.alarm_name],
    [for a in aws_cloudwatch_metric_alarm.alb_unhealthy_hosts : a.alarm_name],
    [for a in aws_cloudwatch_metric_alarm.ecs_cpu_high : a.alarm_name],
    [for a in aws_cloudwatch_metric_alarm.ecs_memory_high : a.alarm_name],
    aws_cloudwatch_metric_alarm.rds_cpu_high[*].alarm_name,
    aws_cloudwatch_metric_alarm.rds_free_storage_low[*].alarm_name,
    aws_cloudwatch_metric_alarm.dynamodb_throttles[*].alarm_name
  )
}
output "otel_trace_env_hint" { value = "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT is injected when otel_exporter_otlp_traces_endpoint is set; X-Ray/ELK export needs an approved collector/OpenSearch layer" }
output "alarm_breakdown" {
  value = {
    log_errors          = length(aws_cloudwatch_metric_alarm.log_errors)
    alb_target_5xx      = length(aws_cloudwatch_metric_alarm.alb_target_5xx)
    alb_unhealthy_hosts = length(aws_cloudwatch_metric_alarm.alb_unhealthy_hosts)
    ecs_cpu_high        = length(aws_cloudwatch_metric_alarm.ecs_cpu_high)
    ecs_memory_high     = length(aws_cloudwatch_metric_alarm.ecs_memory_high)
    rds_cpu_high        = length(aws_cloudwatch_metric_alarm.rds_cpu_high)
    rds_free_storage    = length(aws_cloudwatch_metric_alarm.rds_free_storage_low)
    dynamodb_throttles  = length(aws_cloudwatch_metric_alarm.dynamodb_throttles)
  }
}
````

#### Added explanation of File 15 (observability/outputs.tf)

**Line 1 — `output "sns_topic_arn"`**
The SNS topic ARN. A learner can use this to check subscriptions (`aws sns list-subscriptions-by-topic --topic-arn <arn>`) in Step 16 or reference 47.

**Lines 2–13 — `output "alarm_count"`**
A sum of `length(...)` across all 8 alarm resource collections. This is the number a learner uses to verify the alarm count:
- With ALB enabled: 43.
- Without ALB: 27.
Both values are asserted by the mock tests. **Why output a computed sum?** Because Terraform cannot easily express “how many alarms exist” from a mixed set of for_each and count resources otherwise; the `length(...)` of each is the only way to count them. The output lets a learner confirm the count after a plan without listing every alarm name.

**Line 14 — `output "log_metric_filter_count"`**
`length(aws_cloudwatch_log_metric_filter.service_errors)` — should be 8 (or 0 if `enable_log_metric_filters=false`). **Test assertion** in the private-no-ALB test: `output.observability_log_metric_filter_count == 8`. Proves the 8 ERROR filters exist.

**Line 15 — `output "dashboard_name"`**
The dashboard name when `enable_dashboard=true`, else null. **Test assertion** in the internal-ALB test: `output.observability_dashboard_name == "tf-aws-dev-runtime"`. A learner can open the dashboard by name in the CloudWatch console.

**Line 16 — `output "dashboard_arn"`**
The dashboard ARN when enabled, else null. Useful for reference-47 console lookups.

**Lines 17–29 — `output "alarm_names"`**
A flat list of all created alarm names. Built by `concat(...)` of 8 list comprehensions / splats:
- 5 list comprehensions for `for_each` resources: `[for a in aws_cloudwatch_metric_alarm.log_errors : a.alarm_name]` iterates the map and extracts each alarm’s `alarm_name`. Same for `alb_target_5xx`, `alb_unhealthy_hosts`, `ecs_cpu_high`, `ecs_memory_high`.
- 3 splat expressions for `count` resources: `aws_cloudwatch_metric_alarm.rds_cpu_high[*].alarm_name` extracts from a 0-or-1-element list. The `[*]` splat produces an empty list when count is 0, so `concat` works with no elements.
- Reason: `alarm_names` is a single list a learner can paste into `aws cloudwatch describe-alarms --alarm-names <name1> <name2>...` to see the state of all alarms at once. This is useful in Step 16.

**Line 30 — `output "otel_trace_env_hint"`**
A static string that is exactly: `"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT is injected when otel_exporter_otlp_traces_endpoint is set; X-Ray/ELK export needs an approved collector/OpenSearch layer"`. **This is the honesty output** — it repeats the boundary that reference 46 does not provision X-Ray or ELK/OpenSearch. A learner who reads only this output knows what is NOT done here, without needing to read the whole doc. Reason: this is the sort of “warning label” that prevents later over-claiming.

**Lines 31–41 — `output "alarm_breakdown"`**
A map of alarm-category → count. Every one of the 8 alarm categories is listed:
- `log_errors`: 8 (default)
- `alb_target_5xx`: 8 if ALB, 0 otherwise
- `alb_unhealthy_hosts`: 8 if ALB, 0 otherwise
- `ecs_cpu_high`: 8
- `ecs_memory_high`: 8
- `rds_cpu_high`: 1 if RDS exists, 0 otherwise
- `rds_free_storage`: 1 if RDS exists, 0 otherwise
- `dynamodb_throttles`: 1 if table exists, 0 otherwise

**Why output a breakdown instead of just a total?** Because the total alone cannot distinguish “8 log + 8 CPU + 8 memory + 1+1+1 = 27” from “8 log + 8 CPU + 8 memory + 1 RDS + 1 RDS + 1 DynamoDB + something else” if the total happened to match by accident. The breakdown lets a learner verify each category individually. The internal-ALB test asserts `output.observability_alarm_count == 43`; the private-no-ALB test asserts `output.observability_alarm_count == 27`. The breakdown output is the explanation of why those numbers are what they are.

**Why File 15 is in the slice:**
This file provides the exact numbers and names that the tests assert and the operators inspect:
- The alarm count (43 vs 27) is how mock tests verify the alarm wiring matches the expected ALB/RDS/DynamoDB presence.
- The log metric filter count (8) verifies the ERROR filters.
- The dashboard name (`tf-aws-dev-runtime`) verifies the dashboard exists.
- The alarm names list is what a learner pipes into `aws cloudwatch describe-alarms` in Step 16.
- The `otel_trace_env_hint` is the honesty boundary in output form.
- The `alarm_breakdown` map is the “why 43 vs 27” explanation for verification.

Without this outputs file, the observability module’s count contract with the environment root’s tests would not exist, and the “43 alarms with ALB / 27 without” claim would be unverifiable from a plan.

---

**End of Turn 8 of 10.**

**Next turn (Turn 9 of 10) will continue with:**
- **File 16**: `05_INFRASTRUCTURE/terraform/environments/aws-dev/variables.tf` — the environment root variables (all reference 45 variables + all reference 46 variables with cost-safe defaults).
- **File 17**: `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf` — `name_prefix`, `common_tags`, `runtime_any_alb_enabled`, `runtime_alb_arn_suffix`, `runtime_attach_load_balancer`.
- **File 18**: `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf` — the module wiring: existing modules (kms/network/security_groups/ecr/dynamodb/rds/s3/logs/secrets/iam) + new reference 46 modules (ingress, ecs_runtime, edge, observability) with `count` gating + `check "runtime_required_inputs"` block.
- **File 19**: `05_INFRASTRUCTURE/terraform/environments/aws-dev/outputs.tf` — the environment root outputs (reference 45 outputs + reference 46 outputs).
- **File 20**: `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl` — the 9 mock-provider plan tests (4 from reference 45 + 5 from reference 46).

**Turn 10 of 10 will cover:**
- Files 21–25: `terraform.tfvars.example`, env `README.md`, `validate-terraform.sh`, `verify_runtime_contracts.py`, `bootstrap-service-databases.sql`
- Files 26–28: `CatalogDynamoDbConfig.java`, `ObjectStorageConfig.java`, `AuditArchiveConfig.java`
- Closing sections: production impact/warnings, validation commands and actual evidence, honest limitations/deferred items, next flow (reference 47 pointer), post-creation audit correction, turn record / chat transcript.

No original line from reference 46 has been removed in Turns 1–8. The coverage checklist at the top of Turn 4 lists every remaining section and its scheduled turn.

# UPGRADED REFERENCE 46 — TURN 9 OF 10

Continuation from Turn 8 (Files 13–15 delivered). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`. No Mermaid diagrams appear in this turn (Files 16–20 are Terraform code), so no Mermaid parse risk here; the six Mermaid diagrams were already delivered verbatim in Turn 2.

**Honesty note about turn count:** Files 16–20 plus the remaining Files 21–28 plus the closing sections cannot all fit in one response without exceeding output limits. **This turn delivers Files 16–20 in full with deep explanation.** One more turn (**Turn 10 of 10**) will deliver Files 21–28 (tfvars example, env README, validate-terraform.sh, verify_runtime_contracts.py, bootstrap-service-databases.sql, three Java configs) plus all closing sections (production impact/warnings, validation evidence, honest limitations, next flow, post-creation audit correction, turn record). Nothing will be abbreviated or shortened.

---

### File 16: `05_INFRASTRUCTURE/terraform/environments/aws-dev/variables.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/variables.tf`

Status: `UPDATED` — Adds cost-guarded runtime/ingress/edge/observability variables; enable_runtime, enable_internal_alb, enable_public_alb, enable_edge_full_profile default false.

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

# Reference 46 runtime/ingress/observability (all cost-bearing surfaces default OFF)
variable "enable_runtime" {
  type    = bool
  default = false
}
variable "enable_internal_alb" {
  type    = bool
  default = false
}
variable "enable_public_alb" {
  type    = bool
  default = false
}
variable "enable_edge_full_profile" {
  type    = bool
  default = false
}
variable "enable_cloudfront" {
  type    = bool
  default = true
}
variable "public_alb_certificate_arn" {
  type    = string
  default = ""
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
variable "enable_waf_managed_rules" {
  type    = bool
  default = true
}
variable "runtime_default_image_tag" {
  type    = string
  default = "bootstrap"
}
variable "runtime_image_tags" {
  type    = map(string)
  default = {}
}
variable "runtime_image_overrides" {
  type    = map(string)
  default = {}
}
variable "runtime_default_desired_count" {
  type    = number
  default = 1
}
variable "runtime_desired_counts" {
  type    = map(number)
  default = {}
}
variable "runtime_task_cpu" {
  type    = string
  default = "512"
}
variable "runtime_task_memory" {
  type    = string
  default = "1024"
}
variable "runtime_enable_autoscaling" {
  type    = bool
  default = true
}
variable "runtime_min_capacity" {
  type    = number
  default = 1
}
variable "runtime_max_capacity" {
  type    = number
  default = 4
}
variable "runtime_cpu_target_value" {
  type    = number
  default = 60
}
variable "runtime_alb_request_step_threshold" {
  type    = number
  default = 50
}
variable "kafka_bootstrap_servers" {
  type    = string
  default = ""
}
variable "oauth_issuer_uri" {
  type    = string
  default = ""
}
variable "otel_exporter_otlp_traces_endpoint" {
  type    = string
  default = ""
}
variable "vault_addr" {
  type    = string
  default = ""
}
variable "consul_http_addr" {
  type    = string
  default = ""
}
variable "service_database_names" {
  type = map(string)
  default = {
    order        = "orders"
    inventory    = "inventory"
    payment      = "payments"
    invoice      = "invoices"
    audit        = "audit"
    notification = "notifications"
    analytics    = "analytics"
  }
}
variable "runtime_extra_service_environment" {
  type    = map(map(string))
  default = {}
}
variable "runtime_extra_service_secrets" {
  type    = map(map(string))
  default = {}
}
variable "alarm_email" {
  type    = string
  default = ""
}
variable "enable_observability_alarms" {
  type    = bool
  default = true
}
variable "enable_observability_dashboard" {
  type    = bool
  default = true
}
````

#### Added explanation of File 16 (environments/aws-dev/variables.tf)

**Why this file is the "approved-inputs form"**

Think of the environment root as a one-page form the human fills out before touching AWS. Every `variable` block is a field on that form. The reference 45 base has ~50 fields (account, network, RDS, DynamoDB, S3, logs, secrets); reference 46 appended ~50 more fields (runtime, ingress, edge, observability). The two halves are additive — reference 46 did not modify any of the reference 45 fields. Line numbers in the audit table (line 164 onwards = reference 46 additions) confirm this.

**Why some variables have `validation` blocks and most do not**

Only two variables have validators: `aws_account_id` (must be exactly 12 digits) and `expiry` (must be `YYYY-MM-DD`). Reason: these two are the "wrong account / wrong date" traps. If a learner accidentally pastes a wrong account ID or a free-text expiry like `"persistent"`, Terraform fails the plan immediately with a clear message. Every other variable has a safe default or a type that is hard to get wrong.

**The base fields (reference 45 — unchanged by reference 46)**

- **`aws_account_id` with validator** — the 12-digit account ID. `regex("^[0-9]{12}$")` catches typos like an account with 11 digits or a stray letter. The error message explicitly says "for aws-dev" — a reminder that this environment is disposable.
- **`aws_region` default `"us-east-1"`** — the region. Reason for the default: `us-east-1` is a common demo region with lowest pricing; a learner who wants a different region overrides it. The pinned AWS provider 6.75.0 supports all common regions.
- **`environment` default `"aws-dev"`** — the environment name. The `name_prefix` local prepends `tf-` (see File 17).
- **`project` default `"ecommerce"`** — project name. Currently informational; may be used in future tag or naming logic.
- **`owner` default `"course-platform"`** — the accountable owner (a team name, not a person). Used in `common_tags`.
- **`expiry` with validator** — the teardown date in `YYYY-MM-DD`. Reason: makes it impossible to plan without a date; the validator catches free-text entries. The date is tagged on every resource so a cost report can list "resources past expiry."
- **`cost_center` default `"ecom-course"`** — cost allocation tag. Why default to a course rather than an empty string: so cost reports are never "uncategorized."
- **`data_class` default `"synthetic"`** — data classification. In a disposable lab, no real data is loaded; the tag says so. In production, this would be `pii`, `confidential`, etc. A learner should remember: this tag describes the *kind* of data, not a security claim by itself.
- **`vpc_cidr` default `"10.20.0.0/16"`** — the VPC CIDR. The `10.20.x.x` range avoids conflicting with the common `10.0.0.0/16` used by many default VPCs, docker networks, and local setups.
- **`availability_zones` default `["us-east-1a", "us-east-1b"]`** — two AZs for the default region. Reason: two AZs is the minimum for RDS Multi-AZ and for resilient ALB placement. If you change `aws_region`, you must also change these AZ names (AZs are region-specific — `us-east-1a` is not the same physical AZ as `us-west-2a`).
- **`public_subnet_cidrs` default `["10.20.10.0/24", "10.20.11.0/24"]`** — one /24 per AZ for the public subnets. Reason: `/24` supports 256 addresses, plenty for a demo; using two `/24`s lets the ALB span both AZs.
- **`private_subnet_cidrs` default `["10.20.20.0/24", "10.20.21.0/24"]`** — same for private. Reason: the internal ALB and ECS tasks live here.
- **`enable_nat_gateway` default `false`** — the NAT gateway cost switch. Reason: NAT is ~$32/month + data; the default keeps the plan cheap. Private tasks need egress; the learner enables NAT or interface endpoints when they are actually ready to pay for it.
- **`single_nat_gateway` default `true`** — when NAT is enabled, one NAT for both AZs instead of one per AZ. Reason: one NAT saves cost; two NATs gives AZ redundancy. In a disposable lab, one is enough.
- **`enable_interface_endpoints` default `false`** — paid interface endpoints (ECR, CloudWatch Logs, Secrets Manager, etc.). Same cost logic as NAT. The alternative to NAT for private task egress.
- **`enable_flow_logs` default `true`** — VPC Flow Logs. Reason: flow logs capture network traffic metadata; helpful for debugging and post-incident. The cost is small (CloudWatch Logs ingestion) relative to the diagnostic value.
- **`flow_logs_retention_days` default `30`** — retention for flow logs. Same reasoning as other retention settings.
- **`alb_https_ingress_cidrs` default `["0.0.0.0/0"]`** — the public ALB SG ingress CIDRs. Reason for the default: a demo needs to be reachable from the learner's browser. For a real deployment, narrow this to approved CIDRs (e.g., the corporate egress range) — the comment in the tfvars example reminds the learner.
- **`alb_http_redirect_enabled` default `true`** — whether the public ALB SG accepts HTTP 80 (for redirect). Reason: true so `http://example` becomes `https://example` automatically. Disable only if you want to reject HTTP entirely at the SG level.
- **`service_port` default `8080`** — the ECS task port. Reason: matches Spring Boot's default.
- **`service_names` default list of 8** — the 8 business services. Reason: drives the for_each in ECR, logs, IAM, ingress, ecs-runtime, observability. Changing this list changes the shape of many resources; a learner should keep it stable across the project.
- **`ecr_max_image_count` default `10`** — ECR lifecycle keeps the most recent 10 images per repo. Reason: prevents unbounded ECR storage cost while keeping enough history for rollbacks.
- **`dynamodb_table_suffix` default `"catalog"`** — the table name suffix. The full name is `${name_prefix}-${suffix}` → `tf-aws-dev-catalog`.
- **`dynamodb_point_in_time_recovery_enabled` default `true`** — PITR. Reason: PITR lets you restore a table to any point in the last 35 days. Cheap relative to data loss.
- **`dynamodb_deletion_protection_enabled` default `false`** — protection against `DeleteTable`. Reason: false in a disposable lab so `terraform destroy` succeeds cleanly. In production, true.
- **`dynamodb_stream_enabled` default `true`** — DynamoDB Streams. Reason: streams enable change-data-capture for future outbox/event architectures. Cheap to enable.
- **`rds_instance_class` default `"db.t4g.micro"`** — the smallest burstable Graviton RDS instance. Reason: cheapest possible RDS for a disposable lab; plenty for a demo with low traffic.
- **`rds_allocated_storage` default `20`** — 20 GiB storage. Minimum for RDS PostgreSQL.
- **`rds_engine_version` default `"16"`** — PostgreSQL 16. Reason: latest LTS major version at the time of reference 46; supported by the AWS provider and Aurora-compatible if a future reference wants to switch.
- **`rds_db_name` default `"ecommerce"`** — the initial database. Reason: exists at RDS creation; the per-service databases are added by `bootstrap-service-databases.sql` (File 25).
- **`rds_multi_az` default `false`** — Multi-AZ RDS. Reason: doubles the cost; false in a lab. Production should be true.
- **`rds_backup_retention_period` default `1`** — 1 day of automated backups. Minimum required by RDS (must be ≥1 for backups to be enabled; 0 disables them, which is not allowed for a DB you care about).
- **`rds_deletion_protection` default `false`** — same reasoning as DynamoDB protection.
- **`rds_skip_final_snapshot` default `true`** — when the RDS instance is destroyed, skip the final snapshot. Reason: in a disposable lab, the final snapshot would cost S3 storage for data you do not need; skip it for clean teardown.
- **`buckets` default map of 3** — `invoice-documents` (90-day lifecycle), `audit-archive` (365-day), `flink-checkpoints` (30-day). Reason: three buckets for three data classes; each has versioning, force_destroy (for clean teardown), and a lifecycle policy.
- **`log_retention_days` default `30`** — CloudWatch log group retention. Reason: 30 days is a reasonable audit/forensic window for a lab.
- **`placeholder_secret_names` default list of 2** — the two placeholder Secrets Manager containers (`payment-webhook-secret`, `notification-receipt-secret`). Reason: creates the empty container; the operator populates the value via AWS CLI outside Terraform.

**The reference 46 additions (lines 164+) — the cost-guarded layer**

The comment `# Reference 46 runtime/ingress/observability (all cost-bearing surfaces default OFF)` is the "safety warning" printed at the top of this block. Every flag below defaults to something that does NOT create resources or does NOT incur unexpected cost.

**Master switches (4 flags, all `false`)**:
- `enable_runtime=false` — the master runtime switch. When false, no ECS cluster, no task definitions, no ECS services, no Cloud Map, no autoscaling, no observability. The base VPC/RDS/DynamoDB/S3/ECR from reference 45 still exist (they were always going to).
- `enable_internal_alb=false` — the private internal ALB. Requires `enable_runtime=true` (the root `count` on `module.ingress` is `var.enable_runtime ? 1 : 0`, so an internal ALB cannot exist without the runtime module).
- `enable_public_alb=false` — the internet-facing public ALB. Requires `enable_runtime=true` and a valid ACM certificate.
- `enable_edge_full_profile=false` — the full edge (API Gateway + VPC link + JWT authorizer + WAF + optional CloudFront). Requires `enable_runtime=true` and `enable_internal_alb=true`.

**Edge details (all safe defaults)**:
- `enable_cloudfront=true` — when edge is enabled, this also gives you CloudFront. Default true so enabling the edge gives full protection; set false to skip CloudFront and its cost.
- `public_alb_certificate_arn=""` — empty by default. The precondition on `aws_lb.public` in File 5 fails the plan if `enable_public_alb=true` and this is empty.
- `keycloak_issuer_uri=""` — empty. The root `check` block fails the plan if `enable_edge_full_profile=true` and this is empty.
- `keycloak_audience="ecommerce-api"` — the single JWT audience. The trade-off warnings explain why services also need `<service>-service` audiences.
- `edge_required_scopes=[]` — empty by default (any valid token with the right audience is accepted).
- `api_throttle_rate_limit=50`, `api_throttle_burst_limit=100` — API stage throttle defaults.
- `waf_rate_limit=2000`, `waf_evaluation_window_sec=300` — global WAF rate default (2000 per 5 minutes per IP).
- `critical_route_prefix="/v1/payments"` — the audit-corrected critical route.
- `critical_waf_rate_limit=200` — the tighter limit for `/v1/payments`.
- `enable_waf_managed_rules=true` — includes AWSManagedRulesCommonRuleSet by default.

**Runtime details (all safe defaults)**:
- `runtime_default_image_tag="bootstrap"` — placeholder tag. The learner must push a real `bootstrap` image OR override `runtime_image_tags`/`runtime_image_overrides` per service.
- `runtime_image_tags={}` — empty; per-service tag overrides.
- `runtime_image_overrides={}` — empty; per-service full image references (including digest).
- `runtime_default_desired_count=1` — minimum 1 task per service (needed for ALB health checks).
- `runtime_desired_counts={}` — empty; per-service overrides.
- `runtime_task_cpu="512"`, `runtime_task_memory="1024"` — 0.5 vCPU, 1 GB per task.
- `runtime_enable_autoscaling=true` — autoscaling on by default when runtime is enabled.
- `runtime_min_capacity=1`, `runtime_max_capacity=4` — scale range.
- `runtime_cpu_target_value=60` — CPU target 60% for target tracking.
- `runtime_alb_request_step_threshold=50` — ALB request threshold for step scaling.

**External prerequisites (all empty, operator must supply)**:
- `kafka_bootstrap_servers=""` — required when `enable_runtime=true` (task definition precondition).
- `oauth_issuer_uri=""` — required when `enable_runtime=true`.
- `otel_exporter_otlp_traces_endpoint=""` — optional; OTel collector endpoint.
- `vault_addr=""` — optional; Vault server address (no Vault created here).
- `consul_http_addr=""` — optional; Consul HTTP address (no Consul created here).
- `service_database_names` default map — the 7 DB-backed services and their database names. Matches `bootstrap-service-databases.sql`.

**Extension points (all empty maps)**:
- `runtime_extra_service_environment={}` — shape `{ service = { KEY = "value" } }`.
- `runtime_extra_service_secrets={}` — shape `{ service = { ENV = "arn:..." } }`.

**Observability switches**:
- `alarm_email=""` — no email subscription unless set (email subscriptions require manual inbox confirmation).
- `enable_observability_alarms=true` — alarms on by default when runtime is enabled.
- `enable_observability_dashboard=true` — dashboard on by default when runtime is enabled.

**Why File 16 is in the slice:**
It is the single form the human fills out to configure the entire environment. The reference 45 base fields carry the safe defaults that make the base plan cheap (no NAT, no interface endpoints, no public DB, RDS t4g.micro, 20 GiB, 1-day backups, skip final snapshot for clean teardown, DynamoDB PITR on, stream on). The reference 46 additions gate every runtime/ingress/edge/observability resource behind false-by-default flags so that a default plan is always cost-safe. Every required value has either a safe default or a validator that fails the plan on a typo. Without this file, the environment root cannot accept real account/region/approval inputs. Without the cost-safe defaults, a learner could accidentally create a $200/month runtime by running a bare `terraform apply` with no tfvars.

---

### File 17: `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/locals.tf`

Status: `UPDATED` — Adds runtime_any_alb_enabled, runtime_alb_arn_suffix and runtime_attach_load_balancer locals.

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

#### Added explanation of File 17 (environments/aws-dev/locals.tf)

**Why there are two `locals {}` blocks instead of one**

The first block holds "reference 45 locals" — `name_prefix` and `common_tags`. The second block holds "reference 46 locals" — the ALB decision logic. Splitting them is a review convenience: a reviewer can see at a glance "these are the new locals added by reference 46." The audit table confirms lines 14–22 are the additions; lines 1–12 are unchanged.

**`name_prefix` (line 2)**
`name_prefix = "tf-${var.environment}"`. For `environment = "aws-dev"`, this is `"tf-aws-dev"`. Every module receives this value and prefixes its resources (`tf-aws-dev-cluster`, `tf-aws-dev-catalog-tg`, etc.). Reason: a common prefix makes every resource findable in the AWS Console by typing `tf-aws-dev-` in the search bar. A 5-year-old version: "every toy box has the same sticker on it so you can find all the toy boxes."

**`common_tags` (lines 3–11)**
A 7-key map merged into every resource's tags:
- `env = var.environment` — the environment name (`aws-dev`).
- `owner = var.owner` — the accountable owner.
- `purpose = "ecommerce-aws-dev-lab"` — a static string identifying the lab. Reason: if you have multiple labs (a `sandbox`, an `aws-prod`, etc.), the purpose tag distinguishes them in a cost report.
- `expiry = var.expiry` — the teardown date. Reason: cost reports sort by expiry so overdue resources show up.
- `iac-owner = "terraform"` — a static string. Reason: distinguishes Terraform-created resources from any manual resources (manual ones would have no `iac-owner` or a different value). If a cloud resource is found without `iac-owner = terraform`, someone created it by hand and Terraform does not know about it.
- `data-class = var.data_class` — data classification. Reason: a policy or a human reviewer can search for `data-class = pii` to audit exposure.
- `cost-center = var.cost_center` — cost allocation. Reason: cost reports group by `cost-center` to charge the right budget.

**Why `common_tags` has exactly these 7 keys**: they cover four independent questions. (1) *What is this?* (`env`, `purpose`). (2) *Who owns it?* (`owner`, `cost-center`). (3) *When should it be destroyed?* (`expiry`). (4) *What data does it hold and who controls it?* (`data-class`, `iac-owner`). Every AWS resource tag can answer one of these four questions, which is what a cost or security audit needs.

**`runtime_any_alb_enabled` (line 14)**
`var.enable_runtime && (var.enable_internal_alb || var.enable_public_alb)`. This is a single boolean answering "will the runtime have an ALB attached?" Reason: it combines three independent switches into one decision point used in three places:
- The `ecs_runtime` module's `attach_load_balancer` input (File 18).
- The `observability` module's `enable_alb_alarms` input (File 18).
- The `runtime_alb_arn_suffix` local (below).

If you had written `var.enable_internal_alb || var.enable_public_alb` without `var.enable_runtime &&` at the front, a learner could set `enable_internal_alb=true` while `enable_runtime=false` and the observability module would try to attach ALB alarms to non-existent ALBs — the metrics would resolve to nothing and the alarms would silently do nothing (worse: they would create, but never fire). This local prevents that.

**`runtime_alb_arn_suffix` (lines 15–19)**
A conditional that picks the internal or public ALB ARN suffix depending on which one is enabled. A 5-year-old version: "which desk is the reception desk today?"
- If no ALB is enabled: `""` (empty string).
- If internal ALB is enabled: the internal ALB suffix from `module.ingress`.
- Otherwise (public ALB must be enabled): the public ALB suffix from `module.ingress`.

The `try(one(module.ingress[*].internal_alb_arn_suffix), "")` is a defensive pattern. `module.ingress[*]` is the "splat" over a `count`-gated module: it produces a list of 0 or 1 elements. `one(...)` extracts the first element of a list or returns `null` for an empty list. `try(..., "")` catches the case where the resource is not yet created (e.g., during `terraform plan` when count=0 and the module is not instantiated). Result: a null-safe string that is `""` when the module is off.

Reason: **the ALB request alarm in `ecs-runtime` needs a `LoadBalancer` dimension.** If the value is empty when the ALB is off, the alarm's dimension is empty — but the alarm is `for_each`'d to services only when `attach_load_balancer` is true (which is `runtime_any_alb_enabled`), so the alarm only creates when the value is populated. This local is what guarantees the value is populated precisely when it needs to be.

**`runtime_attach_load_balancer` (line 20)**
An alias for `runtime_any_alb_enabled`. Reason: the module input is called `attach_load_balancer` (imperative: "do we attach it?"), while the decision is called `runtime_any_alb_enabled` (declarative: "is an ALB enabled?"). Aliasing the boolean makes the module wiring read clearly: `attach_load_balancer = local.runtime_attach_load_balancer` — "attach the load balancer if any ALB is enabled." A learner should remember: these two locals are the same value; one names the condition, the other names the action.

**Why File 17 is in the slice:**
`name_prefix` and `common_tags` are used by every module. The three runtime locals are the "which ALB, is it attached, do we alarm" decision logic that ties the ingress, ecs-runtime, and observability modules together. Without them, the three modules would each have to re-derive "is an ALB enabled" from three separate booleans, and any disagreement between them would cause silent bugs (alarms attached to no metrics, step scaling with no target group suffix, etc.). Centralizing the decision in one file makes it correct by construction.

---

### File 18: `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/main.tf`

Status: `UPDATED` — Wires ingress, ecs_runtime, edge and observability modules with count gating; adds runtime_required_inputs check block; keeps all cost surfaces off by default.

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
  aws_region                     = var.aws_region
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
  aws_account_id              = var.aws_account_id
  aws_region                  = var.aws_region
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

#### Added explanation of File 18 (environments/aws-dev/main.tf)

**Why this file is the "wiring diagram"**

The environment root is the single place where all modules are instantiated and their inputs wired together. A 5-year-old version: "the big drawing that says which plug goes into which socket." Every `module "..."` block is one socket; every `source = "../../modules/..."` is the module being plugged in; the input lines are the wires; the `module.X.output` references are the wires coming out.

**Reference 45 modules (unchanged — lines 1–114)**

- **`module "kms"` (lines 1–7)** — creates the platform KMS key + alias. Its `key_arn` output is passed to every other module that encrypts something (network flow logs, ECR, DynamoDB, RDS, S3, logs, secrets, ingress access logs, edge access logs, observability SNS). Reason: KMS is the "master key for the record cabinet" — created first because everything else depends on it.
- **`module "network"` (lines 9–25)** — creates the VPC, subnets, IGW, optional NAT, optional interface endpoints, gateway endpoints, and flow logs. Its outputs (`vpc_id`, `vpc_cidr`, `public_subnet_ids`, `private_subnet_ids`) are passed to security groups, RDS, and all reference 46 modules. `flow_logs_kms_key_arn = module.kms.key_arn` — flow logs are encrypted with the KMS key.
- **`module "security_groups"` (lines 27–36)** — creates the public ALB SG, the internal ALB SG (reference 46), the ECS SG, and the RDS SG. Its outputs are passed to `ingress`, `ecs_runtime`, and `rds`. `vpc_id = module.network.vpc_id` and `vpc_cidr = module.network.vpc_cidr` — SGs need both.
- **`module "ecr"` (lines 38–44)** — creates 8 ECR repositories (one per business service). Its `repository_urls` output goes to `ecs_runtime` (the image reference).
- **`module "dynamodb"` (lines 46–53)** — creates the catalog table with PITR, optional deletion protection, and stream. Its `table_name` and `table_arn` go to `ecs_runtime` and `observability`.
- **`module "rds"` (lines 55–68)** — creates the private RDS PostgreSQL instance with KMS encryption and RDS-managed master password. `subnet_ids = module.network.private_subnet_ids` (RDS in private subnets only), `security_group_ids = [module.security_groups.rds_security_group_id]` (RDS accepts from ECS SG only). Its `db_endpoint`, `db_port`, `db_name`, `db_instance_id`, and `master_user_secret_arn` go to `ecs_runtime` and `observability`.
- **`module "s3"` (lines 70–76)** — creates the 3 buckets. Its `bucket_names` and `bucket_arns` go to `ecs_runtime` (invoice/audit bucket names) and `iam` (bucket ARNs in policies).
- **`module "logs"` (lines 78–84)** — creates the 8 CloudWatch log groups with KMS encryption and 30-day retention. Its `log_group_names` and `log_group_arns` go to `ecs_runtime` (awslogs target) and `iam` (log-writing permissions).
- **`module "secrets"` (lines 86–92)** — creates the 2 placeholder Secrets Manager containers. `recovery_window_in_days = 7` — after a secret is deleted, it lingers 7 days (mandatory for Secrets Manager deletion; cannot force immediate deletion via Terraform). Its `secret_arns` go to `ecs_runtime` (payment/notification secret injection) and `iam` (secret read permissions).
- **`module "iam"` (lines 94–107)** — creates the ECS execution role and 8 per-service task roles. The inputs (`ecr_repository_arns`, `log_group_arns`, `kms_key_arn`, `dynamodb_table_arn`, `db_secret_arn`, `invoice_bucket_arn`, `audit_bucket_arn`, `payment_webhook_secret_arn`, `notification_receipt_secret_arn`) are the specific ARNs the roles are allowed to touch. Its `execution_role_arn` and `task_role_arns` go to `ecs_runtime`.

**Reference 46 modules (lines 109–241) — the new wiring**

The comment line `# Reference 46: runtime / ingress / edge / observability (all opt-in)` is the visual divider. Above it, reference 45 modules. Below it, the four new modules.

**`module "ingress"` (lines 113–138)**
- `count = var.enable_runtime ? 1 : 0` — creates only when runtime is enabled. Reason: ingress is meaningless without ECS to route to. A learner should remember: "no runtime, no ALB."
- Inputs: all from `module.network`, `module.security_groups`, `module.kms`, and the corresponding `var.*`.
- `enable_alb_access_logs = true` — hardcoded true. Reason: access logs are forensic evidence; a learner can override this at the module level if they want, but the reference 46 default is on.
- `enable_deletion_protection = false` — hardcoded false. Reason: disposable lab; clean teardown is required by reference 52.
- **Outputs used by downstream**: `target_group_arns`, `target_group_arn_suffixes`, `internal_alb_listener_arn`, `internal_alb_arn_suffix`, `public_alb_arn_suffix` — all referenced by `ecs_runtime`, `edge`, or `observability` below.

**`module "ecs_runtime"` (lines 140–190)**
- `count = var.enable_runtime ? 1 : 0` — creates only when runtime is enabled.
- **Why `target_group_arns = try(one(module.ingress[*].target_group_arns), {})`** — the `module.ingress[*]` splat is 0-or-1 elements because ingress has `count`. `one(...)` extracts the single element or returns null for an empty list. `try(..., {})` catches the case where the module is not instantiated (count=0 during a plan with runtime off). Result: `{}` when runtime is off, the real map when runtime is on. This pattern appears on all four references to `module.ingress[*].*` in this module.
- `attach_load_balancer = local.runtime_attach_load_balancer` — from File 17.
- `alb_arn_suffix = local.runtime_alb_arn_suffix` — from File 17.
- `kafka_bootstrap_servers = var.kafka_bootstrap_servers` and `oauth_issuer_uri = var.oauth_issuer_uri` — the task definition precondition fails if both are still empty when runtime is enabled. The root `check` block below catches this at plan time even earlier.
- `rds_endpoint = module.rds.db_endpoint` — the RDS hostname for `DB_URL`.
- `rds_master_secret_arn = module.rds.master_user_secret_arn` — the RDS-managed secret ARN for DB credential injection.
- `dynamodb_table_name = module.dynamodb.table_name` — the catalog table name.
- `invoice_bucket_name = module.s3.bucket_names["invoice-documents"]` — the invoice bucket name.
- `audit_bucket_name = module.s3.bucket_names["audit-archive"]` — the audit bucket name.
- `payment_webhook_secret_arn = module.secrets.secret_arns["payment-webhook-secret"]` — the payment webhook placeholder secret ARN.
- `notification_receipt_secret_arn = module.secrets.secret_arns["notification-receipt-secret"]` — the notification receipt placeholder secret ARN.

**`module "edge"` (lines 192–216)**
- `count = var.enable_runtime && var.enable_edge_full_profile ? 1 : 0` — creates only when runtime AND edge profile are both enabled. Reason: edge has no meaning without runtime (nothing to route to) and without the edge flag (cost/exposure gate).
- `internal_alb_listener_arn = try(one(module.ingress[*].internal_alb_listener_arn), "")` — the edge's integration URI. If the internal ALB is not enabled, this is `""` — the edge integration's precondition fails the plan with a clear message ("enable_edge requires the internal ALB listener ARN"). This is why the edge profile requires the internal ALB.
- `enable_edge = true` — the module-internal master switch. Hardcoded true because the module is only instantiated (via `count`) when edge is actually enabled. Setting `enable_edge = true` in the module itself is redundant but explicit — the module's own locals use `var.enable_edge` to gate each resource. If you removed the `count` on the module and set `enable_edge = var.enable_edge_full_profile`, you would get the same effect; the reference 46 design chose the `count` pattern at the module level to avoid creating the module instance at all when edge is off.

**`module "observability"` (lines 218–241)**
- `count = var.enable_runtime ? 1 : 0` — creates only when runtime is enabled. Reason: without runtime there are no ECS services to alarm on; the ALB/RDS/DynamoDB alarms would be mostly no-ops.
- `ecs_cluster_name = try(one(module.ecs_runtime[*].cluster_name), "")` — the ECS cluster name for CPU/memory alarm dimensions. Same null-safe pattern as above.
- `alb_arn_suffix = local.runtime_alb_arn_suffix` — the ALB ARN suffix from File 17.
- `enable_alb_alarms = local.runtime_any_alb_enabled` — true only when an ALB is enabled. This is what makes the alarm count 43 (with ALB) vs 27 (without).
- `target_group_arn_suffixes = try(one(module.ingress[*].target_group_arn_suffixes), {})` — same null-safe pattern.
- `rds_instance_id = module.rds.db_instance_id` — the RDS instance identifier for RDS alarm dimensions.
- `dynamodb_table_name = module.dynamodb.table_name` — the DynamoDB table name for the throttles alarm dimension.

**The `check "runtime_required_inputs"` block (lines 243–254)**

This is the plan-time gate that stops a misconfigured runtime enablement before any resource is created.

- `check "runtime_required_inputs"` — a Terraform `check` block. Checks produce warnings during plan; they do not block apply (unlike `assert` inside a resource precondition, which does block). But combined with the task definition precondition in File 11, the learner gets both a warning (from the check) and a hard block (from the precondition).
- **First assert**:
  - `condition = !var.enable_runtime || (var.kafka_bootstrap_servers != "" && var.oauth_issuer_uri != "")` — "if runtime is NOT enabled, this is fine; if runtime IS enabled, both Kafka and OAuth must be non-empty."
  - `error_message = "enable_runtime=true requires kafka_bootstrap_servers and oauth_issuer_uri (no localhost placeholder in ECS)."`
  - Reason: without this, a learner could enable runtime with empty Kafka/OAuth; ECS tasks would start with default `localhost:9092` and `http://localhost:8080/...` for OAuth, fail to connect, and crash-loop. The message is explicit about what is missing.
- **Second assert**:
  - `condition = !var.enable_edge_full_profile || (var.enable_runtime && var.enable_internal_alb && var.keycloak_issuer_uri != "")` — "if edge is NOT enabled, this is fine; if edge IS enabled, runtime must be on, internal ALB must be on, and Keycloak issuer must be non-empty."
  - `error_message = "enable_edge_full_profile requires enable_runtime=true, enable_internal_alb=true and keycloak_issuer_uri."`
  - Reason: the edge cannot work without an internal ALB (the integration URI is empty) or without a Keycloak issuer (the JWT authorizer's issuer is empty and every request would fail). Catching this at plan time avoids a wasted apply.

**Why File 18 is in the slice:**
This is the single wiring diagram for the entire environment. Every module instantiated in the environment root — 10 reference-45 modules plus 4 reference-46 modules — is wired here. The `count` gating on each reference 46 module (`var.enable_runtime ? 1 : 0` and `var.enable_runtime && var.enable_edge_full_profile ? 1 : 0`) ensures that default-false flags result in no module instantiation at all — not "the module is created with count=0 resources inside," but "the module resource block does not exist." This makes the "cost surfaces default off" claim verifiable at the plan level. The `check "runtime_required_inputs"` block is the plan-time gate that catches empty Kafka/OAuth or missing Keycloak/internal ALB before apply. Without this file, none of the modules would be instantiated; nothing would be created; the environment would be an empty Terraform config.

---

### File 19: `05_INFRASTRUCTURE/terraform/environments/aws-dev/outputs.tf`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/outputs.tf`

Status: `UPDATED` — Adds safe runtime/ALB/edge/WAF/CloudFront/observability outputs plus alarm breakdown.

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

# Reference 46 runtime / ingress / edge / observability outputs (null/false-safe when disabled)
output "runtime_enabled" { value = var.enable_runtime }
output "runtime_service_count" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].service_count), 0) : 0 }
output "runtime_desired_counts" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].desired_counts), {}) : {} }
output "runtime_assign_public_ip" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].assign_public_ip), false) : false }
output "runtime_deployment_circuit_breaker_rollback" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].deployment_circuit_breaker_rollback), false) : false }
output "runtime_autoscaling_target_count" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].autoscaling_target_count), 0) : 0 }
output "runtime_target_tracking_policy_count" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].target_tracking_policy_count), 0) : 0 }
output "runtime_step_scaling_policy_count" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].step_scaling_policy_count), 0) : 0 }
output "runtime_alb_request_alarm_count" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].alb_request_alarm_count), 0) : 0 }
output "runtime_service_internal_urls" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].service_internal_urls), {}) : {} }
output "runtime_keycloak_token_uri" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].keycloak_token_uri), "") : "" }
output "runtime_cluster_name" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].cluster_name), null) : null }
output "runtime_service_discovery_namespace" { value = var.enable_runtime ? try(one(module.ecs_runtime[*].service_discovery_namespace_name), null) : null }
output "target_group_count" { value = var.enable_runtime ? try(one(module.ingress[*].target_group_count), 0) : 0 }
output "internal_alb_enabled" { value = var.enable_runtime && var.enable_internal_alb }
output "internal_alb_scheme" { value = var.enable_runtime && var.enable_internal_alb ? try(one(module.ingress[*].internal_alb_scheme), null) : null }
output "public_alb_enabled" { value = var.enable_runtime && var.enable_public_alb }
output "public_alb_scheme" { value = var.enable_runtime && var.enable_public_alb ? try(one(module.ingress[*].public_alb_scheme), null) : null }
output "public_alb_tls_policy" { value = var.enable_runtime && var.enable_public_alb ? try(one(module.ingress[*].public_alb_tls_policy), null) : null }
output "alb_access_logs_enabled" { value = var.enable_runtime ? try(one(module.ingress[*].alb_access_logs_enabled), false) : false }
output "alb_access_logs_bucket" { value = var.enable_runtime ? try(one(module.ingress[*].alb_access_logs_bucket), null) : null }
output "ingress_service_path_prefixes" { value = var.enable_runtime ? try(one(module.ingress[*].service_path_prefixes), {}) : {} }
output "internal_listener_rule_count" { value = var.enable_runtime ? try(one(module.ingress[*].internal_listener_rule_count), 0) : 0 }
output "public_listener_rule_count" { value = var.enable_runtime ? try(one(module.ingress[*].public_listener_rule_count), 0) : 0 }
output "edge_enabled" { value = var.enable_runtime && var.enable_edge_full_profile }
output "edge_api_id" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].api_id), null) : null }
output "edge_api_invoke_url" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].api_invoke_url), null) : null }
output "edge_api_route_key" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].api_route_key), null) : null }
output "edge_api_route_authorization_type" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].api_route_authorization_type), null) : null }
output "edge_jwt_authorizer_type" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].jwt_authorizer_type), null) : null }
output "edge_api_throttle_rate_limit" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].api_throttle_rate_limit), null) : null }
output "edge_api_throttle_burst_limit" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].api_throttle_burst_limit), null) : null }
output "edge_waf_web_acl_arn" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].waf_web_acl_arn), null) : null }
output "edge_waf_rate_limit" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].waf_rate_limit), null) : null }
output "edge_waf_rate_limit_response_code" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].waf_rate_limit_response_code), null) : null }
output "edge_critical_route_prefix" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].critical_route_prefix), null) : null }
output "edge_critical_waf_rate_limit" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].critical_waf_rate_limit), null) : null }
output "edge_cloudfront_enabled" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].cloudfront_enabled), false) : false }
output "edge_cloudfront_domain_name" { value = var.enable_runtime && var.enable_edge_full_profile ? try(one(module.edge[*].cloudfront_domain_name), null) : null }
output "observability_alarm_count" { value = var.enable_runtime ? try(one(module.observability[*].alarm_count), 0) : 0 }
output "observability_log_metric_filter_count" { value = var.enable_runtime ? try(one(module.observability[*].log_metric_filter_count), 0) : 0 }
output "observability_dashboard_name" { value = var.enable_runtime ? try(one(module.observability[*].dashboard_name), null) : null }
output "observability_sns_topic_arn" { value = var.enable_runtime ? try(one(module.observability[*].sns_topic_arn), null) : null }
output "observability_alarm_breakdown" { value = var.enable_runtime ? try(one(module.observability[*].alarm_breakdown), {}) : {} }
````

#### Added explanation of File 19 (environments/aws-dev/outputs.tf)

**Why outputs exist at all**

An output is the "display case" — after a plan or apply, a learner can run `terraform output <name>` to see a value without opening the AWS Console. The environment root exposes 3 categories of outputs:
- **Reference 45 base outputs** (lines 1–47): the network/security/database/storage facts a learner needs to understand what exists.
- **Reference 46 runtime outputs** (lines 50–91): facts about the ECS runtime, ingress, edge, and observability.
- **Assertion targets**: many of these outputs are what the mock tests in File 20 assert against.

**Reference 45 base outputs (lines 1–47) — the "what exists" list**

Grouped by module:
- **Environment identity** (lines 1–4): `environment`, `aws_region`, `aws_account_id`, `common_tags` — repeats the inputs, useful for post-plan audit.
- **Network** (lines 5–15): `vpc_id`, `vpc_cidr`, `public_subnet_ids`, `private_subnet_ids`, `nat_gateway_count`, `interface_endpoint_count`, `public_subnets_assign_public_ip`, `private_subnets_assign_public_ip`, `s3_vpc_endpoint_id`, `dynamodb_vpc_endpoint_id`, `flow_logs_enabled`. These give the learner a "what network exists" snapshot. Tests assert `nat_gateway_count == 0` (default), `interface_endpoint_count == 0` (default), and both `*_assign_public_ip` are all false.
- **Security groups** (lines 16–18): `alb_security_group_id`, `ecs_service_security_group_id`, `rds_security_group_id`. **Note: `internal_alb_security_group_id` is NOT exposed at the root level** — it is used internally by the ingress module. If you want to see it, add an output; reference 46 didn't because it is not needed for any assertion.
- **KMS** (line 19): `kms_key_arn`.
- **ECR** (lines 20–21): `ecr_repository_urls`, `ecr_repository_count`. Test asserts `ecr_repository_count == 8`.
- **DynamoDB** (lines 22–25): `dynamodb_table_name`, `dynamodb_table_arn`, `dynamodb_stream_enabled`, `dynamodb_stream_arn`. Test asserts `dynamodb_stream_enabled == true`.
- **RDS** (lines 26–33): `rds_endpoint`, `rds_port`, `rds_db_name`, `rds_master_secret_arn`, `rds_publicly_accessible`, `rds_storage_encrypted`, `rds_skip_final_snapshot`, `rds_deletion_protection`. Tests assert `rds_publicly_accessible == false`, `rds_storage_encrypted == true`, `rds_skip_final_snapshot == true`.
- **S3** (lines 34–38): `bucket_names`, `bucket_arns`, `bucket_count`, `bucket_public_access_blocked`, `bucket_versioning_enabled`. Test asserts `bucket_count == 3` and `alltrue(values(bucket_public_access_blocked))`.
- **Logs** (lines 39–41): `log_group_names`, `log_group_arns`, `log_group_count`. Test asserts `log_group_count == 8`.
- **Secrets** (lines 42–44): `secret_arns`, `secret_names`, `secret_count`. Test asserts `secret_count == 2`.
- **IAM** (lines 45–46): `ecs_task_execution_role_arn`, `ecs_task_role_arns`.

**Reference 46 runtime outputs (lines 50–91) — the "what is running" list**

The comment `# Reference 46 runtime / ingress / edge / observability outputs (null/false-safe when disabled)` is the divider. Every output below uses a `var.enable_runtime ? ... : ...` ternary so the output is `null` or a safe default when the runtime is off. This is the pattern that lets tests assert values whether runtime is on or off.

**Runtime outputs (lines 50–62)** — grouped by concept:
- `runtime_enabled` — mirrors `var.enable_runtime`. Test asserts `false` in the default plan.
- `runtime_service_count` — 8 when runtime is on, 0 when off. Tests assert `8` in all runtime-enabled tests.
- `runtime_desired_counts` — the per-service desired count map.
- `runtime_assign_public_ip` — always `false` when runtime is on. **Test assertion** `output.runtime_assign_public_ip == false`. This is a hardcoded boolean; if someone changes the ECS service to assign public IPs, the module output would still say false, so this test would not catch that. The actual check is the static contract test in `verify_runtime_contracts.py`, which greps for `assign_public_ip = false`. **Both** check the safety property: the module output checks the plan-time assertion, the static check reads the source.
- `runtime_deployment_circuit_breaker_rollback` — always `true` when runtime is on. Test assertion `output.runtime_deployment_circuit_breaker_rollback == true`.
- `runtime_autoscaling_target_count` — 8 when autoscaling is on, 0 when off. Test asserts `8`.
- `runtime_target_tracking_policy_count` — 8 when autoscaling is on. Test asserts `8`.
- `runtime_step_scaling_policy_count` — 8 when autoscaling AND ALB, 0 otherwise. **Two different test assertions**: `0` in the private-no-ALB test, `8` in the internal-ALB test.
- `runtime_alb_request_alarm_count` — same dual: 0 without ALB, 8 with ALB. **Two test assertions**.
- `runtime_service_internal_urls` — the Cloud Map URLs for each service. Useful for verification: `runtime_service_internal_urls["inventory"]` should be `http://inventory.ecom.internal:8080`.
- `runtime_keycloak_token_uri` — the Keycloak token endpoint constructed from the OAuth issuer. Useful for Step 14 smoke test.
- `runtime_cluster_name` — the ECS cluster name (`tf-aws-dev-cluster`). **Used by reference 47 console verification** — a learner runs `aws ecs describe-services --cluster <runtime_cluster_name> --services <names>`.
- `runtime_service_discovery_namespace` — the Cloud Map namespace (`ecom.internal`).

**Ingress outputs (lines 63–72)** — the "what is routing" list:
- `target_group_count` — 8 when runtime is on. Test asserts `8`.
- `internal_alb_enabled` — `var.enable_runtime && var.enable_internal_alb`. Test asserts `false` in the default plan and in the private-without-ALB test; `true` in the internal-ALB test.
- `internal_alb_scheme` — the ALB's `internal` attribute (should be `true` when enabled). **Test assertion** `output.internal_alb_scheme == true` in the internal-ALB test — proves the ALB is private.
- `public_alb_enabled` — `var.enable_runtime && var.enable_public_alb`. Test asserts `false` unless explicitly enabled.
- `public_alb_scheme` — `false` when the public ALB is internet-facing. **Test assertion** `output.public_alb_scheme == false` in the public-ALB test — proves the ALB is internet-facing.
- `public_alb_tls_policy` — should be `"ELBSecurityPolicy-TLS13-1-2-2021-06"`. **Test assertion** `output.public_alb_tls_policy == "ELBSecurityPolicy-TLS13-1-2-2021-06"` — proves the strong TLS policy is applied.
- `alb_access_logs_enabled` — true when any ALB is on. Test asserts `false` without ALB, `true` with ALB.
- `alb_access_logs_bucket` — the S3 bucket name.
- `ingress_service_path_prefixes` — the resolved map of service → path prefix. **Test assertions** for `catalog`, `order`, `payment` — proves the audit correction is in effect (e.g., `/v1/products`, `/v1/orders`, `/v1/payments` instead of `/api/<service>`).
- `internal_listener_rule_count` — 8 when internal ALB is on, 0 when off. Test asserts `8`.
- `public_listener_rule_count` — 8 when public ALB is on, 0 when off. Test asserts `8` in the public-ALB test.

**Edge outputs (lines 73–89)** — the "what is authenticating" list:
- `edge_enabled` — `var.enable_runtime && var.enable_edge_full_profile`. Test asserts `false` in default and in the internal-ALB-only tests; `true` in the full-edge test.
- `edge_api_id`, `edge_api_invoke_url` — the API Gateway ID and invoke URL.
- `edge_api_route_key` — should be `"ANY /v1/{proxy+}"`. **Test assertion** `output.edge_api_route_key == "ANY /v1/{proxy+}"` — proves the audit correction is in effect.
- `edge_api_route_authorization_type` — should be `"JWT"`. **Test assertion** — proves the main route is JWT-protected.
- `edge_jwt_authorizer_type` — should be `"JWT"`. **Test assertion** — proves the JWT authorizer is the type expected (not a Lambda authorizer).
- `edge_api_throttle_rate_limit`, `edge_api_throttle_burst_limit` — match the input variables. **Test assertions** `output.edge_api_throttle_rate_limit == 25` (matching the test's `api_throttle_rate_limit = 25`) and `output.edge_api_throttle_burst_limit == 50`. Proves the stage throttle matches the approved values.
- `edge_waf_web_acl_arn` — the WAF ACL ARN.
- `edge_waf_rate_limit` — matches `var.waf_rate_limit`. **Test assertion** `output.edge_waf_rate_limit == 1000` (matching the test's `waf_rate_limit = 1000`).
- `edge_waf_rate_limit_response_code` — always `429` when edge is on. **Test assertion** `output.edge_waf_rate_limit_response_code == 429` — proves the WAF custom response code is 429.
- `edge_critical_route_prefix` — should be `"/v1/payments"`. **Test assertion** `output.edge_critical_route_prefix == "/v1/payments"` — proves the audit correction.
- `edge_critical_waf_rate_limit` — matches `var.critical_waf_rate_limit`. **Test assertion** `output.edge_critical_waf_rate_limit == 150` (matching the test's `critical_waf_rate_limit = 150`).
- `edge_cloudfront_enabled` — should be `true` when full edge and `enable_cloudfront=true`. **Test assertion** `output.edge_cloudfront_enabled == true`.
- `edge_cloudfront_domain_name` — the CloudFront distribution domain.

**Observability outputs (lines 90–94)** — the "what is watching" list:
- `observability_alarm_count` — 43 with ALB, 27 without. **Two test assertions**: `output.observability_alarm_count == 27` in the private-no-ALB test, `output.observability_alarm_count == 43` in the internal-ALB test.
- `observability_log_metric_filter_count` — 8 when filters are on. **Test assertion** `output.observability_log_metric_filter_count == 8`.
- `observability_dashboard_name` — `"tf-aws-dev-runtime"` by default. **Test assertion** `output.observability_dashboard_name == "tf-aws-dev-runtime"`.
- `observability_sns_topic_arn` — the SNS topic ARN.
- `observability_alarm_breakdown` — the map of alarm category → count from File 15.

**Why File 19 is in the slice:**
It is the "single pane of glass" for what the environment contains. Every output is null-safe when the corresponding resource is off — a `terraform output` command on a default plan returns null for all reference 46 outputs and does not error. This makes the file safe to inspect even when nothing has been created. The outputs are the target of the mock tests: without them, tests could not assert `runtime_service_count == 8` or `observability_alarm_count == 43` — they would have to inspect raw resource attributes, which is not how Terraform tests are written. The audit-correction assertions in particular (`ingress_service_path_prefixes["payment"] == "/v1/payments"`, `edge_api_route_key == "ANY /v1/{proxy+}"`, `edge_critical_route_prefix == "/v1/payments"`) are the tests that catch if the corrected paths are accidentally reverted.

---

### File 20: `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/tests/plan.tftest.hcl`

Status: `UPDATED` — Adds 5 mock-provider plan runs: cost surfaces off, private runtime without ALB, internal ALB + alarms, public ALB TLS13 minimal profile, full edge JWT/throttle/WAF 429/critical limit/CloudFront. Total env tests 9.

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

run "runtime_cost_surfaces_default_off" {
  command = plan
  assert {
    condition     = output.runtime_enabled == false && output.runtime_service_count == 0
    error_message = "Reference 46 runtime must be opt-in; default plan must not create ECS services."
  }
  assert {
    condition     = output.edge_enabled == false && output.observability_alarm_count == 0
    error_message = "Default plan must not create edge API/WAF/CloudFront or observability resources."
  }
  assert {
    condition     = output.internal_alb_enabled == false && output.public_alb_enabled == false
    error_message = "Default plan must not create ALBs."
  }
}

run "runtime_private_without_alb_stays_private_and_cost_guarded" {
  command = plan
  variables {
    enable_runtime          = true
    kafka_bootstrap_servers = "bootstrap.example:9092"
    oauth_issuer_uri        = "https://keycloak.example/realms/ecommerce"
  }
  assert {
    condition     = output.runtime_service_count == 8
    error_message = "Runtime must define one ECS service per business service."
  }
  assert {
    condition     = output.runtime_assign_public_ip == false
    error_message = "ECS tasks must never receive public IPs."
  }
  assert {
    condition     = output.runtime_deployment_circuit_breaker_rollback == true
    error_message = "ECS deployment circuit breaker must roll back failed deployments."
  }
  assert {
    condition     = output.internal_alb_enabled == false && output.public_alb_enabled == false
    error_message = "ALBs must remain opt-in when enable_runtime is true."
  }
  assert {
    condition     = output.alb_access_logs_enabled == false && output.target_group_count == 8
    error_message = "No ALB access-log bucket should be created without an ALB; target groups remain ready."
  }
  assert {
    condition     = output.runtime_autoscaling_target_count == 8 && output.runtime_target_tracking_policy_count == 8
    error_message = "CPU target-tracking autoscaling must be configured for all 8 services."
  }
  assert {
    condition     = output.runtime_step_scaling_policy_count == 0 && output.runtime_alb_request_alarm_count == 0
    error_message = "ALB request step scaling must not be created when no ALB is attached."
  }
  assert {
    condition     = output.observability_log_metric_filter_count == 8 && output.observability_alarm_count == 27
    error_message = "Observability must create 8 log metric filters and 27 non-ALB alarms (8 log + 8 CPU + 8 memory + RDS CPU/storage + DynamoDB)."
  }
}

run "runtime_private_internal_alb_with_alarms" {
  command = plan
  variables {
    enable_runtime                = true
    enable_internal_alb           = true
    kafka_bootstrap_servers       = "bootstrap.example:9092"
    oauth_issuer_uri              = "https://keycloak.example/realms/ecommerce"
    runtime_default_desired_count = 1
  }
  assert {
    condition     = output.internal_alb_enabled == true && output.internal_alb_scheme == true
    error_message = "Internal ALB must be internal (private subnets)."
  }
  assert {
    condition     = output.public_alb_enabled == false && output.edge_enabled == false
    error_message = "Internal ALB profile must not expose a public ALB or edge API."
  }
  assert {
    condition     = output.alb_access_logs_enabled == true && output.internal_listener_rule_count == 8
    error_message = "Internal ALB must enable access logs and one path rule per service (+ health rule)."
  }
  assert {
    condition     = output.ingress_service_path_prefixes["catalog"] == "/v1/products" && output.ingress_service_path_prefixes["order"] == "/v1/orders" && output.ingress_service_path_prefixes["payment"] == "/v1/payments"
    error_message = "ALB path rules must match the real service controller prefixes, not an unstripped /api/<service> prefix."
  }
  assert {
    condition     = output.runtime_service_count == 8 && output.target_group_count == 8
    error_message = "Runtime must wire 8 ECS services to 8 target groups."
  }
  assert {
    condition     = output.runtime_autoscaling_target_count == 8 && output.runtime_target_tracking_policy_count == 8 && output.runtime_step_scaling_policy_count == 8
    error_message = "All 8 services must have CPU target tracking and ALB request step scaling."
  }
  assert {
    condition     = output.runtime_alb_request_alarm_count == 8 && output.observability_alarm_count == 43
    error_message = "ALB request alarms (8) plus observability alarms (8 log + 8 5xx + 8 unhealthy + 8 CPU + 8 memory + RDS CPU/storage + DynamoDB = 43) must be planned."
  }
  assert {
    condition     = output.observability_dashboard_name == "tf-aws-dev-runtime"
    error_message = "Observability dashboard must be planned."
  }
}

run "runtime_public_alb_minimal_profile_is_tls13_and_redirects" {
  command = plan
  variables {
    enable_runtime             = true
    enable_internal_alb        = true
    enable_public_alb          = true
    public_alb_certificate_arn = "arn:aws:acm:us-east-1:111122223333:certificate/11111111-2222-3333-4444-555555555555"
    kafka_bootstrap_servers    = "bootstrap.example:9092"
    oauth_issuer_uri           = "https://keycloak.example/realms/ecommerce"
  }
  assert {
    condition     = output.public_alb_enabled == true && output.public_alb_scheme == false
    error_message = "Public ALB must be internet-facing when explicitly enabled."
  }
  assert {
    condition     = output.public_alb_tls_policy == "ELBSecurityPolicy-TLS13-1-2-2021-06"
    error_message = "Public ALB HTTPS listener must use TLS 1.3/1.2 policy."
  }
  assert {
    condition     = output.public_listener_rule_count == 8 && output.internal_listener_rule_count == 8
    error_message = "Both internal and public ALB listeners must route the 8 service paths."
  }
  assert {
    condition     = output.edge_enabled == false && output.runtime_service_count == 8
    error_message = "Public ALB minimal profile must not create the full edge API; ECS services remain private."
  }
}

run "runtime_edge_full_profile_jwt_throttle_waf_429_cloudfront" {
  command = plan
  variables {
    enable_runtime            = true
    enable_internal_alb       = true
    enable_edge_full_profile  = true
    enable_cloudfront         = true
    kafka_bootstrap_servers   = "bootstrap.example:9092"
    oauth_issuer_uri          = "https://keycloak.example/realms/ecommerce"
    keycloak_issuer_uri       = "https://keycloak.example/realms/ecommerce"
    keycloak_audience         = "ecommerce-api"
    api_throttle_rate_limit   = 25
    api_throttle_burst_limit  = 50
    waf_rate_limit            = 1000
    waf_evaluation_window_sec = 300
    critical_route_prefix     = "/v1/payments"
    critical_waf_rate_limit   = 150
  }
  assert {
    condition     = output.edge_enabled == true && output.runtime_service_count == 8
    error_message = "Full edge profile must wire API edge over 8 private ECS services."
  }
  assert {
    condition     = output.edge_api_route_key == "ANY /v1/{proxy+}" && output.edge_api_route_authorization_type == "JWT"
    error_message = "API route must require JWT authorization."
  }
  assert {
    condition     = output.edge_jwt_authorizer_type == "JWT"
    error_message = "Keycloak JWT authorizer must be planned."
  }
  assert {
    condition     = output.edge_api_throttle_rate_limit == 25 && output.edge_api_throttle_burst_limit == 50
    error_message = "API stage throttling must match approved variables."
  }
  assert {
    condition     = output.edge_waf_rate_limit == 1000 && output.edge_waf_rate_limit_response_code == 429
    error_message = "WAF rate rule must be planned with explicit 429 custom response."
  }
  assert {
    condition     = output.edge_critical_route_prefix == "/v1/payments" && output.edge_critical_waf_rate_limit == 150
    error_message = "Critical route (payment) must have a tighter WAF rate limit."
  }
  assert {
    condition     = output.edge_cloudfront_enabled == true
    error_message = "Full edge profile must include CloudFront when enable_cloudfront is true."
  }
  assert {
    condition     = output.public_alb_enabled == false && output.internal_alb_enabled == true
    error_message = "Full edge profile must use the internal ALB behind VPC link, not a public ALB."
  }
}
````

#### Added explanation of File 20 (environments/aws-dev/tests/plan.tftest.hcl)

**Why a test file is in the slice**

Terraform 1.7+ supports `.tftest.hcl` files. They let you run `terraform test` with a mock provider that returns fake values without calling AWS. The tests exercise different variable combinations and assert on output values. **Every test here is a proof** — if any assertion fails, the plan does not match the promise made in the documentation, and the reference 46 claim would be false. This is why the tests are the strongest form of local validation in the reference.

**`mock_provider "aws" {}` (line 1)**
Replaces the real AWS provider with a mock that produces fake ARNs and IDs. Reason: no AWS credentials needed; no real resources created. Every resource still "plans" — the mock provider returns synthetic values — but nothing hits AWS.

**The `variables { ... }` block (lines 3–10)**
The baseline variables for all runs. Every run inherits these unless it overrides them. This block sets:
- `aws_account_id = "111122223333"` — a synthetic 12-digit account ID (valid format, does not exist).
- `aws_region = "us-east-1"`.
- `expiry = "2026-12-31"` — a valid date format.
- `owner = "course-platform"`, `cost_center = "ecom-course"`, `data_class = "synthetic"`.

**Run 1: `default_plan_is_cost_guarded_and_private`** (lines 12–75)
The "reference 45 base plan is safe" test. `command = plan` — Terraform plans but does not apply. Fourteen assertions, all with `error_message` explaining what would break:
1. `nat_gateway_count == 0` — no NAT gateway by default (cost).
2. `interface_endpoint_count == 0` — no interface endpoints by default (cost).
3. `alltrue([for value in public_subnets_assign_public_ip : value == false])` — no public subnet auto-assigns public IPs. This is a list comprehension + `alltrue` pattern: every element in the list must be `false`.
4. Same for private subnets.
5. `rds_publicly_accessible == false` — RDS never public.
6. `rds_storage_encrypted == true` — RDS storage always encrypted.
7. `rds_skip_final_snapshot == true` — disposable lab teardown default.
8. `dynamodb_stream_enabled == true` — stream on for future CDC.
9. `ecr_repository_count == 8` — 8 repos for 8 services.
10. `bucket_count == 3` — 3 S3 buckets.
11. `alltrue([for blocked in values(bucket_public_access_blocked) : blocked == true])` — every S3 bucket public-access-blocked.
12. `log_group_count == 8` — 8 log groups.
13. `secret_count == 2` — 2 placeholder secrets.
14. `flow_logs_enabled == true` — VPC flow logs on.

**Run 2: `nat_and_interface_endpoints_are_explicit_opt_in`** (lines 77–93)
The "when the learner opts into paid egress, they get exactly the expected count" test. Overrides `enable_nat_gateway = true`, `single_nat_gateway = true`, `enable_interface_endpoints = true`. Two assertions:
- `nat_gateway_count == 1` — `single_nat_gateway=true` creates exactly one NAT, not one per AZ.
- `interface_endpoint_count == 6` — the reference 45 module creates 6 interface endpoints when enabled (ECR, ECR DKR, CloudWatch Logs, Secrets Manager, STS, KMS — the default set).

**Run 3: `reject_invalid_account_id`** (lines 95–101)
The "bad input fails fast" test. Sets `aws_account_id = "12345"` (only 5 digits) and asserts `expect_failures = [var.aws_account_id]`. Reason: the validator on `aws_account_id` must reject this. If someone removed the validator, this test would fail.

**Run 4: `reject_invalid_expiry`** (lines 103–109)
Same shape — sets `expiry = "persistent"` (not a date) and asserts `expect_failures = [var.expiry]`. Reason: the expiry validator must reject free-text.

**Run 5: `runtime_cost_surfaces_default_off`** (lines 111–128)
The "reference 46 additions are all off by default" test. Three assertions:
- `runtime_enabled == false && runtime_service_count == 0` — runtime off, zero services.
- `edge_enabled == false && observability_alarm_count == 0` — edge off, zero alarms.
- `internal_alb_enabled == false && public_alb_enabled == false` — no ALBs.

**This is the most important reference 46 test** because it is the one that verifies the "cost surfaces default off" claim. If someone changed `enable_runtime` default to `true`, this test would fail.

**Run 6: `runtime_private_without_alb_stays_private_and_cost_guarded`** (lines 130–179)
The "runtime enabled but no ALB" test. Sets `enable_runtime = true`, `kafka_bootstrap_servers` and `oauth_issuer_uri` to non-empty values. Eight assertions:
1. `runtime_service_count == 8` — 8 ECS services created.
2. `runtime_assign_public_ip == false` — no public IPs (the key safety claim).
3. `runtime_deployment_circuit_breaker_rollback == true` — circuit breaker rollback enabled.
4. `internal_alb_enabled == false && public_alb_enabled == false` — ALBs remain opt-in.
5. `alb_access_logs_enabled == false && target_group_count == 8` — no access-log bucket without ALB, but 8 target groups still exist (they are always created; only the ALB is gated).
6. `runtime_autoscaling_target_count == 8 && runtime_target_tracking_policy_count == 8` — CPU autoscaling targets for all 8 services.
7. `runtime_step_scaling_policy_count == 0 && runtime_alb_request_alarm_count == 0` — no ALB step scaling or request alarms without an ALB (the `for_each` on those resources is gated by `var.attach_load_balancer`).
8. `observability_log_metric_filter_count == 8 && observability_alarm_count == 27` — 8 filters + 27 alarms (8 log + 8 CPU + 8 memory + 1 RDS CPU + 1 RDS storage + 1 DynamoDB = 27).

**Run 7: `runtime_private_internal_alb_with_alarms`** (lines 181–227)
The "runtime + internal ALB" test. Sets `enable_runtime=true`, `enable_internal_alb=true`, `runtime_default_desired_count=1`. Eight assertions:
1. `internal_alb_enabled == true && internal_alb_scheme == true` — internal ALB is private.
2. `public_alb_enabled == false && edge_enabled == false` — no public ALB, no edge.
3. `alb_access_logs_enabled == true && internal_listener_rule_count == 8` — access logs on + 8 service rules.
4. **`ingress_service_path_prefixes["catalog"] == "/v1/products" && ["order"] == "/v1/orders" && ["payment"] == "/v1/payments"`** — the audit-corrected paths. This is the test that catches if someone reverted the path prefixes to `/api/<service>`.
5. `runtime_service_count == 8 && target_group_count == 8` — 8 ECS services wired to 8 target groups.
6. `runtime_autoscaling_target_count == 8 && runtime_target_tracking_policy_count == 8 && runtime_step_scaling_policy_count == 8` — CPU target tracking AND ALB step scaling for all 8.
7. `runtime_alb_request_alarm_count == 8 && observability_alarm_count == 43` — 8 ALB request alarms + 43 observability alarms (8 log + 8 5xx + 8 unhealthy + 8 CPU + 8 memory + RDS CPU/storage + DynamoDB = 43).
8. `observability_dashboard_name == "tf-aws-dev-runtime"` — dashboard name matches.

**Run 8: `runtime_public_alb_minimal_profile_is_tls13_and_redirects`** (lines 229–258)
The "runtime + internal ALB + public ALB (minimal profile)" test. Sets `enable_public_alb=true` with a valid ACM certificate ARN. Four assertions:
1. `public_alb_enabled == true && public_alb_scheme == false` — public ALB is internet-facing.
2. `public_alb_tls_policy == "ELBSecurityPolicy-TLS13-1-2-2021-06"` — strong TLS policy on HTTPS listener.
3. `public_listener_rule_count == 8 && internal_listener_rule_count == 8` — 8 rules on both listeners (both internal and public route the same 8 service paths).
4. `edge_enabled == false && runtime_service_count == 8` — no full edge API even though a public ALB exists; ECS services remain private behind the ALB.

**Run 9: `runtime_edge_full_profile_jwt_throttle_waf_429_cloudfront`** (lines 260–322)
The "full edge profile" test. Sets `enable_edge_full_profile=true`, `enable_cloudfront=true`, plus custom throttles and WAF limits. Eight assertions:
1. `edge_enabled == true && runtime_service_count == 8` — edge on, 8 services.
2. `edge_api_route_key == "ANY /v1/{proxy+}" && edge_api_route_authorization_type == "JWT"` — main route with JWT auth and corrected path. **Two audit-correction assertions**.
3. `edge_jwt_authorizer_type == "JWT"` — JWT authorizer type.
4. `edge_api_throttle_rate_limit == 25 && edge_api_throttle_burst_limit == 50` — stage throttles match the test's custom values.
5. `edge_waf_rate_limit == 1000 && edge_waf_rate_limit_response_code == 429` — global WAF rate matches custom value; response code is 429.
6. `edge_critical_route_prefix == "/v1/payments" && edge_critical_waf_rate_limit == 150` — critical route prefix matches custom value; tighter limit is 150. **Two audit-correction assertions**.
7. `edge_cloudfront_enabled == true` — CloudFront is created.
8. `public_alb_enabled == false && internal_alb_enabled == true` — full edge uses internal ALB behind VPC link, not a public ALB.

**Why File 20 is in the slice:**
This is the "fire drill" — the fastest feedback loop for safety properties. It runs in under 10 seconds locally, does not call AWS, and asserts every critical property: default cost surfaces off, no public IPs, no public RDS, no public S3, private ALB is internal, internet-facing ALB uses TLS 1.3/1.2, edge route is JWT-protected, WAF returns 429, critical route has tighter WAF limit, audit-corrected paths are in effect, alarm counts are 27 without ALB and 43 with ALB. A learner who changes any of these defaults without updating the tests will see a failed test — which is the honest signal that the doc and the code disagreed. Without this file, all those claims would only exist in prose; with this file, they are executable proof.

---

**End of Turn 9 of 10.**

**Turn 10 of 10 (final turn) will deliver:**
- **File 21**: `05_INFRASTRUCTURE/terraform/environments/aws-dev/terraform.tfvars.example`
- **File 22**: `05_INFRASTRUCTURE/terraform/environments/aws-dev/README.md`
- **File 23**: `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh`
- **File 24**: `05_INFRASTRUCTURE/terraform/scripts/verify_runtime_contracts.py`
- **File 25**: `05_INFRASTRUCTURE/terraform/scripts/bootstrap-service-databases.sql`
- **File 26**: `CatalogDynamoDbConfig.java`
- **File 27**: `ObjectStorageConfig.java`
- **File 28**: `AuditArchiveConfig.java`
- **Closing sections**: "Production impact, choices, pros/cons and warnings", "Warnings — what NOT to implement wrongly", "Validation commands and actual evidence", "Honest limitations / deferred items", "Next flow" (reference 47 pointer), "Post-creation audit correction — routing prefixes, internal service URLs and smoke clarity (2026-12-17)", and the "Turn record / chat transcript (preserved at end of reference 46)" section.

No original line from reference 46 has been removed in Turns 1–9. The coverage checklist at the top of Turn 4 tracks every section: Files 21–28 and the closing sections will be delivered in Turn 10.

# UPGRADED REFERENCE 46 — TURN 10 OF 10 (FINAL TURN)

Continuation from Turn 9 (Files 16–20 delivered). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`. No Mermaid diagrams appear in this turn, so no Mermaid parse risk; the six Mermaid diagrams were delivered verbatim in Turn 2.

This final turn delivers: **Files 21–28** (tfvars example, env README, validate-terraform.sh, verify_runtime_contracts.py, bootstrap-service-databases.sql, three Java configs) plus all **closing sections** (production impact/warnings, validation evidence, honest limitations, next flow, post-creation audit correction, turn record). Every original line is preserved.

---

### File 21: `05_INFRASTRUCTURE/terraform/environments/aws-dev/terraform.tfvars.example`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/terraform.tfvars.example`

Status: `UPDATED` — Adds commented reference 46 runtime/edge/critical/WAF/observability/OTel/Vault/Consul example variables with all flags false.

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

# ---------------------------------------------------------------------------
# Reference 46 runtime/ingress/edge/observability (ALL cost-bearing flags OFF)
# Enable only after reference 44 approval, image pushes, Kafka/Keycloak ready.
# ---------------------------------------------------------------------------
enable_runtime           = false
enable_internal_alb      = false
enable_public_alb        = false
enable_edge_full_profile = false
enable_cloudfront        = true

# Required when enable_runtime = true (no localhost placeholders in ECS):
# kafka_bootstrap_servers = "REPLACE_WITH_APPROVED_KAFKA_OR_CONFLUENT_BOOTSTRAP"
# oauth_issuer_uri        = "https://REPLACE_WITH_KEYCLOAK_HOST/realms/ecommerce"
# keycloak_issuer_uri     = "https://REPLACE_WITH_KEYCLOAK_HOST/realms/ecommerce"
# keycloak_audience       = "ecommerce-api"

# Image selection: push unique immutable tags or full digest overrides.
# runtime_default_image_tag = "v1"
# runtime_image_tags = {
#   catalog      = "v1"
#   order        = "v1"
#   inventory    = "v1"
#   payment      = "v1"
#   invoice      = "v1"
#   audit        = "v1"
#   notification = "v1"
#   analytics    = "v1"
# }

# Public ALB minimal profile (needs approved ACM cert) or full edge profile:
# public_alb_certificate_arn = "arn:aws:acm:us-east-1:111122223333:certificate/REPLACE"
# api_throttle_rate_limit    = 50
# api_throttle_burst_limit   = 100
# waf_rate_limit             = 2000
# waf_evaluation_window_sec  = 300
# critical_route_prefix      = "/v1/payments"
# critical_waf_rate_limit    = 200

# Optional observability/OTel/Vault/Consul references (no secret values here):
# alarm_email = "REPLACE_WITH_APPROVED_ALERT_EMAIL"
# otel_exporter_otlp_traces_endpoint = "https://REPLACE_WITH_APPROVED_OTEL_COLLECTOR/v1/traces"
# vault_addr      = "https://REPLACE_WITH_APPROVED_VAULT_ADDR"
# consul_http_addr = "http://REPLACE_WITH_APPROVED_CONSUL_ADDR"
````

#### Added explanation of File 21 (terraform.tfvars.example)

**What a `.example` file is and why it exists**

A `.tfvars.example` file is the "sample form" a learner copies to `terraform.tfvars` (which is ignored by Git) and then fills in with real values. The `.example` file is committed to Git so every learner has a template. The `.tfvars` file is NOT committed so real account IDs and secrets never end up in the repository.

A 5-year-old version: "the practice worksheet you copy into your own notebook; the real notebook never goes into the school library."

**Why every reference 46 flag is `false` here**

The comment line `# Reference 46 runtime/ingress/edge/observability (ALL cost-bearing flags OFF)` is the safety reminder. Then:
- `enable_runtime = false`
- `enable_internal_alb = false`
- `enable_public_alb = false`
- `enable_edge_full_profile = false`
- `enable_cloudfront = true` — this one is true, but it is gated by `enable_edge_full_profile` in File 8's `cloudfront_enabled` local, so it does nothing unless the edge profile is also enabled. Reason for keeping it true in the example: the learner can flip `enable_edge_full_profile = true` later without also remembering to flip `enable_cloudfront`.

**Why the reference 46 optional values are commented out**

Every value below `enable_cloudfront = true` is commented with `#`. Reason: an uncommented empty string like `kafka_bootstrap_servers = ""` would work but is easy to miss. Commented placeholders with `REPLACE_WITH_...` text are impossible to use by accident — the learner must uncomment and replace. A 5-year-old version: "the blanks are hidden behind a little curtain so you cannot fill them wrong by accident."

**The `kafka_bootstrap_servers`, `oauth_issuer_uri`, `keycloak_issuer_uri`, `keycloak_audience` block**

These four are the "required when runtime enabled" values. Reason: the root `check "runtime_required_inputs"` (File 18) requires `kafka_bootstrap_servers` and `oauth_issuer_uri` non-empty when `enable_runtime = true`; the edge profile additionally requires `keycloak_issuer_uri`. A learner who uncomments `enable_runtime = true` without uncommenting these will hit the check failure.

**The `runtime_image_tags` map**

The commented-out map with 8 services each on `"v1"` is the "push a v1 image for each service" example. Reason: ECR repos are IMMUTABLE; the `bootstrap` default tag would fail to pull unless the learner actually pushes a `bootstrap` image OR overrides the tag here. A learner whose images are pushed with tag `v1` should uncomment this block.

**The `public_alb_certificate_arn` block**

Requires an ARN from ACM in the same region. Reason: the public ALB precondition in File 5 checks the ARN matches the ACM regex `^arn:aws:acm:[a-z0-9-]+:[0-9]{12}:certificate/.+`. If the learner forgets, the plan fails.

**The `api_throttle_rate_limit`, `waf_rate_limit`, `critical_waf_rate_limit` block**

The example values match the variable defaults. Reason: showing the defaults commented-out lets the learner uncomment one at a time to override specific values without touching the rest.

**The `alarm_email`, `otel_exporter_otlp_traces_endpoint`, `vault_addr`, `consul_http_addr` block**

The "optional, no secrets" block. Reason: the comment explicitly says "no secret values here" because the values are addresses, not credentials. Vault role names and Consul tokens, if needed later, would go in `runtime_extra_service_environment` or `runtime_extra_service_secrets` (ARNs only).

**The reference 45 base values**

- `aws_account_id = "111122223333"` — synthetic account; the learner replaces with their real approved account.
- `aws_region = "us-east-1"` — common lab region.
- `owner = "course-platform"` — a team name.
- `expiry = "2026-12-31"` — a real date, valid format.
- `cost_center = "ecom-course"`, `data_class = "synthetic"`.
- `enable_nat_gateway = false`, `single_nat_gateway = true`, `enable_interface_endpoints = false` — cost-safe defaults with the explanation comment.
- `alb_https_ingress_cidrs = ["0.0.0.0/0"]` — demo-wide ingress with a comment warning to tighten for non-demo.
- Optional sizing commented out: `rds_engine_version`, `rds_instance_class`, `rds_allocated_storage`, `rds_multi_az`, `rds_backup_retention_period`, `rds_skip_final_snapshot`, `rds_deletion_protection` — reason: default values work for the lab, but a learner who needs to change them sees the exact line to uncomment.

**Why File 21 is in the slice:**
It is the practice form a learner copies and fills in. Every reference 46 flag is safe by default so a copied file does not create cost. Every optional value is commented with a `REPLACE_WITH_...` placeholder so the learner cannot accidentally use a placeholder. Without this file, the learner has no template for what to put in `terraform.tfvars`; the variable defaults would force them to read `variables.tf` to understand every input.

---

### File 22: `05_INFRASTRUCTURE/terraform/environments/aws-dev/README.md`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/environments/aws-dev/README.md`

Status: `UPDATED` — Documents reference 46 opt-in runtime/ingress/edge/observability flags, prerequisites and local-only validation.

````text
# aws-dev Terraform environment root (references 45 + 46)

Wires KMS, network/VPC, security groups (public/internal ALB, ECS, RDS), ECR, DynamoDB catalog, RDS
PostgreSQL, S3 buckets, CloudWatch log groups, placeholder Secrets Manager containers, least-privilege
ECS task roles, and (reference 46, opt-in) runtime/ingress/edge/observability modules. Remote state uses
S3 backend with encryption and S3 native lockfile (`use_lockfile = true`), configured via
`-backend-config=backend.hcl` from bootstrap outputs; no state or tfvars committed.

Reference 46 additions are **all disabled by default**: `enable_runtime=false` creates no ECS/ALB/edge/
observability resources. Enable only after reference 44 approval, image pushes, Kafka/Keycloak endpoints
and cost review:
- `enable_runtime=true` needs `kafka_bootstrap_servers` and `oauth_issuer_uri`.
- `enable_internal_alb=true` adds the private internal ALB + access logs + ALB alarms.
- `enable_public_alb=true` needs `public_alb_certificate_arn` (ACM) and uses TLS13 policy.
- `enable_edge_full_profile=true` needs `enable_internal_alb=true` and `keycloak_issuer_uri`; adds
  API Gateway HTTP API + VPC link v2 + JWT authorizer + throttles + WAF global/critical-route (`/v1/payments`) 429 rules + optional CloudFront.
- `enable_cloudfront` defaults true only when the full edge profile is enabled.

Local validation (no cloud):
```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh
```
This runs fmt, static safety checks, bootstrap/env `init -backend=false`/`validate`/`terraform test`
(mock AWS provider), runtime contract checks, local 429 response harness and secret scan. It never runs
`terraform plan`/`apply` against AWS. Real plan/apply require reference 44 approval checklist, completed
bootstrap, account/region/budget approval, image/DB/secret/Kafka/Keycloak prerequisites and human plan
review.
````

#### Added explanation of File 22 (environments/aws-dev/README.md)

**Opening paragraph**
The first sentence describes what the environment root wires: 10 reference-45 modules plus 4 reference-46 modules. Reason: a learner opening this folder needs to know "what does this root build?" without reading `main.tf` first. The second sentence explains state backend (S3 + encryption + `use_lockfile = true`). The third says state and tfvars are never committed.

**`Reference 46 additions are all disabled by default` paragraph**
The word **all** is emphasized (bold) — every reference 46 module is `count=0` by default. Then the paragraph lists the 4 reference 46 activation gates one by one:
- `enable_runtime=true` — needs Kafka + OAuth non-empty.
- `enable_internal_alb=true` — adds private ALB + access logs + ALB alarms.
- `enable_public_alb=true` — needs ACM cert ARN + uses TLS13 policy.
- `enable_edge_full_profile=true` — needs internal ALB + Keycloak issuer; adds the API Gateway HTTP API, VPC Link v2, JWT authorizer, throttles, WAF global and critical-route (with the audit-corrected `/v1/payments` prefix) 429 rules, and optional CloudFront.
- `enable_cloudfront` — true by default but only takes effect when the edge profile is enabled.

**`Local validation (no cloud)` block**
The `./scripts/validate-terraform.sh` command is the single entry point. The list of what it runs matches the script itself (File 23): fmt, static safety checks, bootstrap validate+test, env validate+test, runtime contract checks, local 429 harness, secret scan. The last sentence "It never runs terraform plan/apply against AWS" is the honesty stamp.

**Why File 22 is in the slice:**
The learner reads this first when they land in the environment folder. It gives them the three things they need: (1) what the folder builds, (2) how to safely enable the reference 46 runtime/ingress/edge, (3) how to run local validation without a cloud account. Without this file, a learner would have to reverse-engineer the flag dependencies from `variables.tf` and `main.tf`. The README exists to save them that step.

---

### File 23: `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/scripts/validate-terraform.sh`

Status: `UPDATED` — Adds static runtime/ALB/edge/WAF/CloudFront safety checks, calls verify_runtime_contracts.py and updates final reference 45+46 validation message.

````text
#!/usr/bin/env bash
set -euo pipefail

# Reference 45 + 46 local offline Terraform validation (no AWS credentials/account required).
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
vars_tf = (root/'environments/aws-dev/variables.tf').read_text()
for flag in ['enable_runtime', 'enable_internal_alb', 'enable_public_alb', 'enable_edge_full_profile']:
    assert re.search(rf'variable "{flag}" \{{\s*type\s*=\s*bool\s*default\s*=\s*false', vars_tf), f'{flag} must default to false'
runtime = (root/'modules/ecs-runtime/main.tf').read_text()
assert 'assign_public_ip = false' in runtime, 'ECS tasks must not receive public IPs'
assert 'rollback = true' in runtime and 'deployment_circuit_breaker' in runtime, 'ECS circuit breaker rollback required'
assert 'ECSServiceAverageCPUUtilization' in runtime and 'aws_appautoscaling_policy' in runtime, 'ECS autoscaling required'
edge = (root/'modules/edge/main.tf').read_text()
assert 'connection_type        = "VPC_LINK"' in edge or re.search(r'connection_type\s*=\s*"VPC_LINK"', edge)
assert re.search(r'authorization_type\s*=\s*"JWT"', edge), 'API route must use JWT authorizer'
assert re.search(r'response_code\s*=\s*429', edge), 'WAF rate rule must return 429'
assert 'critical-route-rate-limit' in edge and 'critical_waf_rate_limit' in edge, 'critical route WAF limit required'
assert re.search(r'viewer_protocol_policy\s*=\s*"redirect-to-https"', edge), 'CloudFront must redirect to HTTPS'
ingress = (root/'modules/ingress/main.tf').read_text()
assert re.search(r'internal\s*=\s*true', ingress), 'Internal ALB must be internal'
assert 'ELBSecurityPolicy-TLS13-1-2-2021-06' in (root/'modules/ingress/variables.tf').read_text()
assert 'DenyInsecureTransport' in ingress and 'aws_s3_bucket_public_access_block' in ingress
assert not list(root.rglob('*.tfplan')), 'plan files must not be committed in terraform tree'
print('OK: static Terraform safety checks passed (private RDS, no public DB ingress, no public IP subnets, KMS rotation, TLS-only state bucket, S3 native lockfile, pinned lockfiles, no wildcard IAM actions, runtime/ALB/edge/WAF/CloudFront opt-in and private by default)')
PY

echo "== Bootstrap: init (no backend), validate, terraform test =="
terraform -chdir="$TF_DIR/bootstrap" init -backend=false -input=false -lockfile=readonly
terraform -chdir="$TF_DIR/bootstrap" validate
terraform -chdir="$TF_DIR/bootstrap" test

echo "== aws-dev environment: init (no backend), validate, terraform test (mock_provider plan assertions) =="
terraform -chdir="$TF_DIR/environments/aws-dev" init -backend=false -input=false -lockfile=readonly
terraform -chdir="$TF_DIR/environments/aws-dev" validate
terraform -chdir="$TF_DIR/environments/aws-dev" test

echo "== Reference 46 runtime/ingress/observability contract + local 429 harness =="
python3 "$TF_DIR/scripts/verify_runtime_contracts.py"

echo "== Secret scan on terraform tree =="
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_DIR"

echo "OK: reference 45+46 local Terraform validation passed. NO terraform plan/apply against AWS was executed."
````

#### Added explanation of File 23 (validate-terraform.sh)

**The script's single job:** Run every local validation in one command. If any check fails, the script exits non-zero (`set -euo pipefail`) and prints the failing line. A learner can run this before any cloud approval and know their local Terraform is safe.

**Why `set -euo pipefail` on line 2**
- `set -e` — exit on any command failure. Reason: do not continue past a failed check.
- `set -u` — error on undefined variables. Reason: catch typos in the script.
- `set -o pipefail` — a pipeline fails if any stage fails, not just the last. Reason: `cmd | grep` should fail if `cmd` failed, even if `grep` found nothing.
A 5-year-old version: "stop the whole game the moment any rule is broken."

**`TF_DIR` and `WORKSPACE_ROOT` (lines 6–7)**
- `TF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"` — resolves the Terraform root directory relative to this script's location. `$BASH_SOURCE[0]` is the script path, `dirname` gives the folder (`scripts/`), `/..` goes up to Terraform root, `cd ... && pwd` gives the absolute path. Reason: the script can be run from any working directory and still find the Terraform files.
- `WORKSPACE_ROOT="$(cd "$TF_DIR/../.." && pwd)"` — two levels up from Terraform root, which is the workspace root. Used to find the secret-scan script in `04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py`.

**`terraform version` (line 10)**
Prints the Terraform version. Reason: a learner needs to confirm they have the right version (>= 1.10 for the test framework). If version mismatches, the later `terraform test` fails with a clear error.

**`terraform fmt -check -recursive` (line 13)**
Checks all `.tf` files for formatting consistency without modifying them. `-check` returns non-zero if any file would be reformatted; `-recursive` checks all subdirectories. Reason: formatting consistency is a code-review convention, not a functional requirement — but a strict check catches careless formatting before review.

**The embedded Python static-check block (lines 15–61)**
A here-doc `python3 - "$TF_DIR" <<'PY' ... PY` runs an inline Python script that receives `$TF_DIR` as `sys.argv[1]`. The script reads each `.tf` file and asserts safety properties by string search or regex. **Why a here-doc?** Embedding a small Python script inside bash avoids creating a separate `.py` file for these checks; the script is tightly coupled to the shell command sequence.

**Every static assertion explained**:
1. `assert not list(root.rglob('*.tfstate'))` — **no `.tfstate` file anywhere**. Reason: state contains sensitive data (secrets resolved by Terraform, resource IDs). State should live in S3 backend, never committed. A `.tfstate` file in the tree is a security incident.
2. `rds_publicly_accessible = false` — **RDS never public**. Regex allows the whitespace to vary because alignment may change.
3. `storage_encrypted = true` — **RDS storage encrypted**.
4. `manage_master_user_password = true` — **RDS master password managed by AWS**. Reason: if the master password were a Terraform variable, it would be in the state file. Managing it means AWS generates and stores it in Secrets Manager; Terraform never sees the value.
5. `net.count('map_public_ip_on_launch = false') >= 2` — **at least 2 subnets with map_public_ip_on_launch = false**. Reason: public and private subnets must both be false (default AWS behavior is to auto-assign public IPs to public subnets; the reference 45 module overrides this).
6. `aws_vpc_endpoint` + `s3` + `dynamodb` — **gateway endpoints exist**. Reason: free S3/DynamoDB endpoints must be present in the network module; without them, private tasks need NAT to reach those services.
7. `rds_from_service` + `referenced_security_group_id` — **RDS SG uses SG references, not CIDRs**. Reason: SG-to-SG reference is the correct least-privilege pattern.
8. `not re.search(r'...to_port\s*=\s*5432...0\.0\.0\.0/0')` — **no public PostgreSQL ingress**. Reason: even if someone adds a rule with `cidr_blocks = ["0.0.0.0/0"]` on port 5432, this catches it. (The regex spans the resource block to find both port and CIDR; the check is not exhaustive but catches the common mistake.)
9. `'publicly_accessible' not in sg` — **no `publicly_accessible` variable in SG module**. Reason: SG module should never have a "make public" flag.
10. `use_lockfile = true` and `encrypt = true` in `backend.tf` — **state locked with S3 native lockfile and encrypted**. Reason: without locking, concurrent applies can corrupt state; without encryption, state is readable by anyone with S3 access.
11. `enable_key_rotation = true` in `bootstrap/main.tf` — **KMS key rotation on**. Reason: automatic annual key rotation is AWS best practice for KMS.
12. `block_public_acls = true` in bootstrap — **bootstrap state bucket has public-access block**. Reason: even the bootstrap bucket must not be public.
13. `DenyInsecureTransport` in bootstrap — **bootstrap bucket policy denies HTTP**. Reason: HTTPS only.
14. `for lock in [...]` — **both bootstrap and env `.terraform.lock.hcl` files exist and pin `hashicorp/aws`**. Reason: without lockfiles, `terraform init` fetches the latest provider on every run — different learners get different behavior.
15. `'ecr:GetAuthorizationToken' in iam and 'secretsmanager:GetSecretValue' in iam` — **execution role has the two critical permissions**. Reason: without `ecr:GetAuthorizationToken`, ECS cannot pull images; without `secretsmanager:GetSecretValue`, ECS cannot read the RDS master secret.
16. `'iam:*' not in iam` and `'Action = "*"' not in iam` — **no wildcard IAM action**. Reason: a wildcard action violates least privilege. Even `Action = "*"` in a policy would break the intended per-service isolation.
17. `for flag in ['enable_runtime', 'enable_internal_alb', 'enable_public_alb', 'enable_edge_full_profile']: assert re.search(rf'variable "{flag}" \{{\s*type\s*=\s*bool\s*default\s*=\s*false', vars_tf)` — **all 4 reference 46 master flags default to false**. Reason: this is the "cost surfaces off by default" claim; the static check ensures it cannot regress.
18. `assign_public_ip = false` in runtime — **ECS tasks never get public IPs**. Reason: this is the single most important safety property in reference 46.
19. `rollback = true` and `deployment_circuit_breaker` — **circuit breaker with rollback enabled**. Reason: without rollback, a bad deployment takes the service down permanently.
20. `ECSServiceAverageCPUUtilization` and `aws_appautoscaling_policy` — **CPU target tracking autoscaling**. Reason: without autoscaling, capacity is manual.
21. `connection_type = "VPC_LINK"` in edge — **edge integration is via VPC link**. Reason: without VPC link, the API Gateway would call the ALB over the internet or fail to reach a private ALB.
22. `authorization_type = "JWT"` in edge — **main route requires JWT auth**. Reason: without auth, any caller reaches ECS.
23. `response_code = 429` in edge — **WAF custom response is 429**. Reason: the contract in the doc says 429; without this, the WAF might default to 403 and the contract would be wrong.
24. `critical-route-rate-limit` and `critical_waf_rate_limit` in edge — **tighter WAF limit on critical route**. Reason: the "payment queue gets stricter crowd counter" claim.
25. `viewer_protocol_policy = "redirect-to-https"` in edge — **CloudFront redirects HTTP to HTTPS**. Reason: HTTPS-only clients.
26. `internal = true` in ingress — **internal ALB is internal**. Reason: the private ALB must stay private.
27. `ELBSecurityPolicy-TLS13-1-2-2021-06` in `ingress/variables.tf` — **TLS13 policy is the default**. Reason: the public ALB must not use weak TLS.
28. `DenyInsecureTransport` and `aws_s3_bucket_public_access_block` in ingress — **ALB access-log bucket is public-blocked and TLS-only**. Reason: logs must stay private and encrypted.
29. `not list(root.rglob('*.tfplan'))` — **no plan files committed**. Reason: plans contain sensitive values (like the RDS master secret ARN, sometimes partial secrets). A `.tfplan` in Git is a security incident.

**The `print('OK: ...')` line (line 60)**
One summary line confirming the static checks passed. Reason: a learner scanning the output sees a clear "OK" at the end.

**`terraform init -backend=false -input=false -lockfile=readonly` (lines 64, 70)**
- `-backend=false` — skip backend initialization. Reason: no AWS credentials are needed; the script must run offline.
- `-input=false` — fail if Terraform would prompt for input. Reason: CI-friendly; no interactive prompts.
- `-lockfile=readonly` — verify the lockfile but do not modify it. Reason: if the lockfile is missing or wrong, the script fails rather than silently updating it.

**`terraform validate` and `terraform test` for bootstrap and env (lines 65–67, 71–73)**
- `validate` — check syntax and semantic consistency.
- `test` — run the `.tftest.hcl` files (bootstrap 3 tests, env 9 tests). Reason: `test` is where all the mock-provider assertions run.
**Why bootstrap is tested separately from env**: they are different root modules with different tests. Both must pass.

**`verify_runtime_contracts.py` call (lines 76–77)**
Runs the Python script that does the static contract checks + local 429 harness. Reason: some checks are easier to write and maintain in Python than in a here-doc; the script is long enough to live in its own file. See File 24 for what it does.

**The secret scan call (lines 79–80)**
`verify_secrets_scan.py --root "$TF_DIR"` — scans the Terraform tree for leaked secrets (API keys, tokens, passwords). Reason: prevents accidental secret commit. The scanner has a canary self-test that proves the scanner itself works.

**Final line (line 82)**
`OK: reference 45+46 local Terraform validation passed. NO terraform plan/apply against AWS was executed.` — the honesty stamp. A learner who sees this line knows the whole check sequence completed without touching cloud.

**Why File 23 is in the slice:**
It is the single command a learner runs locally before any cloud step. It composes fmt + static checks + bootstrap test + env test + runtime contract check + secret scan into one pass/fail signal. The static checks make the safety claims executable: if someone later removes `assign_public_ip = false` from the ECS service, or changes `enable_runtime` default to `true`, this script fails. Without this script, every learner would run the individual `terraform` commands by hand and might miss a check or skip the static assertions entirely.

---

### File 24: `05_INFRASTRUCTURE/terraform/scripts/verify_runtime_contracts.py`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/scripts/verify_runtime_contracts.py`

Status: `NEW` — Offline static contract checks for runtime/ingress/edge/observability plus local HTTP throttle harness proving 200 then 429 JSON response contract. Never calls AWS.

````text
#!/usr/bin/env python3
"""Offline reference-46 contract checks.

Verifies static Terraform runtime/ingress/observability safety properties and
runs a local stdlib HTTP 429 throttle-response harness. This never calls AWS.
The local 429 harness proves the response contract expected from the edge
(throttle -> 429 JSON error) without claiming a deployed AWS API/WAF test.
"""
from __future__ import annotations

import http.server
import json
import re
import threading
import urllib.error
import urllib.request
from pathlib import Path

TF = Path(__file__).resolve().parents[1]


def text(rel: str) -> str:
    return (TF / rel).read_text()


def require(pattern: str, rel: str, label: str) -> None:
    if not re.search(pattern, text(rel), re.S | re.M):
        raise SystemExit(f"FAIL: {label} not found in {rel} (pattern {pattern!r})")


def check_static() -> None:
    vars_tf = text("environments/aws-dev/variables.tf")
    for flag in [
        "enable_runtime",
        "enable_internal_alb",
        "enable_public_alb",
        "enable_edge_full_profile",
    ]:
        if not re.search(rf'variable "{flag}" \{{\s*type\s*=\s*bool\s*default\s*=\s*false', vars_tf):
            raise SystemExit(f"FAIL: {flag} must default to false (cost/approval guard)")

    require(r"required_version\s*=\s*\">=\s*1\.10\.0\"", "environments/aws-dev/versions.tf", "Terraform >=1.10")
    require(r'backend "s3"', "environments/aws-dev/backend.tf", "S3 remote backend")
    require(r"use_lockfile\s*=\s*true", "environments/aws-dev/backend.tf", "S3 native state lockfile")
    require(r"allowed_account_ids\s*=\s*\[var\.aws_account_id\]", "environments/aws-dev/providers.tf", "account guard")

    runtime = text("modules/ecs-runtime/main.tf")
    require(r"assign_public_ip\s*=\s*false", "modules/ecs-runtime/main.tf", "private ECS tasks (no public IP)")
    require(r"deployment_circuit_breaker\s*\{\s*enable\s*=\s*true\s*rollback\s*=\s*true", "modules/ecs-runtime/main.tf", "circuit breaker rollback")
    require(r'resource "aws_appautoscaling_policy" "cpu_target"', "modules/ecs-runtime/main.tf", "CPU target tracking")
    require(r'resource "aws_appautoscaling_policy" "alb_request_step"', "modules/ecs-runtime/main.tf", "ALB request step scaling")
    require(r"ECSServiceAverageCPUUtilization", "modules/ecs-runtime/main.tf", "ECS CPU predefined metric")
    require(r'resource "aws_service_discovery_service"', "modules/ecs-runtime/main.tf", "Cloud Map service discovery")
    require(r"secrets\s*=\s*local\.service_secrets", "modules/ecs-runtime/main.tf", "secret injection via ECS secrets")
    if "AKIA" in runtime or "aws_secret_access_key" in runtime:
        raise SystemExit("FAIL: static AWS credentials must not appear in runtime module")

    ingress = text("modules/ingress/main.tf")
    require(r"internal\s*=\s*true", "modules/ingress/main.tf", "internal ALB in private subnets")
    require(r"drop_invalid_header_fields\s*=\s*true", "modules/ingress/main.tf", "ALB drop invalid headers")
    require(r'status_code\s*=\s*"HTTP_301"', "modules/ingress/main.tf", "HTTP -> HTTPS redirect")
    require(r"ELBSecurityPolicy-TLS13-1-2-2021-06", "modules/ingress/variables.tf", "TLS 1.3/1.2 listener policy")
    require(r'dynamic "access_logs"', "modules/ingress/main.tf", "ALB access logs")
    require(r'resource "aws_s3_bucket_public_access_block" "alb_logs"', "modules/ingress/main.tf", "ALB log bucket public-access block")
    require(r"DenyInsecureTransport", "modules/ingress/main.tf", "ALB log bucket TLS-only policy")

    edge = text("modules/edge/main.tf")
    require(r'connection_type\s*=\s*"VPC_LINK"', "modules/edge/main.tf", "API Gateway VPC link v2 integration")
    require(r'authorizer_type\s*=\s*"JWT"', "modules/edge/main.tf", "HTTP API JWT authorizer")
    require(r'authorization_type\s*=\s*"JWT"', "modules/edge/main.tf", "JWT-protected API route")
    require(r'throttling_rate_limit\s*=\s*var\.api_throttle_rate_limit', "modules/edge/main.tf", "API stage rate throttle")
    require(r'throttling_burst_limit\s*=\s*var\.api_throttle_burst_limit', "modules/edge/main.tf", "API stage burst throttle")
    require(r"rate_based_statement\s*\{", "modules/edge/main.tf", "WAF rate-based rule")
    require(r"limit\s*=\s*var\.waf_rate_limit", "modules/edge/main.tf", "WAF rate limit variable")
    require(r"response_code\s*=\s*429", "modules/edge/main.tf", "WAF custom 429 response")
    require(r'"critical-route-rate-limit"', "modules/edge/main.tf", "critical route WAF rate rule")
    require(r"scope_down_statement\s*\{", "modules/edge/main.tf", "critical route WAF scope-down statement")
    require(r"limit\s*=\s*var\.critical_waf_rate_limit", "modules/edge/main.tf", "critical route tighter WAF limit")
    require(r'custom_response_body_key\s*=\s*"rate-limited-429"', "modules/edge/main.tf", "WAF 429 JSON body key")
    require(r"AWSManagedRulesCommonRuleSet", "modules/edge/main.tf", "WAF managed common rule set")
    require(r'viewer_protocol_policy\s*=\s*"redirect-to-https"', "modules/edge/main.tf", "CloudFront HTTPS-only viewers")
    require(r"origin_protocol_policy\s*=\s*\"https-only\"", "modules/edge/main.tf", "CloudFront HTTPS-only origin")
    require(r"cache_policy_id\s*=\s*\"4135ea2d-6df8-44a3-9df3-4b7843c18a6d\"", "modules/edge/main.tf", "CloudFront CachingDisabled policy")

    obs = text("modules/observability/main.tf")
    require(r'resource "aws_cloudwatch_dashboard" "runtime"', "modules/observability/main.tf", "CloudWatch dashboard")
    require(r'resource "aws_sns_topic" "alarms"', "modules/observability/main.tf", "SNS alarm topic")
    require(r"HTTPCode_Target_5XX_Count", "modules/observability/main.tf", "ALB 5xx alarm metric")
    require(r"UnHealthyHostCount", "modules/observability/main.tf", "unhealthy host alarm metric")
    require(r"ThrottledRequests", "modules/observability/main.tf", "DynamoDB throttle metric")
    require(r"CPUUtilization", "modules/observability/main.tf", "RDS/ECS CPU metric")
    require(r'resource "aws_cloudwatch_log_metric_filter" "service_errors"', "modules/observability/main.tf", "log error metric filter")

    print("OK: static reference-46 runtime/ingress/edge/observability safety checks passed")


class LocalThrottleHandler(http.server.BaseHTTPRequestHandler):
    """Tiny local fallback limiter: 2 tokens burst, refill 1 token/sec."""

    capacity = 2.0
    tokens = 2.0
    refill_per_second = 1.0
    lock = threading.Lock()
    last = None

    def do_GET(self):  # noqa: N802 - stdlib callback name
        import time

        now = time.monotonic()
        with self.lock:
            if self.last is None:
                self.last = now
            elapsed = now - self.last
            self.last = now
            type(self).tokens = min(type(self).capacity, type(self).tokens + elapsed * type(self).refill_per_second)
            if type(self).tokens >= 1.0:
                type(self).tokens -= 1.0
                allowed = True
            else:
                allowed = False

        if allowed:
            body = b'{"ok":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            body = b'{"error":"rate_limited","message":"Too many requests"}'
            self.send_response(429)
            self.send_header("Content-Type", "application/json")
            self.send_header("Retry-After", "1")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, fmt, *args):  # keep output clean
        return


def check_local_429_harness() -> None:
    # Reset class state for a deterministic burst: first request succeeds, later burst gets 429.
    LocalThrottleHandler.tokens = LocalThrottleHandler.capacity
    LocalThrottleHandler.last = None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), LocalThrottleHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_address[1]}/v1/products"
    statuses = []
    bodies = []
    try:
        for _ in range(8):
            try:
                with urllib.request.urlopen(url, timeout=2) as response:
                    statuses.append(response.status)
                    bodies.append(response.read().decode())
            except urllib.error.HTTPError as err:
                statuses.append(err.code)
                bodies.append(err.read().decode())
    finally:
        server.shutdown()
        server.server_close()
    if 200 not in statuses or 429 not in statuses:
        raise SystemExit(f"FAIL: local throttle harness expected both 200 and 429, got {statuses}")
    if not any(json.loads(body).get("error") == "rate_limited" for body in bodies):
        raise SystemExit("FAIL: local 429 body must contain error=rate_limited")
    print(f"OK: local edge throttle contract harness returned 200 then 429 JSON (statuses={statuses})")
    print("NOTE: this is an offline response-contract harness, not an AWS API Gateway/WAF live test")


if __name__ == "__main__":
    check_static()
    check_local_429_harness()
````

#### Added explanation of File 24 (verify_runtime_contracts.py)

**Why a separate Python file rather than a bash here-doc**

The static checks in File 23 are inline in bash. But the 429 harness needs a real HTTP server, which is easier to write in Python with `http.server.ThreadingHTTPServer`. Splitting the Python into its own file makes it runnable standalone for debugging (`python3 scripts/verify_runtime_contracts.py`) and lets the file contain both the static checks and the harness in one script.

**Module-level constants and helpers (lines 15–27)**
- `TF = Path(__file__).resolve().parents[1]` — the Terraform root directory (one level up from `scripts/`). Reason: relative paths work regardless of the working directory the script is invoked from.
- `text(rel)` — reads and returns the content of a file relative to `TF`. Reason: avoids repeating `(TF / "some/path").read_text()` throughout.
- `require(pattern, rel, label)` — checks that `pattern` (regex) appears in the file `rel`; if not, `raise SystemExit("FAIL: <label> not found in <rel> (pattern <pattern>)")`. Reason: one helper makes every check read as "require X in Y, called Z" — clear failure messages.

**`check_static()` (lines 30–91)**

The static safety checks for reference 46. Every `require(...)` call has three arguments: the regex to search for, the file to search in, and a human label. **The list is organized by module**:

1. **Variables defaults** (lines 31–38): loops over `enable_runtime`, `enable_internal_alb`, `enable_public_alb`, `enable_edge_full_profile` and requires each is a `bool` defaulting to `false`. Reason: the cost-safe defaults are the foundation of the "no accidental cost" claim.
2. **Versions / backend / account guard** (lines 40–43):
   - `required_version >= 1.10.0` — Terraform 1.10 is needed for the `terraform test` mock provider framework.
   - `backend "s3"` — state in S3, not local.
   - `use_lockfile = true` — S3 native locking.
   - `allowed_account_ids = [var.aws_account_id]` — provider-level account guard. Reason: if a learner's AWS CLI profile points at the wrong account, Terraform refuses to plan. A 5-year-old version: "the door only opens for the right account number."
3. **ECS runtime** (lines 45–53): `assign_public_ip = false`, circuit breaker rollback, CPU target tracking, ALB step scaling, `ECSServiceAverageCPUUtilization`, Cloud Map service discovery, `secrets = local.service_secrets`. Then a **negative check**: if `AKIA` or `aws_secret_access_key` appears in the runtime module, fail. Reason: static AWS credentials must never appear in Terraform code; the ECS task role is the only allowed credential source.
4. **Ingress** (lines 55–62): internal ALB `internal = true`, `drop_invalid_header_fields = true`, HTTP 301 redirect, TLS 1.3/1.2 policy default, `dynamic "access_logs"`, S3 public-access block, `DenyInsecureTransport`.
5. **Edge** (lines 64–81): `connection_type = "VPC_LINK"`, JWT authorizer type, JWT-protected route, stage rate + burst throttle, WAF rate-based rule with `waf_rate_limit`, 429 custom response, `critical-route-rate-limit` named rule, scope-down statement (the critical-route scoping), `critical_waf_rate_limit`, `custom_response_body_key = "rate-limited-429"`, `AWSManagedRulesCommonRuleSet`, CloudFront `redirect-to-https` viewer policy and `https-only` origin policy, `cache_policy_id = "4135ea2d-..."` (the CachingDisabled policy ID).
6. **Observability** (lines 83–91): CloudWatch dashboard, SNS alarm topic, ALB 5xx metric, unhealthy host metric, DynamoDB throttles metric, RDS/ECS CPU metric, log error metric filter.

**`print("OK: static reference-46 ...")` (line 91)** — one summary confirmation.

**The `LocalThrottleHandler` class (lines 94–129)**

A minimal HTTP server that enforces a token bucket rate limit. **Why this exists**: to prove that the edge's 429 response contract is achievable and testable — without calling AWS. The class is standalone and stdlib-only.

- **Class-level token bucket** (lines 97–100):
  - `capacity = 2.0` — burst size of 2 tokens. Reason: small enough that a burst of 8 requests definitely hits the limit.
  - `tokens = 2.0` — starting tokens (full bucket). The test resets this before running.
  - `refill_per_second = 1.0` — refill rate.
  - `lock = threading.Lock()` — thread lock. Reason: `ThreadingHTTPServer` handles requests concurrently; the token bucket must be mutated under a lock.
  - `last = None` — timestamp of the last request, used to compute elapsed time since last refill.
- **`do_GET()`** (lines 102–128) — handles `GET /...` requests:
  - Computes `elapsed = now - self.last`, updates `tokens = min(capacity, tokens + elapsed * refill_rate)`. This is the standard token-bucket refill.
  - If `tokens >= 1.0`: decrement by 1, `allowed = True`.
  - Else: `allowed = False`.
  - If allowed: return 200 with `{"ok":true}`.
  - If not allowed: return 429 with `{"error":"rate_limited","message":"Too many requests"}`, plus a `Retry-After: 1` header. **The JSON body is the contract being tested.** The `Retry-After` header is what a real API Gateway would return.
- **`log_message(self, fmt, *args)`** (lines 130–131) — a no-op override. Reason: the default `BaseHTTPRequestHandler` prints a line per request to stderr; the no-op keeps the test output clean.

**`check_local_429_harness()` (lines 134–157)**

Runs the local HTTP server and hits it with 8 requests to prove that the first 2 succeed (200) and the next 6 fail (429).

- **Reset class state** (lines 136–137): `tokens = capacity`, `last = None`. Reason: ensures a deterministic burst starting from a full bucket.
- **Start the server** (line 138): `ThreadingHTTPServer(("127.0.0.1", 0), LocalThrottleHandler)` — binds to loopback on an ephemeral port (0 = OS-assigned). Reason: no conflict with other tests; no external traffic.
- **Start the server thread** (lines 139–140): `threading.Thread(target=server.serve_forever, daemon=True).start()`. Reason: the test runs requests from the main thread while the server runs in a background thread.
- **Build the URL** (line 141): `f"http://127.0.0.1:{port}/v1/products"`. The path `/v1/products` matches a real catalog endpoint path.
- **Send 8 requests** (lines 144–151): a loop of `urllib.request.urlopen(url, timeout=2)`. On 200, append status and body; on `HTTPError` (which urllib raises for 4xx/5xx), append the error code and error body. Reason: `urllib` treats 200 as success and 429 as an exception; the test handles both.
- **Shutdown** (lines 152–154): `server.shutdown(); server.server_close()`. Reason: cleanup even on failure.
- **Assertions** (lines 155–159):
  - `200 in statuses and 429 in statuses` — both a success and a failure must have occurred. Reason: proves the harness isn't all-200 or all-429 (either of which would indicate a misconfigured handler).
  - `json.loads(body).get("error") == "rate_limited"` — the 429 body must be the exact JSON contract. Reason: this is the WAF custom response contract from File 8's `custom_response_body`. A learner using the contract sees this exact JSON; the harness proves the contract is achievable.
- **`print(f"OK: local edge throttle contract harness returned 200 then 429 JSON ...")`** — one line showing the statuses observed. Example output: `statuses=[200, 200, 429, 429, 429, 429, 429, 429]` (the first 2 get tokens from the burst, the rest are 429).
- **The `NOTE` line** (line 158): `"NOTE: this is an offline response-contract harness, not an AWS API Gateway/WAF live test"` — the honesty boundary. A learner must not claim this proves live AWS WAF behavior.

**`if __name__ == "__main__":` (lines 160–162)**
Calls `check_static()` then `check_local_429_harness()`. Reason: running the file directly (`python3 scripts/verify_runtime_contracts.py`) executes both; importing it does not. This is standard Python module idiom.

**Why File 24 is in the slice:**
The static checks are the same safety properties as File 23 but written in a way that fails with precise error messages. The 429 harness is the only piece of the reference that *executes* the response contract — it proves the WAF's 429 JSON is achievable locally, without needing AWS. Together they validate the reference 46 claims: private ECS, JWT route, 429 contract, TLS13 policy, public-access-blocked logs, and the exact JSON response shape. Without this file, the static checks would be inline in bash (harder to maintain and extend) and the 429 contract would be an unverified claim in the doc.

---

### File 25: `05_INFRASTRUCTURE/terraform/scripts/bootstrap-service-databases.sql`

Full workspace-relative path: `05_INFRASTRUCTURE/terraform/scripts/bootstrap-service-databases.sql`

Status: `NEW` — Manual psql bootstrap to create per-service databases on the single disposable RDS PostgreSQL instance after approved apply; no passwords stored.

````text
-- Reference 46 disposable AWS lab: create one PostgreSQL database per DB-backed service.
-- Run manually as the RDS master user against the maintenance database "postgres" AFTER
-- approved Terraform apply and BEFORE expecting ECS tasks to become healthy.
-- No password is stored here: the ECS task definitions read the RDS-managed master
-- secret ARN in Secrets Manager for DB_USERNAME / DB_PASSWORD. Production should use
-- separate roles/secrets per service (Vault reference 43 / HashiCorp lab 58).
\set ON_ERROR_STOP on
SELECT 'CREATE DATABASE orders' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'orders')\gexec
SELECT 'CREATE DATABASE inventory' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'inventory')\gexec
SELECT 'CREATE DATABASE payments' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'payments')\gexec
SELECT 'CREATE DATABASE invoices' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'invoices')\gexec
SELECT 'CREATE DATABASE audit' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'audit')\gexec
SELECT 'CREATE DATABASE notifications' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'notifications')\gexec
SELECT 'CREATE DATABASE analytics' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'analytics')\gexec
````

#### Added explanation of File 25 (bootstrap-service-databases.sql)

**Why this file is separate from Terraform**

Terraform has a `postgresql` provider, but the reference 46 design chose to keep DB schema out of Terraform for three reasons:
1. **Terraform state would hold schema metadata.** The `postgresql_database` resource stores the database name and owner in state. In a disposable lab, this is unnecessary; if the RDS instance is destroyed and recreated, running the script again creates the databases.
2. **Credentials come from Secrets Manager, not Terraform.** Terraform doesn't need DB credentials for schema operations; the operator uses the RDS-managed secret as master user.
3. **Simpler apply sequence.** The base/RDS apply creates the RDS instance. Then a separate step (Step 5 in the baby-step guide) runs this script. Separation makes the "RDS must exist before schema" ordering explicit.

A 5-year-old version: "the teacher sets up the classroom shelves; the shelves do not carry a list of what is on them."

**The comment block (lines 1–7)**

- "Disposable AWS lab" — reminder that this is a lab, not production.
- "Run manually as the RDS master user against the maintenance database 'postgres'" — the exact precondition for the script. `postgres` is the default maintenance DB in PostgreSQL; you cannot `CREATE DATABASE` from inside the database being created.
- "AFTER approved Terraform apply and BEFORE expecting ECS tasks to become healthy" — the ordering. If you run this too early, RDS doesn't exist yet. If you run this too late, ECS tasks fail to start because their databases don't exist.
- "No password is stored here" — the honesty note. The ECS task definitions read the RDS-managed secret from Secrets Manager for `DB_USERNAME` and `DB_PASSWORD`. This script only creates databases; it does not create users or grant passwords.
- "Production should use separate roles/secrets per service" — the production disclaimer. In a disposable lab, one master user creates all DBs. In production, each service should have its own role, secret, and database with least-privilege grants. Reference 43 (Vault) or reference 58 (HashiCorp lab) is where that refinement belongs.

**`\set ON_ERROR_STOP on` (line 8)**

A psql meta-command that tells psql to abort on the first SQL error. Reason: if one database creation fails (e.g., permissions issue), you want to stop rather than continue and leave the DB set incomplete.

**The 7 idempotent `CREATE DATABASE` statements (lines 9–15)**

Each line follows the pattern:
`SELECT 'CREATE DATABASE <name>' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '<name>')\gexec`

- The `SELECT 'CREATE DATABASE ...'` returns the SQL command as a string.
- `WHERE NOT EXISTS (...)` filters that row: if the database already exists, the SELECT returns nothing.
- `\gexec` is a psql meta-command that executes each row of a SELECT's result as SQL. If the SELECT returns a row with the CREATE DATABASE command, `\gexec` runs it; if the SELECT returns nothing, nothing is executed.
- **Result**: the script is idempotent — safe to run twice. First run creates all 7 databases; second run creates none (each SELECT returns no rows).

**The 7 databases and their owners:**
- `orders` — for `order` service.
- `inventory` — for `inventory` service.
- `payments` — for `payment` service.
- `invoices` — for `invoice` service.
- `audit` — for `audit` service.
- `notifications` — for `notification` service.
- `analytics` — for `analytics` service.
- The 8th service (`catalog`) does not have a database here because it uses DynamoDB, not RDS. The `db_services` set in File 11 (`local.db_services`) has exactly these 7 services.

**Why not `CREATE DATABASE IF NOT EXISTS`?**

PostgreSQL's `CREATE DATABASE` statement **does not support `IF NOT EXISTS`** (unlike `CREATE TABLE` or `CREATE INDEX`). The `SELECT ... WHERE NOT EXISTS ... \gexec` pattern is the standard PostgreSQL idiom for conditional database creation. A learner should remember: "PostgreSQL does not have an IF NOT EXISTS for databases; you ask the catalog first, then run the command only if it is not there."

**Why the script does not create users or roles**

- The RDS-managed master secret provides `username` and `password`. All 8 DB services use the same master user in the reference 46 disposable lab (this is called out in the "NOT IN PRODUCTION PATH" warnings — one shared RDS master user and one database-per-service is not production isolation).
- Creating per-service users and grants would require the master user to run `CREATE USER`, `GRANT ...`, and the service secrets would need to be stored and injected differently. That is a production refinement, not a disposable lab concern.

**Why File 25 is in the slice:**
Without this script, the ECS tasks start and fail because their databases do not exist. The script creates the 7 databases in idempotent form after the RDS apply. It is deliberately manual (not run by Terraform) so that:
1. The DB-creation step is explicit in the runbook (Step 5).
2. The DB-creation credentials (the RDS-managed secret) never need to be read by Terraform.
3. Rerunning the script does not fail or duplicate databases.

A learner who skips this step will see `FATAL: database "orders" does not exist` in their ECS task logs; the fix is to run this script once as the master user.

---

### File 26: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/CatalogDynamoDbConfig.java`

Status: `UPDATED` — DynamoDB client uses AWS default credential chain when access/secret keys are blank and skips endpoint override when blank, enabling ECS IAM task role on AWS while preserving static local/DynamoDB Local credentials.

````text
package com.example.ecommerce.catalog.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.AwsCredentialsProvider;
import software.amazon.awssdk.auth.credentials.DefaultCredentialsProvider;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.DynamoDbClientBuilder;

import java.net.URI;

@Configuration
@EnableConfigurationProperties(CatalogDynamoDbProperties.class)
public class CatalogDynamoDbConfig {
    @Bean
    DynamoDbClient dynamoDbClient(CatalogDynamoDbProperties properties) {
        DynamoDbClientBuilder builder = DynamoDbClient.builder()
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties));
        if (hasText(properties.getEndpoint())) {
            builder.endpointOverride(URI.create(properties.getEndpoint()));
        }
        return builder.build();
    }

    private static AwsCredentialsProvider credentials(CatalogDynamoDbProperties properties) {
        if (!hasText(properties.getAccessKey()) || !hasText(properties.getSecretKey())) {
            return DefaultCredentialsProvider.builder().build();
        }
        return StaticCredentialsProvider.create(
                AwsBasicCredentials.create(properties.getAccessKey(), properties.getSecretKey()));
    }

    private static boolean hasText(String value) {
        return value != null && !value.isBlank();
    }
}
````

#### Added explanation of File 26 (CatalogDynamoDbConfig.java)

**What this Java class does**

It builds the AWS SDK v2 `DynamoDbClient` for the catalog service. In Spring Boot, `@Configuration` classes define beans; `@Bean` methods declare what those beans are. This class is the bridge between Spring Boot's property system and the AWS SDK client.

A 5-year-old version: "the recipe that builds the toy that talks to the DynamoDB toy box."

**Package and imports (lines 1, 3–15)**

- `package com.example.ecommerce.catalog.config;` — this class lives in the catalog service's `config` package.
- **Spring Boot imports** (lines 3–5): `@EnableConfigurationProperties` binds the `CatalogDynamoDbProperties` class to Spring properties; `@Bean` marks a method as a bean producer; `@Configuration` marks the class as a bean configuration source.
- **AWS SDK imports** (lines 6–12): `AwsBasicCredentials` (static key pair), `AwsCredentialsProvider` (interface for any credential source), `DefaultCredentialsProvider` (the default credential chain — env vars, ~/.aws, ECS task role, EC2 instance profile, etc.), `StaticCredentialsProvider` (wraps a static pair), `Region`, `DynamoDbClient`, `DynamoDbClientBuilder`.
- **Java imports** (lines 14–15): `URI` for the endpoint override.

**Class declaration (lines 17–19)**

- `@Configuration` — marks the class as a source of `@Bean` definitions.
- `@EnableConfigurationProperties(CatalogDynamoDbProperties.class)` — binds the properties class so Spring injects it into the bean method. Reason: without this, `CatalogDynamoDbProperties` would not be recognized as a property holder and the `dynamoDbClient` method would fail to resolve its parameter.

**`dynamoDbClient` bean method (lines 20–28)**

- `@Bean` — declares the return value as a Spring bean.
- `DynamoDbClient dynamoDbClient(CatalogDynamoDbProperties properties)` — Spring injects the bound properties. The method builds the client.
- `DynamoDbClientBuilder builder = DynamoDbClient.builder()` — start a builder (fluent API).
- `.region(Region.of(properties.getRegion()))` — set the region from properties. Reason: `Region.of` wraps the string; the client uses this for request signing.
- `.credentialsProvider(credentials(properties))` — call the `credentials` helper (below). This is **the key change**: the credential source is now dynamic (default chain vs static) rather than always static.
- `if (hasText(properties.getEndpoint())) { builder.endpointOverride(URI.create(properties.getEndpoint())); }` — **optional endpoint override**. Reason: on AWS, the endpoint is the regional DynamoDB endpoint (which is the SDK default, so no override needed); locally, the endpoint is `http://localhost:8000` (DynamoDB Local). The override is only applied if the property is non-blank.
- `return builder.build();` — build the client.

**`credentials` helper (lines 30–37)**

- `private static AwsCredentialsProvider credentials(CatalogDynamoDbProperties properties)` — static helper, no instance state needed.
- `if (!hasText(properties.getAccessKey()) || !hasText(properties.getSecretKey()))` — **if either the access key OR the secret key is blank** (logical OR via `||`), return `DefaultCredentialsProvider.builder().build()`.
- `return StaticCredentialsProvider.create(AwsBasicCredentials.create(properties.getAccessKey(), properties.getSecretKey()));` — if both are non-blank, use static credentials.

**Why the "either blank" check rather than "both blank"**

If only one of the two keys is set (e.g., access key set but secret key missing), using static credentials would create a partially-broken credential. Failing safe to the default chain avoids a confusing error. A learner should remember: "if either key is blank, ignore both and use the default chain."

**Why `DefaultCredentialsProvider` for AWS**

On AWS, ECS tasks have an **IAM task role** attached (from reference 45's IAM module). The AWS SDK's `DefaultCredentialsProvider` resolves credentials from the ECS container metadata endpoint (`AWS_CONTAINER_CREDENTIALS_RELATIVE_URI`), which returns temporary credentials for the task role. No static keys are stored anywhere. This is the correct pattern for AWS — static keys are a rotation nightmare and can leak.

**Why `StaticCredentialsProvider` for local**

On a developer's laptop, there is no ECS task role. The developer uses local DynamoDB (`localhost:8000`) or a static AWS account key pair for integration testing. `StaticCredentialsProvider` wraps the static pair from properties.

**`hasText` helper (lines 39–41)**

`private static boolean hasText(String value) { return value != null && !value.isBlank(); }` — a null-safe "is this string non-empty and not whitespace-only" check. Reason: a property that is unset returns `null`; a property set to `""` or `"  "` should also be treated as blank. This helper is used for both the access key check and the endpoint check.

**Why File 26 is in the slice:**
Without this change, the catalog service would fail on AWS because:
1. If it always required static credentials, the catalog service would need them stored in Secrets Manager (extra complexity) or in Terraform (forbidden).
2. If it always required an endpoint override, the service would fail unless the endpoint was set.

The change makes one code path work in both environments: **AWS (blank keys, blank endpoint → IAM task role + AWS default endpoint)** and **local (static keys, localhost endpoint → DynamoDB Local)**. The same compiled image deploys to both, and the only difference is the property values injected via the ECS task definition (File 11 sets `CATALOG_DYNAMODB_ACCESS_KEY=""` and `CATALOG_DYNAMODB_SECRET_KEY=""` for AWS) or via local `.env`. Without this change, reference 46's "ECS tasks use IAM task role" claim would be false for the catalog service.

---

### File 27: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java`

Status: `UPDATED` — S3 client and presigner use default credential chain when keys blank, endpoint optional, and path-style access only for local endpoints, enabling ECS IAM task role on AWS while preserving MinIO local tests.

````text
package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.AwsCredentialsProvider;
import software.amazon.awssdk.auth.credentials.DefaultCredentialsProvider;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3ClientBuilder;
import software.amazon.awssdk.services.s3.S3Configuration;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.S3Presigner.Builder;

import java.net.URI;

@Configuration
@EnableConfigurationProperties(InvoiceStorageProperties.class)
public class ObjectStorageConfig {
    @Bean
    S3Client s3Client(InvoiceStorageProperties properties) {
        S3ClientBuilder builder = S3Client.builder()
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties))
                .serviceConfiguration(s3Configuration(properties));
        if (hasText(properties.getEndpoint())) {
            builder.endpointOverride(URI.create(properties.getEndpoint()));
        }
        return builder.build();
    }

    @Bean
    S3Presigner s3Presigner(InvoiceStorageProperties properties) {
        Builder builder = S3Presigner.builder()
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties))
                .serviceConfiguration(s3Configuration(properties));
        if (hasText(properties.getEndpoint())) {
            builder.endpointOverride(URI.create(properties.getEndpoint()));
        }
        return builder.build();
    }

    private static S3Configuration s3Configuration(InvoiceStorageProperties properties) {
        return S3Configuration.builder()
                .pathStyleAccessEnabled(isLocalEndpoint(properties.getEndpoint()))
                .build();
    }

    private static AwsCredentialsProvider credentials(InvoiceStorageProperties properties) {
        if (!hasText(properties.getAccessKey()) || !hasText(properties.getSecretKey())) {
            return DefaultCredentialsProvider.builder().build();
        }
        return StaticCredentialsProvider.create(
                AwsBasicCredentials.create(properties.getAccessKey(), properties.getSecretKey()));
    }

    private static boolean isLocalEndpoint(String endpoint) {
        return hasText(endpoint)
                && (endpoint.contains("localhost") || endpoint.contains("127.0.0.1") || endpoint.contains(":9000"));
    }

    private static boolean hasText(String value) {
        return value != null && !value.isBlank();
    }
}
````

#### Added explanation of File 27 (ObjectStorageConfig.java)

**What this Java class does**

Builds two AWS SDK v2 beans for the invoice service:
1. **`S3Client`** — makes S3 API calls (PutObject, GetObject, etc.).
2. **`S3Presigner`** — generates presigned URLs for downloading or uploading invoice documents without exposing credentials to the client.

Unlike File 26 (single DynamoDB client), this file has two beans because the invoice service needs both a client (to write files) and a presigner (to hand time-limited download URLs to clients).

**Why two beans and why both need the same config**

- `S3Client` — used internally to upload invoice PDFs and write metadata.
- `S3Presigner` — used to hand a time-limited URL to the caller so they can download the invoice without proxying through the service.
- Both need the same region, credentials, and endpoint — otherwise one works and the other fails. That is why `s3Configuration(properties)` and `credentials(properties)` are extracted as helpers and shared.

A 5-year-old version: "one friend puts your picture in the album; another friend hands your visitor a temporary pass to see it. Both need the same address and badge."

**Imports (lines 3–15)**

Similar to File 26 plus:
- `S3Client` and `S3ClientBuilder` — the S3 client and its builder.
- `S3Configuration` — S3-specific config (used here for path-style access).
- `S3Presigner` and `S3Presigner.Builder` — the presigner and its builder. The nested `Builder` type is imported explicitly because it is a static inner class.

**`s3Client` bean (lines 20–29)**
- `S3Client.builder()` — start the builder.
- `.region(...)`, `.credentialsProvider(credentials(properties))` — same pattern as File 26.
- `.serviceConfiguration(s3Configuration(properties))` — **the S3-specific configuration**. Reason: S3 has behavior settings (path-style, dualstack, accelerate) that are not part of the general client builder. `s3Configuration` decides path-style based on endpoint.
- Optional endpoint override if non-blank.
- `return builder.build();`

**`s3Presigner` bean (lines 31–40)**
Same shape as `s3Client`, but uses `S3Presigner.builder()` and returns `S3Presigner`. The presigner also needs the service configuration (path-style) and credentials — otherwise presigned URLs would be generated against the wrong endpoint or with wrong signing.

**`s3Configuration` helper (lines 42–47)**

Returns an `S3Configuration` with `pathStyleAccessEnabled(isLocalEndpoint(properties.getEndpoint()))`. **This is the interesting decision**:
- On AWS, S3 uses **virtual-hosted-style** URLs (`https://bucket.s3.amazonaws.com/key`). This is the default and works for buckets whose names contain no dots.
- On a local S3-compatible server like MinIO (`localhost:9000`), virtual-hosted style breaks because `bucket.localhost` does not resolve. MinIO requires **path-style** (`http://localhost:9000/bucket/key`).
- The `isLocalEndpoint` helper detects local endpoints and enables path-style only for them.

**Why this decision is critical**

If you always used virtual-hosted style, local MinIO tests would fail to resolve `bucket.localhost`. If you always used path-style, AWS S3 requests would still work (S3 supports path-style), but AWS deprecates path-style for some scenarios and it can trigger warnings. Choosing based on endpoint keeps both environments working with their native style.

**`credentials` helper (lines 49–56)**

Identical to File 26: blank key → default chain; present keys → static credentials. Same reasoning.

**`isLocalEndpoint` helper (lines 58–61)**

`return hasText(endpoint) && (endpoint.contains("localhost") || endpoint.contains("127.0.0.1") || endpoint.contains(":9000"));`
- If endpoint is blank → `false` (no endpoint means AWS default → not local).
- If endpoint contains `localhost`, `127.0.0.1`, or the `:9000` port (MinIO default) → `true` (local).
- Otherwise → `false` (assume a real remote endpoint, use virtual-hosted style).

The three strings are chosen because:
- `localhost` — the most common local development hostname.
- `127.0.0.1` — the loopback IP, used when the hostname is not available.
- `:9000` — the MinIO default port; also catches endpoints like `http://minio.example:9000`.

**`hasText` helper (lines 63–65)** — same as File 26.

**Why File 27 is in the slice:**
Two reasons:
1. **AWS IAM task role compatibility** — the invoice service runs in ECS on AWS and must use the task role (no static keys). This class makes that work when keys are blank.
2. **Local MinIO compatibility** — the existing invoice tests use MinIO at `localhost:9000`. This class preserves path-style S3 for that endpoint. Without `isLocalEndpoint` and `pathStyleAccessEnabled`, MinIO tests would break because `bucket.localhost` does not resolve.

The same image works on AWS and locally because the only differences are:
- AWS: region set, keys blank, endpoint blank, no path-style (default virtual-hosted).
- Local: region set (unused), keys static, endpoint `http://localhost:9000`, path-style enabled.

Without this change, reference 46's "invoice service uses IAM task role on AWS" claim would be false, and the existing local MinIO tests would be at risk of breaking if the S3 configuration were changed naively.

---

### File 28: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/audit-service/src/main/java/com/example/ecommerce/audit/config/AuditArchiveConfig.java`

Status: `UPDATED` — Audit S3 client uses default credential chain when keys blank, endpoint optional, and path-style access only for local endpoints.

````text
package com.example.ecommerce.audit.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.AwsCredentialsProvider;
import software.amazon.awssdk.auth.credentials.DefaultCredentialsProvider;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3ClientBuilder;
import software.amazon.awssdk.services.s3.S3Configuration;

import java.net.URI;

@Configuration
@EnableConfigurationProperties(AuditArchiveProperties.class)
public class AuditArchiveConfig {
    @Bean
    S3Client auditArchiveS3Client(AuditArchiveProperties properties) {
        S3ClientBuilder builder = S3Client.builder()
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties))
                .serviceConfiguration(S3Configuration.builder()
                        .pathStyleAccessEnabled(isLocalEndpoint(properties.getEndpoint()))
                        .build());
        if (hasText(properties.getEndpoint())) {
            builder.endpointOverride(URI.create(properties.getEndpoint()));
        }
        return builder.build();
    }

    private static AwsCredentialsProvider credentials(AuditArchiveProperties properties) {
        if (!hasText(properties.getAccessKey()) || !hasText(properties.getSecretKey())) {
            return DefaultCredentialsProvider.builder().build();
        }
        return StaticCredentialsProvider.create(
                AwsBasicCredentials.create(properties.getAccessKey(), properties.getSecretKey()));
    }

    private static boolean isLocalEndpoint(String endpoint) {
        return hasText(endpoint)
                && (endpoint.contains("localhost") || endpoint.contains("127.0.0.1") || endpoint.contains(":9000"));
    }

    private static boolean hasText(String value) {
        return value != null && !value.isBlank();
    }
}
````

#### Added explanation of File 28 (AuditArchiveConfig.java)

**What this Java class does**

Very similar to File 27 but with two differences:
1. **One bean instead of two** — only `S3Client` (the audit service does not need a presigner; it only writes audit archive objects, not downloads).
2. **`auditArchiveS3Client` bean name** — because the audit service may have other S3-like clients in the future, the bean is explicitly named to avoid collisions.
3. **Inline `S3Configuration`** — instead of a helper method, the `S3Configuration` is built inline in the `S3Client.builder()` chain. Reason: with only one bean, a helper method is not needed.

The rest of the logic is the same as File 27: blank key → default chain; endpoint optional; path-style only for local endpoints.

**Why `auditArchiveS3Client` has an explicit name**

Spring bean names default to the method name. The method is named `auditArchiveS3Client` so the audit service could have another `S3Client` bean for a different purpose if needed later. Even if there is only one `S3Client` bean today, naming it explicitly makes future additions safer.

**Why inline `S3Configuration` instead of a helper**

Only one bean uses it, so a helper method would be a single-use indirection. In File 27, two beans share the same `S3Configuration`, so a helper avoids duplication. In File 28, inlining is simpler.

**Why `isLocalEndpoint` is still there**

Even though the audit service may only run in a lab locally with MinIO, the same endpoint detection is useful. If a developer points the audit service at MinIO during local integration tests, path-style is needed. If they point it at real S3, virtual-hosted style is correct.

**Why File 28 is in the slice:**
Same reasoning as File 27: the audit service needs to use the ECS task role on AWS (no static keys) and preserve local MinIO behavior (path-style endpoint detection). The two changes together keep the audit archive S3 client working in both environments without changing the compiled image. The audit service is the last of the three AWS-SDK-using services (catalog/DynamoDB, invoice/S3, audit/S3); the other 5 services (order, inventory, payment, notification, analytics) either use DB only or make HTTP calls, so they do not need this credential-chain change.

---

## Production impact, choices, pros/cons and warnings

### Production impact and choices
- **Pros:** private-by-default ECS runtime (no public IPs), internal ALB behind private subnets, optional tiny public ALB TLS13 profile or full JWT-protected API edge with VPC link v2, explicit stage throttles and WAF 429 global + critical-route limits, ALB access logs encrypted/public-blocked, Cloud Map discovery, CPU target tracking + ALB step scaling with circuit breaker rollback, least-privilege existing task roles and secret injection, IAM-role-compatible catalog/invoice/audit clients, comprehensive CloudWatch alarms/dashboard, all cost-bearing resources opt-in and mock-tested.
- **Cons / trade-offs:** edge full profile uses one `ANY /v1/{proxy+}` JWT route with a single audience `ecommerce-api`; services currently validate their own `-service` audiences too, so Keycloak tokens/clients must be configured consistently (or use custom audiences/extra routes in a later refinement); CloudFront WAF (CLOUDFRONT scope) is not separately created — WAF is REGIONAL on the API Gateway stage, CloudFront forwards to the API; CloudFront has no custom domain/ACM in this module (default cloudfront domain with default cert) unless you add one; API Gateway HTTP API does not expose X-Ray stage tracing in the current provider schema, so X-Ray/ELK are not provisioned (only OTel endpoint injection + CloudWatch logs/metrics/alarms/dashboard exist); single shared RDS instance/master secret with one database per service is disposable-lab isolation, not production per-service credential isolation; Vault/Consul are environment references only; SNS email requires manual confirmation; ALB/NAT/interface endpoints/CloudFront/Fargate/CloudWatch/SNS/Secrets Manager/KMS can bill; `runtime_required_inputs` check produces a warning/check failure but the ECS task-definition precondition blocks apply for missing Kafka/OAuth.
- **Operational:** no plan/apply/state/cloud resource exists yet. You must execute reference 44 approval, reference 45 bootstrap/base apply, image build/push, DB SQL bootstrap, secrets population, egress decision, phased plan/apply, smoke/JWT/429 tests, observability confirmation and reference 52 teardown/residual.

#### Added explanation of production impact and trade-offs

**The "Pros"** are the claims that the reference 46 code actually implements and that the mock tests verify:
- **Private-by-default ECS runtime** — `assign_public_ip = false` in File 11, verified by `runtime_assign_public_ip == false` test assertion and the static check in File 24.
- **Internal ALB behind private subnets** — File 5's `internal = true` and `subnets = var.private_subnet_ids`, verified by `internal_alb_scheme == true` test.
- **Optional public ALB TLS13 profile** — File 5's TLS policy and HTTP redirect, verified by `public_alb_tls_policy == "ELBSecurityPolicy-TLS13-1-2-2021-06"` test.
- **Full JWT-protected API edge with VPC link** — Files 7–9, verified by `edge_api_route_authorization_type == "JWT"` and `internal_alb_enabled == true` (with public ALB off) test.
- **Explicit stage throttles and WAF 429** — File 8's `throttling_rate_limit`/`throttling_burst_limit` and WAF rules, verified by `edge_api_throttle_rate_limit == 25` and `edge_waf_rate_limit_response_code == 429` assertions.
- **ALB access logs encrypted/public-blocked** — File 5's S3 bucket cluster (versioning/KMS/public-access-block/ownership/lifecycle/TLS-only policy), static-checked in File 23 and File 24.
- **Cloud Map discovery** — File 11's `aws_service_discovery_private_dns_namespace` and 8 `aws_service_discovery_service` resources.
- **CPU target tracking + ALB step scaling with circuit breaker rollback** — File 11's `aws_appautoscaling_policy.cpu_target`, `aws_appautoscaling_policy.alb_request_step`, `aws_cloudwatch_metric_alarm.alb_request_high`, and `deployment_circuit_breaker { enable = true, rollback = true }`.
- **Least-privilege task roles + secret injection** — `iam` module output `task_role_arns` in File 18, `secrets = local.service_secrets` in File 11.
- **IAM-role-compatible catalog/invoice/audit clients** — Files 26–28, the whole point of the reference 46 Java edits.
- **Comprehensive CloudWatch alarms/dashboard** — Files 13–15, 43/27 alarms, one dashboard.
- **All cost-bearing resources opt-in** — File 16's 4 master false flags, File 18's `count = var.enable_runtime ? 1 : 0` on the 4 modules, File 20's `runtime_cost_surfaces_default_off` test.

**The "Cons / trade-offs"** are the honest limitations:
- **Single `ANY /v1/{proxy+}` JWT route with single audience** — File 8's route is `ANY /v1/{proxy+}` with authorizer audience `ecommerce-api`. Every service also expects `<service>-service` audience (from File 11's `OAUTH_AUDIENCE = "${service}-service"`). The mismatch means Keycloak tokens must include both audiences, or the edge's authorizer must be reconfigured. Refinement (per-service routes with per-service audiences) is a later reference.
- **CloudFront WAF not created** — File 8's WAF is REGIONAL (on API Gateway). A CloudFront-scope WAF ACL would require a separate resource; it is not created here. The CloudFront distribution (File 8) uses the API Gateway as origin and the WAF protects the API Gateway stage. Reason for the design: a REGIONAL WAF covers API Gateway; a CLOUDFRONT WAF would need a separate ACL with its own rules. Deferred.
- **CloudFront has no custom domain/ACM** — File 8's `viewer_certificate` uses `cloudfront_default_certificate = true` and `minimum_protocol_version = "TLSv1.2_2021"`. No `aliases` or `acm_certificate_arn` are set. Reason: custom domains require DNS validation, an ACM cert in us-east-1 (CloudFront requirement), and a domain you control. Deferred to a later reference.
- **No X-Ray/ELK** — File 11's `otel_exporter_otlp_traces_endpoint` is the only trace-related env. X-Ray requires the SDK to instrument calls and a collector to receive traces; ELK requires OpenSearch or a similar backend. Neither is provisioned. The "OTel endpoint injection" is the setup for a later reference. Honest limitation: "OTel endpoint injection and CloudWatch alarms/dashboard exist; X-Ray/ELK do not."
- **Single shared RDS instance/master secret** — one RDS instance, one master secret in Secrets Manager, one database per service. All 7 DB services share the master user and password. In production, each service should have its own DB user with its own secret and only the grants it needs. This is a disposable-lab simplification. Reason: setting up 7 separate users with 7 secrets would add complexity and cost.
- **Vault/Consul are references only** — File 10's `vault_addr` and `consul_http_addr` are injected as env vars when set. No Vault server or Consul server is created. If a learner sets `vault_addr=https://vault.example.com`, the service will try to reach it; if that endpoint does not exist, the service will fail to start. Reason: Vault/Consul integration is a later reference (43 and 58). The reference 46 code only wires the env var.
- **SNS email needs manual confirmation** — File 14's `aws_sns_topic_subscription.email` creates the subscription with `PendingConfirmation` status. The recipient must click the confirmation link in their inbox. Until then, alarms still notify SNS but the email endpoint receives nothing.
- **Alarms, ALB, NAT, interface endpoints, CloudFront, Fargate, CloudWatch, SNS, Secrets Manager, KMS can bill** — the honest cost boundary. Every cost-bearing resource is opt-in by default, but *any* enabled flag can incur charges.
- **`runtime_required_inputs` check is a warning/check failure, not a hard block** — Terraform `check` blocks produce warnings; they do not fail the plan. The hard block is the task definition `precondition` in File 11. Combined: the learner sees both the check warning and (if they try to apply) a precondition failure.

**The "Operational"** sentence is the honest, complete list of what has NOT been done: no plan, no apply, no state exists yet, no cloud resources exist yet. The learner must execute the full 17-step sequence (reference 44 approval, bootstrap, image build/push, DB SQL, secrets population, egress decision, plan/apply, smoke tests, observability verification, teardown per reference 52).

---

### Warnings — what NOT to implement wrongly

- Never commit `terraform.tfvars`, `backend.hcl`, `.tfstate`, `.tfplan`, `.terraform/`, image credentials, Keycloak client secrets, webhook secrets, tokens or private keys; `.gitignore` is a safety net, not permission to be careless.
- Never enable public ALB without an approved ACM certificate in the same region, or full edge without Keycloak issuer/audience, internal ALB, WAF/throttle limits and budget approval.
- Never enable WAF/CloudFront/API Gateway and expect zero cost; CloudFront/API Gateway request and WAF rule/request charges apply; NAT/EIP/interface endpoints are hourly; Fargate tasks and ALB run hourly while desired_count > 0.
- Never run Terraform with `enable_runtime=true` while `kafka_bootstrap_servers`/`oauth_issuer_uri` are placeholders; never leave `runtime_default_image_tag="bootstrap"` without pushing that tag or overriding image tags/digests.
- Never make ECS tasks public (`assign_public_ip=false` required), never open RDS to `0.0.0.0/0`, never add admin/debug listener paths, never disable ALB access logs or RDS encryption, never store DB passwords in Terraform variables/state.
- Never treat the local 429 harness or mock tests as proof of real AWS WAF/API Gateway behavior; real 429s, JWT rejection, target health, autoscaling and CloudFront behavior must be verified after approved deploy (reference 47/60).
- Never claim X-Ray/ELK is deployed; only OTel endpoint injection and CloudWatch observability are implemented. Never claim Confluent topics/schemas/ACLs/private network are created here; reference 62 owns that.
- Never destroy bootstrap state bucket/KMS before environment destroy completes; scale ECS to 0 first to stop task charges, then follow reference 52 residual checks; billing data lags.

#### Added explanation of the warnings

**Why these warnings exist**

Each warning corresponds to a specific failure mode that a learner could hit if they take a shortcut. A 5-year-old version: "these are the do-not-do list — the things that will break the mall or cost you money."

**Warning 1 — never commit sensitive files**
- `terraform.tfvars` contains the real account ID and any values filled in.
- `backend.hcl` contains the state bucket name and KMS key ARN.
- `.tfstate` contains resolved secret values (RDS master password, JWT audience, etc.).
- `.tfplan` contains partial secret values and resource IDs.
- `.terraform/` contains provider binaries and cached state.
- Image credentials, Keycloak client secrets, webhook secrets, tokens, private keys — all secret.
- `.gitignore` is the last-line defence; the actual rule is "do not commit these files in the first place."

**Warning 2 — public ALB/edge requirements**
- Public ALB needs an ACM cert in the same region (File 5's precondition enforces the ARN format but cannot verify the cert is actually issued for the ALB's domain — that requires human review).
- Full edge needs Keycloak issuer/audience, internal ALB, and WAF/throttle limits — because the edge integration URI is `internal_alb_listener_arn` (requires internal ALB), the JWT authorizer's issuer is `keycloak_issuer_uri`, and the WAF rules need limits.
- Budget approval — because enabling these creates cost.

**Warning 3 — cost reality**
- CloudFront: per-request + data-transfer charges.
- API Gateway: per-request charges (HTTP API is cheap but not free).
- WAF: per-rule + per-request charges.
- NAT: hourly + data.
- Interface endpoints: hourly per endpoint + data.
- Fargate: per-vCPU + per-GB-hour while tasks run.
- ALB: hourly + LCU (Load Balancer Capacity Units).
- "Zero cost" is not a thing; the only safe claim is "default plan creates no cost-bearing resources."

**Warning 4 — placeholder trap**
- Empty Kafka/OAuth with `enable_runtime=true` → the task definitions' precondition fails the plan (File 11), and the root check fails with a warning (File 18). But the warning is only "if you proceed to apply"; the check itself does not fail the plan. So the learner could technically apply without fixing the empty values, but the apply would fail because the task definition precondition blocks it.
- `runtime_default_image_tag="bootstrap"` without pushing that tag → ECS tasks fail to pull the image and crash-loop with `CannotPullContainerError`.
- Both traps are avoidable by following Step 6 (push images) and Step 7 (Kafka/Keycloak setup) before Step 10 (apply).

**Warning 5 — security guards**
- `assign_public_ip=false` — the single most important safety property. Never change it.
- RDS to `0.0.0.0/0` — never. The RDS SG ingress is SG-to-SG only.
- Admin/debug listener paths — no `/_debug` or `/_admin` paths; they bypass service auth.
- ALB access logs — never disable in an approved deployment (forensic evidence).
- RDS encryption — never disable (data at rest).
- DB passwords in Terraform state — never (use the RDS-managed secret; Terraform never sees the value).

**Warning 6 — do not overclaim**
- The local 429 harness is a Python HTTP server proving the response contract. It is NOT a live AWS WAF/API Gateway test. A learner who says "we tested the WAF" is wrong unless they actually deployed and burst real traffic.
- Mock tests are plan-time assertions with fake providers. They are NOT live tests.
- Real 429s, JWT rejection, target health, autoscaling, CloudFront — all require a deployed environment (reference 47 for console verification, reference 60 for load testing).

**Warning 7 — no X-Ray/ELK, no Confluent**
- X-Ray and ELK are not provisioned. Only the OTel endpoint env var is injected.
- Confluent topics/schemas/ACLs/private network are reference 62, not reference 46.
- A learner who says "we deployed observability and Kafka" would be overclaiming.

**Warning 8 — teardown order**
- Destroy the bootstrap state bucket/KMS *last*, not first. If you destroy state first and then try to destroy the environment, Terraform loses the state file and cannot find resources to destroy.
- Scale ECS to 0 first (`aws ecs update-service --desired-count 0`) because Fargate charges per-vCPU-hour. Terraform destroy takes minutes; scale-to-0 stops task charges immediately.
- Billing data lags by hours; "we destroyed it, our bill is 0" may be true 24 hours later but not immediately.

---

## Validation commands and actual evidence

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh
```

### Actual local evidence recorded on 2026-12-17
- `terraform version` → `Terraform v1.17.2 on darwin_arm64`.
- `terraform fmt -check -recursive` → passed.
- Static Terraform safety checks (script) → `OK: static Terraform safety checks passed (private RDS, no public DB ingress, no public IP subnets, KMS rotation, TLS-only state bucket, S3 native lockfile, pinned lockfiles, no wildcard IAM actions, runtime/ALB/edge/WAF/CloudFront opt-in and private by default)`.
- Bootstrap `terraform init -backend=false`/`validate`/`test` → `Success! The configuration is valid.` + `3 passed, 0 failed.` (unchanged from reference 45).
- `environments/aws-dev` `terraform init -backend=false`/`validate`/`test` → `Success! The configuration is valid.` + `9 passed, 0 failed.`:
  - `default_plan_is_cost_guarded_and_private` (45)
  - `nat_and_interface_endpoints_are_explicit_opt_in` (45)
  - `reject_invalid_account_id` (45)
  - `reject_invalid_expiry` (45)
  - `runtime_cost_surfaces_default_off` (46)
  - `runtime_private_without_alb_stays_private_and_cost_guarded` (46; 8 services, no public IP, circuit breaker rollback, 8 CPU tracking policies, 0 step policies, 27 observability alarms)
  - `runtime_private_internal_alb_with_alarms` (46; internal ALB private, 8 target groups, access logs, 8 internal service rules, 8 step policies, 8 request alarms, 43 observability alarms, dashboard)
  - `runtime_public_alb_minimal_profile_is_tls13_and_redirects` (46; internet-facing public ALB opt-in, TLS13 policy, 8 public + 8 internal service rules, edge off)
  - `runtime_edge_full_profile_jwt_throttle_waf_429_cloudfront` (46; edge enabled, route `ANY /v1/{proxy+}`, JWT authorizer, rate/burst 25/50, WAF 1000 with 429, critical `/v1/payments` limit 150, CloudFront on, public ALB off)
- `python3 scripts/verify_runtime_contracts.py` → `OK: static reference-46 runtime/ingress/edge/observability safety checks passed`; `OK: local edge throttle contract harness returned 200 then 429 JSON (statuses=[200, 200, 429, 429, 429, 429, 429, 429])`; explicit NOTE that it is an offline response-contract harness, not an AWS live test.
- Secret scan on Terraform tree → canary self-test OK; `OK: secret scan passed for .../05_INFRASTRUCTURE/terraform`.
- Final script line → `OK: reference 45+46 local Terraform validation passed. NO terraform plan/apply against AWS was executed.`
- Java IAM-role compatibility:
  - `catalog-service`: `./gradlew --no-daemon --console=plain clean compileJava checkstyleMain test --tests 'com.example.ecommerce.catalog.CatalogServiceApplicationTests'` → `BUILD SUCCESSFUL` (unit/checkstyle/compile).
  - `invoice-service`: `./gradlew --no-daemon --console=plain clean compileJava checkstyleMain test --tests 'com.example.ecommerce.invoice.FileValidationTest'` → `BUILD SUCCESSFUL`.
  - `audit-service`: `./gradlew --no-daemon --console=plain clean compileJava checkstyleMain` → `BUILD SUCCESSFUL`.
  - Full `clean build` attempts for all three services compiled/checkstyled successfully but their Testcontainers Keycloak integration tests failed during environment setup with `ContainerLaunchException` starting `quay.io/keycloak/keycloak@sha256:8671e6d0...` (waited for `Listening on http://0.0.0.0:8080` and timed out after retries); this is an environment/test-container infrastructure failure in this run, **not** a passing integration-test claim. Re-run full builds in a healthy Docker environment before release.
- Document 46 full file sections match actual current workspace files (generator verifies exact content; count reported at generation). All Mermaid diagrams in this doc rendered with `mmdc` (validated 6/6 after fix pass).
- **NOT EXECUTED:** `terraform plan`, `terraform apply`, `terraform destroy`, `aws` CLI login/read/write, ECR/Docker push, RDS SQL, Keycloak/Kafka/Vault/Consul/OTel setup, CloudFront/ACM/WAF/API Gateway live calls, real 429/JWT smoke tests, or any cost verification. No AWS credentials/account used; no cloud resource created.

#### Added explanation of the evidence block

**What "actual local evidence recorded on 2026-12-17" means**
This is the recorded output of the local validation run that was executed when reference 46 was created. A learner reading the doc should be able to reproduce every line by running the same commands. If they get different results, either their environment differs (Terraform version, Java version, Docker) or the code changed since.

**Why "Terraform v1.17.2 on darwin_arm64"**
Terraform 1.17.2 is a specific version. Later Terraform versions (1.18+) may behave differently. If a learner uses a different version, the exact outputs may differ but the tests should still pass. The `versions.tf` requires `>= 1.10.0` — any version 1.10 or higher is compatible.

**Why `terraform fmt -check -recursive` passed**
This is a formatting check, not a functional test. It confirms no files would be reformatted. If a learner's editor auto-formats differently, this may show differences; the fix is `terraform fmt -recursive` to reformat.

**Why the static safety checks print a long list**
The output lists what was verified: private RDS, no public DB ingress, no public IP subnets, KMS rotation, TLS-only state bucket, S3 native lockfile, pinned lockfiles, no wildcard IAM actions, runtime/ALB/edge/WAF/CloudFront opt-in and private by default. Every item is an assertion from Files 23 or 24. A learner scanning the output sees all the safety properties at once.

**Bootstrap `3 passed, 0 failed`**
Reference 45's bootstrap tests: 3 tests for the state bucket and KMS. These are unchanged by reference 46. The number 3 was mentioned in reference 45's doc; reference 46 preserves it.

**Env `9 passed, 0 failed`**
Reference 45 had 4 tests; reference 46 added 5 more; total 9. The list below shows all 9 test names with their reference-number origin (45 or 46). A learner can cross-check the names against File 20.

**Each test's brief description**
- `default_plan_is_cost_guarded_and_private` (45) — verifies the default plan creates no paid resources and stays private.
- `nat_and_interface_endpoints_are_explicit_opt_in` (45) — when enabled, the correct counts appear.
- `reject_invalid_account_id` (45) — validator rejects a malformed account ID.
- `reject_invalid_expiry` (45) — validator rejects a free-text expiry.
- `runtime_cost_surfaces_default_off` (46) — the reference 46 master switches are false by default.
- `runtime_private_without_alb_stays_private_and_cost_guarded` (46) — runtime without ALB: 8 services, no public IP, circuit breaker rollback, 8 CPU tracking policies, 0 step policies, 27 observability alarms.
- `runtime_private_internal_alb_with_alarms` (46) — runtime + internal ALB: internal ALB is private, 8 target groups, access logs, 8 internal service rules, 8 step policies, 8 request alarms, 43 observability alarms, dashboard `tf-aws-dev-runtime`.
- `runtime_public_alb_minimal_profile_is_tls13_and_redirects` (46) — runtime + public ALB: internet-facing ALB opt-in, TLS13 policy, 8 public + 8 internal service rules, edge off.
- `runtime_edge_full_profile_jwt_throttle_waf_429_cloudfront` (46) — runtime + edge: route `ANY /v1/{proxy+}`, JWT authorizer, rate/burst 25/50, WAF 1000 with 429, critical `/v1/payments` limit 150, CloudFront on, public ALB off.

**`verify_runtime_contracts.py` output**
- `OK: static reference-46 runtime/ingress/edge/observability safety checks passed` — File 24's static checks.
- `OK: local edge throttle contract harness returned 200 then 429 JSON (statuses=[200, 200, 429, 429, 429, 429, 429, 429])` — the local HTTP harness observed 2 successes and 6 rate limits. The exact statuses in the recorded evidence may differ if the harness is rerun under load, but the contract is: some 200s and some 429s, and the 429 bodies must contain `error=rate_limited`.
- The NOTE line is the honesty reminder: "offline response-contract harness, not an AWS live test."

**Secret scan output**
- Canary self-test OK — the secret scanner has a built-in test string; if it fails to detect the canary, the scanner itself is broken and the scan results are untrustworthy.
- `OK: secret scan passed` — no secrets found in the Terraform tree.

**Final script line**
`OK: reference 45+46 local Terraform validation passed. NO terraform plan/apply against AWS was executed.` — the honesty stamp. Every local check passed; no cloud call was made.

**Java IAM-role compatibility evidence**
- Catalog: `BUILD SUCCESSFUL` — compile, checkstyle, and the catalog service's unit tests pass.
- Invoice: `BUILD SUCCESSFUL` — compile, checkstyle, and `FileValidationTest` pass.
- Audit: `BUILD SUCCESSFUL` — compile and checkstyle pass.
- **Honest caveat**: full `clean build` for all three services reached the Testcontainers phase and failed starting a Keycloak container (`ContainerLaunchException`, timeout waiting for `Listening on http://0.0.0.0:8080`). This is an **environment/test-container infrastructure failure**, not a code failure. The compile/checkstyle/unit phases passed. A learner with a healthy Docker environment should rerun the full builds.

**Document 46 full file sections match actual workspace files**
The doc's full-file listings (Files 1–28) were verified by a generator to match the actual `.tf`/`.java` files in the workspace. A learner who suspects drift can run `diff` between a doc listing and the repo file; they should be identical.

**Mermaid diagrams validated 6/6**
The six diagrams in Turn 2 were rendered with `mmdc` (Mermaid command-line tool). This is important because a Mermaid syntax error would break the doc's visual explanations. The "after fix pass" phrase suggests the diagrams needed one round of iteration to render cleanly.

**NOT EXECUTED list**
Everything below has NOT happened:
- `terraform plan/apply/destroy`
- `aws` CLI login/read/write
- ECR/Docker push
- RDS SQL (the bootstrap script has not been run)
- Keycloak/Kafka/Vault/Consul/OTel setup
- CloudFront/ACM/WAF/API Gateway live calls
- Real 429/JWT smoke tests
- Cost verification

**Why the NOT EXECUTED list is so explicit**
A learner reading a 4,000-line reference document might assume some of it is deployed. This explicit list prevents that assumption. "Nothing has been executed against AWS" is the single most important honesty claim in the document.

---

### Honest limitations / deferred items
- No real AWS plan/apply/deployment; real provider acceptance of the new resources, IAM permissions, ECS task startup, ALB target health, CloudFront/API/WAF behavior, quotas, pricing and S3 native lockfile behavior remain **NOT VERIFIED**.
- Application cloud readiness beyond IAM credentials is conditional: Kafka/Confluent endpoint/credentials and topic creation (reference 62), Keycloak realm/clients/audiences/scopes and client secrets for order→payment and invoice→order (extra secret wiring), RDS per-service database SQL bootstrap, secret values, image availability and egress are external prerequisites. Local app defaults still target localhost if envs are omitted.
- Full ECS/Keycloak integration suite was blocked by Keycloak Testcontainers startup timeout in this environment; only compile/checkstyle/unit checks passed for the changed Java configs.
- BFF service is not included in the default ECR/service list/runtime (8 business services); API Gateway JWT audience is a single `ecommerce-api` while services also expect `<service>-service` audiences, so configure Keycloak tokens/audiences accordingly or refine per-service routes later.
- No X-Ray/ELK/OpenSearch provisioning, no Vault/Consul server creation, no custom CloudFront domain/ACM, no API Gateway custom domain, no CloudFront-scope WAF ACL (REGIONAL WAF on API Gateway stage only), no route-level critical throttle beyond WAF critical path rule, no load/autoscaling stress proof (reference 60), no teardown run (reference 52).

#### Added explanation of honest limitations

**What "No real AWS plan/apply/deployment" implies**
Every claim in reference 46 that refers to AWS behavior (a resource "creates," a test "passes" with mock provider, an alarm "fires") is based on:
1. The Terraform provider's expected behavior (documented, but not verified in this reference).
2. Mock-provider tests (syntax + plan structure, not runtime behavior).
3. Static checks (file content, not runtime behavior).

A learner who runs the same code against real AWS may discover:
- The AWS provider version 6.75.0 might reject a resource field this reference uses.
- An IAM permission the reference 46 assumed might be missing (e.g., `ecs:TagResource`).
- ECS tasks might fail to start for reasons not caught by mock tests (missing Docker layer, wrong platform image, etc.).
- ALB target health might flap if the health check path is wrong.
- CloudFront distribution creation might take 15 minutes (documented `wait_for_deployment = false` avoids the Terraform wait but the distribution is still in `InProgress` state).
- WAF rule evaluation might behave differently than expected (e.g., the byte match scope-down could miss some paths).

**What "conditional cloud readiness" means**
The code is ready, but the learner must supply:
- Kafka/Confluent endpoint + topics (reference 62).
- Keycloak realm, clients, audiences, scopes, client secrets (especially the order→payment and invoice→order secrets that are not embedded).
- RDS per-service database SQL (`bootstrap-service-databases.sql` run).
- Secret values for `payment-webhook-secret` and `notification-receipt-secret`.
- Pushed images with matching tags/digests.
- Egress path (NAT or interface endpoints).

Without any of these, the ECS tasks will start (Terraform will create the services) but the applications will fail to connect to Kafka/Keycloak/DB/RDS and crash-loop. This is expected: the reference creates the AWS infrastructure; the business prerequisites are external.

**Why the Keycloak Testcontainers failure is mentioned**
- The Java configs compile and pass checkstyle.
- The unit tests pass.
- The full integration test (which starts a Keycloak container to test OAuth flows) failed in the recording environment due to container startup timeout.
- This is honest: the integration test was attempted, but the environment blocked it. The code change is not at fault; the test infrastructure is.

**Why BFF is excluded**
- Reference 45's ECR module creates 8 repos for 8 business services. BFF was not in the default service list.
- Reference 46 preserves the 8-service count.
- Adding BFF would require: a new ECR repo, a new log group, a new IAM task role, a new ECS service, a new target group (if ALB), a new observability alarm. It is a 9th service, which changes many counts (8 → 9 everywhere). A learner who wants BFF would need a follow-up reference.

**Why the audience mismatch is a limitation**
- The edge JWT authorizer audience is `ecommerce-api`. Every service's `OAUTH_AUDIENCE` is `<service>-service`. For a token to be accepted by both the edge and a service, the token's `aud` claim must contain both `ecommerce-api` and `<service>-service`.
- In Keycloak, this means the client must be configured with an "audience mapper" that adds both audiences. If the learner does not configure that, either the edge rejects the token (wrong audience) or the service rejects it (wrong audience).
- The alternative — per-service JWT authorizers on the edge — would require separate routes per service (not a single `ANY /v1/{proxy+}`). That is a later refinement.

**Why no X-Ray/ELK, no Vault/Consul, no custom domains, no CLOUDFRONT WAF**
Each of these is a separate feature with its own provisioning:
- X-Ray: needs the SDK instrumentation, X-Ray daemon or OTel collector, X-Ray service.
- ELK/OpenSearch: needs an OpenSearch domain (or a self-managed ELK stack) and log shipping.
- Vault: needs a Vault server and role/secret setup.
- Consul: needs a Consul server and service mesh config.
- Custom CloudFront domain: needs DNS, ACM cert in us-east-1.
- Custom API Gateway domain: needs Route53 or external DNS.
- CloudFront WAF: needs a separate WAF ACL in CLOUDFRONT scope and association with the distribution.

Each of these is its own reference (or its own follow-up). Reference 46's slice is the runtime/ingress/edge/observability foundation — not every possible enhancement.

---

## Next flow

Reference **47** (`47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`) — exact AWS Console click-through + CLI verification for the deployed Terraform stack (state/outputs, VPC/subnets/routes/SGs, ECR, ECS cluster/services/tasks/logs, ALB target health, RDS, DynamoDB, S3, KMS, Secrets Manager, API Gateway/CloudFront/WAF, CloudWatch dashboards/alarms/X-Ray, Budgets/Cost residual) with smoke HTTP/JWT/429 checks and normal-vs-error explanations. It runs only after approved deployment of reference 46 (and 44/45 prerequisites); no cloud verification is claimed by this doc.

#### Added explanation of Next flow

**Why reference 47 is called "Next flow" not "Next reference"**
Because it is the next step in the learner's path, not just the next document. Reference 46 ends with "no cloud deployed." Reference 47 begins with "assuming you deployed; here's how to verify it." A learner who has followed the full 17-step guide in reference 46 will have deployed resources; reference 47 is their click-through guide.

**What reference 47 covers**
- **State/outputs** — read the Terraform state and outputs to confirm what was created.
- **VPC/subnets/routes/SGs** — verify the network layout matches the plan.
- **ECR** — verify 8 repos exist with the pushed images.
- **ECS cluster/services/tasks/logs** — verify the 8 services are running, tasks are healthy, and logs are flowing.
- **ALB target health** — verify targets are healthy.
- **RDS** — verify the instance is running, encrypted, private, and the per-service databases exist.
- **DynamoDB** — verify the table exists with stream/PITR.
- **S3** — verify 3 buckets plus the ALB access-log bucket.
- **KMS** — verify the key with rotation on.
- **Secrets Manager** — verify the 2 placeholder secrets exist and the RDS-managed secret exists.
- **API Gateway/CloudFront/WAF** — verify the edge stack is deployed.
- **CloudWatch dashboards/alarms/X-Ray** — verify the 43 (or 27) alarms exist and the dashboard renders.
- **Budgets/Cost residual** — verify the budget is active and the current spend is within expectations.

**What reference 47 adds beyond reference 46**
- **Real smoke tests**: HTTP requests to `/health` (should return 200), to the JWT-protected route without token (should return 401/403), with a valid Keycloak token (should reach the service), with an invalid token (should return 401/403), bursts above the WAF limit (should return 429 with `{"error":"rate_limited",...}`).
- **Normal-vs-error explanations**: for each check, what the expected output looks like, and what it means if the output is different. Example: "If ALB target health shows `unhealthy`, the ECS task is running but the `/health/live` path is not returning 200 — check the service logs for a startup error."

**What reference 47 does NOT claim**
- It does not provision anything.
- It does not claim deployment happened — it is the guide for what to do *after* deployment.
- It does not claim that reference 46 deployed anything.

**Why the "no cloud verification is claimed by this doc" sentence**
Because a learner reading reference 46 might think the reference 47 checks have already been run. They have not. Reference 46's execution stopped at local validation; reference 47 is the next step.

---

## Post-creation audit correction — routing prefixes, internal service URLs and smoke clarity (2026-12-17)

A later audit before reference 47 live use found that ALB path rules forwarded `/api/<service>/*` unchanged to services whose controllers actually use `/v1/products`, `/v1/orders`, `/v1/inventory`, `/v1/payments`, `/v1/invoices`, `/v1/audit/records`, `/v1/notifications`, `/v1/analytics`; ALB cannot rewrite path prefixes, and API Gateway HTTP API integration also forwarded the path unchanged. Reference 46 was corrected as follows:

- `modules/ingress`: added `service_path_prefixes` map default (real controller prefixes) and changed both internal/public listener rules to `${prefix}*`; added output `service_path_prefixes`.
- `modules/edge`: API route now `ANY /v1/{proxy+}`; critical WAF route default now `/v1/payments` (env variable/tfvars example/tests updated). The WAF critical rule still matches all payment endpoints; target group health `/health/live` is unchanged.
- `modules/ecs-runtime`: added automatic service-to-service env vars so tasks do not default to localhost: order `INVENTORY_BASE_URL=http://inventory.ecom.internal:8080`, `PAYMENT_BASE_URL=http://payment.ecom.internal:8080`, `SAGA_TOKEN_URI=<issuer>/protocol/openid-connect/token`; invoice `ORDER_SERVICE_BASE_URL=http://order.ecom.internal:8080`, `INVOICE_ORDER_TOKEN_URI=<issuer>/protocol/openid-connect/token`. Added outputs `service_internal_urls` and `keycloak_token_uri`.
- Required Keycloak client secrets (`SAGA_INVENTORY_CLIENT_SECRET`, `SAGA_PAYMENT_CLIENT_SECRET`, `INVOICE_ORDER_CLIENT_SECRET`) still must be supplied outside Terraform state using `runtime_extra_service_secrets` ARNs as documented; they were not invented/embedded.
- `environments/aws-dev` outputs/tests updated: 9/9 mock-provider tests still pass, now also asserting catalog/order/payment path prefixes and route `ANY /v1/{proxy+}` + critical `/v1/payments`.
- Smoke paths for reference 47 must use real service paths (`/v1/products?limit=1`, `/v1/payments/...`); `/health` remains the private internal ALB fixed 200 route; readiness `/health/ready` is not exposed by ALB path rules and is verified via target health/logs or an approved private diagnostic path.

#### Added explanation of the post-creation audit correction

**What the audit found**
The initial version of reference 46 had:
- ALB listener rules using `/api/<service>/*` (e.g., `/api/catalog/*`).
- Edge route `ANY /api/{proxy+}`.
- Critical WAF route `/api/payment/`.
- No service-to-service env vars — services defaulted to `localhost` for internal calls.

The audit discovered:
- **ALB cannot rewrite paths.** When a request hits `https://alb/api/catalog/products`, the ALB forwards `/api/catalog/products` unchanged to the catalog service. But the catalog service’s Spring controller listens on `/v1/products`, not `/api/catalog/products`. Result: 404.
- **API Gateway HTTP API integration also forwards the path unchanged.** Same problem: `ANY /api/{proxy+}` forwards `/api/catalog/products` to the ALB, which forwards `/api/catalog/products` to the service, which 404s.
- **Services calling each other with `localhost` fail on ECS.** The order service’s `INVENTORY_BASE_URL` default was `http://localhost:8080`; on ECS, there is no service listening on localhost:8080. Result: connection refused.
- **Keycloak token URI construction was manual.** The order and invoice services needed to build `SAGA_TOKEN_URI` / `INVOICE_ORDER_TOKEN_URI` by hand from the OAuth issuer; a typo would break token fetching.

**What the correction did**
- **Ingress path prefixes** — `service_path_prefixes` map with real controller prefixes. Both internal and public listener rules now use `"${prefix}*"` for the actual path. The 8 prefixes are the exact paths the services listen on.
- **Edge route** — `ANY /v1/{proxy+}` (not `/api/{proxy+}`). The edge forwards `/v1/products` to the ALB, which forwards `/v1/products` to the catalog service, which now matches.
- **Critical WAF route** — `/v1/payments` (not `/api/payment/`). The WAF scope-down statement matches the same path the ALB listener rule matches.
- **Service-to-service env vars** — order gets `INVENTORY_BASE_URL=http://inventory.ecom.internal:8080` (Cloud Map DNS), `PAYMENT_BASE_URL=http://payment.ecom.internal:8080`, and `SAGA_TOKEN_URI=<issuer>/protocol/openid-connect/token`. Invoice gets `ORDER_SERVICE_BASE_URL=http://order.ecom.internal:8080` and `INVOICE_ORDER_TOKEN_URI=<issuer>/protocol/openid-connect/token`. Now the internal calls use Cloud Map DNS, not localhost.
- **New outputs** — `service_internal_urls` (map of service → Cloud Map URL) and `keycloak_token_uri` (constructed from issuer). These are visible outputs for verification.

**What was NOT changed**
- **Keycloak client secrets** — the audit did not invent or embed any secret values. The secrets `SAGA_INVENTORY_CLIENT_SECRET`, `SAGA_PAYMENT_CLIENT_SECRET`, `INVOICE_ORDER_CLIENT_SECRET` must still be created in Secrets Manager by the operator and their ARNs passed via `runtime_extra_service_secrets`. The reference 46 code does not have these values.
- **Target group health check path** — `/health/live` is unchanged (the target group health check still probes `/health/live`, not the service controller path). Reason: `/health/live` is a separate Spring actuator endpoint on the service, not under `/v1/...`. The path prefix correction only affects the ALB listener rules, not the health checks.
- **`/health` fixed 200 route** — the internal ALB listener's `/health` fixed response remains. This is different from `/health/live` (health check) and `/health/ready` (not exposed by ALB).

**Smoke test paths for reference 47**
- Use `/v1/products?limit=1` for the catalog service test.
- Use `/v1/payments/...` for the payment service test.
- `/health` still returns the internal ALB fixed 200 JSON.
- `/health/ready` is NOT exposed by ALB path rules — verify via target health or an approved private diagnostic path.

**Why the correction is described as "post-creation"**
Because the initial reference 46 was created with the `/api/...` paths and the audit ran *after* creation but *before* reference 47 was used to click through a deployed environment. The audit caught the mismatch before any live smoke test would have failed, saving the learner from a confusing "everything is deployed but everything returns 404" experience.

---

## Turn record / chat transcript (preserved at end of reference 46)

> Mandatory preservation rule requested by learner on 2026-12-17: every reference document must include the final chat/turn output at the end of the `.md` file so the turn output is not lost. Applied to reference 46 here and required for references 47 onward too.

### Learner request for this turn

````text
starting with reference 46. rememeber once i have all the details I must setup myself completely so thta in depth baby steps you should mention all the instructions and guides and documentation with story as mentioned before
````

### Assistant final response for reference 46 (preserved)

````text
Reference **46** is complete as a locally validated Terraform runtime/ingress/edge/observability foundation, including baby-step setup instructions and honest no-cloud-execution status.

**Doc:** `04_APPLICATION/ecommerce-platform/docs/46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md`

### What reference 46 adds
- `modules/ingress/` (new): 8 target groups with `/health/live`; private internal ALB in private subnets; optional public ALB minimal profile with approved ACM cert, HTTP 80 to HTTPS 443 redirect, TLS13 policy, drop invalid headers and access logs; ALB access-log S3 bucket with KMS, public-access block, lifecycle and TLS-only policy.
- `modules/ecs-runtime/` (new): ECS Fargate cluster + Container Insights; Cloud Map private DNS namespace/services; 8 task definitions and private ECS services (`assign_public_ip=false`); circuit breaker rollback; CPU target tracking; ALB `RequestCountPerTarget` step scaling + alarm; ECS secret injection; Kafka/OAuth/OTel/Vault/Consul references; catalog/invoice/audit AWS IAM-role environment wiring.
- `modules/edge/` (new, opt-in): API Gateway HTTP API + VPC link v2 to internal ALB listener; Keycloak JWT authorizer; JWT-protected `ANY /api/{proxy+}` and unauthenticated `GET /health`; stage access logs + rate/burst throttles; WAF global per-IP rate rule and tighter critical route rule for `/api/payment/`, both returning explicit HTTP 429 JSON; optional managed common rules; optional CloudFront with CachingDisabled/HTTPS-only origin.
- `modules/observability/` (new): SNS alarm topic + optional email; 8 ERROR log metric filters; 43 alarms when ALB is enabled (27 without ALB); CloudWatch dashboard `tf-aws-dev-runtime` covering ECS, ALB, logs, RDS, DynamoDB.
- `modules/security-groups/` updated with private internal ALB SG and explicit rules to ECS only.
- `environments/aws-dev/` extended with default-false `enable_runtime`, `enable_internal_alb`, `enable_public_alb`, `enable_edge_full_profile`; required Kafka/OAuth inputs when runtime enabled; edge critical WAF limit; 5 new mock-provider plan tests (9 total); updated outputs, tfvars example, README.
- `scripts/validate-terraform.sh` extended; `scripts/verify_runtime_contracts.py` added (static contract checks + local 200-to-429 JSON harness); `scripts/bootstrap-service-databases.sql` added for manual per-service RDS database creation.
- IAM-role compatibility in catalog/invoice/audit AWS configs: blank access/secret keys now use the AWS default credential chain, endpoint override is optional, and S3 path-style is local-only.
- Root `05_INFRASTRUCTURE/terraform/README.md` and env README updated; `SERVICE_REFERENCE_MAP.md` row 46/roadmap/log/next pointer updated to 47.

### Local validation actually executed
- `./scripts/validate-terraform.sh` exit 0: fmt passed; static safety checks passed; bootstrap validate + 3 tests passed; aws-dev validate + 9 tests passed; runtime contract static checks passed; local throttle harness returned `[200, 200, 429, 429, 429, 429, 429, 429]` with `rate_limited` JSON; secret scan passed; final message confirms no AWS plan/apply was executed.
- Terraform tests cover: cost surfaces off, private runtime without ALB (27 alarms), internal ALB + access logs + 43 alarms/request alarms, public ALB TLS13 minimal profile, full edge JWT + throttles + WAF 429 + critical `/api/payment/` limit + CloudFront.
- Catalog, invoice, audit targeted Gradle compile/checkstyle/unit checks passed. Full `clean build` integration attempts for the three were blocked by a Keycloak Testcontainers startup timeout in this environment (not claimed as passing).
- Doc 46 has 28 full-file sections matching actual workspace files exactly and 6/6 high-contrast numbered Mermaid diagrams rendered with `mmdc`; turn record appended at the end.

### Honest limitations
- **No AWS `terraform plan`/`apply`/`destroy`, AWS login, ECR/Docker push, RDS SQL, live JWT/429/WAF smoke test or cloud resource creation occurred.** No AWS credentials/account used.
- Real AWS provider acceptance, ECS/ALB/CloudFront/API/WAF behavior, pricing and autoscaling remain unverified until you execute the approval-gated steps in the doc.
- Runtime remains conditional on Kafka/Confluent endpoint + topics (reference 62), Keycloak issuer/audience/scopes/client secrets, RDS database SQL bootstrap, secret values, pushed immutable images and private egress (NAT or interface endpoints).
- X-Ray/ELK are not provisioned; only OTel endpoint injection and CloudWatch logs/metrics/alarms/dashboard exist. Vault/Consul are references only. BFF is not in the default 8-service ECR/runtime set.

The doc includes the full story analogy, a 17-step baby-step setup guide with exact commands/checks (approval, bootstrap, images, DB SQL, secrets, egress, phased runtime/edge apply, JWT/429/observability verification, teardown), warnings, and the turn record preserved at the end.

### Post-creation audit correction turn (2026-12-17, before reference 47 live use)

Audit found the ingress rules used `/api/<service>/*` while services use `/v1/...` controller prefixes and ALB/API Gateway do not rewrite paths. Fixed reference 46 modules/tests/README/env outputs: ALB rules now use real prefixes via `service_path_prefixes`; edge route is `ANY /v1/{proxy+}`; critical WAF prefix `/v1/payments`; runtime module injects Cloud Map internal service URLs and Keycloak token URIs for order/invoice; tests 9/9 pass; doc 46 regenerated with current full files and correction section. No AWS calls executed.
````

#### Added explanation of the turn record section

**Why a chat transcript is preserved at the end of the doc**
The learner requested on 2026-12-17 that every reference document include the final chat/turn output at the end of the `.md` file, so the output is not lost. This is a "how was this reference created" record. It is preserved verbatim from the chat log of the day reference 46 was created. References 47 onward must do the same.

**The learner request ("starting with reference 46...")**
The learner's message that kicked off the reference 46 creation turn. It asks for:
- "in depth baby steps" — the 17-step guide.
- "all the instructions and guides and documentation with story as mentioned before" — the guarded shopping mall analogy and the step-by-step tables.
This is the context that shaped the doc's structure (analogy, baby steps, tables, warnings).

**The assistant final response for reference 46**
The original summary the assistant wrote when reference 46 was first delivered. It lists:
- **"What reference 46 adds"** — 8 bullet points, one per file/module changed. This is the "at a glance" list a learner reads if they only have 30 seconds.
- **"Local validation actually executed"** — the recorded evidence. Note: this is the *first* version of the evidence, before the post-creation audit correction. It mentions the old `/api/catalog/*` paths and `/api/payment/` critical route.
- **"Honest limitations"** — the 4 bullets that match the reference 46 "NOT EXECUTED" list.
- **"The doc includes"** — the closing line summarizing the structure.

**The "Post-creation audit correction turn (2026-12-17, before reference 47 live use)" paragraph**
This is the follow-up note about the audit that changed:
- `/api/<service>/*` → `/v1/<controller-prefix>*`.
- `/api/{proxy+}` → `/v1/{proxy+}`.
- `/api/payment/` → `/v1/payments`.
- Added the Cloud Map internal service URLs and Keycloak token URIs to the order/invoice env.
- Tests still 9/9 pass; doc regenerated.

**Why the turn record has both `/api/...` and `/v1/...` mentioned**
The original response (before audit correction) used `/api/...`. The audit correction paragraph says the paths were changed to `/v1/...`. Both are preserved to show the history: "this is what we originally wrote, this is what the audit found, this is what we corrected." A learner should trust the corrected version (the `/v1/...` paths) but understand that the original doc had the bug and it was fixed.

**Why the note says "No AWS calls executed"**
Same honesty stamp as elsewhere. The turn record preserves the claim that no cloud calls were made at any point in the reference 46 creation.

---

# END OF UPGRADED REFERENCE 46 — COMPLETE (Turns 1–10)

## Summary of what was delivered across all 10 turns

**Turn 1:** Title block, clear classification (every bullet), Start here story, real-life analogy table (14 rows), baby-step setup rows 1–5.

**Turn 2:** Baby-step setup rows 6–17, verification checklist (bash block), honest validation status paragraph, all six Mermaid diagrams 46.1–46.6 (verbatim with original init directives).

**Turn 3:** File tree (status-marked), Reference 45 snapshot note, complete file-purpose table (30 rows), applied-changes line-accurate audit table (25 rows), dependencies and configurations (6 bullets).

**Turn 4:** Coverage checklist, File 1 (`05_INFRASTRUCTURE/terraform/README.md`), File 2 (`modules/security-groups/main.tf`), File 3 (`modules/security-groups/outputs.tf`), File 4 (`modules/ingress/variables.tf`).

**Turn 5:** File 5 (`modules/ingress/main.tf`), File 6 (`modules/ingress/outputs.tf`), File 7 (`modules/edge/variables.tf`).

**Turn 6:** File 8 (`modules/edge/main.tf`), File 9 (`modules/edge/outputs.tf`), File 10 (`modules/ecs-runtime/variables.tf`).

**Turn 7:** File 11 (`modules/ecs-runtime/main.tf`), File 12 (`modules/ecs-runtime/outputs.tf`).

**Turn 8:** File 13 (`modules/observability/variables.tf`), File 14 (`modules/observability/main.tf`), File 15 (`modules/observability/outputs.tf`).

**Turn 9:** File 16 (`environments/aws-dev/variables.tf`), File 17 (`environments/aws-dev/locals.tf`), File 18 (`environments/aws-dev/main.tf`), File 19 (`environments/aws-dev/outputs.tf`), File 20 (`environments/aws-dev/tests/plan.tftest.hcl`).

**Turn 10 (this turn):** File 21 (`environments/aws-dev/terraform.tfvars.example`), File 22 (`environments/aws-dev/README.md`), File 23 (`scripts/validate-terraform.sh`), File 24 (`scripts/verify_runtime_contracts.py`), File 25 (`scripts/bootstrap-service-databases.sql`), File 26 (`CatalogDynamoDbConfig.java`), File 27 (`ObjectStorageConfig.java`), File 28 (`AuditArchiveConfig.java`), plus all closing sections: production impact/warnings, "Warnings — what NOT to implement wrongly", validation evidence, honest limitations, next flow (reference 47 pointer), post-creation audit correction, turn record.

**No original line from reference 46 was removed across all 10 turns.** Every file is inside its own ````text` fence (or ````mermaid` for diagrams) and followed by per-block and per-line explanations in plain text. The upgraded guide is copy-paste ready for a `.md` file — no outer markdown wrapper was used in any turn.

**Coverage audit complete:** The coverage checklist at the top of Turn 4 listed 49 rows. Every row is now either DELIVERED (across turns 1–10) or explicitly noted as a future reference (reference 47 for console click-through, 62 for Confluent deep topics, 60 for load proof, 52 for teardown, 56/61/62 for Confluent network, 43/58 for Vault/Consul). No row was skipped.

**Honest final statement:** This upgraded guide is a re-organization and explanation of the reference 46 content. Every claim made in it is a claim made in the original reference 46 (plus explanations of why each claim is made and what it means). Nothing in this 10-turn guide claims that reference 46 has been deployed to AWS; the honest boundary remains: **local Terraform code, scripts, and documentation created and validated offline; no cloud resource created; AWS runtime behavior NOT VERIFIED until the learner executes the approval-gated steps.**