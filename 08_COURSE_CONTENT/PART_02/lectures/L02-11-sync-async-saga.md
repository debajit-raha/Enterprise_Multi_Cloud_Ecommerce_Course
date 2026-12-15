# L02-11 — Synchronous vs Asynchronous Integration and Saga Choice

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Choose synchronous commands versus asynchronous events using consistency and failure requirements; compare orchestration and choreography.

## Prerequisite check

L02-10. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A cashier phones the stockroom for an immediate yes/no, then takes payment. For the newsletter, the shop pins a notice and does not wait for the printer.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: REST vs event-driven, command/query separation, saga orchestration/choreography; uses ADR-0003, ADR-0004 and diagram 04.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Synchronous call
- Asynchronous event
- Command
- Query
- Saga
- Orchestration
- Choreography
- Compensation

## Architecture explanation

Use synchronous REST where the caller needs an immediate decision: order to inventory reserve/release and order to payment authorize/capture. Use events for side effects: audit, notification, analytics, invoice events. Checkout is an order-service orchestrated saga because explicit sequencing, timeout and compensation need one coordinator.

Command/query separation: a command changes state and needs an explicit result (reserve stock, authorize payment); a query reads a projection without changing state (GET products, GET orders). API composition is used only where an immediate read requires combining a small number of service responses; it must not become a hidden shared database. Read models are eventually consistent: the analytics API is updated by Flink after events, not synchronously on the checkout request. One aggregate has one writer; cross-service reads use APIs or event-derived snapshots.

## Exact implementation steps

1. Read ADR-0003 decision rules.
2. Read ADR-0004 event rules.
3. Classify five interactions as sync or async.
4. Compare orchestration vs choreography for checkout.
5. Identify where compensation occurs.
6. Label each endpoint as command or query and explain why `analytics-service` is a read model, not a command service.
7. Explain API composition for a checkout read: order data is fetched from order-service; product snapshots or catalogue API supply display fields; no cross-service SQL join.

## Full code references

- 02_ARCHITECTURE/adr/ADR-0003-interaction-model.md (exists)
- 02_ARCHITECTURE/adr/ADR-0004-event-contracts-and-outbox.md (exists)
- 02_ARCHITECTURE/diagrams/05-event-backbone.mmd (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  adr/ADR-0003-interaction-model.md
  adr/ADR-0004-event-contracts-and-outbox.md
  diagrams/05-event-backbone.mmd
```

## Complete commands

```bash
sed -n "/## Decision/,/## Consequences/p" 02_ARCHITECTURE/adr/ADR-0003-interaction-model.md
sed -n "/## Decision/,/## Consequences/p" 02_ARCHITECTURE/adr/ADR-0004-event-contracts-and-outbox.md
```

## Spoken narration

The big integration question is not which style is modern; it is what answer the caller needs and what failure we can tolerate. Checkout needs an immediate answer, so order-service calls inventory and payment synchronously and compensates if a later step fails. Commands change state and need an explicit result; queries read projections. API composition is limited to small read-time combinations and never becomes a shared database. Read models are eventually consistent. Audit, notification and analytics must not block the shopper, so they consume events asynchronously.

## On-screen action

- Sync vs async decision table.
- Checkout saga vs event fan-out.
- Compensation branches.

## Terminal action

- Read ADR-0003 and ADR-0004 decision sections.

## Code action

No code; classify interactions in notes.

## Expected output

You can classify interactions as sync/async and command/query, explain API composition limits and why checkout orchestrates.

## Pause / checkpoint

Why not event-choreograph checkout? A customer needs a deterministic answer, and compensation needs a single coordinator with saga state.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| All async seems simpler | All async makes UX/failure answer unclear. |
| All sync seems simpler | All sync creates fragile chain and side effects. |
| Compensation missing | Map decline and timeout cases. |

## Security and cost implications

No card data in events; service identity on internal calls.

## Test evidence

No runtime test.

## Exercise

Classify: order reserves stock; audit records order; notification sends receipt.

## Answer key

Reserve stock sync command; audit/notification async events.

## Transition

Next: failure domains, idempotency, timeouts and backpressure.
