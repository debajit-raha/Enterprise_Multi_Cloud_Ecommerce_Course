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
