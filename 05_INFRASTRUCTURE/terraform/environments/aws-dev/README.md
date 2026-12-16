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
