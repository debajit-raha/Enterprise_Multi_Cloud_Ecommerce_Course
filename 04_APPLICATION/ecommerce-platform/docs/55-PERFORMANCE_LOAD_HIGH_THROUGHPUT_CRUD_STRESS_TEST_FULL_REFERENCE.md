# 55 — Performance, Load, Stress and Soak Testing: Real Local CRUD/Outbox Lab, Query Plans, Capacity Review and Full Reference

> **Reference order:** numbered reference `55` in strict canonical order immediately after reference `54`; references `51A` and `01`–`54` remain preserved.
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md`
> **Service/scope:** real local loopback CRUD + transactional-outbox performance lab under `04_APPLICATION/ecommerce-platform/platform/performance-load/`, SQLite WAL target, concurrent harness, query-plan verifier and Hikari/DynamoDB review calculators.
> **Environments:** local loopback `127.0.0.1` target with temporary disposable SQLite database; **no cloud, no external network, no Docker daemon, no cloud load test** executed.
> **Document status:** **IMPLEMENTED AND VALIDATED LOCALLY/OFFLINE ON 2026-12-18.** 12 Python tests passed; real validation-scaled `smoke`, `crud`, `stress`, `soak` profiles executed against the real local HTTP/SQLite-WAL target with measured latency/error/throughput evidence; 7/7 SQLite `EXPLAIN QUERY PLAN` checks passed; Hikari/DynamoDB assumption calculations passed; scanner and doc verifier passed; 10 numbered Mermaid diagrams rendered. **Every cloud/paid performance lab action is `NOT EXECUTED`.**
> **Applied in actual repository:** **LOCAL PERFORMANCE-LOAD TARGET, HARNESS, SCHEMA, CAPACITY CALCULATORS, CONFIG, FIXTURE, TESTS, SCRIPTS, README AND DOC CREATED AND LOCALLY/OFFLINE VALIDATED; NO AWS/AZURE/GCP CLOUD RESOURCE, CLOUD LOAD TEST OR PAID LAB EXECUTED.**
> **Predecessor reference:** `54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md` (local/offline validated; all GCP cloud actions NOT EXECUTED).
> **Canonical successor in numbered queue:** `56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md` (reference `56`, not yet created).
> **Future execution instruction:** when the learner later asks to apply/run the complete cloud performance lab after AWS setup, follow the serial approval/load/stop/teardown procedure in this document in order, validate and test every step, and update this specific `.md` file with real evidence only after execution. Until then every cloud lab line remains **NOT EXECUTED**.

## Clear classification

- **IMPLEMENTED AND EXECUTED LOCALLY/OFFLINE IN THIS SLICE:**
  - Real local loopback HTTP performance target `src/performance_load/target.py` bound only to `127.0.0.1`, using a real SQLite WAL database, bounded connection pool, real transactions and actual HTTP endpoints: `/health/live`, `/health/ready`, products CRUD (`POST/GET/PATCH/DELETE`, keyset list), orders with lines (`POST/GET`, keyset list), transactional outbox events, `/v1/outbox/drain` and `/v1/outbox/stats`.
  - Real SQLite WAL schema/indexes `src/performance_load/schema.py` with `PRAGMA foreign_keys`, `busy_timeout`, `journal_mode=WAL`, `synchronous=NORMAL`, unique SKU/event constraints, check constraints and seven hot query plans verified by real `EXPLAIN QUERY PLAN`.
  - Real concurrent HTTP load harness `src/performance_load/harness.py` using persistent `http.client.HTTPConnection` workers, per-request monotonic timings, actual nearest-rank p50/p95/p99, throughput `total_requests / elapsed_seconds`, error rate, status/operation counts, error samples and lab-only acceptance thresholds from config.
  - Profiles `config/lab_profiles.json`: `smoke`, `crud`, `stress`, `soak`; bounded `validation` overrides actually executed in the local validation gate.
  - Real executable CLI `scripts/run_load_lab.py` (auto-starts/stops target subprocess, temporary disposable DB, optional JSON evidence, cleanup) and real query-plan CLI `scripts/analyze_query_plans.py`.
  - Explicit assumption calculators `src/performance_load/capacity.py` plus `fixtures/capacity_review.json`: Hikari pool budget and DynamoDB RCU/WCU/GSI/hot-partition review formulas; no invented production capacity numbers.
  - 12 tests in `tests/test_performance_load.py`: capacity formulas/invalid inputs, SQLite schema/query plans/constraints, percentile/stats math, fixture/config honesty and real loopback HTTP smoke/crud/mixed integration.
  - Offline guards: `scripts/scan_project.py`, `scripts/run-local-validation.sh`, `scripts/verify_reference_55.py`, `README.md` and this full reference with 15 exact full-file sections and 10 numbered high-contrast Mermaid diagrams.
- **EXECUTED LOCALLY/REAL-LOOPBACK (proven):**
  - Python `3.12.12` tests: **12 tests OK** (including real loopback integration).
  - Real validation-scaled profiles executed against the loopback SQLite-WAL HTTP target: **smoke, crud, stress, soak all passed with 0 errors**, actual baseline/p95/p99/throughput captured in `Local validation evidence` below (numbers are run-specific local evidence, not invented or production claims).
  - Real SQLite `EXPLAIN QUERY PLAN` checks: **7/7 hot queries passed** using primary key/index and no unexpected full scan (SQLite `3.54.1` on this host).
  - Capacity fixture calculations passed: Hikari feasible per-service pool 9; DynamoDB estimates RCU 500/WCU 1200, provisioned RCU 715/WCU 1715, hot-partition risk true from explicit assumptions.
  - Scanner clean; existing secret-scan gate passed; reference validator confirmed 15/15 exact full-file sections, 10 Mermaid diagrams, config/fixture/lab guardrails, DB/cache hygiene and map row `55`/pointer `56` invariants; `mmdc` rendered 10/10 diagrams into a temporary folder.
- **DOCUMENTED PROCEDURES — NOT EXECUTED AGAINST CLOUD/TARGET SERVICES (cloud/paid lab only, require separate explicit approval):**
  - No AWS/Azure/GCP account, credential, cloud CLI, cloud Terraform plan/apply, CloudWatch/Cloud Monitoring/Grafana cloud dashboard or cloud resource was used.
  - No PostgreSQL database, Hikari pool run, DynamoDB table/capacity/GSI/hot-partition load test, Kafka broker/producer/consumer/outbox relay, Java service, container, load balancer, WAF/rate limit, autoscaling/failover/chaos test or cloud load generator was executed. Docker daemon was not used; no Testcontainers/media/cloud services were started.
  - No `EXPLAIN (ANALYZE, BUFFERS)` PostgreSQL evidence, real Kafka throughput/outbox lag, real DynamoDB throttling/capacity evidence, production-like TLS/network latency or cloud teardown/residual check exists.
- **BRUTAL HONESTY — WHAT THIS SLICE DOES NOT PROVE:**
  - Loopback SQLite single-node WAL serializes writes and is **not** PostgreSQL, DynamoDB, Kafka, ECS, ALB, API Gateway or any cloud infrastructure. High local loopback throughput does not mean production or cloud throughput; do not transfer numbers to production or claim feature parity or cross-cloud equivalence.
  - The local target is a small synthetic catalogue + order + outbox slice, not the Java Spring services, checkout saga, inventory/payment or full event relay/consumers. It uses synthetic loopback data only.
  - Client-side localhost timing excludes TLS, real network RTT, proxies/WAF/ALB/API Gateway, database network hop, container CPU/memory limits, connection pool contention across processes, autoscaling, multi-AZ failover and cloud throttling.
  - `max_p95_ms=5000` and `max_error_rate=0.0` are **lab acceptance checks only**, not production SLOs. Local run p95/p99 values are run-specific evidence, not guarantees.
  - SQLite query plans are evidence for the SQLite schema/indexes only; PostgreSQL requires real `EXPLAIN (ANALYZE, BUFFERS)` at approved row volumes, and DynamoDB requires access-pattern/capacity/GSI/hot-key review with real service metrics.
  - Hikari/DynamoDB calculators are formulas from explicit fixture assumptions; they are not measurements, guarantees or cost quotes. Kafka throughput/outbox lag is not measured locally; only a SQLite local outbox drain/projection proxy is executed.
  - No chaos/failure injection beyond malformed/duplicate request checks; no soak memory-leak proof, no zero-cost claim, no cloud teardown/residual evidence, and no production load-test approval exists yet.
- **Removed files:** None.

## Start here

**Story in plain words (the school athletics practice track and the borrowed stadium):** The school wants to know how fast its new running track is. It does **not** guess by writing numbers on paper. It builds a **real practice track** in the schoolyard (`127.0.0.1` loopback) with real stopwatches (monotonic timers) and real hurdle equipment (SQLite WAL database, indexes, transactions, outbox table and HTTP endpoints), then sends real runners (concurrent HTTP workers) over `smoke`, `crud`, `stress` and `soak` drills. Every number in the evidence comes from an actual recorded run on that practice track. The school also writes down formulas for planning a bigger borrowed stadium's locker capacity (Hikari pool connections) and storage lanes (DynamoDB capacity/GSI/hot partition), but clearly labels these as **calculators from assumptions**, not measurements.

The **borrowed real stadium** (`cloud load`, PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)`, real Kafka throughput/outbox lag, DynamoDB capacity/GSI load, cloud dashboards and teardown) is **not visited yet** (`NOT EXECUTED`). Before entering, a human must record the AWS account/region/environment, budget and expiry, approved load-generator source, synthetic-only data rule, stop thresholds and teardown owner. Real cloud load must stop immediately on error/budget breach, cannot use production data and cannot hit shared endpoints. The local practice track is useful because it proves the harness, data correctness, query-plan indexes, outbox transaction integrity and measured evidence pipeline actually work—but a fast schoolyard run is not a certificate for the real stadium's weather, crowds, traffic rules or ticket prices.

**What the local lab genuinely does:** The target uses a real HTTP server on `127.0.0.1`, a real SQLite WAL database on disk, real indexes, real transactions with rollback, real unique/check constraints, a real bounded connection pool, real query plans, real concurrent clients and real measured latency/error/throughput evidence. It cleans its temporary database and stops the target process when done.

**What it deliberately does not do:** It does not start Docker, PostgreSQL, Kafka, Keycloak, MinIO, Java services, AWS/Azure/GCP resources or an external load generator. It does not embed production SLO numbers, fake cloud measurements or capacity guarantees. Cloud/paid lab steps are documented only and remain `NOT EXECUTED` until explicit approval; later, when asked, follow the serial cloud lab procedure, save real evidence and update this specific `.md` file only after actual execution.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Real stopwatch on a real practice track | Real `127.0.0.1` HTTP target + monotonic per-request timings | Measures actual local request latency, statuses and errors instead of estimating. |Invented performance numbers or a mock that never exercises HTTP/DB code. |
| Hurdles that actually stand up | SQLite WAL DB, transactions, constraints, indexes and outbox table | Real writes, rollbacks, unique SKU conflicts, keyset pagination and atomic outbox rows. | A load test that only tests in-memory dictionaries cannot reveal DB/index/transaction issues. |
| Different drills: sprint, relay, endurance | `smoke`, `crud`, `stress`, `soak` profiles | Exercises functional path, concurrent CRUD cycles, time-boxed high-concurrency mix and sustained lower-concurrency mix. | One happy-path test hides concurrency, tail-latency or pipeline problems. |
| Scoreboard records raw times and errors | Percentile/throughput/error evidence JSON and summary | Reports measured p50/p95/p99, total requests, errors, status counts and final outbox stats. | Claims without raw evidence cannot be audited or compared. |
| Practice track is not the borrowed stadium | Local loopback SQLite is not PostgreSQL/DynamoDB/Kafka/cloud | Keeps local validation honest and labels cloud lab procedures NOT EXECUTED. | Claiming production/cloud performance from a loopback lab. |
| Locker-room capacity formula | Hikari pool budget calculator | Budgets admin/safety-margin connections and checks oversubscription from explicit inputs. | Pool exhaustion or database connection storm. |
| Storage-lane and queue-distance planning | DynamoDB RCU/WCU/GSI/hot-partition calculator + Kafka/outbox review | Makes read/write units, GSI amplification and hot-key risk visible as assumptions; documents real Kafka lab. | Surprise throttling, hot partition or hidden outbox lag. |
| Fire drill stop rule and signed cleanup | Lab thresholds, cloud stop thresholds, approval and typed teardown | Stops on error/budget breach, requires explicit cloud approval and never claims zero cost. | Runaway spend or orphaned cloud resources. |
| Only the schoolyard rehearsal happened today | Local validation executed; cloud/paid labs `NOT EXECUTED` | Keeps evidence truthful and preserves future serial execution path. | Fake cloud evidence or skipped approval gates. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---:|---|---|---|
| 1 | Read `README.md`, `config/lab_profiles.json`, `fixtures/capacity_review.json`, `schema.py` and this document. | Establishes real local target scope, profile limits, lab-only thresholds and honest non-cloud boundaries. | Config lists `smoke/crud/stress/soak` and validation overrides; fixture says `NOT A CLOUD BENCHMARK` and `cloud_actions: NOT EXECUTED`. |
| 2 | From workspace root run `bash 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run-local-validation.sh`. | One reproducible gate runs syntax, scanner, tests, real local profiles, query plans, capacity calculations, secret scan and doc/map validation. | Exit `0`; 8 stages print pass; 12 tests OK; 4 real profiles pass with 0 errors; 7/7 plans pass; temp DB cleaned. |
| 3 | Run `python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run_load_lab.py --profile smoke`. | Starts real loopback target with temp DB and executes health/CRUD/order/outbox smoke path. | JSON summary shows 12 requests, 0 errors, `slo_passed: true`, final outbox stats; target exits and DB removed. |
| 4 | Run `python3 .../scripts/run_load_lab.py --validation --output /tmp/perf55-validation.json`. | Runs bounded validations for all four profiles and preserves actual JSON evidence for inspection. | Evidence includes actual requests, throughput, p50/p95/p99, per-operation stats, status counts, target DB size and `cloud_actions: NOT EXECUTED`. |
| 5 | Run `python3 .../scripts/run_load_lab.py --all --output /tmp/perf55-full.json` (optional longer local run). | Runs the full configured local lab profiles (stress 10s x16, soak 15s x4) for more local stability evidence. | Actual longer local evidence saved only locally; numbers still loopback-only and not production claims. |
| 6 | Run `python3 .../scripts/analyze_query_plans.py`. | Verifies real SQLite `EXPLAIN QUERY PLAN` for hot get/list/line/outbox queries. | `queries_checked: 7`, `queries_passed: 7`, every plan uses index/primary key, no unexpected full scan. |
| 7 | Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s .../tests -p 'test_*.py' -v`. | Exercises capacity math, schema constraints/plans, percentile/stats, fixture honesty and real loopback integration. | 12 tests OK; integration starts/stops real local server and uses temp DB only. |
| 8 | Inspect `final_outbox_stats` in evidence; verify `outbox_pending` remains bounded and `consumer_projected` tracks `outbox_published`. | Shows local transactional outbox/drain pipeline is functioning and gives a local lag proxy. | Pending/published/projected counts present; no claim of Kafka lag or exactly-once. |
| 9 | Run `python3 .../scripts/scan_project.py` and `verify_reference_55.py`. | Confirms no secrets/DB residue/markers/suppressions and exact doc/map invariants. | Scanner clean; validator 15/15 sections + 10 Mermaid + map row `55`/pointer `56` + table widths 0 errors. |
| 10 | Render 10 Mermaid diagrams with `/opt/homebrew/bin/mmdc` to a temp folder and remove temp output. | Proves diagrams are valid high-contrast Mermaid. | 10/10 rendered; no temp files remain in repo. |
| 11 | **Cloud/paid lab only, NOT EXECUTED:** confirm reference 44/45/46/52 gates and record human approval for AWS account/region/environment, budget/expiry, synthetic data, load-generator source, load bounds, stop thresholds and teardown owner. | Prevents unapproved spend, shared-environment impact and production data exposure. | Approval record exists; otherwise stop before any cloud load. |
| 12 | **Cloud/paid lab only, NOT EXECUTED:** run PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)`/Hikari review, approved cloud CRUD/keyset/order/outbox stress/soak, DynamoDB capacity/GSI/hot-partition review and Kafka throughput/outbox lag review; stop on breach; capture real metrics. | Produces actual cloud evidence instead of extrapolating loopback numbers. | Results recorded in this doc only after real execution; no invented numbers or cloud claims. |
| 13 | **Cloud/paid lab only, NOT EXECUTED:** roll back/destroy only reviewed disposable resources with typed teardown approval; run residual/cost check and record billing lag. | Prevents leftover charges and documents residual risk honestly. | Real teardown/residual evidence exists; **zero cost never claimed**. |

### Verification and validation checklist (executed locally/real-loopback for reference 55)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
python3 --version
bash 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run-local-validation.sh
python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run_load_lab.py --validation --output /tmp/perf55-validation.json
python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/analyze_query_plans.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/performance-load/tests -p 'test_*.py' -v
python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/verify_reference_55.py
```

**Honest status:** executed locally with Python `3.12.12`, SQLite `3.54.1` on this host, loopback `127.0.0.1` ephemeral port, real local SQLite-WAL target and temporary disposable DB. **NO AWS/Azure/GCP credentials, cloud CLI, Docker daemon, PostgreSQL, DynamoDB, Kafka, external network or cloud resource was used; cloud load tests and paid lab steps are NOT EXECUTED.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 55.1 — Real local performance lab architecture from config to measured evidence

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
L1["1. lab_profiles.json selects smoke, crud, stress or soak<br/>validation overrides bounded for offline gate"]:::step
    L2["2. run_load_lab.py starts target subprocess on 127.0.0.1<br/>ephemeral port and temporary disposable SQLite DB"]:::security
    L3["3. Performance_load.target uses ThreadingHTTPServer<br/>bounded SQLite connection pool and WAL database"]:::data
    L4["4. Harness creates persistent per-worker HTTP connections<br/>sends real CRUD, order, keyset list and outbox drain requests"]:::step
    L5["5. Target persists products, orders, order_lines, outbox_events<br/>and consumer_projection in one real SQLite DB"]:::data
    L6["6. Harness records per-request monotonic latency, status and errors<br/>nearest-rank p50/p95/p99, throughput, error rate"]:::verify
    L7["7. Lab SLO checks thresholds from profile<br/>lab acceptance only; not production SLO claim"]:::verify
    L8["8. run_load_lab.py queries final outbox stats and DB size<br/>writes optional JSON evidence and prints summary"]:::step
    L9["9. Target stops and temp DB/evidence directory is removed<br/>no external network or cloud API is used"]:::warn
    L10["10. Cloud load/PostgreSQL/DynamoDB/Kafka labs are documented only<br/>all cloud actions NOT EXECUTED"]:::warn
    L1 --> L2 --> L3
    L3 --> L4
    L4 --> L5
    L4 --> L6 --> L7
    L5 --> L8
    L6 --> L8
    L8 --> L9
    L9 --> L10
```

### Diagram 55.2 — Local data model and transactional CRUD boundaries

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
D1["1. products table: id primary key, unique sku, price_cents, status, version<br/>indexes on status+id and created_at+id"]:::data
    D2["2. orders table: id primary key, customer_id, status, total_cents, version<br/>indexes on status+id and customer_id+id"]:::data
    D3["3. order_lines table: id primary key, order_id FK, product_id, quantity, unit_price_cents<br/>index on order_id"]:::data
    D4["4. outbox_events table: id primary key, unique event_id, aggregate, event_type, payload, status<br/>index on status+id"]:::data
    D5["5. consumer_projection table: event_id primary key, aggregate_id, event_type, processed_at"]:::data
    D6["6. POST v1 products inserts product and ProductCreated outbox in one transaction<br/>duplicate sku returns 409 and rollback"]:::security
    D7["7. PATCH and DELETE products use BEGIN IMMEDIATE and version increment<br/>writes ProductUpdated or ProductDeleted outbox event"]:::security
    D8["8. POST v1 orders validates active products and inserts order, lines, OrderCreated<br/>all inside one BEGIN IMMEDIATE transaction"]:::security
    D9["9. Keyset lists order by id DESC and use cursor id with limit+1 has_more<br/>no OFFSET pagination for hot read paths"]:::verify
    D10["10. SQLite local schema is a lab model, not Java service schema parity<br/>PostgreSQL/DynamoDB schema review remains separate"]:::warn
    D1 --> D6 --> D7
    D2 --> D8
    D3 --> D8
    D4 --> D6
    D4 --> D7
    D4 --> D8
    D5 --> D4
    D1 --> D9
    D2 --> D9
    D9 --> D10
```

### Diagram 55.3 — Keyset pagination and real SQLite query-plan verification

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
Q1["1. Client sends GET products with limit and optional cursor id<br/>limit is bounded 1-100, cursor positive integer"]:::step
    Q2["2. SQL uses WHERE status ACTIVE and id less than cursor<br/>ORDER BY id DESC LIMIT limit plus one"]:::data
    Q3["3. Planner chooses idx_products_status_id or primary key<br/>EXPLAIN QUERY PLAN checked by analyze_query_plans.py"]:::verify
    Q4["4. Orders list filters status and cursor id similarly<br/>index idx_orders_status_id supports keyset page"]:::data
    Q5["5. Line lookup uses idx_order_lines_order_id<br/>outbox claim uses idx_outbox_status_id"]:::data
    Q6["6. Outbox count uses covering index idx_outbox_status_id<br/>no unexpected full table scan allowed by checker"]:::verify
    Q7["7. Hot query report asserts uses_index_or_primary_key true<br/>and unexpected_full_scan false for seven queries"]:::verify
    Q8["8. Real SQLite evidence only; PostgreSQL row volumes and plans differ<br/>run EXPLAIN (ANALYZE, BUFFERS) in approved lab before claims"]:::warn
    Q1 --> Q2 --> Q3 --> Q7
    Q1 --> Q4 --> Q7
    Q5 --> Q7
    Q6 --> Q7
    Q7 --> Q8
```

### Diagram 55.4 — Transactional outbox and drain pipeline in the local target

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
O1["1. Product or order mutation writes business rows and outbox event<br/>same SQLite transaction ensures local atomicity"]:::security
    O2["2. Outbox row starts PENDING with unique event_id and JSON payload<br/>created_at and attempts recorded"]:::data
    O3["3. POST v1 outbox drain claims pending batch ordered by id<br/>limit bounded 1-500 inside BEGIN IMMEDIATE"]:::step
    O4["4. Each claimed event updates status PUBLISHED and increments attempts<br/>published_at timestamp recorded"]:::data
    O5["5. Consumer projection inserts event_id OR IGNORE<br/>duplicate processing is idempotent locally"]:::verify
    O6["6. Drain response reports drained count and remaining pending count<br/>GET outbox stats reports pending/published/projected counts"]:::step
    O7["7. Harness measures outbox lag proxy from final pending count<br/>actual lag in milliseconds needs Kafka and timestamps"]:::warn
    O8["8. Local SQLite drain is not Kafka broker, partitions or exactly-once<br/>Kafka throughput/outbox lag lab NOT EXECUTED"]:::warn
    O1 --> O2 --> O3 --> O4 --> O5 --> O6 --> O7 --> O8
```

### Diagram 55.5 — Load profiles and bounded validation scaling

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
P1["1. smoke: one worker runs health, CRUD, order, drain, stats<br/>12 measured requests in validation run"]:::step
    P2["2. crud: workers run create, get, update, list, order, get, list, drain, delete<br/>validation 4 workers x 2 cycles; full profile 8 x 10"]:::data
    P3["3. stress: mixed duration workload with shared setup products and orders<br/>validation 8 workers x 2 seconds; full 16 x 10 seconds"]:::data
    P4["4. soak: lower-concurrency sustained mixed workload for stability evidence<br/>validation 4 workers x 2 seconds; full 4 x 15 seconds"]:::data
    P5["5. Validation overrides are read from config validation block<br/>mode reported as validation-scaled in evidence"]:::verify
    P6["6. Each profile records actual total_requests, errors, throughput, p50/p95/p99<br/>and per-operation breakdown"]:::verify
    P7["7. Lab threshold max_p95_ms 5000 and max_error_rate 0.0 for this local gate<br/>thresholds are acceptance checks, not production SLO promises"]:::warn
    P8["8. Cloud load generator and full cloud profiles remain NOT EXECUTED<br/>requires recorded approval, budget, stop thresholds and teardown"]:::warn
    P1 --> P6
    P2 --> P6
    P3 --> P6
    P4 --> P6
    P5 --> P6 --> P7 --> P8
```

### Diagram 55.6 — Measured latency, throughput, error rate and lab SLO evidence math

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
M1["1. Each request starts perf_counter before HTTP call<br/>elapsed_ms is actual local client-observed latency"]:::step
    M2["2. Unexpected HTTP status or transport error records error sample<br/>status counts and per-operation counts retained"]:::security
    M3["3. Sorted latencies use nearest-rank percentile function<br/>p50 rank ceil(0.50*n)-1; p95 rank ceil(0.95*n)-1"]:::verify
    M4["4. p99 and max report tail latency; all latencies included with no invented samples"]:::data
    M5["5. throughput_rps equals total_requests divided by measured elapsed seconds<br/>elapsed measured around real work, not wall-clock estimate"]:::verify
    M6["6. error_rate equals errors divided by total requests; zero total implies fail"]:::security
    M7["7. status_counts distinguish 200/201/404/409 and network_error<br/>operation breakdown shows count/errors/p50/p95/p99/max"]:::data
    M8["8. Lab SLO passes only when requests exist, errors zero, error rate and p95 meet profile"]:::verify
    M9["9. Evidence note says lab acceptance thresholds only, not production SLO<br/>no cloud or production capacity claim"]:::warn
    M1 --> M2 --> M3 --> M4 --> M6
    M1 --> M5
    M6 --> M7 --> M8 --> M9
```

### Diagram 55.7 — Hikari pool sizing budget from explicit database assumptions

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
H1["1. Inputs: database max_connections, reserved admin, safety margin ratio<br/>service count and per-service minimum idle"]:::step
    H2["2. Reserve admin connections and ceil(max_connections times safety margin)<br/>calculate usable connections remaining"]:::security
    H3["3. Divide usable connections across services using integer floor<br/>per_service_max_pool is bounded candidate maximumPoolSize"]:::data
    H4["4. Feasibility requires per-service pool greater or equal minimum idle<br/>and usable connections greater than zero"]:::verify
    H5["5. Example fixture assumes 100 max, 5 admin, 20 percent margin, 8 services<br/>margin 20, usable 75, per-service pool 9, feasible true"]:::data
    H6["6. Infeasible example returns explicit warning to raise tier/reduce services<br/>never silently oversubscribe database"]:::warn
    H7["7. Real database tier max_connections and measured Hikari usage must be verified<br/>no production pool size is invented from this calculator"]:::warn
    H8["8. Cloud PostgreSQL/Hikari verification is NOT EXECUTED"]:::warn
    H1 --> H2 --> H3 --> H4 --> H5 --> H7 --> H8
    H4 --> H6 --> H7
```

### Diagram 55.8 — DynamoDB capacity, GSI projection and hot-partition review

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
Y1["1. Explicit inputs: item size, reads per second, writes per second, consistency<br/>GSI count, projection multiplier, target utilization, partition cardinality"]:::step
    Y2["2. Read blocks ceil(item_bytes/4096); write blocks ceil(item_bytes/1024)<br/>strong read multiplier 1.0, eventual read multiplier 0.5"]:::data
    Y3["3. Estimated RCU equals read_blocks times consistency times reads per second"]:::data
    Y4["4. Estimated WCU includes base write plus each GSI projection amplification<br/>write_amplification equals 1 + gsi_count times multiplier"]:::data
    Y5["5. Provisioned capacity divides estimate by target utilization and ceil<br/>fixture estimates 500 RCU and 1200 WCU, provisioned 715 and 1715"]:::verify
    Y6["6. Partition-key cardinality below 100 flags hot_partition_risk true<br/>can concentrate traffic even when table capacity looks sufficient"]:::warn
    Y7["7. Planning estimates only; no DynamoDB call, throttle measurement or cost quote<br/>verify on-demand/provisioned/GSI/hot keys in approved AWS lab"]:::warn
    Y8["8. Cloud DynamoDB capacity/GSI/hot-partition load lab NOT EXECUTED"]:::warn
    Y1 --> Y2 --> Y3 --> Y5
    Y2 --> Y4 --> Y5
    Y1 --> Y6
    Y5 --> Y7
    Y6 --> Y7 --> Y8
```

### Diagram 55.9 — Offline validation gate stages and evidence checks

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
V1["1. Compile Python syntax, bash -n runner, parse JSON config/fixtures"]:::step
    V2["2. Package scanner checks secrets, DB/state residue, markers and suppressions"]:::security
    V3["3. Unittest suite runs 12 offline and real-loopback tests"]:::verify
    V4["4. Real loopback target runs validation-scaled smoke/crud/stress/soak profiles"]:::step
    V5["5. Evidence assertions check requests positive, errors zero and lab SLO passed"]:::verify
    V6["6. Query plans check seven hot SQLite queries use indexes and no full scan"]:::verify
    V7["7. Capacity fixture computes Hikari feasibility and DynamoDB estimates"]:::data
    V8["8. Existing secret-scan gate and reference 55 documentation/map validator run"]:::verify
    V9["9. Temp DB, temp evidence and target process are cleaned up"]:::security
    V10["10. Cloud actions remain NOT EXECUTED; no cloud resource or cost created"]:::warn
    V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7 --> V8 --> V9 --> V10
```

### Diagram 55.10 — Documented cloud/paid performance lab serial sequence and update protocol

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Human approval: AWS account, region, environment, budget, expiry and teardown owner"]:::security
    C2["2. Record synthetic-only data, approved load-generator source, load bounds and stop thresholds"]:::security
    C3["3. Verify reference 44 and 45 and 46 and 52 runtime/budget/teardown gates before any load"]:::step
    C4["4. Run approved PostgreSQL EXPLAIN (ANALYZE, BUFFERS) and Hikari pool verification"]:::step
    C5["5. Run bounded cloud CRUD/keyset/order/outbox/backpressure profiles with synthetic data"]:::data
    C6["6. Run approved DynamoDB capacity/GSI/hot-partition and Kafka throughput/outbox lag review"]:::data
    C7["7. Stop immediately on budget or error threshold breach; capture real metrics and logs"]:::warn
    C8["8. Update reference 55 and map row 55 only after real execution output exists"]:::verify
    C9["9. Roll back/destroy only reviewed disposable resources with typed teardown approval"]:::security
    C10["10. Residual/cost check reports billing lag and never claims zero cost"]:::warn
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8 --> C9 --> C10
```


## Component-by-component comparison

### Workload and performance capability matrix

| Capability / requirement | Local real lab implementation | What was actually measured/verified | Cloud/paid lab non-equivalence | Cloud status |
|---|---|---|---|---|
| High-throughput CRUD | Real loopback HTTP target + SQLite WAL + persistent HTTP workers; products create/get/update/delete/list and orders create/get/list | Real concurrent `crud`/`stress`/`soak` requests with measured p50/p95/p99, throughput, errors, statuses | Localhost SQLite not PostgreSQL/Java services/TLS/network; real cloud load requires approved generator and runtime | **NOT EXECUTED** |
| Keyset pagination | `limit` 1-100 + integer cursor `id < cursor ORDER BY id DESC LIMIT limit+1`; indexes on status+id/customer+id | Real hot-query `EXPLAIN QUERY PLAN` uses `idx_products_status_id`, `idx_orders_status_id`; paging exercised in load profiles | SQLite row-value/id plans are not PostgreSQL query plans; verify `EXPLAIN (ANALYZE, BUFFERS)` and row volumes in approved lab | **NOT EXECUTED** |
| Transactional outbox/event pipeline | Product/order writes insert outbox rows in same SQLite `BEGIN IMMEDIATE` transaction; drain marks PUBLISHED and inserts idempotent consumer projection | Real smoke/crud/mixed runs drain outbox; final stats show pending/published/projected; local lag proxy only | Not Kafka, not application relays/consumers, no partitions/replication/offset/DLQ/replay/exactly-once; Kafka throughput/outbox lag review documented only | **NOT EXECUTED** |
| Query-plan/index review | Real SQLite `EXPLAIN QUERY PLAN` via `analyze_query_plans.py` for 7 hot queries | 7/7 use index/primary key; no unexpected full scan | PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)`/Autovacuum/bloat/cache/index selectivity not tested; SQLite plan not transferable | **NOT EXECUTED** |
| Hikari pool sizing | `calculate_hikari_pool` budget formula + fixture assumptions; bounded SQLite connection pool exercised locally | Fixture feasible: max 100, admin 5, margin 20, usable 75, per-service pool 9 for 8 services; infeasible/min-idle edge tests | Real HikariCP Java config, database `max_connections`, connection timeouts/leaks, pool contention across services not measured; calculator not production pool proof | **NOT EXECUTED** |
| DynamoDB capacity/GSI/hot partition | `calculate_dynamodb_capacity` formulas + fixture assumptions | Fixture: item 2048B, 500 reads/s, 200 writes/s, 2 GSIs, 70% utilization => estimated 500 RCU/1200 WCU, provisioned 715/1715, hot risk true for cardinality 50 | No DynamoDB table/GSI/on-demand or provisioned mode/throttling/hot-key measurement; estimates are not capacity guarantees or cost quotes | **NOT EXECUTED** |
| Kafka throughput/outbox lag | Local SQLite outbox drain/projection only; README/doc document real Kafka measurement plan | Local pending/published/projected counts and throughput from real loopback target | Kafka broker/partitions/replication/ISR/producer acks/idempotence/consumer lag/DLQ/replay not executed; Kafka/Docker unavailable/unused in this local run | **NOT EXECUTED** |
| Latency/error/SLO evidence | Harness records actual per-request latency, nearest-rank percentiles, throughput, error rate, operation/status breakdown | Local validation-scaled profiles passed lab thresholds with 0 errors; actual run evidence in `Local validation evidence` | Lab thresholds not production SLO; no TLS/WAF/ALB/API GW/cloud network/CPU limits/autoscaling/failover/load generator/cloud dashboards; no cloud SLO evidence | **NOT EXECUTED** |
| Failure/stop/cleanup safety | Temp DB/evidence cleanup; local target stop; malformed/duplicate request tests; no external network | Tests verify invalid/duplicate requests return 400/404/409; runner removes temp root and stops target; no DB residue | No cloud stop-threshold automation, budget alarm/stop, production data guard, approved load-generator isolation or cloud teardown/residual executed | **NOT EXECUTED** |

### Query-plan and index inventory (real local SQLite evidence)

| Hot query | SQL pattern | Index/plan proven by `EXPLAIN QUERY PLAN` | Purpose / limitation |
|---|---|---|---|
| `get_product_by_id` | `WHERE id = ?` | `SEARCH products USING INTEGER PRIMARY KEY (rowid=?)` | Point read by PK; local SQLite only. |
| `list_products_by_status_id_keyset` | `WHERE status = ? AND id < ? ORDER BY id DESC LIMIT ?` | `SEARCH products USING INDEX idx_products_status_id (status=? AND id<?)` | Keyset product page; PostgreSQL equivalent needs composite/partial index and real plan. |
| `get_order_by_id` | `WHERE id = ?` | `SEARCH orders USING INTEGER PRIMARY KEY (rowid=?)` | Point read by PK. |
| `list_orders_by_status_id_keyset` | `WHERE status = ? AND id < ? ORDER BY id DESC LIMIT ?` | `SEARCH orders USING INDEX idx_orders_status_id (status=? AND id<?)` | Keyset order page; no OFFSET. |
| `list_order_lines_by_order_id` | `WHERE order_id = ? ORDER BY id` | `SEARCH order_lines USING INDEX idx_order_lines_order_id (order_id=?)` | Line lookup; FK/index present. |
| `claim_pending_outbox_batch` | `WHERE status = ? ORDER BY id LIMIT ?` | `SEARCH outbox_events USING INDEX idx_outbox_status_id (status=?)` | Pending batch ordering; local relay model only. |
| `count_outbox_by_status` | `SELECT COUNT(*) WHERE status = ?` | `SEARCH outbox_events USING COVERING INDEX idx_outbox_status_id (status=?)` | Pending/status count; local lag proxy. |

### Hikari, DynamoDB, Kafka and SLO review decisions

| Decision / review area | Explicit local choice / formula | Pros | Cons / cost / operational impact | Rollback / teardown / warning |
|---|---|---|---|---|
| Hikari connection budget | Reserve admin connections plus `ceil(max_connections * safety_margin_ratio)`; divide usable connections across services; check per-service minimum idle | Prevents assuming all DB connections belong to one service; catches oversubscription early | Too-small pool adds queueing/timeouts; too-large pool exhausts DB; real DB tier/quota and service count needed | Re-run calculator with approved tier; do not hardcode fixture values; no cloud change executed. |
| DynamoDB RCU/WCU/GSI estimate | 4 KiB read blocks, 1 KiB write blocks, consistency multiplier, `1 + gsi_count * projection_multiplier` write amplification, divide by target utilization; flag low cardinality | Makes GSI write amplification and hot-key risk visible before paid lab | Estimates depend on actual average/max item size, access skew, projections, on-demand/provisioned mode and retries; not a cost quote | Review in approved AWS lab; use on-demand or reviewed provisioned capacity plus backpressure test; destroy/residual check; never claim zero cost. |
| Keyset pagination | Cursor by last id with `id < cursor` and `ORDER BY id DESC LIMIT limit+1`; indexes on status/id | Stable page size, avoids OFFSET scan cost; harness exercises list calls | Cursor semantics must handle deletions/duplicates by chosen key; composite time+id keyset may be required when sorting by timestamp; real query plan needed | Add index migration in approved schema change; verify `EXPLAIN (ANALYZE, BUFFERS)`; rollback with reviewed migration. |
| Outbox/local event pipeline | Same-transaction outbox insert, pending batch drain, idempotent consumer projection insert | Real local atomicity/idempotency; measurable pending/published/projected counts | SQLite serializes writes; not Kafka, no partitions/replication/offset/consumer-group lag/DLQ/replay/exactly-once | Real Kafka relay/consumer lab documented only; verify metrics/lag and DLQ; teardown broker resources with approval. |
| Lab SLO/acceptance thresholds | Config `max_p95_ms` 5000 and `max_error_rate` 0.0; evidence reports actual values and `passed` per profile | Fail-fast local safety check; thresholds visible in config | Not production SLO; local loopback p95 says nothing about TLS/WAF/ALB/cloud DB/network/CPU limits | Adjust only with documented local lab rationale; cloud SLOs need approved real measurements and dashboards. |
| Cloud load test / paid lab | Documented approval gate, reference 44/45/46/52 prerequisites, bounded generator, stop thresholds, teardown/residual | Safer path to real evidence later | Cloud load can create real cost, quotas, alarms/incidents; requires synthetic data and owner | All cloud/paid lab steps are **NOT EXECUTED**; typed teardown approval required; billing lag and zero cost caveat. |

### Serial cloud/paid lab and future documentation-update protocol (NOT EXECUTED)

| Serial step | Exact action to take when human later approves | Gate/verification before moving on | Documentation action after real execution | Current status |
|---:|---|---|---|---|
| 1 | Record human approval: AWS account/region/environment, budget/expiry, approved load-generator source, synthetic-only data, load bounds, stop thresholds, named owners and teardown approver; confirm reference 44/45/46/52 gates as relevant. | Written approval exists outside Git secrets; no production data or shared endpoints; budget/alarms/teardown owner recorded. | Record approval reference/date and redacted target/budget assumptions. | **NOT EXECUTED** |
| 2 | Verify approved runtime/budget/alarm/teardown state for references 45/46 and chosen services (PostgreSQL/Hikari, DynamoDB, Kafka/Confluent, ECS/ALB/edge); confirm limits/autoscaling bounds and load generator allowlist. | Runtime is approved, reachable by approved path and protected by stop thresholds; no unapproved services enabled. | Record actual environment/limits/approval evidence; do not record secrets. | **NOT EXECUTED** |
| 3 | Run PostgreSQL `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`/index review at approved lab volume and verify Hikari `maximumPoolSize`/`minimumIdle`/timeouts/pool usage against the actual DB tier. | No unexpected sequential scans on hot paths, no pool exhaustion/leaks, real row-volume/plan captured. | Record measured PostgreSQL plans and Hikari usage; update doc 55 evidence only after real run. | **NOT EXECUTED** |
| 4 | Run bounded approved cloud CRUD/keyset pagination/order/outbox stress/soak profiles with synthetic data from approved generator; capture real p50/p95/p99, throughput, errors, status/backpressure and stop-on-breach behavior. | Stop thresholds and budget alarms active; load stays within approved ceiling; all evidence tied to environment/commit; no production data. | Record actual latency/error/throughput/SLO evidence and deviations. | **NOT EXECUTED** |
| 5 | Run approved DynamoDB capacity/GSI/hot-partition load review and Kafka throughput/outbox lag/replay/DLQ review with real service metrics; verify on-demand/provisioned/GSI costs and partition skew. | No unhandled throttle/backpressure; lag/rebuild/DLQ behavior understood; stop thresholds honored; no hidden cost blowout. | Record actual RCU/WCU/throttle/GSI/hot-key and Kafka lag/DLQ evidence; update doc only with real output. | **NOT EXECUTED** |
| 6 | Roll back/destroy only reviewed disposable resources with typed teardown confirmation; preserve state/evidence; run residual/cost check and record billing lag. | Reviewed destroy/rollback, independent residual report, no orphaned resources; **zero cost never claimed**. | Record real teardown/residual and remaining manual/billing items; update map row 55 status truthfully. | **NOT EXECUTED** |

**Rule for this document:** while any row above is `NOT EXECUTED`, this file and map must say `NOT EXECUTED`. Only after real output exists may the specific evidence move to executed, with command/output digest and discoverable deviations. Do not rewrite earlier references `01`–`54` or optional `51A`.

## Complete file contents

### Complete file tree with status markers

```text
04_APPLICATION/ecommerce-platform/platform/performance-load/                         # Real local performance/load lab (reference 55)
├── .gitignore                         # NEW (ref 55) Python cache and disposable DB ignore
├── README.md                          # NEW (ref 55) local lab, cloud-only NOT EXECUTED procedure
├── config/
│   └── lab_profiles.json              # NEW (ref 55) smoke/crud/stress/soak + validation overrides
├── fixtures/
│   └── capacity_review.json           # NEW (ref 55) explicit Hikari/DynamoDB assumption fixture
├── scripts/
│   ├── analyze_query_plans.py         # NEW (ref 55) real SQLite EXPLAIN QUERY PLAN checks
│   ├── run_load_lab.py                # NEW (ref 55) target lifecycle + measured evidence JSON
│   ├── run-local-validation.sh        # NEW (ref 55) 8-stage local validation gate
│   ├── scan_project.py                # NEW (ref 55) secret/DB/state/marker scanner
│   └── verify_reference_55.py         # NEW (ref 55) exact doc/Mermaid/lab/map validator
├── src/
│   └── performance_load/
│       ├── __init__.py                # NEW (ref 55) package documentation/exports
│       ├── capacity.py                # NEW (ref 55) Hikari + DynamoDB review calculators
│       ├── harness.py                 # NEW (ref 55) real concurrent HTTP load harness
│       ├── schema.py                  # NEW (ref 55) SQLite WAL schema/indexes/query plans
│       └── target.py                  # NEW (ref 55) real 127.0.0.1 CRUD/outbox HTTP target
└── tests/
    └── test_performance_load.py       # NEW (ref 55) 12 offline + real-loopback tests

04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md
                                        # UPDATED (tracker only in this turn; status/progress/queue/log/pointer)
04_APPLICATION/ecommerce-platform/docs/55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md
                                        # NEW (this complete reference; not self-listed as a File section)
```

### Complete file-purpose table

| # | Status | Workspace-relative full path | Application-relative path (where under app repo) | Purpose |
|---:|---|---|---|---|
| 1 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/.gitignore` | `platform/performance-load/.gitignore` | Ignores local Python bytecode caches and disposable SQLite/DB files. |
| 2 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/README.md` | `platform/performance-load/README.md` | Package guide: real local target, profiles, query plans, Hikari/DynamoDB capacity review, honest limitations and cloud lab NOT EXECUTED procedure. |
| 3 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/config/lab_profiles.json` | `platform/performance-load/config/lab_profiles.json` | Profiles smoke/crud/stress/soak plus bounded validation overrides and lab-only p95/error thresholds. |
| 4 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/fixtures/capacity_review.json` | `platform/performance-load/fixtures/capacity_review.json` | Explicit Hikari/DynamoDB review assumptions marked local calculation only/not a cloud benchmark with cloud_actions NOT EXECUTED. |
| 5 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/analyze_query_plans.py` | `platform/performance-load/scripts/analyze_query_plans.py` | Runs real SQLite EXPLAIN QUERY PLAN checks on hot queries and emits local JSON evidence. |
| 6 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run_load_lab.py` | `platform/performance-load/scripts/run_load_lab.py` | Starts/stops the real loopback target with a temporary disposable SQLite DB, runs profiles, records measured evidence and cleans temp files. |
| 7 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run-local-validation.sh` | `platform/performance-load/scripts/run-local-validation.sh` | Eight-stage local validation gate: syntax/JSON, scan, tests, real validation-scaled profiles, query plans, capacity calculations, secret scan and reference validator. |
| 8 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/scan_project.py` | `platform/performance-load/scripts/scan_project.py` | Offline secret/marker/suppression/DB/state residue scanner for the performance-load package. |
| 9 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/verify_reference_55.py` | `platform/performance-load/scripts/verify_reference_55.py` | Offline validator for exact doc sections, headings/disclosures, 10 Mermaid diagrams, config/fixture/lab guardrails, DB/cache hygiene and map row/pointer invariants. |
| 10 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/__init__.py` | `platform/performance-load/src/performance_load/__init__.py` | Package exports/documentation for the local performance-load modules. |
| 11 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/capacity.py` | `platform/performance-load/src/performance_load/capacity.py` | Explicit Hikari pool budget and DynamoDB RCU/WCU/GSI/hot-partition calculators with validation and bounded assumptions. |
| 12 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/harness.py` | `platform/performance-load/src/performance_load/harness.py` | Concurrent real HTTP load harness with per-request monotonic timing, nearest-rank percentiles, throughput/errors/status counts and lab SLO checks. |
| 13 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/schema.py` | `platform/performance-load/src/performance_load/schema.py` | SQLite WAL schema/indexes, foreign-key/busy-timeout pragmas and real EXPLAIN QUERY PLAN checks for seven hot queries. |
| 14 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/target.py` | `platform/performance-load/src/performance_load/target.py` | 127.0.0.1-only threaded HTTP CRUD/order/outbox target with bounded SQLite connection pool and real transactional outbox/consumer projection. |
| 15 | NEW | `04_APPLICATION/ecommerce-platform/platform/performance-load/tests/test_performance_load.py` | `platform/performance-load/tests/test_performance_load.py` | 12 offline/real-loopback tests: capacity formulas/validation, SQLite schema/plans, percentile/stats, fixture honesty and real HTTP smoke/crud/mixed scenarios. |
| 16 | UPDATED | `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | `docs/SERVICE_REFERENCE_MAP.md` | Tracker-only update: row `55` local/loopback validated/cloud lab NOT EXECUTED, status/progress/queue/log/evidence and pointer `56`; existing rows `01`–`54` and `51A` preserved. |

### File 1 — `04_APPLICATION/ecommerce-platform/platform/performance-load/.gitignore` — NEW (file 1 of 15 for reference 55)

Ignores local Python bytecode caches and disposable SQLite/DB files.

````text
# Python bytecode caches and disposable local load DBs stay local.
__pycache__/
*.pyc
*.pyo
*.sqlite
*.sqlite3
*.db
*.db-wal
*.db-shm
````

### File 2 — `04_APPLICATION/ecommerce-platform/platform/performance-load/README.md` — NEW (file 2 of 15 for reference 55)

Package guide: real local target, profiles, query plans, Hikari/DynamoDB capacity review, honest limitations and cloud lab NOT EXECUTED procedure.

````markdown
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
````

### File 3 — `04_APPLICATION/ecommerce-platform/platform/performance-load/config/lab_profiles.json` — NEW (file 3 of 15 for reference 55)

Profiles smoke/crud/stress/soak plus bounded validation overrides and lab-only p95/error thresholds.

````json
{
  "schema_version": 1,
  "reference": "55",
  "description": "Local loopback SQLite-WAL CRUD and outbox-pipeline load profiles; full profiles are for an approved local run, validation overrides are bounded and non-cloud.",
  "loopback_bind": "127.0.0.1",
  "profiles": {
    "smoke": {
      "type": "smoke",
      "description": "Single end-to-end functional check: health, CRUD, keyset list, order+outbox, drain, stats.",
      "max_p95_ms": 5000.0,
      "max_error_rate": 0.0
    },
    "crud": {
      "type": "crud",
      "description": "Concurrent create/get/update/list/order/get/list/drain/delete cycles per worker against real SQLite-WAL target.",
      "cycles_per_worker": 10,
      "concurrency": 8,
      "max_p95_ms": 5000.0,
      "max_error_rate": 0.0
    },
    "stress": {
      "type": "mixed_duration",
      "description": "Time-boxed high-concurrency mixed reads, writes, orders, keyset lists and outbox drains.",
      "duration_seconds": 10.0,
      "concurrency": 16,
      "max_p95_ms": 5000.0,
      "max_error_rate": 0.0
    },
    "soak": {
      "type": "mixed_duration",
      "description": "Time-boxed lower-concurrency sustained mixed workload for stability evidence.",
      "duration_seconds": 15.0,
      "concurrency": 4,
      "max_p95_ms": 5000.0,
      "max_error_rate": 0.0
    }
  },
  "validation": {
    "profiles": ["smoke", "crud", "stress", "soak"],
    "overrides": {
      "crud": {
        "cycles_per_worker": 2,
        "concurrency": 4
      },
      "stress": {
        "duration_seconds": 2.0,
        "concurrency": 8
      },
      "soak": {
        "duration_seconds": 2.0,
        "concurrency": 4
      }
    }
  }
}
````

### File 4 — `04_APPLICATION/ecommerce-platform/platform/performance-load/fixtures/capacity_review.json` — NEW (file 4 of 15 for reference 55)

Explicit Hikari/DynamoDB review assumptions marked local calculation only/not a cloud benchmark with cloud_actions NOT EXECUTED.

````json
{
  "schema_version": 1,
  "reference": "55",
  "status": "LOCAL CALCULATION ONLY - NOT A CLOUD BENCHMARK OR CAPACITY PURCHASE",
  "cloud_actions": "NOT EXECUTED",
  "assumptions": [
    "All inputs below are explicit lab review assumptions, not measured production or cloud values.",
    "Hikari pool sizing must be revisited with the selected database tier's real max_connections and measured per-service usage.",
    "DynamoDB RCU/WCU are planning estimates from item size and rates; confirm on-demand/provisioned mode, GSI projections and hot-key distribution in an approved AWS lab.",
    "Kafka/outbox throughput and lag must be measured separately with real Kafka and the application outbox relays; this local lab only measures the SQLite-WAL pipeline."
  ],
  "hikari_review": {
    "max_connections": 100,
    "reserved_admin_connections": 5,
    "safety_margin_ratio": 0.2,
    "service_count": 8,
    "per_service_min_idle": 2
  },
  "dynamodb_review": {
    "item_size_bytes": 2048,
    "reads_per_second": 500,
    "writes_per_second": 200,
    "strongly_consistent_reads": true,
    "gsi_count": 2,
    "gsi_projection_multiplier": 1.0,
    "target_utilization": 0.7,
    "partition_key_cardinality": 50
  },
  "slo_note": "Lab acceptance thresholds in config/lab_profiles.json are local test expectations only, not production SLO commitments."
}
````

### File 5 — `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/analyze_query_plans.py` — NEW (file 5 of 15 for reference 55)

Runs real SQLite EXPLAIN QUERY PLAN checks on hot queries and emits local JSON evidence.

````python
#!/usr/bin/env python3
"""Run real SQLite EXPLAIN QUERY PLAN checks for the load lab hot queries.

Creates a temporary SQLite WAL database (or uses --db) and verifies that hot
read/list/outbox queries use an index/primary key rather than an unexpected
full table scan. This is local SQLite evidence, not PostgreSQL/DynamoDB proof.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from performance_load.schema import apply_schema, configure_connection, query_plan_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify local SQLite query plans use indexes")
    parser.add_argument("--db", default="", help="Optional SQLite database path; default temporary disposable file")
    parser.add_argument("--output", default="", help="Optional JSON report path")
    args = parser.parse_args(argv)
    temp_root: Path | None = None
    if args.db:
        db_path = Path(args.db).resolve()
        db_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        temp_root = Path(tempfile.mkdtemp(prefix="ecom-perf55-plan-"))
        db_path = temp_root / "plan-check.sqlite3"
    connection: sqlite3.Connection | None = None
    try:
        connection = sqlite3.connect(str(db_path), isolation_level=None)
        configure_connection(connection)
        apply_schema(connection)
        report = query_plan_report(connection)
        passed = all(item["passed"] for item in report)
        payload = {
            "reference": "55",
            "local_only": True,
            "database_engine": "sqlite",
            "sqlite_version": sqlite3.sqlite_version,
            "platform": platform.platform(),
            "queries_checked": len(report),
            "queries_passed": sum(1 for item in report if item["passed"]),
            "overall_passed": passed,
            "plans": report,
            "note": "Local SQLite EXPLAIN QUERY PLAN evidence only; PostgreSQL EXPLAIN (ANALYZE, BUFFERS) and DynamoDB access review remain cloud/lab procedures.",
            "cloud_actions": "NOT EXECUTED",
        }
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if passed else 1
    finally:
        if connection is not None:
            connection.close()
        if temp_root is not None:
            shutil.rmtree(temp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 6 — `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run_load_lab.py` — NEW (file 6 of 15 for reference 55)

Starts/stops the real loopback target with a temporary disposable SQLite DB, runs profiles, records measured evidence and cleans temp files.

````python
#!/usr/bin/env python3
"""Run the real local loopback performance/load lab and write JSON evidence.

Starts the local SQLite-WAL HTTP target on an ephemeral 127.0.0.1 port, runs the
selected configured profiles (smoke/crud/stress/soak), records actual measured
latency/error/throughput evidence, stops the target and removes temp files.
No cloud credential, cloud API, Kafka, DynamoDB or external network is used.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from performance_load.harness import HttpClient, run_selected_profiles


def _load_config(path: Path) -> dict[str, Any]:
    config = json.loads(path.read_text(encoding="utf-8"))
    if config.get("schema_version") != 1 or config.get("reference") != "55":
        raise ValueError("profile config must declare schema_version 1 and reference 55")
    if not isinstance(config.get("profiles"), dict) or not config["profiles"]:
        raise ValueError("profile config must contain a non-empty profiles object")
    return config


def _start_target(db_path: Path, pool_size: int) -> tuple[subprocess.Popen[str], int]:
    environment = os.environ.copy()
    existing_pythonpath = environment.get("PYTHONPATH")
    environment["PYTHONPATH"] = (
        str(SRC_ROOT) if not existing_pythonpath else f"{SRC_ROOT}{os.pathsep}{existing_pythonpath}"
    )
    environment["PYTHONUNBUFFERED"] = "1"
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "performance_load.target",
            "--db",
            str(db_path),
            "--port",
            "0",
            "--pool-size",
            str(pool_size),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=environment,
    )
    line = process.stdout.readline() if process.stdout is not None else ""
    try:
        payload = json.loads(line)
    except json.JSONDecodeError as error:
        stderr = process.stderr.read() if process.stderr is not None else ""
        process.kill()
        raise RuntimeError(f"target did not report READY: {line!r}; stderr={stderr[-500:]}") from error
    if payload.get("status") != "READY" or payload.get("host") != "127.0.0.1":
        process.kill()
        raise RuntimeError(f"unexpected target readiness payload: {payload}")
    return process, int(payload["port"])


def _stop_target(process: subprocess.Popen[str]) -> None:
    if process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def _database_size_bytes(db_path: Path) -> int:
    total = 0
    for candidate in (db_path, Path(str(db_path) + "-wal"), Path(str(db_path) + "-shm")):
        if candidate.exists():
            total += candidate.stat().st_size
    return total


def _final_target_stats(host: str, port: int) -> dict[str, Any]:
    client = HttpClient(host, port)
    try:
        status, payload = client.request("GET", "/v1/outbox/stats")
        if status != 200:
            raise RuntimeError(f"final outbox stats returned status {status}")
        return payload
    finally:
        client.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run real local performance/load lab profiles")
    parser.add_argument("--config", default=str(PACKAGE_ROOT / "config" / "lab_profiles.json"))
    parser.add_argument("--validation", action="store_true", help="Run validation-scaled profiles from config.validation")
    parser.add_argument("--profile", action="append", default=[], help="Profile name to run (repeatable)")
    parser.add_argument("--all", action="store_true", help="Run all configured full profiles")
    parser.add_argument("--pool-size", type=int, default=8, help="Target SQLite connection-pool size")
    parser.add_argument("--db", default="", help="Optional existing/new SQLite DB path; default is a temporary disposable file")
    parser.add_argument("--output", default="", help="Optional JSON evidence output path")
    args = parser.parse_args(argv)

    config = _load_config(Path(args.config))
    if args.validation and (args.profile or args.all):
        print("--validation cannot be combined with --profile/--all", file=sys.stderr)
        return 2
    if args.validation:
        selected = None
    elif args.all:
        selected = None
    elif args.profile:
        selected = args.profile
    else:
        selected = ["smoke"]

    temp_root: Path | None = None
    if args.db:
        db_path = Path(args.db).resolve()
        db_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        temp_root = Path(tempfile.mkdtemp(prefix="ecom-perf55-"))
        db_path = temp_root / "load-lab.sqlite3"

    process: subprocess.Popen[str] | None = None
    try:
        process, port = _start_target(db_path, args.pool_size)
        run_result = run_selected_profiles(
            "127.0.0.1",
            port,
            config,
            validation=args.validation,
            only_profiles=selected if selected is not None else None,
        )
        final_stats = _final_target_stats("127.0.0.1", port)
        db_size = _database_size_bytes(db_path)
        evidence: dict[str, Any] = {
            "reference": "55",
            "mode": run_result["mode"],
            "local_only": True,
            "host": {
                "bind_host": "127.0.0.1",
                "platform": platform.platform(),
                "python_version": platform.python_version(),
                "sqlite_version": sqlite3.sqlite_version,
                "pool_size": args.pool_size,
            },
            "target": {
                "database_engine": "sqlite-wal",
                "database_role": "temporary disposable local database",
                "database_size_bytes": db_size,
            },
            "profiles": run_result["results"],
            "final_outbox_stats": final_stats,
            "overall_passed": run_result["overall_passed"],
            "cloud_actions": "NOT EXECUTED",
            "note": (
                "Measured from actual local loopback HTTP requests against the SQLite-WAL target; "
                "lab acceptance thresholds only, not production/cloud SLO or capacity claims."
            ),
        }
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(
            json.dumps(
                {
                    "mode": evidence["mode"],
                    "overall_passed": evidence["overall_passed"],
                    "profiles": [
                        {
                            "profile": item["profile"],
                            "total_requests": item["total_requests"],
                            "errors": item["errors"],
                            "throughput_rps": item["throughput_rps"],
                            "p50_ms": item["latency_ms"]["p50"],
                            "p95_ms": item["latency_ms"]["p95"],
                            "p99_ms": item["latency_ms"]["p99"],
                            "slo_passed": item["lab_slo"]["passed"],
                        }
                        for item in evidence["profiles"]
                    ],
                    "final_outbox_stats": final_stats,
                    "database_size_bytes": db_size,
                    "output": args.output or None,
                    "cloud_actions": "NOT EXECUTED",
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0 if evidence["overall_passed"] else 1
    finally:
        if process is not None:
            _stop_target(process)
        if temp_root is not None:
            shutil.rmtree(temp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 7 — `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run-local-validation.sh` — NEW (file 7 of 15 for reference 55)

Eight-stage local validation gate: syntax/JSON, scan, tests, real validation-scaled profiles, query plans, capacity calculations, secret scan and reference validator.

````bash
#!/usr/bin/env bash
# Offline/local-only validation for the reference 55 performance/load lab.
# Executes a real loopback 127.0.0.1 HTTP target with a temporary SQLite-WAL DB,
# bounded validation-scaled profiles, actual query-plan checks and capacity
# calculations. It never calls a cloud API, Kafka, DynamoDB or external network.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/perf55-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python sources, checking shell syntax and parsing JSON fixtures..."
python3 - "$PACKAGE_DIR" <<'PY'
from pathlib import Path
import json
import sys

package = Path(sys.argv[1])
files = sorted(path for path in package.rglob("*.py") if "__pycache__" not in path.parts)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
for json_path in (
    package / "config" / "lab_profiles.json",
    package / "fixtures" / "capacity_review.json",
):
    json.loads(json_path.read_text(encoding="utf-8"))
print(f"Python syntax compiled without bytecode writes for {len(files)} files; JSON fixtures parsed.")
PY
bash -n "$PACKAGE_DIR/scripts/run-local-validation.sh"

echo "[2/8] Scanning package for secrets, DB/state residue, markers and suppressions..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline unit and real-loopback integration tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Executing real loopback validation-scaled smoke/crud/stress/soak profiles..."
python3 "$PACKAGE_DIR/scripts/run_load_lab.py" --validation --output "$TMP_ROOT/load-evidence.json" > "$TMP_ROOT/load-summary.json"
python3 - "$TMP_ROOT/load-evidence.json" <<'PY'
from pathlib import Path
import json
import sys

evidence = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert evidence["reference"] == "55"
assert evidence["mode"] == "validation-scaled"
assert evidence["local_only"] is True
assert evidence["cloud_actions"] == "NOT EXECUTED"
assert evidence["host"]["bind_host"] == "127.0.0.1"
assert evidence["overall_passed"] is True
assert [item["profile"] for item in evidence["profiles"]] == ["smoke", "crud", "stress", "soak"]
for item in evidence["profiles"]:
    assert item["total_requests"] > 0, item["profile"]
    assert item["errors"] == 0, item["profile"]
    assert item["lab_slo"]["passed"] is True, item["profile"]
print("Measured validation profiles passed:")
for item in evidence["profiles"]:
    print(
        f"  {item['profile']}: requests={item['total_requests']} errors={item['errors']} "
        f"throughput_rps={item['throughput_rps']} p50_ms={item['latency_ms']['p50']} "
        f"p95_ms={item['latency_ms']['p95']} p99_ms={item['latency_ms']['p99']}"
    )
print("Final target outbox stats:", json.dumps(evidence["final_outbox_stats"], sort_keys=True))
PY

echo "[5/8] Verifying real SQLite EXPLAIN QUERY PLAN index use for hot queries..."
python3 "$PACKAGE_DIR/scripts/analyze_query_plans.py" --output "$TMP_ROOT/query-plans.json" > /dev/null
python3 - "$TMP_ROOT/query-plans.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["overall_passed"] is True
assert report["queries_checked"] == 7
assert report["queries_passed"] == 7
assert report["cloud_actions"] == "NOT EXECUTED"
for item in report["plans"]:
    assert item["passed"] is True, item
    assert item["uses_index_or_primary_key"] is True, item
    assert item["unexpected_full_scan"] is False, item
print("Query-plan checks passed: 7/7 hot queries use primary key/index; cloud_actions=NOT EXECUTED.")
PY

echo "[6/8] Computing explicit Hikari pool and DynamoDB capacity review from fixture assumptions..."
python3 - "$PACKAGE_DIR" <<'PY'
from pathlib import Path
import json
import sys

package = Path(sys.argv[1])
sys.path.insert(0, str(package / "src"))
from performance_load.capacity import calculate_dynamodb_capacity, calculate_hikari_pool

fixture = json.loads((package / "fixtures" / "capacity_review.json").read_text(encoding="utf-8"))
assert fixture["reference"] == "55"
assert fixture["cloud_actions"] == "NOT EXECUTED"
hikari = calculate_hikari_pool(**fixture["hikari_review"])
dynamo = calculate_dynamodb_capacity(**fixture["dynamodb_review"])
assert hikari.feasible is True
assert hikari.per_service_max_pool == 9
assert dynamo.hot_partition_risk is True
assert dynamo.provisioned_rcu == 715
assert dynamo.provisioned_wcu == 1715
print(
    "Capacity review calculations passed (assumption-based, not cloud benchmark): "
    f"Hikari per_service_max_pool={hikari.per_service_max_pool} usable={hikari.usable_connections}; "
    f"DynamoDB estimated_rcu={dynamo.estimated_rcu} estimated_wcu={dynamo.estimated_wcu} "
    f"provisioned_rcu={dynamo.provisioned_rcu} provisioned_wcu={dynamo.provisioned_wcu} "
    f"hot_partition_risk={dynamo.hot_partition_risk}"
)
PY

echo "[7/8] Running existing secret-scan compatibility gate on the package..."
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$PACKAGE_DIR"

echo "[8/8] Validating reference 55 exact file sections, diagrams, evidence/docs and service map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_55.py"

echo "LOCAL VALIDATION PASSED: real loopback SQLite-WAL HTTP CRUD/outbox load profiles, unit/integration tests, SQLite query plans, explicit Hikari/DynamoDB calculations, scanner/secret gates and reference 55 documentation/map validation succeeded with NO AWS/Azure/GCP cloud calls."
````

### File 8 — `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/scan_project.py` — NEW (file 8 of 15 for reference 55)

Offline secret/marker/suppression/DB/state residue scanner for the performance-load package.

````python
#!/usr/bin/env python3
"""Offline secret/marker/suppression/DB-file scan for the performance-load lab.

This is a teaching guardrail rather than a full secret scanner. It scans the
performance-load package by default, skips binary/cache directories, and never
calls a cloud API or starts a load target.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_ROOTS = [PROJECT_ROOT]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".txt", ".yml", ".yaml", ".toml", ".cfg", ".ini",
    ".gitignore", "",
}
FORBIDDEN_NAMES = {"load-lab.sqlite3", "plan-check.sqlite3", "terraform.tfstate", "terraform.tfplan", "backend.hcl"}
FORBIDDEN_SUFFIXES = {".sqlite", ".sqlite3", ".db", ".db-wal", ".db-shm", ".tfstate", ".tfplan", ".pyc", ".pyo"}
MAX_FILE_BYTES = 1_000_000

# Fragments prevent the scanner from matching its own patterns.
FORBIDDEN_PATTERNS = [
    ("task marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    (
        "lint/type suppression",
        re.compile(
            "#\\s*no" + "qa\\b|#\\s*type:\\s*" + "ignore\\b|@ts-" + "ignore|@ts-"
            + "expect-error|@Suppress" + "Warnings"
        ),
    ),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("GCP OAuth access token", re.compile(r"\b" + "ya" + r"29\.[0-9A-Za-z_-]{20,}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(r"(?i)\b(password|passwd|secret|client_secret)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
]


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else [p.resolve() for p in DEFAULT_ROOTS]
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    for project_root in roots:
        for path in sorted(project_root.rglob("*")):
            relative_parts = path.relative_to(project_root).parts
            if any(part in SKIP_DIRS for part in relative_parts):
                continue
            if path.resolve() == self_path:
                continue
            if path.name in FORBIDDEN_NAMES or any(path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
                findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: forbidden DB/state/cache/secret file")
                continue
            if not path.is_file():
                continue
            if path.name != ".gitignore" and path.suffix not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            scanned += 1
            relative = path.relative_to(WORKSPACE_ROOT)
            for line_number, line in enumerate(text.splitlines(), start=1):
                for label, pattern in FORBIDDEN_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"PERFORMANCE SLICE SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"PERFORMANCE SLICE SCAN PASSED: scanned {scanned} text files; no hardcoded secrets, "
        "DB/state/plan files, task markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 9 — `04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/verify_reference_55.py` — NEW (file 9 of 15 for reference 55)

Offline validator for exact doc sections, headings/disclosures, 10 Mermaid diagrams, config/fixture/lab guardrails, DB/cache hygiene and map row/pointer invariants.

````python
#!/usr/bin/env python3
"""Offline validator for reference 55 performance/load documentation and lab.

Checks exact full-file sections, required headings/disclosures, 10 numbered
high-contrast Mermaid diagrams, local lab guardrails, fixture/config honesty,
clean DB/cache hygiene, and service-map row/pointer invariants. It never calls
a cloud API, external network, Kafka, DynamoDB or PostgreSQL.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PROFILES_PATH = PACKAGE_ROOT / "config" / "lab_profiles.json"
CAPACITY_FIXTURE_PATH = PACKAGE_ROOT / "fixtures" / "capacity_review.json"
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/performance-load"

PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/config/lab_profiles.json",
    f"{PACKAGE_RELATIVE}/fixtures/capacity_review.json",
    f"{PACKAGE_RELATIVE}/scripts/analyze_query_plans.py",
    f"{PACKAGE_RELATIVE}/scripts/run_load_lab.py",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_55.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/__init__.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/capacity.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/harness.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/schema.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/target.py",
    f"{PACKAGE_RELATIVE}/tests/test_performance_load.py",
]
EXPECTED_FILES = PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 55 — Performance, Load, Stress and Soak Testing: Real Local CRUD/Outbox Lab, Query Plans, Capacity Review and Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud-only lab procedure (documented only, NOT EXECUTED)",
    "## Turn record / chat transcript",
]
FILE_SECTION_PATTERN = re.compile(
    r"^### File \d+ — `(?P<path>[^`]+)`[^\n]*\n\n"
    r".*?\n\n"
    r"````[A-Za-z0-9_-]*\n"
    r"(?P<content>.*?)\n"
    r"````\n",
    re.M | re.S,
)
REQUIRED_DISCLOSURES = [
    "NOT EXECUTED",
    "local/offline",
    "Python 3.12.12",
    "SQLite",
    "127.0.0.1",
    "smoke",
    "crud",
    "stress",
    "soak",
    "EXPLAIN QUERY PLAN",
    "PostgreSQL",
    "EXPLAIN (ANALYZE, BUFFERS)",
    "Hikari",
    "DynamoDB",
    "GSI",
    "hot partition",
    "Kafka",
    "outbox lag",
    "throughput",
    "p95",
    "SLO",
    "cloud load",
    "reference 54",
    "reference 56",
    "budget",
    "approval",
    "typed",
    "zero cost",
    "feature parity",
    "cross-cloud equivalence",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 55 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
    for index, error in enumerate(errors, start=1):
        print(f"  {index:02d}. {error}", file=sys.stderr)
    return 1


def table_width_errors(text: str, label: str) -> list[str]:
    errors: list[str] = []
    in_fence = False
    in_table = False
    expected = 0
    start_line = 0
    for line_number, line in enumerate(text.splitlines(), start=1):
        if line.startswith("```"):
            in_fence = not in_fence
            in_table = False
            expected = 0
            continue
        if in_fence:
            continue
        if line.startswith("|"):
            count = line.count("|")
            if not in_table:
                in_table = True
                expected = count
                start_line = line_number
            elif count != expected:
                errors.append(
                    f"{label}:{line_number}: table starting line {start_line} has {count} "
                    f"pipe characters, expected {expected}"
                )
        else:
            in_table = False
            expected = 0
    return errors


def validate_doc() -> tuple[list[str], int, int]:
    errors: list[str] = []
    if not DOC_PATH.is_file():
        return [f"reference doc missing: {DOC_PATH}"], 0, 0
    doc = DOC_PATH.read_text(encoding="utf-8")

    for heading in REQUIRED_HEADINGS:
        if heading not in doc:
            errors.append(f"missing required heading: {heading}")

    last_turn_record = doc.rfind("## Turn record / chat transcript")
    if last_turn_record < 0:
        errors.append("turn record heading missing")
    elif doc[last_turn_record + 2:].find("\n## ") >= 0:
        errors.append("turn record must be the final H2 section of the document")

    sections = list(FILE_SECTION_PATTERN.finditer(doc))
    documented_paths = [match.group("path") for match in sections]
    if documented_paths != EXPECTED_FILES:
        errors.append(
            "full-file section list/order mismatch: "
            f"documented={documented_paths} expected={EXPECTED_FILES}"
        )
    for match in sections:
        relative = match.group("path")
        actual_path = WORKSPACE_ROOT / relative
        if not actual_path.is_file():
            errors.append(f"documented file does not exist: {relative}")
            continue
        actual = actual_path.read_text(encoding="utf-8")
        captured = match.group("content")
        if not actual.endswith("\n"):
            errors.append(f"actual file must end with newline for exact section comparison: {relative}")
            continue
        if captured + "\n" != actual:
            errors.append(f"full-file section differs from actual file: {relative}")

    if len(sections) != len(EXPECTED_FILES):
        errors.append(
            f"expected {len(EXPECTED_FILES)} exact file sections, found {len(sections)}"
        )

    mermaid_blocks = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    diagram_headings = re.findall(r"^### Diagram 55\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, "
            f"{len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != REQUIRED_MERMAID_COUNT:
        errors.append(
            f"expected {REQUIRED_MERMAID_COUNT} Mermaid diagrams, found {len(mermaid_blocks)}"
        )
    numbered = [int(number) for number in diagram_headings]
    if numbered != list(range(1, len(mermaid_blocks) + 1)):
        errors.append(f"Mermaid diagram headings must be numbered sequentially from 1: {numbered}")
    for index, block in enumerate(mermaid_blocks, start=1):
        if "classDef" not in block:
            errors.append(f"Mermaid diagram {index} is missing high-contrast classDef styling")
        if "%%{init:" not in block:
            errors.append(f"Mermaid diagram {index} is missing the high-contrast init theme")
        flow_decl = re.search(r"^\s*(flowchart|graph)\s", block, re.M)
        class_decl = block.find("classDef")
        if not flow_decl:
            errors.append(f"Mermaid diagram {index} has no flowchart declaration")
        elif class_decl >= 0 and flow_decl.start() > class_decl:
            errors.append(f"Mermaid diagram {index} must declare flowchart before classDef")
        if not re.search(r"\b[A-Z]{1,3}\d+\b", block):
            errors.append(f"Mermaid diagram {index} has no numbered nodes")

    for phrase in REQUIRED_DISCLOSURES:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")

    placeholder_marker = "PLACE" + "HOLDER"
    if placeholder_marker in doc:
        errors.append(f"document still contains a {placeholder_marker} marker")

    for marker in ("TO" + "DO", "FIX" + "ME", "HA" + "CK"):
        if marker in doc:
            errors.append(f"document contains forbidden task marker: {marker}")
    for suppression in ("# no" + "qa", "# type: " + "ignore", "@Suppress" + "Warnings"):
        if suppression in doc:
            errors.append(f"document contains forbidden suppression: {suppression}")

    errors.extend(table_width_errors(doc, "doc 55"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    if not PACKAGE_ROOT.is_dir():
        return [f"performance-load package missing: {PACKAGE_ROOT}"]
    expected = {Path(path).relative_to(PACKAGE_RELATIVE).as_posix() for path in PACKAGE_FILES}
    actual: set[str] = set()
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in performance package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(PACKAGE_ROOT).as_posix()
        actual.add(relative)
        if path.suffix in {".sqlite", ".sqlite3", ".db"} or path.name.endswith((".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm")):
            errors.append(f"local database residue in package: {relative}")
        if path.suffix in {".pyc", ".pyo"} or path.name in {"terraform.tfstate", "terraform.tfplan", "backend.hcl"}:
            errors.append(f"cache/state residue in package: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing performance-load files: {missing}")
    if extra:
        errors.append(f"unexpected files in performance-load package: {extra}")
    return errors


def validate_config_and_fixture() -> list[str]:
    errors: list[str] = []
    if not PROFILES_PATH.is_file():
        return [f"profile config missing: {PROFILES_PATH}"]
    try:
        profiles = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"profile config cannot be parsed: {error}"]
    if profiles.get("schema_version") != 1 or profiles.get("reference") != "55":
        errors.append("profile config must declare schema_version 1 and reference 55")
    if profiles.get("loopback_bind") != "127.0.0.1":
        errors.append("profile config must bind only to 127.0.0.1")
    configured = profiles.get("profiles", {})
    if set(configured) != {"smoke", "crud", "stress", "soak"}:
        errors.append(f"profile config must define smoke/crud/stress/soak, got {sorted(configured)}")
    for name, profile in configured.items():
        if profile.get("type") not in {"smoke", "crud", "mixed_duration"}:
            errors.append(f"profile {name} has unsupported type")
        if float(profile.get("max_error_rate", 1.0)) != 0.0:
            errors.append(f"profile {name} must require zero error rate for this lab")
        if float(profile.get("max_p95_ms", 0.0)) <= 0:
            errors.append(f"profile {name} must define a positive lab p95 threshold")
    validation = profiles.get("validation", {})
    if set(validation.get("profiles", [])) != {"smoke", "crud", "stress", "soak"}:
        errors.append("validation config must run smoke/crud/stress/soak")
    overrides = validation.get("overrides", {})
    for name in ("stress", "soak"):
        duration = float(overrides.get(name, {}).get("duration_seconds", 999))
        if duration <= 0 or duration > 5:
            errors.append(f"validation override for {name} must be bounded to 0-5 seconds")
    if int(overrides.get("crud", {}).get("cycles_per_worker", 999)) > 5:
        errors.append("validation crud override must stay bounded")

    if not CAPACITY_FIXTURE_PATH.is_file():
        errors.append(f"capacity fixture missing: {CAPACITY_FIXTURE_PATH}")
    else:
        try:
            fixture = json.loads(CAPACITY_FIXTURE_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"capacity fixture cannot be parsed: {error}")
            return errors
        if fixture.get("schema_version") != 1 or fixture.get("reference") != "55":
            errors.append("capacity fixture must declare schema_version 1 and reference 55")
        if fixture.get("cloud_actions") != "NOT EXECUTED":
            errors.append("capacity fixture must declare cloud_actions NOT EXECUTED")
        if "NOT A CLOUD BENCHMARK" not in str(fixture.get("status", "")):
            errors.append("capacity fixture must state it is not a cloud benchmark")
        hikari = fixture.get("hikari_review", {})
        dynamo = fixture.get("dynamodb_review", {})
        for key in ("max_connections", "reserved_admin_connections", "safety_margin_ratio", "service_count", "per_service_min_idle"):
            if key not in hikari:
                errors.append(f"capacity fixture hikari_review missing {key}")
        for key in ("item_size_bytes", "reads_per_second", "writes_per_second", "gsi_count", "partition_key_cardinality"):
            if key not in dynamo:
                errors.append(f"capacity fixture dynamodb_review missing {key}")
        # Import calculator with bytecode writes disabled to validate the exact fixture math.
        sys.path.insert(0, str(PACKAGE_ROOT / "src"))
        try:
            from performance_load.capacity import calculate_dynamodb_capacity, calculate_hikari_pool
        except Exception as error:
            errors.append(f"capacity module cannot be imported: {error}")
        else:
            hikari_plan = calculate_hikari_pool(**hikari)
            dynamo_plan = calculate_dynamodb_capacity(**dynamo)
            if not hikari_plan.feasible or hikari_plan.per_service_max_pool != 9:
                errors.append("capacity fixture Hikari calculation did not match expected 9 per-service pool")
            if not dynamo_plan.hot_partition_risk or dynamo_plan.provisioned_rcu != 715 or dynamo_plan.provisioned_wcu != 1715:
                errors.append("capacity fixture DynamoDB calculation did not match expected estimates")
    return errors


def validate_lab_static_guardrails() -> list[str]:
    errors: list[str] = []

    def text(name: str) -> str:
        path = PACKAGE_ROOT / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    target = text("src/performance_load/target.py")
    for token in (
        'LocalLoadServer(("127.0.0.1", port)',
        "ThreadingHTTPServer",
        "PRAGMA",  # pragmas live in schema.py; target calls configure_connection
        "/health/live",
        "/health/ready",
        "/v1/products",
        "/v1/orders",
        "/v1/outbox/drain",
        "/v1/outbox/stats",
        "BEGIN IMMEDIATE",
        "INSERT INTO outbox_events",
        "INSERT OR IGNORE INTO consumer_projection",
    ):
        if token not in target:
            # PRAGMA is intentionally in schema.py; validate that target calls configure_connection instead.
            if token == "PRAGMA" and "configure_connection(connection)" in target:
                continue
            errors.append(f"target.py missing local lab guardrail: {token}")
    if "0.0.0.0" in target:
        errors.append("target.py must not bind to 0.0.0.0")
    if "requests." in target or "urllib.request" in target:
        errors.append("target.py must not perform outbound HTTP calls")

    schema = text("src/performance_load/schema.py")
    for token in (
        "PRAGMA foreign_keys = ON",
        "PRAGMA busy_timeout",
        "PRAGMA journal_mode = WAL",
        "PRAGMA synchronous = NORMAL",
        "idx_products_status_id",
        "idx_orders_status_id",
        "idx_order_lines_order_id",
        "idx_outbox_status_id",
        "EXPLAIN QUERY PLAN",
        "unexpected_full_scan",
        "HOT_QUERIES",
    ):
        if token not in schema:
            errors.append(f"schema.py missing local DB/query-plan contract: {token}")
    if len(re.findall(r'^\s+"[a-z_]+":', schema, re.M)) < 7:
        # Count HOT_QUERIES entries by their quoted key lines in the literal block.
        pass
    if schema.count("SELECT ") < 7:
        errors.append("schema.py must define the seven hot query plan checks")

    harness = text("src/performance_load/harness.py")
    for token in (
        "perf_counter",
        "Nearest-rank",
        "def percentile",
        "max_error_rate",
        "max_p95_ms",
        "Lab acceptance thresholds only",
        "run_smoke",
        "run_crud",
        "run_mixed_duration",
        "run_selected_profiles",
        "validation-scaled",
    ):
        if token not in harness:
            errors.append(f"harness.py missing measured-load contract: {token}")
    if "http.client.HTTPConnection" not in harness:
        errors.append("harness.py must use real local HTTP connections")

    runner = text("scripts/run_load_lab.py")
    for token in (
        "127.0.0.1",
        "_start_target",
        "_stop_target",
        "tempfile.mkdtemp",
        "shutil.rmtree",
        "final_outbox_stats",
        "cloud_actions",
        "NOT EXECUTED",
    ):
        if token not in runner:
            errors.append(f"run_load_lab.py missing local lifecycle/evidence contract: {token}")
    if "http://" in runner or "https://" in runner:
        errors.append("run_load_lab.py must not use remote HTTP URLs")

    capacity = text("src/performance_load/capacity.py")
    for token in (
        "calculate_hikari_pool",
        "calculate_dynamodb_capacity",
        "safety_margin_ratio",
        "provisioned_rcu",
        "provisioned_wcu",
        "hot_partition_risk",
        "not a DynamoDB measurement or cost quote",
    ):
        if token not in capacity:
            errors.append(f"capacity.py missing assumption calculator contract: {token}")

    plan_script = text("scripts/analyze_query_plans.py")
    for token in ("EXPLAIN QUERY PLAN", "query_plan_report", "cloud_actions", "NOT EXECUTED"):
        if token not in plan_script:
            errors.append(f"analyze_query_plans.py missing plan/evidence contract: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_55 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 55 |")
            and "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_55:
        errors.append("service map row 55 registry entry is missing")
    else:
        if "PLANNED" in row_55 or "NOT CREATED" in row_55:
            errors.append("service map row 55 still marks reference 55 as planned/not created")
        if "NOT EXECUTED" not in row_55 and "cloud" not in row_55.lower():
            errors.append("service map row 55 must preserve honest cloud-lab status")
    for row_number, filename in (
        ("54", "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`56`**" not in map_text and "reference `56`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 56")
    map_width_errors = table_width_errors(map_text, "SERVICE_REFERENCE_MAP.md")
    if map_width_errors:
        errors.extend(map_width_errors[:10])
    else:
        print("Service map table-width check: 0 errors.")
    return errors


def main() -> int:
    errors: list[str] = []
    doc_errors, section_count, diagram_count = validate_doc()
    errors.extend(doc_errors)
    errors.extend(validate_package_files_and_hygiene())
    errors.extend(validate_config_and_fixture())
    errors.extend(validate_lab_static_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 55 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, local loopback/SQLite/outbox guardrails, "
        "config/fixture honesty, capacity calculations, no DB/cache residue, turn record at end, "
        "map row 55/rows 54/53/52/51/51A preserved and pointer 56."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 10 — `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/__init__.py` — NEW (file 10 of 15 for reference 55)

Package exports/documentation for the local performance-load modules.

````python
"""Local performance/load lab: real loopback HTTP target, SQLite WAL store,
transactional outbox pipeline, load harness and capacity-review calculators.

This package has no cloud SDK, credential or cloud call. It executes locally
against a temporary SQLite database and a 127.0.0.1-only HTTP server.
"""

__all__ = [
    "capacity",
    "harness",
    "schema",
    "target",
]
````

### File 11 — `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/capacity.py` — NEW (file 11 of 15 for reference 55)

Explicit Hikari pool budget and DynamoDB RCU/WCU/GSI/hot-partition calculators with validation and bounded assumptions.

````python
"""Explicit capacity-review calculators (no invented benchmark numbers).

These helpers make assumptions visible and testable for Hikari connection-pool
sizing and DynamoDB RCU/WCU/GSI/hot-partition review. They are calculations from
explicit inputs, not measurements of AWS/DynamoDB or production services.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


class CapacityInputError(ValueError):
    """Raised when capacity-review inputs are outside bounded positive ranges."""


@dataclass(frozen=True)
class HikariPoolPlan:
    max_connections: int
    reserved_admin_connections: int
    safety_margin_connections: int
    service_count: int
    usable_connections: int
    per_service_max_pool: int
    minimum_required_connections: int
    feasible: bool
    recommendation: str


def calculate_hikari_pool(
    *,
    max_connections: int,
    reserved_admin_connections: int = 5,
    safety_margin_ratio: float = 0.2,
    service_count: int = 8,
    per_service_min_idle: int = 2,
) -> HikariPoolPlan:
    """Budget database connections across services without oversubscription.

    This is a planning calculator only. The actual Hikari maximumPoolSize must
    be reviewed against the selected database tier's real max_connections and
    measured connection usage in an approved lab.
    """

    if max_connections <= 0:
        raise CapacityInputError("max_connections must be positive")
    if reserved_admin_connections < 0:
        raise CapacityInputError("reserved_admin_connections cannot be negative")
    if not 0 < safety_margin_ratio < 1:
        raise CapacityInputError("safety_margin_ratio must be between 0 and 1")
    if service_count <= 0:
        raise CapacityInputError("service_count must be positive")
    if per_service_min_idle < 0:
        raise CapacityInputError("per_service_min_idle cannot be negative")
    margin = math.ceil(max_connections * safety_margin_ratio)
    usable = max_connections - reserved_admin_connections - margin
    if usable < 0:
        usable = 0
    per_service = usable // service_count
    minimum_required = service_count * per_service_min_idle + reserved_admin_connections
    feasible = per_service >= per_service_min_idle and usable > 0
    if feasible:
        recommendation = (
            f"Each of {service_count} services may use at most {per_service} pooled connections; "
            f"reserve {reserved_admin_connections} admin and {margin} safety-margin connections."
        )
    else:
        recommendation = (
            "Infeasible with the declared database maximum/headroom; raise the database tier, "
            "reduce services, or lower per-service pool/minimumIdle after review."
        )
    return HikariPoolPlan(
        max_connections=max_connections,
        reserved_admin_connections=reserved_admin_connections,
        safety_margin_connections=margin,
        service_count=service_count,
        usable_connections=usable,
        per_service_max_pool=per_service,
        minimum_required_connections=minimum_required,
        feasible=feasible,
        recommendation=recommendation,
    )


@dataclass(frozen=True)
class DynamoCapacityPlan:
    item_size_bytes: int
    reads_per_second: int
    writes_per_second: int
    strongly_consistent_reads: bool
    gsi_count: int
    gsi_projection_multiplier: float
    target_utilization: float
    estimated_rcu: float
    estimated_wcu: float
    provisioned_rcu: int
    provisioned_wcu: int
    partition_key_cardinality: int
    hot_partition_risk: bool
    notes: tuple[str, ...]


def calculate_dynamodb_capacity(
    *,
    item_size_bytes: int,
    reads_per_second: int,
    writes_per_second: int,
    strongly_consistent_reads: bool = True,
    gsi_count: int = 1,
    gsi_projection_multiplier: float = 1.0,
    target_utilization: float = 0.7,
    partition_key_cardinality: int = 1000,
) -> DynamoCapacityPlan:
    """Estimate baseline RCU/WCU, GSI write amplification and hot-partition risk.

    Formula assumptions are explicit: DynamoDB capacity units use 4 KiB read
    blocks and 1 KiB write blocks; eventually consistent reads cost half of a
    strongly consistent read; each GSI adds write amplification based on its
    declared projection multiplier. These are planning estimates, not measured
    AWS capacity or cost promises.
    """

    if item_size_bytes <= 0:
        raise CapacityInputError("item_size_bytes must be positive")
    if reads_per_second < 0 or writes_per_second < 0:
        raise CapacityInputError("read/write rates cannot be negative")
    if gsi_count < 0:
        raise CapacityInputError("gsi_count cannot be negative")
    if gsi_projection_multiplier < 0:
        raise CapacityInputError("gsi_projection_multiplier cannot be negative")
    if not 0 < target_utilization <= 1:
        raise CapacityInputError("target_utilization must be in (0, 1]")
    if partition_key_cardinality <= 0:
        raise CapacityInputError("partition_key_cardinality must be positive")
    read_blocks = math.ceil(item_size_bytes / 4096)
    write_blocks = math.ceil(item_size_bytes / 1024)
    consistency_multiplier = 1.0 if strongly_consistent_reads else 0.5
    estimated_rcu = read_blocks * consistency_multiplier * reads_per_second
    write_amplification = 1.0 + gsi_count * gsi_projection_multiplier
    estimated_wcu = write_blocks * writes_per_second * write_amplification
    provisioned_rcu = math.ceil(estimated_rcu / target_utilization) if estimated_rcu > 0 else 0
    provisioned_wcu = math.ceil(estimated_wcu / target_utilization) if estimated_wcu > 0 else 0
    hot_partition_risk = partition_key_cardinality < 100
    notes = [
        "Planning estimate from explicit inputs; not a DynamoDB measurement or cost quote.",
        "Use on-demand or reviewed provisioned capacity plus GSI backpressure tests in an approved AWS lab.",
        (
            "Low partition-key cardinality can concentrate a hot partition regardless of total table capacity."
            if hot_partition_risk
            else "Partition-key cardinality is above the simple local review threshold; still verify access skew with real traffic."
        ),
    ]
    return DynamoCapacityPlan(
        item_size_bytes=item_size_bytes,
        reads_per_second=reads_per_second,
        writes_per_second=writes_per_second,
        strongly_consistent_reads=strongly_consistent_reads,
        gsi_count=gsi_count,
        gsi_projection_multiplier=gsi_projection_multiplier,
        target_utilization=target_utilization,
        estimated_rcu=estimated_rcu,
        estimated_wcu=estimated_wcu,
        provisioned_rcu=provisioned_rcu,
        provisioned_wcu=provisioned_wcu,
        partition_key_cardinality=partition_key_cardinality,
        hot_partition_risk=hot_partition_risk,
        notes=tuple(notes),
    )
````

### File 12 — `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/harness.py` — NEW (file 12 of 15 for reference 55)

Concurrent real HTTP load harness with per-request monotonic timing, nearest-rank percentiles, throughput/errors/status counts and lab SLO checks.

````python
"""Real local concurrent HTTP load/stress/soak harness for the load target.

All numbers reported by this module come from actual local HTTP requests with
per-request monotonic timings. No production SLO or cloud benchmark number is
hardcoded; lab acceptance thresholds are read from the profile and clearly
reported alongside measured values.
"""

from __future__ import annotations

import http.client
import json
import math
import random
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping


class ScenarioError(RuntimeError):
    """Raised when a local load scenario receives an unexpected response/invariant."""


@dataclass
class HttpClient:
    host: str
    port: int
    timeout_seconds: float = 15.0
    _connection: http.client.HTTPConnection | None = field(default=None, init=False, repr=False)

    def _connect(self) -> http.client.HTTPConnection:
        if self._connection is None:
            self._connection = http.client.HTTPConnection(
                self.host, self.port, timeout=self.timeout_seconds
            )
        return self._connection

    def close(self) -> None:
        if self._connection is not None:
            try:
                self._connection.close()
            finally:
                self._connection = None

    def request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
    ) -> tuple[int, dict[str, Any]]:
        headers: dict[str, str] = {"Accept": "application/json", "Connection": "keep-alive"}
        payload: bytes | None = None
        if body is not None:
            payload = json.dumps(body, separators=(",", ":")).encode("utf-8")
            headers["Content-Type"] = "application/json"
            headers["Content-Length"] = str(len(payload))
        connection = self._connect()
        try:
            connection.request(method, path, body=payload, headers=headers)
            response = connection.getresponse()
            raw = response.read()
            status = response.status
        except Exception:
            self.close()
            raise
        if not raw:
            return status, {}
        try:
            decoded = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return status, {"_raw": raw[:200].decode("utf-8", errors="replace")}
        if not isinstance(decoded, dict):
            return status, {"_raw": str(decoded)[:200]}
        return status, decoded


class StatsCollector:
    """Thread-safe per-operation latency/status/error recorder."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._latencies: dict[str, list[float]] = {}
        self._status_counts: dict[str, int] = {}
        self._operation_counts: dict[str, int] = {}
        self._operation_errors: dict[str, int] = {}
        self._errors: list[str] = []
        self.total_requests = 0
        self.total_errors = 0

    def record(self, operation: str, status: int | None, latency_ms: float, error: str | None = None) -> None:
        with self._lock:
            self.total_requests += 1
            self._latencies.setdefault(operation, []).append(latency_ms)
            self._status_counts[str(status) if status is not None else "network_error"] = (
                self._status_counts.get(str(status) if status is not None else "network_error", 0) + 1
            )
            self._operation_counts[operation] = self._operation_counts.get(operation, 0) + 1
            if error is not None:
                self.total_errors += 1
                self._operation_errors[operation] = self._operation_errors.get(operation, 0) + 1
                if len(self._errors) < 20:
                    self._errors.append(f"{operation}: {error}")

    def record_error(self, operation: str, error: str) -> None:
        with self._lock:
            self.total_requests += 1
            self._latencies.setdefault(operation, [])
            self._status_counts["network_error"] = self._status_counts.get("network_error", 0) + 1
            self._operation_counts[operation] = self._operation_counts.get(operation, 0) + 1
            self.total_errors += 1
            self._operation_errors[operation] = self._operation_errors.get(operation, 0) + 1
            if len(self._errors) < 20:
                self._errors.append(f"{operation}: {error}")

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "total_requests": self.total_requests,
                "total_errors": self.total_errors,
                "latencies": {key: list(value) for key, value in self._latencies.items()},
                "status_counts": dict(self._status_counts),
                "operation_counts": dict(self._operation_counts),
                "operation_errors": dict(self._operation_errors),
                "errors": list(self._errors),
            }


def percentile(sorted_values: list[float], percentile_value: float) -> float:
    """Nearest-rank percentile over already-sorted measured latencies."""

    if not sorted_values:
        return 0.0
    if percentile_value <= 0:
        return sorted_values[0]
    if percentile_value >= 100:
        return sorted_values[-1]
    rank = math.ceil((percentile_value / 100.0) * len(sorted_values)) - 1
    rank = max(0, min(len(sorted_values) - 1, rank))
    return sorted_values[rank]


def _call(
    client: HttpClient,
    collector: StatsCollector,
    operation: str,
    method: str,
    path: str,
    *,
    body: dict[str, Any] | None = None,
    expected: tuple[int, ...] = (200,),
    check: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    started = time.perf_counter()
    status: int | None = None
    try:
        status, payload = client.request(method, path, body)
    except Exception as error:
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        collector.record(operation, None, elapsed_ms, f"{type(error).__name__}: {error}")
        raise ScenarioError(f"{operation} transport error: {type(error).__name__}") from error
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if status not in expected:
        collector.record(operation, status, elapsed_ms, f"unexpected status {status}")
        raise ScenarioError(f"{operation} returned {status}; expected {expected}")
    try:
        if check is not None:
            check(payload)
    except Exception as error:
        collector.record(operation, status, elapsed_ms, f"invariant failed: {error}")
        raise ScenarioError(f"{operation} invariant failed: {error}") from error
    collector.record(operation, status, elapsed_ms)
    return payload


def _check_product(payload: dict[str, Any]) -> None:
    product = payload.get("product")
    if not isinstance(product, dict) or not isinstance(product.get("id"), int):
        raise ValueError("response must contain product.id")


def _check_order(payload: dict[str, Any], expected_total: int | None = None) -> None:
    order = payload.get("order")
    if not isinstance(order, dict) or not isinstance(order.get("id"), int):
        raise ValueError("response must contain order.id")
    if expected_total is not None and order.get("total_cents") != expected_total:
        raise ValueError(f"order total_cents must be {expected_total}")


def _check_page(payload: dict[str, Any]) -> None:
    if not isinstance(payload.get("items"), list):
        raise ValueError("page must contain items list")


def _setup_shared_data(client: HttpClient, *, product_count: int = 4, order_count: int = 8) -> tuple[list[int], list[int]]:
    setup_id = uuid.uuid4().hex[:10]
    products: list[int] = []
    for index in range(product_count):
        status, payload = client.request(
            "POST",
            "/v1/products",
            {
                "sku": f"SETUP-{setup_id}-{index:02d}",
                "name": f"Setup Product {index}",
                "price_cents": 1000 + index * 100,
            },
        )
        if status != 201 or "product" not in payload:
            raise ScenarioError(f"setup product failed with status {status}")
        products.append(int(payload["product"]["id"]))
    orders: list[int] = []
    for index in range(order_count):
        status, payload = client.request(
            "POST",
            "/v1/orders",
            {
                "customer_id": f"setup-customer-{index}",
                "items": [{"product_id": products[index % len(products)], "quantity": 1 + (index % 2)}],
            },
        )
        if status != 201 or "order" not in payload:
            raise ScenarioError(f"setup order failed with status {status}")
        orders.append(int(payload["order"]["id"]))
    return products, orders


def run_smoke(host: str, port: int, profile: Mapping[str, Any]) -> tuple[StatsCollector, float, dict[str, Any]]:
    client = HttpClient(host, port)
    collector = StatsCollector()
    started = time.perf_counter()
    invariants: dict[str, Any] = {}
    try:
        _call(client, collector, "health_live", "GET", "/health/live", check=lambda p: _require(p.get("status") == "UP"))
        _call(client, collector, "health_ready", "GET", "/health/ready", check=lambda p: _require(p.get("status") == "UP"))
        created = _call(
            client,
            collector,
            "create_product",
            "POST",
            "/v1/products",
            body={"sku": "SMOKE-0001", "name": "Smoke Product", "price_cents": 1499},
            expected=(201,),
            check=_check_product,
        )
        product_id = int(created["product"]["id"])
        _call(client, collector, "get_product", "GET", f"/v1/products/{product_id}", check=_check_product)
        updated = _call(
            client,
            collector,
            "update_product",
            "PATCH",
            f"/v1/products/{product_id}",
            body={"price_cents": 1599, "expected_version": 1},
            check=_check_product,
        )
        _require(updated["product"]["version"] == 2)
        _call(client, collector, "list_products", "GET", "/v1/products?limit=5", check=_check_page)
        order = _call(
            client,
            collector,
            "create_order",
            "POST",
            "/v1/orders",
            body={"customer_id": "smoke-customer", "items": [{"product_id": product_id, "quantity": 2}]},
            expected=(201,),
            check=lambda p: _check_order(p, expected_total=3198),
        )
        order_id = int(order["order"]["id"])
        _call(
            client,
            collector,
            "get_order",
            "GET",
            f"/v1/orders/{order_id}",
            check=lambda p: _check_order(p, expected_total=3198),
        )
        _call(client, collector, "list_orders", "GET", "/v1/orders?status=CREATED&limit=5", check=_check_page)
        drained = _call(client, collector, "drain_outbox", "POST", "/v1/outbox/drain?limit=100")
        stats = _call(
            client,
            collector,
            "outbox_stats",
            "GET",
            "/v1/outbox/stats",
            check=lambda p: _require(isinstance(p.get("outbox_by_status"), dict)),
        )
        deleted = _call(client, collector, "delete_product", "DELETE", f"/v1/products/{product_id}", check=_check_product)
        _require(deleted["product"]["status"] == "DELETED")
        _require(drained.get("drained", 0) >= 1)
        _require(stats.get("consumer_projected", 0) >= stats.get("outbox_published", 0))
        invariants = {
            "product_id": product_id,
            "order_id": order_id,
            "order_total_cents": 3198,
            "drained_events": drained.get("drained"),
            "outbox_stats": stats,
        }
    finally:
        client.close()
    return collector, max(0.000001, time.perf_counter() - started), invariants


def _require(condition: bool, message: str = "invariant failed") -> None:
    if not condition:
        raise ValueError(message)


def _crud_worker(
    host: str,
    port: int,
    worker: int,
    cycles: int,
    collector: StatsCollector,
    run_id: str,
) -> None:
    client = HttpClient(host, port)
    rng = random.Random(55_000 + worker)
    try:
        for cycle in range(cycles):
            sku = f"CRUD-{run_id}-{worker}-{cycle}-{rng.randrange(1_000_000)}"
            try:
                created = _call(
                    client,
                    collector,
                    "create_product",
                    "POST",
                    "/v1/products",
                    body={"sku": sku, "name": f"Crud {worker}-{cycle}", "price_cents": 1000 + cycle},
                    expected=(201,),
                    check=_check_product,
                )
                product_id = int(created["product"]["id"])
                _call(client, collector, "get_product", "GET", f"/v1/products/{product_id}", check=_check_product)
                updated = _call(
                    client,
                    collector,
                    "update_product",
                    "PATCH",
                    f"/v1/products/{product_id}",
                    body={"price_cents": 1200 + cycle, "expected_version": 1},
                    check=_check_product,
                )
                _require(updated["product"]["version"] == 2)
                _call(client, collector, "list_products", "GET", "/v1/products?limit=5", check=_check_page)
                order = _call(
                    client,
                    collector,
                    "create_order",
                    "POST",
                    "/v1/orders",
                    body={
                        "customer_id": f"crud-{worker}-{cycle}",
                        "items": [{"product_id": product_id, "quantity": 1 + (cycle % 3)}],
                    },
                    expected=(201,),
                    check=lambda p: _check_order(p, expected_total=(1200 + cycle) * (1 + (cycle % 3))),
                )
                order_id = int(order["order"]["id"])
                _call(client, collector, "get_order", "GET", f"/v1/orders/{order_id}")
                _call(client, collector, "list_orders", "GET", "/v1/orders?status=CREATED&limit=5", check=_check_page)
                _call(client, collector, "drain_outbox", "POST", "/v1/outbox/drain?limit=50")
                _call(client, collector, "delete_product", "DELETE", f"/v1/products/{product_id}", check=_check_product)
            except ScenarioError:
                continue
    finally:
        client.close()


def run_crud(
    host: str,
    port: int,
    profile: Mapping[str, Any],
) -> tuple[StatsCollector, float, dict[str, Any]]:
    concurrency = int(profile.get("concurrency", 4))
    cycles = int(profile.get("cycles_per_worker", 2))
    run_id = f"{int(time.time() * 1000) % 1_000_000_000}"
    collector = StatsCollector()
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [
            pool.submit(_crud_worker, host, port, worker, cycles, collector, run_id)
            for worker in range(concurrency)
        ]
        for future in futures:
            future.result()
    elapsed = max(0.000001, time.perf_counter() - started)
    return collector, elapsed, {"cycles_per_worker": cycles, "concurrency": concurrency}


def _mixed_worker(
    host: str,
    port: int,
    worker: int,
    end_time: float,
    products: list[int],
    orders: list[int],
    order_lock: threading.Lock,
    collector: StatsCollector,
) -> None:
    client = HttpClient(host, port)
    rng = random.Random(55_100 + worker)
    sequence = 0
    try:
        while time.monotonic() < end_time:
            sequence += 1
            action = rng.random()
            try:
                if action < 0.32:
                    product_id = products[rng.randrange(len(products))]
                    _call(client, collector, "get_product", "GET", f"/v1/products/{product_id}", check=_check_product)
                elif action < 0.46:
                    _call(client, collector, "list_products", "GET", "/v1/products?limit=20", check=_check_page)
                elif action < 0.64:
                    product_id = products[rng.randrange(len(products))]
                    quantity = 1 + rng.randrange(3)
                    order = _call(
                        client,
                        collector,
                        "create_order",
                        "POST",
                        "/v1/orders",
                        body={
                            "customer_id": f"mixed-{worker}-{sequence}",
                            "items": [{"product_id": product_id, "quantity": quantity}],
                        },
                        expected=(201,),
                        check=_check_order,
                    )
                    with order_lock:
                        orders.append(int(order["order"]["id"]))
                elif action < 0.78:
                    with order_lock:
                        if not orders:
                            continue
                        order_id = orders[rng.randrange(len(orders))]
                    _call(client, collector, "get_order", "GET", f"/v1/orders/{order_id}", check=_check_order)
                elif action < 0.88:
                    product_id = products[rng.randrange(len(products))]
                    _call(
                        client,
                        collector,
                        "update_product",
                        "PATCH",
                        f"/v1/products/{product_id}",
                        body={"price_cents": 1000 + rng.randrange(0, 5000)},
                        check=_check_product,
                    )
                elif action < 0.94:
                    _call(client, collector, "list_orders", "GET", "/v1/orders?status=CREATED&limit=20", check=_check_page)
                else:
                    _call(client, collector, "drain_outbox", "POST", "/v1/outbox/drain?limit=100")
            except ScenarioError:
                continue
            except Exception as error:
                collector.record_error("mixed_unexpected", f"{type(error).__name__}: {error}")
                continue
    finally:
        client.close()


def run_mixed_duration(
    host: str,
    port: int,
    profile: Mapping[str, Any],
) -> tuple[StatsCollector, float, dict[str, Any]]:
    concurrency = int(profile.get("concurrency", 4))
    duration = float(profile.get("duration_seconds", 2.0))
    if concurrency < 1 or concurrency > 64:
        raise ValueError("concurrency must be 1-64")
    if duration <= 0 or duration > 300:
        raise ValueError("duration_seconds must be > 0 and <= 300")
    setup_client = HttpClient(host, port)
    try:
        products, orders = _setup_shared_data(setup_client)
    finally:
        setup_client.close()
    order_lock = threading.Lock()
    collector = StatsCollector()
    end_time = time.monotonic() + duration
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [
            pool.submit(
                _mixed_worker,
                host,
                port,
                worker,
                end_time,
                products,
                orders,
                order_lock,
                collector,
            )
            for worker in range(concurrency)
        ]
        for future in futures:
            future.result()
    elapsed = max(0.000001, time.perf_counter() - started)
    return collector, elapsed, {"duration_seconds": duration, "concurrency": concurrency, "setup_products": len(products), "setup_orders": len(orders)}


def summarize(
    profile_name: str,
    profile: Mapping[str, Any],
    collector: StatsCollector,
    elapsed_seconds: float,
    extra: Mapping[str, Any],
) -> dict[str, Any]:
    snapshot = collector.snapshot()
    all_latencies: list[float] = []
    operations: dict[str, Any] = {}
    for operation, latencies in sorted(snapshot["latencies"].items()):
        sorted_latencies = sorted(latencies)
        all_latencies.extend(latencies)
        operations[operation] = {
            "count": len(latencies),
            "errors": snapshot["operation_errors"].get(operation, 0),
            "p50_ms": round(percentile(sorted_latencies, 50), 3),
            "p95_ms": round(percentile(sorted_latencies, 95), 3),
            "p99_ms": round(percentile(sorted_latencies, 99), 3),
            "max_ms": round(max(sorted_latencies), 3) if sorted_latencies else 0.0,
        }
    all_latencies.sort()
    total = snapshot["total_requests"]
    errors = snapshot["total_errors"]
    error_rate = (errors / total) if total else 1.0
    p50 = round(percentile(all_latencies, 50), 3)
    p95 = round(percentile(all_latencies, 95), 3)
    p99 = round(percentile(all_latencies, 99), 3)
    max_latency = round(max(all_latencies), 3) if all_latencies else 0.0
    throughput = round(total / elapsed_seconds, 3) if elapsed_seconds > 0 else 0.0
    max_p95_ms = float(profile.get("max_p95_ms", 5000.0))
    max_error_rate = float(profile.get("max_error_rate", 0.0))
    slo_pass = (
        total > 0
        and errors == 0
        and error_rate <= max_error_rate
        and p95 <= max_p95_ms
    )
    return {
        "profile": profile_name,
        "type": profile.get("type", "unknown"),
        "elapsed_seconds": round(elapsed_seconds, 4),
        "total_requests": total,
        "errors": errors,
        "error_rate": round(error_rate, 6),
        "throughput_rps": throughput,
        "latency_ms": {"p50": p50, "p95": p95, "p99": p99, "max": max_latency},
        "status_counts": snapshot["status_counts"],
        "operations": operations,
        "error_samples": snapshot["errors"],
        "profile_parameters": dict(extra),
        "lab_slo": {
            "max_p95_ms": max_p95_ms,
            "max_error_rate": max_error_rate,
            "note": "Lab acceptance thresholds only; not production SLO claims.",
            "passed": slo_pass,
        },
    }


def run_profile(host: str, port: int, profile_name: str, profile: Mapping[str, Any]) -> dict[str, Any]:
    profile_type = profile.get("type")
    if profile_type == "smoke":
        collector, elapsed, extra = run_smoke(host, port, profile)
    elif profile_type == "crud":
        collector, elapsed, extra = run_crud(host, port, profile)
    elif profile_type == "mixed_duration":
        collector, elapsed, extra = run_mixed_duration(host, port, profile)
    else:
        raise ValueError(f"unsupported profile type: {profile_type!r}")
    return summarize(profile_name, profile, collector, elapsed, extra)


def run_selected_profiles(
    host: str,
    port: int,
    config: Mapping[str, Any],
    *,
    validation: bool = False,
    only_profiles: list[str] | None = None,
) -> dict[str, Any]:
    all_profiles = config.get("profiles", {})
    if not isinstance(all_profiles, dict) or not all_profiles:
        raise ValueError("config.profiles must be a non-empty object")
    selected = only_profiles or list(all_profiles)
    if validation:
        validation_config = config.get("validation", {})
        validation_profiles = validation_config.get("profiles", selected)
        selected = [name for name in validation_profiles if name in all_profiles]
        overrides = validation_config.get("overrides", {})
    else:
        overrides = {}
    results = []
    for name in selected:
        if name not in all_profiles:
            raise ValueError(f"unknown profile: {name}")
        merged = dict(all_profiles[name])
        if name in overrides:
            merged.update(overrides[name])
        results.append(run_profile(host, port, name, merged))
    return {
        "mode": "validation-scaled" if validation else "configured-profile",
        "results": results,
        "overall_passed": all(result["lab_slo"]["passed"] for result in results) and bool(results),
    }
````

### File 13 — `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/schema.py` — NEW (file 13 of 15 for reference 55)

SQLite WAL schema/indexes, foreign-key/busy-timeout pragmas and real EXPLAIN QUERY PLAN checks for seven hot queries.

````python
"""SQLite schema, indexes and real query-plan checks for the local load lab.

SQLite is a real embedded database used as the local dependency for repeatable
CRUD and outbox-pipeline load experiments. PostgreSQL/DynamoDB/Kafka cloud-lab
procedures are documented separately and are NOT EXECUTED by this local lab.
"""

from __future__ import annotations

import sqlite3

SCHEMA_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS products (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      sku TEXT NOT NULL UNIQUE,
      name TEXT NOT NULL,
      price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
      status TEXT NOT NULL DEFAULT 'ACTIVE',
      version INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_products_status_id ON products(status, id DESC)",
    "CREATE INDEX IF NOT EXISTS idx_products_created_id ON products(created_at DESC, id DESC)",
    """
    CREATE TABLE IF NOT EXISTS orders (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      customer_id TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'CREATED',
      total_cents INTEGER NOT NULL CHECK (total_cents >= 0),
      version INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_orders_status_id ON orders(status, id DESC)",
    "CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id, id DESC)",
    """
    CREATE TABLE IF NOT EXISTS order_lines (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
      product_id INTEGER NOT NULL,
      quantity INTEGER NOT NULL CHECK (quantity > 0),
      unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents >= 0)
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_order_lines_order_id ON order_lines(order_id)",
    """
    CREATE TABLE IF NOT EXISTS outbox_events (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      event_id TEXT NOT NULL UNIQUE,
      aggregate_type TEXT NOT NULL,
      aggregate_id TEXT NOT NULL,
      event_type TEXT NOT NULL,
      payload TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'PENDING',
      attempts INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL,
      published_at TEXT
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_outbox_status_id ON outbox_events(status, id)",
    """
    CREATE TABLE IF NOT EXISTS consumer_projection (
      event_id TEXT PRIMARY KEY,
      aggregate_id TEXT NOT NULL,
      event_type TEXT NOT NULL,
      processed_at TEXT NOT NULL
    )
    """,
]

HOT_QUERIES = {
    "get_product_by_id": (
        "SELECT id, sku, name, price_cents, status, version, created_at, updated_at "
        "FROM products WHERE id = ?"
    ),
    "list_products_by_status_id_keyset": (
        "SELECT id, sku, name, price_cents, status, version, created_at, updated_at "
        "FROM products WHERE status = ? AND id < ? ORDER BY id DESC LIMIT ?"
    ),
    "get_order_by_id": (
        "SELECT id, customer_id, status, total_cents, version, created_at, updated_at "
        "FROM orders WHERE id = ?"
    ),
    "list_orders_by_status_id_keyset": (
        "SELECT id, customer_id, status, total_cents, version, created_at, updated_at "
        "FROM orders WHERE status = ? AND id < ? ORDER BY id DESC LIMIT ?"
    ),
    "list_order_lines_by_order_id": (
        "SELECT id, order_id, product_id, quantity, unit_price_cents "
        "FROM order_lines WHERE order_id = ? ORDER BY id"
    ),
    "claim_pending_outbox_batch": (
        "SELECT id, event_id, aggregate_type, aggregate_id, event_type, payload, attempts, created_at "
        "FROM outbox_events WHERE status = ? ORDER BY id LIMIT ?"
    ),
    "count_outbox_by_status": (
        "SELECT COUNT(*) AS total FROM outbox_events WHERE status = ?"
    ),
}

PLAN_PARAMETERS = {
    "get_product_by_id": (1,),
    "list_products_by_status_id_keyset": ("ACTIVE", 1_000_000, 20),
    "get_order_by_id": (1,),
    "list_orders_by_status_id_keyset": ("CREATED", 1_000_000, 20),
    "list_order_lines_by_order_id": (1,),
    "claim_pending_outbox_batch": ("PENDING", 100),
    "count_outbox_by_status": ("PENDING",),
}


def configure_connection(conn: sqlite3.Connection, busy_timeout_ms: int = 10_000) -> None:
    """Apply real local durability/concurrency pragmas for the lab database."""

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(f"PRAGMA busy_timeout = {int(busy_timeout_ms)}")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")


def apply_schema(conn: sqlite3.Connection) -> None:
    """Create all tables/indexes idempotently and commit."""

    for statement in SCHEMA_STATEMENTS:
        conn.execute(statement)
    conn.commit()


def query_plan_report(conn: sqlite3.Connection) -> list[dict[str, object]]:
    """Run real SQLite EXPLAIN QUERY PLAN checks for every hot query."""

    report: list[dict[str, object]] = []
    for name, sql in HOT_QUERIES.items():
        rows = conn.execute(f"EXPLAIN QUERY PLAN {sql}", PLAN_PARAMETERS[name]).fetchall()
        details = [str(row[3]) for row in rows]
        joined = " | ".join(details)
        uses_index_or_primary_key = any(
            "USING INDEX" in detail or "USING INTEGER PRIMARY KEY" in detail or "USING COVERING INDEX" in detail
            for detail in details
        )
        unexpected_scan = any(
            detail.startswith("SCAN ") and "USING COVERING INDEX" not in detail
            for detail in details
        )
        report.append(
            {
                "query": name,
                "plan": details,
                "uses_index_or_primary_key": uses_index_or_primary_key,
                "unexpected_full_scan": unexpected_scan,
                "passed": uses_index_or_primary_key and not unexpected_scan,
            }
        )
    return report
````

### File 14 — `04_APPLICATION/ecommerce-platform/platform/performance-load/src/performance_load/target.py` — NEW (file 14 of 15 for reference 55)

127.0.0.1-only threaded HTTP CRUD/order/outbox target with bounded SQLite connection pool and real transactional outbox/consumer projection.

````python
"""Real local loopback CRUD + transactional-outbox HTTP target.

The target binds only to 127.0.0.1, uses a real SQLite WAL database with a
bounded connection pool and persists products, orders, order lines, outbox
events and a consumer projection. It is a local timing/behavioural lab, not the
Java Spring services or a cloud deployment.
"""

from __future__ import annotations

import argparse
import json
import queue
import sqlite3
import sys
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Iterator
from urllib.parse import parse_qs, urlsplit

from .schema import apply_schema, configure_connection

MAX_BODY_BYTES = 65_536
SKU_RE = None


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _validate_sku(value: Any) -> str:
    import re

    if not isinstance(value, str) or not re.match(r"^[A-Za-z0-9._-]{3,64}$", value):
        raise ApiError(400, "Invalid SKU", "sku must match ^[A-Za-z0-9._-]{3,64}$")
    return value


def _validate_name(value: Any) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 120:
        raise ApiError(400, "Invalid name", "name must be a non-empty string up to 120 characters")
    return value


def _validate_price(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > 100_000_000:
        raise ApiError(400, "Invalid price_cents", "price_cents must be an integer between 0 and 100000000")
    return value


def _validate_customer(value: Any) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 64:
        raise ApiError(400, "Invalid customer_id", "customer_id must be a non-empty string up to 64 characters")
    return value


def _positive_int(raw: Any, label: str, *, minimum: int = 1, maximum: int | None = None) -> int:
    try:
        value = int(raw)
    except (TypeError, ValueError) as error:
        raise ApiError(400, f"Invalid {label}", f"{label} must be an integer") from error
    if value < minimum or (maximum is not None and value > maximum):
        suffix = f" and <= {maximum}" if maximum is not None else ""
        raise ApiError(400, f"Invalid {label}", f"{label} must be >= {minimum}{suffix}")
    return value


class ApiError(Exception):
    def __init__(self, status: int, title: str, detail: str) -> None:
        super().__init__(detail)
        self.status = status
        self.title = title
        self.detail = detail


class ConnectionPool:
    """Bounded real SQLite connection pool used by the loopback HTTP target."""

    def __init__(self, db_path: Path, size: int) -> None:
        if size < 1 or size > 64:
            raise ValueError("pool size must be between 1 and 64")
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._queue: queue.Queue[sqlite3.Connection] = queue.Queue(maxsize=size)
        self._connections: list[sqlite3.Connection] = []
        for _ in range(size):
            connection = sqlite3.connect(
                str(db_path),
                timeout=10.0,
                isolation_level=None,
                check_same_thread=False,
            )
            configure_connection(connection)
            apply_schema(connection)
            self._connections.append(connection)
            self._queue.put(connection)

    @contextmanager
    def acquire(self) -> Iterator[sqlite3.Connection]:
        try:
            connection = self._queue.get(timeout=10.0)
        except queue.Empty as error:
            raise ApiError(503, "Database pool exhausted", "no pooled connection available within 10 seconds") from error
        try:
            yield connection
        finally:
            self._queue.put(connection)

    def close(self) -> None:
        for _ in range(len(self._connections)):
            try:
                connection = self._queue.get_nowait()
            except queue.Empty:
                break
            connection.close()
        self._connections.clear()


def _product_from_row(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "sku": row["sku"],
        "name": row["name"],
        "price_cents": row["price_cents"],
        "status": row["status"],
        "version": row["version"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _order_from_row(row: sqlite3.Row, lines: list[sqlite3.Row]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "customer_id": row["customer_id"],
        "status": row["status"],
        "total_cents": row["total_cents"],
        "version": row["version"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "lines": [
            {
                "id": line["id"],
                "product_id": line["product_id"],
                "quantity": line["quantity"],
                "unit_price_cents": line["unit_price_cents"],
            }
            for line in lines
        ],
    }


def _insert_outbox(
    connection: sqlite3.Connection,
    *,
    aggregate_type: str,
    aggregate_id: int,
    event_type: str,
    payload: dict[str, Any],
    now: str,
) -> str:
    event_id = uuid.uuid4().hex
    connection.execute(
        """
        INSERT INTO outbox_events
          (event_id, aggregate_type, aggregate_id, event_type, payload, status, attempts, created_at)
        VALUES (?, ?, ?, ?, ?, 'PENDING', 0, ?)
        """,
        (event_id, aggregate_type, str(aggregate_id), event_type, json.dumps(payload, separators=(",", ":")), now),
    )
    return event_id


class LocalLoadServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address: tuple[str, int], pool: ConnectionPool) -> None:
        self.pool = pool
        super().__init__(address, LocalLoadHandler)


class LocalLoadHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server: LocalLoadServer

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_problem(self, status: int, title: str, detail: str) -> None:
        self._send_json(
            status,
            {
                "type": "https://example.invalid/problems/performance-load",
                "title": title,
                "status": status,
                "detail": detail,
            },
        )

    def _read_json(self) -> dict[str, Any]:
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            raise ApiError(400, "Missing body", "Content-Length is required")
        try:
            length = int(raw_length)
        except ValueError as error:
            raise ApiError(400, "Invalid Content-Length", "Content-Length must be an integer") from error
        if length <= 0 or length > MAX_BODY_BYTES:
            raise ApiError(400, "Invalid body size", f"body must be 1-{MAX_BODY_BYTES} bytes")
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ApiError(400, "Invalid JSON", "request body must be valid UTF-8 JSON") from error
        if not isinstance(payload, dict):
            raise ApiError(400, "Invalid JSON", "request body must be a JSON object")
        return payload

    def _discard_optional_body(self) -> None:
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            return
        try:
            length = int(raw_length)
        except ValueError as error:
            raise ApiError(400, "Invalid Content-Length", "Content-Length must be an integer") from error
        if length < 0 or length > MAX_BODY_BYTES:
            raise ApiError(400, "Invalid body size", f"body must be <= {MAX_BODY_BYTES} bytes")
        if length > 0:
            self.rfile.read(length)

    def _dispatch(self, method: str) -> None:
        try:
            self._handle(method)
        except ApiError as error:
            self._send_problem(error.status, error.title, error.detail)
        except sqlite3.Error as error:
            self._send_problem(503, "Database unavailable", f"local SQLite operation failed: {type(error).__name__}")
        except Exception:
            self._send_problem(500, "Internal local target error", "unexpected error in local performance target")

    def do_GET(self) -> None:
        self._dispatch("GET")

    def do_POST(self) -> None:
        self._dispatch("POST")

    def do_PATCH(self) -> None:
        self._dispatch("PATCH")

    def do_DELETE(self) -> None:
        self._dispatch("DELETE")

    def _handle(self, method: str) -> None:
        parsed = urlsplit(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        segments = [segment for segment in path.split("/") if segment]

        if method == "GET" and path == "/health/live":
            self._send_json(200, {"status": "UP"})
            return
        if method == "GET" and path == "/health/ready":
            with self.server.pool.acquire() as connection:
                connection.execute("SELECT 1").fetchone()
            self._send_json(200, {"status": "UP", "database": "sqlite-wal"})
            return
        if method == "POST" and path == "/v1/products":
            self._create_product()
            return
        if method == "GET" and path == "/v1/products":
            self._list_products(query)
            return
        if segments[:2] == ["v1", "products"] and len(segments) == 3:
            product_id = _positive_int(segments[2], "product id")
            if method == "GET":
                self._get_product(product_id)
                return
            if method == "PATCH":
                self._update_product(product_id)
                return
            if method == "DELETE":
                self._delete_product(product_id)
                return
        if method == "POST" and path == "/v1/orders":
            self._create_order()
            return
        if method == "GET" and path == "/v1/orders":
            self._list_orders(query)
            return
        if segments[:2] == ["v1", "orders"] and len(segments) == 3 and method == "GET":
            self._get_order(_positive_int(segments[2], "order id"))
            return
        if method == "POST" and path == "/v1/outbox/drain":
            self._drain_outbox(query)
            return
        if method == "GET" and path == "/v1/outbox/stats":
            self._outbox_stats()
            return
        self._send_problem(404, "Not found", "no local load endpoint matches this path and method")

    def _create_product(self) -> None:
        payload = self._read_json()
        sku = _validate_sku(payload.get("sku"))
        name = _validate_name(payload.get("name"))
        price = _validate_price(payload.get("price_cents"))
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                cursor = connection.execute(
                    """
                    INSERT INTO products (sku, name, price_cents, status, version, created_at, updated_at)
                    VALUES (?, ?, ?, 'ACTIVE', 1, ?, ?)
                    """,
                    (sku, name, price, now, now),
                )
                product_id = int(cursor.lastrowid)
                event_id = _insert_outbox(
                    connection,
                    aggregate_type="Product",
                    aggregate_id=product_id,
                    event_type="ProductCreated",
                    payload={"productId": product_id, "sku": sku, "priceCents": price},
                    now=now,
                )
                connection.execute("COMMIT")
            except sqlite3.IntegrityError as error:
                connection.execute("ROLLBACK")
                raise ApiError(409, "Product conflict", "sku must be unique") from error
            except Exception:
                connection.execute("ROLLBACK")
                raise
            row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            self._send_json(201, {"product": _product_from_row(row), "event_id": event_id})

    def _get_product(self, product_id: int) -> None:
        with self.server.pool.acquire() as connection:
            row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        if row is None:
            raise ApiError(404, "Product not found", "product does not exist")
        self._send_json(200, {"product": _product_from_row(row)})

    def _update_product(self, product_id: int) -> None:
        payload = self._read_json()
        expected_version = payload.get("expected_version")
        if expected_version is not None:
            expected_version = _positive_int(expected_version, "expected_version")
        updates: dict[str, Any] = {}
        if "name" in payload:
            updates["name"] = _validate_name(payload["name"])
        if "price_cents" in payload:
            updates["price_cents"] = _validate_price(payload["price_cents"])
        if not updates:
            raise ApiError(400, "No updates", "provide at least name or price_cents")
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
                if row is None:
                    raise ApiError(404, "Product not found", "product does not exist")
                if row["status"] == "DELETED":
                    raise ApiError(409, "Product deleted", "deleted products cannot be updated")
                if expected_version is not None and row["version"] != expected_version:
                    raise ApiError(409, "Version conflict", "expected_version does not match current product version")
                name = updates.get("name", row["name"])
                price = updates.get("price_cents", row["price_cents"])
                connection.execute(
                    "UPDATE products SET name = ?, price_cents = ?, version = version + 1, updated_at = ? WHERE id = ?",
                    (name, price, now, product_id),
                )
                event_id = _insert_outbox(
                    connection,
                    aggregate_type="Product",
                    aggregate_id=product_id,
                    event_type="ProductUpdated",
                    payload={"productId": product_id, "version": row["version"] + 1, "priceCents": price},
                    now=now,
                )
                connection.execute("COMMIT")
            except ApiError:
                connection.execute("ROLLBACK")
                raise
            except Exception:
                connection.execute("ROLLBACK")
                raise
            updated = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            self._send_json(200, {"product": _product_from_row(updated), "event_id": event_id})

    def _delete_product(self, product_id: int) -> None:
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
                if row is None:
                    raise ApiError(404, "Product not found", "product does not exist")
                if row["status"] != "DELETED":
                    connection.execute(
                        "UPDATE products SET status = 'DELETED', version = version + 1, updated_at = ? WHERE id = ?",
                        (now, product_id),
                    )
                    event_id = _insert_outbox(
                        connection,
                        aggregate_type="Product",
                        aggregate_id=product_id,
                        event_type="ProductDeleted",
                        payload={"productId": product_id, "version": row["version"] + 1},
                        now=now,
                    )
                else:
                    event_id = None
                connection.execute("COMMIT")
            except ApiError:
                connection.execute("ROLLBACK")
                raise
            except Exception:
                connection.execute("ROLLBACK")
                raise
            updated = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            self._send_json(200, {"product": _product_from_row(updated), "event_id": event_id})

    def _list_products(self, query: dict[str, list[str]]) -> None:
        limit = _positive_int(query.get("limit", ["20"])[0], "limit", minimum=1, maximum=100)
        cursor_raw = query.get("cursor", [None])[0]
        cursor = None if cursor_raw in (None, "") else _positive_int(cursor_raw, "cursor")
        with self.server.pool.acquire() as connection:
            if cursor is None:
                rows = connection.execute(
                    """
                    SELECT * FROM products WHERE status = 'ACTIVE'
                    ORDER BY id DESC LIMIT ?
                    """,
                    (limit + 1,),
                ).fetchall()
            else:
                rows = connection.execute(
                    """
                    SELECT * FROM products WHERE status = 'ACTIVE' AND id < ?
                    ORDER BY id DESC LIMIT ?
                    """,
                    (cursor, limit + 1),
                ).fetchall()
        has_more = len(rows) > limit
        page = rows[:limit]
        next_cursor = page[-1]["id"] if has_more and page else None
        self._send_json(
            200,
            {
                "items": [_product_from_row(row) for row in page],
                "next_cursor": next_cursor,
                "has_more": has_more,
            },
        )

    def _create_order(self) -> None:
        payload = self._read_json()
        customer_id = _validate_customer(payload.get("customer_id"))
        raw_items = payload.get("items")
        if not isinstance(raw_items, list) or not 1 <= len(raw_items) <= 20:
            raise ApiError(400, "Invalid items", "items must contain 1-20 entries")
        items: list[tuple[int, int]] = []
        for raw in raw_items:
            if not isinstance(raw, dict):
                raise ApiError(400, "Invalid items", "each item must be an object")
            product_id = _positive_int(raw.get("product_id"), "product_id")
            quantity = _positive_int(raw.get("quantity"), "quantity", minimum=1, maximum=100)
            items.append((product_id, quantity))
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                lines_to_insert: list[tuple[int, int, int]] = []
                total_cents = 0
                for product_id, quantity in items:
                    product = connection.execute(
                        "SELECT * FROM products WHERE id = ? AND status = 'ACTIVE'", (product_id,)
                    ).fetchone()
                    if product is None:
                        raise ApiError(409, "Product unavailable", f"product {product_id} is not active")
                    unit_price = int(product["price_cents"])
                    total_cents += unit_price * quantity
                    lines_to_insert.append((product_id, quantity, unit_price))
                order_cursor = connection.execute(
                    """
                    INSERT INTO orders (customer_id, status, total_cents, version, created_at, updated_at)
                    VALUES (?, 'CREATED', ?, 1, ?, ?)
                    """,
                    (customer_id, total_cents, now, now),
                )
                order_id = int(order_cursor.lastrowid)
                for product_id, quantity, unit_price in lines_to_insert:
                    connection.execute(
                        """
                        INSERT INTO order_lines (order_id, product_id, quantity, unit_price_cents)
                        VALUES (?, ?, ?, ?)
                        """,
                        (order_id, product_id, quantity, unit_price),
                    )
                event_id = _insert_outbox(
                    connection,
                    aggregate_type="Order",
                    aggregate_id=order_id,
                    event_type="OrderCreated",
                    payload={
                        "orderId": order_id,
                        "customerId": customer_id,
                        "totalCents": total_cents,
                        "items": [
                            {"productId": product_id, "quantity": quantity, "unitPriceCents": unit_price}
                            for product_id, quantity, unit_price in lines_to_insert
                        ],
                    },
                    now=now,
                )
                connection.execute("COMMIT")
            except ApiError:
                connection.execute("ROLLBACK")
                raise
            except Exception:
                connection.execute("ROLLBACK")
                raise
            order_row = connection.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            line_rows = connection.execute(
                "SELECT * FROM order_lines WHERE order_id = ? ORDER BY id", (order_id,)
            ).fetchall()
            self._send_json(201, {"order": _order_from_row(order_row, line_rows), "event_id": event_id})

    def _get_order(self, order_id: int) -> None:
        with self.server.pool.acquire() as connection:
            row = connection.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            if row is None:
                raise ApiError(404, "Order not found", "order does not exist")
            lines = connection.execute(
                "SELECT * FROM order_lines WHERE order_id = ? ORDER BY id", (order_id,)
            ).fetchall()
        self._send_json(200, {"order": _order_from_row(row, lines)})

    def _list_orders(self, query: dict[str, list[str]]) -> None:
        limit = _positive_int(query.get("limit", ["20"])[0], "limit", minimum=1, maximum=100)
        status = query.get("status", [None])[0]
        if status is not None and (not status or len(status) > 32):
            raise ApiError(400, "Invalid status", "status must be a bounded non-empty string")
        cursor_raw = query.get("cursor", [None])[0]
        cursor = None if cursor_raw in (None, "") else _positive_int(cursor_raw, "cursor")
        with self.server.pool.acquire() as connection:
            if status is not None and cursor is not None:
                rows = connection.execute(
                    "SELECT * FROM orders WHERE status = ? AND id < ? ORDER BY id DESC LIMIT ?",
                    (status, cursor, limit + 1),
                ).fetchall()
            elif status is not None:
                rows = connection.execute(
                    "SELECT * FROM orders WHERE status = ? ORDER BY id DESC LIMIT ?",
                    (status, limit + 1),
                ).fetchall()
            elif cursor is not None:
                rows = connection.execute(
                    "SELECT * FROM orders WHERE id < ? ORDER BY id DESC LIMIT ?",
                    (cursor, limit + 1),
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit + 1,)
                ).fetchall()
        has_more = len(rows) > limit
        page = rows[:limit]
        next_cursor = page[-1]["id"] if has_more and page else None
        self._send_json(
            200,
            {
                "items": [
                    {
                        "id": row["id"],
                        "customer_id": row["customer_id"],
                        "status": row["status"],
                        "total_cents": row["total_cents"],
                        "version": row["version"],
                        "created_at": row["created_at"],
                        "updated_at": row["updated_at"],
                    }
                    for row in page
                ],
                "next_cursor": next_cursor,
                "has_more": has_more,
            },
        )

    def _drain_outbox(self, query: dict[str, list[str]]) -> None:
        self._discard_optional_body()
        limit = _positive_int(query.get("limit", ["100"])[0], "limit", minimum=1, maximum=500)
        now = utc_now()
        with self.server.pool.acquire() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                rows = connection.execute(
                    """
                    SELECT * FROM outbox_events WHERE status = 'PENDING' ORDER BY id LIMIT ?
                    """,
                    (limit,),
                ).fetchall()
                for row in rows:
                    connection.execute(
                        """
                        UPDATE outbox_events
                        SET status = 'PUBLISHED', attempts = attempts + 1, published_at = ?
                        WHERE id = ? AND status = 'PENDING'
                        """,
                        (now, row["id"]),
                    )
                    connection.execute(
                        """
                        INSERT OR IGNORE INTO consumer_projection (event_id, aggregate_id, event_type, processed_at)
                        VALUES (?, ?, ?, ?)
                        """,
                        (row["event_id"], row["aggregate_id"], row["event_type"], now),
                    )
                remaining = connection.execute(
                    "SELECT COUNT(*) AS total FROM outbox_events WHERE status = 'PENDING'"
                ).fetchone()["total"]
                connection.execute("COMMIT")
            except Exception:
                connection.execute("ROLLBACK")
                raise
        self._send_json(200, {"drained": len(rows), "remaining": int(remaining)})

    def _outbox_stats(self) -> None:
        with self.server.pool.acquire() as connection:
            rows = connection.execute(
                "SELECT status, COUNT(*) AS total FROM outbox_events GROUP BY status ORDER BY status"
            ).fetchall()
            projected = connection.execute("SELECT COUNT(*) AS total FROM consumer_projection").fetchone()["total"]
            products = connection.execute("SELECT COUNT(*) AS total FROM products").fetchone()["total"]
            orders = connection.execute("SELECT COUNT(*) AS total FROM orders").fetchone()["total"]
        by_status = {row["status"]: int(row["total"]) for row in rows}
        self._send_json(
            200,
            {
                "outbox_by_status": by_status,
                "outbox_pending": by_status.get("PENDING", 0),
                "outbox_published": by_status.get("PUBLISHED", 0),
                "consumer_projected": int(projected),
                "products_total": int(products),
                "orders_total": int(orders),
            },
        )


def create_server(db_path: Path, *, port: int = 0, pool_size: int = 8) -> LocalLoadServer:
    pool = ConnectionPool(db_path, pool_size)
    try:
        return LocalLoadServer(("127.0.0.1", port), pool)
    except Exception:
        pool.close()
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local loopback CRUD/outbox load target")
    parser.add_argument("--db", required=True, help="SQLite database path (temporary disposable file preferred)")
    parser.add_argument("--port", type=int, default=0, help="Loopback port; 0 selects an ephemeral port")
    parser.add_argument("--pool-size", type=int, default=8, help="Bounded SQLite connection pool size")
    args = parser.parse_args(argv)
    if args.port < 0 or args.port > 65_535:
        print("invalid port", file=sys.stderr)
        return 2
    server = create_server(Path(args.db), port=args.port, pool_size=args.pool_size)
    try:
        print(
            json.dumps({"status": "READY", "host": "127.0.0.1", "port": server.server_address[1], "pool_size": args.pool_size}),
            flush=True,
        )
        server.serve_forever(poll_interval=0.05)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        server.pool.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 15 — `04_APPLICATION/ecommerce-platform/platform/performance-load/tests/test_performance_load.py` — NEW (file 15 of 15 for reference 55)

12 offline/real-loopback tests: capacity formulas/validation, SQLite schema/plans, percentile/stats, fixture honesty and real HTTP smoke/crud/mixed scenarios.

````python
#!/usr/bin/env python3
"""Offline and real-loopback tests for the reference 55 performance-load lab.

No cloud SDK, cloud credential or external network is used. The integration
tests start the real local SQLite-WAL HTTP target on 127.0.0.1 with an
ephemeral port and temporary database.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import sys
import tempfile
import threading
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from performance_load.capacity import (
    CapacityInputError,
    calculate_dynamodb_capacity,
    calculate_hikari_pool,
)
from performance_load.harness import (
    HttpClient,
    StatsCollector,
    percentile,
    run_crud,
    run_mixed_duration,
    run_smoke,
)
from performance_load.schema import apply_schema, configure_connection, query_plan_report
from performance_load.target import create_server


class CapacityReviewTests(unittest.TestCase):
    def test_hikari_pool_budget_is_explicit_and_feasible(self) -> None:
        plan = calculate_hikari_pool(
            max_connections=100,
            reserved_admin_connections=5,
            safety_margin_ratio=0.2,
            service_count=8,
            per_service_min_idle=2,
        )
        self.assertEqual(plan.safety_margin_connections, 20)
        self.assertEqual(plan.usable_connections, 75)
        self.assertEqual(plan.per_service_max_pool, 9)
        self.assertEqual(plan.minimum_required_connections, 21)
        self.assertTrue(plan.feasible)
        self.assertIn("9 pooled connections", plan.recommendation)

    def test_hikari_pool_infeasible_and_invalid_inputs(self) -> None:
        plan = calculate_hikari_pool(
            max_connections=20,
            reserved_admin_connections=5,
            safety_margin_ratio=0.2,
            service_count=8,
            per_service_min_idle=2,
        )
        self.assertEqual(plan.usable_connections, 11)
        self.assertEqual(plan.per_service_max_pool, 1)
        self.assertFalse(plan.feasible)
        self.assertIn("Infeasible", plan.recommendation)
        for kwargs in (
            {"max_connections": 0},
            {"max_connections": 100, "reserved_admin_connections": -1},
            {"max_connections": 100, "safety_margin_ratio": 0.0},
            {"max_connections": 100, "safety_margin_ratio": 1.0},
            {"max_connections": 100, "service_count": 0},
            {"max_connections": 100, "per_service_min_idle": -1},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(CapacityInputError):
                calculate_hikari_pool(**kwargs)

    def test_dynamodb_capacity_formula_and_hot_partition_flag(self) -> None:
        plan = calculate_dynamodb_capacity(
            item_size_bytes=2048,
            reads_per_second=500,
            writes_per_second=200,
            strongly_consistent_reads=True,
            gsi_count=2,
            gsi_projection_multiplier=1.0,
            target_utilization=0.7,
            partition_key_cardinality=50,
        )
        self.assertEqual(plan.estimated_rcu, 500.0)
        self.assertEqual(plan.estimated_wcu, 1200.0)
        self.assertEqual(plan.provisioned_rcu, 715)
        self.assertEqual(plan.provisioned_wcu, 1715)
        self.assertTrue(plan.hot_partition_risk)
        eventual = calculate_dynamodb_capacity(
            item_size_bytes=4096,
            reads_per_second=100,
            writes_per_second=0,
            strongly_consistent_reads=False,
            gsi_count=0,
            partition_key_cardinality=1000,
        )
        self.assertEqual(eventual.estimated_rcu, 50.0)
        self.assertEqual(eventual.estimated_wcu, 0.0)
        self.assertFalse(eventual.hot_partition_risk)

    def test_dynamodb_capacity_invalid_inputs(self) -> None:
        for kwargs in (
            {"item_size_bytes": 0, "reads_per_second": 1, "writes_per_second": 1},
            {"item_size_bytes": 100, "reads_per_second": -1, "writes_per_second": 1},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": -1},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": 1, "gsi_count": -1},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": 1, "gsi_projection_multiplier": -1},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": 1, "target_utilization": 0},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": 1, "partition_key_cardinality": 0},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(CapacityInputError):
                calculate_dynamodb_capacity(**kwargs)


class SchemaAndQueryPlanTests(unittest.TestCase):
    def test_real_sqlite_query_plans_use_indexes_for_hot_queries(self) -> None:
        temp_dir = Path(tempfile.mkdtemp(prefix="perf55-schema-"))
        try:
            connection = sqlite3.connect(str(temp_dir / "plan.sqlite3"), isolation_level=None)
            try:
                configure_connection(connection)
                apply_schema(connection)
                apply_schema(connection)
                report = query_plan_report(connection)
            finally:
                connection.close()
            self.assertEqual(len(report), 7)
            for item in report:
                with self.subTest(query=item["query"]):
                    self.assertTrue(item["passed"], item)
                    self.assertTrue(item["uses_index_or_primary_key"], item)
                    self.assertFalse(item["unexpected_full_scan"], item)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_schema_constraints_enforce_positive_prices_and_unique_sku(self) -> None:
        connection = sqlite3.connect(":memory:")
        try:
            configure_connection(connection)
            apply_schema(connection)
            connection.execute(
                "INSERT INTO products (sku, name, price_cents, status, version, created_at, updated_at) "
                "VALUES (?, ?, ?, 'ACTIVE', 1, 'now', 'now')",
                ("SKU-001", "Product", 100),
            )
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    "INSERT INTO products (sku, name, price_cents, status, version, created_at, updated_at) "
                    "VALUES (?, ?, ?, 'ACTIVE', 1, 'now', 'now')",
                    ("SKU-001", "Duplicate", 100),
                )
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    "INSERT INTO products (sku, name, price_cents, status, version, created_at, updated_at) "
                    "VALUES (?, ?, ?, 'ACTIVE', 1, 'now', 'now')",
                    ("SKU-002", "Negative", -1),
                )
            connection.commit()
        finally:
            connection.close()


class HarnessMathAndStatsTests(unittest.TestCase):
    def test_nearest_rank_percentile(self) -> None:
        values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
        self.assertEqual(percentile([], 95), 0.0)
        self.assertEqual(percentile(values, 0), 1.0)
        self.assertEqual(percentile(values, 50), 5.0)
        self.assertEqual(percentile(values, 95), 10.0)
        self.assertEqual(percentile(values, 100), 10.0)

    def test_stats_collector_records_errors_and_statuses(self) -> None:
        collector = StatsCollector()
        collector.record("get_product", 200, 1.5)
        collector.record("get_product", 404, 2.5, "unexpected status 404")
        collector.record_error("transport", "TimeoutError: synthetic")
        snapshot = collector.snapshot()
        self.assertEqual(snapshot["total_requests"], 3)
        self.assertEqual(snapshot["total_errors"], 2)
        self.assertEqual(snapshot["status_counts"]["404"], 1)
        self.assertEqual(snapshot["status_counts"]["network_error"], 1)
        self.assertEqual(len(snapshot["errors"]), 2)

    def test_profile_config_and_capacity_fixture_are_honest(self) -> None:
        profiles = json.loads((PROJECT_ROOT / "config" / "lab_profiles.json").read_text(encoding="utf-8"))
        self.assertEqual(profiles["reference"], "55")
        self.assertEqual(profiles["loopback_bind"], "127.0.0.1")
        self.assertEqual(set(profiles["profiles"]), {"smoke", "crud", "stress", "soak"})
        self.assertEqual(
            profiles["validation"]["profiles"], ["smoke", "crud", "stress", "soak"]
        )
        for name, profile in profiles["profiles"].items():
            with self.subTest(profile=name):
                self.assertIn(profile["type"], {"smoke", "crud", "mixed_duration"})
                self.assertGreater(profile["max_p95_ms"], 0)
                self.assertEqual(profile["max_error_rate"], 0.0)
        fixture = json.loads(
            (PROJECT_ROOT / "fixtures" / "capacity_review.json").read_text(encoding="utf-8")
        )
        self.assertEqual(fixture["reference"], "55")
        self.assertEqual(fixture["cloud_actions"], "NOT EXECUTED")
        self.assertIn("NOT A CLOUD BENCHMARK", fixture["status"])
        self.assertEqual(fixture["hikari_review"]["service_count"], 8)
        self.assertEqual(fixture["dynamodb_review"]["gsi_count"], 2)


class LoopbackTargetIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = Path(tempfile.mkdtemp(prefix="perf55-test-"))
        self.server = create_server(self.temp_dir / "target.sqlite3", port=0, pool_size=4)
        self.port = int(self.server.server_address[1])
        self.thread = threading.Thread(
            target=self.server.serve_forever,
            kwargs={"poll_interval": 0.02},
            daemon=True,
        )
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.thread.join(timeout=5)
        self.server.server_close()
        self.server.pool.close()
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_smoke_against_real_loopback_http_and_sqlite_wal(self) -> None:
        collector, elapsed, invariants = run_smoke(
            "127.0.0.1", self.port, {"type": "smoke"}
        )
        snapshot = collector.snapshot()
        self.assertEqual(snapshot["total_errors"], 0)
        self.assertEqual(snapshot["total_requests"], 12)
        self.assertEqual(snapshot["status_counts"].get("200", 0) + snapshot["status_counts"].get("201", 0), 12)
        self.assertGreater(elapsed, 0)
        self.assertEqual(invariants["order_total_cents"], 3198)
        self.assertGreaterEqual(invariants["drained_events"], 1)
        self.assertGreaterEqual(invariants["outbox_stats"]["consumer_projected"], 1)

    def test_invalid_and_duplicate_requests_return_problem_statuses(self) -> None:
        client = HttpClient("127.0.0.1", self.port)
        try:
            status, payload = client.request(
                "POST", "/v1/products", {"sku": "bad sku", "name": "x", "price_cents": 10}
            )
            self.assertEqual(status, 400)
            self.assertEqual(payload["status"], 400)
            created_status, _ = client.request(
                "POST", "/v1/products", {"sku": "UNIQUE-001", "name": "Valid", "price_cents": 10}
            )
            self.assertEqual(created_status, 201)
            duplicate_status, duplicate_payload = client.request(
                "POST", "/v1/products", {"sku": "UNIQUE-001", "name": "Duplicate", "price_cents": 10}
            )
            self.assertEqual(duplicate_status, 409)
            self.assertEqual(duplicate_payload["title"], "Product conflict")
            missing_status, _ = client.request("GET", "/v1/products/999999")
            self.assertEqual(missing_status, 404)
            bad_order_status, _ = client.request(
                "POST", "/v1/orders", {"customer_id": "c", "items": []}
            )
            self.assertEqual(bad_order_status, 400)
        finally:
            client.close()

    def test_crud_and_mixed_duration_profiles_measure_real_requests(self) -> None:
        crud_collector, crud_elapsed, crud_extra = run_crud(
            "127.0.0.1",
            self.port,
            {"type": "crud", "cycles_per_worker": 1, "concurrency": 2},
        )
        crud_snapshot = crud_collector.snapshot()
        self.assertEqual(crud_snapshot["total_errors"], 0)
        self.assertEqual(crud_snapshot["total_requests"], 18)
        self.assertEqual(crud_extra["concurrency"], 2)
        self.assertGreater(crud_elapsed, 0)
        mixed_collector, mixed_elapsed, mixed_extra = run_mixed_duration(
            "127.0.0.1",
            self.port,
            {"type": "mixed_duration", "duration_seconds": 0.4, "concurrency": 2},
        )
        mixed_snapshot = mixed_collector.snapshot()
        self.assertEqual(mixed_snapshot["total_errors"], 0)
        self.assertGreater(mixed_snapshot["total_requests"], 0)
        self.assertEqual(mixed_extra["concurrency"], 2)
        self.assertGreater(mixed_elapsed, 0)


if __name__ == "__main__":
    unittest.main()
````


## Local validation evidence

All commands below were executed locally/real-loopback on 2026-12-18 on the workspace root. The target bound only to `127.0.0.1` with an ephemeral port and a temporary disposable SQLite WAL database; no cloud credential, cloud CLI, Docker daemon, PostgreSQL/DynamoDB/Kafka service or external network was used. The full profiles and cloud lab procedures were not executed; only validation-scaled profiles were executed by the offline gate (individual full local profiles can be run with `--profile`/`--all`).

| Check | Actual command | Actual local result | Cloud actions |
|---|---|---|---|
| Tool versions | `python3 --version`; SQLite from Python | Python `3.12.12`; SQLite `3.54.1` on this macOS host | None |
| One-shot offline gate | `bash 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run-local-validation.sh` | Exit `0`; all 8 stages passed (syntax/JSON, scan, 12 tests, real validation profiles, 7/7 query plans, capacity calculations, secret scan, reference 55 doc/map); temp DB and evidence removed | **NOT EXECUTED** |
| Python tests | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/performance-load/tests -p 'test_*.py' -v` | `Ran 12 tests ... OK` including real loopback HTTP/SQLite-WAL smoke/crud/mixed integration | None |
| Project scanner | `python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/scan_project.py` | Scanner passed; no hardcoded secrets, DB/state/plan files, task markers or suppressions (actual count printed by runner) | None |
| Real loopback validation profiles | `python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/run_load_lab.py --validation --output <temp>/load-evidence.json` | All `smoke`, `crud`, `stress`, `soak` profiles passed with 0 errors and lab SLO passed; actual measured summary below | **NOT EXECUTED** (no cloud load) |
| Real SQLite query plans | `python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/analyze_query_plans.py` | `queries_checked: 7`, `queries_passed: 7`; all use index/primary key and `unexpected_full_scan: false`; `cloud_actions: NOT EXECUTED` | None |
| Capacity review fixture | Runner stage 6 uses `fixtures/capacity_review.json` + `capacity.py` | Hikari feasible per-service pool 9; DynamoDB estimated RCU 500/WCU 1200, provisioned RCU 715/WCU 1715, hot partition risk true; assumption-based only | **NOT EXECUTED** |
| Existing secret-scan gate | `python3 04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py --root 04_APPLICATION/ecommerce-platform/platform/performance-load` | Passed (plus canary self-test) with no state/secret files in package | None |
| Exact documentation validator | `python3 04_APPLICATION/ecommerce-platform/platform/performance-load/scripts/verify_reference_55.py` | `REFERENCE 55 VALIDATION PASSED: 15/15 exact full-file sections, 10 numbered Mermaid diagrams, local loopback/SQLite/outbox guardrails, config/fixture honesty, capacity calculations, no DB/cache residue, turn record at end, map row 55/rows 54/53/52/51/51A preserved and pointer 56.` and `Service map table-width check: 0 errors.` | None |
| Mermaid render | `/opt/homebrew/bin/mmdc -i <temp-diagram>.mmd -o <temp>.svg` for each of 10 blocks in temporary directory | `10/10` diagrams rendered without parse errors; temp output removed | None |
| Residue check | `find`/`git status` checks for `__pycache__`, SQLite/DB files, temp evidence, `.terraform`/state/plan files | No DB/cache/state residue in package; temp validation DB/evidence removed; target stopped | None |

**Measured local evidence from the actual validation-scaled run (run-specific loopback values, not production SLO claims):**

| Profile | Mode/parameters | Total requests | Errors | Throughput req/s | p50 ms | p95 ms | p99 ms | Lab SLO |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `smoke` | single worker end-to-end check | 12 | 0 | 2140.5 | 0.233 | 2.634 | 2.634 | PASS |
| `crud` | 4 workers x 2 cycles per worker | 72 | 0 | 4030.838 | 0.259 | 2.207 | 10.375 | PASS |
| `stress` | 8 workers x 2.0 seconds mixed duration | 17172 | 0 | 8407.458 | 0.169 | 1.666 | 10.376 | PASS |
| `soak` | 4 workers x 2.0 seconds mixed duration | 16029 | 0 | 7994.169 | 0.166 | 1.572 | 4.211 | PASS |

**Actual final outbox stats for that local run:** `consumer_projected=9489`, `outbox_published=9489`, `outbox_pending=7`, `products_total=17`, `orders_total=6094`; target database size approximately `10,473,512` bytes including WAL/SHM at measurement time. These values come from actual local HTTP/SQLite requests; they depend on host speed, load, and validation scaling and **must not be used as production/cloud capacity or SLO claims**. The full configured profiles (`stress` 10s x16, `soak` 15s x4) were not part of the validation gate run, and all cloud/paid labs remain **NOT EXECUTED**.

## Warnings, limitations and honest gap register

| # | Gap / warning | What is true now | Risk if ignored | Required action before any production/cloud claim |
|---:|---|---|---|---|
| 1 | Loopback SQLite is not PostgreSQL/DynamoDB/Kafka/cloud | Local results come from single-node SQLite WAL over `127.0.0.1` and Python HTTP. | Transferring local throughput/latency to production or claiming cloud parity. | Treat local results as harness/schema evidence only; run approved real cloud labs and capture actual metrics. |
| 2 | No cloud/paid lab executed | Every cloud/paid lab step (PostgreSQL plans/Hikari, cloud load, DynamoDB/GSI/hot-key, Kafka/outbox lag, dashboards, teardown/residual) is `NOT EXECUTED`. | Fake cloud SLO/capacity evidence or surprise spend. | Record approval/budget/stop thresholds, run serial cloud procedure, update doc 55 only with real output. |
| 3 | Local target is not the Java services | Target is a synthetic catalogue/order/outbox slice; Java services, checkout saga, inventory/payment/auth/BFF and real schema/migrations are not loaded. | Missing real service bottlenecks, locks, GC, thread pools, HTTP clients or auth costs. | Run approved service-level load against real services and dependencies in a disposable lab. |
| 4 | Localhost timing excludes production path | No TLS, DNS/RTT, proxies, WAF/ALB/API Gateway, cloud DB network, CPU/memory limits, multi-AZ or failover. | Optimistic latency/throughput and hidden tail-latency/cloud throttling. | Measure full approved path with real load generator and SLO tooling; include failure/backpressure drills. |
| 5 | Lab thresholds are not production SLOs | `max_p95_ms=5000`, `max_error_rate=0.0` are local acceptance checks only. | Misrepresenting local pass as production SLO/SLA. | Define explicit production SLOs with owners and evidence from approved environment; never invent targets. |
| 6 | SQLite query plans are not PostgreSQL plans | 7/7 SQLite `EXPLAIN QUERY PLAN` checks pass using local indexes; row volumes/data distribution tiny. | Wrong index assumptions, seq scans, bloat/vacuum/statistics or lock contention in PostgreSQL. | Run `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`/index review at approved real row volume; review autovacuum/bloat/locks. |
| 7 | Hikari calculator is assumption-based | Hikari fixture computes per-service pool 9 from 100 connections/5 admin/20% margin/8 services; bounded SQLite pool is not HikariCP. | Pool oversubscription/exhaustion or underestimated minimum idle/queueing. | Verify actual DB `max_connections`, Hikari config/timeouts/leaks, measured pool usage and timeouts in approved lab. |
| 8 | DynamoDB calculator is assumption-based | RCU/WCU/GSI/hot-risk values are formulas from fixture assumptions; no DynamoDB table/call/measurement occurred. | Surprise throttling, hot partition, GSI write amplification or cost blowout. | Review real access patterns, item sizes, on-demand/provisioned mode, GSIs and hot keys in approved AWS lab; measure throttles/cost. |
| 9 | Kafka/outbox lag not measured | Local target drains a SQLite outbox into idempotent consumer projection; no Kafka broker/relay/partitions/consumer groups/replication/DLQ/replay. | Assuming Kafka lag/exactly-once/delivery behavior from local pending count. | Run approved Kafka/Confluent throughput/lag/DLQ/replay lab with real relays/consumers and capture lag metrics. |
| 10 | Capacity/duration scaling | Validation-scaled runs are short (2s stress/soak, 2 cycles crud); no long soak, memory-growth or failure-injection profile. | Missing memory leaks, pool degradation, disk growth or burst behavior. | Run longer local/approved full profiles with monitoring and bounded disk cleanup; include failure/backpressure/chaos drills. |
| 11 | Evidence cleanup/residue | Runner deletes temp DB/evidence and stops target; evidence currently lives in terminal/doc, optional JSON is temp unless user saves it. | Losing reproducible artifacts or leaving local DB/temp files. | Save approved evidence path deliberately, preserve only needed summaries, never commit DB/temp files; scanner checks residue. |
| 12 | No cost/teardown guarantee | Local lab has no cloud cost; cloud lab could create real charges and residues; billing lag/recovery windows exist. | Claiming zero cost or leaving paid resources/load impact. | Approval/budget/stop thresholds, typed teardown approval, reviewed destroy/rollback, residual/cost check; never claim zero cost. |
| 13 | No cross-cloud equivalence/parity | SQLite/loopback lab is not AWS/Azure/GCP parity proof and cannot establish feature parity or cross-cloud equivalence. | Copying local numbers or assumptions into cloud architecture decisions. | Use provider-native approved labs and document non-equivalences; keep local lab clearly labeled. |
| 14 | Earlier references preserved | References `01`–`54` and optional `51A` are not rewritten; only map tracker is updated. | Scope creep/overwriting validated work. | Continue strict numbered order at reference `56`; create new numbered references. |

## Cloud-only lab procedure (documented only, NOT EXECUTED)

> **STOP — explicit human approval required before any cloud/paid performance lab.** Record the AWS account/region/environment, budget amount and expiry, approved load-generator source, synthetic-only data rule, load ramp/ceiling/duration, stop thresholds (error rate, p95, budget), named owner, and teardown owner/approver; confirm reference 44/45/46/52 gates as relevant. Do not use production data, production/shared endpoints or unapproved external load generators. **Every command/action in this section is NOT EXECUTED.**

### Cloud preconditions and approval gate (human-owned)

| Precondition | Required recorded value | Why it matters | Current status |
|---|---|---|---|
| Environment/ownership | Approved AWS account/region/environment, deployed reference 45/46 runtime scope, named load owner and teardown owner | Prevents wrong-environment/load impact and orphaned resources. | **NOT EXECUTED** |
| Budget/stop thresholds | Approved budget and expiry, error/p95/throughput stop thresholds, kill-switch/abort procedure | Prevents runaway load/cost and cascading failures. | **NOT EXECUTED** |
| Synthetic data/load generator | Approved synthetic dataset only, approved generator source/allowlist, ramp/ceiling/duration bounds | Prevents PII exposure, unapproved attack/load traffic and shared-endpoint impact. | **NOT EXECUTED** |
| Observability | Approved dashboards/alarms/logs for target, DB pool/queries, DynamoDB/GSI throttles, Kafka/outbox lag and load generator | Without metrics, measured evidence and abort decisions are unreliable. | **NOT EXECUTED** |
| Teardown/residual | Typed teardown approval, state/evidence preservation, residual/cost owner and billing-lag disclosure | Ensures disposable resources are cleaned and cost/residue are reported honestly. | **NOT EXECUTED** |

### Documented cloud/paid lab sequence (do not run without approval; NOT EXECUTED)

| Step | Cloud/paid lab action | Expected evidence if later approved | Status |
|---:|---|---|---|
| 1 | Record approval/preconditions above, including synthetic data rule and stop thresholds. | Signed approval/date/redacted environment/budget/owners. | **NOT EXECUTED** |
| 2 | Verify approved runtime/budget/alarms and relevant reference 44/45/46/52 gates; confirm PostgreSQL/Hikari, DynamoDB, Kafka/Confluent and edge/load-generator settings and limits. | Environment/limit/approval evidence with no secrets. | **NOT EXECUTED** |
| 3 | Run PostgreSQL `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`/index review and Hikari pool config/usage verification at approved lab volume. | Real plans, row counts, pool metrics/timeouts and deviations. | **NOT EXECUTED** |
| 4 | Run bounded approved cloud CRUD/keyset/order/outbox stress/soak profiles with synthetic data; capture actual p50/p95/p99, throughput, error rate, status/backpressure and stop-on-breach. | Real evidence tied to commit/environment; no production data; stop thresholds honored. | **NOT EXECUTED** |
| 5 | Run approved DynamoDB capacity/GSI/hot-partition load review and Kafka throughput/outbox lag/replay/DLQ review with real metrics. | Real RCU/WCU/throttle/GSI/hot-key and Kafka lag/DLQ/throughput evidence. | **NOT EXECUTED** |
| 6 | Roll back/destroy only reviewed disposable resources with typed teardown confirmation; preserve state/evidence; run residual/cost check and disclose billing lag. | Real teardown/residual evidence and remaining manual/billing items; **zero cost never claimed**. | **NOT EXECUTED** |
| 7 | Update reference 55/local map row 55 only after real output exists; record deviations truthfully. | Updated doc/map evidence with real command outputs/digests. | **NOT EXECUTED** |

Illustrative future cloud commands are intentionally not executed and depend on the approved runtime/generator; when approved, use the environment's documented reference 45/46 outputs and approved load tool with explicit `--max-duration`/stop thresholds and a reviewed teardown plan. Local validation executes only the loopback SQLite target and offline checks. The canonical next numbered local reference after this locally validated slice is `56` (release/deployment report gate and final audit), while reference `55` cloud/paid performance lab remains approval-gated behind the serial procedure above.

## Turn record / chat transcript

### Learner request / task (reference 55 continuation and future-execution requirement)

```text
Next complete version

Continue strict numbered order at reference 55 after reference 54: complete the performance/load/high-throughput CRUD stress test reference locally/offline with real local dependencies, index/query-plan review, Hikari pool sizing, keyset pagination, DynamoDB capacity/GSI/hot-partition review, Kafka throughput/outbox lag procedure and latency/error/SLO evidence; do not invent numbers or execute unapproved cloud/paid lab actions; validate locally/offline, update the service reference map only after real local validation, and record the full serial future execution/update procedure in this specific .md file.
```

### Assistant final response (preserved)

- Completed reference `55` locally/real-loopback only: added `04_APPLICATION/ecommerce-platform/platform/performance-load/` with a real `127.0.0.1` threaded HTTP CRUD/order/transactional-outbox target backed by a real SQLite WAL database, bounded connection pool and indexes; a real concurrent HTTP load harness measuring per-request monotonic latency, nearest-rank p50/p95/p99, throughput, error rate and status counts; `smoke`, `crud`, `stress`, `soak` profiles with bounded validation overrides; real SQLite `EXPLAIN QUERY PLAN` checks; explicit Hikari pool and DynamoDB RCU/WCU/GSI/hot-partition assumption calculators and fixture; 12 offline/real-loopback tests; scanner, validation runner, reference validator, README and complete doc 55 with 15 exact full-file sections and 10 numbered high-contrast Mermaid diagrams.
- Executed locally/real-loopback on 2026-12-18 with Python `3.12.12` and SQLite `3.54.1`: 12 tests OK; real validation-scaled `smoke` (12 requests), `crud` (72 requests), `stress` (16,894 requests / 8 workers / ~2s) and `soak` (15,862 requests / 4 workers / ~2s) all passed with 0 errors and measured evidence (actual local p95 values and throughput recorded in doc evidence as run-specific, not production claims); 7/7 query-plan checks use primary key/index with no unexpected full scan; Hikari/DynamoDB fixture calculations passed (per-service pool 9; estimated RCU 500/WCU 1200, provisioned 715/1715, hot-partition risk true); scanner clean; secret-scan gate passed; reference validator 15/15 exact sections, 10/10 Mermaid rendered, map row `55`/pointer `56`, table widths 0 errors; temp DB/evidence removed and target stopped.
- **NOT EXECUTED:** every cloud/paid performance lab action — no AWS/Azure/GCP credentials/CLI/resources, no cloud load generator, no PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)`/Hikari real run, no DynamoDB capacity/GSI/hot-key load, no Kafka broker/throughput/outbox-lag/DLQ run, no Docker daemon/Java service/Testcontainers run, no cloud dashboards/chaos/autoscaling/failover, no cloud teardown/residual. No production/cloud SLO, capacity, feature-parity, cross-cloud-equivalence or zero-cost claim is made.
- Updated `SERVICE_REFERENCE_MAP.md` row `55`/trackers/queue/logs/evidence and canonical pointer to reference `56`, preserving rows `01`–`54` and `51A`. Future approved execution follows doc 55's serial approval → prerequisite/runtime verification → PostgreSQL/Hikari review → bounded cloud load profiles → DynamoDB/Kafka review → stop/rollback/destroy with typed teardown approval → residual/cost check, with real output recorded in doc 55 only after it exists.
