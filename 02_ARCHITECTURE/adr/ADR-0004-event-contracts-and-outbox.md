# ADR-0004: Event Contracts, Publishing Reliability and Schema Evolution

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Architecture owner + streaming owner (not assigned)
- Related work packages: ARCH-01, COMP-01, CONT-01

## Context and problem

Business events cross service boundaries. Without a stable envelope, naming convention, schema
policy and reliable publication mechanism, the platform will lose events, duplicate effects or
break consumers silently. The course must demonstrate the dual-write problem and its fix, not hide
it.

## Decision drivers

- No lost events after a committed business transaction.
- At-least-once delivery with idempotent consumers.
- Explicit ordering guarantees.
- Versioned contracts with compatibility gates.
- Ability to replay.
- Readable schemas for teaching.

## Options considered

1. **Direct publish after the database commit.** Simple, but a crash between commit and publish
   loses the event. Rejected as the primary mechanism.
2. **Publish inside the database transaction.** Impossible for an external broker; would require
   an XA transaction. Rejected.
3. **Transactional outbox + publisher.** Chosen. The business write and outbox row commit
   atomically; a publisher drains the outbox.
4. **CDC/Debezium from the database log.** Valid alternative and a later lab; heavier to operate in
   the first slice.
5. **Kafka transactions spanning the database and broker.** Not possible without a distributed
   transaction. Rejected.

## Decision

### Envelope

Every event uses the envelope defined in `API_AND_EVENT_INVENTORY.md`:
`eventId`, `eventType`, `eventVersion`, `occurredAt`, `producer`, `aggregateType`, `aggregateId`,
`correlationId`, `causationId`, `traceparent`, `schemaSubject`, `payload`.

### Naming and topics

- Event: `<domain>.<entity>.<past-tense-event>.v<major>`.
- Topic: `ecom.<domain>.v<major>`.
- Partition key: aggregate ID (productId, orderId, sku, invoiceId).
- Ordering is guaranteed only per key. No global ordering claim.

### Publication

- PostgreSQL services: `outbox` table in the same transaction as the business write.
- Publisher claims rows with `FOR UPDATE SKIP LOCKED`, publishes with an idempotent producer, marks
  `published_at` after acknowledgement.
- Retry with bounded exponential backoff and jitter; poison rows go to a dead-letter table.
- Catalogue: transactional write of the product item and an outbox item; publication via DynamoDB
  Streams or a poller. The exact mechanism is an open decision (D-059) to be verified.
- CDC/Debezium remains an advanced comparison lab, not the v1 default.

### Consumption

- Idempotent by `eventId` using a deduplication table or unique constraint.
- Commit offsets only after the business effect commits.
- Retryable errors → retry topic with backoff; non-retryable → DLQ.
- DLQ records carry the original event, error class, attempts and trace context.
- Replay is an operator action with a runbook and a bounded window.

### Schema

- v1 format: JSON Schema (readable, teachable). Avro and Protobuf are comparison labs.
- Subject: `<topic>-<eventType>-value`.
- Default compatibility: `BACKWARD_TRANSITIVE`.
- Breaking change: new major version and new topic; dual-publish/dual-consume; retire old.
- Additive change: optional field with default; consumers ignore unknown fields.
- CI gate rejects a deliberately breaking schema.

## Consequences and trade-offs

Positive:

- No lost event after commit.
- Duplicate delivery is safe.
- Contracts are explicit and testable.
- Replay supports analytics rebuild and incident recovery.

Negative:

- Outbox adds a table, a publisher and monitoring.
- Consumers must implement deduplication.
- Schema evolution requires discipline and CI.
- JSON Schema has weaker binary efficiency than Avro/Protobuf.

Mitigations:

- Provide a shared outbox/publisher library (infrastructure, not business logic).
- Provide a shared consumer dedupe helper and test fixture.
- Measure the JSON overhead in the performance lab.
- Keep Avro/Protobuf as a later comparison, not a v1 dependency.

## Security and privacy impact

- Events contain pseudonymous IDs, not card data, document bytes or full contact details.
- Topic ACLs/RBAC restrict producers and consumers per service.
- Schema review includes a PII classification.
- DLQ data has the same classification as the source event and a retention limit.

## Cost and operational impact

- Outbox storage and publisher compute are small but non-zero.
- Kafka retention and replay consume storage and compute.
- DLQ monitoring and replay require an operator runbook.
- Schema Registry adds a managed dependency and cost.

## Local development impact

- Local Kafka with Schema Registry is required for integration tests.
- Outbox publisher runs as part of each service or as a separate worker; the choice is documented.
- Tests must prove atomicity and duplicate handling.

## Cloud deployment and teardown impact

- Confluent topics, schemas, service accounts and ACLs are IaC-managed.
- Teardown must delete topics/cluster or document retention.
- Outbox tables are removed with the service database.
- DLQ topics and records must be inspected before deletion.

## Testing and evidence required

- Crash between commit and publish → event still published after restart.
- Duplicate event → one business effect.
- Consumer restart/rebalance → correct offsets, no corruption.
- Breaking schema → CI fails.
- Prior schema version still readable during rollout.
- Replay window → projections rebuilt correctly.
- Ordering test for one aggregate key.

## Official references

- Workspace: `API_AND_EVENT_INVENTORY.md`, `DATA_OWNERSHIP.md` §4.
- Blueprint Part 18 (Kafka application engineering), Part 19 (Schema Registry), Part 20 (Connect/
  CDC/Flink).
- External references for Kafka, Schema Registry and JSON Schema are to be recorded with URL and
  access date in `10_RESEARCH/` during COMP-01. No external URL is asserted here.
