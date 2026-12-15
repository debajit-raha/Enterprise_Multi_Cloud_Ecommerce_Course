# API and Event Inventory

- Artifact: A-04
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0003, ADR-0004, ADR-0007

## 1. API conventions

| Concern | Decision (proposal) |
|---|---|
| Style | REST over HTTPS, JSON payloads |
| Contract | OpenAPI 3.1, committed before implementation |
| Versioning | URI major version `/v1`; breaking changes require `/v2` and a migration window |
| Errors | RFC 9457 Problem Details plus stable `code`, `traceId`, `correlationId`, `errors[]` |
| Pagination | Cursor-based `cursor` + `limit`; response `nextCursor`; no offset pagination in public APIs |
| Idempotency | `Idempotency-Key` header required on unsafe `POST` operations; stored with the result |
| Correlation | `X-Correlation-Id` accepted or generated; echoed in the response and propagated to events |
| Tracing | W3C `traceparent` accepted and propagated |
| Authentication | OAuth 2.0 bearer JWT; scopes in `scope` claim; audience validated |
| Content type | `application/json` for APIs; `application/octet-stream` only for direct object upload via presigned URL |
| Time | UTC RFC 3339 with milliseconds |
| Money | `{ "amountMinor": 1299, "currency": "USD" }` |
| IDs | Opaque prefixed strings (`prd_`, `ord_`, `inv_`, `pay_`, `doc_`) |
| Deprecation | `Deprecation` and `Sunset` headers; documented migration path |

### Error contract example

```json
{
  "type": "https://errors.example.internal/order/inventory-unavailable",
  "title": "Inventory unavailable",
  "status": 409,
  "code": "INVENTORY_UNAVAILABLE",
  "detail": "One or more items cannot be reserved.",
  "instance": "/v1/orders",
  "traceId": "4bf92f3577b34da6a3ce929d0e0e4736",
  "correlationId": "c0ffee00-0000-4000-8000-000000000001",
  "errors": [
    { "field": "items[0].sku", "reason": "INSUFFICIENT_STOCK" }
  ]
}
```

Raw provider error messages, stack traces, SQL and secrets never appear in a response.

## 2. REST inventory

Scope names are proposals. Internal endpoints are not exposed through the public edge.

### Catalogue — `catalog-service`

| Method | Path | Scope | Idempotency | Notes |
|---|---|---|---|---|
| GET | `/v1/products` | `catalog.read` | — | Filter by `category`, `status`; cursor pagination |
| GET | `/v1/products/{productId}` | `catalog.read` | — | 404 if absent or archived |
| GET | `/v1/products/by-sku/{sku}` | `catalog.read` | — | Exact SKU lookup |
| POST | `/v1/products` | `catalog.write` | Required | Atomic SKU uniqueness; 409 on duplicate |
| PUT | `/v1/products/{productId}` | `catalog.write` | — | Full replacement with version check |
| PATCH | `/v1/products/{productId}` | `catalog.write` | — | Partial update; optimistic concurrency via `version` |
| DELETE | `/v1/products/{productId}` | `catalog.write` | — | Soft archive; does not delete history |

### Ordering — `order-service`

| Method | Path | Scope | Idempotency | Notes |
|---|---|---|---|---|
| POST | `/v1/orders` | `orders.write` | Required | Creates order and starts checkout saga |
| GET | `/v1/orders/{orderId}` | `orders.read.own` or `orders.read.all` | — | Ownership check for `own` |
| GET | `/v1/orders` | `orders.read.own` or `orders.read.all` | — | Cursor pagination; filter by status/date |
| POST | `/v1/orders/{orderId}/cancel` | `orders.write` | Required | Allowed only in defined states |
| GET | `/v1/orders/{orderId}/history` | `orders.read.own` or `orders.read.all` | — | State transitions with timestamps |

Internal (service-to-service only, not routed at the public edge):

| Method | Path | Caller | Notes |
|---|---|---|---|
| GET | `/internal/v1/orders/{orderId}/reference` | `invoice-service` | Minimal order reference for invoice validation |
| POST | `/internal/v1/orders/{orderId}/compensate` | saga/recovery job | Controlled compensation entry point |

### Inventory — `inventory-service`

| Method | Path | Scope | Idempotency | Notes |
|---|---|---|---|---|
| GET | `/v1/inventory/{sku}` | `inventory.read` | — | Available/reserved quantities |
| POST | `/v1/inventory/reservations` | `inventory.write` | Required | Internal checkout command; creates a HELD reservation |
| POST | `/v1/inventory/reservations/{reservationId}/commit` | `inventory.write` | Required | Internal; HELD → COMMITTED after order confirmation |
| DELETE | `/v1/inventory/reservations/{reservationId}` | `inventory.write` | Required | Release; HELD → RELEASED; idempotent |
| POST | `/v1/inventory/adjustments` | `inventory.write` | Required | Admin adjustment with reason code |

### Payments — `payment-service`

| Method | Path | Scope | Idempotency | Notes |
|---|---|---|---|---|
| POST | `/v1/payments/authorize` | `payments.write` | Required | Internal; v1 performs authorize + capture (sale) and returns provider reference |
| POST | `/v1/payments/{paymentId}/capture` | `payments.write` | Required | Separate capture for the delayed-capture lab; not used by the v1 checkout path |
| POST | `/v1/payments/{paymentId}/refund` | `payments.write` | Required | Full or partial refund |
| GET | `/v1/payments/{paymentId}` | `payments.read` | — | Internal/admin |
| POST | `/v1/payments/webhooks/{provider}` | None (signature verified) | Provider event ID | Public endpoint; verifies signature and deduplicates |

### Invoicing — `invoice-service`

| Method | Path | Scope | Idempotency | Notes |
|---|---|---|---|---|
| POST | `/v1/invoices/upload-requests` | `invoices.write` | Required | Returns presigned PUT URL, object key, expiry |
| POST | `/v1/invoices/{invoiceId}/complete` | `invoices.write` | Required | Optional client confirmation; storage event is authoritative |
| GET | `/v1/invoices/{invoiceId}` | `invoices.read.own` or `invoices.read.all` | — | Metadata and status |
| GET | `/v1/invoices` | `invoices.read.own` or `invoices.read.all` | — | Filter by `orderId`, status |
| GET | `/v1/invoices/{invoiceId}/download-url` | `invoices.read.own` or `invoices.read.all` | — | Short-lived presigned GET URL |

### Audit — `audit-service`

| Method | Path | Scope | Notes |
|---|---|---|---|
| GET | `/v1/audit/records` | `audit.read` | Filter by `aggregateId`, `eventType`, `from`, `to`; cursor pagination |
| GET | `/v1/audit/records/{recordId}` | `audit.read` | Single record |

No write endpoint exists. Audit records are written only by the consumer.

### Notification — `notification-service`

| Method | Path | Scope | Notes |
|---|---|---|---|
| GET | `/v1/notifications/{notificationId}` | `notifications.read` | Delivery status for support/ops |
| GET | `/v1/notifications` | `notifications.read` | Filter by status/date |

No public "send notification" endpoint in v1. Notifications are event-driven.

### Analytics — `analytics-service`

| Method | Path | Scope | Notes |
|---|---|---|---|
| GET | `/v1/analytics/sales-summary` | `analytics.read` | Date range, currency; read model |
| GET | `/v1/analytics/order-rate` | `analytics.read` | Time-bucketed order counts |
| GET | `/v1/analytics/failures` | `analytics.read` | Payment/invoice failure counts |

### Platform endpoints

| Path | Exposure | Notes |
|---|---|---|
| `/health/live` | Internal | Process liveness |
| `/health/ready` | Internal | Dependency readiness |
| `/actuator/prometheus` | Internal only | Metrics scrape; never public |
| `/actuator/info` | Internal | Build metadata, no secrets |

## 3. Event envelope

Every domain event uses the same envelope. The payload is event-specific.

```json
{
  "eventId": "5c9b1f7e-6f2a-4a0e-9a5e-2b7c1d9e8f10",
  "eventType": "orders.order.confirmed.v1",
  "eventVersion": 1,
  "occurredAt": "2026-12-15T10:15:30.123Z",
  "producer": "order-service",
  "aggregateType": "Order",
  "aggregateId": "ord_01J8Z3K4M5",
  "correlationId": "c0ffee00-0000-4000-8000-000000000001",
  "causationId": "evt_previous_id_or_null",
  "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
  "schemaSubject": "ecom.orders.v1-orders.order.confirmed.v1-value",
  "payload": {}
}
```

Rules:

- `eventId` is globally unique and is the consumer deduplication key.
- `occurredAt` is the business time, not the publish time.
- `correlationId` is stable across the whole journey.
- `causationId` points to the event or command that caused this event.
- `traceparent` is propagated from the originating request when available.
- Payloads contain no card data, document bytes, tokens or full contact details.
- Unknown fields must be ignored by consumers (forward compatibility).

## 4. Event naming and topics

### Naming

```text
<domain>.<entity>.<past-tense-event>.v<major>
```

Examples: `catalog.product.created.v1`, `orders.order.confirmed.v1`.

- Domain is plural where it reads naturally (`orders`, `payments`, `invoices`).
- Event names describe a fact that already happened.
- Major version changes only for a breaking contract change.
- Topic name: `ecom.<domain>.v<major>`.

### Topics

| Topic | Partitions (proposal) | Retention (proposal) | Key | Owner |
|---|---:|---|---|---|
| `ecom.catalog.v1` | 3 | 7 days local / 30 days cloud | `productId` | Catalogue |
| `ecom.inventory.v1` | 3 | 7 / 30 days | `sku` | Inventory |
| `ecom.orders.v1` | 6 | 7 / 30 days | `orderId` | Ordering |
| `ecom.payments.v1` | 3 | 7 / 30 days | `orderId` | Payments |
| `ecom.invoices.v1` | 3 | 7 / 30 days | `invoiceId` | Invoicing |
| `ecom.notifications.v1` | 3 | 7 / 30 days | `notificationId` | Notification |
| `ecom.analytics.v1` | 3 | 7 / 30 days | projection key | Analytics |

Partition counts are starting proposals for a demo, not capacity claims. They must be justified
by measured throughput in the performance work package.

## 5. Event catalogue

| Event | Producer | Consumers | Key payload fields | PII | Notes |
|---|---|---|---|---|---|
| `catalog.product.created.v1` | Catalogue | Audit, Analytics | productId, sku, title, price, currency, category, status | None | No description blob in event |
| `catalog.product.updated.v1` | Catalogue | Audit, Analytics | productId, changedFields, version | None | Include before/after only for audited fields |
| `catalog.product.archived.v1` | Catalogue | Audit, Analytics | productId, reason | None | Soft archive |
| `inventory.stock.reserved.v1` | Inventory | Audit, Analytics | reservationId, orderId, sku, quantity | None | One event per reservation line or one per reservation with lines |
| `inventory.stock.released.v1` | Inventory | Audit, Analytics | reservationId, orderId, sku, quantity, reason | None | Compensation event |
| `inventory.stock.adjusted.v1` | Inventory | Audit, Analytics | sku, delta, reason, actorRef | None | Admin action |
| `orders.order.placed.v1` | Ordering | Audit, Notification, Analytics | orderId, customerRef, lines, total, currency | Pseudonymous customerRef | Emitted when the order is accepted for checkout |
| `orders.order.confirmed.v1` | Ordering | Audit, Notification, Analytics | orderId, paymentId, confirmedAt | Pseudonymous | After payment success |
| `orders.order.cancelled.v1` | Ordering | Audit, Notification, Analytics | orderId, reason, actorRef | Pseudonymous | Customer/admin cancellation |
| `orders.order.failed.v1` | Ordering | Audit, Notification, Analytics | orderId, reasonCode, failedStep | Pseudonymous | No raw provider error |
| `payments.payment.authorized.v1` | Payments | Audit, Analytics | paymentId, orderId, amount, currency, providerRef | No card data | Provider reference only |
| `payments.payment.captured.v1` | Payments | Audit, Analytics | paymentId, orderId, amount | No card data | |
| `payments.payment.failed.v1` | Payments | Audit, Notification, Analytics | paymentId, orderId, reasonCode | No card data | Normalized reason code |
| `payments.payment.refunded.v1` | Payments | Audit, Notification, Analytics | paymentId, orderId, amount, reason | No card data | |
| `invoices.invoice.upload_requested.v1` | Invoicing | Audit | invoiceId, orderId, objectKey, expiresAt | No document bytes | Object key is internal |
| `invoices.invoice.processed.v1` | Invoicing | Audit, Notification, Analytics | invoiceId, orderId, documentId, status | No document bytes | |
| `invoices.invoice.failed.v1` | Invoicing | Audit, Notification, Analytics | invoiceId, orderId, reasonCode | No document bytes | Quarantine reference only |
| `notifications.notification.sent.v1` | Notification | Audit, Analytics | notificationId, channel, templateRef, targetRef | Pseudonymous target | No raw email/phone |
| `notifications.notification.failed.v1` | Notification | Audit, Analytics | notificationId, channel, reasonCode, attempts | Pseudonymous | |
| `analytics.sales.aggregated.v1` | Analytics | Audit (optional) | windowStart, windowEnd, currency, orderCount, grossMinor | Aggregated | Derived topic; optional in v1 |

### Producer/consumer matrix

| Consumer group | Subscribes to | Purpose |
|---|---|---|
| `audit-service-all-v1` | All business topics | Append-only audit |
| `notification-service-orders-v1` | `ecom.orders.v1` | Order notifications |
| `notification-service-payments-v1` | `ecom.payments.v1` | Payment notifications |
| `notification-service-invoices-v1` | `ecom.invoices.v1` | Invoice notifications |
| `flink-analytics-orders-v1` | `ecom.orders.v1`, `ecom.payments.v1` | Sales/order projections written by Flink |
| `flink-analytics-catalog-v1` | `ecom.catalog.v1` | Product dimensions written by Flink |
| `flink-analytics-inventory-v1` | `ecom.inventory.v1` | Stock signals written by Flink |

Consumer group names are stable contracts. Changing one resets offsets and requires a migration
plan. `analytics-service` is not a Kafka consumer in the Flink profile; Flink jobs own those
consumer groups and write the read models that `analytics-service` serves.

### Flink jobs (proposal)

| Job | Input | Output | State / time semantics |
|---|---|---|---|
| `sales-daily-v1` | orders, payments | `analytics.sales_daily` | Event-time window, allowed lateness 15 min |
| `order-rate-v1` | orders | `analytics.order_rate` | 1-minute tumbling window |
| `failure-signals-v1` | payments, inventory, invoices | `analytics.failure_signals` | Keyed by reason code |
| `invoice-backlog-v1` | invoice events | `analytics.invoice_backlog` | Processing-time gauge, rebuildable |

Job names, parallelism, checkpoint interval and sink guarantees are approved per job. A job may not
write to a business database owned by another service.

## 6. Schema and compatibility policy

| Concern | Proposal |
|---|---|
| Schema format v1 | JSON Schema, because it is readable in a course and works with the chosen client stack; Avro and Protobuf are comparison labs |
| Subject naming | `<topic>-<eventType>-value` (TopicNameStrategy) |
| Default compatibility | `BACKWARD_TRANSITIVE` |
| Breaking change | New major version, new topic, dual-publish/dual-consume window, then retire old |
| Additive change | Optional field with a default; consumers must ignore unknown fields |
| Field removal | Not allowed within a major version; deprecate, then remove in the next major |
| Enum evolution | Add values only; consumers must tolerate unknown values |
| CI gate | Schema compatibility check must fail a deliberately breaking change before deployment |
| Ownership | Each schema has a named owner and a PII classification |

The exact Schema Registry client, format support and compatibility mode must be verified against
official documentation in COMP-01. Do not assume Confluent Cloud and Confluent Platform behave
identically.

## 7. Outbox, publication and consumption rules

### Publication

1. The business write and the outbox insert commit in one local transaction.
2. A publisher claims unpublished rows and publishes with idempotence enabled.
3. The event is marked published only after broker acknowledgement.
4. Failures retry with backoff and jitter; poison records go to a dead-letter table.
5. A reconciliation job reports old unpublished rows.

### Consumption

1. Consumers are idempotent by `eventId`; a deduplication table or unique constraint is required.
2. Offset commit happens only after the business effect is committed.
3. Retryable errors go to a retry topic with backoff; non-retryable errors go to a DLQ.
4. A DLQ record carries the original event, error class, attempt count and trace context.
5. Replay is an operator action with a documented runbook and a bounded time window.
6. Ordering is guaranteed only per partition key (aggregate ID). No global ordering is promised.
7. Consumers must tolerate duplicate, late and out-of-order events across different aggregates.

## 8. Open decisions

1. JSON Schema vs Avro as the v1 format (proposal: JSON Schema).
2. One event per reservation line vs one event per reservation with a line array.
3. Whether `order.placed` is emitted at creation or only after payment confirmation. The proposal
   emits it at acceptance and `order.confirmed` after payment.
4. Whether analytics emits `analytics.sales.aggregated.v1` in v1.
5. Exact topic partition counts and retention after performance testing.
6. Whether the public API is exposed under a custom domain in the demo.
7. Whether internal endpoints use a separate listener/port or path-based routing with network
   policy. The proposal uses path prefixes plus ingress rules that never route `/internal/**`.
