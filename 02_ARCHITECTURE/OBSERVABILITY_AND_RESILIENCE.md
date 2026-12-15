# Observability, Resilience and Operational Model

- Artifact: A-06
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0009

## 1. Telemetry standard

| Signal | Standard | Local backend (proposal) | Cloud backend (candidate) |
|---|---|---|---|
| Traces | OpenTelemetry SDK + OTLP | Grafana Tempo or Jaeger | AWS X-Ray via OTel, Tempo, or Elastic APM (candidate) |
| Metrics | OpenTelemetry / Micrometer, Prometheus exposition | Prometheus + Grafana | CloudWatch / managed Prometheus (verify) |
| Logs | Structured JSON to stdout | ELK: Elasticsearch + Logstash/Fluent Bit + Kibana | ELK on Elastic Cloud/ECK, or CloudWatch Logs as a labelled alternative |
| Dashboards | Grafana JSON as code | Grafana + Kibana | Grafana/Kibana or cloud dashboards |
| Alerts | Prometheus rules or cloud alarms as code | Alertmanager/Grafana | CloudWatch alarms / managed alerting |

The exact backend products and versions are **not verified** in this turn. They are candidates,
not commitments. The application must emit vendor-neutral OTLP and structured logs so the backend
can change without rewriting instrumentation.

## 2. Correlation and context propagation

Every request and event carries:

- `traceId` / `spanId` from W3C Trace Context (`traceparent`).
- `correlationId` from the request or generated at the edge.
- `causationId` for event chains.
- `eventId` for deduplication.

Propagation rules:

1. HTTP: accept `traceparent` and `X-Correlation-Id`; generate if absent; return correlation ID
   in the response.
2. Kafka: write `traceparent` and `correlationId` into event headers, not only the payload.
3. Consumers create a span linked to the producer span (follow-links or parent context as
   appropriate).
4. Async executors, schedulers and outbox publishers must propagate context explicitly. Do not
   rely on thread-local state surviving a thread switch.
5. Logs include `traceId`, `spanId`, `correlationId`, `service`, `env` and `version`.

## 2a. Span model

A trace is one end-to-end journey; a span is one timed step.

| Span | Parent | Key attributes | Must not contain |
|---|---|---|---|
| `POST /v1/orders` | edge span | route, status, orderId (pseudonymous) | token, card data, body |
| `inventory.reserve` | order span | sku count, result, duration | customer PII |
| `payment.authorize` | order span | provider, result code, amount bucket | card data, provider secret |
| `outbox.publish` | order span | topic, partition, event type | payload with PII |
| `kafka.consume order.confirmed` | producer link | topic, group, lag before/after | raw message body |

Span rules:

1. Span names are low-cardinality; IDs go in attributes, not names.
2. Client spans wrap outbound HTTP and Kafka publish calls.
3. Consumer spans use follow-links for asynchronous processing.
4. Database spans use the OTel JDBC instrumentation; SQL parameters are not recorded.
5. Sampling is explicit and recorded in the environment configuration.
6. A trace is evidence of path and timing, not of business correctness.

## 3. Logging rules

- JSON lines to stdout; the platform collects them.
- No secrets, tokens, authorization headers, presigned URLs, card data or real PII.
- Error logs include a stable error code and a correlation ID, not a stack trace returned to the
  client.
- Log levels are configurable per environment.
- Audit records are not a substitute for application logs, and application logs are not an audit
  trail.

## 4. Metrics and SLOs (proposal)

### Service-level indicators

| SLI | Definition | Target (proposal) |
|---|---|---|
| Catalogue read availability | Successful `GET /v1/products*` / total | 99.5% monthly (demo) |
| Catalogue read latency | p95 server-side latency | ≤ 300 ms |
| Checkout success rate | Confirmed orders / valid checkout attempts, excluding provider declines | ≥ 99% |
| Checkout latency | p95 `POST /v1/orders` excluding provider time | ≤ 2 s |
| Payment authorization latency | p95 provider call | Measured, not promised |
| Event processing lag | p95 consumer lag in time | ≤ 30 s |
| Audit completeness | Business events with an audit record / business events | 100% within retention |
| Invoice processing time | p95 upload-complete → processed | ≤ 60 s |
| Notification delivery time | p95 event → provider accepted | ≤ 60 s |
| DLQ depth | Messages in DLQ | 0 steady state; alert on > 0 |
| Error rate | 5xx / total requests | < 0.5% |

These are **targets**, not measured results. They must be approved and then validated by load and
failure tests. A target that has never been measured must not be presented as achieved.

### Business metrics

- Orders per minute, confirmed/cancelled/failed counts.
- Gross order value by currency.
- Payment authorization success/decline rate.
- Invoice processed/rejected counts and reasons.
- Stock reservation failures.
- Notification failures by channel.

### Platform metrics

- CPU, memory, task count, restart count, deployment status.
- ALB target health, 4xx/5xx, latency.
- Database connections, slow queries, throttling, storage.
- Kafka throughput, consumer lag, partition skew, under-replicated partitions.
- Outbox backlog and oldest unpublished age.
- Consul: server health, Raft leader, member count, failing checks, intention denials.
- Flink: job uptime, checkpoint duration/failures, restart count, backpressure, watermark lag.
- ELK: indexing rate, rejected documents, JVM heap, disk watermark, index age.

## 5. Dashboards and alerts

Dashboards as code in the repository. Minimum dashboard set:

1. **Customer journey**: request rate, error rate, latency for catalogue, checkout, invoice.
2. **Order and payment**: order rate, confirmation rate, decline/failure reasons, gross value.
3. **Event platform**: produce/consume rate, lag by group, DLQ depth, rebalance count.
4. **Invoice pipeline**: uploads, processed, rejected, quarantine count, processing time.
5. **Platform health**: CPU/memory, task restarts, database health, target health.
6. **Security/PQC** (later): TLS handshake groups, legacy handshake rate, unassessed endpoints.

Every alert must have:

- an owner;
- a symptom-based name;
- a threshold and window;
- a runbook link;
- a severity;
- a documented false-positive risk.

## 6. Resilience patterns

| Pattern | Where | Rule |
|---|---|---|
| Timeout | Every synchronous call | Explicit, shorter than the caller's deadline |
| Retry | Idempotent operations only | Exponential backoff with jitter; bounded attempts; retry budget |
| Circuit breaker | External provider and fragile dependencies | Open on repeated failures; half-open probe; fallback or fail fast |
| Bulkhead | Per-dependency concurrency limit | Prevent one dependency from exhausting all threads/connections |
| Rate limit | Edge and internal critical endpoints | Protect checkout and payment |
| Idempotency | All unsafe commands and all consumers | Key stored with result; dedupe by `eventId` |
| Outbox | Transactional services | No dual write |
| DLQ + replay | Kafka consumers | Poison messages isolated; replay is an operator action |
| Graceful shutdown | All services | Stop accepting, finish in-flight, commit offsets, then exit |
| Readiness gate | All services | Do not receive traffic before dependencies are ready |
| Backpressure | Consumers | Pause/resume, bounded queues, no unbounded in-memory buffering |
| Compensation | Checkout saga | Release reservation on payment failure |

### Failure-mode table

| Failure | Expected behaviour | Detection | Recovery |
|---|---|---|---|
| Catalogue store throttles | Bounded retry, 503, no partial write | DynamoDB throttling metric, 5xx rate | Backoff, capacity review |
| Inventory unavailable during checkout | Order fails cleanly; no payment; no stock leak | Checkout failure metric, logs | Retry; reconcile reservations |
| Payment provider timeout | Unknown outcome; query provider before retry; do not double charge | Provider latency, payment state | Reconciliation job |
| Kafka unavailable | Outbox grows; API remains available | Outbox backlog, producer errors | Restore broker; publisher drains |
| Consumer crash | No offset commit; redelivery; idempotent effect | Restart count, lag | Restart; verify dedupe |
| Poison event | Retry topic then DLQ | DLQ depth | Inspect, fix, replay |
| Database failover | Reconnect with bounded retry; brief 5xx | DB health, connection errors | Failover; verify |
| Object storage event duplicate | Idempotent invoice processing | Duplicate event count | Dedupe by object key/version |
| Invalid upload | Quarantine and failure event | Rejection metric | Notify; re-upload |
| Expired credentials | Fail closed; alert | Auth failures | Rotate; redeploy |
| Bad deployment | Readiness fails; traffic stays on old tasks | Deployment events, target health | Rollback |

## 7. Operational model

### Environments

- `local`: developer machine, disposable.
- `aws-dev`: disposable AWS demo, synthetic data.
- `azure-dev`, `gcp-dev`: later, disposable.
- No production environment is created by this course.

### Change management

1. Every change is a reviewed commit with a rollback note.
2. Infrastructure changes require a plan/diff before apply.
3. Application changes require build, tests, scan and a deployment smoke test.
4. Destructive actions require explicit human confirmation.
5. Evidence is stored in `07_TEST_EVIDENCE/`.

### Runbooks (to be written in later packages)

- Service down / high 5xx.
- Checkout failure spike.
- Payment provider outage.
- Kafka lag / consumer stuck.
- DLQ growth and replay.
- Invoice processing backlog.
- Database failover / connection exhaustion.
- Certificate/secret rotation.
- Environment teardown and residual check.

### Incident process (course-scale)

- Severity 1: demo unavailable or data loss risk.
- Severity 2: major journey degraded.
- Severity 3: minor degradation or single feature.
- Each incident gets a timeline, impact, cause, mitigation, follow-up and evidence link.
- Post-incident review is blameless and evidence-based.

## 8. Backup, recovery and game days

- Restore tests for each stateful store (see `DATA_OWNERSHIP.md`).
- Replay test for Kafka consumers.
- A planned game day: kill a task, stop a consumer, block a dependency, expire a credential,
  restore a database.
- Measure RTO/RPO; do not claim them without measurement.
- Record actual recovery time and gaps.

## 9. Cost observability

- Tag every resource with environment, owner, purpose and expiry.
- Budget and billing alarms before deployment.
- Dashboards for NAT, load balancer, database, storage, Kafka and log ingestion cost drivers.
- A post-destroy residual check (see `LOCAL_FIRST_AND_CLOUD_DEMO.md`).

## 10. Evidence required

| Evidence | When |
|---|---|
| One trace across ingress → service → Kafka → consumer | After the first vertical slice |
| Dashboard screenshot/JSON with real event traffic | After streaming integration |
| Alert firing and clearing during a controlled fault | After observability lab |
| Consumer lag rise and recovery | After streaming lab |
| Restore proof with integrity check | After data lab |
| Incident timeline and recovery time | After game day |

## 11. Open decisions — resolved proposals

1. Local observability: OTel Collector, Prometheus, Grafana, Tempo, ELK via opt-in profiles;
   `observability-lite` omits ELK.
2. AWS telemetry: OTel Collector → CloudWatch + X-Ray for the first AWS lab; Elastic Cloud for the
   ELK lab.
3. ELK: local containers; AWS Elastic Cloud; ECK deferred; OpenSearch only if labelled as not ELK.
4. SLO targets: approved as initial objectives; measured before any achieved claim.
5. Alert transport: local Grafana/Alertmanager; AWS SNS/email for the lab.
6. Grafana: containerised locally and in the observability lab; managed Grafana deferred.
7. Retention: logs 14 days, traces 7 days, metrics 30 days (proposal in A-03 §6).

These remain PROPOSED until human approval. See `OPEN_DECISIONS_RESOLUTION.md`.
