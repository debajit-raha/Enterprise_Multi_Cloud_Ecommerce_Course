# L01-07 — Reading Ownership and Checkout Saga Diagrams

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Explain one-writer ownership and trace the numbered checkout saga including compensation.

## Prerequisite check

L01-06. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

The cashier checks the stockroom before taking money. If the card is declined, the stockroom puts the sofa back on hold. The receipt is written in the ledger before the noticeboard announcement.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 diagram reading and Part 02 preview. Uses diagrams 03 and 04, DIAGRAM_GUIDE.md sections 3-4 and ADR-0003.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Saga
- Compensation
- Idempotency key
- Outbox
- Reservation HELD
- Terminal state

## Architecture explanation

Checkout is an orchestrated saga in order-service. It reserves stock synchronously, authorizes and captures payment synchronously, commits the reservation, marks the order confirmed and publishes events from the outbox. On payment decline it releases the reservation and publishes order.failed. On stock failure it does not call payment.

## Exact implementation steps

1. Open diagram 03 and follow rows 1-8 plus shared row 9.
2. Open diagram 04 and follow numbers 1-10 happy path.
3. Follow numbers 11-14 for payment decline and 15-17 for out of stock.
4. Explain why order.placed is written to outbox before stock reservation.
5. Identify the timeout rule: query downstream state before retry.

## Full code references

- 02_ARCHITECTURE/diagrams/03-service-ownership.mmd (exists)
- 02_ARCHITECTURE/diagrams/04-checkout-sequence.mmd (exists)
- 02_ARCHITECTURE/DIAGRAM_GUIDE.md sections 3-4 (exists)
- 02_ARCHITECTURE/adr/ADR-0003-interaction-model.md (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/diagrams/
  03-service-ownership.mmd/.png/.svg
  04-checkout-sequence.mmd/.png/.svg
adr/ADR-0003-interaction-model.md
```

## Complete commands

```bash
mmdc -i 02_ARCHITECTURE/diagrams/03-service-ownership.mmd -o /tmp/03-check.svg -b "#FFFFFF"
mmdc -i 02_ARCHITECTURE/diagrams/04-checkout-sequence.mmd -o /tmp/04-check.svg -b "#FFFFFF"
```

## Spoken narration

This lecture connects two ideas: who owns the data and what happens in what order during checkout. The ownership diagram shows one writer per store. The sequence diagram shows the cashier checking stock, charging the card and writing the receipt before announcing the sale. If the card is declined, the order service releases the stock through a compensation step instead of pretending a database rollback can undo a remote call. We also highlight the timeout rule: if a payment call outcome is unknown, query the provider state before retrying so we never charge twice.

## On-screen action

- Ownership diagram rows 1-9.
- Checkout sequence numbers 1-17.
- Highlight decline and out-of-stock branches.

## Terminal action

- Run the render checks.
- Open both diagrams.
- Use the guide to follow one path.

## Code action

No code. If a step is wrong, update the diagram and guide together.

## Expected output

Both diagrams render and the numbered paths match the guide.

## Pause / checkpoint

Why does checkout not wait for notification?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| HELD state not visible | Check SERVICE_BOUNDARIES.md reservation lifecycle. |

## Security and cost implications

No card data in examples.

## Test evidence

Render check only.

## Exercise

What happens if inventory fails before payment?

## Answer key

No payment call is made; order becomes failed and a failure event is published.

## Transition

Next we read the remaining five diagrams.
