# Infrastructure Ownership and Multi-Cloud Mapping

- Artifact: A-07
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0010, ADR-0011, ADR-0013

## 1. Environments

| Environment | Purpose | Persistence | Cloud |
|---|---|---|---|
| `local` | Daily development, unit/integration tests, demos | Disposable | None |
| `aws-dev` | Primary disposable AWS demo | Disposable, synthetic | AWS |
| `aws-cdk-lab` | Isolated CDK teaching stack (later track) | Disposable | AWS |
| `azure-dev` | Azure portability slice (later) | Disposable | Azure |
| `gcp-dev` | GCP portability slice (later) | Disposable | GCP |
| `production` | **Not created by this course** | — | — |

Every environment has a unique name, a resource prefix, tags and its own state. No environment
shares a database, bucket, cluster, load balancer or IAM role with another.

## 2. Terraform ownership (primary)

### Root modules

| Root | Owns | State key (proposal) |
|---|---|---|
| `bootstrap` | State bucket, state encryption key, lock mechanism | `bootstrap/terraform.tfstate` |
| `network` | VPC, subnets, route tables, NAT/endpoints, security groups | `env/<env>/network.tfstate` |
| `platform` | ECR, IAM roles, KMS keys, log groups, base secrets | `env/<env>/platform.tfstate` |
| `data` | DynamoDB, RDS/Aurora, S3 buckets and policies | `env/<env>/data.tfstate` |
| `runtime` | ECS cluster/services, ALB, API Gateway, autoscaling | `env/<env>/runtime.tfstate` |
| `observability` | Alarms, dashboards, log metric filters | `env/<env>/observability.tfstate` |
| `confluent` | Confluent environment, cluster, topics, service accounts | `env/<env>/confluent.tfstate` |
| `azure-dev` | Azure resources for the portability slice | `env/azure-dev/terraform.tfstate` |
| `gcp-dev` | GCP resources for the portability slice | `env/gcp-dev/terraform.tfstate` |

### State and locking

- Remote backend with encryption, versioning and restricted access.
- The blueprint claims native S3 state locking is available and DynamoDB locking is deprecated
  legacy. This is **not verified** here and must be checked in COMP-01 before implementation.
- One state per root and environment. No workspaces used to hide environment differences.
- State files are never committed. The backend itself must survive `destroy`.
- State access is separated from deployment identity.

### Terraform rules

1. `fmt`, `validate`, `plan`, policy/security scan and tests before apply.
2. Plan is reviewed by a human; destructive changes are called out explicitly.
3. Provider versions are pinned and lock files committed.
4. Modules have inputs, outputs, examples and tests.
5. No resource is created by console and then adopted informally. Import is an explicit,
   documented operation.
6. No secret is stored in a variable or state if a secret manager reference can be used.
7. Every resource has tags: `env`, `owner`, `purpose`, `expiry`, `iac-owner`.

## 3. AWS CDK ownership boundary (isolated later blueprint track)

**Terraform owns all platform resources.** The isolated CDK lab is restored as a later required
track per blueprint Part 10 and Prompt 07. It is **not** part of the first local demo and must
never share a VPC, subnet, ECR, ALB, database, IAM role or other resource with Terraform.

### Boundary

| Concern | Terraform | CDK |
|---|---|---|
| Primary environments | Yes | No |
| Shared VPC | Yes | No |
| Shared ECR | Yes | No |
| Shared ALB | Yes | No |
| Shared databases | Yes | No |
| Teaching lab | No | Yes, fully isolated |
| State | S3 backend | CloudFormation-managed |
| Resource prefix | `tf-` | `cdk-` |
| Tag | `iac-owner=terraform` | `iac-owner=cdk` |

### CDK lab stack

A single self-contained stack (name proposal: `EcomCdkLab-<env>`) that owns:

- its own VPC with two AZs;
- its own ECR repository;
- one ECS Fargate service (catalogue only) with its own task role;
- its own ALB;
- its own DynamoDB table;
- its own log group and alarm.

It must not reference a Terraform-managed VPC, subnet, security group, ECR repository, ALB,
database or IAM role. It deploys to a dedicated account/region or a clearly prefixed stack in the
same training account, with an explicit `cdk` tag.

### CDK lab event-publication limitation

The lab deliberately has no Kafka cluster and no shared Confluent Cloud cluster, because sharing
one would break the ownership boundary. Therefore:

- the lab catalogue service runs with event publication disabled
  (`catalog.events.publisher.enabled=false` in the lab task definition);
- catalogue writes still record outbox rows so the data model stays honest;
- the lab does not demonstrate end-to-end events, audit or analytics;
- outbox rows can be drained later by a local replay tool against a local Kafka, or deleted with
  the lab stack;
- the lab guide must state this limitation explicitly, and no evidence from the lab may claim
  event delivery.

Alternative considered and rejected for v1: a second MSK cluster inside the lab. It would add
significant cost and a second Kafka control plane for one teaching stack.

### CDK rules

1. `cdk synth` and `cdk diff` before deploy.
2. Unit assertions and snapshot tests for security-critical properties.
3. No wildcard IAM permissions in the lab.
4. `cdk destroy` followed by an independent residual check.
5. Terraform must never import a CDK-owned resource, and vice versa, without a documented state
   handover ADR.

## 4. AWS topology (proposal)

```text
Route 53
  → CloudFront + WAF                     (full profile)
  → API Gateway HTTP API + JWT authorizer
  → VPC Link v2
  → Internal ALB (private subnets)
  → ECS Fargate services (private subnets, 2 AZs)
      catalog, order, inventory, payment, invoice, audit, notification, analytics
  → Service discovery/config: HashiCorp Consul (ECS/EC2 servers)
  → Data:
      DynamoDB (catalogue)
      RDS/Aurora PostgreSQL (transactional services)
      S3 (invoice objects)
  → Kafka: Confluent Cloud (managed labs) or local Kafka (local)
  → Stream processing: Apache Flink (managed AWS or self-managed) writes analytics models
  → Observability: OTel Collector, Prometheus/Grafana, Tempo/X-Ray, ELK for logs
  → Secrets: Secrets Manager / SSM Parameter Store
  → Registry: ECR
  → Identity: Amazon Cognito (selected; verify in COMP-01)
```

Terraform is the only IaC owner for these platform resources. The isolated CDK lab is a later
blueprint track and owns no resource in this topology. The detailed component roles, Terraform
module map and verification gates are in `PLATFORM_COMPONENTS.md`.

The full profile is the teaching target. The minimal profile (ALB only) is the cost-constrained
demo default until a budget is approved.

## 5. Multi-cloud capability mapping

This table is a **candidate mapping**. It does not claim that services are equivalent. Every row
requires official verification in COMP-01 before implementation.

| Capability | AWS (primary) | Azure (candidate) | GCP (candidate) | Semantic difference to document |
|---|---|---|---|---|
| Container runtime | ECS Fargate | Container Apps / AKS | Cloud Run / GKE | Scaling model, cold start, networking, pricing |
| Registry | ECR | ACR | Artifact Registry | Immutable digest and scanning support |
| Object storage | S3 | Blob Storage | Cloud Storage | Event delivery, consistency, signed URL semantics |
| Relational DB | RDS/Aurora PostgreSQL | Azure Database for PostgreSQL | Cloud SQL for PostgreSQL | Failover, connection limits, extensions, backup |
| NoSQL | DynamoDB | Cosmos DB | Firestore / Bigtable | Consistency, query model, transactions, indexes |
| Queue | SQS | Service Bus | Pub/Sub | Visibility timeout vs ack deadline, ordering, DLQ |
| Pub/sub | SNS / EventBridge | Event Grid / Event Hubs | Pub/Sub / Eventarc | Filtering, fan-out, replay, delivery guarantees |
| API edge | API Gateway / ALB / WAF | API Management / App Gateway / Front Door | API Gateway / Cloud Load Balancing | Auth, throttling, private integration, WAF |
| Identity | IAM / Identity Center / OIDC | Entra ID / managed identity | Cloud IAM / Workload Identity Federation | Token model, federation, role binding |
| Secrets | Secrets Manager / SSM | Key Vault | Secret Manager | Rotation, access policy, audit |
| Observability | CloudWatch / X-Ray + OTel | Azure Monitor / App Insights + OTel | Cloud Monitoring / Trace + OTel | Metric model, trace backend, retention |
| Streaming | Confluent on AWS | Confluent on Azure | Confluent on GCP | Network path, region, cost, Cluster Linking |
| Stream processing | Managed Flink / Flink on ECS/EKS | Flink or Confluent Flink | Flink or Confluent Flink | State backend, connectors, savepoints |
| Log search | ELK (Elastic Cloud/ECK) or OpenSearch (label clearly) | Elastic Cloud on Azure or self-managed ELK | Elastic Cloud on GCP or self-managed ELK | Licensing, API differences, cost |
| Service discovery | Consul on ECS/EC2 (verify) | Consul or Azure-native alternative | Consul or GCP-native alternative | Integration, DNS, mesh support |
| IaC | Terraform + isolated CDK lab (later track) | Terraform AzureRM (comparison-only for now) | Terraform Google (comparison-only for now) | State, provider behavior, feature parity |

### Explicit non-equivalences

- SQS visibility timeout is not the same as Pub/Sub ack deadline or Service Bus lock duration.
- DynamoDB conditional writes are not Cosmos DB ETags or Firestore transactions.
- S3 event notifications are not identical to Blob events or GCS Pub/Sub notifications.
- API Gateway, API Management and Apigee have different policy and authorizer models.
- IAM, Entra ID and Cloud IAM have different token and role-binding semantics.
- "Serverless container" products differ in cold start, concurrency and networking.
- Confluent is the shared streaming contract, but clusters, networking and credentials are
  cloud-specific.

## 6. Portability rules

1. Business contracts (OpenAPI, event schemas) are portable.
2. Application images are portable only when runtime and dependencies support it.
3. Infrastructure is provider-native and lives in separate roots and state.
4. Storage, messaging and identity use adapters with contract tests.
5. No "universal" Terraform module that hides material provider differences.
6. Cross-cloud replication is asynchronous; measure lag and document the consistency model.
7. Provider-specific limitations are documented as exceptions, not hidden.
8. One provider's managed service must not leak its API into the shared domain model.

## 7. Naming and tagging

```text
<provider>-<env>-<component>-<purpose>
```

Examples: `tf-aws-dev-network-vpc`, and for the isolated CDK track `cdk-aws-cdk-lab-catalog-table`.

Required tags/labels:

| Tag | Meaning |
|---|---|
| `env` | Environment name |
| `owner` | Human/role owner |
| `purpose` | Why the resource exists |
| `expiry` | Planned teardown date or `persistent` |
| `iac-owner` | `terraform` or `cdk` |
| `data-class` | `public`, `internal`, `confidential`, `synthetic` |
| `cost-center` | Course/lab identifier |

## 8. Deploy and teardown

### Deploy

1. Confirm account, region, environment and budget.
2. `env check` → `env plan` → human review.
3. Apply infrastructure.
4. Deploy application images by immutable digest.
5. Run smoke tests and save evidence.
6. Confirm dashboards and alarms are live.

### Teardown

1. `env down` displays the exact destroy plan and target environment.
2. Require typed environment confirmation.
3. Destroy only the disposable environment.
4. Preserve state backend, source, IaC, evidence and explicitly retained data.
5. Run `env residual-check` for snapshots, backups, logs, buckets, registries, IPs, NAT, DNS,
   certificates, KMS keys, secrets, Kafka clusters and third-party SaaS.
6. Record residuals with owner, cost impact and manual action.
7. Never claim zero cost.

## 9. Verification requirements before implementation

| Claim to verify | Why it matters | Owner |
|---|---|---|
| S3 native state locking vs DynamoDB locking | Backend design | COMP-01 |
| API Gateway VPC Link v2 support for the chosen API type and ALB | Ingress design | COMP-01 |
| ALB/NLB post-quantum TLS policy names and region support | PQC lab | COMP-01 / PQC |
| KMS ML-DSA support and quotas | PQC lab | COMP-01 / PQC |
| Private CA ML-DSA support | PQC lab | COMP-01 / PQC |
| Aurora/RDS PostgreSQL version and extension support | Data design | COMP-01 |
| DynamoDB transactional write limits and Streams behavior | Outbox design | COMP-01 |
| Confluent Cloud tier features (Schema Registry, Flink, Cluster Linking) | Streaming design | COMP-01 |
| Consul on ECS topology, DNS forwarding, ACL bootstrap and mesh support | Discovery/security design | COMP-01 |
| Managed Flink service name, Terraform resource, checkpoint and connector support | Stream processing | COMP-01 |
| ELK deployment on AWS (Elastic Cloud vs ECK) and licensing | Logging design | COMP-01 |
| OTel Collector to X-Ray/Tempo and trace-to-log correlation | Observability design | COMP-01 |
| Cognito/OIDC feature fit for scopes and client credentials | Identity design | COMP-01 |
| Azure/GCP service feature parity for each mapped capability | Portability | COMP-01 |

No item in this table may be marked verified without an official source URL, access date and a
reproduction command or console path.

## 10. Open decisions — resolved proposals

All items below now have proposed answers in `OPEN_DECISIONS_RESOLUTION.md`; they remain
`PROPOSED` until human approval.

1. AWS account setup is deferred until the local complete demo passes. Proposed defaults then:
   dedicated training account, `us-east-1` (or approved nearer region), USD 150/month budget with
   50/80/100% alerts, expiry tags.
2. First AWS demo uses the full ingress profile when approved; minimal ALB-only profile is a
   cost fallback and its fidelity loss must be stated.
3. Aurora vs RDS PostgreSQL is verified in COMP-01; start with the smaller option that supports
   the lab.
4. Confluent Cloud is not in the first minimal demo; it is a separate Basic-cluster streaming lab.
5. Azure and GCP are comparison-only in this run; implementation follows later.
6. Terraform state bucket is created by a separate bootstrap root in the approved training account.
7. CDK lab is excluded from this run; no CDK account or stack is created.
8. No custom domain initially; generated AWS DNS name; Route 53 and ACM later.
9. CI is GitHub Actions with manual environment approval.
10. No LocalStack for core tests; real local services are used.
11. Consul, Flink, Confluent and ELK run in separate time-boxed labs, not one first deployment.
12. ELK is local containers and Elastic Cloud in AWS; OpenSearch only if labelled as not ELK.
13. Consul mesh is an advanced profile; discovery/config/intentions are core.
14. Flink managed vs self-managed is verified in COMP-01; local Flink is used first.
15. Open Food Facts (ODbL; images CC BY-SA) is the selected dataset; see
    `REAL_DATA_AND_TEST_STRATEGY.md`.
