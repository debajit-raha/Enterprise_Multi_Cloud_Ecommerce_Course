# L02-03 — Inventory and Reservation Model

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Explain stock items, reservations, HELD/COMMITTED/RELEASED transitions and why inventory is a separate service.

## Prerequisite check

L02-02. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A hotel holds a room for a guest while payment is checked. If payment fails, the hold is released. If payment succeeds, the hold becomes a booking.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: inventory aggregate, reservation lifecycle and concurrency; uses SERVICE_BOUNDARIES.md, DATA_OWNERSHIP.md and ADR-0003.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- StockItem
- Reservation
- HELD
- COMMITTED
- RELEASED
- TTL
- Overselling

## Architecture explanation

Inventory owns stock items and reservations. A reservation is HELD during checkout, then COMMITTED on order confirmation or RELEASED on failure/expiry. Row locks and conditional updates prevent overselling. Reservation operations are idempotent by reservation ID.

## Exact implementation steps

1. Read inventory rows in SERVICE_BOUNDARIES.md and DATA_OWNERSHIP.md.
2. Read order and reservation lifecycle sections.
3. Draw HELD to COMMITTED and HELD to RELEASED.
4. Find reserve, commit and release endpoints in API_AND_EVENT_INVENTORY.md.
5. Explain one concurrency failure and how inventory prevents it.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)
- 02_ARCHITECTURE/adr/ADR-0003-interaction-model.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  DATA_OWNERSHIP.md
  adr/ADR-0003-interaction-model.md
```

## Complete commands

```bash
grep -n -i "reservation\|stock\|HELD\|COMMITTED" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
grep -n -i "reservation" 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md
```

## Spoken narration

Inventory is one of the most important boundaries because it protects a physical invariant: we must not sell the same item twice. Stock items belong to inventory-service, which owns row locks and reservation state. A reservation is held during checkout and then committed or released. The transition must be idempotent because network retries can send the same command twice. In this lecture we trace the hotel-room analogy and map it to our real reservation table.

## On-screen action

- Reservation state diagram.
- Stock item table and key.
- Two-checkout concurrency example.

## Terminal action

- Search for reservation lifecycle and endpoints.

## Code action

No code; draw the state transitions.

## Expected output

You can explain reservation states and the lock/conditional update that prevents overselling.

## Pause / checkpoint

What happens to a HELD reservation if payment fails or expires? It becomes RELEASED; commit/release are idempotent.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| State machine unclear | Read Reservation lifecycle in SERVICE_BOUNDARIES. |
| Idempotency missing | Read release endpoint note in API inventory. |

## Security and cost implications

No real customer data.

## Test evidence

No runtime test.

## Exercise

Write the inventory check for two simultaneous last-item checkouts.

## Answer key

Both requests attempt conditional decrement/lock; one succeeds, one fails with availability error.

## Transition

Next: order aggregate and checkout lifecycle.
