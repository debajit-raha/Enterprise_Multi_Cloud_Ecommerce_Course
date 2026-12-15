# ADR-0002: Data Ownership, Persistence Engines and Migration Ownership

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Architecture owner + data owners (not assigned)
- Related work packages: ARCH-01, COMP-01

## Context and problem

The platform needs transactional integrity for checkout, a NoSQL teaching track, object storage
for documents, an append-only audit trail and rebuildable analytics. A single shared database would
destroy service ownership; one engine for everything would hide real trade-offs. Migrations must be
owned and reproducible.

## Decision drivers

- One writer per aggregate.
- ACID for orders, inventory and payments.
- Conditional writes and access-pattern-first design for catalogue.
- Append-only audit with time-range queries.
- Files in object storage, not in a database.
- Rebuildable analytical projections.
- No distributed transactions.
- Fresh environment reproducibility.

## Options considered

1. **One shared PostgreSQL database.** Simple, ACID, but couples services and migrations; rejected.
2. **PostgreSQL for everything.** Good transactional story, but loses the DynamoDB teaching
   objective and does not demonstrate access-pattern-first design.
3. **DynamoDB for everything.** Good scaling story, but checkout invariants, reporting and
   migrations become harder to teach honestly.
4. **Polyglot: DynamoDB for catalogue, PostgreSQL for transactional and audit, object storage for
   documents, PostgreSQL read models for analytics v1.** Chosen.
5. **Add ClickHouse/OpenSearch in v1.** Deferred; no volume justification yet.

## Decision

Adopt option 4:

| Service | Store | Engine |
|---|---|---|
| Catalogue | `ecom-catalog-<env>` | DynamoDB |
| Order | `orders` | PostgreSQL |
| Inventory | `inventory` | PostgreSQL |
| Payment | `payments` | PostgreSQL |
| Invoice | `invoices` + object storage | PostgreSQL + S3-compatible |
| Audit | `audit` | PostgreSQL, monthly partitions, optional object archive |
| Notification | `notifications` | PostgreSQL |
| Analytics | `analytics` | PostgreSQL read model in v1 |

Migration ownership:

- PostgreSQL: Flyway, forward-only in shared environments, expand/contract for breaking changes.
- DynamoDB: table definition in IaC, idempotent versioned data scripts for backfills.
- Object storage: key convention and lifecycle policy in IaC.
- Kafka topics/schemas: as code, owned by the streaming owner.

Money is integer minor units plus ISO-4217 currency. No floating point.

## Consequences and trade-offs

Positive:

- Checkout invariants are enforceable with real ACID transactions.
- Catalogue teaches DynamoDB conditional writes, GSI, pagination and Streams.
- Audit can be partitioned and queried without scanning a business database.
- Files never bloat the database.
- Analytics can be rebuilt by replay.

Negative:

- More engines to operate and test.
- Two migration mechanisms (Flyway and IaC/data scripts).
- Cross-service reporting requires projections, not joins.
- DynamoDB uniqueness is a conditional-write design, not a database constraint.

Mitigations:

- Each engine has a local container and a documented test path.
- Contract tests prove projections.
- A dedicated lab demonstrates the DynamoDB uniqueness race and the conditional-write fix.

## Security and privacy impact

- Separate credentials per service and database.
- No cross-service SQL reduces accidental data exposure.
- Audit is append-only; no update/delete API.
- Documents are private by default; presigned URLs are short-lived.
- Synthetic data only; retention rules apply.

## Cost and operational impact

- RDS/Aurora and DynamoDB both incur cost; the demo uses the smallest viable capacity and on-demand
  modes where appropriate.
- More stores mean more backups, alarms and teardown steps.
- Object storage lifecycle rules control cost.
- Audit partitioning controls query cost and retention.

## Local development impact

- PostgreSQL, Kafka and object storage run locally.
- DynamoDB local emulator or a real DynamoDB table may be used for tests; the choice is verified in
  COMP-01. The emulator's fidelity limits must be stated.
- One PostgreSQL instance with separate databases is allowed locally.
- Seeds are deterministic.

## Cloud deployment and teardown impact

- RDS/Aurora, DynamoDB and S3 are separate Terraform resources with explicit retention.
- Snapshots and PITR can outlive `destroy`; the residual check must include them.
- KMS keys and secrets have deletion/recovery windows.
- Restore tests are required before claiming recoverability.

## Testing and evidence required

- Migration up/down (where safe) and expand/contract test.
- Concurrent SKU creation test proving only one succeeds.
- DynamoDB pagination and GSI query test.
- PostgreSQL transaction/rollback test.
- Outbox atomicity test (business row and outbox row commit together).
- Audit append-only test (update/delete denied).
- Backup restore test with integrity check.

## Official references

- Workspace: `DATA_OWNERSHIP.md`.
- Blueprint Part 13 (persistence), Part 14 (services), Part 22 (invoice storage).
- External official documentation for DynamoDB, PostgreSQL, Flyway, RDS/Aurora and S3 is to be
  recorded with URL and access date in `10_RESEARCH/` during COMP-01. No external URL is asserted
  here.
