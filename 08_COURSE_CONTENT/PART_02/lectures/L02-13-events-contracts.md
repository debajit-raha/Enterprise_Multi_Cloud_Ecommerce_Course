# L02-13 — Domain Events, Contracts and Event Catalogue

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Read the event catalogue, explain envelope, naming, schema compatibility, ownership and PII classification.

## Prerequisite check

L02-12. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A noticeboard has a standard form: who posted it, when, which event, which shop, and a version. Without the standard form, readers guess and make mistakes.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: domain events, contracts, API/event catalogue; uses API_AND_EVENT_INVENTORY.md and ADR-0004.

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

## Architecture explanation

Every event uses a common envelope with eventId, eventType, aggregateId, correlationId and traceparent. Names are past tense and versioned; topics are one per domain major version. JSON Schema is v1; default compatibility is BACKWARD_TRANSITIVE; breaking changes need a new major topic. Each schema has an owner and PII classification.

## Exact implementation steps

1. Read event envelope and catalogue in API_AND_EVENT_INVENTORY.md.
2. Read producer/consumer matrix.
3. Find one event and explain its fields and owner.
4. Read compatibility policy.
5. Write a deliberately breaking change and the correct migration.

## Full code references

- 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md (exists)
- 02_ARCHITECTURE/adr/ADR-0004-event-contracts-and-outbox.md (exists)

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
```

## Spoken narration

Events are contracts, not just JSON messages. Every event has a standard envelope so consumers can correlate, trace and deduplicate it. Event names are past tense and versioned, and topics are one per domain major version. We choose JSON Schema for the course because it is readable, and we use backward-transitive compatibility by default. A breaking change requires a new major topic and a dual-publish migration rather than a silent edit. Each schema also records its owner and PII classification.

## On-screen action

- Event envelope JSON example.
- Producer/consumer matrix.
- Compatibility policy table.

## Terminal action

- Open API_AND_EVENT_INVENTORY event section.

## Code action

No code; write one envelope example.

## Expected output

You can read one event envelope and explain compatibility rules.

## Pause / checkpoint

Why does a breaking schema change need a new major topic? Old consumers may not understand removed/renamed fields; dual publish/consume migration protects them.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Event name unclear | Use past-tense eventType from catalogue. |
| Breaking change unclear | Read schema compatibility table. |
| PII missing | Check PII classification column. |

## Security and cost implications

Events use pseudonymous refs; no raw email/phone/bytes/card data.

## Test evidence

No runtime test.

## Exercise

Write a valid event envelope field list for order.confirmed.

## Answer key

eventId, eventType=orders.order.confirmed.v1, aggregateId=orderId, occurredAt, correlationId, traceparent, producer, payload with orderId/paymentId/confirmedAt, schemaVersion.

## Transition

Next: context map deliverable, exit tests, ADR and Part 03 transition.
