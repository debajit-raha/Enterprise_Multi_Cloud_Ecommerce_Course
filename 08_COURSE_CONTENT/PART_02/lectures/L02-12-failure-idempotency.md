# L02-12 — Failure Domains, Idempotency, Timeouts and Backpressure

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Define timeout budgets, bounded retries, idempotency, circuit breakers, bulkheads and backpressure for checkout and consumers.

## Prerequisite check

L02-11. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A traffic policeman sets a waiting time at each crossing, retries only when it is safe, and closes one road when it is flooded so the whole town does not gridlock.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: failure domains, idempotency, retry boundaries, timeout budgets and back-pressure; uses OBSERVABILITY_AND_RESILIENCE.md and ADR-0003.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Timeout budget
- Retry budget
- Idempotency key
- Circuit breaker
- Bulkhead
- Backpressure
- DLQ

## Architecture explanation

Every synchronous call has a timeout shorter than the caller deadline and retries only for idempotent operations with jitter and bounded attempts. Circuit breakers fail fast when a dependency is unhealthy; bulkheads limit concurrency. Consumers dedupe by eventId, pause/resume when overloaded and never use unbounded in-memory queues. Unknown payment outcomes are queried before retry.

## Exact implementation steps

1. Read resilience patterns table in OBSERVABILITY_AND_RESILIENCE.md.
2. Read failure-mode table.
3. List timeout/retry rules for order to payment.
4. Explain idempotency for duplicate order POST and duplicate event.
5. Describe backpressure behaviour for a slow consumer.

## Full code references

- 02_ARCHITECTURE/OBSERVABILITY_AND_RESILIENCE.md (exists)
- 02_ARCHITECTURE/adr/ADR-0003-interaction-model.md (exists)
- 02_ARCHITECTURE/adr/ADR-0004-event-contracts-and-outbox.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  OBSERVABILITY_AND_RESILIENCE.md
  adr/ADR-0003-interaction-model.md
  adr/ADR-0004-event-contracts-and-outbox.md
```

## Complete commands

```bash
grep -n -i "timeout\|retry\|circuit\|bulkhead\|backpressure\|idempot" 02_ARCHITECTURE/OBSERVABILITY_AND_RESILIENCE.md | head -30
```

## Spoken narration

Distributed systems fail partly and confusingly. A timeout does not tell us whether payment charged the card; it only tells us we did not receive the response. In this lecture we set explicit timeout and retry budgets, use idempotency keys to make repeated commands safe, and use circuit breakers and bulkheads to protect the system from a sick dependency. Consumers must handle duplicates because event delivery is at least once. Slow consumers apply backpressure or lag, not unbounded memory growth. Every rule has a failure test later.

## On-screen action

- Resilience pattern table.
- Unknown payment outcome flow.
- Consumer backpressure and DLQ.

## Terminal action

- Search resilience and failure-mode tables.

## Code action

No code; write timeout/retry/idempotency rules.

## Expected output

You can state timeout, retry, idempotency and backpressure rules for one flow.

## Pause / checkpoint

Why is retrying a non-idempotent payment call dangerous? A retry can double charge when the first response was lost; query provider state first.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Retry everywhere | Only idempotent operations with bounded jitter retries. |
| DLQ missing | Check consumer retry/DLQ rules. |
| Unknown outcome ignored | Use query-before-retry. |

## Security and cost implications

Do not log tokens or card data in failure messages.

## Test evidence

No runtime test.

## Exercise

Design the timeout rule for order calling payment.

## Answer key

Explicit timeout shorter than request deadline; on timeout query payment state before retry; idempotency key prevents double charge.

## Transition

Next: domain events, contracts and event catalogue.
