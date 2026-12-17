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
