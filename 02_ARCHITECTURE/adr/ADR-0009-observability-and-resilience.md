# ADR-0009: Observability and Resilience Baseline

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Test/reliability owner + architecture owner (not assigned)
- Related work packages: ARCH-01, COMP-01, OBS-01

## Context and problem

A distributed checkout can fail in ways a single process cannot: a timeout, a duplicate event, a
consumer lag, a partial compensation. Without correlated telemetry and explicit resilience rules,
the course would teach services that work only on the happy path. The observability backend must
also be replaceable, because local and cloud options differ.

## Decision drivers

- Trace one request across HTTP, Kafka and persistence.
- Correlate logs with traces without leaking PII.
- Detect failures with actionable alerts.
- Avoid vendor lock-in in application code.
- Keep local development free and cloud cost controlled.
- Make failure behavior testable.

## Options considered

1. **Vendor SDK in application code.** Fast to start, but locks the code to one backend. Rejected.
2. **OpenTelemetry instrumentation with OTLP export.** Chosen. Vendor-neutral, supports multiple
   backends.
3. **Logs only.** Cheap, but cannot show causal chains across services. Rejected as the only signal.
4. **Metrics only.** Good for aggregates, weak for per-request diagnosis. Rejected as the only
   signal.
5. **Managed observability only.** Expensive and unavailable offline. Rejected as the only path.

## Decision

### Telemetry

- OpenTelemetry SDK and auto-instrumentation for HTTP, JDBC, Kafka and scheduled tasks.
- OTLP export; backend configured per environment.
- Local candidate stack: OTel Collector, Prometheus, Grafana, Tempo or Jaeger, ELK
  (Elasticsearch + Logstash/Fluent Bit + Kibana). See `PLATFORM_COMPONENTS.md` §6-7.
- Cloud candidate: OTel Collector + X-Ray or Tempo; ELK on Elastic Cloud/ECK or a labelled
  CloudWatch/OpenSearch alternative.
- Exact products and versions are verified in COMP-01.

### Correlation

- W3C `traceparent` across HTTP and Kafka headers.
- `correlationId` and `causationId` in logs and event envelopes.
- Async executors and outbox publishers propagate context explicitly.
- Logs include service, environment, version, trace ID, span ID and correlation ID.

### Metrics and SLOs

- RED metrics per endpoint, plus business counters (orders, payments, invoices, DLQ).
- SLO targets in `OBSERVABILITY_AND_RESILIENCE.md` are proposals until approved and measured.
- Dashboards and alerts are code, versioned with the repository.

### Resilience

- Timeouts on every synchronous call.
- Retries only for idempotent operations, with exponential backoff and jitter, bounded attempts and
  a retry budget.
- Circuit breakers and bulkheads around inventory, payment and other fragile dependencies.
- Idempotency keys on commands; `eventId` deduplication on consumers.
- Transactional outbox; DLQ plus replay; graceful shutdown; readiness gating; bounded queues.
- No unbounded in-memory buffering.

### Operations

- Every alert has an owner, runbook, severity and false-positive note.
- Incident severities and a blameless post-incident review.
- Backup/restore and replay drills.
- Cost dashboards and residual checks.

## Consequences and trade-offs

Positive:

- One trace can follow a request through Kafka and persistence.
- Application code is not tied to a backend.
- Failure behavior is explicit and testable.
- Local development is free.

Negative:

- OpenTelemetry adds dependencies and configuration.
- Context propagation through async code is easy to get wrong.
- Two backends (local and cloud) need mapping and testing.
- Telemetry volume can cost money.

Mitigations:

- Provide shared instrumentation helpers and tests.
- Sampling and retention policies.
- Cost alarms for log/metric ingestion.
- A documented mapping table for local vs cloud signal names.

## Security and privacy impact

- No tokens, presigned URLs, card data or real PII in logs or span attributes.
- Redaction is tested.
- Telemetry access is role-restricted.
- Trace data retention is bounded.

## Cost and operational impact

- Local stack consumes CPU/memory.
- Cloud log/metric/trace ingestion can be a major cost driver; retention is capped.
- Alarms and dashboards are cheap but must be maintained.
- DLQ/replay and incident drills consume operator time.

## Local development impact

- Observability is an opt-in compose profile.
- Services export OTLP to the collector.
- Dashboards are provisioned as code.
- Tests can assert span/log correlation.

## Cloud deployment and teardown impact

- Collector/backend resources are Terraform-owned.
- Log groups, dashboards, alarms and retention are explicit.
- Teardown removes log groups and dashboards; residual check includes retained logs and traces.
- No claim of zero observability cost after destroy.

## Testing and evidence required

- One trace spans ingress → service → Kafka → consumer.
- Logs correlate by trace/correlation ID.
- No PII/token in logs (scan).
- Alert fires and clears during a controlled fault.
- Consumer lag rises and recovers.
- DLQ replay works.
- Restore test with integrity check.
- SLO targets are measured, not assumed.

## Official references

- Workspace: `OBSERVABILITY_AND_RESILIENCE.md`.
- Blueprint Part 25 (observability), Part 26 (testing), Part 27 (performance/chaos), source
  register [S23] for the X-Ray SDK maintenance claim.
- The X-Ray SDK maintenance timeline and OTel migration path are **blueprint claims, not verified
  here**. Official URLs and access dates must be recorded in `10_RESEARCH/` during COMP-01.
