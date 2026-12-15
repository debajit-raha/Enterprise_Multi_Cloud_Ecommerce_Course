# L02-04 — Order Aggregate and Checkout Lifecycle

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Explain order aggregate, order lines, saga state, PENDING_PAYMENT to terminal states and the orchestration role of order-service.

## Prerequisite check

L02-03. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A cashier keeps a paper order while the stockroom and card machine do their work. The paper order has a state: waiting, confirmed, failed or cancelled.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: order aggregate, checkout saga and lifecycle; uses SERVICE_BOUNDARIES.md, ADR-0003 and diagram 04.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Order
- OrderLine
- CheckoutSaga
- PENDING_PAYMENT
- CONFIRMED
- FAILED
- CANCELLED
- Outbox

## Architecture explanation

Order-service owns the order aggregate, lines, total and saga state. It creates PENDING_PAYMENT, reserves inventory, authorizes and captures payment, then commits reservation and moves to CONFIRMED. Failures publish order.failed; confirmed orders may be cancelled with refund and release. An outbox row is written with the business change.

## Exact implementation steps

1. Read order lifecycle in SERVICE_BOUNDARIES.md.
2. Read ADR-0003 checkout decision.
3. Follow diagram 04 numbers 1-17.
4. Find order endpoints and events in API_AND_EVENT_INVENTORY.md.
5. List which state transitions are terminal.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/adr/ADR-0003-interaction-model.md (exists)
- 02_ARCHITECTURE/diagrams/04-checkout-sequence.mmd (exists)
- 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  adr/ADR-0003-interaction-model.md
  diagrams/04-checkout-sequence.mmd
```

## Complete commands

```bash
grep -n -i "Order lifecycle\|PENDING_PAYMENT\|CONFIRMED\|CANCELLED" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
grep -n "orders.order" 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md
```

## Spoken narration

The order aggregate is the centre of checkout. It holds the customer intent, the order lines and the current state of the business process. Order-service is also the saga orchestrator: it calls inventory and payment in the right order and compensates when a later step fails. The order must never be marked confirmed before payment captures. We also write an outbox row in the same database transaction so the event is not lost if publishing fails.

## On-screen action

- Order state machine.
- Checkout saga sequence with 17 steps.
- Outbox note.

## Terminal action

- Search order lifecycle and order events.

## Code action

No code; list transitions and compensations.

## Expected output

You can state all order states, terminal states and the saga steps.

## Pause / checkpoint

Why does order-service own the saga while inventory and payment own their own states? The order is the business process owner; each participant protects its own invariant.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Saga steps confusing | Read diagram 04 from top with DIAGRAM_GUIDE section 4. |
| Terminal state unclear | Read SERVICE_BOUNDARIES order lifecycle. |

## Security and cost implications

No card data; use sandbox payment only.

## Test evidence

No runtime test.

## Exercise

Name the order event published after payment succeeds.

## Answer key

orders.order.confirmed.v1.

## Transition

Next: payment boundary and anti-corruption layer.
