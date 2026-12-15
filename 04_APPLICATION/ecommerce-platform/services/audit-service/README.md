# audit-service — Audit bounded context

First bounded implementation slice for Audit:

- Append-only PostgreSQL `audit_records` partitioned by month (`occurred_at`) plus
  `audit_event_dedup` for global eventId idempotency.
- Database trigger blocks UPDATE and DELETE on `audit_records` (append-only enforcement).
- Internal idempotent ingestion boundary `AuditIngestionService.ingest(String envelopeJson)` for
  future Kafka consumers (shared event envelope); **no HTTP write endpoint** exists.
- Read API:
  - `GET /v1/audit/records?aggregateId=&eventType=&from=&to=&limit=&cursor=` — cursor pagination,
    ordered by `occurredAt DESC, id DESC`
  - `GET /v1/audit/records/{recordId}` — single audit record
- RFC 9457 Problem Details, correlation ID filter, `/health/live`, DB-backed `/health/ready`,
  `/actuator/info`.

Out of scope for this slice: OAuth2/JWT security (`audit.read` scope), Kafka listener wiring and
retry/DLQ handling (ingestion boundary is provided for the streaming slice), automatic monthly
partition maintenance job, object-storage archive (D-058 deferred), cloud deployment and Docker
image digest pinning.

## Local PostgreSQL

