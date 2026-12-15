# ADR-0010: Terraform and AWS CDK Ownership Boundary

- Status: PROPOSED — amended 2026-12-15: **CDK lab dropped from this course run; Terraform-only**
- Date: 2026-12-15
- Owners: Infrastructure owner (not assigned)
- Related work packages: ARCH-01, COMP-01, INFRA-01, CDK-01

## Context and problem

The course teaches both Terraform and AWS CDK v2. If both manage the same resources, state drifts,
destroy order becomes ambiguous and evidence is unreliable. The workspace rules require one owner
per resource. The course also needs a realistic CDK lab without duplicating the whole platform.

## Decision drivers

- One IaC owner per resource.
- Multi-cloud portability (Terraform).
- Native AWS teaching (CDK).
- Independent state and teardown.
- No accidental coupling between tracks.
- Clear evidence for each tool.

## Options considered

1. **Terraform only.** Simpler, portable, but loses the CDK/CloudFormation teaching track.
2. **CDK only.** Native AWS, but not multi-cloud and not the workspace's primary IaC.
3. **Both manage the same environment.** Rejected: state conflict, destroy ambiguity, ownership
   violation.
4. **Terraform only for this course run; CDK lab retired to an optional appendix.** Chosen. The
   earlier proposal to run a separate isolated CDK lab is deferred because this run uses one IaC
   standard and one teardown path.
5. **CDK generates Terraform or vice versa.** Rejected: brittle and pedagogically confusing.

## Decision

### Terraform

- Primary and only active IaC for this course run.
- Owns `local` (where applicable), `aws-dev`, later `azure-dev`/`gcp-dev` comparison slices and all
  platform resources.
- Roots: bootstrap, network, platform, data, runtime, observability, confluent, per-cloud.
- Remote state with encryption/versioning and a lock mechanism; one state per root/environment.
- Resource prefix `tf-`, tag `iac-owner=terraform`.

### CDK (optional appendix — excluded from this course run)

The following design is retained only as an optional appendix. It creates **no environment, no
work package and no resource** in this run. If CDK is reinstated later, it requires a new ADR and
must remain fully isolated:
- One self-contained stack (proposal: `EcomCdkLab-<env>`) owning its own VPC, ECR, one ECS
  service (catalogue), ALB, DynamoDB table and log group.
- No shared VPC, subnet, security group, ECR, ALB, database or IAM role with Terraform.
- No Kafka cluster and no shared Confluent cluster. The lab catalogue runs with event
  publication disabled and still writes outbox rows; the lab does not demonstrate event
  delivery, audit or analytics. This limitation is stated in the lab guide.
- Resource prefix `cdk-`, tag `iac-owner=cdk`.
- `cdk synth` and `cdk diff` before deploy; unit assertions; `cdk destroy` plus residual check.

### Boundary enforcement

- No Terraform `import` of a CDK-owned resource, and no CDK import of a Terraform-owned resource,
  without a new ADR and a documented state handover.
- Naming and tags make ownership visible.
- A review checklist rejects any resource with two owners.
- CI can scan for forbidden cross-references.

## Consequences and trade-offs

Positive:

- No state ownership conflict.
- Both tools are taught on real, separate stacks.
- Teardown is unambiguous per track.
- Terraform remains the portable path.

Negative:

- The CDK lab duplicates some resources (VPC, ECR, ALB), which costs money during the lab.
- Two deployment pipelines and two test suites.
- Learners must understand why the same capability appears twice.

Mitigations:

- Keep the CDK lab small (catalogue only).
- Time-box and destroy it after the lab.
- Explain the ownership rule before the lab.
- Provide a comparison matrix, not a claim of equivalence.

## Security and privacy impact

- Separate IAM roles and security groups per track.
- No shared secrets.
- CDK lab uses synthetic data only.
- Least-privilege task roles in both tracks.

## Cost and operational impact

- In this run there is one deployment pipeline, one state store and one teardown path because the
  CDK lab is excluded.
- If the optional CDK appendix is reinstated later, it has its own NAT/ALB/ECS/DynamoDB costs and
  must be time-boxed.
- Two state stores, two destroy paths and CI for both tracks apply only if CDK is reinstated.

## Local development impact

- Terraform can run against local providers/emulators only where honest; most modules are planned
  and tested without applying to cloud.
- CDK synth/tests run locally without deploying.
- No cloud resource is created by a local test without explicit approval.

## Cloud deployment and teardown impact

- Terraform destroy targets only its environment and preserves its state backend.
- CDK destroy targets only the lab stack; CloudFormation may retain resources (e.g., ECR images,
  logs) that must be checked.
- Residual checks are separate per track.
- Neither track may delete the other's resources.

## Testing and evidence required

- `terraform fmt`, `validate`, `plan`, policy/security scan, module tests.
- `cdk synth`, `cdk diff`, unit assertions, snapshot review.
- A plan/diff that shows no cross-track resource references.
- Destroy evidence and residual inventory per track.
- A deliberately non-compliant plan blocked by policy.

## Official references

- Workspace: `05_INFRASTRUCTURE/README.md`, `INFRASTRUCTURE_AND_CLOUD_MAPPING.md`.
- Blueprint Part 07-08 (Terraform), Part 10 (CloudFormation/CDK), source register [S24]-[S28].
- Terraform licensing (BSL), S3 native locking and CDK best practices are **blueprint claims, not
  verified here**. Official URLs and access dates must be recorded in `10_RESEARCH/` during
  COMP-01.
