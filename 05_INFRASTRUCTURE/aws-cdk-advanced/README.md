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
