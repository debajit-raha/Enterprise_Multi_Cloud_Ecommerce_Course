# aws-dev Terraform environment root (references 45 + 46)

Wires KMS, network/VPC, security groups (public/internal ALB, ECS, RDS), ECR, DynamoDB catalog,
RDS PostgreSQL, S3 buckets, CloudWatch log groups, placeholder Secrets Manager containers,
least-privilege ECS task roles, and (reference 46, opt-in) runtime/ingress/edge/observability
modules. Remote state uses the S3 backend with encryption, KMS key and S3 native lockfile
(`use_lockfile = true`), configured via `-backend-config=backend.hcl` from bootstrap outputs; no
state, plans or real tfvars are committed.

## Prerequisites (all before any real plan/apply)

1. **Reference 44 approval and SSO:** every gate in
   `04_APPLICATION/ecommerce-platform/platform/aws-account/approval-checklist.md` is approved (not
   `PENDING`). Copy `platform/aws-account/cli-profiles.example` to `~/.aws/config` with approved
   values and run `aws sso login --profile course-dev` (or the approved profile); optionally run
   `platform/aws-account/verify-aws-account-setup.sh`. AWS CLI v2 is required for SSO and for the
   reference 52 lifecycle controller; it is absent in the current local environment, so all cloud
   CLI/apply steps remain **NOT EXECUTED**.
2. **Terraform `>= 1.10.0`** (validated locally with `1.17.2`) and the committed
   `.terraform.lock.hcl` pinning `hashicorp/aws` `6.75.0`. Python `3.12.12` for local validators;
   Docker is optional (only `validate-terraform-policy.sh` uses Conftest/TFLint images).
3. **Bootstrap applied** (reference 45, `bootstrap/README.md`) under separate approval, producing
   `state_bucket_name` and `state_kms_key_arn`.

## Files to edit/use (all ignored by Git; never commit)

```bash
cd 05_INFRASTRUCTURE/terraform
export AWS_PROFILE=course-dev
aws sso login --profile course-dev

cp environments/aws-dev/backend.hcl.example environments/aws-dev/backend.hcl
cp environments/aws-dev/terraform.tfvars.example environments/aws-dev/terraform.tfvars
```

Edit `environments/aws-dev/backend.hcl` (ignored):
- `bucket` = bootstrap output `state_bucket_name` (replace `REPLACE_WITH_BOOTSTRAP_STATE_BUCKET`)
- `kms_key_id` = bootstrap output `state_kms_key_arn` (replace `REPLACE_WITH_BOOTSTRAP_KMS_KEY_ARN`)
- `key = "env/aws-dev/terraform.tfstate"` (update only if the environment/key is deliberately renamed)
- `region` = same approved region as `aws_region` in tfvars
- keep `encrypt = true` and `use_lockfile = true`

Edit `environments/aws-dev/terraform.tfvars` (ignored):
- `aws_account_id` = approved **12-digit** account ID (replace `111122223333`)
- `aws_region` = approved region (`us-east-1` default; keep `backend.hcl` region in sync)
- `expiry` = real future teardown date `YYYY-MM-DD`; do not leave a placeholder/past date
- `owner`, `cost_center`, `data_class`, `environment`
- `alb_https_ingress_cidrs` = approved edge CIDRs (default `["0.0.0.0/0"]` is the whole internet;
  tighten for any non-demo environment)
- keep cost-bearing flags at their safe default until separately approved: `enable_nat_gateway = false`,
  `enable_interface_endpoints = false`, `enable_runtime = false`, `enable_internal_alb = false`,
  `enable_public_alb = false`, `enable_edge_full_profile = false`
- optional topology/sizing overrides: `vpc_cidr`, `availability_zones` (exactly two),
  `public_subnet_cidrs`/`private_subnet_cidrs` (exactly two each), `service_names`,
  `log_retention_days`, `placeholder_secret_names`, `rds_*`, `dynamodb_*`, `buckets`.

Reference 46 runtime additions are **all disabled by default**: `enable_runtime=false` creates no
ECS/ALB/edge/observability resources. Enable only after reference 44 approval, image pushes,
Kafka/Keycloak endpoints and cost review:
- `enable_runtime=true` requires `kafka_bootstrap_servers` (approved Kafka/Confluent bootstrap
  broker endpoint; commonly an MSK or Confluent Cloud cluster, or a separately approved lab) and
  `oauth_issuer_uri` (Keycloak issuer URL; enforced by `check "runtime_required_inputs"`), plus
  `runtime_image_tags` or `runtime_image_overrides` with immutable pushed image tags/digests.
- `enable_internal_alb=true` adds the private internal ALB, access-log bucket and 8 ALB request
  alarms.
- `enable_public_alb=true` requires an approved `public_alb_certificate_arn` (ACM) and uses
  `ELBSecurityPolicy-TLS13-1-2-2021-06`.
- `enable_edge_full_profile=true` requires `enable_runtime=true`, `enable_internal_alb=true` and
  `keycloak_issuer_uri` (plus `keycloak_audience`, JWT authorizer, stage throttles, WAF global
  and critical-route `/v1/payments` 429 rules, optional CloudFront; `enable_cloudfront` defaults
  true only when the full edge profile is enabled).
- Private ECS tasks need `enable_nat_gateway=true` (one NAT if `single_nat_gateway=true`) **or**
  `enable_interface_endpoints=true` for ECR/Logs/Secrets/SSM/KMS access; both are cost-bearing
  opt-ins, and S3/DynamoDB gateway endpoints are always on (free).
- Secret values are **not** in Terraform: populate the placeholder Secrets Manager secrets out of
  band after apply, and run `scripts/bootstrap-service-databases.sql` as the RDS master user before
  expecting services to become healthy.
- Optional observability/OTel/Vault/Consul variables (`alarm_email`,
  `otel_exporter_otlp_traces_endpoint`, `vault_addr`, `consul_http_addr`) carry endpoints only,
  never secret values.

## Exact local validation (no cloud credentials needed)

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh
```

This runs `terraform fmt -check -recursive`; static safety checks (private encrypted RDS with
managed master password, no public DB ingress under either legacy `aws_security_group_rule` or
modern `aws_vpc_security_group_ingress_rule`, no auto-public-IP subnets, S3/DynamoDB gateway
endpoints, TLS/KMS-only state bucket, KMS rotation, S3 native backend lockfile, all AWS root
lockfiles pinned with hashes, no `iam:*`/wildcard `Action`, opt-in runtime flags default false,
private tasks, ECS circuit breaker/autoscaling, internal ALB TLS13, edge JWT/WAF 429/CloudFront
HTTPS); bootstrap `init -backend=false`/`validate`/`terraform test` (3 mock tests); environment
`init -backend=false`/`validate`/`terraform test` (9 mock plan runs covering defaults, cost
guards and runtime/edge/observability profiles); runtime contract checks + local HTTP 429 harness;
and the secret scanner. It **never** runs `terraform plan`/`apply` against AWS. The checks use
explicit `SystemExit` failures (safe under `python3 -O`) and anchored regexes rather than loose
substring/`assert` checks. Docker remains optional for the separate
`./scripts/validate-terraform-policy.sh` (structure + Conftest positive/negative fixtures + TFLint).

## Real cloud sequence (only after approval; NOT EXECUTED)

```bash
cd 05_INFRASTRUCTURE/terraform
export AWS_PROFILE=course-dev
aws sso login --profile course-dev

terraform -chdir=environments/aws-dev init -backend-config=backend.hcl
terraform -chdir=environments/aws-dev validate
terraform -chdir=environments/aws-dev plan -out=tfplan   # keep local; never commit
# Human review of plan + cost estimate/budget; separate explicit apply approval:
terraform -chdir=environments/aws-dev apply tfplan
rm -f environments/aws-dev/tfplan
```

No fixed monthly cost is quoted (AWS prices/quotas vary and change); estimate from the approved
plan with AWS pricing/calculator against the budget cap before enabling cost-bearing flags. NAT,
interface endpoints, ALB, Fargate tasks, RDS, S3, KMS, WAF/API Gateway and CloudFront can all
incur charges; AWS billing can lag, so never claim zero cost.

Teardown/residual follows reference 52 (`06_OPERATIONS/environment-lifecycle/README.md`): after a
reviewed destroy plan, `down` requires typed confirmation plus `ALLOW_CLOUD_READ=1` and
`ALLOW_CLOUD_LIFECYCLE=1` (and `LIFECYCLE_EXPECTED_ACCOUNT_ID`, `LIFECYCLE_EXPIRY`, `AWS_PROFILE`
and a matching `backend.hcl`); it never destroys source/IaC/evidence or the remote state backend.
Destroy the environment before destroying the bootstrap bucket/KMS key, and check residuals
(including billing lag) afterward.

References: `04_APPLICATION/ecommerce-platform/docs/44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`,
`.../docs/46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md`,
`.../docs/49-TERRAFORM_SCRIPT_STRUCTURE_MODULES_BACKEND_POLICY_TESTS_FULL_REFERENCE.md`,
`.../docs/52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md`, and
`.../docs/43-Explanation-HASHICORP_VAULT_SECRETS_DYNAMIC_DB_CREDENTIALS_SLICE_FULL_REFERENCE.md`.
