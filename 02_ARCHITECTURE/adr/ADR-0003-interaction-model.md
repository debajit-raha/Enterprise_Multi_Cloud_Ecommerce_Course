# ADR-0003: Synchronous and Asynchronous Interaction Model

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Architecture owner (not assigned)
- Related work packages: ARCH-01, COMP-01

## Context and problem

Checkout needs an immediate answer for stock and payment, while audit, notification and analytics
must not block the customer. Choosing synchronous calls everywhere creates a fragile chain;
choosing events everywhere makes checkout slow and hard to reason about. The platform needs an
explicit rule for each interaction.

## Decision drivers

- Customer-facing latency and clarity of failure.
- No distributed transactions.
- Failure isolation for non-critical consumers.
- Idempotency and compensation.
- Teaching both REST and event-driven integration honestly.

## Options considered

1. **All synchronous REST.** Simple request/response, but long chains, cascading failures and
   coupled availability. Rejected for side effects.
2. **All asynchronous events.** Resilient and decoupled, but checkout becomes a polling/UX problem
   and the customer cannot get a deterministic answer. Rejected for the critical path.
3. **Synchronous commands for the critical path, asynchronous events for side effects.** Chosen.
4. **Event-sourcing the order aggregate.** Powerful but too advanced for the first slice and adds
   significant complexity. Deferred.

## Decision

1. Synchronous REST is used only where the caller needs an immediate decision:
   - order → inventory reservation/release;
   - order → payment authorize/capture/refund;
   - invoice → order reference validation.
2. All other integrations are asynchronous domain events:
   - audit, notification and analytics consume events;
   - catalogue changes publish events;
   - invoice processing results publish events.
3. Checkout is an orchestrated saga owned by `order-service`:

```text
POST /v1/orders (idempotency key)
  → create Order PENDING_PAYMENT + outbox order.placed
  → reserve inventory HELD (sync, idempotent)
  → authorize + capture payment (sale, sync, idempotent)
  → commit reservation HELD → COMMITTED
  → Order CONFIRMED + outbox
  → publish order.confirmed
  compensation on failure:
    payment failure → release inventory → Order FAILED → publish order.failed
    inventory failure → Order FAILED (no payment call) → publish order.failed
```

The v1 checkout path uses authorize + capture as one sale for a smaller failure surface. The
separate capture endpoint exists for the delayed-capture lab; it is not used by the v1 path.

4. Each synchronous call has an explicit timeout, retry budget and idempotency key.
5. If a call outcome is unknown (timeout), the caller queries the downstream state before retrying.
6. No service uses a distributed transaction. Compensation is explicit and idempotent.
7. API style is REST/JSON with OpenAPI 3.1, RFC 9457 errors, cursor pagination and required
   idempotency keys on unsafe commands.

## Consequences and trade-offs

Positive:

- The customer gets a deterministic checkout result.
- Side effects cannot block or roll back an order.
- Failure paths are explicit and testable.
- The course demonstrates both integration styles with a clear rule.

Negative:

- The order service is a coordinator and a potential bottleneck.
- Synchronous calls still create temporal coupling during checkout.
- Saga compensation is complex and must handle partial/unknown outcomes.
- Eventual consistency for audit/notification/analytics must be explained.

Mitigations:

- Keep the critical path short (two downstream calls).
- Use circuit breakers and bulkheads around inventory and payment.
- Persist saga state so a recovery job can resume.
- Test timeouts, duplicate requests and compensation explicitly.

## Security and privacy impact

- Synchronous internal calls use service identities and least privilege.
- Events carry pseudonymous references, not payment data or document bytes.
- Idempotency keys must not leak user data; use opaque values.
- Webhook endpoints verify provider signatures.

## Cost and operational impact

- Fewer synchronous hops reduce latency and cost.
- Event consumers add Kafka/storage cost but isolate failures.
- Saga recovery needs monitoring and an operator runbook.
- DLQ/replay adds operational work but prevents silent loss.

## Local development impact

- Local Kafka and local PostgreSQL are required for the full flow.
- A local payment sandbox stub may be used only for unit tests; integration tests use a real
  sandbox or a documented provider emulator.
- Compose health checks must reflect readiness, not just process start.

## Cloud deployment and teardown impact

- Inventory and payment services must be reachable privately from the order service.
- Kafka/Confluent connectivity and credentials are required for events.
- Teardown must remove saga state, outbox rows, topics and consumer groups.

## Testing and evidence required

- Happy-path checkout E2E.
- Payment decline → inventory release → order failed.
- Inventory failure → no payment call.
- Timeout with unknown payment outcome → query then decide, no double charge.
- Duplicate `POST /v1/orders` with the same idempotency key → one order.
- Consumer restart → no duplicate business effect.
- Contract tests for every synchronous API.

## Official references

- Workspace: `SYSTEM_CONTEXT_AND_JOURNEYS.md` J3-J5, `API_AND_EVENT_INVENTORY.md`.
- Blueprint Part 02 (interaction models), Part 14 (services), Part 18 (Kafka producers/consumers).
- External references for REST, RFC 9457 and OAuth are to be recorded in `10_RESEARCH/` during
  COMP-01. No external URL is asserted here.
