# ADR-0018: ELK for Logs and OpenTelemetry for Traces

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Observability owner (not assigned)
- Related work packages: ARCH-01, COMP-01, OBS-01, OBS-02

## Story analogy

A hotel has three different records. The electricity meter shows how much power is being used
(metrics). The security camera recording shows the path a guest took (traces). The front-desk diary
records exactly what was said at reception (logs). You would not use the meter to explain an
argument, and you would not use the diary to measure power. ELK is the diary. OpenTelemetry traces
are the camera. Prometheus is the meter.

## Context and problem

The first draft used Loki and mentioned traces, but did not show ELK, span design or how the three
signals connect. The course requires ELK and distributed tracing. The design must avoid turning
logs into an audit trail, leaking PII, or claiming that one dashboard proves correctness.

## Decision drivers

- Searchable structured logs.
- One trace across HTTP, Kafka and persistence.
- Metrics for aggregates and alerts.
- Trace-to-log correlation.
- Replaceable backend; no vendor SDK in domain code.
- Local development without a cloud bill.
- Honest cost and retention.

## Options considered

1. **Loki only.** Lightweight, but does not satisfy the ELK requirement and has different query
   semantics. Rejected as the primary log stack.
2. **ELK only, no traces.** Good log search, but cannot show a request path across services.
   Rejected.
3. **ELK for logs, OpenTelemetry + Tempo/Jaeger/X-Ray for traces, Prometheus/CloudWatch for
   metrics.** Chosen.
4. **Elastic APM for traces too.** Valid ELK-centric option, but it couples tracing to one vendor.
   Kept as a candidate, not the default.
5. **CloudWatch only.** Cheap and AWS-native, but not ELK and weak for local teaching. Kept as an
   AWS alternative.

## Decision

1. Applications emit structured JSON logs to stdout and OpenTelemetry traces/metrics via OTLP.
2. Logs are shipped by Fluent Bit or Logstash to Elasticsearch and viewed in Kibana.
3. Traces go to Tempo locally; CloudWatch/X-Ray in the first AWS lab. Elastic APM is a documented
   alternative.
4. Metrics go to Prometheus locally; CloudWatch or managed Prometheus in AWS.
5. The AWS ELK lab uses **Elastic Cloud (managed)**; ECK on EKS is a deferred alternative. Amazon
   OpenSearch is not ELK and may be used only as a clearly labelled cost alternative.
6. W3C `traceparent` is propagated over HTTP and Kafka headers.
7. Span names are low-cardinality; no PII, tokens, card data or presigned URLs in attributes.
8. Kibana index patterns include `traceId`, `spanId`, `correlationId`, `service`, `env` and
   `version`.
9. Retention is explicit per signal; logs and traces are not kept forever.
10. ELK is an opt-in observability profile because of its memory cost.
11. Audit records remain in `audit-service`; ELK is not the audit trail.

## Why this decision

- Each signal answers a different question.
- ELK gives the course the required log-search experience.
- OpenTelemetry keeps instrumentation vendor-neutral.
- One trace ID ties the story together without locking the backend.

## What we give up

- ELK's memory and storage cost.
- Another cluster to secure and upgrade.
- Sampling means some traces are intentionally absent.
- Trace-to-log correlation needs disciplined field names.

## Consequences and trade-offs

Positive:

- Searchable logs with trace IDs.
- End-to-end request paths across Kafka.
- Backend can change without rewriting business code.
- Clear separation from audit.

Negative:

- Local laptops may struggle with ELK.
- Elastic licensing and managed options need verification.
- Tail sampling and retention add configuration.
- Log volume can become the largest observability cost.

Mitigations:

- Opt-in profile and capped retention.
- Redaction tests before shipping.
- Head sampling for development, tail sampling only where supported.
- Cost alarms on ingestion and storage.

## Security and privacy impact

- Redaction before export.
- Role-based access to Kibana and Grafana.
- No real PII in lab logs.
- Trace attributes are reviewed like code.
- Elasticsearch indices are encrypted and access-controlled.

## Cost and operational impact

- ELK memory/storage is the dominant local cost.
- Elastic Cloud or ECK adds cloud cost and operations.
- Trace storage grows with span volume.
- Retention and index lifecycle are mandatory.

## Local development impact

- `observability` profile starts OTel Collector, Prometheus, Grafana, Tempo/Jaeger,
  Elasticsearch, Logstash and Kibana.
- A lighter `observability-lite` profile may use Tempo + Prometheus + Grafana without ELK, clearly
  labelled as not the full ELK lab.
- Services export OTLP to the collector.

## Cloud deployment and teardown impact

- Terraform owns the OTel Collector, Prometheus/Grafana, Tempo and ELK resources.
- Elastic Cloud resources use the Elastic provider; ECK uses Helm via Terraform.
- Destroy removes indices, snapshots, log groups and dashboards; residual check includes retained
  snapshots and SaaS instances.

## Testing and evidence required

- One trace spans ingress → service → Kafka → consumer.
- Logs for that trace are findable by `traceId`.
- No token/PII appears in logs or spans (negative test).
- Alert fires and clears during a controlled fault.
- Index lifecycle deletes an old index.
- Kibana/Grafana access is role-restricted.
- Cost and retention are measured.

## Official references

- Workspace: `PLATFORM_COMPONENTS.md` §6-7, `OBSERVABILITY_AND_RESILIENCE.md`.
- Blueprint Part 25 (observability), Part 26 (testing), source register [S23].
- Elastic licensing, Elastic Cloud/ECK support, X-Ray OTel behaviour and Tempo versions are **not
  verified here**. Record official URLs and access dates in COMP-01.
