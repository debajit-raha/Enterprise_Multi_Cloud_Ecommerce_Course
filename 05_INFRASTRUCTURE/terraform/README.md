# Terraform track (references 45 + 46 + 49)

Terraform is the single owner of AWS platform infrastructure. The isolated `05_INFRASTRUCTURE/aws-cdk/`
track is a later comparison lab and must never own/share Terraform resources. No cloud resource is
created by references 45/46; local validation uses `terraform fmt`, `validate` and `terraform test` with
`mock_provider "aws"` only, plus an offline runtime contract/429 harness.

## Requirements (locally verified)

- **Terraform CLI `>= 1.10.0`** (S3 native state locking requires 1.10+; locally validated with **Terraform `1.17.2`**).
- **AWS provider `hashicorp/aws` `6.75.0`** pinned by committed `.terraform.lock.hcl` files (`~> 6.0` constraint in `versions.tf`); do not delete the lockfiles.
- **Python `3.12.12`** for offline validators (`scripts/verify_runtime_contracts.py`, `scripts/verify_terraform_structure.py`, `04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py`).
- **Docker `28.3.3` optional** — only `scripts/validate-terraform-policy.sh` uses pinned Conftest/TFLint container images; `scripts/validate-terraform.sh` needs no Docker, no AWS credentials and no AWS account.
- **AWS CLI v2 + approved SSO profile** only for a future human-approved cloud run (reference 44 / reference 52); not needed for local validation. AWS CLI v2 is absent in the current local environment, so cloud CLI steps remain `NOT EXECUTED`.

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

## Files to edit before an approved AWS apply (never commit real values)

All real tfvars/backend/state/plan files are git-ignored and must stay local.

1. **Approval and SSO profile (reference 44):** complete every `PENDING` gate in
   `04_APPLICATION/ecommerce-platform/platform/aws-account/approval-checklist.md`; copy
   `platform/aws-account/cli-profiles.example` into `~/.aws/config` with approved account/role
   values; run `aws sso login --profile course-dev` (or the approved profile) and
   `export AWS_PROFILE=course-dev`. Preflight:
   `cd 04_APPLICATION/ecommerce-platform/platform/aws-account && ./verify-aws-account-setup.sh`.
2. **Bootstrap inputs:** copy `bootstrap/terraform.tfvars.example` to `bootstrap/terraform.tfvars`
   (ignored). Replace placeholder `aws_account_id` with the approved 12-digit account ID; set
   `aws_region`, `expiry` (`persistent` for persistent state infrastructure or `YYYY-MM-DD`),
   owner/cost center/data class; optionally `state_bucket_name` (if default
   `ecommerce-bootstrap-tfstate-<account-id>` is unavailable), `state_admin_principals` (IAM
   Identity Center/SSO admin role ARNs allowed to use the state key) and `deletion_window_in_days`
   (7–30, default 7). Run `terraform -chdir=bootstrap init`,
   `terraform -chdir=bootstrap validate`, `terraform -chdir=bootstrap plan -out=<local-plan>`;
   review and apply only with separate explicit approval. Bootstrap state is local at
   `bootstrap/terraform.tfstate` (ignored; keep an encrypted backup outside Git).
3. **Environment backend:** copy `environments/aws-dev/backend.hcl.example` to
   `environments/aws-dev/backend.hcl` (ignored); replace `bucket` with bootstrap output
   `state_bucket_name` and `kms_key_id` with output `state_kms_key_arn`; keep
   `key = "env/aws-dev/terraform.tfstate"`, `encrypt = true`, `use_lockfile = true`; set `region`
   to the same approved region as `aws_region`.
4. **Environment inputs:** copy `environments/aws-dev/terraform.tfvars.example` to
   `environments/aws-dev/terraform.tfvars` (ignored); set the approved 12-digit `aws_account_id`,
   `aws_region`, future teardown `expiry` (`YYYY-MM-DD`), owner/cost center/data class and approved
   `alb_https_ingress_cidrs`. Keep cost-bearing flags (`enable_nat_gateway`,
   `enable_interface_endpoints`, `enable_runtime`, `enable_internal_alb`, `enable_public_alb`,
   `enable_edge_full_profile`) at `false` until separately approved. For a later approved runtime
   apply also set `kafka_bootstrap_servers` and `oauth_issuer_uri` (required when
   `enable_runtime = true`), `keycloak_issuer_uri` (required when `enable_edge_full_profile = true`
   with `enable_internal_alb = true`), `public_alb_certificate_arn` (required when
   `enable_public_alb = true`), immutable `runtime_image_tags`/`runtime_image_overrides`, and NAT or
   interface endpoints so private tasks can reach AWS/Kafka/Keycloak. Then
   `terraform -chdir=environments/aws-dev init -backend-config=backend.hcl`,
   `terraform -chdir=environments/aws-dev validate`,
   `terraform -chdir=environments/aws-dev plan -out=<local-plan>`; review and obtain separate
   explicit apply approval. Never commit the plan or state.
5. **Runtime data/secrets outside Terraform:** after an approved environment apply, populate the
   placeholder Secrets Manager secrets out of band (never in tfvars/state/Git), build/push the 8
   immutable service images, and run `scripts/bootstrap-service-databases.sql` as the RDS master
   user. Teardown/residual follows `06_OPERATIONS/environment-lifecycle/README.md` (reference 52;
   requires `ALLOW_CLOUD_READ=1`, `ALLOW_CLOUD_LIFECYCLE=1`, `LIFECYCLE_EXPECTED_ACCOUNT_ID`,
   `LIFECYCLE_EXPIRY`, `AWS_PROFILE` and matching `backend.hcl`; AWS CLI v2 is required and real
   cloud runs are NOT EXECUTED).

Reference docs: `04_APPLICATION/ecommerce-platform/docs/44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`,
`.../docs/46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md`,
`.../docs/49-TERRAFORM_SCRIPT_STRUCTURE_MODULES_BACKEND_POLICY_TESTS_FULL_REFERENCE.md`,
`.../docs/52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md`.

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
