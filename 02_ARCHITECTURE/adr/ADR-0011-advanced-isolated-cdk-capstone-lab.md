# ADR-0011: Advanced Isolated CDK Capstone Lab (Reference 51A)

- Status: ACCEPTED for local-only isolated lab (2026-12-18); **cloud deployment NOT approved**
- Date: 2026-12-18
- Owners: Infrastructure/course owner (accountable human approval still required for any cloud run)
- Related work packages: CDK-01, INFRA-01, course reference 51A
- Amends: none. **Does not modify ADR-0010.** Reference 51 / ADR-0010 remains the validated minimal single-stack CDK lab.

## Context and problem

Reference 51 and ADR-0010 deliberately implement one small single-stack CDK lab:
one VPC, one ECR repository, one ECS Fargate catalogue service, one ALB, one
DynamoDB table and one log group/alarm. The capstone resume/CV sketch describes a
much broader AWS-native CDK surface (multi-stack, PrivateLink, ECS autoscaling,
NLB/VPC Link/API Gateway with validation/usage plans, DynamoDB GSIs/capacity
autoscaling, SNS/SQS fan-out/filters/DLQs, S3 presigned/lifecycle/event
notification, X-Ray sidecars, CloudWatch dashboards/alarms and cost controls).

Editing reference 51 to pretend it always covered all of that would invalidate
its recorded evidence and blur ownership. Conversely, claiming production
readiness from local synthesis alone would be dishonest.

## Decision drivers

- Preserve reference 51 and ADR-0010 exactly as validated.
- Provide a separate, explicitly optional, isolated advanced teaching lab that
  can be statically synthesized and tested offline with no AWS account.
- Keep one IaC owner per resource and never share VPC/ECR/ALB/NLB/DynamoDB/S3/
  SQS/SNS/IAM/logs with Terraform or reference 51.
- Make security/teardown guardrails explicit (encryption, public-access block,
  IAM wildcard allowlist, immutable scanned ECR, empty-on-delete, lifecycle rules,
  budget object, expiry tag).
- State the application-code gap honestly: current Java `audit-service` and
  `invoice-service` use PostgreSQL/Kafka/S3, not DynamoDB/SQS/SNS; products maps
  to `catalog-service` which supports DynamoDB.

## Options considered

1. **Expand reference 51 in place.** Rejected: would rewrite validated evidence
   and break the immutable minimal ADR-0010 teaching contract.
2. **Leave reference 51 and only write prose about broader CDK services.**
   Rejected: no testable artifacts, no synthesized evidence, high risk of
   resume/skill inflation.
3. **Add a separate advanced isolated multi-stack lab (reference 51A) with
   local synth/tests/validators only, no cloud execution, no shared resources.**
   Chosen.
4. **Deploy the advanced lab to AWS now.** Rejected in this turn: requires
   explicit account/region/budget/teardown approval, image build/push and
   application adapters; none were provided.

## Decision

### Scope and ownership

- New project: `05_INFRASTRUCTURE/aws-cdk-advanced/`.
- New doc: `04_APPLICATION/ecommerce-platform/docs/51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md`.
- New validator/map row: reference `51A` (optional extension), **not** a new
  canonical numbered reference in the `01`–`65` sequence. The canonical next
  numbered move remains **`52`** (environment lifecycle).
- Environment allowlist: only `aws-cdk-advanced`.
- Naming: prefix `cdk-adv-aws-cdk-advanced`, stack prefix
  `EcomCdkAdv-aws-cdk-advanced`, VPC CIDR `10.52.0.0/16`, tags
  `env=aws-cdk-advanced`, `owner=course-platform`,
  `purpose=ecommerce-platform-aws-cdk-advanced-lab`, `expiry=2026-12-31`,
  `iac-owner=cdk`, `data-class=synthetic`, `cost-center=ecom-course`,
  `track=advanced-isolated`.
- No cross-stack imports from Terraform or reference 51 are permitted. Only
  internal imports rooted at `EcomCdkAdv-aws-cdk-advanced-` are allowed.

### Six stacks (local synth only)

- `NetworkStack`: VPC two AZs, public/private subnets, one NAT gateway,
  DynamoDB/S3 gateway endpoints, ECR API/ECR Docker/CloudWatch Logs/STS
  interface endpoints, VPC flow logs to a 7-day log group, ALB and service
  security groups.
- `EcrStack`: three immutable, scan-on-push, lifecycle-bounded repositories
  (`products`, `audit`, `invoices`) with `EmptyOnDelete` and destroy policy.
- `DataStack`: three DynamoDB tables (products PAY_PER_REQUEST + GSI1; invoices
  PAY_PER_REQUEST + GSI1/GSI2; audit PROVISIONED 5/5 with 70% autoscaling to
  50), all with composite key, PITR, streams and AWS-managed SSE; invoice S3
  bucket with SSE-S3, complete public-access block, ACLs disabled, TLS-enforced
  bucket policy, versioning, lifecycle rules, CORS and event notification to
  SQS; three main SQS queues + three DLQs; two SNS topics with filtered SQS
  subscriptions and subscription DLQs.
- `ComputeStack`: one ECS cluster; three Fargate task definitions/services
  (`products`, `audit`, `invoices`); X-Ray daemon sidecar
  `public.ecr.aws/xray/aws-xray-daemon:3.3.15`; scoped task/execution roles;
  log groups; target-tracking CPU/memory autoscaling (min 1, max configurable);
  circuit-breaker rollback; env wiring. Event scheduling flag is forced false.
- `EdgeStack`: public HTTP ALB with `/audit` and `/invoices` path rules;
  internal NLB listeners 8081/8082/8083; six target groups; API Gateway REST API
  with VPC Link private integrations to the NLB; request validator and Product/
  Invoice models; API key and usage plan (1000/day, 25 rate, 50 burst); access
  logging to CloudWatch; `cloudWatchRole: true`; X-Ray tracing.
- `ObservabilityStack`: alarm SNS topic, CloudWatch dashboard, 17 alarms (ALB/API
  5xx, ECS CPU/memory per service, DynamoDB throttles per table via
  `metricThrottledRequestsForOperation`, SQS oldest-message age, DLQ not-empty),
  X-Ray group and sampling rule, monthly COST budget of USD 25.

### Execution boundary (this decision)

- Allowed and executed: offline `npm ci`, strict TypeScript build, Node
  assertion/snapshot tests, temp-directory no-AWS `cdk synth`, static template
  validator, project scan, doc validator, Mermaid renders.
- Explicitly NOT executed and NOT approved by this ADR: any AWS credential use,
  AWS account/region targeting, `cdk bootstrap`, `cdk diff`, `cdk deploy`,
  image builds/pushes, live HTTP/JWT/API key/usage-plan smoke, Console/CLI
  inspection of deployed resources, alarm delivery proof, `cdk destroy`,
  residual verification.
- No `cdk.out/` or `cdk.context.json` residue is committed or left behind.

### Application-code honesty

- The synthesized task definitions and env vars describe intended wiring; they
  are not proof that the Java services speak those protocols.
- `audit-service` currently uses PostgreSQL/Kafka (and archives to S3) — not
  DynamoDB/SQS/SNS; `invoice-service` currently uses PostgreSQL/Kafka/S3
  (`INVOICE_STORAGE_BUCKET`) — not DynamoDB/SQS/SNS. Adapters/tests would be
  required before any live deployment.
- `products` corresponds to `catalog-service`, which supports the DynamoDB table
  name/GSI configuration described here.
- Cloud deployment of this lab remains blocked until adapters exist or the task
  definitions are explicitly re-scoped to actual service code, and until
  human approval for account/region/budget/teardown is recorded.

## Consequences and trade-offs

Positive:

- Reference 51/ADR-0010 evidence is preserved.
- The broader CDK surface is expressed as real, statically validated IaC with
  unit/snapshot assertions and guardrails instead of resume-only claims.
- Isolation and teardown hazards are explicit (budget object, expiry tag,
  versioned/lifecycle S3, ECR empty-on-delete, 7-day logs).

Negative / risks:

- More code and docs to maintain; local synth is not deployment proof.
- The advanced lab describes target wiring beyond current Java service code.
- If ever deployed, it creates billable resources (NAT, ALB, NLB, Fargate,
  API Gateway, DynamoDB, S3, SQS, SNS, CloudWatch, budget) and requires full
  teardown/residual verification.
- Two isolated CDK labs (51 and 51A) plus Terraform coexist conceptually; clear
  naming/tags and ADR boundaries must be kept to avoid ownership confusion.

Mitigations:

- Keep reference 51 untouched; mark 51A as optional isolated extension.
- Keep the canonical numbered roadmap pointer at `52`.
- Fail-closed config, validator allowlists, and honest limitation sections.
- Cloud procedures are documented only, never run here.

## Security and privacy impact

- Synthetic data only; no secrets in templates or code.
- S3 public access blocked, ACLs disabled, TLS enforced; DynamoDB/SQS/SNS
  encrypted; ECR immutable with scan-on-push; non-root container uid `10001`;
  no public IPs on Fargate tasks; narrow security group ingress/egress.
- IAM wildcard resources limited to documented unavoidable cases:
  `ecr:GetAuthorizationToken`, X-Ray daemon actions, AWS-managed API Gateway
  CloudWatch logs policy, and CDK S3 custom-resource Lambda basic execution role.
- Local HTTP-only lab ALB and API key usage plan are not production auth/WAF/TLS;
  the literal API key in the template is a lab placeholder, not a secret.

## Cost and operational impact

- No cost incurred in this turn (no AWS calls/resources created).
- If ever deployed, requires budget/threshold approval and teardown date;
  reference 52 lifecycle/residual discipline applies before and after, and
  CloudWatch budget objects are not a hard spending cap.
- `cdk destroy` is not proof of zero residual; ECR images, versioned S3 objects,
  DynamoDB PITR/backups, log groups, budget objects, ENIs/EIPs, IAM roles and
  API Gateway VPC Link must be independently checked.

## Testing and evidence required

Already executed locally:

- Offline `npm ci`, `npm run build`, 11 Node tests with snapshot match.
- Temp-dir no-AWS synth of six templates (169 resources across 56 types).
- Template validator, project scan, doc validator, 10 Mermaid renders.

Required before any future cloud claim (NOT EXECUTED):

- Recorded human approval (account, region, budget, teardown date).
- Re-scope/adapter decision for Java services; image build/push; `cdk diff`
  review; phased deploy; live smoke; alarm/usage-plan/tracing verification;
  `cdk destroy --all`; independent residual/cost report; update doc/map evidence
  with actual outputs.

## Official references

- `02_ARCHITECTURE/adr/ADR-0010-terraform-and-cdk-ownership.md` (unchanged)
- `04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md` (unchanged)
- `04_APPLICATION/ecommerce-platform/docs/51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md`
- `05_INFRASTRUCTURE/aws-cdk-advanced/`
