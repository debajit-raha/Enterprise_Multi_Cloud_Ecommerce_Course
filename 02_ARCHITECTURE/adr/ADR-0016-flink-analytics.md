# ADR-0016: Flink Owns Analytics Stream Processing

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Data/streaming owner + analytics owner (not assigned)
- Related work packages: ARCH-01, COMP-01, STREAM-01, ANALYTICS-01

## Story analogy

A supermarket manager does not count every receipt by hand at the end of the day. A conveyor belt
carries receipts past a machine that counts, groups and spots unusual patterns. The machine writes
the daily board; the manager reads the board. Flink is the machine. `analytics-service` is the
board. Neither one is allowed to change the till.

## Context and problem

The first draft had `analytics-service` consume Kafka directly and write projections. That is fine
for a counter, but it does not teach event time, windows, state, checkpoint recovery or exactly-once
sinks. The course requires Flink. Two consumers computing the same sales number would also create
two competing truths.

## Decision drivers

- One writer for analytics read models.
- Event-time windows and late-event handling.
- Recoverable state after failure.
- Replay without duplicating business effects.
- Clear separation between stream processing and query serving.
- A credible local and AWS teaching path.

## Options considered

1. **`analytics-service` consumes Kafka and writes its own projections.** Simple, but no Flink,
   no event-time semantics, and state recovery is hand-built. Rejected as the target design.
2. **Flink writes projections; `analytics-service` reads them.** Chosen.
3. **Flink writes directly to the public API database and serves queries.** Couples the streaming
   job to the API and makes schema changes risky. Rejected.
4. **ClickHouse or a dedicated OLAP store.** Useful at scale, but adds another engine before the
   course proves it needs one. Deferred.
5. **Managed Flink only.** Convenient, but hides packaging and state concepts. Local Flink plus a
   managed AWS lab is a better teaching path.

## Decision

1. Flink jobs consume domain events from Kafka/Confluent.
2. Flink owns writes to the analytics read models (`sales_daily`, `order_rate`, failure signals).
3. `analytics-service` is a read-only query API over those models. It does not consume Kafka in the
   Flink profile.
4. The first vertical slice may use a simple consumer while the Flink lab is prepared. That
   implementation must be labelled temporary and must not be presented as Flink evidence.
5. Flink jobs are versioned artefacts with explicit parallelism, checkpoint interval, state backend
   and savepoint policy.
6. Job upgrades use savepoints; a failed upgrade is rolled back to the previous savepoint.
7. Late events are handled by allowed lateness and watermarks; the policy is documented per job.
8. Exactly-once is claimed only where the source, Flink state and sink support it, and the claim is
   backed by a failure test.

## Why this decision

- It gives the course a real reason to use Flink instead of adding it as decoration.
- One writer avoids two analytics truths.
- The query API stays simple and fast.
- State and replay become teachable, measurable behaviours.

## What we give up

- Significant operational complexity.
- A second runtime and cost line.
- More difficult local development.
- Flink SQL/JAR packaging and upgrade discipline.

## Consequences and trade-offs

Positive:

- Event-time correctness and recoverable state.
- One owner for projections.
- Replay is a designed operation, not an accident.
- The analytics API remains independent of streaming internals.

Negative:

- Checkpoint/savepoint compatibility can break upgrades.
- Watermarks and late data confuse beginners.
- Managed Flink limits may constrain the lab.
- The first slice needs a temporary consumer or an early Flink dependency.

Mitigations:

- Start with one small job and one clear metric.
- Provide a savepoint/restore runbook.
- Show a deliberately late event and its handling.
- Keep the query API contract stable across job versions.

## Security and privacy impact

- Flink reads pseudonymous event fields only.
- No card data or document bytes in stream state.
- Checkpoints and savepoints are encrypted and access-controlled.
- Job code is reviewed and scanned like application code.

## Cost and operational impact

- Managed Flink charges for compute, memory and checkpoints.
- State storage grows with key cardinality and retention.
- Savepoints consume storage.
- The lab must be time-boxed and destroyed.

## Local development impact

- `flink` compose profile runs JobManager and TaskManager.
- Jobs are submitted from a versioned script.
- Local checkpoints use a disposable volume.
- The local cluster is not a production sizing proof.

## Cloud deployment and teardown impact

- Terraform owns the managed application, IAM, S3 checkpoint bucket and log configuration.
- The job artefact is deployed by digest/version.
- Teardown deletes the application, checkpoints, savepoints and S3 prefixes; residual check
  includes orphaned state and log groups.

## Testing and evidence required

- Windowed sales count matches a known batch recomputation.
- Late event is counted or dropped according to the documented policy.
- Job restart from checkpoint does not double count.
- Savepoint upgrade and rollback.
- Sink failure does not lose the committed result.
- Trace/log correlation from Kafka to Flink to sink.
- Cost and runtime measurement.

## Official references

- Workspace: `PLATFORM_COMPONENTS.md` §4, `API_AND_EVENT_INVENTORY.md`.
- Blueprint Part 18-19 (streaming/analytics), Part 27 (performance).
- The exact AWS managed Flink service name, Terraform resource, connector support and Flink
  version are **not verified here**. Record official URLs and access dates in COMP-01.
