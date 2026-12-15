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

## Exact implementation steps

1. Read ADR-0003 decision rules.
2. Read ADR-0004 event rules.
3. Classify five interactions as sync or async.
4. Compare orchestration vs choreography for checkout.
5. Identify where compensation occurs.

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

The big integration question is not which style is modern; it is what answer the caller needs and what failure we can tolerate. Checkout needs an immediate answer, so order-service calls inventory and payment synchronously and compensates if a later step fails. Audit, notification and analytics must not block the shopper, so they consume events asynchronously. This is why the course teaches both REST and events together. Each style is used for a reason, not as a fashion choice.

## On-screen action

- Sync vs async decision table.
- Checkout saga vs event fan-out.
- Compensation branches.

## Terminal action

- Read ADR-0003 and ADR-0004 decision sections.

## Code action

No code; classify interactions in notes.

## Expected output

You can classify interactions and explain why checkout orchestrates.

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
