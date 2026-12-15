# inventory-service — Inventory bounded context

First bounded implementation slice for Inventory:

- `GET /v1/inventory/{sku}` — stock levels (`onHand`, `reserved`, `available`)
- `POST /v1/inventory/reservations` — create HELD reservation with `Idempotency-Key`
- `POST /v1/inventory/reservations/{reservationId}/commit` — HELD → COMMITTED
- `DELETE /v1/inventory/reservations/{reservationId}?reason=...` — HELD → RELEASED, idempotent
- `POST /v1/inventory/adjustments` — admin stock adjustment with `Idempotency-Key`
- PostgreSQL persistence via Flyway, transactional outbox rows for reserved/released/adjusted events
- RFC 9457 Problem Details with correlation ID, `/health/live`, DB-backed `/health/ready`

Out of scope for this slice: OAuth2/JWT security, automatic reservation expiry scheduler, outbox
Kafka relay, synchronous order-service callers, list/pagination, Docker image digest pinning and
cloud deployment.

## Local PostgreSQL for manual run

