# Local-First Development and Disposable Cloud Demo

- Artifact: A-09
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0007, ADR-0013

## 1. Principle

The complete business journey must run on a developer machine without a cloud account:

```text
browse → create product → checkout → reserve stock → authorize payment (sandbox)
      → confirm order → publish events → audit → notify → analytics
      → upload invoice → validate → process → download
```

Cloud is an opt-in deployment of the same artefacts, not the only way to run them. A lesson that
claims to demonstrate a real database, broker or file workflow must run that real component
locally, not a fake.

**Delivery sequence:** Phase A is a complete local application stack with detailed testing and
evidence. The AWS account, region and budget are requested from the human only after the local
exit gate passes. Phase C runs separate time-boxed AWS labs (edge/catalogue, checkout, streaming,
observability, Consul, full). No AWS account is needed for Phase A.

## 2. Local topology (proposal)

```text
Host
├── reverse proxy (Traefik)
├── Keycloak (OIDC IdP, synthetic realm)
├── PostgreSQL instances (one per service, or one instance with separate databases)
├── Kafka (KRaft mode, single broker) + Schema Registry
├── HashiCorp Consul (discovery, health, KV, intentions)
├── object storage (S3-compatible local service)
├── Flink (JobManager + TaskManager)
├── OTel Collector
├── Prometheus + Grafana
├── Tempo or Jaeger (traces)
├── ELK: Elasticsearch + Logstash/Fluent Bit + Kibana (logs)
├── MailHog or equivalent (email capture, synthetic)
└── eight Spring Boot service containers
```

Notes:

- One PostgreSQL instance with eight separate databases is acceptable locally if ownership is
  still enforced by separate credentials. A separate instance per service is closer to production
  but heavier. The final choice is a REPO-01 decision.
- Kafka in KRaft mode avoids ZooKeeper. The exact image and version are pinned in COMP-01.
- The local object-storage product must support presigned URLs and event notifications closely
  enough to test the invoice workflow. If it cannot, the lab must state the limitation and test
  that part against a real cloud bucket in a disposable environment.
- Local email is captured, never sent to real addresses.
- Local TLS is optional but recommended for testing secure cookies and redirect URIs.

## 3. Compose profiles

| Profile | Starts | Use |
|---|---|---|
| `core` | PostgreSQL, Kafka, Schema Registry, Consul, Keycloak, reverse proxy | Minimal development |
| `observability` | OTel Collector, Prometheus, Grafana, Tempo/Jaeger, ELK | Tracing/metrics/log labs |
| `observability-lite` | OTel Collector, Prometheus, Grafana, Tempo/Jaeger | Low-memory tracing lab, explicitly not full ELK |
| `streaming` | Flink JobManager/TaskManager + core | Stream-processing labs |
| `data` | Object storage, email capture | Invoice and notification labs |
| `full` | All of the above | Complete local demo |
| `confluent-cloud` | No local Kafka; services point to an approved Confluent Cloud cluster | Managed streaming lab only |

Profiles are opt-in. `core` must not require a cloud account. `confluent-cloud` requires explicit
approval and a budget check.

## 4. Lifecycle commands

The final implementation lives in `06_OPERATIONS/` and `04_APPLICATION/ecommerce-platform/scripts/`.
The interface is a design contract until implemented and tested.

| Command | Behaviour |
|---|---|
| `env check` | Verify tools, versions, ports, credentials, account/region; read-only |
| `env plan` | Show what will be created/changed/destroyed and estimated cost where possible |
| `env up` | Start the selected profile; wait for readiness; run smoke tests |
| `env status` | Show containers, health, endpoints, versions |
| `env logs` | Tail logs for a service or the platform |
| `env test` | Run unit, integration, contract and smoke tests for the selected scope |
| `env down` | Stop and remove the selected local environment; preserve source and evidence |
| `env reset` | Destroy local volumes and rebuild from seed data (explicit confirmation) |
| `env residual-check` | List leftover containers, volumes, networks, ports, cloud resources |

Local and cloud commands share names but not implementations. A cloud command must display the
account, region, environment and state key before doing anything destructive.

## 5. Determinism

1. Pin container images by digest in the lock file, not `latest`.
2. Pin tool versions in a machine-readable manifest.
3. Seed synthetic data with a deterministic script.
4. Use fixed test clocks or injectable clocks where time matters.
5. Use ephemeral volumes for tests; do not depend on developer state.
6. Use unique project names per test run to avoid collisions.
7. Clean up test containers and networks even on failure.
8. Record the exact image digests and tool versions in evidence.

## 6. Test layers locally

| Layer | Runs | Real components |
|---|---|---|
| Unit | JVM only | No |
| Slice | Spring test slices | No or in-memory |
| Integration | Testcontainers | PostgreSQL, Kafka, object storage, Keycloak where needed |
| Contract | OpenAPI/schema validation | No |
| End-to-end | Full compose or test harness | Yes, local components |
| Performance | k6/Gatling against local or disposable cloud | Yes |
| Security | Scans and auth tests | Mixed |

Mocks are allowed only at unit boundaries or for an explicitly scoped external provider
(payment, email). A test that claims to prove persistence, messaging or file handling must use the
real local component.

## 7. Disposable cloud demo

### Scope

One AWS account, one region, one environment name (proposal: `aws-dev-<shortid>`), synthetic data,
no production traffic. The demo exists to prove the infrastructure and deployment path, not to run
a business.

### Preconditions (all required before deploy)

1. Human approval of account, region, environment, services and budget ceiling.
2. Billing alarm and budget configured.
3. SSO/role access verified; no root use.
4. Quotas checked for ECS, RDS/Aurora, DynamoDB, S3, API Gateway, ALB, NAT, Confluent.
5. Terraform plan reviewed.
6. Teardown plan and residual checklist reviewed.
7. Cost estimate recorded.

### Topology

Use the full or minimal ingress profile from `SECURITY_AND_INGRESS.md`. Prefer the minimal
profile for the first cost-constrained demo. Document the fidelity reduction.

### Data

- Synthetic seed only.
- No real customer data.
- Persistence profile `ephemeral-demo`: all application data disposable.
- If `retain-demo-data` is chosen, the retained resources are named, owned and costed.

### Time box

The environment has an expiry tag and a planned destroy time. The operator is responsible for
destroying it even if the lab is abandoned.

## 8. Cost and safety controls

| Control | Requirement |
|---|---|
| Budget | Set before deploy; alarm at an agreed threshold |
| Tags | `env`, `owner`, `purpose`, `expiry`, `iac-owner` |
| NAT | Explicitly costed; avoid if the architecture allows |
| Load balancer | Explicitly costed; destroy after lab |
| Database | Smallest viable instance; snapshot policy explicit |
| Confluent | Time-boxed cluster; delete topics/cluster after lab |
| Logs/metrics | Retention capped; avoid ingestion surprises |
| ECR | Image lifecycle policy |
| S3 | Lifecycle rules; no public access |
| Public exposure | No public database, bucket, admin endpoint or `0.0.0.0/0` management port |

## 9. Teardown and residual check

`down` must:

1. display account, region, environment, state key and tags;
2. refuse production/shared/unknown environments;
3. show the destroy plan and retention behaviour;
4. require typed confirmation;
5. destroy only the disposable environment;
6. preserve state backend, source, IaC, evidence and explicitly retained data;
7. capture output;
8. run a residual check.

Residual check must include:

- ECS services/tasks and load balancers;
- NAT gateways and elastic IPs;
- RDS/Aurora instances, snapshots and automated backups;
- DynamoDB tables, backups and PITR;
- S3 buckets, versions, lifecycle remnants;
- ECR repositories and images;
- CloudWatch log groups, metrics, dashboards, alarms;
- KMS keys and aliases (scheduled deletion has a waiting period);
- Secrets Manager secrets (recovery window);
- Route 53 zones/records, ACM certificates;
- API Gateway APIs, stages, custom domains;
- VPC endpoints, security groups, network interfaces;
- Confluent clusters, topics, connectors, Flink compute, API keys, service accounts;
- CI artefacts and caches that incur storage cost;
- Any third-party SaaS trial.

The report must state that billing data can lag and that a successful destroy is not proof of zero
cost.

## 10. Recreate

`up` must work from a clean checkout with documented prerequisites, valid credentials and the
protected state backend. If the state backend is missing in a new account, bootstrap it separately
and document its small ongoing cost and recovery procedure.

## 11. Open decisions — resolved proposals

All items have proposed answers in `OPEN_DECISIONS_RESOLUTION.md`; they remain PROPOSED until
approval.

1. Local reverse proxy: Traefik (pinned image; verify versions in COMP-01).
2. Local object storage: MinIO with presigned URLs and bucket notifications; verify notification
   target support in COMP-01.
3. PostgreSQL: one container with eight databases and eight roles; no cross-database grants.
4. Local TLS: enabled where tools support it; otherwise documented limitation.
5. Confluent Cloud: not in the first local/minimal demo; separate Basic-cluster lab later.
6. AWS account/region/budget: deferred until local exit; proposed dedicated account, `us-east-1`,
   USD 150/month cap with alerts.
7. First AWS demo: full ingress profile when approved; minimal ALB-only as cost fallback.
8. Local full profile includes ELK and Flink behind opt-in profiles; `observability-lite` omits
   ELK for low-memory machines.
