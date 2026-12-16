# 46 — AWS Terraform Runtime, Ingress, Edge Security and Observability Full Reference

> **Reference order:** 46 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md`
> **Service/scope:** Terraform runtime root under `05_INFRASTRUCTURE/terraform/` — ECS Fargate runtime, private/internal and optional public ALB ingress, optional API Gateway/VPC Link/JWT/WAF/CloudFront edge, autoscaling/circuit breaker, Vault/Consul/OTel references, CloudWatch alarms/dashboard, plus IAM-role compatibility in the three AWS-SDK service configs.
> **Slice:** Reference 46 runtime/ingress/edge/observability foundation. Confluent deep topics/schemas/ACLs/private network remain references 56/61/62; post-deploy Console/CLI verification is reference 47; lifecycle/teardown is reference 52.
> **Document status:** LOCAL TERRAFORM CODE + SCRIPT + DOC CREATED AND VALIDATED OFFLINE — **NO AWS `terraform plan`/`apply`/`destroy`, ECR push, RDS bootstrap or live edge smoke test was executed; NO cloud resource created**
> **Applied in actual repository:** LOCAL TERRAFORM/CODE YES; AWS APPLY/RUNTIME NOT RUN / NOT VERIFIED
> **Predecessor reference:** `45-AWS_TERRAFORM_BOOTSTRAP_NETWORK_PLATFORM_DATA_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`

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

## Start here — real-life analogy, why it matters, and numbered visual map (reference 46)

**Story in plain words (the guarded shopping mall):** Reference 45 built the fenced campus, locked utility rooms, record cabinets and staff ID printing rules. Reference 46 opens the mall for business. First, parcels containing each shop’s equipment arrive in locked warehouses (ECR images). Shop workers (ECS Fargate tasks) work only in locked back rooms (private subnets) and never stand on the street (no public IP). Inside the mall, a private reception desk (internal ALB) knows which corridor leads to each shop (actual service controller prefixes (`/v1/products*`, `/v1/orders*`, `/v1/inventory*`, `/v1/payments*`, `/v1/invoices*`, `/v1/audit/records*`, `/v1/notifications*`, `/v1/analytics*`)), checks whether each worker is alive (`/health/live`) and writes every visitor into a security logbook (ALB access logs S3 bucket). For customers, you have two approved choices: a small street-facing reception window with a strict modern lock (public ALB minimal profile: TLS 1.3/1.2, HTTP→HTTPS redirect), **or** a full airport-style checkpoint (CloudFront + WAF + API Gateway HTTP API + VPC Link v2) where the guard first checks the visitor’s signed wristband (Keycloak JWT), then a crowd counter (API Gateway throttles), then a super-strict crowd counter for the payment corridor (`/v1/payments` WAF rule), and anyone over the limit is politely turned away with a **429 Too Many Requests** sign. Behind the scenes, a floor supervisor (Cloud Map) keeps a phone directory of shops, an automatic staffing manager adds or removes workers when the queues or CPU get busy (target tracking + step scaling), and a safety supervisor rolls back a bad new training manual if workers fail their health check (deployment circuit breaker). Finally, a CCTV/monitoring room (CloudWatch logs/metrics/alarms, SNS alarm bell, dashboard) watches every shop, database and counter. **Golden rule:** no adult approval slip (reference 44), no keys (bootstrap state/KMS), no parcels (images), no address book (Kafka/Keycloak), no opening the gates.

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

### Detailed baby-step setup guide — what to do, why, and how to verify

> **Read this first:** Every AWS step below is **human approval-gated and NOT executed by this reference turn**. Run commands in a disposable, approved AWS account/region only after reference 44 is signed and the budget/teardown owner is recorded. Never paste secrets into `terraform.tfvars`, source files, chat, Git or Terraform variables.

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Prepare tools: JDK 21, Docker daemon, AWS CLI v2, Terraform >= 1.10 (local validation used Terraform 1.17.2), `psql` or AWS RDS Query Editor, and an approved AWS SSO profile. Do not create access keys. | Prevents static key leakage and wrong tool versions. | `terraform version`, `aws --version`, `docker info`, `java -version`, `aws sts get-caller-identity --profile <approved-profile>` shows the intended approved account (only when you choose to log in). |
| 2 | Complete reference 44: root MFA, Organization/OUs, IAM Identity Center/SSO role, region, CloudTrail/Config/GuardDuty, Budgets/alerts, tags, SCP review, signed `approval-checklist.md`. | Account safety and cost guardrails are prerequisites; reference 46 creates paid resources. | Signed checklist; budget alert email confirmed; `aws ce get-cost-and-usage` query plan understood; teardown date/owner recorded. |
| 3 | From the workspace, run local validation (no AWS credentials needed): `cd 05_INFRASTRUCTURE/terraform && ./scripts/validate-terraform.sh`. | Proves the Terraform tree, mock tests, static contracts, local 429 harness and secret scan are green before touching cloud. | `fmt` passes; bootstrap tests 3 passed; aws-dev tests 9 passed; runtime contracts OK; statuses `[200, 200, 429, ...]`; secret scan OK; final line says no plan/apply was executed. |
| 4 | If not already done in reference 45, complete bootstrap state bucket/KMS with explicit approval: `cd bootstrap`, copy example tfvars (ignored), `terraform init`, `terraform validate`, `terraform plan -out=bootstrap.tfplan`, review, then separately approved `terraform apply bootstrap.tfplan`. Do not commit plan/state/tfvars. | State must live encrypted/versioned/locked before the environment creates many resources. | Bootstrap outputs give state bucket name, region, KMS key ARN. Copy them into `environments/aws-dev/backend.hcl` (ignored). |
| 5 | Prepare database schema for the disposable lab. After the base/RDS apply, run `scripts/bootstrap-service-databases.sql` as the RDS master user against `postgres` (RDS Query Editor with the RDS-managed secret, or an approved psql route inside VPC). This creates `orders`, `inventory`, `payments`, `invoices`, `audit`, `notifications`, `analytics`. | The apps expect one database per DB-backed service; the single RDS instance starts with only `ecommerce`. Without this, Flyway/JDBC startup fails. | `SELECT datname FROM pg_database;` lists all 7 service databases; no password was typed into Terraform or SQL files. |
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

**Honest validation status for this edit:** Terraform format/validate/tests (mock AWS provider), static runtime/edge/observability checks, the offline 429 response-contract harness, secret scan and all Mermaid diagrams in this document were executed/validated locally. Java sources changed in this slice passed targeted compile/checkstyle/unit checks (see actual evidence). **No real AWS plan/apply/destroy, ECR push, RDS SQL run, live edge/JWT/429/WAF test, CloudFront/ACM/DNS action, or cloud resource creation occurred. AWS runtime behavior remains NOT VERIFIED until you execute the approved steps above.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 46.1 — End-to-end private runtime and edge request path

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

### Diagram 46.2 — Approval-gated phased rollout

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

### Diagram 46.3 — Autoscaling and circuit-breaker rollback flow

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

### Diagram 46.4 — Observability metrics, alarms, SNS and dashboard flow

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

### Diagram 46.5 — Layered rate limiting and 429 contract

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

### Diagram 46.6 — Operator/Terraform/cloud verification sequence (no cloud call by this turn)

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

### Dependencies and configurations

- **Terraform CLI used:** `Terraform v1.17.2` on `darwin_arm64`; lockfiles keep `hashicorp/aws` **6.75.0** (required `~> 6.0`, `required_version >= 1.10.0`). No new provider was added; `mock_provider "aws"` used by tests.
- **No Gradle dependency lockfile change** from reference 46; Java edits only use existing AWS SDK v2 classes (`DefaultCredentialsProvider`, `DynamoDbClientBuilder`, `S3ClientBuilder`, `S3Presigner.Builder`). Builds used JDK 21.
- **Terraform runtime images:** default tag `bootstrap` is a placeholder; ECR repos are IMMUTABLE, so use unique tags or `runtime_image_overrides` full digest references.
- **ECS task environment mapping:** `SPRING_PROFILES_ACTIVE=aws`, `SERVER_PORT=8080`, `AWS_REGION`, `KAFKA_BOOTSTRAP_SERVERS`, `OAUTH_ISSUER_URI`, `OAUTH_AUDIENCE=<service>-service`; catalog `CATALOG_DYNAMODB_REGION`, `CATALOG_DYNAMODB_ENDPOINT=https://dynamodb.<region>.amazonaws.com`, blank `CATALOG_DYNAMODB_ACCESS_KEY/SECRET_KEY` (default IAM role chain), `CATALOG_TABLE_NAME`, `CATALOG_AUTO_CREATE_TABLE=false`; DB services `DB_URL=jdbc:postgresql://<rds-endpoint>:5432/<service-db>` with `DB_USERNAME`/`DB_PASSWORD` injected from RDS managed secret JSON keys `username`/`password`; invoice `INVOICE_STORAGE_REGION`, `INVOICE_STORAGE_ENDPOINT=https://s3.<region>.amazonaws.com`, blank access/secret keys, `INVOICE_STORAGE_BUCKET`; audit analogous `AUDIT_ARCHIVE_*`; payment/notification placeholder secret ARNs as ECS secrets; optional OTel/Vault/Consul env; `extra_service_environment` and `extra_service_secrets` extension maps.
- **Autoscaling semantics:** Terraform creates service with `desired_count`; `ignore_changes=[desired_count]` means subsequent Terraform applies do not overwrite autoscaler changes. To pause charges after creation, use `aws ecs update-service --desired-count 0`; changing baseline semantics requires autoscaling min/max or recreate/taint planning.
- **Cost switches:** runtime/ALB/edge/CloudFront are all gated behind explicit false-by-default flags; ALB/NAT/EIP/interface endpoints/CloudFront/API Gateway/WAF/RDS/Fargate/CloudWatch logs/alarms/SNS/Secrets Manager/KMS can bill. No zero-cost claim.

## Complete file contents (copy-paste full current files for reference 46)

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


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- **Pros:** private-by-default ECS runtime (no public IPs), internal ALB behind private subnets, optional tiny public ALB TLS13 profile or full JWT-protected API edge with VPC link v2, explicit stage throttles and WAF 429 global + critical-route limits, ALB access logs encrypted/public-blocked, Cloud Map discovery, CPU target tracking + ALB step scaling with circuit breaker rollback, least-privilege existing task roles and secret injection, IAM-role-compatible catalog/invoice/audit clients, comprehensive CloudWatch alarms/dashboard, all cost-bearing resources opt-in and mock-tested.
- **Cons / trade-offs:** edge full profile uses one `ANY /v1/{proxy+}` JWT route with a single audience `ecommerce-api`; services currently validate their own `-service` audiences too, so Keycloak tokens/clients must be configured consistently (or use custom audiences/extra routes in a later refinement); CloudFront WAF (CLOUDFRONT scope) is not separately created — WAF is REGIONAL on the API Gateway stage, CloudFront forwards to the API; CloudFront has no custom domain/ACM in this module (default cloudfront domain with default cert) unless you add one; API Gateway HTTP API does not expose X-Ray stage tracing in the current provider schema, so X-Ray/ELK are not provisioned (only OTel endpoint injection + CloudWatch logs/metrics/alarms/dashboard exist); single shared RDS instance/master secret with one database per service is disposable-lab isolation, not production per-service credential isolation; Vault/Consul are environment references only; SNS email requires manual confirmation; ALB/NAT/interface endpoints/CloudFront/Fargate/CloudWatch/SNS/Secrets Manager/KMS can bill; `runtime_required_inputs` check produces a warning/check failure but the ECS task-definition precondition blocks apply for missing Kafka/OAuth.
- **Operational:** no plan/apply/state/cloud resource exists yet. You must execute reference 44 approval, reference 45 bootstrap/base apply, image build/push, DB SQL bootstrap, secrets population, egress decision, phased plan/apply, smoke/JWT/429 tests, observability confirmation and reference 52 teardown/residual.

### Warnings — what NOT to implement wrongly
- Never commit `terraform.tfvars`, `backend.hcl`, `.tfstate`, `.tfplan`, `.terraform/`, image credentials, Keycloak client secrets, webhook secrets, tokens or private keys; `.gitignore` is a safety net, not permission to be careless.
- Never enable public ALB without an approved ACM certificate in the same region, or full edge without Keycloak issuer/audience, internal ALB, WAF/throttle limits and budget approval.
- Never enable WAF/CloudFront/API Gateway and expect zero cost; CloudFront/API Gateway request and WAF rule/request charges apply; NAT/EIP/interface endpoints are hourly; Fargate tasks and ALB run hourly while desired_count > 0.
- Never run Terraform with `enable_runtime=true` while `kafka_bootstrap_servers`/`oauth_issuer_uri` are placeholders; never leave `runtime_default_image_tag="bootstrap"` without pushing that tag or overriding image tags/digests.
- Never make ECS tasks public (`assign_public_ip=false` required), never open RDS to `0.0.0.0/0`, never add admin/debug listener paths, never disable ALB access logs or RDS encryption, never store DB passwords in Terraform variables/state.
- Never treat the local 429 harness or mock tests as proof of real AWS WAF/API Gateway behavior; real 429s, JWT rejection, target health, autoscaling and CloudFront behavior must be verified after approved deploy (reference 47/60).
- Never claim X-Ray/ELK is deployed; only OTel endpoint injection and CloudWatch observability are implemented. Never claim Confluent topics/schemas/ACLs/private network are created here; reference 62 owns that.
- Never destroy bootstrap state bucket/KMS before environment destroy completes; scale ECS to 0 first to stop task charges, then follow reference 52 residual checks; billing data lags.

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

### Honest limitations / deferred items
- No real AWS plan/apply/deployment; real provider acceptance of the new resources, IAM permissions, ECS task startup, ALB target health, CloudFront/API/WAF behavior, quotas, pricing and S3 native lockfile behavior remain **NOT VERIFIED**.
- Application cloud readiness beyond IAM credentials is conditional: Kafka/Confluent endpoint/credentials and topic creation (reference 62), Keycloak realm/clients/audiences/scopes and client secrets for order→payment and invoice→order (extra secret wiring), RDS per-service database SQL bootstrap, secret values, image availability and egress are external prerequisites. Local app defaults still target localhost if envs are omitted.
- Full ECS/Keycloak integration suite was blocked by Keycloak Testcontainers startup timeout in this environment; only compile/checkstyle/unit checks passed for the changed Java configs.
- BFF service is not included in the default ECR/service list/runtime (8 business services); API Gateway JWT audience is a single `ecommerce-api` while services also expect `<service>-service` audiences, so configure Keycloak tokens/audiences accordingly or refine per-service routes later.
- No X-Ray/ELK/OpenSearch provisioning, no Vault/Consul server creation, no custom CloudFront domain/ACM, no API Gateway custom domain, no CloudFront-scope WAF ACL (REGIONAL WAF on API Gateway stage only), no route-level critical throttle beyond WAF critical path rule, no load/autoscaling stress proof (reference 60), no teardown run (reference 52).

## Next flow

Reference **47** (`47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`) — exact AWS Console click-through + CLI verification for the deployed Terraform stack (state/outputs, VPC/subnets/routes/SGs, ECR, ECS cluster/services/tasks/logs, ALB target health, RDS, DynamoDB, S3, KMS, Secrets Manager, API Gateway/CloudFront/WAF, CloudWatch dashboards/alarms/X-Ray, Budgets/Cost residual) with smoke HTTP/JWT/429 checks and normal-vs-error explanations. It runs only after approved deployment of reference 46 (and 44/45 prerequisites); no cloud verification is claimed by this doc.

## Post-creation audit correction — routing prefixes, internal service URLs and smoke clarity (2026-12-17)

A later audit before reference 47 live use found that ALB path rules forwarded `/api/<service>/*` unchanged to services whose controllers actually use `/v1/products`, `/v1/orders`, `/v1/inventory`, `/v1/payments`, `/v1/invoices`, `/v1/audit/records`, `/v1/notifications`, `/v1/analytics`; ALB cannot rewrite path prefixes, and API Gateway HTTP API integration also forwarded the path unchanged. Reference 46 was corrected as follows:

- `modules/ingress`: added `service_path_prefixes` map default (real controller prefixes) and changed both internal/public listener rules to `${prefix}*`; added output `service_path_prefixes`.
- `modules/edge`: API route now `ANY /v1/{proxy+}`; critical WAF route default now `/v1/payments` (env variable/tfvars example/tests updated). The WAF critical rule still matches all payment endpoints; target group health `/health/live` is unchanged.
- `modules/ecs-runtime`: added automatic service-to-service env vars so tasks do not default to localhost: order `INVENTORY_BASE_URL=http://inventory.ecom.internal:8080`, `PAYMENT_BASE_URL=http://payment.ecom.internal:8080`, `SAGA_TOKEN_URI=<issuer>/protocol/openid-connect/token`; invoice `ORDER_SERVICE_BASE_URL=http://order.ecom.internal:8080`, `INVOICE_ORDER_TOKEN_URI=<issuer>/protocol/openid-connect/token`. Added outputs `service_internal_urls` and `keycloak_token_uri`.
- Required Keycloak client secrets (`SAGA_INVENTORY_CLIENT_SECRET`, `SAGA_PAYMENT_CLIENT_SECRET`, `INVOICE_ORDER_CLIENT_SECRET`) still must be supplied outside Terraform state using `runtime_extra_service_secrets` ARNs as documented; they were not invented/embedded.
- `environments/aws-dev` outputs/tests updated: 9/9 mock-provider tests still pass, now also asserting catalog/order/payment path prefixes and route `ANY /v1/{proxy+}` + critical `/v1/payments`.
- Smoke paths for reference 47 must use real service paths (`/v1/products?limit=1`, `/v1/payments/...`); `/health` remains the private internal ALB fixed 200 route; readiness `/health/ready` is not exposed by ALB path rules and is verified via target health/logs or an approved private diagnostic path.

## Turn record / chat transcript (preserved at end of reference 46)

> Mandatory preservation rule requested by learner on 2026-12-17: every reference document must include the final chat/turn output at the end of the `.md` file so the turn output is not lost. Applied to reference 46 here and required for references 47 onward too.

### Learner request for this turn

```text
starting with reference 46. rememeber once i have all the details I must setup myself completely so thta in depth baby steps you should mention all the instructions and guides and documentation with story as mentioned before
```

### Assistant final response for reference 46 (preserved)

```text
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
```

