# System Context, Actors and Customer Journeys

- Artifact: A-01
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0001, ADR-0003

## 1. Purpose and scope

This document defines *what the platform must do* before any service, database or cloud resource
is selected. It is the scope anchor for every later work package.

### In scope for the first complete vertical slice

- Product catalogue: create, read, update, archive, list, lookup by SKU.
- Inventory: stock quantity, reservation, release, adjustment.
- Ordering: checkout orchestration and order lifecycle.
- Payments: authorization, capture, refund through a provider sandbox.
- Invoices: request, upload, validate, process, download.
- Audit: durable, queryable record of business events.
- Notifications: delivery attempts for order and invoice outcomes.
- Analytics: sales and operational read models derived from events.
- Platform: identity, ingress, observability, IaC, lifecycle, security.

### Explicitly out of scope for v1

- Real customer personal data. All demos use synthetic identities.
- Real card data or card-not-present storage. Payment provider handles card entry.
- Shipping, tax calculation, promotions, recommendations, search ranking.
- Multi-currency settlement and accounting ledgers.
- A custom identity provider. Identity is delegated to an OIDC provider.
- A separate cart service. Cart state is client-side in v1.
- A separate pricing service. Price is a product attribute in v1.
- Mobile applications. The first client is a web SPA plus API consumers.
- Production scale, production data, production on-call.

Out-of-scope items are not rejected forever. They are deferred until a later ADR justifies the
cost and the teaching objective.

## 2. Actors

| Actor | Type | Goal | Trust level |
|---|---|---|---|
| Shopper | Human, external | Browse catalogue, place an order, download own invoice | Untrusted internet |
| Catalogue administrator | Human, internal | Create/update/archive products and stock | Authenticated staff |
| Finance / accounts-receivable clerk | Human, internal | Request, upload, verify and re-issue invoices | Authenticated staff |
| Auditor / compliance reviewer | Human, internal | Query immutable audit records for an order | Authenticated, read-only |
| Operations / SRE | Human, internal | Deploy, observe, diagnose, recover, tear down | Privileged, audited |
| Security engineer | Human, internal | Review IAM, secrets, scans and PQC evidence | Privileged, audited |
| Course instructor / student | Human, operator | Run labs, reproduce evidence, inspect consoles | Training account only |
| OIDC identity provider | External system | Authenticate users, issue signed tokens | Trusted for identity |
| Payment provider sandbox | External system | Authorize, capture, refund; send webhooks | Trusted only after signature verification |
| Email / SMS provider | External system | Deliver notifications | Trusted transport, untrusted content |
| Kafka / Confluent | External system | Durable event log | Trusted only with authenticated, authorized clients |
| Cloud provider | External system | Compute, storage, network, telemetry | Shared responsibility |

## 3. Business capabilities

| ID | Capability | Description | Owner context |
|---|---|---|---|
| C1 | Catalogue management | Maintain product identity, SKU, title, description, price, currency, status, category | Catalogue |
| C2 | Catalogue discovery | List, filter, paginate and fetch product details | Catalogue |
| C3 | Inventory control | Track available/reserved stock per SKU; reserve, release, adjust | Inventory |
| C4 | Checkout orchestration | Convert a validated cart into an order and drive the checkout steps | Ordering |
| C5 | Order lifecycle | Persist and expose order state, history and cancellation | Ordering |
| C6 | Payment processing | Authorize, capture, refund via provider; reconcile provider callbacks | Payments |
| C7 | Invoice handling | Request upload, accept/reject document, track status, issue download link | Invoicing |
| C8 | Notification | Notify customers/staff of order and invoice outcomes with retries | Notification |
| C9 | Audit | Retain an append-only, queryable record of business events | Audit |
| C10 | Analytics | Derive sales, order-rate, failure and lag projections | Analytics |
| C11 | Identity and access | Authenticate actors and issue scoped tokens | External IdP + services |
| C12 | Platform operations | Provision, observe, secure, back up, recover and destroy environments | Platform |

Capabilities C1-C10 map to services in `SERVICE_BOUNDARIES.md`. C11 is delegated. C12 is
infrastructure and operations, not a business service.

## 4. End-to-end journeys

Each journey states the happy path, the durable events, and the failure path. Events are defined
in `API_AND_EVENT_INVENTORY.md`.

### J1 — Browse the catalogue

1. Shopper opens the web client.
2. Client calls `GET /v1/products` with optional category filter and cursor.
3. Catalogue service reads only active products from its own store.
4. Client calls `GET /v1/products/{id}` for detail.
5. No event is produced.

Failure path: store unavailable → `503` with Problem Details; client shows retry; no partial data.

### J2 — Administrator creates a product

1. Administrator authenticates and receives a token with `catalog.write`.
2. Client sends `POST /v1/products` with an `Idempotency-Key`.
3. Catalogue service validates the payload, enforces SKU uniqueness atomically, writes the
   product and an outbox record in one transaction.
4. Publisher emits `catalog.product.created.v1`.
5. Audit and analytics consume the event. Notification is not triggered by catalogue changes in v1.
6. Duplicate SKU → `409`; duplicate idempotency key → original result, not a second product.

Failure path: write succeeds but publish fails → outbox retries; no lost event.

### J3 — Shopper checks out (happy path)

1. Shopper sends `POST /v1/orders` with a cart snapshot and `Idempotency-Key`.
2. Order service validates the request, creates an order in `PENDING_PAYMENT`, records the intent
   and commits an outbox record. `orders.order.placed.v1` is published at this acceptance point.
3. Order service calls inventory synchronously: reserve stock for each SKU with the order ID as
   idempotency key.
4. Inventory returns reservation IDs and emits `inventory.stock.reserved.v1`.
5. Order service calls payment synchronously: authorize and capture the total (sale) with the order ID
   as idempotency key. The provider sandbox returns an authorization/capture reference.
6. Payment emits `payments.payment.authorized.v1` and `payments.payment.captured.v1`.
7. Order service commits the inventory reservation (`HELD` → `COMMITTED`), marks the order
   `CONFIRMED` and commits an outbox record.
8. Publisher emits `orders.order.confirmed.v1`.
9. Notification consumes the event and sends a confirmation.
10. Audit consumes all order, inventory and payment events.
11. Analytics updates the order-rate and sales projection.

Timing budget (proposal): checkout API p95 ≤ 2 s excluding provider latency; each downstream
call has a timeout and a retry budget.

### J4 — Payment is declined (compensation)

1. Steps 1-3 of J3 succeed; stock is reserved.
2. Payment authorization/capture (sale) returns a decline.
3. Order service marks the order `FAILED` and requests inventory release with the same order ID.
4. Inventory releases the reservation and emits `inventory.stock.released.v1`.
5. Payment emits `payments.payment.failed.v1`; order emits `orders.order.failed.v1`.
6. Notification informs the shopper; audit records the full chain.
7. The API returns a stable error code, not a raw provider message.

Invariant: a failed order must not leave stock reserved. Release is retried until confirmed.

### J5 — Inventory is unavailable

1. Order creation succeeds, but reservation returns `409` or a timeout.
2. Order service marks the order `FAILED`; payment is never called.
3. Order emits `orders.order.failed.v1` with a reason code.
4. No stock is left reserved. If the reservation outcome is unknown, the service queries the
   reservation by idempotency key before deciding.

### J6 — Invoice upload and processing (happy path)

1. Finance sends `POST /v1/invoices/upload-requests` with order ID, filename, content type, size.
2. Invoice service verifies the order reference through the order API, creates an invoice record
   in `PENDING_UPLOAD`, and returns a short-lived presigned PUT URL and an object key.
3. Client uploads the file directly to object storage. The service never proxies the bytes.
4. Object storage emits a notification to a queue.
5. Invoice service consumes the notification, verifies size, content type, magic bytes and
   checksum, optionally invokes a malware-scanning hook, and moves the object to `accepted/` or
   `quarantine/`.
6. Invoice record becomes `PROCESSED` or `REJECTED`; an outbox record is committed.
7. `invoices.invoice.processed.v1` or `invoices.invoice.failed.v1` is published.
8. Notification informs finance/customer; audit records the outcome.
9. A download request returns a short-lived presigned GET URL after an authorization check.

Failure paths: expired URL → `410`; oversized/wrong type → rejected; duplicate storage event →
idempotent by object key and invoice ID; scan failure → quarantine, never `accepted/`.

### J7 — Invalid invoice document

1. Upload succeeds, but validation fails (wrong magic bytes, size, or malware signal).
2. Object is moved to `quarantine/`; invoice becomes `REJECTED`.
3. `invoices.invoice.failed.v1` carries a reason code, not the file content.
4. Audit records who requested, who uploaded and why it failed.
5. The quarantined object follows a short retention policy and is then deleted.

### J8 — Auditor reviews an order

1. Auditor authenticates with `audit.read`.
2. `GET /v1/audit/records?aggregateId=ord_...` returns ordered records with event IDs,
   timestamps, actor references and correlation IDs.
3. Audit records are append-only; no update or delete API exists.
4. PII is minimized: pseudonymous customer ID, no email, no document bytes.

### J9 — Operations observes a live event flow

1. Operator produces a synthetic order through the API.
2. Operator sees the event in the Kafka/Confluent message browser.
3. Operator sees producer → topic → consumer lineage.
4. Operator sees consumer lag, order rate and DLQ depth on a dashboard.
5. Operator slows a consumer deliberately and observes lag rise, then recover.

### J10 — Idempotent retry

1. Client times out after `POST /v1/orders` but the order was created.
2. Client retries with the same `Idempotency-Key`.
3. Order service returns the original order and does not reserve stock or authorize payment twice.
4. If the original request is still in progress, the API returns `409` with a retry hint or
   waits within a bounded window.

## 5. Context diagram

See `diagrams/01-system-context.mmd` (rendered SVG/PNG; reading guide in `DIAGRAM_GUIDE.md` §1).
The diagram and every decision it shows remain proposals until human approval.

## 6. Assumptions and constraints

- Single synthetic tenant for v1. A `tenantId` field is reserved in data models but not exposed
  as a user-facing feature.
- All money is stored as integer minor units plus ISO-4217 currency code. No floating point.
- All timestamps are UTC, RFC 3339, with millisecond precision.
- All identifiers are opaque strings with a type prefix (`ord_`, `prd_`, `inv_`, `pay_`).
- The payment provider is a sandbox. No real charges are made.
- The course demo never contains real customer data.
- The platform must run locally without any cloud account for the core journeys.
- Cloud deployment is opt-in, disposable and explicitly approved.

## 7. Open questions for human decision

1. Which payment provider sandbox is approved? (Stripe, Adyen, PayU, other)
2. Is a single synthetic tenant acceptable for the whole course, or is tenant isolation a
   required teaching objective?
3. Are shipping and tax explicitly excluded for the entire course, or added in a later Part?
4. Is a web SPA required, or is an API-only client acceptable for the first slice?
5. Which customer identity attributes may be stored synthetically (email, name, address)?
