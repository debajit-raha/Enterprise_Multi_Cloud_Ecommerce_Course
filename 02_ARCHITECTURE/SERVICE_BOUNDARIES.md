# Service Boundaries and Bounded Contexts

- Artifact: A-02
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0001, ADR-0003

## 1. Decomposition principles

A service exists only if at least one of these is true:

1. It owns a distinct business aggregate and its invariants.
2. It has a materially different scaling or availability profile.
3. It is a security or compliance boundary that must be isolated.
4. It has a distinct data lifecycle or retention obligation.
5. It is required to teach a distributed-systems behaviour that cannot be shown honestly inside
   a single process.

A service is **not** created because a noun appears in the domain, because a class is large, or
because microservices are fashionable. The cost of a service is a network hop, a contract, a
deployment, a database, an on-call surface and a failure mode.

## 2. Context map

| Bounded context | Type | Upstream/downstream relationships |
|---|---|---|
| Catalogue | Core | Upstream to Ordering via product snapshots/events; Ordering passes an order snapshot to Invoicing |
| Ordering | Core | Orchestrates Inventory and Payments; publishes order lifecycle |
| Inventory | Supporting | Downstream of Ordering commands; publishes stock events |
| Payments | Supporting / anti-corruption layer | Downstream of Ordering; wraps external provider |
| Invoicing | Supporting | Depends on Ordering reference data; owns documents |
| Notification | Generic | Downstream consumer of order, payment and invoice events |
| Audit | Generic | Downstream consumer of all business events |
| Analytics | Generic | Downstream of the event stream; Flink writes projections, `analytics-service` serves read-only queries |

The arrows are intentionally one-directional for business data. No context reads another
context's database. Synchronous calls are limited to commands that need an immediate answer
(checkout steps, invoice order-reference validation).

## 3. Service set (v1 proposal)

| # | Service | Bounded context | Owns | Does not own | Why a separate service |
|---|---|---|---|---|---|
| 1 | `catalog-service` | Catalogue | Product aggregate, SKU uniqueness, price, category, status | Stock, orders, invoices | Distinct aggregate, read-heavy scaling, NoSQL access-pattern teaching |
| 2 | `order-service` | Ordering | Order aggregate, checkout saga state, order history | Stock, payment state, invoice documents | Transactional core, saga owner, independent audit trail |
| 3 | `inventory-service` | Inventory | Stock item, reservation, release, adjustment | Product master data, order state | Concurrency-sensitive invariants, independent scaling, compensation target |
| 4 | `payment-service` | Payments | Payment intent/transaction state, provider references | Card data, order state | Security boundary, provider isolation, reconciliation |
| 5 | `invoice-service` | Invoicing | Invoice record, document metadata, processing status | Order state, file bytes in the database | File workflow, malware/quarantine boundary, retention |
| 6 | `audit-service` | Audit | Append-only audit records, query API | Business state | Compliance isolation, write-once retention, independent consumers |
| 7 | `notification-service` | Notification | Delivery attempt, retry state, template reference | Business state | Fan-out consumer, provider adapters, retry isolation |
| 8 | `analytics-service` | Analytics | Read-only query API over sales/order projections | Transactional state; projection writes (owned by Flink jobs) | Read model is independently rebuildable; Flink owns stream processing and the course teaches the split between compute and query |

### Deliberately not services in v1

| Candidate | Decision | Reason |
|---|---|---|
| Cart service | Not a service | Client-side cart is sufficient; a cart service adds a hop without a v1 invariant |
| Pricing service | Not a service | Price is a product attribute; promotions are out of scope |
| Search service | Not a service | Catalogue queries are sufficient; OpenSearch is a later optional lab |
| Shipping service | Not a service | Out of scope |
| Identity service | Not built | Delegated to an OIDC provider |
| API gateway | Managed component | Not application code |
| Notification template service | Not a service | Templates live with notification-service |
| Reporting/BI service | Not a service | Analytics read model plus Grafana is sufficient |

## 4. Boundary justification detail

### Catalogue vs Inventory

Catalogue answers "what is this product and what does it cost". Inventory answers "how many can
I promise right now". They change at different rates, have different consistency needs and are
owned by different actors. Merging them would make every stock decrement contend with catalogue
reads and would hide the reservation invariant.

### Ordering vs Payments

Payment state is a security-sensitive, externally reconciled state machine. It must survive
provider outages and webhook replays. Ordering must not contain provider SDK details or secrets.
The payment service is an anti-corruption layer around the provider.

### Ordering vs Inventory

Checkout needs an immediate reservation answer, so this is a synchronous command. Inventory is
still a separate service because reservation is a concurrency-critical invariant and a
compensation target when payment fails.

### Invoicing vs Ordering

Invoicing owns documents, object keys, validation and retention. Ordering owns the commercial
transaction. Invoicing stores an order reference and a minimal snapshot; it does not join the
orders database.

### Audit vs everything

Audit is a consumer, never a synchronous dependency. If audit is down, business transactions
must still succeed; the event log retains the data and audit catches up. Audit records are
append-only and have a different retention policy from operational data.

### Notification vs everything

Notification is a consumer with its own retry and dead-letter behaviour. A notification failure
must never roll back an order. It is isolated so that provider rate limits and outages do not
affect checkout.

### Analytics vs everything

Analytics is a read-only query surface. The projections it serves are written by Flink jobs and may
be rebuilt by replay. Analytics must never be on the checkout critical path. Flink is a required
stream-processing track, so compute (Flink) and query (`analytics-service`) are separated rather
than hidden inside one consumer.

## 5. Service responsibility matrix

| Concern | Catalogue | Ordering | Inventory | Payments | Invoicing | Audit | Notification | Analytics |
|---|---|---|---|---|---|---|---|---|
| Product master data | **Owner** | reads snapshot | reads SKU ref | — | reads product ref | consumes events | consumes events | consumes events |
| SKU uniqueness | **Owner** | — | — | — | — | — | — | — |
| Stock reservation | — | commands | **Owner** | — | — | consumes events | — | consumes events |
| Checkout saga | — | **Owner** | participant | participant | — | consumes events | consumes events | consumes events |
| Order state | — | **Owner** | — | — | reads reference | consumes events | consumes events | consumes events |
| Payment state | — | reads result | — | **Owner** | — | consumes events | consumes events | consumes events |
| Invoice document | — | — | — | — | **Owner** | consumes events | consumes events | consumes events |
| Audit record | — | — | — | — | — | **Owner** | — | — |
| Delivery attempt | — | — | — | — | — | — | **Owner** | — |
| Sales projection | — | — | — | — | — | — | — | **Flink writes; analytics-service reads** |

### Order lifecycle (proposal)

```text
PENDING_PAYMENT → CONFIRMED → FULFILLING → COMPLETED
PENDING_PAYMENT → FAILED
CONFIRMED       → CANCELLED   (refund + release)
```

`FAILED`, `COMPLETED` and `CANCELLED` are terminal in v1. Every transition is guarded by
`order-service`, recorded with timestamp, reason code and actor reference, and published as an
event. A recovery job resumes `PENDING_PAYMENT` orders older than a threshold by querying the
inventory and payment state before retrying or compensating.

### Reservation lifecycle (proposal)

```text
HELD → COMMITTED   (order confirmed)
HELD → RELEASED    (payment failure, cancellation or expiry)
```

A `HELD` reservation has a TTL. An expiry job releases stale holds. `COMMITTED` and `RELEASED` are
terminal. Commit and release are idempotent by reservation ID.

## 6. Coupling rules

1. One aggregate has exactly one writing service.
2. No service reads another service's database, schema or table.
3. Cross-service reads use an API or a locally stored event-derived snapshot.
4. Cross-service writes use a command API or an event, never a shared transaction.
5. No distributed transaction (XA/2PC). Use saga with compensation and idempotency.
6. Shared libraries are limited to contracts, observability helpers and test utilities. A shared
   library must not contain business logic owned by one service.
7. A change to an event schema is a contract change and follows ADR-0004.
8. A new service requires a new ADR and an update to this document.

## 7. Split and merge triggers

A service may be split when:

- its write throughput or data volume is an order of magnitude above its neighbours;
- its availability target differs materially;
- its security/compliance boundary must be enforced separately;
- its release cadence is blocked by another team.

A service may be merged when:

- the same team owns both and they always deploy together;
- the network hop adds failure modes without an independent invariant;
- the data is always read together and consistency is required.

These triggers are review criteria, not automatic actions.

## 8. Team/ownership mapping for the course

| Role | Owns |
|---|---|
| Architecture owner | Boundaries, ADRs, contracts, state boundaries, event names |
| Application owner | All eight services, API contracts, application tests |
| Streaming owner | Topics, schemas, connectors, Flink, dashboards |
| Infrastructure owner | Terraform, CDK, environment lifecycle |
| Security owner | IAM, secrets, scans, PQC evidence |
| Test/reliability owner | Integration, E2E, performance, recovery tests |

One person may hold several roles in a course run, but the ownership record must still name one
owner per artifact.

## 9. Platform components are not business services

Consul, Flink, Confluent Cloud, ELK and the OpenTelemetry Collector are platform components. They
do not own a business aggregate and must not become a hidden second writer to a business database.
The one deliberate exception is Flink's write to the analytics read models, recorded in ADR-0016.
See `PLATFORM_COMPONENTS.md` for the component jobs, Terraform ownership and verification gates.

## 10. Open decisions

1. Whether the first slice uses a temporary plain consumer before Flink is introduced, and how that
   temporary status is labelled. The target design is D-069: Flink writes, analytics reads.
2. Should `notification-service` support email only in v1, or email plus webhook?
3. Is a separate `payment-service` justified if the provider sandbox offers hosted checkout that
   returns a token directly to the order service? The proposal keeps it separate for the
   security boundary and teaching objective.
4. Should catalogue and inventory share a SKU reference table? The proposal says no: inventory
   stores SKU as an opaque string and validates existence through an event-derived snapshot or a
   synchronous catalogue check at admin time.
