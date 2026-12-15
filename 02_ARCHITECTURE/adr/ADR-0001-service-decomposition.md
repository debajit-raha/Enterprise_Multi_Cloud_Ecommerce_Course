# ADR-0001: Service Decomposition and Initial Service Set

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Architecture owner (not assigned)
- Related work packages: ARCH-01, COMP-01, REPO-01

## Context and problem

The platform must teach real distributed-system behaviour without becoming a pile of nano-services.
The blueprint lists candidate services, but a fresh build must justify each boundary from business
invariants, data ownership, security and operational cost. The course also needs a first vertical
slice that is small enough to complete and honest enough to demonstrate real databases, messaging
and file workflows.

## Decision drivers

- One writer per business aggregate.
- Independent deployment and scaling only where justified.
- Security and compliance isolation for payments, audit and documents.
- Teaching objectives: saga, outbox, idempotency, event streaming, object storage, observability.
- Local-first operation with a manageable number of containers.
- Avoid distributed transactions and shared databases.

## Options considered

1. **Modular monolith first, split later.** Simplest to build, but splitting later would require
   rewriting data ownership and contracts, and the course would not demonstrate independent
   deployment or failure isolation early enough.
2. **One service per domain noun (12+ services).** Maximum distribution, but cart, pricing, search,
   shipping and identity do not justify independent invariants in v1. This would add hops, cost
   and failure modes without teaching value.
3. **Eight bounded-context services with explicit non-services.** Each service owns a real
   aggregate, has a distinct data/security/operational reason, and maps to a teaching objective.
4. **Three services only (catalogue, order, invoice).** Easier, but loses the inventory/payment
   compensation story and the audit/notification fan-out that the course explicitly teaches.

## Decision

Adopt option 3. The v1 service set is:

1. `catalog-service`
2. `order-service`
3. `inventory-service`
4. `payment-service`
5. `invoice-service`
6. `audit-service`
7. `notification-service`
8. `analytics-service`

Cart, pricing, search, shipping, identity and reporting are **not** services in v1. Identity is
delegated to an OIDC provider. The gateway is a managed component.

Every service owns its aggregate and its data store. Cross-service reads use APIs or locally
stored event-derived snapshots. Cross-service writes use commands or events, never a shared
transaction.

## Consequences and trade-offs

Positive:

- Each service has a defensible boundary and a teaching objective.
- Checkout demonstrates a real saga with compensation.
- Audit and notification demonstrate independent consumers and failure isolation.
- Invoice demonstrates object storage and asynchronous file processing.
- Analytics demonstrates replayable projections.

Negative:

- Eight deployables increase local resource usage and operational surface.
- More contracts and integration tests are required.
- The first vertical slice is larger than a monolith would be.
- Network failures become part of the learning curve.

Mitigations:

- Start the first slice with catalogue → order → inventory → payment → audit; add invoice,
  notification and analytics before the streaming Part.
- Use one local compose profile with health checks and deterministic seeds.
- Keep shared libraries limited to contracts, observability and test utilities.

## Security and privacy impact

- Payments are isolated behind an anti-corruption layer; no card data enters other services.
- Audit is a separate append-only boundary.
- Invoice documents are isolated in object storage with quarantine.
- More services mean more identities and network paths; each gets a least-privilege identity.

## Cost and operational impact

- More containers and databases increase local CPU/memory and cloud cost.
- Eight ECS services are not deployed at once in the first cost-constrained demo; the minimal
  slice is deployed first.
- Each service adds logs, metrics, alarms and a deployment pipeline.
- The course must show the cost of distribution honestly.

## Local development impact

- Compose must support starting a subset (`core` profile) and the full set.
- One PostgreSQL instance with separate databases is allowed locally to reduce weight.
- Kafka runs in KRaft mode locally.
- Health checks and deterministic seeds are mandatory.

## Cloud deployment and teardown impact

- Each service gets its own ECS service, task role, log group and target group.
- Data stores are created per service; teardown must remove all of them and verify residuals.
- The optional CDK appendix (excluded from this run) would deploy only the catalogue service; no CDK work package exists in this course run.

## Testing and evidence required

- Contract tests for every synchronous API.
- Schema compatibility tests for every event.
- Integration tests with real PostgreSQL, DynamoDB local/real, Kafka and object storage.
- End-to-end tests for J1-J10.
- A deliberate failure test for each compensation path (payment decline, inventory failure).

## Official references

- Workspace blueprint: `01_COURSE_BLUEPRINT/` Part 02 and Part 03 (service and data ownership).
- Workspace documents: `SERVICE_BOUNDARIES.md`, `DATA_OWNERSHIP.md`, `API_AND_EVENT_INVENTORY.md`.
- External official references are to be recorded with URL and access date in `10_RESEARCH/`
  during COMP-01. No external URL is asserted in this ADR.
