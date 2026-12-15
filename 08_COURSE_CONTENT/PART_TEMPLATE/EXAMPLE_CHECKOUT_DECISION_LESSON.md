# Worked Example: Checkout, the Cashier and the Stockroom

- Lesson ID: EXAMPLE-ARCH-01
- Decision IDs: D-011, D-012, D-013, D-014
- ADR: ADR-0003
- Diagram: `02_ARCHITECTURE/diagrams/04-checkout-sequence.mmd`
- Status: **DRAFT — NOT RECORDING-READY**
- Evidence: **NOT RUN**

This is a filled example of `DESIGN_DECISION_LESSON_TEMPLATE.md`. It shows the expected shape and
tone. It is not a claim that the code or deployment exists.

## 1. Learning outcomes

By the end, the learner can:

1. Explain why checkout uses synchronous calls while notifications use events.
2. Read the checkout sequence and identify the compensation path.
3. Explain why an idempotency key is not optional.
4. Describe what happens when payment times out after the provider may have charged.
5. State one limitation of the demonstration.

## 2. Story hook

> Imagine a furniture shop. The cashier checks the stockroom before taking money. If the card
> machine declines, the stockroom puts the sofa back on hold. If the stockroom has no sofa, the
> cashier does not charge the card. The cashier writes the sale in the shop ledger before asking
> the messenger to pin a notice on the town board.

Mapping:

| Story | Architecture |
|---|---|
| Cashier | `order-service` |
| Stockroom | `inventory-service` |
| Card machine | `payment-service` / payment sandbox |
| Shop ledger | PostgreSQL order transaction + outbox |
| Messenger | outbox publisher |
| Town board | Kafka / Confluent |

## 3. The problem

If checkout publishes "order confirmed" before payment, the customer can receive a confirmation for
an order that never paid. If checkout charges before checking stock, the customer can be charged
for an item that is unavailable. If the order service and Kafka are written separately, one can
succeed while the other fails.

## 4. Options

| Option | What it buys | What it costs | Verdict |
|---|---|---|---|
| All synchronous REST | Simple request/response, immediate answer | Long fragile chain, cascading failure | Rejected as the only model |
| All asynchronous events | Loose coupling, resilience | Shopper must poll; unclear failure answer | Rejected for critical path |
| Sync critical path + async side effects | Deterministic answer; isolated notifications | Temporal coupling during checkout; saga complexity | **Chosen** |
| Event-sourced order | Full history and replay | Too advanced for the first slice | Deferred |

## 5. The decision

> Checkout is an orchestrated saga in `order-service`: reserve stock synchronously, authorize and
> capture payment synchronously, commit the reservation, mark the order confirmed, and publish
> events from a transactional outbox. Compensate explicitly on failure.

Why now: the first vertical slice needs a deterministic checkout result and a teachable failure
path.

What would make us revisit it: a business requirement for offline checkout or a payment provider
that only supports asynchronous confirmation.

## 6. Diagram walkthrough

Use `04-checkout-sequence.mmd`. Read the numbered messages:

1. Shopper sends `POST /v1/orders` with an idempotency key.
2. Order service writes `order.placed` to the outbox and publishes it.
3. Order service reserves stock.
4. Inventory returns `HELD`.
5. Order service authorizes and captures payment.
6. Payment returns a captured reference.
7. Order service commits the reservation.
8. Order service marks `CONFIRMED` and publishes `order.confirmed`.
9. Notification consumes `order.confirmed`.
10. Shopper receives `201 Created`.
11. Payment decline returns a reason.
12. Order service releases the reservation.
13. Order service publishes `order.failed`.
14. Shopper receives a conflict.
15. Inventory rejects an unavailable reservation.
16. Order service publishes `order.failed`.
17. Shopper receives a conflict.

What the diagram omits: retry timing, HTTP status mapping and provider payloads.

What not to infer: a green trace does not prove the amount is correct, and an event delivered does
not prove the consumer processed it correctly.

## 7. Demonstration plan (not run)

| Step | Action | Expected shape | Evidence |
|---|---|---|---|
| 1 | Start local `core` profile with real PostgreSQL and Kafka | Services healthy | `NOT RUN` |
| 2 | Load the pinned product dataset | Catalogue returns real products | `NOT RUN` |
| 3 | Place an order with a sandbox card | `201`, order `CONFIRMED` | `NOT RUN` |
| 4 | Repeat the same idempotency key | Same order, no duplicate charge | `NOT RUN` |
| 5 | Use a decline test card | `409`, reservation released, `order.failed` | `NOT RUN` |
| 6 | Stop inventory and place an order | Clean failure, no payment call | `NOT RUN` |
| 7 | Inspect the trace | Edge → order → inventory → payment spans | `NOT RUN` |
| 8 | Inspect audit | One record per business event | `NOT RUN` |

**No expected output above is presented as observed.** The implementation and evidence must be
created in later work packages.

## 8. What the evidence will prove

| Claim | Evidence | What it will not prove |
|---|---|---|
| The happy path completes | E2E test report + order ID | That the amount is correct for every tax rule |
| A duplicate request is safe | Same idempotency key test | That every client sends a key |
| Payment decline is compensated | Reservation state + event | That the provider never double-charged in every network partition |
| Trace crosses Kafka | Trace with producer/consumer spans | That the event payload is semantically correct |

## 9. Failure drill

Fault: make payment sleep past the caller timeout after the provider may have charged.

Expected: order service queries payment state before retrying; no second charge; reservation is
released or confirmed according to the final state.

Evidence: trace, payment provider reference, order state, reservation state, audit record.

## 10. Cost and cleanup

Local: no cloud cost. Cloud lab: RDS, ECS, ALB, NAT and payment sandbox; time-box and destroy.
Residual check: database snapshots, load balancer, NAT gateway, logs, secrets.

## 11. Security and privacy

- No real card data; sandbox test cards only.
- No real customer PII; synthetic identities.
- Idempotency keys are opaque and not logged with personal data.
- Payment provider webhook signatures are verified.
- Trace attributes exclude card data and tokens.

## 12. Student exercise

Add a "cancel before payment" path that releases the reservation and publishes `order.cancelled`.
Constraint: it must be idempotent and must not charge the card.

Acceptance: duplicate cancel produces one state transition and one event effect.

## 13. Quiz

1. Why does checkout not wait for the audit consumer?
   - A. Audit is optional
   - B. Audit is a side effect and must not block the shopper
   - C. Kafka is faster than HTTP
   - **Answer: B**

2. What protects against a duplicate `POST /v1/orders`?
   - A. A database index on the order total
   - B. The idempotency key and a unique constraint
   - C. The ALB
   - **Answer: B**

## 14. Source of truth

| Item | Path | Status |
|---|---|---|
| Decision | `02_ARCHITECTURE/DECISION_LOG.md` | PROPOSED |
| ADR | `02_ARCHITECTURE/adr/ADR-0003-interaction-model.md` | PROPOSED |
| Diagram | `02_ARCHITECTURE/diagrams/04-checkout-sequence.mmd` | RENDERED |
| Guide | `02_ARCHITECTURE/DIAGRAM_GUIDE.md` §4 | WRITTEN |
| Story | `02_ARCHITECTURE/DECISION_STORIES.md` Story 2 | WRITTEN |
| Application code | `04_APPLICATION/ecommerce-platform/` | NOT CREATED |
| Evidence | `07_TEST_EVIDENCE/EVIDENCE_INDEX.md` | NOT RUN |
