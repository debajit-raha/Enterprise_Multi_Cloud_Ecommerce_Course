# L02-13 — Domain Events, Contracts, Event Catalogue, Threat Model, PII Classification, Retention and Tenant Boundaries

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Read the event catalogue and explain envelope/naming/schema compatibility; explain the threat model, PII classification, retention, auditability and tenant boundaries.

## Prerequisite check

L02-12. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A noticeboard has a standard form: who posted it, when, which event, which shop, and a version. Without the standard form, readers guess and make mistakes.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: domain events, contracts, API/event catalogue, threat model, PII classification, data retention, auditability and tenant boundaries; uses API_AND_EVENT_INVENTORY.md, ADR-0004, SECURITY_AND_INGRESS.md and DATA_OWNERSHIP.md.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Event envelope
- eventType
- eventId
- aggregateId
- correlationId
- traceparent
- BACKWARD_TRANSITIVE
- Schema Registry
- Threat model
- PII
- Data retention
- Auditability
- Tenant boundary

## Architecture explanation

Every event uses a common envelope with eventId, eventType, aggregateId, correlationId and traceparent. Names are past tense and versioned; topics are one per domain major version. JSON Schema is v1; default compatibility is BACKWARD_TRANSITIVE; breaking changes need a new major topic. Each schema has an owner and PII classification.

### Threat model (Part 02 scope)

| Asset / trust boundary | Main threat | Design control | Verification later |
|---|---|---|---|
| Shopper/API request | Spoofed identity, stolen token, IDOR | OIDC token validation at edge and service; object-level ownership check | AuthZ negative tests (wrong user/scope) |
| Order/inventory/payment commands | Replay, duplicate request, double charge | Idempotency-Key, unique constraints, query-before-retry | Duplicate request and timeout tests |
| Payment card data | Card theft from our systems | Hosted provider page; no card data in services, events or logs | Log/span redaction and PCI boundary check |
| Invoice document bytes | Malware, public bucket, presigned URL leak | Private object storage, short-lived URL, validation, quarantine | Upload validation, URL expiry, quarantine access test |
| Events/outbox | Lost or duplicated business fact, PII leak | Transactional outbox, at-least-once consumers, schema contracts | Duplicate event and replay tests |
| Audit trail | Tampering/deletion | Append-only service, no update path, separate from logs | Tamper/escape-attempt test |
| Internal service calls | Unauthorized service access | Workload identity, least privilege, Consul intentions/network policy | Intention denial/network test |
| Data at rest/backups | Unauthorized access or over-retention | Encryption, access control, backup/restore and retention policy | Restore and retention evidence |

### Data classification, retention and auditability

- **Public/internal:** product catalogue (public data where licensed); still validate input and business rules.
- **Confidential (synthetic in course):** orders, order lines, payment references, invoice metadata/documents, notification attempts. No real customer PII or card data is allowed in the course.
- **Internal:** audit records and analytics projections; audit is append-only and not the same as application logs.
- **Retention (course demo proposal; requires privacy review):** products until archived + 30 days; orders/payments/analytics 90 days; invoices and audit 1 year; quarantine 30 days; notifications 30 days; logs 14 days; traces 7 days; Kafka 7 days local / 30 days cloud demo.
- **Auditability:** every state-changing command records an audit-relevant event with actor reference, reason code and timestamp; audit records are never edited, correction is a new record.

### Tenant boundaries

The v1 course uses a **single synthetic tenant**. `tenantId` is reserved in data models but is not a user-facing feature. No query may cross tenant boundaries in future multi-tenant work; tenant isolation becomes a later lab. Owner checks and object-level authorization are mandatory even in a single-tenant demo because they are the basis for future tenant isolation.

## Exact implementation steps

1. Read event envelope and catalogue in API_AND_EVENT_INVENTORY.md.
2. Read producer/consumer matrix.
3. Find one event and explain its fields and owner.
4. Read compatibility policy.
5. Write a deliberately breaking change and the correct migration.
6. Read `SECURITY_AND_INGRESS.md` trust boundaries and threat table; identify one control for each asset row.
7. Read `DATA_OWNERSHIP.md` section 6 and list retention for logs, traces, orders, invoices and audit.
8. Explain why logs are not the audit trail and why `tenantId` is reserved but single-tenant in v1.
9. Run inspection commands for PII/classification and tenant references.

## Full code references

- 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md (exists)
- 02_ARCHITECTURE/adr/ADR-0004-event-contracts-and-outbox.md (exists)
- 02_ARCHITECTURE/SECURITY_AND_INGRESS.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  API_AND_EVENT_INVENTORY.md
  adr/ADR-0004-event-contracts-and-outbox.md
```

## Complete commands

```bash
grep -n "orders.order\|eventType\|BACKWARD" 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md | head -25
sed -n "140,190p" 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md
grep -n -i "threat\|PII\|retention\|tenant\|card" 02_ARCHITECTURE/SECURITY_AND_INGRESS.md 02_ARCHITECTURE/DATA_OWNERSHIP.md | head -30
```

## Spoken narration

Events are contracts, not just JSON messages. Every event has a standard envelope so consumers can correlate, trace and deduplicate it. Event names are past tense and versioned, and topics are one per domain major version. We choose JSON Schema for the course because it is readable, and we use backward-transitive compatibility by default. A breaking change requires a new major topic and a dual-publish migration rather than a silent edit. Each schema also records its owner and PII classification.

## On-screen action

- Event envelope JSON example.
- Producer/consumer matrix.
- Compatibility policy table.
- Threat model table and PII/retention table.
- Audit vs logs and single-tenant reservation note.

## Terminal action

- Open API_AND_EVENT_INVENTORY event section.

## Code action

No code; write one envelope example.

## Expected output

You can read one event envelope, explain compatibility rules and explain one threat/control, one PII/retention rule and the tenant boundary.

## Pause / checkpoint

Why does a breaking schema change need a new major topic, and why is an application log not an audit trail? Old consumers may not understand removed fields, so dual publish/consume is needed; logs are rotated/redacted for debugging while audit records are controlled append-only business evidence.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Event name unclear | Use past-tense eventType from catalogue. |
| Breaking change unclear | Read schema compatibility table. |
| PII missing | Check PII classification column. |
| Threat/model unclear | Read SECURITY_AND_INGRESS trust boundaries and threat table. |
| Retention/tenant unclear | Read DATA_OWNERSHIP section 6 and tenant note; tenantId is reserved, single synthetic tenant in v1. |

## Security and cost implications

Events use pseudonymous refs; no raw email/phone/bytes/card data. Never store card data; use synthetic identities and provider test cards only. Logs and traces are redacted before export; audit records are append-only.

## Test evidence

No runtime test.

## Exercise

Write a valid event envelope field list for order.confirmed and list three threat controls plus one retention rule.

## Answer key

Envelope: eventId, eventType=orders.order.confirmed.v1, aggregateId=orderId, occurredAt, correlationId, traceparent, producer, payload with orderId/paymentId/confirmedAt, schemaVersion. Threat controls: OIDC+object-level authZ for IDOR, hosted payment page for card data, presigned URL expiry/quarantine for invoices. Retention example: logs 14 days, traces 7 days, audit 1 year in demo.

## Transition

Next: context map deliverable, responsibility matrix, event catalogue, API interaction diagram, boundary ADR and Part 02 exit tests.
