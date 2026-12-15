# Platform Components: Consul, Flink, Confluent, ELK and Distributed Tracing

- Artifact: A-17
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0007, ADR-0009, ADR-0015, ADR-0016, ADR-0017, ADR-0018
- Rule: every cloud capability below is a design proposal or a candidate. It is **not verified**
  until COMP-01 records an official source URL, access date and a reproduction step.

## 1. Why this document exists

The first ARCH-01 draft named Kafka and OpenTelemetry but did not give Consul, Flink, Confluent
data streaming, ELK or end-to-end span design a first-class place. That was a real gap: a learner
could not see where those products live, what owns them, what they replace, or what they cost.
This document closes that gap without pretending that adding five platforms is free or simple.

The rule is: **every platform component must have one job, one owner and one reason to exist.**
If a component only appears because it is on a course checklist, it is rejected.

## 2. Component map

| Component | One job | Runs where | Terraform owner | Replaces / does not replace |
|---|---|---|---|---|
| HashiCorp Consul | Service discovery, health, non-secret config, call authorization | Local container; AWS ECS/EC2 servers | `terraform/modules/consul` | Does **not** replace the public ALB or the OIDC provider |
| Apache Flink | Stateful stream processing and analytics projections | Local Flink cluster; AWS Managed Service for Apache Flink (candidate) | `terraform/modules/flink` | Replaces direct Kafka consumption in `analytics-service`; does **not** replace the transactional services |
| Confluent Cloud | Managed Kafka, Schema Registry, connectors, stream governance | Confluent Cloud; local Kafka for core development | `terraform/modules/confluent` | Replaces self-managed Kafka in managed labs; does **not** replace the outbox |
| ELK | Log storage, search and dashboards | Local Elasticsearch/Kibana/Logstash; Elastic Cloud or ECK on AWS | `terraform/modules/elk` | Replaces Loki/CloudWatch-only log viewing for the ELK lab; does **not** replace audit records |
| OpenTelemetry + traces | One trace across HTTP, Kafka and persistence | Services, Collector, Tempo/Jaeger or X-Ray | `terraform/modules/observability` | Complements ELK; traces are not logs |
| Terraform | One owner for platform infrastructure and state | Local plan; AWS/Azure/GCP roots | `terraform/` | Does not own the isolated CDK teaching lab |

### What is a business service and what is platform?

The eight business services remain catalogue, order, inventory, payment, invoice, audit,
notification and analytics. Consul, Flink, Confluent, ELK and the OTel Collector are **platform
components**. They do not own a business aggregate and must not become a hidden second writer to
a business database.

The one deliberate exception is analytics: **Flink writes the analytics read models**, and
`analytics-service` only reads them. This is recorded as a decision, not left implicit.

## 3. HashiCorp Consul

### Job in this platform

- Register each service instance and expose only instances whose health check passes.
- Provide DNS names such as `inventory.service.consul` for east-west calls.
- Store non-secret configuration in Consul KV with versioned changes.
- Define intentions: `order-service` may call `inventory-service`; a browser-facing service may
  not call `payment-service` directly.
- Optional advanced profile: Consul service mesh with sidecar proxies and mTLS for east-west
  traffic.

### What it does not do

- It does not replace CloudFront, WAF, API Gateway or the internal ALB for north-south ingress.
- It does not store secrets. Secrets belong in Secrets Manager/SSM locally emulated with a
  documented local secret store.
- It does not make a bad service healthy. A passing health check is evidence of liveness and
  readiness, not correctness.

### Local and AWS shape

| Concern | Local | AWS proposal |
|---|---|---|
| Servers | One Consul dev server container | Three Consul server tasks across AZs, or a verified supported topology |
| Discovery | Consul DNS / catalog | Consul DNS with ECS service registration, or verified ECS-native integration |
| Config | KV seeded by a versioned script | KV seeded by Terraform/CI with change history |
| Authorization | Intentions in dev mode | Intentions plus mTLS in the mesh profile |
| Persistence | Disposable volume | Persistent volume or snapshot policy; verify support |

The exact Consul-on-ECS integration, DNS forwarding, ACL bootstrap and mesh support must be
verified in COMP-01. If ECS integration is not viable within the budget, the fallback is AWS Cloud
Map or ECS Service Connect, and the course must say that the Consul lab is local-only. That
fallback is a **documented limitation**, not a silent substitution.

### Why not only the ALB?

The ALB is excellent at routing north-south traffic from the edge. It is not a service registry
for every east-west call, and it does not give the course a clean place to teach health-based
discovery, intentions or mTLS. Consul adds that teaching surface. The cost is another control
plane to operate.

### Pros and cons

| Pros | Cons |
|---|---|
| Health-aware discovery instead of hard-coded hostnames | Another distributed system to secure, back up and upgrade |
| One place for non-secret config and change history | KV can become an ungoverned dumping ground |
| Intentions make service-to-service policy explicit | Mesh sidecars add latency, memory and troubleshooting complexity |
| Strong local-to-cloud teaching continuity | Consul on ECS is not the same as Consul on Kubernetes; behaviour differs |
| Supports mTLS for east-west traffic in the advanced profile | Certificate rotation and ACL bootstrap are easy to misconfigure |

**Decision:** ADR-0015. **Status:** `PROPOSED`; cloud integration `VERIFY-IN-COMP-01`.

## 4. Apache Flink

### Job in this platform

Flink consumes domain events and computes stateful, time-aware projections:

- sales per minute/hour/day by currency;
- order confirmation and failure rates;
- payment decline reasons;
- stock reservation failure signals;
- invoice processing backlog;
- late and out-of-order event handling with watermarks.

Flink writes the analytics read models. `analytics-service` serves queries from those models and
does not consume Kafka directly in the Flink profile. This avoids two consumers computing the
same number differently.

### What it does not do

- It does not own orders, stock, payments or invoices.
- It does not replace the transactional outbox.
- It is not required for the first checkout slice. The first slice can use a simple consumer while
  the Flink lab is prepared, but the course must label that as a temporary implementation and not
  claim Flink is running.

### Local and AWS shape

| Concern | Local | AWS proposal |
|---|---|---|
| Runtime | Flink session cluster (JobManager + TaskManager) | Amazon Managed Service for Apache Flink (candidate) |
| Job packaging | SQL job or JAR, versioned | Same artefact, deployed by CI |
| State | Local checkpoint directory | S3 checkpoint and savepoint bucket |
| Source | Local Kafka / Confluent Cloud | Confluent Cloud or MSK (candidate) |
| Sink | Local PostgreSQL | RDS/Aurora PostgreSQL, or S3 for raw aggregates |
| Terraform | Compose for local; Terraform for cloud | `aws_kinesisanalyticsv2_application` or verified equivalent |

The exact AWS managed-service name, Terraform resource, connector support and Flink version must
be verified. Confluent Cloud may offer a managed Flink option; it is a candidate and must not be
assumed to be feature-equivalent to a self-managed Flink cluster.

### Why Flink instead of a plain consumer?

A plain consumer is enough for a counter. Flink is justified when the course needs event time,
windowing, state, checkpoint recovery and exactly-once sinks. If the lesson does not need those,
a plain consumer is simpler and should win. The architecture keeps both: the first slice may use a
consumer, and the streaming Part introduces Flink with a measured reason.

### Pros and cons

| Pros | Cons |
|---|---|
| Correct event-time windows and late-event handling | Significant operational and conceptual complexity |
| Checkpoint/recovery story that a plain consumer lacks | State backend, savepoints and upgrade compatibility need care |
| One place for reusable streaming projections | Another runtime, another cost line, another failure mode |
| Teaches a real stream-processing tool used in industry | Easy to overuse for problems that a database query solves |

**Decision:** ADR-0016. **Status:** `PROPOSED`; managed-service capabilities `VERIFY-IN-COMP-01`.

## 5. Confluent Cloud data streaming

### Job in this platform

- Managed Kafka topics with durable retention.
- Schema Registry with compatibility checks in CI.
- Service accounts and ACLs per service.
- Optional connectors: PostgreSQL CDC (Debezium), S3 sink, Elasticsearch sink.
- Optional Flink/ksqlDB for stream processing labs.
- Optional Cluster Linking for a multi-region or multi-cloud lab.

Confluent is the managed streaming track. Local Kafka remains the default for daily development so
the course does not require a cloud bill to run.

### What it does not do

- It does not replace the transactional outbox. Publishing directly from a database transaction is
  still a dual-write bug.
- It does not make schemas optional. A topic without a contract is a future outage.
- It does not give exactly-once business effects by itself. Consumers still need idempotency.

### Terraform ownership

| Resource | Terraform management |
|---|---|
| Environment and cluster | `confluent_environment`, `confluent_kafka_cluster` (verify provider names) |
| Topics | `confluent_kafka_topic` with partitions, retention and cleanup policy |
| Service accounts and ACLs | `confluent_service_account`, `confluent_kafka_acl` |
| Schema Registry | `confluent_schema_registry_cluster`, subjects and compatibility |
| Connectors | `confluent_connector` or verified equivalent |
| Network | Private link / peering and DNS, verified per region |

Credentials must come from a secret manager or CI secret store, never from a committed `.tfvars`
file. State contains resource identifiers and must be encrypted and access-controlled.

### Pros and cons

| Pros | Cons |
|---|---|
| Managed Kafka removes broker operations from the course | Another vendor, another bill, another identity and network path |
| Schema Registry and governance are first-class | Cost and feature tiers are easy to misstate; verify before teaching |
| Connectors teach CDC without writing a custom poller | Connector behaviour and exactly-once claims vary by connector |
| Cluster Linking supports a credible multi-cloud story | Cross-cloud networking and egress are complex and costly |

**Decision:** ADR-0017. **Status:** `PROPOSED`; every tier and connector feature
`VERIFY-IN-COMP-01`.

## 6. ELK for logs and search

### Job in this platform

- Elasticsearch stores structured application logs.
- Logstash or Fluent Bit ships and transforms logs.
- Kibana provides search, saved views and dashboards.
- Index lifecycle management controls retention and cost.
- Trace IDs, span IDs and correlation IDs are indexed so an operator can jump from a trace to its
  logs.

### What it does not do

- ELK is not the audit trail. Audit records are append-only business records in `audit-service`.
- ELK is not a metrics store. Prometheus remains the metrics system in this proposal.
- ELK is not a trace backend. Tempo/Jaeger or X-Ray carries traces; Kibana can link to them.
- ELK does not permit real PII or secrets in logs. Redaction happens before shipping.

### Local and AWS shape

| Concern | Local | AWS selected proposal |
|---|---|---|
| Elasticsearch | Single-node container, disposable | Elastic Cloud (managed); ECK on EKS deferred |
| Logstash/Fluent Bit | Container sidecar or compose service | Fluent Bit daemon/task or Logstash |
| Kibana | Container | Kibana in Elastic Cloud |
| Storage | Local volume, capped | Index lifecycle policy and tiered storage |
| Terraform | Compose for local | Elastic Cloud provider where supported |

**Important distinction:** Amazon OpenSearch Service is **not** ELK. It is a fork with different
licensing, APIs and features. If the course uses OpenSearch to save cost, the lesson must say so
and must not label it ELK. The same rule applies to Elastic Cloud versus self-managed ECK.

Licensing, feature availability and managed-service limits must be verified against official
sources. Do not assert a license or a free tier from memory.

### Why ELK if Tempo and Prometheus exist?

Logs answer a different question from metrics and traces. Metrics say "error rate rose"; traces say
"this request was slow at payment"; logs say "this exact validation failed for this reason". ELK is
the searchable log surface. The cost is memory, storage and another cluster to operate. The course
therefore runs ELK as an opt-in `observability` profile, not as a mandatory dependency for the
first checkout slice.

### Pros and cons

| Pros | Cons |
|---|---|
| Excellent log search and familiar Kibana workflow | Memory-hungry; local laptops struggle with a full stack |
| Index lifecycle and retention are teachable | Another cluster to secure, upgrade and back up |
| Strong story for correlating logs with trace IDs | Easy to leak PII into indices if redaction is weak |
| Widely used in industry | Elastic licensing and managed-service choices need verification |

**Decision:** ADR-0018. **Status:** `PROPOSED`; product and license details
`VERIFY-IN-COMP-01`.

## 7. Distributed tracing and spans

### The trace model

A **trace** is one journey. A **span** is one timed step inside it.

```text
traceId = 4bf92f3577b34da6a3ce929d0e0e4736
├── span: edge / HTTP request
├── span: order-service / POST /v1/orders
│   ├── span: inventory-service / reserve
│   ├── span: payment-service / authorize+capture
│   └── span: outbox publish
└── span: notification-service / consume order.confirmed
```

The ID values above are illustrative format only, not production data.

### Rules

1. W3C `traceparent` is propagated over HTTP and Kafka headers.
2. Every service creates a server span and client spans for outbound calls.
3. Database spans use the OpenTelemetry JDBC instrumentation and do not include SQL parameter
   values that contain PII.
4. Kafka producer spans link to the publish operation; consumer spans use follow-links where the
   processing is asynchronous.
5. Span names are low-cardinality: `POST /v1/orders`, not `POST /v1/orders/12345`.
6. No card data, tokens, presigned URLs, raw email or phone numbers in span attributes.
7. Sampling is explicit: head sampling for development, tail sampling for error/latency traces in
   the lab if the backend supports it.
8. A trace is not evidence of correctness. It is evidence of the path and timing.

### Backends

| Environment | Traces | Logs | Metrics |
|---|---|---|---|
| Local | Tempo or Jaeger | Elasticsearch + Kibana | Prometheus + Grafana |
| AWS proposal A | X-Ray via OTel/ADOT | CloudWatch Logs | CloudWatch metrics |
| AWS proposal B | Tempo on ECS/EKS | Elastic Cloud or ECK | Managed Prometheus or Prometheus |
| ELK-centric lab | Elastic APM (candidate) | Elasticsearch + Kibana | Prometheus or Elastic metrics |

The final choice is deliberately open. The application emits OTLP and structured logs; the backend
can change without rewriting business code. The exact AWS path is verified in COMP-01.

**Decision:** ADR-0009 and ADR-0018. **Status:** `PROPOSED`; backend choice `OPEN`.

## 8. Terraform ownership map

All platform cloud resources are Terraform-owned. The isolated CDK lab is a later required
blueprint track (Part 10 / Prompt 07); it owns no platform resource used by the main environment.

```text
terraform/
├── bootstrap/                 # state bucket, lock table, KMS key, CI role
├── modules/
│   ├── network/               # VPC, subnets, routes, endpoints, security groups
│   ├── edge/                  # Route 53, CloudFront, WAF, API Gateway, VPC Link
│   ├── runtime/               # ECS cluster, services, task definitions, ALB
│   ├── consul/                # Consul servers, discovery, KV bootstrap, intentions
│   ├── data/                  # RDS/Aurora, DynamoDB, S3, backups
│   ├── confluent/             # environment, cluster, topics, ACLs, schemas, connectors
│   ├── flink/                 # managed Flink application, checkpoints, IAM
│   ├── observability/         # OTel Collector, Prometheus/Grafana, Tempo, ELK
│   └── security/              # KMS, secrets, IAM, certificates
├── envs/
│   ├── aws-dev/               # full or minimal profile
│   ├── aws-streaming-lab/     # Confluent + Flink + ELK, time-boxed
└── policies/                  # plan checks, tags, forbidden resources
```

Rules:

1. One state per root/environment. No provider mixing in one state.
2. `terraform fmt`, `validate`, `plan`, policy scan and cost estimate before apply.
3. No console changes. Break-glass changes are imported and documented.
4. Every resource carries `env`, `owner`, `purpose`, `expiry`, `iac-owner` and `data-class`.
5. Destroy is environment-scoped and followed by a residual check.
6. Confluent and Elastic Cloud credentials are injected at runtime; no secrets in state or Git.

Local `docker compose` is developer tooling, not a cloud IaC claim. Every AWS/Azure/GCP platform
resource is Terraform-owned; no console-created platform resource is allowed.

### Deployment order (proposal, not executed)

1. Bootstrap remote state, lock, KMS and CI role.
2. Apply network and security groups.
3. Apply data stores, backup policies and object storage.
4. Apply Confluent environment, cluster, topics, ACLs and schemas.
5. Apply Consul servers, storage, DNS forwarding and intentions.
6. Apply ECR, ECS services, ALB, edge routing and IAM.
7. Apply Flink application, checkpoints and sink permissions.
8. Apply OTel Collector, Prometheus/Grafana, Tempo and ELK.
9. Load the pinned real dataset and run smoke tests.
10. Capture evidence, then destroy in reverse order and run the residual check.

No step in this sequence has been executed. It is the acceptance plan for later work packages.

## 9. Cost and operational reality

This is an order-of-magnitude warning, not a price quote. Prices and free tiers change and must be
verified at deployment time.

| Component | Main cost driver | Cheap lab choice | Honest limitation |
|---|---|---|---|
| Consul | Server tasks, storage, cross-AZ traffic | Single small dev server locally; 3 small tasks in AWS | Not highly available if one task |
| Flink | Managed service, vCPU/memory, checkpoints | Small job, short run, one parallelism | Not a production sizing proof |
| Confluent | Cluster tier, throughput, storage, connectors | Basic/small cluster, short retention | Feature limits; verify tier |
| ELK | Memory, storage, snapshots, managed service | Single-node local; small Elastic Cloud/ECK | Not a production scale proof |
| Tracing | Span volume, storage, sampling | Head sampling, short retention | Missing traces are expected |
| NAT/ALB/RDS | Fixed hourly and data charges | Minimal profile, stop/destroy after lab | Some charges continue until deleted |

The course must never present a lab cost as a production cost. The deployment plan must include a
budget alarm, an expiry tag and a teardown owner.

## 10. Verification checklist for COMP-01

| ID | Claim to verify | Evidence required |
|---|---|---|
| PC-01 | Consul server topology on ECS or EC2 | Official doc + working plan |
| PC-02 | Consul DNS forwarding from ECS tasks | Reproduction command |
| PC-03 | Consul intentions and mTLS with the chosen proxy | Working lab + capture |
| PC-04 | Consul KV bootstrap and ACL policy | Plan + audit log |
| PC-05 | Managed Flink service name, region and Terraform resource | Official doc + plan |
| PC-06 | Flink checkpoint/savepoint support and limits | Official doc + test |
| PC-07 | Kafka connector from PostgreSQL to Confluent | Working connector + lag evidence |
| PC-08 | Schema Registry compatibility and CI check | Deliberate breaking change blocked |
| PC-09 | Confluent private networking from the VPC | Connectivity test |
| PC-10 | Confluent tier features and cost | Official pricing + budget |
| PC-11 | Elastic Cloud or ECK deployment on AWS | Official doc + plan |
| PC-12 | ELK index lifecycle and retention | Policy + test index |
| PC-13 | ELK licensing for the chosen distribution | Official license page |
| PC-14 | OTel Collector to X-Ray or Tempo | Trace visible end to end |
| PC-15 | Kafka header propagation of `traceparent` | Trace with producer and consumer spans |
| PC-16 | Span redaction rules | Negative test with a token |
| PC-17 | Terraform provider versions for Consul/Confluent/Elastic | Lock file + plan |
| PC-18 | Cost estimate for the full streaming/ELK lab | Cost report + budget alarm |

No item is `VERIFIED` without a URL, access date and reproduction step in `10_RESEARCH/`.

## 11. Decisions and open questions

Proposed:

- Consul is the discovery/config/intentions layer; ALB remains north-south ingress.
- Consul mesh is an advanced lab, not a first-slice dependency.
- Flink owns analytics projections; `analytics-service` reads them.
- Confluent Cloud is the managed streaming track; local Kafka remains the default. First managed
  lab uses a Basic cluster; Standard later; Cluster Linking later.
- ELK is the log/search stack: local containers and Elastic Cloud in AWS.
- Traces: Tempo locally, CloudWatch/X-Ray in the first AWS lab.
- All platform cloud resources are Terraform-owned; isolated CDK lab is a later required blueprint track.
- First demo is local complete; AWS account setup is requested only after the local exit gate.

Resolved proposals are recorded in `OPEN_DECISIONS_RESOLUTION.md`. The remaining items still
require COMP-01 verification: exact Terraform provider resources, managed Flink service name,
Consul-on-ECS integration, Elastic Cloud provider support and current prices. None of these is
verified yet.
