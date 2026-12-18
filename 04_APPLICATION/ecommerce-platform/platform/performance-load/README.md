# Performance / Load / Stress / Soak Lab (Reference 55)

Real local loopback HTTP CRUD + transactional-outbox load target backed by a real
SQLite WAL database and bounded connection pool, plus a concurrent load harness,
query-plan verifier, Hikari/DynamoDB capacity-review calculators and fixture.

**Status:** implemented and validated **locally/offline on 2026-12-18**.
Every measured network number in this package comes from actual `127.0.0.1` HTTP
requests against the local target; no number is invented. **No cloud credential,
cloud API, external network, PostgreSQL/DynamoDB/Kafka cluster or AWS/Azure/GCP
resource was used; all cloud/paid lab procedures are `NOT EXECUTED`.** Local
loopback SQLite results are **not** production/cloud SLO or capacity claims.

## What is real locally

- `src/performance_load/target.py`: `127.0.0.1`-only threaded HTTP server with
  `/health/live`, `/health/ready`, products CRUD, keyset-paginated product/order
  lists, orders with lines, transactional outbox events, `/v1/outbox/drain`
  (relay + idempotent consumer projection) and `/v1/outbox/stats`.
- `src/performance_load/schema.py`: real SQLite schema, indexes, WAL/foreign-key
  pragmas and `EXPLAIN QUERY PLAN` checks for seven hot queries.
- `src/performance_load/harness.py`: real concurrent HTTP load driver with
  persistent per-worker connections, per-operation monotonic timings, actual
  nearest-rank p50/p95/p99, throughput `total_requests / measured_seconds`,
  error rate, status counts and lab acceptance thresholds from config.
- `config/lab_profiles.json`: `smoke`, `crud`, `stress`, `soak` profiles plus
  bounded validation-scaled overrides. Lab thresholds (`max_p95_ms=5000`,
  `max_error_rate=0.0`) are local acceptance checks only, not production SLOs.
- `fixtures/capacity_review.json` and `src/performance_load/capacity.py`: explicit
  Hikari pool budget and DynamoDB RCU/WCU/GSI/hot-partition calculations from
  stated assumptions. These are calculators, not AWS/DynamoDB measurements.

## Run locally

From the workspace root:

```bash
# Full offline validation gate (syntax, scan, unit/integration tests, real
# validation-scaled smoke/crud/stress/soak run, query plans, capacity review,
# doc/map validation); cleans temp DB/evidence.
./04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run-local-validation.sh

# Individual real-loopback runs (temp disposable DB, target auto-start/stop):
python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run_load_lab.py --profile smoke
python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run_load_lab.py --profile crud --profile stress --profile soak
python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run_load_lab.py --all --output /tmp/perf55-full.json

# Bounded validation-scaled all-profile run and real SQLite plan check:
python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run_load_lab.py --validation --output /tmp/perf55-validation.json
python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/analyze_query_plans.py
```

`--profile`/`--all` run configured full lab profiles; `--validation` runs the
bounded smoke/crud/stress/soak overrides used by the offline gate. Full profiles
are longer (stress 10s x 16 workers, soak 15s x 4 workers) and still loopback-only.
Do not run them against an unapproved environment; `--db` can point to a
disposable local file if you need to preserve/inspect the SQLite database.

## Query-plan, Hikari, DynamoDB and outbox review

- **Local query plans:** `analyze_query_plans.py` asserts hot product/order/line/
  outbox queries use primary-key or index searches (`EXPLAIN QUERY PLAN`), with
  no unexpected full scan. This is SQLite evidence; PostgreSQL requires
  `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`/index review against the approved lab
  database and real row volumes.
- **Hikari pool sizing:** `calculate_hikari_pool` budgets
  `max_connections - reserved_admin - ceil(max_connections * safety_margin)`
  across services, checks minimum idle capacity and returns an infeasible warning
  when oversubscribed. Verify actual database `max_connections`, service count,
  Hikari `maximumPoolSize`/`minimumIdle`/timeouts and measured pool usage before
  cloud apply; no production pool numbers are assumed.
- **DynamoDB capacity/GSI/hot-partition review:** `calculate_dynamodb_capacity`
  estimates RCU/WCU from item size, read/write rates, consistency, GSI count and
  projection multiplier, then applies target utilization and flags low
  partition-key cardinality. It does not measure DynamoDB throttling or hot keys;
  use on-demand/provisioned analysis and real load tests only in an approved AWS
  lab. No invented production capacity numbers are claimed.
- **Kafka throughput/outbox lag:** the local target measures a SQLite-WAL
  transactional outbox + drain/consumer projection only. Real Kafka producer/
  consumer throughput, partitions, replication, outbox lag, replay and DLQ
  behavior require the approved Kafka/Confluent lab and application relays
  (`kafka-producer-perf-test.sh`, `kafka-consumer-perf-test.sh`,
  `kafka-consumer-groups --describe`, service outbox metrics) — **NOT EXECUTED**.

## Honest limitations

- Loopback SQLite single-node WAL serializes writes and is not PostgreSQL,
  DynamoDB, Kafka, ECS, ALB or any cloud database/broker; do not transfer local
  numbers to production or claim feature parity.
- The local target implements a small synthetic catalogue + order + outbox
  slice, not the Java Spring services or the full checkout saga.
- The harness measures client-side loopback latency including Python HTTP and
  SQLite time; it does not include TLS, network RTT, proxy/WAF/ALB, database
  network hop, container CPU limits, cloud autoscaling or multi-AZ failover.
- Lab thresholds are acceptance checks for this local run, not production SLOs.
- Capacity calculators are planning formulas from explicit assumptions, not
  capacity guarantees, cost quotes or benchmark evidence.
- No cloud load test, PostgreSQL `EXPLAIN ANALYZE`, DynamoDB capacity/GSI load
  test, Kafka throughput/outbox-lag run, Grafana/CloudWatch/Cloud Monitoring SLO
  dashboard, autoscaling/WAF/chaos run or cloud teardown/residual was executed.
- The local target/evidence uses temporary disposable SQLite files cleaned by
  the runner; no database/evidence residue is committed.

## Documented cloud lab procedure (NOT EXECUTED)

> **STOP:** any cloud/paid performance lab requires explicit human approval with
> AWS account/region/environment, budget and expiry, approved load-generator
> source, allowlisted synthetic data only, target service limits and teardown
> owner; do not use production data or hit shared/production endpoints.

| Step | Cloud lab action | Status |
|---|---|---|
| 1 | Record approval for environment, region, budget, load range/duration, synthetic data, owners, stop thresholds and teardown. | **NOT EXECUTED** |
| 2 | Apply/verify approved reference 45/46 runtime stack and reference 44 guardrails; confirm budgets/alarms and review RDS/DynamoDB/ECS limits and autoscaling bounds before load. | **NOT EXECUTED** |
| 3 | Run approved PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)`/index review and Hikari pool verification against the approved lab database volume. | **NOT EXECUTED** |
| 4 | Run bounded approved local/load-generator CRUD, keyset pagination, order/outbox and failure/backpressure profiles with synthetic data; capture latency/error/throughput/SLO evidence. | **NOT EXECUTED** |
| 5 | Run approved DynamoDB capacity/GSI/hot-partition load review and Kafka/outbox throughput/lag/replay/DLQ review with real metrics; stop immediately if budget/error thresholds breach. | **NOT EXECUTED** |
| 6 | Destroy/rollback only reviewed disposable resources, run residual/cost check and report billing lag; never claim zero cost. Update reference 55 only with real output. | **NOT EXECUTED** |

All cloud/paid lab steps above are documentation only. Local validation executes
only the loopback SQLite target, Python stdlib harness and offline checks.
