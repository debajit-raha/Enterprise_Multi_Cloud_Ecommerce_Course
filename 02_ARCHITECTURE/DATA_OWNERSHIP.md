# Data Ownership, Persistence and Migration Ownership

- Artifact: A-03
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0002, ADR-0004

## 1. Principles

1. **Database per service.** Each service owns its schema and credentials. No shared database,
   no shared tables, no cross-service SQL.
2. **One writer per aggregate.** Only the owning service mutates the aggregate.
3. **Migrations are code.** Every relational schema change is a versioned migration in the
   owning repository. No manual console DDL in a repeatable environment.
4. **No distributed transactions.** Consistency across services is achieved with sagas,
   idempotency, outbox and compensation.
5. **Money is exact.** Integer minor units plus ISO-4217 currency code. No `float` or `double`.
6. **Synthetic data only.** Course demos contain no real customer data.
7. **Retention is explicit.** Every store has an owner, purpose, retention period and deletion
   path.
8. **Backups are tested.** A backup that has never been restored is not evidence.

## 2. Store ownership

| Service | Aggregate(s) | Store | Engine (proposal) | Key design | Consistency need |
|---|---|---|---|---|---|
| `catalog-service` | Product | `ecom-catalog-<env>` | DynamoDB | `PK=PRODUCT#<id>`, `SK=METADATA`; `GSI1` for category/status; conditional item `PK=SKU#<sku>` for uniqueness | Strong on single item; eventual on GSI |
| `order-service` | Order, OrderLine, CheckoutSaga | `orders` | PostgreSQL | `orders(id)`, `order_lines(order_id)`, `outbox(id)` | ACID per order |
| `inventory-service` | StockItem, Reservation | `inventory` | PostgreSQL | `stock_items(sku)`, `reservations(id, order_id)` unique | ACID, row locks |
| `payment-service` | PaymentTransaction | `payments` | PostgreSQL | `payment_transactions(id, order_id)` unique | ACID, provider reconciliation |
| `invoice-service` | Invoice, Document | `invoices` | PostgreSQL + object storage | `invoices(id, order_id)`, `documents(invoice_id)` | ACID per invoice |
| `audit-service` | AuditRecord | `audit` | PostgreSQL (monthly partitions) + optional object archive | `audit_records(id, aggregate_id, occurred_at)` | Append-only |
| `notification-service` | NotificationAttempt | `notifications` | PostgreSQL | `notification_attempts(id, event_id)` unique | ACID per attempt |
| `analytics-service` | SalesProjection, OrderRateProjection (read-only API) | `analytics` | PostgreSQL read model written by Flink | `sales_daily(day, currency)`, `order_rate(minute)` | Eventually consistent, rebuildable; Flink is the only writer |

### Why these engines

- **DynamoDB for catalogue** is a deliberate teaching choice. It demonstrates access-pattern-first
  design, conditional writes for SKU uniqueness, GSI queries, pagination and Streams. It also
  preserves the blueprint's DynamoDB objective without forcing it onto transactional data.
- **PostgreSQL for ordering, inventory and payments** because these need multi-row ACID
  transactions, unique constraints, row-level locking and a transactional outbox. A NoSQL store
  would make the checkout invariants harder to teach honestly.
- **PostgreSQL for invoicing** because invoice metadata and status transitions are relational and
  need a transactional outbox. File bytes live in object storage, not in the database.
- **PostgreSQL for audit** because append-only partitioned tables, time-range queries and SQL
  exports are simple and teach retention/partitioning. Object storage is an optional archive,
  not the primary query surface.
- **PostgreSQL for notification** because delivery attempts, retries and dead-letter state are
  small relational records with unique event IDs.
- **PostgreSQL for analytics read models** because the query surface stays simple and SQL-friendly.
  Flink is the only writer of the projections; `analytics-service` only reads them. This separates
  stream compute from query serving and gives one owner for each projection.

### Rejected alternatives (recorded, not hidden)

| Alternative | Why rejected for v1 |
|---|---|
| One shared PostgreSQL database for all services | Destroys ownership, couples migrations, makes failure isolation dishonest |
| DynamoDB for orders | Multi-item transactional invariants and ad-hoc operational queries are harder; the course already teaches DynamoDB in catalogue |
| MongoDB for catalogue | Adds a third paradigm without a teaching objective |
| Kafka as the system of record | Kafka is a log, not a queryable business store; retention and compaction are not a database |
| Elasticsearch/OpenSearch for catalogue | Useful later for search, but not required for v1 journeys |
| ClickHouse for analytics | Adds operational weight before the data volume justifies it |

## 3. Schema and migration ownership

| Store | Migration mechanism | Owner | Rules |
|---|---|---|---|
| PostgreSQL databases | Flyway migrations in `services/<service>/src/main/resources/db/migration` | The owning service team | Forward-only in shared environments; rollback by compensating migration; no cross-service migration |
| DynamoDB table | Terraform/CDK table definition + versioned data-migration scripts | `catalog-service` + infrastructure owner | Table definition is IaC; data backfills are idempotent scripts with a recorded version |
| Object storage layout | Key convention + lifecycle policy as IaC | `invoice-service` + infrastructure owner | No manual bucket policy changes; key prefixes are versioned |
| Kafka topics/schemas | Confluent provider / schema registry as code | Streaming owner | Topic and schema changes are reviewed like code |

### Migration rules

1. Each service has its own migration history. No service runs another service's migrations.
2. Expand/contract for breaking relational changes: add new column/table, dual-write or
   backfill, switch reads, remove old structure in a later release.
3. A migration must be safe to run while the previous application version is still running.
4. Migrations run as a dedicated job or init step, not from every application replica.
5. Migration failures block deployment and produce evidence.
6. Destructive migrations require an explicit approval and a backup/restore check.

## 4. Transactional outbox

PostgreSQL services use an `outbox` table in the same database and the same transaction as the
business write.

```text
outbox(
  id            uuid primary key,
  event_id      uuid not null unique,
  event_type    text not null,
  aggregate_id  text not null,
  payload       jsonb not null,
  headers       jsonb not null,
  created_at    timestamptz not null,
  published_at  timestamptz null,
  attempts      integer not null default 0,
  last_error    text null
)
```

Publisher rules:

- Claim a batch with `FOR UPDATE SKIP LOCKED`.
- Publish with the Kafka producer's idempotence enabled.
- Mark `published_at` only after broker acknowledgement.
- Retry with bounded exponential backoff and jitter.
- Move poison records to a dead-letter table after a configured attempt limit.
- Never delete an outbox row before retention expires; archive instead.

Catalogue uses a DynamoDB transactional write of the product item and an outbox item in the same
table (or a dedicated outbox table), then publishes from DynamoDB Streams or a poller. The exact
mechanism is decided in ADR-0004 and verified in the streaming work package.

## 5. Cross-service reference data

| Consumer | Needs | Mechanism |
|---|---|---|
| Inventory | SKU existence | Admin-time synchronous catalogue check; stores SKU as opaque string |
| Invoicing | Order ownership and total | Synchronous order API at upload-request time; stores a minimal snapshot |
| Notification | Customer contact | Events carry a pseudonymous `customerRef`. In v1, `notification-service` owns a seeded synthetic contact table; no customer-profile service exists. A real profile service is out of scope. |
| Analytics | Product/order dimensions | Event payload carries the minimum denormalized fields needed for projection |
| Audit | Actor and correlation | Event envelope carries actor reference, correlation ID and trace context |

No service performs a runtime join against another service's database.

## 6. Data classification and retention (proposal)

| Data | Classification | Retention (demo) | Deletion path |
|---|---|---|---|
| Product catalogue | Public/internal | Until archived + 30 days | Archive, then delete |
| Order and order lines | Confidential (synthetic) | 90 days | Environment destroy or retention job |
| Payment references | Confidential | 90 days | Environment destroy; provider sandbox cleanup |
| Invoice metadata | Confidential | 1 year | Retention job + environment destroy |
| Invoice documents | Confidential | 1 year accepted; 30 days quarantine | Object lifecycle + explicit delete |
| Audit records | Internal, append-only | 1 year | Partition drop after retention; no row updates |
| Notification attempts | Internal | 30 days | Retention job |
| Analytics projections | Internal | 90 days | Rebuildable; drop and replay |
| Application logs | Internal | 14 days | Log retention policy |
| Traces | Internal | 7 days | Trace backend retention |
| Events (Kafka) | Internal | 7 days local; 30 days cloud demo | Topic retention policy |

These periods are course-demo proposals, not legal advice. A real deployment requires a privacy
and records-retention review.

### PII rules

- No real names, emails, addresses, phone numbers or card data.
- Customer IDs are synthetic opaque identifiers.
- Event payloads never contain document bytes, card data or full contact details.
- Logs redact authorization headers, tokens, presigned URLs and email addresses.
- Test fixtures are deterministic and committed only when synthetic.

## 7. Backup and restore

| Store | Backup mechanism (proposal) | Restore test |
|---|---|---|
| DynamoDB | Point-in-time recovery + on-demand backup | Restore to a scratch table and compare a known item |
| PostgreSQL | Automated snapshots + PITR where supported | Restore to a scratch instance and run a row-count/checksum check |
| Object storage | Versioning + lifecycle; optional replication | Restore a deleted object version |
| Kafka | Topic retention + replay; Cluster Linking for cross-region labs | Replay a time window into a scratch consumer group |

A restore is not proven until the restored data passes an integrity check and the application can
read it. Evidence goes to `07_TEST_EVIDENCE/`.

## 8. Open decisions

1. Exact PostgreSQL distribution: Aurora PostgreSQL vs RDS PostgreSQL vs local container. The
   proposal is RDS/Aurora for AWS demos and a pinned PostgreSQL container locally, with the final
   choice in COMP-01.
2. Whether audit archives to object storage in v1 or only in a later Part.
3. Whether catalogue uses DynamoDB Streams or a poller for outbox publication.
4. Whether invoice documents are encrypted with a customer-managed KMS key in the demo.
5. Whether the first slice uses a temporary plain consumer before the Flink job is production-ready.
   The target is D-069: Flink writes the projections and `analytics-service` only reads them.
6. Exact retention periods require human approval.
7. Customer contact data ownership: v1 uses a synthetic contact table inside `notification-service`. A real customer-profile service is out of scope. This must be approved or replaced.
